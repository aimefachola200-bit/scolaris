# -*- coding: utf-8 -*-
"""v2.5.0 : « Ressources du secondaire » : banque d'épreuves nettoyée et sans doublon, thèmes d'exposés (4ᵉ → Tle), fiches de révision."""
import json
import os

import config
import ens_mode as EM
import agri_sec as AGRI
import epreuves_apc as AP
import exposes_canevas as CV
import fiches_sec as FS
import ressources_secondaire as R
from flask import abort, render_template, request

_BANQUE = None
AGRI.integrer()   # épreuves, fiches, exposés et révisions du lycée agricole ajoutés aux bibliothèques


def _lire_banque(nom):
    """v2.9.84 : lit static/<nom>.json.gz (compresse) ou, a defaut, static/<nom>.json."""
    import gzip
    import pdfs
    ici = os.path.dirname(os.path.abspath(__file__))
    p = pdfs.fichier_static(nom + ".json.gz")
    if p:
        with gzip.open(p, "rt", encoding="utf-8") as f:
            return json.load(f)
    p = pdfs.fichier_static(nom + ".json") or os.path.join(ici, "static", nom + ".json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _banque_brute():
    global _BANQUE
    if _BANQUE is None:
        import pdfs
        # v2.7.2 : sur Android, static/ est recopié hors du dossier des modules (dossier web) : on le cherche comme les autres fichiers
        p = pdfs.fichier_static("banque_secondaire.json") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "banque_secondaire.json")
        with open(p, encoding="utf-8") as f:
            _BANQUE = json.load(f)["epreuves"]
        # v2.9.52 : epreuves supplementaires (devoirs surveilles 2018-2022), fichier facultatif
        try:
            _BANQUE = _BANQUE + _lire_banque("banque_secondaire_2")["epreuves"]
        except (OSError, ValueError, KeyError):
            pass
        # v2.9.77 : epreuves supplementaires 3 (devoirs surveilles 2018-2022), fichier facultatif
        try:
            _BANQUE = _BANQUE + _lire_banque("banque_secondaire_3")["epreuves"]
        except (OSError, ValueError, KeyError):
            pass
        # v2.9.81 : epreuves supplementaires 4 (devoirs surveilles 2018-2022), fichier facultatif
        try:
            _BANQUE = _BANQUE + _lire_banque("banque_secondaire_4")["epreuves"]
        except (OSError, ValueError, KeyError):
            pass
        # v2.9.86 : epreuves supplementaires 5 (devoirs surveilles 2018-2025), fichier facultatif
        try:
            _BANQUE = _BANQUE + _lire_banque("banque_secondaire_5")["epreuves"]
        except (OSError, ValueError, KeyError):
            pass
        # v2.9.97 : epreuves supplementaires 6 (devoirs surveilles 2018-2024), fichier facultatif
        try:
            _BANQUE = _BANQUE + _lire_banque("banque_secondaire_6")["epreuves"]
        except (OSError, ValueError, KeyError):
            pass
        # v2.9.98 : epreuves supplementaires 7 (devoirs surveilles 2018-2023), fichier facultatif
        try:
            _BANQUE = _BANQUE + _lire_banque("banque_secondaire_7")["epreuves"]
        except (OSError, ValueError, KeyError):
            pass
        import banque_nettoyage as BN
        _BANQUE = BN.nettoyer_banque(_BANQUE)     # v2.9.48 : sans noms d'établissements, scindée par matière et par classe, rangée
        try:                                       # v2.9.88 : toilettage (en-tetes, ordre support/consignes, matiere, figures)
            import banque_toilettage as BT
            _BANQUE = BT.toiletter(_BANQUE)
        except Exception:  # noqa: BLE001      # en cas de souci on garde la banque nettoyee telle quelle
            pass
    return _BANQUE


import glob
import gzip
import hashlib
import threading

_VERROU_B = threading.Lock()
_NOMS_BANQUE = ["banque_secondaire", "banque_secondaire_2", "banque_secondaire_3", "banque_secondaire_4", "banque_secondaire_5", "banque_secondaire_6", "banque_secondaire_7"]


