# -*- coding: utf-8 -*-
"""v2.9.43 — « Les effectifs » (applications Circonscription scolaire et DDEMP) : tableau de la circonscription scolaire
puis de chaque zone pédagogique, sur le modèle des états de la zone pédagogique (Direction Départementale des
Enseignements Maternel et Primaire).

* Apprenants : écoles maternelles (petits, grands, ensemble), écoles primaires (CI … CM2, ensemble), ensemble EM + EP ;
  public / privé / total (public + privé), garçons / filles / total.
* Enseignants : FE, ACDPE, AME, ACDPCTD (AME), autres ; public / privé / total ; hommes / femmes / total.
* Les chiffres viennent des fiches et paquets déjà transmis par les écoles (mêmes sources que « Effectifs »). Chaque case
  de saisie (classe, catégorie) peut être CORRIGÉE à la main : la correction est enregistrée (jur_cs_sections) et les totaux
  se recalculent. Une ligne « non ventilé » reprend l'effectif total d'une école dont le détail par classe n'est pas connu.
* Export Excel (?export=xlsx) ; PDF et Word par la barre habituelle (/exporter.pdf, /exporter.docx).
Les tableaux existants ne sont pas modifiés. Conception : Maître Aimé FACHOLA"""
from flask import abort, jsonify, render_template, request

import config
import m_juridiction as J
import a_tableau as T
import a_effectifs as A

CLS = list(A.COURS)
CATS = [("FE", "Fonctionnaires de l'État (FE)"), ("ACDPE", "ACDPE"), ("ACDPCTD", "ACDPCTD (AME)"),
        ("AUTRE", "Autres (éducateurs, privés, autres)")]
SECT = ("pub", "pri", "tot")
LIB_SECT = {"pub": "Public", "pri": "Privé", "tot": "Total (public + privé)"}
SX_E, SX_P = ("g", "f", "t"), ("h", "f", "x", "t")   # x : sexe non renseigné (NR)
SECTION_DB = "tab_effectifs"


def cat_tab(p):
    """FE, ACDPE, AME et ACDPCTD (AME) sont comptés à part ; tout le reste (éducateurs, privés…) en « autres »."""
    c = str(p.get("categorie") or "").upper().replace("-", "").replace(" ", "")
    if c.startswith("ACDPCTD") or c == "AME":      # v2.9.44 : une seule catégorie sur la fiche (les AME y sont rangés en attendant)
        return "ACDPCTD"
    return c if c in ("FE", "ACDPE") else "AUTRE"


# ------------------------------------------------------------------------------------------------ chiffres calculés
def chiffres_base(lignes, pers):
    """{'e.pub.CI.g': 12, 'p.pri.FE.h': 2, 'p.pub.FE.x': 1 …} (x = sexe non renseigné)."""
    b = {}

    def add(k, v):
        if v:
            b[k] = b.get(k, 0) + int(v)
    secteur_de = {}
    for l in lignes:
        s = "pri" if l.get("secteur") == "prive" else "pub"
        secteur_de[l["id"]] = s
        e = l.get("eff") or {}
        gt, ft = int(e.get("g") or 0), int(e.get("f") or 0)
        sg = sf = 0
        if l.get("type") == "EP":
            rep = A.ages_ecole(l)
            for c in CLS:
                g = sum(rep[k][c][0] for k in rep)
                f = sum(rep[k][c][1] for k in rep)
                add(f"e.{s}.{c}.g", g)
                add(f"e.{s}.{c}.f", f)
                sg += g
                sf += f
            nv = "NVP"
        else:
            m = A.mat_ecole(l)
            for c in A.SECS:
                add(f"e.{s}.{c}.g", m["rec"][c][0])
                add(f"e.{s}.{c}.f", m["rec"][c][1])
                sg += m["rec"][c][0]
                sf += m["rec"][c][1]
            nv = "NVM"
        add(f"e.{s}.{nv}.g", max(0, gt - sg))
        add(f"e.{s}.{nv}.f", max(0, ft - sf))
    for p in pers:
        if p.get("actif") is False:
            continue
        s = secteur_de.get(p.get("ecole_id"))
        if s is None or (p.get("role") or "") not in ("enseignant", "adjoint", "directeur"):
            continue
        add(f"p.{s}.{cat_tab(p)}.{A.sexe(p) or 'x'}", 1)
    return b


