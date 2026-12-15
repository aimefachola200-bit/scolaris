# -*- coding: utf-8 -*-
"""Cantine scolaire — espace de gestion complet (tableau de bord, registre journalier, effectifs, stock et dotations,
dépenses, cahier de trésorerie, gestion des menus, simulateur des vivres, rapport, jardin scolaire avec Conseiller
maraîcher, paramètres et caméra / scan PDF + Excel).

Il COMPLÈTE la cantine existante (paiements des élèves : m_cantine ; vivres et mouvements : m_stock_cantine ;
magasins : m_magasins_cantine) sans rien retirer : le stock de l'espace est le stock des vivres existant.

Routes : /cantine/espace (tableau de bord), /registre, /effectifs, /stock, /depenses, /tresorerie, /menus, /simulateur,
/rapport (+ .pdf, .xlsx), /jardin/<onglet>, /parametres, /scans (+ /scans/nouveau).

Règles (cahier des charges) :
 R1 effectif total = Σ (F + G) de toutes les classes ;   R2 repas à préparer = effectif réel du jour (sinon effectif total) ;
 R3 consommation d'une catégorie = repas × ration (menu, sinon catégorie) ÷ 1000 (kg ou litre) ;
 R4 vivre consommé = composition du menu pour la catégorie ;   R5 stock disponible = stock existant (entrées − sorties − pertes) ;
 R6 alerte si stock ≤ seuil (jamais bloquante) ;   R7 solde = solde initial + recettes − dépenses validées ;
 R8 une seule entrée de registre par date, verrouillée après validation (déverrouillage : directeur) ;
 R9 pas de registre un jour de congé ;   R10 montants en FCFA entiers.
"""
import io
import json
from datetime import date, datetime, timedelta

from flask import abort, flash, g, redirect, render_template, request, url_for, Response

import m_registre as R
import m_stock_cantine as S

# ----------------------------------------------------------------------------- constantes
CATEGORIES_RATION = [  # (clé, libellé, ration par défaut en g / élève / repas)
    ("cereale", "Céréale", 150), ("legumineuse", "Légumineuse", 60), ("legumes", "Légumes", 175),
    ("proteine", "Protéine", 60), ("huile", "Huile", 10), ("sel", "Sel", 3)]
RATIONS_DEFAUT = {k: r for k, _l, r in CATEGORIES_RATION}
LIB_CAT = {k: l for k, l, _r in CATEGORIES_RATION}
NATURES_DEPENSE = ["Achat tomates", "Achat piment", "Achat oignons", "Achat fretin", "Achat gari", "Achat carottes",
                   "Achat poisson", "Achat œufs", "Bois de chauffe", "Mouture", "Autre"]
SOURCES_DOTATION = ["PNASI", "APE / Association des parents", "Achat école", "Don", "Jardin scolaire", "Autre"]
MENUS_TYPE = [  # (nom, {catégorie: nom du vivre cherché}, rations propres)
    ("Akassa + beignets de haricots", {"cereale": "Maïs", "legumineuse": "Haricot", "huile": "Huile", "sel": "Sel"}, {}),
    ("Riz + sauce aux tomates", {"cereale": "Riz", "legumes": "Tomate", "huile": "Huile", "sel": "Sel"}, {}),
    ("Pâte de maïs + sauce", {"cereale": "Maïs", "legumes": "Légumes feuilles", "huile": "Huile", "sel": "Sel"}, {}),
    ("Riz gras + poisson", {"cereale": "Riz", "proteine": "Poisson", "huile": "Huile", "sel": "Sel"}, {}),
    ("Gari gnignan + beignet de niébé (Atassi)", {"cereale": "Gari", "legumineuse": "Niébé", "huile": "Huile", "sel": "Sel"}, {}),
    ("Pâte blanche + sauce graine + crincrin", {"cereale": "Maïs", "legumes": "Légumes crincrin", "huile": "Huile", "sel": "Sel"}, {}),
    ("Atassi + œuf", {"cereale": "Riz", "legumineuse": "Niébé", "proteine": "Œuf", "huile": "Huile", "sel": "Sel"}, {}),
    ("Akassa + sauce légumes", {"cereale": "Maïs", "legumes": "Légumes feuilles", "huile": "Huile", "sel": "Sel"}, {}),
]
VIVRES_HUB = [  # vivres ajoutés au besoin (nom, catégorie, unité, seuil)
    ("Riz", "cereale", "kg", 10), ("Maïs", "cereale", "kg", 15), ("Gari", "cereale", "kg", 10),
    ("Haricot", "legumineuse", "kg", 8), ("Pois jaune", "legumineuse", "kg", 8), ("Niébé", "legumineuse", "kg", 8),
    ("Niébé rouge", "legumineuse", "kg", 5), ("Légumes crincrin", "autre", "kg", 5), ("Légumes feuilles", "autre", "kg", 5),
    ("Tomate", "condiment", "kg", 3), ("Poisson", "proteine", "kg", 5), ("Fretin", "proteine", "kg", 3),
    ("Fromage de soja", "proteine", "kg", 3), ("Œuf", "proteine", "pièce", 30), ("Huile", "huile", "litre", 3),
    ("Sel", "condiment", "kg", 2), ("Orange", "autre", "kg", 5), ("Mangue", "autre", "kg", 5)]
UTILISATIONS = ["Cantine", "Vente", "Don", "Perte"]
ARTICLES_JARDIN = {
    "materiel": ["Arrosoir 12 L", "Arrosoir 11 L", "Houe", "Râteau", "Pelle", "Coupe-coupe", "Brouette", "Décamètre 50 m",
                 "Pulvérisateur", "Cordeau", "Binettes", "Bottes", "Gants", "Seau", "Fût", "Peson électronique"],
    "intrant": ["Agro Bio (sac de 50 kg)", "Super Gros (L)", "Neem (L)"],
    "semence": ["Gboman", "Amarante", "Basilic", "Tomate", "Piment", "Carotte", "Manioc (botte de 50 tiges)", "Papayer",
                "Manguier", "Moringa", "Campêche"]}
LIB_ARTICLES = {"materiel": "Matériel et outils", "intrant": "Intrants", "semence": "Semences"}
TYPES_SCAN = ["Dotation", "Journal", "Dépense", "Récolte", "Dotation jardin", "Autre"]
DEST_SCAN = {"Dotation": "cantine", "Journal": "cantine", "Dépense": "cantine", "Récolte": "jardin", "Dotation jardin": "jardin", "Autre": "cantine"}

# Conseiller maraîcher : culture -> (jours au repiquage, jours à la 1re récolte, itinéraire [(J, action)]) ; contenu de RÉFÉRENCE
CULTURES = {
    "Tomate": (25, 90, [(0, "Semis en pépinière, arrosage léger matin et soir"), (10, "Éclaircir et protéger du soleil fort"),
                        (25, "Repiquage au soir ; arroser abondamment"), (35, "Sarclage et buttage ; tuteurage"),
                        (45, "Traitement préventif au neem"), (60, "Apport de fumure (compost) ; arrosage régulier"),
                        (90, "Début de la récolte, tous les 2-3 jours")]),
    "Piment": (30, 100, [(0, "Semis en pépinière"), (15, "Éclaircir ; arrosage matin et soir"), (30, "Repiquage"),
                         (45, "Sarclage ; fumure organique"), (60, "Traitement au neem contre les pucerons"),
                         (100, "Première récolte (fruits mûrs)")]),
    "Gboman": (0, 40, [(0, "Semis en ligne (graines enterrées 1 cm)"), (7, "Éclaircissage ; arrosage quotidien"),
                       (15, "Sarclage"), (25, "Traitement neem si chenilles"), (40, "Première coupe des feuilles"),
                       (60, "Deuxième coupe")]),
    "Amarante": (0, 25, [(0, "Semis à la volée en planche fine"), (7, "Éclaircir à 10 cm"), (15, "Sarclage ; arrosage"),
                         (25, "Récolte des jeunes plants ou coupe")]),
    "Basilic": (20, 50, [(0, "Semis en pépinière"), (20, "Repiquage à 30 cm"), (35, "Pincer les têtes"), (50, "Récolte des feuilles")]),
    "Carotte": (0, 90, [(0, "Semis en ligne, planche très meuble"), (10, "Éclaircir à 5 cm"), (25, "Sarclage"),
                        (45, "Buttage léger ; arrosage régulier"), (90, "Récolte (racines de 2 cm de diamètre)")]),
    "Gombo": (0, 50, [(0, "Semis direct, 2 graines par poquet"), (10, "Démariage à 1 plant"), (20, "Sarclage ; fumure"),
                      (50, "Première récolte, tous les 2 jours")]),
    "Manioc": (0, 300, [(0, "Plantation de boutures de 20 cm inclinées"), (30, "Sarclage"), (90, "Deuxième sarclage"),
                        (300, "Récolte (9 à 12 mois)")]),
    "Papayer": (60, 270, [(0, "Semis en pépinière (sachets)"), (60, "Plantation à 2,5 m x 2,5 m"), (120, "Fumure et paillage"),
                          (270, "Première récolte")]),
    "Manguier": (90, 1100, [(0, "Pépinière"), (90, "Plantation"), (365, "Arrosage en saison sèche, paillage")]),
    "Moringa": (45, 180, [(0, "Semis en pépinière"), (45, "Plantation"), (90, "Étêtage pour faire ramifier"), (180, "Première cueillette")]),
}
FICHES = {
    "Piment": {"pépinière": "Planche ombragée, semis en lignes espacées de 10 cm, arrosage fin matin et soir.",
               "semis-espacement": "Repiquage à 50 cm x 60 cm.", "arrosage": "Matin et soir en saison sèche ; réduire en saison des pluies.",
               "fumure": "Compost ou Agro Bio à la plantation, puis un apport 40 jours après.", "ravageurs": "Pucerons, acariens, chenilles : neem.",
               "récolte": "Fruits mûrs, tous les 5 à 7 jours, pendant plusieurs mois.", "à éviter": "Eau stagnante ; arrosage sur les fleurs."},
    "Tomate": {"pépinière": "Semis en ligne, couverture légère de paille ; repiquer à 4 vraies feuilles.",
               "semis-espacement": "Repiquage à 50 cm x 70 cm, avec tuteurs.", "arrosage": "Régulier, au pied, tôt le matin.",
               "fumure": "Compost bien décomposé à la plantation ; apport complémentaire à 30 jours.",
               "ravageurs": "Mouches blanches, chenilles (neem), flétrissement bactérien.", "récolte": "Dès que les fruits rosissent ; tous les 2-3 jours.",
               "à éviter": "Mouiller les feuilles le soir ; planter sur la même planche chaque saison."},
    "Gboman": {"pépinière": "Semis direct, pas de pépinière.", "semis-espacement": "Lignes espacées de 20 cm.",
               "arrosage": "Quotidien en saison sèche.", "fumure": "Fumure organique avant le semis.",
               "ravageurs": "Chenilles et criquets : neem.", "récolte": "Couper les tiges de 10 cm ; plusieurs coupes.",
               "à éviter": "Laisser monter en graines trop tôt."},
    "Fotête": {"pépinière": "Semis direct ou en pépinière légère.", "semis-espacement": "30 cm x 30 cm.",
               "arrosage": "Fréquent, sol toujours frais.", "fumure": "Compost avant semis.",
               "ravageurs": "Chenilles, limaces.", "récolte": "Feuilles tendres, plusieurs passages.",
               "à éviter": "Sol sec ou compacté."},
}
CALENDRIER = [("Mars – Juillet", "Légumes-feuilles, gombo, manioc, arbres (papayer, manguier, moringa)"),
              ("Août", "Pépinières"), ("Septembre – Octobre", "Repiquage"), ("Novembre – Mars", "Tomate, piment, carotte")]