def _chemin_cache():
    """v2.9.86 : la banque nettoyee est gardee dans le dossier de donnees : le nettoyage (une dizaine de secondes) n'est fait qu'une fois."""
    import banque_nettoyage as BN
    import pdfs
    h = hashlib.sha1()
    for n in _NOMS_BANQUE:
        p = pdfs.fichier_static(n + ".json.gz") or pdfs.fichier_static(n + ".json")
        if p:
            h.update(("%s:%d;" % (n, os.path.getsize(p))).encode())
    for _m in (BN, __import__("banque_toilettage"), __import__("figures_banque"), __import__("banque_ordre")):
        try:
            h.update(("%d;" % os.path.getsize(_m.__file__)).encode())
        except OSError:
            pass
    return os.path.join(config.INSTANCE_DIR, "cache_banque_" + h.hexdigest()[:16] + ".json.gz")


def _lire_cache():
    try:
        with gzip.open(_chemin_cache(), "rt", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, list) and d else None
    except Exception:  # noqa: BLE001
        return None


def _ecrire_cache(b):
    try:
        p = _chemin_cache()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + "." + str(os.getpid()) + ".tmp"
        with gzip.open(tmp, "wt", encoding="utf-8", compresslevel=3) as f:
            json.dump(b, f, ensure_ascii=False)
        os.replace(tmp, p)
        for ancien in glob.glob(os.path.join(os.path.dirname(p), "cache_banque_*.json.gz")):
            if ancien != p:
                os.remove(ancien)
    except Exception:  # noqa: BLE001
        pass


def banque():
    global _BANQUE
    if _BANQUE is not None:
        return _BANQUE
    with _VERROU_B:
        if _BANQUE is not None:
            return _BANQUE
        c = _lire_cache()
        if c is not None:
            _BANQUE = c
            return _BANQUE
        try:
            r = _banque_brute()
        except OSError:          # edition sans banque (fichiers non embarques) : liste vide, pas d'erreur
            return []
        _ecrire_cache(r)
        return r


def _prechauffer():
    try:
        banque()
    except Exception:  # noqa: BLE001
        pass


_ORDRE_CLASSES = {"6e": 0, "5e": 1, "4e": 2, "3e": 3, "2nde": 4, "1ère": 5, "Tle": 6, "BEPC": 7, "BAC": 8}


def _rang(e):
    """Ordre d'affichage : par classe, puis matière, puis période."""
    return (_ORDRE_CLASSES.get(e.get("niveau"), 9), e.get("matiere", ""), e.get("periode", ""))