def modele(bloc, avec_nv):
    """Lignes du tableau : leaf = case de saisie ; sum = somme de lignes ; grp = intitulé de groupe."""
    if bloc == "e":
        L = [{"kind": "grp", "l": "Écoles maternelles"}, {"k": "SP", "l": "Petits (section des petits)", "kind": "leaf"},
             {"k": "SG", "l": "Grands (section des grands)", "kind": "leaf"}]
        if avec_nv:
            L.append({"k": "NVM", "l": "Non ventilé par section", "kind": "leaf"})
        L.append({"k": "EM", "l": "Ensemble des écoles maternelles", "kind": "sum", "enf": ["SP", "SG"] + (["NVM"] if avec_nv else [])})
        L.append({"kind": "grp", "l": "Écoles primaires"})
        L += [{"k": c, "l": c, "kind": "leaf"} for c in CLS]
        if avec_nv:
            L.append({"k": "NVP", "l": "Non ventilé par classe", "kind": "leaf"})
        L.append({"k": "EP", "l": "Ensemble des écoles primaires", "kind": "sum", "enf": CLS + (["NVP"] if avec_nv else [])})
        L.append({"k": "ALL", "l": "Ensemble EM + EP", "kind": "sum", "enf": ["EM", "EP"]})
        return L
    L = [{"k": k, "l": l, "kind": "leaf"} for k, l in CATS]
    L.append({"k": "ENS", "l": "Ensemble des enseignants", "kind": "sum", "enf": [k for k, _ in CATS]})
    return L


def construire(bloc, base, corr, avec_nv):
    """Lignes prêtes à afficher, avec pour chaque case : id, valeur, modifiable, formule (somme d'autres cases)."""
    M = modele(bloc, avec_nv)
    idx = {r["k"]: r for r in M if r.get("k")}
    sxs = SX_E if bloc == "e" else SX_P
    memo = {}

    def v(s, k, x):
        i = f"{bloc}.{s}.{k}.{x}"
        if i in memo:
            return memo[i]
        if s == "tot":
            r = v("pub", k, x) + v("pri", k, x)
        else:
            row = idx[k]
            if row["kind"] == "sum":
                r = sum(v(s, c, x) for c in row["enf"])
            elif x == "t":
                r = sum(v(s, k, y) for y in sxs[:-1])
            else:
                r = int(corr.get(i, base.get(i, 0)) or 0)
        memo[i] = r
        return r
    out = []
    for r in M:
        if r["kind"] == "grp":
            out.append({"grp": True, "l": r["l"]})
            continue
        cells = []
        for s in SECT:
            for x in sxs:
                i = f"{bloc}.{s}.{r['k']}.{x}"
                c = {"id": i, "v": v(s, r["k"], x), "edit": False, "sum": None, "k": 0, "base": None}
                if s == "tot":
                    c["sum"] = [f"{bloc}.pub.{r['k']}.{x}", f"{bloc}.pri.{r['k']}.{x}"]
                elif r["kind"] == "sum":
                    c["sum"] = [f"{bloc}.{s}.{ch}.{x}" for ch in r["enf"]]
                elif x == "t":
                    c["sum"] = [f"{bloc}.{s}.{r['k']}.{y}" for y in sxs[:-1]]
                else:
                    c["edit"] = True
                    c["base"] = int(base.get(i, 0))
                    c["corrige"] = c["v"] != c["base"]
                cells.append(c)
        out.append({"l": r["l"], "kind": r["kind"], "cells": cells})
    return out


# ------------------------------------------------------------------------------------------------ page
def _nom(x):
    t = str(x or "").title()
    return "Pobè" if t == "Pobe" else t


def _roman(n):
    R = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]
    return R[n] if 0 < n < len(R) else str(n)


def _titre_zone(nom):
    import re
    m = re.search(r"(\d+)", nom or "")
    return f"Zone pédagogique N°{_roman(int(m.group(1)))}" if m else (nom or "Zone pédagogique")