TRAITEMENTS = ["Neem : 150 mL de neem + 30 mL de savon liquide pour 10 L d'eau ; bien mélanger.",
               "Pulvériser le soir ou tôt le matin, sur les deux faces des feuilles ; recommencer après 2 à 3 jours si nécessaire.",
               "Sécurité : gants et masque ; ne jamais pulvériser près des enfants ni sur du vent fort ; rincer le pulvérisateur ; ne pas manger dans le jardin.",
               "Respecter un délai de 2 à 3 jours avant la récolte et bien laver les légumes."]
ARROSAGE = ["Pépinière : un arrosoir fin matin et soir (environ 3 L par m²).", "Jeunes plants : 1 L par plant, le soir.",
            "Plants installés : 2 à 3 L par plant tous les 2 jours en saison sèche.", "Saison des pluies : arroser seulement si 3 jours sans pluie.",
            "Arroser au pied, jamais en plein soleil."]
TECHNIQUES = ["Compost : couches alternées de déchets verts et secs, retourner toutes les 3 semaines.", "Paillage : 5 cm de paille pour garder l'humidité.",
              "Rotation : ne pas replanter la même famille sur la même planche deux saisons de suite.", "Planches de 1 m de large, allées de 40 cm.",
              "Pépinière : sol fin, ombrage léger, arrosoir à pomme fine."]


# ----------------------------------------------------------------------------- fonctions pures
def entier(v, maxi=100_000_000):
    s = str(v or "").replace(" ", "").replace("\xa0", "").strip()
    return int(s) if s.isdigit() and int(s) <= maxi else None


def reel(v, maxi=1_000_000):
    s = str(v or "").replace(" ", "").replace(",", ".").strip()
    try:
        x = float(s)
    except ValueError:
        return None
    return x if 0 <= x <= maxi else None


def jour(v):
    try:
        return date.fromisoformat(str(v)[:10])
    except ValueError:
        return None


def milliers(n):
    return f"{int(round(n or 0)):,}".replace(",", " ")


def ration_g(menu_rations, rations, cat):
    """Ration (g) d'une catégorie : valeur du menu si elle existe, sinon celle de la catégorie."""
    if menu_rations and cat in menu_rations and menu_rations[cat] not in (None, ""):
        return float(menu_rations[cat])
    return float(rations.get(cat, 0) or 0)


def diviseur_unite(unite):
    """Grammes -> unité du vivre : kg / litre / sacs ; autres unités (pièce, boîte…) : la ration est un nombre d'unités."""
    u = (unite or "").lower()
    if u in ("kg", "litre", "l"):
        return 1000.0
    if "25 kg" in u:
        return 25000.0
    if "50 kg" in u:
        return 50000.0
    return 1.0


def consommation(composition, menu_rations, rations, repas, vivres):
    """{vivre_id: (quantité, unité, catégorie)} ; composition = {catégorie: vivre_id}."""
    res = {}
    for cat, vid in (composition or {}).items():
        v = vivres.get(int(vid)) if vid not in (None, "") else None
        if not v:
            continue
        r = ration_g(menu_rations, rations, cat)
        if r <= 0:
            continue
        q = repas * r / diviseur_unite(v["unite"])
        a = res.get(v["id"], (0, v["unite"], cat))
        res[v["id"]] = (round(a[0] + q, 3), v["unite"], cat)
    return res


def dates_culture(culture, semis):
    """(date de repiquage, date de 1re récolte) ; repiquage None si semis direct."""
    c = CULTURES.get(culture)
    if not c or not semis:
        return None, None
    return (semis + timedelta(days=c[0]) if c[0] else None), semis + timedelta(days=c[1])


def saison(d):
    return "Saison sèche (harmattan)" if d.month in (11, 12, 1, 2, 3) else "Saison des pluies"


def actions_du_jour(cultures, auj):
    """Actions du jour : itinéraire J de chaque culture suivie (J = auj − date de semis)."""
    res = []
    for c in cultures:
        semis = jour(c["date_semis"])
        it = CULTURES.get(c["culture"])
        if not semis or not it:
            continue
        j = (auj - semis).days
        for jj, action in it[2]:
            if jj == j:
                res.append((c["culture"], j, action))
        if j >= 1 and j <= it[1]:
            res.append((c["culture"], j, "Arrosage du jour (voir l'onglet Arrosage)"))
    return res


SCHEMA = """
CREATE TABLE IF NOT EXISTS cantine_menus (
    id INTEGER PRIMARY KEY, ecole_id INTEGER NOT NULL, nom TEXT NOT NULL, composition TEXT, rations TEXT,
    actif INTEGER NOT NULL DEFAULT 1, maj TEXT
);
CREATE TABLE IF NOT EXISTS cantine_registre (
    id INTEGER PRIMARY KEY, ecole_id INTEGER NOT NULL, date TEXT NOT NULL, menu_id INTEGER, effectif_reel INTEGER,
    repas_servis INTEGER, valide INTEGER NOT NULL DEFAULT 0, valide_par TEXT, observations TEXT, maj TEXT,
    UNIQUE(ecole_id, date)
);
CREATE TABLE IF NOT EXISTS cantine_depenses (
    id INTEGER PRIMARY KEY, ecole_id INTEGER NOT NULL, date TEXT NOT NULL, nature TEXT NOT NULL, montant INTEGER NOT NULL,
    justificatif TEXT, scan_id INTEGER, valide INTEGER NOT NULL DEFAULT 1, cree_par TEXT, maj TEXT
);
CREATE TABLE IF NOT EXISTS cantine_recettes (
    id INTEGER PRIMARY KEY, ecole_id INTEGER NOT NULL, date TEXT NOT NULL, source TEXT NOT NULL, montant INTEGER NOT NULL,
    observations TEXT, maj TEXT
);
CREATE TABLE IF NOT EXISTS cantine_effectifs_manuels (
    ecole_id INTEGER NOT NULL, classe TEXT NOT NULL, f INTEGER NOT NULL DEFAULT 0, g INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (ecole_id, classe)
);
CREATE TABLE IF NOT EXISTS jardin_articles (
    id INTEGER PRIMARY KEY, ecole_id INTEGER NOT NULL, categorie TEXT NOT NULL, nom TEXT NOT NULL,
    recu REAL NOT NULL DEFAULT 0, sorti REAL NOT NULL DEFAULT 0, UNIQUE(ecole_id, categorie, nom)
);
CREATE TABLE IF NOT EXISTS jardin_recoltes (
    id INTEGER PRIMARY KEY, ecole_id INTEGER NOT NULL, date TEXT NOT NULL, culture TEXT NOT NULL, quantite REAL NOT NULL,
    pesee TEXT, u_cantine REAL NOT NULL DEFAULT 0, u_vente REAL NOT NULL DEFAULT 0, u_don REAL NOT NULL DEFAULT 0,
    u_perte REAL NOT NULL DEFAULT 0, vivre_id INTEGER, maj TEXT
);
CREATE TABLE IF NOT EXISTS jardin_cultures (
    id INTEGER PRIMARY KEY, ecole_id INTEGER NOT NULL, culture TEXT NOT NULL, date_semis TEXT NOT NULL,
    surface TEXT, classe TEXT, maj TEXT
);
CREATE TABLE IF NOT EXISTS cantine_scans (
    id INTEGER PRIMARY KEY, ecole_id INTEGER NOT NULL, type TEXT NOT NULL, destination TEXT, date_doc TEXT, date_scan TEXT,
    titre TEXT, item TEXT, quantite REAL, unite TEXT, montant INTEGER, nb_pages INTEGER DEFAULT 0, fichier BLOB,
    fichier_nom TEXT, fichier_type TEXT, lien TEXT, saisi_par TEXT, valide INTEGER NOT NULL DEFAULT 0, valide_par TEXT,
    supprime INTEGER NOT NULL DEFAULT 0
);
"""