def enregistrer(app, H):
    if config.AUTONOME or getattr(__import__("sys"), "frozen", False):     # application installee : chauffe la banque en arriere-plan
        _t = threading.Timer(45, _prechauffer)
        _t.daemon = True
        _t.start()
    import epreuve_forme as EF
    app.template_filter("blocs_epreuve")(EF.blocs_epreuve)
    app.template_filter("texte_complet_ep")(EF.texte_complet)
    import figures as _FG
    from markupsafe import Markup
    app.jinja_env.globals["fig_html"] = lambda n, l, p: Markup(_FG.html(n, l, **dict(p)))

    def garde():
        if not EM.bibliotheque_ouverte():
            abort(404)

    @app.route("/ressources-secondaire")
    @H.connexion_requise("epreuves")
    def ress_sec():
        garde()
        vue = request.args.get("vue", "epreuves")
        niv, mat, qs = request.args.get("niveau", ""), request.args.get("matiere", ""), (request.args.get("q") or "").strip().lower()
        per, pers = request.args.get("periode", ""), []
        ep = banque()
        if vue == "exposes":
            lignes = [(i, e) for i, e in enumerate(R.EXPOSES) if (not mat or e[0] == mat) and (not niv or niv in _etendre(e[1])) and (not qs or qs in " ".join(e[:4]).lower())]
            mats = sorted({e[0] for e in R.EXPOSES})
        elif vue == "revisions":
            lignes = [(i, e) for i, e in enumerate(R.REVISIONS) if (not mat or e[0] == mat) and (not niv or e[1] == niv) and (not qs or qs in " ".join(e[:3]).lower())]
            mats = sorted({e[0] for e in R.REVISIONS})
        elif vue == "apc":
            lignes = [e for e in AP.EPREUVES if (not mat or e["matiere"] == mat) and (not niv or e["niveau"] == niv) and (not per or e.get("periode", "") == per) and (not qs or qs in (e["matiere"] + e["situation"]).lower())]
            lignes.sort(key=_rang)
            mats = sorted({e["matiere"] for e in AP.EPREUVES})
            pers = sorted({e.get("periode", "") for e in AP.EPREUVES} - {""})
        elif vue == "tp":
            lignes = [(i, t) for i, t in enumerate(AGRI.TP_LISTE) if (not mat or t["matiere"] == mat) and (not niv or t["niveau"] == niv) and (not qs or qs in (t["titre"] + t["matiere"]).lower())]
            mats = sorted({t["matiere"] for t in AGRI.TP_LISTE})
        elif vue == "fiches":
            lignes = [(i, f) for i, f in enumerate(FS.FICHES) if (not mat or f["matiere"] == mat) and (not niv or f["niveau"] == niv) and (not qs or qs in (f["titre"] + f["matiere"]).lower())]
            lignes.sort(key=lambda x: (x[1]["matiere"], x[1]["niveau"]))        # v2.7.1 : regroupées par matière puis par classe
            mats = sorted({f["matiere"] for f in FS.FICHES})
        else:
            vue = "epreuves"
            lignes = [e for e in ep if (not mat or e["matiere"] == mat) and (not niv or e["niveau"] == niv) and (not per or e.get("periode", "") == per) and (not qs or qs in (e["matiere"] + e["texte"]).lower())]
            lignes.sort(key=_rang)
            mats = sorted({e["matiere"] for e in ep})
            pers = sorted({e.get("periode", "") for e in ep} - {""})
        total = len(lignes)                                   # v3.0.1 : pages de 100 lignes (la liste de 4000 epreuves ralentissait le defilement)
        pages = max(1, (total + 99) // 100)
        pg = request.args.get("page", "1")
        pg = min(max(int(pg) if pg.isdigit() else 1, 1), pages)
        lignes = lignes[(pg - 1) * 100:pg * 100]
        return render_template("ress_sec.html", pg=pg, pages=pages, total=total, vue=vue, lignes=lignes, mats=mats, pers=pers, per=per, niveaux=["6e", "5e"] + R.NIVEAUX + ["BEPC", "BAC"], niv=niv, mat=mat, q=qs,
                               nb=dict(epreuves=len(ep), exposes=len(R.EXPOSES), revisions=len(R.REVISIONS), fiches=len(FS.FICHES), apc=len(AP.EPREUVES), tp=len(AGRI.TP_LISTE)))

    @app.route("/ressources-secondaire/epreuve/<int:i>")
    @H.connexion_requise("epreuves")
    def ress_sec_epreuve(i):
        garde()
        e = next((x for x in banque() if x["id"] == i), None)
        if not e:
            abort(404)
        return render_template("ress_sec_epreuve.html", e=e, ident=H.identification())

    @app.route("/ressources-secondaire/apc/<int:i>")
    @H.connexion_requise("epreuves")
    def ress_sec_apc(i):
        garde()
        if not 0 <= i < len(AP.EPREUVES):
            abort(404)
        return render_template("ress_sec_apc.html", e=AP.EPREUVES[i], grille=AP.GRILLE, corrige=request.args.get("corrige") == "1", ident=H.identification())

    @app.route("/ressources-secondaire/fiche/<int:i>")
    @H.connexion_requise("epreuves")
    def ress_sec_fiche(i):
        garde()
        if not 0 <= i < len(FS.FICHES):
            abort(404)
        return render_template("ress_sec_fiche.html", f=FS.FICHES[i], i=i, ident=H.identification())

    @app.route("/ressources-secondaire/tp/<int:i>")
    @H.connexion_requise("epreuves")
    def ress_sec_tp(i):
        garde()
        if not 0 <= i < len(AGRI.TP_LISTE):
            abort(404)
        return render_template("ress_sec_tp.html", t=AGRI.TP_LISTE[i], i=i, ident=H.identification())

    @app.route("/ressources-secondaire/expose/<int:i>")
    @H.connexion_requise("epreuves")
    def ress_sec_expose(i):
        """Thème d'exposé développé : plan détaillé, introduction, développement axe par axe, conclusion, sources."""
        garde()
        if not 0 <= i < len(R.EXPOSES):
            abort(404)
        import exposes_complet as XC
        return render_template("ress_sec_expose.html", e=R.EXPOSES[i], c=CV.canevas(R.EXPOSES[i]), i=i, ident=H.identification(), full=XC.redige(R.EXPOSES[i]), S=XC.SECTIONS)

    @app.route("/ressources-secondaire/expose/<int:i>.<fmt>")
    @H.connexion_requise("epreuves")
    def ress_sec_expose_doc(i, fmt):
        """Exposé complet (modèle rédigé) en PDF ou Word, avec page de garde à compléter."""
        garde()
        import re as _re
        import exposes_complet as XC
        import export_doc as XD
        if fmt not in ("pdf", "docx") or not 0 <= i < len(R.EXPOSES):
            abort(404)
        e = R.EXPOSES[i]
        ident = H.identification() or {}
        gd = XC.garde_defaut(ident, {"matiere": e[0], "titre": e[2], "remise": ""}, {"nom": ""}, "", [])
        c = XC.redige(e)
        run = lambda t, gras=False: [(t, gras, False, False)]
        P = lambda t="", gras=False: {"type": "p", "runs": run(t, gras)}
        Hh = lambda t, n=1, saut=False: {"type": "h", "niveau": n, "runs": run(t), "saut": saut}
        b = [Hh(gd["republique"]), P(gd["ministere"]), P(""), Hh(gd["ecole"] or "Nom de l'établissement"), P(f"Année scolaire {gd['annee']}" if gd["annee"] else ""), P(""),
             Hh("EXPOSÉ"), Hh(e[0]), P(""), Hh(e[2]), P(""), P("Présenté par :", True), P("NOM Prénoms"), P("NOM Prénoms"), P(""), P("Classe : ........"), P("Professeur : ........"), P("Date de remise : ........")]
        b.append(Hh("Sommaire", 2, True))
        b += [{"type": "li", "niveau": 2 if ln.startswith(" ") else 1, "puce": "", "runs": run(ln.strip())} for ln in c["plan"].split("\n") if ln.strip()]
        for cle, lib in XC.SECTIONS:
            if cle == "plan":
                continue
            b.append(Hh(lib, 2, cle == "introduction"))
            for par in c[cle].split("\n"):
                par = par.strip()
                if par:
                    b.append(Hh(par, 3) if _re.match(r"^[IVX]+\.\s", par) else P(par, True) if _re.match(r"^[A-D]\.\s", par) else P(par))
        titre = "Exposé – " + e[2]
        nom = "expose_" + "".join(ch if ch.isalnum() else "_" for ch in e[2][:40])
        if fmt == "pdf":
            return H.pdf_reponse(XD.pdf(b, titre, None), nom + ".pdf")
        from flask import Response
        return Response(XD.docx(b, titre, None), mimetype=XD.KIT_DOCX, headers={"Content-Disposition": f"attachment; filename={nom}.docx"})

    @app.route("/ressources-secondaire/revision/<int:i>")
    @H.connexion_requise("epreuves")
    def ress_sec_revision(i):
        garde()
        if not 0 <= i < len(R.REVISIONS):
            abort(404)
        return render_template("ress_sec_revision.html", r=R.REVISIONS[i])


    # ------------------------------------------------------------------------- recueils par matiere et par classe (v2.9.82)
    @app.route("/ressources-secondaire/recueils")
    @H.connexion_requise("epreuves")
    def ress_sec_recueils():
        garde()
        import recueils as RC
        c = RC.comptes(AP.EPREUVES, banque())
        mats = sorted({k[0] for k in c})
        nivs = [n for n in RC.NIVEAUX if any(k[1] == n for k in c)]
        return render_template("ress_sec_recueils.html", c=c, mats=mats, nivs=nivs)

    @app.route("/ressources-secondaire/recueil.pdf")
    @H.connexion_requise("epreuves")
    def ress_sec_recueil_pdf():
        garde()
        import re
        import recueils as RC
        from flask import Response
        mat, niv = request.args.get("matiere", ""), request.args.get("niveau", "")
        a, b = RC.selection(mat, niv, AP.EPREUVES, banque())
        if not a and not b:
            abort(404)
        ident = H.identification() or {}
        pdf = RC.construire_pdf(mat, niv, AP.EPREUVES, banque(), ecole=ident.get("ecole") or "", corriges=request.args.get("corriges", "1") != "0")
        nom = "recueil_%s_%s.pdf" % (re.sub(r"[^A-Za-z0-9]+", "_", mat).strip("_"), re.sub(r"[^A-Za-z0-9]+", "_", niv).strip("_"))
        return Response(pdf, mimetype="application/pdf", headers={"Content-Disposition": "attachment; filename=" + nom})


_ORDRE = ["4e", "3e", "2nde", "1ère", "Tle"]


def _etendre(plage):
    """« 3e–Tle » → {3e, 2nde, 1ère, Tle} ; « 4e » → {4e}."""
    p = plage.replace("—", "–").split("–")
    if len(p) == 1:
        return {p[0]}
    try:
        return set(_ORDRE[_ORDRE.index(p[0]):_ORDRE.index(p[1]) + 1])
    except ValueError:
        return set(p)