def sections_page(flt):
    """Section d'ensemble (circonscription / zone / département) puis une section par zone (ou par CS pour la DDEMP)."""
    lignes = T.donnees(flt["annee"], flt["cs_id"], flt["zone_id"], None, None, None)
    pers = J.personnel(flt["annee"], cs_id=flt["cs_id"], zone_id=flt["zone_id"], inclure_agents=False)
    cs_id = flt["cs_id"] or 0
    stock = (J.cs_section(cs_id, SECTION_DB, flt["annee"]) or {})
    st = J.structure() or {}
    dep = (st.get("departement") or "").title()
    cs_nom = ""
    if flt["cs_id"]:
        c = J.cs_par_id(flt["cs_id"])
        cs_nom = _nom(c["nom"] if c else "")
    elif config.EDITION == "cs":
        c = J.cs_courante()
        cs_nom = _nom(c["nom"] if c else "")
    groupes = []
    if flt["zone_id"]:
        pass
    elif config.EDITION == "ddemp" and not flt["cs_id"]:
        for c in J.cs_liste():
            groupes.append(("c%d" % c["id"], f"Circonscription scolaire de {_nom(c['nom'])}", [l for l in lignes if l.get("cs_id") == c["id"]]))
    else:
        for z in J.zones(flt["cs_id"] or (J.cs_courante() or {}).get("id")):
            groupes.append(("z%d" % z["id"], _titre_zone(z["nom"]), [l for l in lignes if l.get("zone_id") == z["id"]]))
    if flt["zone_id"]:
        zz = next((z for z in flt["zones"] if z["id"] == flt["zone_id"]), None)
        tete = _titre_zone(zz["nom"]) if zz else "Zone pédagogique"
    elif config.EDITION == "ddemp" and not flt["cs_id"]:
        tete = "Ensemble des circonscriptions du département"
    else:
        tete = f"Circonscription scolaire{' de ' + cs_nom if cs_nom else ''}"
    todo = [("tot", tete, lignes)] + groupes
    ids_par_ecole = {}
    secs = []
    for cle, titre, lg in todo:
        ids = {l["id"] for l in lg}
        ps = [p for p in pers if p.get("ecole_id") in ids]
        base = chiffres_base(lg, ps)
        corr = {k: v for k, v in (stock.get(cle) or {}).items() if isinstance(v, int)}
        nv = any(base.get(f"e.{s}.{k}.{x}") for s in ("pub", "pri") for k in ("NVM", "NVP") for x in ("g", "f"))
        entete = ["RÉPUBLIQUE DU BÉNIN", "MINISTÈRE DES ENSEIGNEMENTS MATERNEL ET PRIMAIRE",
                  f"Direction Départementale des Enseignements Maternel et Primaire{' du ' + dep if dep else ''}",
                  f"Circonscription scolaire{' de ' + cs_nom if cs_nom else ''}"]
        if cle.startswith("z") or (cle == "tot" and flt["zone_id"]):
            entete.append(titre)
        entete.append(f"Année scolaire {flt['annee']}")
        secs.append({"cle": cle, "titre": titre, "ecoles": len(lg), "prives": sum(1 for l in lg if l.get("secteur") == "prive"),
                     "entete": entete, "e": construire("e", base, corr, nv), "p": construire("p", base, corr, nv), "corrige": bool(corr)})
    return secs, ids_par_ecole


def enregistrer(app, H):
    def garde():
        if not config.juridiction():
            abort(404)

    @app.route("/juridiction/tableau-effectifs")
    @H.connexion_requise()
    def jur_tab_effectifs():
        garde()
        flt = T.lire_filtres()
        secs, _ = sections_page(flt)
        args = T.args_filtres(flt)
        args = {k: v for k, v in args.items() if k in ("annee", "cs", "zone")}
        if request.args.get("export") == "xlsx":
            return _xlsx(H, flt, secs)
        return render_template("jur_tab_effectifs.html", flt=flt, secs=secs, args=args, SECT=SECT, LIB_SECT=LIB_SECT)

    @app.route("/juridiction/tableau-effectifs/enregistrer", methods=["POST"])
    @H.connexion_requise("jur_fiches")
    def jur_tab_effectifs_enregistrer():
        garde()
        d = request.get_json(silent=True) or {}
        annee = str(d.get("annee") or J.annee())
        cle = str(d.get("cle") or "")
        if not cle or len(cle) > 12:
            return jsonify(ok=False, erreurs=["Section inconnue."]), 400
        try:
            cs_id = int(d.get("cs") or 0)
        except (TypeError, ValueError):
            cs_id = 0
        if config.EDITION == "cs":
            c = J.cs_courante()
            cs_id = c["id"] if c else 0
        corr = {}
        for k, v in (d.get("corr") or {}).items():
            try:
                n = int(v)
            except (TypeError, ValueError):
                continue
            if str(k).startswith(("e.", "p.")) and 0 <= n <= 10 ** 7:
                corr[str(k)] = n
        stock = J.cs_section(cs_id, SECTION_DB, annee) or {}
        if corr:
            stock[cle] = corr
        else:
            stock.pop(cle, None)
        J.ecrire_cs_section(cs_id, SECTION_DB, stock, annee)
        H.journal("jur_tab_effectifs", f"{annee} {cle} : {len(corr)} correction(s)")
        return jsonify(ok=True, n=len(corr))


def _xlsx(H, flt, secs):
    ent = [f"Année scolaire {flt['annee']}"]
    cols = [f"{LIB_SECT[s].split(' (')[0]} – {x.upper()}" for s in SECT for x in ("G", "F", "T")]
    colp = [f"{LIB_SECT[s].split(' (')[0]} – {x}" for s in SECT for x in ("H", "F", "T")]   # sans la colonne NR
    haut = [config.ECOLE.get("nom", "") if hasattr(config, "ECOLE") else "", f"Les effectifs – {ent[0]}"]

    def lignes(bloc):
        out = []
        for S in secs:
            for r in S[bloc]:
                if r.get("grp"):
                    continue
                out.append([S["titre"], r["l"]] + [c["v"] for c in r["cells"] if not c["id"].endswith(".x")])
        return out
    feuilles = [("Apprenants", ["Niveau", "Rubrique"] + cols, lignes("e"), {"titre_haut": haut}),
                ("Enseignants", ["Niveau", "Rubrique"] + colp, lignes("p"), {"titre_haut": haut})]
    H.journal("jur_tab_effectifs", f"{flt['annee']} xlsx")
    return H.xlsx.reponse_classeur(f"effectifs_{flt['annee']}.xlsx", feuilles)