ONGLETS = [("tableau", "Tableau de bord", "cantine_hub"), ("registre", "Registre journalier", "cantine_hub_registre"),
           ("effectifs", "Effectifs", "cantine_hub_effectifs"), ("stock", "Stock et dotations", "cantine_hub_stock"),
           ("depenses", "Dépenses", "cantine_hub_depenses"), ("tresorerie", "Cahier de trésorerie", "cantine_hub_tresorerie"),
           ("menus", "Gestion des menus", "cantine_hub_menus"), ("simulateur", "Simulateur des vivres", "cantine_hub_simulateur"),
           ("rapport", "Rapport", "cantine_hub_rapport"), ("jardin", "Jardin scolaire", "cantine_hub_jardin"),
           ("parametres", "Paramètres", "cantine_hub_parametres")]


def enregistrer(app, H):
    q, ex = H.q, H.ex
    H.schema(SCHEMA)

    # ------------------------------------------------------------------------- données et paramètres
    def cle_params():
        return f"cantine_hub:{H.eco()}"

    def params():
        p = H.doc_lire(cle_params(), {}) or {}
        r = dict(RATIONS_DEFAUT)
        r.update({k: v for k, v in (p.get("rations") or {}).items() if k in RATIONS_DEFAUT})
        return {"prix_repas": p.get("prix_repas", 50), "solde_initial": p.get("solde_initial", 0), "rations": r,
                "conges": p.get("conges") or [], "annee": p.get("annee") or H.config.ANNEE_ACTIVE}

    def peut_ecrire():
        return H.peut("cantine") and g.user["role"] != "enseignant"

    def est_directeur():
        return g.user["role"] in ("admin", "fondateur", "directeur")

    def exiger():
        if not peut_ecrire():
            abort(403)

    def vivres_actifs():
        return q("SELECT * FROM cantine_vivres WHERE ecole_id=? AND actif=1 ORDER BY ordre, nom", (H.eco(),))

    def vivres_dict():
        return {v["id"]: dict(v) for v in vivres_actifs()}

    def vivre_par_nom(nom):
        n = (nom or "").strip().lower()
        for v in vivres_actifs():
            if v["nom"].strip().lower() == n:
                return v
        for v in vivres_actifs():
            if n and (n in v["nom"].lower() or v["nom"].lower() in n):
                return v
        return None

    def menus(tous=False):
        res = []
        for m in q("SELECT * FROM cantine_menus WHERE ecole_id=?" + ("" if tous else " AND actif=1") + " ORDER BY id", (H.eco(),)):
            d = dict(m)
            d["comp"] = json.loads(m["composition"] or "{}")
            d["rat"] = json.loads(m["rations"] or "{}")
            res.append(d)
        return res

    def menu_par_id(mid):
        for m in menus(True):
            if m["id"] == mid:
                return m
        return None

    def effectifs():
        """([(classe, f, g, origine)], total_f, total_g) : élèves inscrits, sinon saisie manuelle de la classe."""
        lignes = {}
        for r in q("""SELECT c.nom, e.sexe, COUNT(*) n FROM eleves e JOIN classes c ON c.id=e.classe_id
                      WHERE c.ecole_id=? AND e.statut='inscrit' GROUP BY c.nom, e.sexe ORDER BY c.nom""", (H.eco(),)):
            x = lignes.setdefault(r["nom"], [0, 0, "élèves inscrits"])
            x[0 if (r["sexe"] or "").upper().startswith("F") else 1] += r["n"]
        for r in q("SELECT * FROM cantine_effectifs_manuels WHERE ecole_id=? ORDER BY classe", (H.eco(),)):
            if r["classe"] not in lignes:
                lignes[r["classe"]] = [r["f"], r["g"], "saisie manuelle"]
        res = [(k, v[0], v[1], v[2]) for k, v in sorted(lignes.items())]
        return res, sum(x[1] for x in res), sum(x[2] for x in res)

    def effectif_total():
        _l, f, gg = effectifs()
        return f + gg

    def conge_du(d, p):
        for c in p["conges"]:
            a, b = jour(c.get("debut")), jour(c.get("fin"))
            if a and b and a <= d <= b:
                return c.get("libelle") or "congé"
        return None

    def etats_stock():
        mv = S.__dict__  # noqa: F841 (silence linter)
        res = {}
        mouvements = {}
        for m in q("SELECT * FROM cantine_stock_mouvements WHERE ecole_id=? ORDER BY date, id", (H.eco(),)):
            mouvements.setdefault(m["vivre_id"], []).append(dict(m))
        for v in vivres_actifs():
            res[v["id"]] = (dict(v), S.etat_vivre(v, mouvements.get(v["id"], [])), mouvements.get(v["id"], []))
        return res

    def prix_vivre(vid):
        r = q("""SELECT prix_unitaire FROM cantine_stock_mouvements WHERE ecole_id=? AND vivre_id=? AND type='entree'
                 AND prix_unitaire IS NOT NULL ORDER BY date DESC, id DESC LIMIT 1""", (H.eco(), vid), un=True)
        return r["prix_unitaire"] if r else 0

    def solde_info(du=None, au=None):
        """(solde, recettes, dépenses, détail) ; dépenses avec preuve photo non validée exclues (validation du Directeur)."""
        p = params()
        d1, d2 = (du or "0000-01-01"), (au or "9999-12-31")
        rec = [("Paiements des élèves", r["d"], r["m"]) for r in q(
            """SELECT p.date d, SUM(p.montant) m FROM cantine_paiements p JOIN eleves e ON e.id=p.eleve_id
               JOIN classes c ON c.id=e.classe_id WHERE c.ecole_id=? AND p.date BETWEEN ? AND ? GROUP BY p.date""",
            (H.eco(), d1, d2))] if _table("cantine_paiements") else []
        for r in q("SELECT * FROM cantine_recettes WHERE ecole_id=? AND date BETWEEN ? AND ?", (H.eco(), d1, d2)):
            rec.append((r["source"], r["date"], r["montant"]))
        dep = q("""SELECT * FROM cantine_depenses WHERE ecole_id=? AND date BETWEEN ? AND ? AND (scan_id IS NULL OR valide=1)
                   ORDER BY date, id""", (H.eco(), d1, d2))
        tr, td = sum(x[2] or 0 for x in rec), sum(d["montant"] for d in dep)
        return p["solde_initial"] + tr - td, tr, td, rec, dep

    def _table(nom):
        return bool(q("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (nom,), un=True))

    def ctx(onglet, **k):
        return dict(onglet=onglet, ONGLETS=ONGLETS, peut_e=peut_ecrire(), milliers=milliers, qte=S.qte,
                    aujourdhui=date.today().isoformat(), vue=onglet, **k)

    def identite():
        return H.identification()

    def signatures():
        v = identite()
        titre = v.get("directeur_titre") or "Directeur"
        titre = f"{'LA' if titre.lower().startswith('directrice') else 'LE'} {titre.upper()}"
        return [("LE GESTIONNAIRE DE LA CANTINE", "", None, False),
                (titre, v.get("directeur_nom") or "", H.pdfs.image_data_url(H.signature(f"ecole:{H.eco()}:directeur")), True)]

    # ------------------------------------------------------------------------- tableau de bord
    @app.route("/cantine/espace")
    @H.connexion_requise("cantine")
    def cantine_hub():
        p = params()
        auj = date.today()
        reg = q("SELECT * FROM cantine_registre WHERE ecole_id=? AND date=?", (H.eco(), auj.isoformat()), un=True)
        menu = menu_par_id(reg["menu_id"]) if reg and reg["menu_id"] else None
        tot = effectif_total()
        repas = (reg["effectif_reel"] if reg and reg["effectif_reel"] else tot)
        bas = [(v["nom"], S.qte(e["stock"]), v["unite"]) for v, e, _m in etats_stock().values()
               if v["seuil_alerte"] is not None and e["dernier"] and e["stock"] <= v["seuil_alerte"]]
        sans_prix = [v["nom"] for v in vivres_actifs() if not prix_vivre(v["id"])]
        solde = solde_info()[0]
        return render_template("cantine_hub.html", **ctx("tableau", total=tot, menu=menu, repas=repas, reg=reg, bas=bas, solde=solde,
                                                         sans_prix=sans_prix, p=p, conge=conge_du(auj, p), nb_vivres=len(vivres_actifs()),
                                                         nb_menus=len(menus())))

    # ------------------------------------------------------------------------- registre journalier
    def retirer_sorties(d):
        ex("DELETE FROM cantine_stock_mouvements WHERE ecole_id=? AND bon_numero=?", (H.eco(), f"REG:{d}"))

    def poster_sorties(d, conso, repas):
        retirer_sorties(d)
        dd = jour(d)
        for vid, (qt, _u, _c) in conso.items():
            if qt > 0:
                ex("""INSERT INTO cantine_stock_mouvements (ecole_id, vivre_id, annee, date, type, quantite, rationnaires, bon_numero,
                      observations, cree_par, cree_le, maj) VALUES (?,?,?,?,'sortie',?,?,?,?,?,?,?)""",
                   (H.eco(), vid, R.annee_de(dd), d, qt, repas, f"REG:{d}", "Registre journalier", g.user["id"], H.maintenant(), H.maintenant()))

    @app.route("/cantine/espace/registre", methods=["GET", "POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_registre():
        p = params()
        d = jour(request.values.get("date")) or date.today()
        ds = d.isoformat()
        reg = q("SELECT * FROM cantine_registre WHERE ecole_id=? AND date=?", (H.eco(), ds), un=True)
        conge = conge_du(d, p)
        if request.method == "POST":
            exiger()
            action = request.form.get("action", "enregistrer")
            if conge:
                flash(f"Pas de registre un jour de congé ({conge}).", "danger")
                return redirect(url_for("cantine_hub_registre", date=ds))
            if reg and reg["valide"] and not est_directeur():
                flash("Ce jour est validé : seul le Directeur peut le modifier.", "danger")
                return redirect(url_for("cantine_hub_registre", date=ds))
            if action == "deverrouiller":
                if not est_directeur():
                    abort(403)
                ex("UPDATE cantine_registre SET valide=0, valide_par=NULL, maj=? WHERE id=?", (H.maintenant(), reg["id"]))
                retirer_sorties(ds)
                flash("Jour déverrouillé : les sorties de stock ont été retirées ; validez de nouveau après correction.", "success")
                return redirect(url_for("cantine_hub_registre", date=ds))
            mid = request.form.get("menu_id", type=int)
            eff = entier(request.form.get("effectif_reel"), 100000)
            if not menu_par_id(mid or 0):
                flash("Choisissez un menu.", "danger")
                return redirect(url_for("cantine_hub_registre", date=ds))
            eff = eff if eff else effectif_total()
            obs = (request.form.get("observations") or "").strip()[:300]
            valide = 1 if action == "valider" else 0
            if reg:
                ex("""UPDATE cantine_registre SET menu_id=?, effectif_reel=?, repas_servis=?, valide=?, valide_par=?, observations=?, maj=?
                      WHERE id=?""", (mid, eff, eff, valide, g.user["identifiant"] if valide else None, obs, H.maintenant(), reg["id"]))
            else:
                ex("""INSERT INTO cantine_registre (ecole_id, date, menu_id, effectif_reel, repas_servis, valide, valide_par, observations, maj)
                      VALUES (?,?,?,?,?,?,?,?,?)""", (H.eco(), ds, mid, eff, eff, valide, g.user["identifiant"] if valide else None, obs, H.maintenant()))
            m = menu_par_id(mid)
            if valide:
                poster_sorties(ds, consommation(m["comp"], m["rat"], p["rations"], eff, vivres_dict()), eff)
                flash("Jour validé : les vivres consommés ont été retirés du stock.", "success")
            else:
                retirer_sorties(ds)
                flash("Jour enregistré (non validé : le stock n'est pas encore modifié).", "success")
            H.journal("cantine_registre", f"{ds} {eff} repas")
            return redirect(url_for("cantine_hub_registre", date=ds))
        menu = menu_par_id(reg["menu_id"]) if reg and reg["menu_id"] else None
        eff = (reg["effectif_reel"] if reg and reg["effectif_reel"] else effectif_total())
        vd = vivres_dict()
        conso = []
        etats = etats_stock()
        if menu:
            for vid, (qt, u, cat) in consommation(menu["comp"], menu["rat"], p["rations"], eff, vd).items():
                st = etats[vid][1]["stock"] if vid in etats else 0
                conso.append({"vivre": vd[vid]["nom"], "cat": LIB_CAT.get(cat, cat), "qte": qt, "unite": u, "stock": st,
                              "alerte": st - (qt if reg and reg["valide"] else 0) <= (vd[vid]["seuil_alerte"] or 0)})
        recents = q("""SELECT r.*, m.nom menu FROM cantine_registre r LEFT JOIN cantine_menus m ON m.id=r.menu_id
                       WHERE r.ecole_id=? ORDER BY r.date DESC LIMIT 15""", (H.eco(),))
        return render_template("cantine_hub.html", **ctx("registre", d=d, reg=reg, conge=conge, menus=menus(), menu=menu, eff=eff,
                                                         conso=conso, recents=recents, est_dir=est_directeur()))

    # ------------------------------------------------------------------------- effectifs
    @app.route("/cantine/espace/effectifs", methods=["GET", "POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_effectifs():
        if request.method == "POST":
            exiger()
            cl = (request.form.get("classe") or "").strip()[:40]
            f, gg = entier(request.form.get("f"), 5000), entier(request.form.get("g"), 5000)
            if not cl or f is None or gg is None:
                flash("Classe, filles et garçons sont obligatoires (nombres).", "danger")
            else:
                ex("""INSERT INTO cantine_effectifs_manuels (ecole_id, classe, f, g) VALUES (?,?,?,?)
                      ON CONFLICT(ecole_id, classe) DO UPDATE SET f=excluded.f, g=excluded.g""", (H.eco(), cl, f, gg))
                flash(f"Effectif de « {cl} » enregistré.", "success")
            return redirect(url_for("cantine_hub_effectifs"))
        lignes, tf, tg = effectifs()
        return render_template("cantine_hub.html", **ctx("effectifs", lignes=lignes, tf=tf, tg=tg))

    @app.route("/cantine/espace/effectifs/supprimer", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_effectif_supprimer():
        exiger()
        ex("DELETE FROM cantine_effectifs_manuels WHERE ecole_id=? AND classe=?", (H.eco(), request.form.get("classe", "")))
        return redirect(url_for("cantine_hub_effectifs"))

    # ------------------------------------------------------------------------- stock et dotations
    @app.route("/cantine/espace/stock", methods=["GET", "POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_stock():
        if request.method == "POST":
            exiger()
            f = request.form
            v = q("SELECT * FROM cantine_vivres WHERE id=? AND ecole_id=?", (f.get("vivre_id", type=int), H.eco()), un=True)
            d, qt = jour(f.get("date")), reel(f.get("quantite"))
            valeur = entier(f.get("valeur"))
            if not v or not d or not qt or qt <= 0:
                flash("Date, vivre et quantité (supérieure à 0) sont obligatoires.", "danger")
            else:
                pu = int(round(valeur / qt)) if valeur else (prix_vivre(v["id"]) or None)
                ex("""INSERT INTO cantine_stock_mouvements (ecole_id, vivre_id, annee, date, type, quantite, qualite, origine, prix_unitaire,
                      bon_numero, observations, cree_par, cree_le, maj) VALUES (?,?,?,?,'entree',?,?,?,?,?,?,?,?,?)""",
                   (H.eco(), v["id"], R.annee_de(d), d.isoformat(), qt, "bonne", (f.get("source") or "Autre")[:40], pu, "Dotation",
                    (f.get("observations") or "")[:200] or None, g.user["id"], H.maintenant(), H.maintenant()))
                flash(f"Dotation enregistrée : {S.qte(qt)} {v['unite']} de {v['nom']}.", "success")
            return redirect(url_for("cantine_hub_stock"))
        annee = H.config.ANNEE_ACTIVE
        lignes = []
        for v, e, mv in etats_stock().values():
            ent = sum(m["quantite"] for m in mv if m["type"] == "entree" and m["annee"] == annee)
            sor = sum(m["quantite"] for m in mv if m["type"] in ("sortie", "perte") and m["annee"] == annee)
            lignes.append({"vivre": v["nom"], "unite": v["unite"], "initial": e["stock"] - ent + sor, "entrees": ent, "sorties": sor,
                           "stock": e["stock"], "seuil": v["seuil_alerte"], "alerte": v["seuil_alerte"] is not None and e["stock"] <= v["seuil_alerte"] and bool(mv)})
        dotations = q("""SELECT m.*, v.nom vivre_nom, v.unite FROM cantine_stock_mouvements m JOIN cantine_vivres v ON v.id=m.vivre_id
                         WHERE m.ecole_id=? AND m.type='entree' AND m.annee=? ORDER BY m.date DESC, m.id DESC LIMIT 60""", (H.eco(), annee))
        return render_template("cantine_hub.html", **ctx("stock", lignes=lignes, dotations=dotations, vivres=vivres_actifs(), SOURCES=SOURCES_DOTATION))

    @app.route("/cantine/espace/stock/vivres-type", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_vivres_type():
        exiger()
        n = 0
        for nom, cat, unite, seuil in VIVRES_HUB:
            if not q("SELECT 1 FROM cantine_vivres WHERE ecole_id=? AND lower(nom)=lower(?)", (H.eco(), nom), un=True):
                ex("INSERT INTO cantine_vivres (ecole_id, nom, categorie, unite, seuil_alerte, actif, ordre, cree_le, maj) VALUES (?,?,?,?,?,1,?,?,?)",
                   (H.eco(), nom, cat, unite, seuil, n, H.maintenant(), H.maintenant()))
                n += 1
        flash(f"{n} vivre(s) ajouté(s) à la liste.", "success")
        return redirect(request.referrer or url_for("cantine_hub_stock"))

    # ------------------------------------------------------------------------- dépenses
    @app.route("/cantine/espace/depenses", methods=["GET", "POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_depenses():
        if request.method == "POST":
            exiger()
            f = request.form
            d, m = jour(f.get("date")), entier(f.get("montant"))
            nature = f.get("nature") if f.get("nature") in NATURES_DEPENSE else None
            if not d or not m or not nature:
                flash("Date, nature et montant (entier, en FCFA) sont obligatoires.", "danger")
            else:
                ex("INSERT INTO cantine_depenses (ecole_id, date, nature, montant, justificatif, valide, cree_par, maj) VALUES (?,?,?,?,?,1,?,?)",
                   (H.eco(), d.isoformat(), nature, m, (f.get("justificatif") or "")[:200], g.user["identifiant"], H.maintenant()))
                flash(f"Dépense de {milliers(m)} FCFA enregistrée.", "success")
            return redirect(url_for("cantine_hub_depenses"))
        _s, _r, td, _rec, dep = solde_info()
        return render_template("cantine_hub.html", **ctx("depenses", deps=list(reversed(dep)), total=td, solde=solde_info()[0],
                                                         NATURES=NATURES_DEPENSE,
                                                         attente=q("SELECT * FROM cantine_depenses WHERE ecole_id=? AND scan_id IS NOT NULL AND valide=0", (H.eco(),))))

    @app.route("/cantine/espace/depenses/<int:did>/supprimer", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_depense_supprimer(did):
        exiger()
        ex("DELETE FROM cantine_depenses WHERE id=? AND ecole_id=?", (did, H.eco()))
        flash("Dépense supprimée.", "success")
        return redirect(url_for("cantine_hub_depenses"))

    # ------------------------------------------------------------------------- cahier de trésorerie
    @app.route("/cantine/espace/tresorerie", methods=["GET", "POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_tresorerie():
        if request.method == "POST":
            exiger()
            f = request.form
            d, m = jour(f.get("date")), entier(f.get("montant"))
            if not d or not m or not (f.get("source") or "").strip():
                flash("Date, source et montant sont obligatoires.", "danger")
            else:
                ex("INSERT INTO cantine_recettes (ecole_id, date, source, montant, observations, maj) VALUES (?,?,?,?,?,?)",
                   (H.eco(), d.isoformat(), f["source"].strip()[:60], m, (f.get("observations") or "")[:200], H.maintenant()))
                flash("Recette enregistrée.", "success")
            return redirect(url_for("cantine_hub_tresorerie"))
        p = params()
        solde, tr, td, rec, dep = solde_info()
        ecr = [(d, s, m, 0) for s, d, m in rec] + [(x["date"], f"{x['nature']}" + (f" — {x['justificatif']}" if x["justificatif"] else ""), 0, x["montant"]) for x in dep]
        ecr.sort(key=lambda e: e[0])
        cumul, lignes = p["solde_initial"], []
        for d, lib, r, dp in ecr:
            cumul += r - dp
            lignes.append({"date": d, "lib": lib, "recette": r, "depense": dp, "solde": cumul})
        return render_template("cantine_hub.html", **ctx("tresorerie", lignes=lignes, p=p, solde=solde, tr=tr, td=td))

    # ------------------------------------------------------------------------- menus
    @app.route("/cantine/espace/menus", methods=["GET", "POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_menus():
        if request.method == "POST":
            exiger()
            f = request.form
            nom = (f.get("nom") or "").strip()[:80]
            comp = {c: int(f.get(f"c_{c}")) for c, _l, _r in CATEGORIES_RATION if (f.get(f"c_{c}") or "").isdigit()}
            rat = {}
            for c, _l, _r in CATEGORIES_RATION:
                x = reel(f.get(f"r_{c}"), 2000)
                if (f.get(f"r_{c}") or "").strip() != "" and x is not None:
                    rat[c] = x
            if not nom:
                flash("Le nom du menu est obligatoire.", "danger")
            else:
                mid = f.get("id", type=int)
                if mid and menu_par_id(mid):
                    ex("UPDATE cantine_menus SET nom=?, composition=?, rations=?, maj=? WHERE id=? AND ecole_id=?",
                       (nom, json.dumps(comp), json.dumps(rat), H.maintenant(), mid, H.eco()))
                else:
                    ex("INSERT INTO cantine_menus (ecole_id, nom, composition, rations, actif, maj) VALUES (?,?,?,?,1,?)",
                       (H.eco(), nom, json.dumps(comp), json.dumps(rat), H.maintenant()))
                flash(f"Menu « {nom} » enregistré.", "success")
            return redirect(url_for("cantine_hub_menus"))
        edit = menu_par_id(request.args.get("modifier", type=int) or 0)
        return render_template("cantine_hub.html", **ctx("menus", menus=menus(True), edit=edit, vivres=vivres_actifs(), CATS=CATEGORIES_RATION,
                                                         p=params()))

    @app.route("/cantine/espace/menus/types", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_menus_types():
        exiger()
        for nom, _c, _r in []:
            pass
        n = 0
        for nom, compo, rat in MENUS_TYPE:
            if q("SELECT 1 FROM cantine_menus WHERE ecole_id=? AND lower(nom)=lower(?)", (H.eco(), nom), un=True):
                continue
            comp = {}
            for cat, vn in compo.items():
                v = vivre_par_nom(vn)
                if v:
                    comp[cat] = v["id"]
            ex("INSERT INTO cantine_menus (ecole_id, nom, composition, rations, actif, maj) VALUES (?,?,?,?,1,?)",
               (H.eco(), nom, json.dumps(comp), json.dumps(rat), H.maintenant()))
            n += 1
        flash(f"{n} menu(x) type ajouté(s). Complétez les vivres manquants avec « Modifier » (ou chargez d'abord la liste des vivres).", "success")
        return redirect(url_for("cantine_hub_menus"))

    @app.route("/cantine/espace/menus/<int:mid>/supprimer", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_menu_supprimer(mid):
        exiger()
        if q("SELECT 1 FROM cantine_registre WHERE ecole_id=? AND menu_id=?", (H.eco(), mid), un=True):
            ex("UPDATE cantine_menus SET actif=0 WHERE id=? AND ecole_id=?", (mid, H.eco()))
            flash("Menu déjà utilisé dans le registre : il est désactivé (l'historique est conservé).", "warning")
        else:
            ex("DELETE FROM cantine_menus WHERE id=? AND ecole_id=?", (mid, H.eco()))
            flash("Menu supprimé.", "success")
        return redirect(url_for("cantine_hub_menus"))

    # ------------------------------------------------------------------------- simulateur
    @app.route("/cantine/espace/simulateur", methods=["GET", "POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_simulateur():
        p = params()
        eff = entier(request.values.get("effectif"), 100000) or effectif_total()
        jours = entier(request.values.get("jours"), 400) or 5
        ids = [int(x) for x in request.values.getlist("menu") if x.isdigit()]
        ms = [m for m in menus() if (m["id"] in ids)] if ids else []
        vd = vivres_dict()
        etats = etats_stock()
        besoin = {}
        for m in ms:  # rotation : les menus choisis se partagent les jours à parts égales
            part = jours / len(ms)
            for vid, (qt, u, cat) in consommation(m["comp"], m["rat"], p["rations"], eff, vd).items():
                b = besoin.get(vid, 0)
                besoin[vid] = b + qt * part
        lignes, cout = [], 0
        for vid, b in sorted(besoin.items(), key=lambda x: vd[x[0]]["nom"]):
            st = etats[vid][1]["stock"] if vid in etats else 0
            manque = max(0, b - st)
            pu = prix_vivre(vid)
            cm = manque * pu
            cout += cm
            lignes.append({"vivre": vd[vid]["nom"], "unite": vd[vid]["unite"], "besoin": round(b, 2), "stock": st, "manque": round(manque, 2),
                           "pu": pu, "cout": int(round(cm))})
        return render_template("cantine_hub.html", **ctx("simulateur", eff=eff, jours=jours, ids=ids, menus=menus(), lignes=lignes,
                                                         cout=int(round(cout)), sans_prix=[l["vivre"] for l in lignes if not l["pu"] and l["manque"] > 0]))

    # ------------------------------------------------------------------------- rapport
    def periode():
        a = jour(request.args.get("du")) or date(date.today().year if date.today().month >= 9 else date.today().year - 1, 9, 1)
        b = jour(request.args.get("au")) or date.today()
        return a, b

    def donnees_rapport(a, b):
        p = params()
        vd = {v["id"]: dict(v) for v in q("SELECT * FROM cantine_vivres WHERE ecole_id=?", (H.eco(),))}
        regs = q("SELECT * FROM cantine_registre WHERE ecole_id=? AND valide=1 AND date BETWEEN ? AND ? ORDER BY date",
                 (H.eco(), a.isoformat(), b.isoformat()))
        conso = {}
        for r in regs:
            m = menu_par_id(r["menu_id"]) if r["menu_id"] else None
            if not m:
                continue
            for vid, (qt, u, _c) in consommation(m["comp"], m["rat"], p["rations"], r["repas_servis"] or 0, vd).items():
                conso[vid] = conso.get(vid, 0) + qt
        solde, tr, td, rec, dep = solde_info(a.isoformat(), b.isoformat())
        solde_total = solde_info(None, b.isoformat())[0]
        return {"jours": len(regs), "repas": sum(r["repas_servis"] or 0 for r in regs), "conso": conso, "vd": vd, "recettes": tr,
                "depenses": td, "dep": dep, "solde": solde_total, "p": p}

    @app.route("/cantine/espace/rapport")
    @H.connexion_requise("cantine")
    def cantine_hub_rapport():
        a, b = periode()
        return render_template("cantine_hub.html", **ctx("rapport", a=a, b=b, r=donnees_rapport(a, b)))

    def lignes_rapport(r):
        return [[r["vd"][vid]["nom"], S.qte(qt), r["vd"][vid]["unite"]] for vid, qt in sorted(r["conso"].items(), key=lambda x: r["vd"][x[0]]["nom"])]

    @app.route("/cantine/espace/rapport.pdf")
    @H.connexion_requise("cantine")
    def cantine_hub_rapport_pdf():
        a, b = periode()
        r = donnees_rapport(a, b)
        v = identite()
        pdf = H.pdfs.document_tableau(
            "RAPPORT DE LA CANTINE SCOLAIRE", ["Vivre consommé", "Quantité", "Unité"], lignes_rapport(r) or [["Aucune consommation validée", "", ""]],
            sous_titre=f"Du {a.strftime('%d/%m/%Y')} au {b.strftime('%d/%m/%Y')}",
            infos=[("École", v.get("ecole")), ("Jours de cantine validés", r["jours"]), ("Repas servis", milliers(r["repas"])),
                   ("Recettes (FCFA)", milliers(r["recettes"])), ("Dépenses (FCFA)", milliers(r["depenses"])),
                   ("Solde de la cantine (FCFA)", milliers(r["solde"]))],
            infos_haut=[("DDEMP", v.get("ddemp")), ("CS", v.get("cs")), ("ÉCOLE", v.get("ecole"))],
            largeurs=[60, 20, 20], signatures=signatures(),
            notes_bas=["Seuls les jours validés au registre et les dépenses validées sont comptés."])
        return H.pdf_reponse(pdf, f"rapport_cantine_{b.isoformat()}.pdf")

    @app.route("/cantine/espace/rapport.xlsx")
    @H.connexion_requise("cantine")
    def cantine_hub_rapport_xlsx():
        a, b = periode()
        r = donnees_rapport(a, b)
        v = identite()
        try:
            return H.xlsx.reponse_classeur(f"rapport_cantine_{b.isoformat()}.xlsx", [
                ("Consommations", ["Vivre", "Quantité", "Unité"], [[x[0], float(x[1].replace(",", ".").replace(" ", "") or 0) if x[1] else 0, x[2]] for x in lignes_rapport(r)],
                 {"titre_haut": [f"{v.get('ecole') or ''} — Rapport de la cantine", f"Du {a.strftime('%d/%m/%Y')} au {b.strftime('%d/%m/%Y')}"]}),
                ("Dépenses", ["Date", "Nature", "Montant (FCFA)", "Justificatif"], [[d["date"], d["nature"], d["montant"], d["justificatif"] or ""] for d in r["dep"]], {}),
                ("Synthèse", ["Rubrique", "Valeur"], [["Jours de cantine", r["jours"]], ["Repas servis", r["repas"]], ["Recettes", r["recettes"]],
                                                       ["Dépenses", r["depenses"]], ["Solde", r["solde"]]], {})])
        except H.xlsx.ExcelIndisponible as e:
            flash(str(e), "danger")
            return redirect(url_for("cantine_hub_rapport"))

    # ------------------------------------------------------------------------- jardin scolaire
    def amorcer_jardin():
        if not q("SELECT 1 FROM jardin_articles WHERE ecole_id=? LIMIT 1", (H.eco(),), un=True):
            for cat, noms in ARTICLES_JARDIN.items():
                for n in noms:
                    ex("INSERT OR IGNORE INTO jardin_articles (ecole_id, categorie, nom) VALUES (?,?,?)", (H.eco(), cat, n))

    def mouvement_jardin(rid, culture, qt, vid, d):
        ex("DELETE FROM cantine_stock_mouvements WHERE ecole_id=? AND bon_numero=?", (H.eco(), f"JARDIN:{rid}"))
        if qt and qt > 0 and vid:
            ex("""INSERT INTO cantine_stock_mouvements (ecole_id, vivre_id, annee, date, type, quantite, qualite, origine, bon_numero, observations,
                  cree_par, cree_le, maj) VALUES (?,?,?,?,'entree',?,'bonne','Jardin scolaire',?,?,?,?,?)""",
               (H.eco(), vid, R.annee_de(jour(d)), d, qt, f"JARDIN:{rid}", f"Récolte : {culture}", g.user["id"], H.maintenant(), H.maintenant()))

    def vivre_legume(culture):
        c = culture.lower()
        for nom in (("Légumes crincrin",) if "crincrin" in c else ("Légumes feuilles", "Légumes crincrin")):
            v = vivre_par_nom(nom)
            if v:
                return v
        return None

    @app.route("/cantine/espace/jardin", methods=["GET", "POST"])
    @app.route("/cantine/espace/jardin/<onglet>", methods=["GET", "POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_jardin(onglet="dotations"):
        amorcer_jardin()
        sous = ["dotations", "production", "conseiller", "rapport"]
        if onglet not in sous:
            abort(404)
        csous = request.args.get("c", "aujourdhui")
        if request.method == "POST":
            exiger()
            f = request.form
            act = f.get("action")
            if act == "article":
                a = q("SELECT * FROM jardin_articles WHERE id=? AND ecole_id=?", (f.get("id", type=int), H.eco()), un=True)
                x = reel(f.get("quantite"), 1_000_000)
                if a and x and x > 0:
                    col = "recu" if f.get("sens") == "recu" else "sorti"
                    ex(f"UPDATE jardin_articles SET {col}={col}+? WHERE id=?", (x, a["id"]))
                    flash(f"{a['nom']} : {'reçu' if col == 'recu' else 'sorti'} +{S.qte(x)}.", "success")
                else:
                    flash("Quantité invalide.", "danger")
            elif act == "article_nouveau":
                nom, cat = (f.get("nom") or "").strip()[:60], f.get("categorie")
                if nom and cat in LIB_ARTICLES:
                    ex("INSERT OR IGNORE INTO jardin_articles (ecole_id, categorie, nom) VALUES (?,?,?)", (H.eco(), cat, nom))
                    flash("Article ajouté.", "success")
            elif act == "recolte":
                d, qt = jour(f.get("date")), reel(f.get("quantite"))
                cult = (f.get("culture") or "").strip()[:60]
                us = {k: (reel(f.get(k)) or 0) for k in ("u_cantine", "u_vente", "u_don", "u_perte")}
                if not d or not qt or qt <= 0 or not cult:
                    flash("Date, culture et quantité (kg) sont obligatoires.", "danger")
                elif sum(us.values()) > qt + 1e-9:
                    flash("Le total utilisé dépasse la quantité récoltée.", "danger")
                else:
                    vid = f.get("vivre_id", type=int)
                    v = q("SELECT * FROM cantine_vivres WHERE id=? AND ecole_id=?", (vid, H.eco()), un=True) if vid else vivre_legume(cult)
                    rid = ex("""INSERT INTO jardin_recoltes (ecole_id, date, culture, quantite, pesee, u_cantine, u_vente, u_don, u_perte, vivre_id, maj)
                                VALUES (?,?,?,?,?,?,?,?,?,?,?)""", (H.eco(), d.isoformat(), cult, qt, (f.get("pesee") or "")[:40], us["u_cantine"], us["u_vente"],
                                                                      us["u_don"], us["u_perte"], v["id"] if v else None, H.maintenant()))
                    if us["u_cantine"] and v:
                        mouvement_jardin(rid, cult, us["u_cantine"], v["id"], d.isoformat())
                        flash(f"Récolte enregistrée : {S.qte(us['u_cantine'])} kg ajoutés au stock « {v['nom']} » de la cantine.", "success")
                    else:
                        flash("Récolte enregistrée." + (" Aucun vivre « légumes » : créez-le dans le stock pour alimenter la cantine." if us["u_cantine"] else ""), "success")
            elif act == "recolte_supprimer":
                rid = f.get("id", type=int)
                ex("DELETE FROM cantine_stock_mouvements WHERE ecole_id=? AND bon_numero=?", (H.eco(), f"JARDIN:{rid}"))
                ex("DELETE FROM jardin_recoltes WHERE id=? AND ecole_id=?", (rid, H.eco()))
            elif act == "culture":
                d, c = jour(f.get("date_semis")), f.get("culture")
                if d and c in CULTURES:
                    ex("INSERT INTO jardin_cultures (ecole_id, culture, date_semis, surface, classe, maj) VALUES (?,?,?,?,?,?)",
                       (H.eco(), c, d.isoformat(), (f.get("surface") or "")[:30], (f.get("classe") or "")[:30], H.maintenant()))
                    flash("Culture ajoutée au suivi.", "success")
                else:
                    flash("Choisissez une culture et une date de semis.", "danger")
            elif act == "culture_supprimer":
                ex("DELETE FROM jardin_cultures WHERE id=? AND ecole_id=?", (f.get("id", type=int), H.eco()))
            return redirect(url_for("cantine_hub_jardin", onglet=onglet, c=csous))
        arts = {c: q("SELECT * FROM jardin_articles WHERE ecole_id=? AND categorie=? ORDER BY nom", (H.eco(), c)) for c in LIB_ARTICLES}
        recoltes = q("SELECT * FROM jardin_recoltes WHERE ecole_id=? ORDER BY date DESC, id DESC", (H.eco(),))
        cultures = [dict(c) for c in q("SELECT * FROM jardin_cultures WHERE ecole_id=? ORDER BY date_semis DESC", (H.eco(),))]
        for c in cultures:
            c["repiquage"], c["recolte"] = dates_culture(c["culture"], jour(c["date_semis"]))
        auj = date.today()
        return render_template("cantine_hub.html", **ctx("jardin", sous=onglet, csous=csous, arts=arts, LIB_ARTICLES=LIB_ARTICLES, recoltes=recoltes,
                                                         cultures=cultures, CULTURES=CULTURES, FICHES=FICHES, CALENDRIER=CALENDRIER,
                                                         TRAITEMENTS=TRAITEMENTS, ARROSAGE=ARROSAGE, TECHNIQUES=TECHNIQUES,
                                                         actions=actions_du_jour(cultures, auj), saison=saison(auj), vivres=vivres_actifs(),
                                                         UT=UTILISATIONS, periode=periode()))

    @app.route("/cantine/espace/jardin/rapport.pdf")
    @H.connexion_requise("cantine")
    def cantine_hub_jardin_pdf():
        amorcer_jardin()
        a, b = periode()
        v = identite()
        rec = q("SELECT * FROM jardin_recoltes WHERE ecole_id=? AND date BETWEEN ? AND ? ORDER BY date", (H.eco(), a.isoformat(), b.isoformat()))
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
        st = getSampleStyleSheet()
        avant = []
        for cat, lib in LIB_ARTICLES.items():
            rows = [["Article", "Reçu", "Sorti", "En stock"]] + [[x["nom"], S.qte(x["recu"]), S.qte(x["sorti"]), S.qte(x["recu"] - x["sorti"])]
                                                                for x in q("SELECT * FROM jardin_articles WHERE ecole_id=? AND categorie=? ORDER BY nom", (H.eco(), cat))]
            t = Table(rows, repeatRows=1)
            t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .4, "#999999"), ("BACKGROUND", (0, 0), (-1, 0), "#E3EDE6"), ("FONTSIZE", (0, 0), (-1, -1), 8)]))
            avant += [Paragraph(f"<b>{lib}</b>", st["Heading4"]), t, Spacer(1, 8)]
        lignes = [[x["date"], x["culture"], S.qte(x["quantite"]), S.qte(x["u_cantine"]), S.qte(x["u_vente"]), S.qte(x["u_don"]), S.qte(x["u_perte"]),
                   S.qte(x["quantite"] - x["u_cantine"] - x["u_vente"] - x["u_don"] - x["u_perte"])] for x in rec]
        pdf = H.pdfs.document_tableau(
            "RAPPORT JARDIN SCOLAIRE",
            ["Date", "Culture", "Récolte (kg)", "Cantine", "Vente", "Don", "Perte", "Restant"],
            lignes or [["", "Aucune production enregistrée", "", "", "", "", "", ""]],
            sous_titre=f"Du {a.strftime('%d/%m/%Y')} au {b.strftime('%d/%m/%Y')}",
            infos=[("École", v.get("ecole")), ("Période", f"{a.strftime('%d/%m/%Y')} – {b.strftime('%d/%m/%Y')}")],
            infos_haut=[("DDEMP", v.get("ddemp")), ("CS", v.get("cs")), ("ÉCOLE", v.get("ecole"))],
            avant=avant, signatures=[(signatures()[1][0], signatures()[1][1], signatures()[1][2], True)],
            notes_bas=["JARDIN SCOLAIRE JAY APP"])
        return H.pdf_reponse(pdf, f"rapport_jardin_{b.isoformat()}.pdf")

    # ------------------------------------------------------------------------- sauvegarde / restauration JSON (v2.9.80)
    TABLES_SAUVEGARDE = ["cantine_vivres", "cantine_menus", "cantine_registre", "jardin_recoltes", "cantine_stock_mouvements",
                         "cantine_depenses", "cantine_recettes", "cantine_effectifs_manuels", "jardin_articles", "jardin_cultures"]

    def colonnes(table):
        return [r["name"] for r in q(f"PRAGMA table_info({table})")]

    @app.route("/cantine/espace/sauvegarde.json")
    @H.connexion_requise("cantine")
    def cantine_hub_sauvegarde():
        """Export JSON de toute la cantine et du jardin de l'école (documents scannés exclus) : copie de sécurité du vendredi."""
        tables = {}
        for t in TABLES_SAUVEGARDE:
            lignes = []
            for r in q(f"SELECT * FROM {t} WHERE ecole_id=?", (H.eco(),)):
                lignes.append({k: r[k] for k in r.keys() if k != "ecole_id"})
            tables[t] = lignes
        corps = {"format": "scolaris-cantine", "version": 1, "exporte_le": datetime.now().isoformat(timespec="seconds"),
                 "parametres": params(), "tables": tables}
        return Response(json.dumps(corps, ensure_ascii=False, indent=1), mimetype="application/json",
                        headers={"Content-Disposition": f"attachment; filename=sauvegarde_cantine_{date.today().isoformat()}.json"})

    @app.route("/cantine/espace/sauvegarde/importer", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_sauvegarde_importer():
        if not est_directeur():
            abort(403)
        if not request.form.get("confirmer"):
            flash("Cochez la case de confirmation : la restauration remplace les données actuelles de la cantine et du jardin.", "danger")
            return redirect(url_for("cantine_hub_parametres"))
        fic = request.files.get("fichier")
        try:
            doc = json.loads(fic.read().decode("utf-8")) if fic else None
        except (ValueError, UnicodeDecodeError):
            doc = None
        if (not isinstance(doc, dict) or doc.get("format") != "scolaris-cantine" or doc.get("version") != 1
                or not isinstance(doc.get("tables"), dict)):
            flash("Fichier invalide : choisissez une sauvegarde JSON exportée depuis l'espace cantine.", "danger")
            return redirect(url_for("cantine_hub_parametres"))
        tabs = doc["tables"]
        for t in TABLES_SAUVEGARDE:
            if t in tabs and not (isinstance(tabs[t], list) and all(isinstance(x, dict) for x in tabs[t])):
                flash("Fichier invalide : tableau « %s » illisible." % t, "danger")
                return redirect(url_for("cantine_hub_parametres"))
        eco = H.eco()
        for t in reversed(TABLES_SAUVEGARDE):
            ex(f"DELETE FROM {t} WHERE ecole_id=?", (eco,))
        cartes = {"cantine_vivres": {}, "cantine_menus": {}, "jardin_recoltes": {}}
        nb = 0
        for t in TABLES_SAUVEGARDE:
            cols = [c for c in colonnes(t) if c not in ("id", "ecole_id")]
            for lg in tabs.get(t) or []:
                v = {c: lg.get(c) for c in cols if c in lg}
                if "menu_id" in v:
                    v["menu_id"] = cartes["cantine_menus"].get(lg.get("menu_id"))
                if "vivre_id" in v:
                    v["vivre_id"] = cartes["cantine_vivres"].get(lg.get("vivre_id"))
                    if v["vivre_id"] is None and t == "cantine_stock_mouvements":
                        continue
                for c in ("depense_id", "scan_id", "cree_par"):
                    if c in v:
                        v[c] = None
                if t == "cantine_stock_mouvements" and str(v.get("bon_numero") or "").startswith("JARDIN:"):
                    nv = cartes["jardin_recoltes"].get(int(str(v["bon_numero"]).split(":")[1] or 0)) if str(v["bon_numero"]).split(":")[1].isdigit() else None
                    v["bon_numero"] = f"JARDIN:{nv}" if nv else None
                noms = ["ecole_id"] + list(v.keys())
                nid = ex(f"INSERT INTO {t} ({', '.join(noms)}) VALUES ({', '.join('?' * len(noms))})", [eco] + [v[c] for c in v])
                if t in cartes and lg.get("id") is not None:
                    cartes[t][lg["id"]] = nid
                nb += 1
        p = doc.get("parametres")
        if isinstance(p, dict):
            H.doc_ecrire(cle_params(), {k: p[k] for k in ("prix_repas", "solde_initial", "rations", "conges", "annee") if k in p})
        flash(f"Restauration terminée : {nb} enregistrements rétablis.", "success")
        return redirect(url_for("cantine_hub_parametres"))

    # ------------------------------------------------------------------------- paramètres
    @app.route("/cantine/espace/parametres", methods=["GET", "POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_parametres():
        p = params()
        if request.method == "POST":
            exiger()
            f = request.form
            act = f.get("action", "params")
            if act == "conge":
                a, b = jour(f.get("debut")), jour(f.get("fin"))
                lib = (f.get("libelle") or "").strip()[:60]
                if a and b and a <= b and lib:
                    p["conges"].append({"libelle": lib, "debut": a.isoformat(), "fin": b.isoformat()})
                    flash("Congé ajouté.", "success")
                else:
                    flash("Libellé et dates (début ≤ fin) obligatoires.", "danger")
            elif act == "conge_supprimer":
                i = f.get("i", type=int)
                if i is not None and 0 <= i < len(p["conges"]):
                    p["conges"].pop(i)
            else:
                pr, si = entier(f.get("prix_repas"), 100000), entier(f.get("solde_initial"), 1_000_000_000)
                if pr is None or si is None:
                    flash("Prix du repas et solde initial : nombres entiers (FCFA).", "danger")
                    return redirect(url_for("cantine_hub_parametres"))
                p["prix_repas"], p["solde_initial"] = pr, si
                for c, _l, _d in CATEGORIES_RATION:
                    x = reel(f.get(f"r_{c}"), 2000)
                    if x is not None:
                        p["rations"][c] = x
                flash("Paramètres enregistrés.", "success")
            H.doc_ecrire(cle_params(), {k: p[k] for k in ("prix_repas", "solde_initial", "rations", "conges", "annee")})
            return redirect(url_for("cantine_hub_parametres"))
        return render_template("cantine_hub.html", **ctx("parametres", est_dir=est_directeur(), p=p, CATS=CATEGORIES_RATION, nb_scans=q(
            "SELECT COUNT(*) n FROM cantine_scans WHERE ecole_id=? AND supprime=0", (H.eco(),), un=True)["n"]))

    # ------------------------------------------------------------------------- caméra / scan
    def pdf_scan(titre, champs, images, v):
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.utils import ImageReader
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
        st = getSampleStyleSheet()
        tampon = f"{(v.get('ecole') or '').upper()} — scanné le {date.today().strftime('%d/%m/%Y')}"

        def filigrane(c, doc):
            c.saveState()
            c.setFont("Helvetica-Bold", 30)
            c.setFillGray(0.88)
            c.translate(A4[0] / 2, A4[1] / 2)
            c.rotate(35)
            c.drawCentredString(0, 0, (v.get("ecole") or "").upper()[:34])
            c.setFont("Helvetica", 9)
            c.setFillGray(0.4)
            c.rotate(-35)
            c.translate(-A4[0] / 2, -A4[1] / 2)
            c.drawString(36, 22, tampon)
            c.restoreState()
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=40, title=titre)
        corps = [Paragraph(f"<b>{(v.get('ecole') or '').upper()}</b>", st["Title"]), Paragraph(titre, st["Heading2"])]
        t = Table([[k, str(val)] for k, val in champs if str(val or "").strip()], colWidths=[130, 380])
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .4, "#999999"), ("FONTSIZE", (0, 0), (-1, -1), 9), ("BACKGROUND", (0, 0), (0, -1), "#EEF3EF")]))
        corps += [t, Spacer(1, 10)]
        for i, data in enumerate(images):
            if i:
                corps.append(PageBreak())
            ir = ImageReader(io.BytesIO(data))
            w, h = ir.getSize()
            k = min(510 / w, 650 / h)
            corps.append(RLImage(io.BytesIO(data), w * k, h * k))
        doc.build(corps, onFirstPage=filigrane, onLaterPages=filigrane)
        return buf.getvalue()

    def decode_image(url):
        import base64
        if not url.startswith("data:image/"):
            raise ValueError("image invalide")
        return base64.b64decode(url.split(",", 1)[1])

    @app.route("/cantine/espace/scans")
    @H.connexion_requise("cantine")
    def cantine_hub_scans():
        liste = q("""SELECT id, type, destination, date_doc, date_scan, titre, item, quantite, unite, montant, nb_pages, fichier_nom, saisi_par, valide
                     FROM cantine_scans WHERE ecole_id=? AND supprime=0 ORDER BY id DESC""", (H.eco(),))
        return render_template("cantine_hub.html", **ctx("scans", liste=liste, est_dir=est_directeur()))

    @app.route("/cantine/espace/scans/nouveau")
    @H.connexion_requise("cantine")
    def cantine_hub_scan_nouveau():
        exiger()
        return render_template("cantine_hub.html", **ctx("scan_nouveau", TYPES=TYPES_SCAN, vivres=vivres_actifs(), NATURES=NATURES_DEPENSE))

    @app.route("/cantine/espace/scans/enregistrer", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_scan_enregistrer():
        exiger()
        j = request.get_json(silent=True) or {}
        typ = j.get("type") if j.get("type") in TYPES_SCAN else "Autre"
        pages = j.get("pages") or []
        if not pages or len(pages) > 10:
            return {"ok": False, "erreur": "Ajoutez de 1 à 10 pages."}, 400
        try:
            images = [decode_image(x) for x in pages]
        except Exception:  # noqa: BLE001
            return {"ok": False, "erreur": "Image illisible."}, 400
        d = jour(j.get("date")) or date.today()
        item = (j.get("item") or "").strip()[:80]
        qt = reel(j.get("quantite"))
        unite = (j.get("unite") or "").strip()[:20]
        montant = entier(j.get("montant"))
        titre = (j.get("titre") or f"{typ} - {item or 'document'} - {d.strftime('%d/%m/%Y')}").strip()[:140]
        v = identite()
        champs = [("Type de document", typ), ("Date du document", d.strftime("%d/%m/%Y")), ("Item / culture", item), ("Quantité", f"{S.qte(qt)} {unite}" if qt else ""),
                  ("Montant (FCFA)", milliers(montant) if montant else ""), ("Saisi par", g.user["identifiant"]), ("Statut", "À valider par le Directeur"),
                  ("Observation", "Informations vérifiées à la main par l'utilisateur (aucune lecture automatique)")]
        pdf = pdf_scan(titre, champs, images, v)
        nom = f"{(v.get('ecole') or 'ecole').replace(' ', '-').replace(chr(39), '')}_{typ.replace(' ', '-')}_{item.replace(' ', '-') or 'doc'}_{d.isoformat()}.pdf"
        sid = ex("""INSERT INTO cantine_scans (ecole_id, type, destination, date_doc, date_scan, titre, item, quantite, unite, montant, nb_pages, fichier,
                    fichier_nom, fichier_type, saisi_par, valide) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0)""",
                 (H.eco(), typ, DEST_SCAN[typ], d.isoformat(), H.maintenant(), titre, item, qt, unite, montant, len(images), pdf, nom, "application/pdf",
                  g.user["identifiant"]))
        if typ == "Dépense" and montant:
            ex("INSERT INTO cantine_depenses (ecole_id, date, nature, montant, justificatif, scan_id, valide, cree_par, maj) VALUES (?,?,?,?,?,?,0,?,?)",
               (H.eco(), d.isoformat(), (j.get("nature") if j.get("nature") in NATURES_DEPENSE else "Autre"), montant, f"Preuve scannée n°{sid}", sid,
                g.user["identifiant"], H.maintenant()))
        H.journal("cantine_scan", f"{typ} {titre}")
        return {"ok": True, "id": sid, "pdf": url_for("cantine_hub_scan_fichier", sid=sid)}

    @app.route("/cantine/espace/scans/televerser", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_scan_televerser():
        exiger()
        f = request.files.get("fichier")
        if not f or not f.filename.lower().endswith((".pdf", ".xlsx", ".xls", ".csv")):
            flash("Choisissez un fichier PDF ou Excel.", "danger")
            return redirect(url_for("cantine_hub_scans"))
        data = f.read()
        typ = request.form.get("type") if request.form.get("type") in TYPES_SCAN else "Autre"
        ex("""INSERT INTO cantine_scans (ecole_id, type, destination, date_doc, date_scan, titre, nb_pages, fichier, fichier_nom, fichier_type, saisi_par, valide)
              VALUES (?,?,?,?,?,?,0,?,?,?,?,0)""", (H.eco(), typ, DEST_SCAN[typ], date.today().isoformat(), H.maintenant(), f.filename[:120], data,
                                                    f.filename[:120], f.mimetype, g.user["identifiant"]))
        flash("Fichier ajouté aux documents.", "success")
        return redirect(url_for("cantine_hub_scans"))

    @app.route("/cantine/espace/scans/<int:sid>/fichier")
    @H.connexion_requise("cantine")
    def cantine_hub_scan_fichier(sid):
        s = q("SELECT * FROM cantine_scans WHERE id=? AND ecole_id=? AND supprime=0", (sid, H.eco()), un=True)
        if not s:
            abort(404)
        return Response(s["fichier"], mimetype=s["fichier_type"] or "application/octet-stream",
                        headers={"Content-Disposition": f"inline; filename={s['fichier_nom'] or 'document.pdf'}"})

    @app.route("/cantine/espace/scans/<int:sid>/valider", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_scan_valider(sid):
        if not est_directeur():
            abort(403)
        s = q("SELECT * FROM cantine_scans WHERE id=? AND ecole_id=? AND supprime=0", (sid, H.eco()), un=True)
        if not s or s["valide"]:
            abort(404)
        ex("UPDATE cantine_scans SET valide=1, valide_par=? WHERE id=?", (g.user["identifiant"], sid))
        ex("UPDATE cantine_depenses SET valide=1 WHERE ecole_id=? AND scan_id=?", (H.eco(), sid))
        msg = "Document validé."
        if s["type"] == "Dotation" and s["item"] and s["quantite"]:
            v = vivre_par_nom(s["item"])
            d = jour(s["date_doc"]) or date.today()
            if v and not q("SELECT 1 FROM cantine_stock_mouvements WHERE ecole_id=? AND bon_numero=?", (H.eco(), f"SCAN:{sid}"), un=True):
                ex("""INSERT INTO cantine_stock_mouvements (ecole_id, vivre_id, annee, date, type, quantite, qualite, origine, bon_numero, observations,
                      cree_par, cree_le, maj) VALUES (?,?,?,?,'entree',?,'bonne','Scan',?,?,?,?,?)""",
                   (H.eco(), v["id"], R.annee_de(d), d.isoformat(), s["quantite"], f"SCAN:{sid}", s["titre"], g.user["id"], H.maintenant(), H.maintenant()))
                msg += f" Stock : +{S.qte(s['quantite'])} {v['unite']} de {v['nom']}."
            elif not v:
                msg += " Vivre introuvable dans le stock : ajoutez la dotation à la main."
        flash(msg, "success")
        return redirect(url_for("cantine_hub_scans"))

    @app.route("/cantine/espace/scans/<int:sid>/supprimer", methods=["POST"])
    @H.connexion_requise("cantine")
    def cantine_hub_scan_supprimer(sid):
        exiger()
        ex("UPDATE cantine_scans SET supprime=1 WHERE id=? AND ecole_id=?", (sid, H.eco()))
        flash("Document supprimé : la saisie liée est conservée avec la mention « Preuve supprimée ».", "success")
        return redirect(url_for("cantine_hub_scans"))

    @app.route("/cantine/espace/scans.xlsx")
    @H.connexion_requise("cantine")
    def cantine_hub_scans_xlsx():
        types = {"Dotations": ("Dotation", "Dotation jardin"), "Journal": ("Journal",), "Dépenses": ("Dépense",), "Production-Jardin": ("Récolte",), "Autres": ("Autre",)}
        feuilles = []
        for feuille, tp in types.items():
            rows = q(f"""SELECT * FROM cantine_scans WHERE ecole_id=? AND supprime=0 AND type IN ({','.join('?' * len(tp))}) ORDER BY id""", (H.eco(), *tp))
            feuilles.append((feuille, ["Date", "Type", "Item / Culture", "Quantité", "Unité", "Montant (FCFA)", "Fichier PDF lié", "Validé par", "Date de scan"],
                             [[r["date_doc"], r["type"], r["item"] or "", r["quantite"] or "", r["unite"] or "", r["montant"] or "", r["fichier_nom"] or "",
                               r["valide_par"] or "", (r["date_scan"] or "")[:10]] for r in rows], {}))
        try:
            return H.xlsx.reponse_classeur(f"documents_cantine_{date.today().isoformat()}.xlsx", feuilles)
        except H.xlsx.ExcelIndisponible as e:
            flash(str(e), "danger")
            return redirect(url_for("cantine_hub_scans"))
