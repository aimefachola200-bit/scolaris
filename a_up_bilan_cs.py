# -*- coding: utf-8 -*-
"""Compilation des bilans des UP pour la circonscription (GESCOL / SCOLARIS, editions Circonscription scolaire et DDEMP).

Chaine : ecole -> UP -> CS. Cette page rassemble le bilan de chaque UP (module a_up_bilan) :
  - tableau 1 : resultats de fin d'annee par UP (passage, examens blancs, CEP : presentes, admis, pourcentages par sexe) et total de la CS ;
  - tableau 2 : disciplines a renforcer et themes d'animation programmes par UP pour l'annee suivante.
Exports PDF (paysage) et Excel. Aucune donnee nouvelle : tout est calcule d'apres les bilans saisis par les UP.
Routes : /juridiction/up/bilans, /juridiction/up/bilans.pdf, /juridiction/up/bilans.xlsx
"""
import re
from xml.sax.saxutils import escape

from flask import abort, render_template, request, send_file

import a_up as AU
import a_up_bilan as AB
import config
import m_juridiction as J

BLOCS = (("passage", "Passage en classe supérieure"), ("blanc", "Examens blancs (maîtrise)"), ("cep", "CEP"))


def somme(lignes):
    """Cumule inscrits / presents / admis par sexe d'une liste de lignes de bilan ; None si aucune donnee."""
    t = {k: 0 for k in AB.CHAMPS}
    connu = False
    for l in lignes:
        for k in AB.CHAMPS:
            if l.get(k) is not None:
                t[k] += l[k]
                connu = True
    if not connu:
        return None
    t["pg"], t["pf"], t["pt"] = AB.ligne_pct(t)
    return t


def bloc_de(lignes, cle):
    sel = [l for l in lignes if (l["cle"].startswith("blanc") if cle == "blanc" else l["cle"] == cle)]
    return somme(sel)


def cumul(liste):
    """Total de plusieurs blocs (dicts de somme) -> bloc."""
    return somme([b for b in liste if b])


def cellules(b):
    """[presentes, admis, % G, % F, % T] d'un bloc (cellules vides si aucune donnee)."""
    if not b:
        return ["", "", "", "", ""]
    return [b["pre_g"] + b["pre_f"], b["adm_g"] + b["adm_f"], AU.pct(b["pg"]), AU.pct(b["pf"]), AU.pct(b["pt"])]


ENTETE1 = [["Unité pédagogique", "RUP"] + [x for _, lib in BLOCS for x in [lib] + [None] * 4]]
ENTETE2 = [["^", "^"] + ["Présentés", "Admis", "% G", "% F", "% T"] * len(BLOCS)]


def tableau_resultats(ups):
    """ups : [{nom, rup, blocs:{passage,blanc,cep}}] -> (lignes, total)."""
    rows = [[u["nom"], u["rup"] or ""] + [x for cle, _ in BLOCS for x in cellules(u["blocs"][cle])] for u in ups]
    tot = ["TOTAL DE LA CS", ""] + [x for cle, _ in BLOCS for x in cellules(cumul([u["blocs"][cle] for u in ups]))]
    return rows, tot


def enregistrer(app, H):
    q = H.q

    def garde():
        if not config.juridiction() or config.SECONDAIRE:
            abort(404)

    def ddemp():
        return config.EDITION == "ddemp"

    def contexte():
        a = request.values.get("annee") or H.jur_annee()
        if not AU.RE_ANNEE.match(a):
            a = H.jur_annee()
        if ddemp():
            liste = J.cs_liste()
            cid = request.values.get("cs") or ""
            cs = next((c for c in liste if str(c["id"]) == cid), liste[0] if liste else None)
        else:
            cs = J.cs_courante()
        if not cs:
            abort(404)
        return a, cs

    def donnees(a, cs):
        tout = app.extensions["up_bilan_tout"]
        ups = []
        for u in q("SELECT * FROM jur_up WHERE cs_id=? AND actif=1 ORDER BY id", (cs["id"],)):
            sg, lignes, texte, auto, _ = tout(u, a)
            themes = [t.strip() for t in (texte or "").splitlines() if t.strip()]
            faibles = []
            for s in sg:
                lib = f"{s['matiere']} ({AU.pct(s['taux'])})"
                if lib not in faibles:
                    faibles.append(lib)
            ups.append({"id": u["id"], "nom": u["nom"], "rup": u["rup_nom"], "blocs": {c: bloc_de(lignes, c) for c, _ in BLOCS},
                        "faibles": faibles, "themes": themes})
        ups.sort(key=lambda x: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", x["nom"] or "")])
        return ups

    def contexte_page():
        a, cs = contexte()
        return a, cs, donnees(a, cs)

    @app.route("/juridiction/up/bilans")
    @H.connexion_requise()
    def jur_up_bilans():
        garde()
        a, cs, ups = contexte_page()
        rows, tot = tableau_resultats(ups)
        liste = J.cs_liste() if ddemp() else []
        return render_template("jur_up_bilans.html", a=a, cs=cs, ups=ups, rows=rows, tot=tot, blocs=BLOCS, DDEMP=ddemp(), cs_liste=liste,
                               annees=H.jur_annees(), annee_suiv=AB.annee_suivante(a))

    def nom_fichier(a, cs):
        return "bilans_UP_" + re.sub(r"[^A-Za-z0-9]+", "_", cs["nom"] or "CS") + "_" + a

    @app.route("/juridiction/up/bilans.pdf")
    @H.connexion_requise()
    def jur_up_bilans_pdf():
        garde()
        a, cs, ups = contexte_page()
        rows, tot = tableau_resultats(ups)
        s = H.jur_structure() or {}
        apres = [H.pdfs.paragraphe("<b>Disciplines à renforcer et thèmes d'animation programmés par UP — année " + escape(AB.annee_suivante(a)) + "</b>", 9)]
        for u in ups:
            apres.append(H.pdfs.paragraphe(f"<b>{escape(u['nom'])}</b> — disciplines à renforcer : " + escape(", ".join(u["faibles"]) or "—")
                                           + ". Thèmes : " + escape(" ; ".join(u["themes"]) or "aucun thème enregistré") + ".", 7.5))
        pdf = H.pdfs.document_tableau("COMPILATION DES BILANS DES UNITÉS PÉDAGOGIQUES", [ENTETE1[0], ENTETE2[0]], rows,
                                      sous_titre=f"{cs['nom']} - année scolaire {a}", infos_haut=[("DDEMP", s.get("departement") or ""), ("CS", cs["nom"])],
                                      largeurs=[32, 28] + [15, 12, 13, 13, 13] * len(BLOCS), paysage=True, taille=7, total=tot, apres=apres)
        return H.pdf_reponse(pdf, nom_fichier(a, cs) + ".pdf")

    @app.route("/juridiction/up/bilans.xlsx")
    @H.connexion_requise()
    def jur_up_bilans_xlsx():
        garde()
        a, cs, ups = contexte_page()
        rows, tot = tableau_resultats(ups)
        import outils_xlsx as OX
        ent = ["Unité pédagogique", "RUP"] + [f"{lib} - {c}" for _, lib in BLOCS for c in ("Présentés", "Admis", "% G", "% F", "% T")]
        feuilles = [("Résultats par UP", ent, rows + [tot], {"titre_haut": [cs["nom"], f"Compilation des bilans des UP - année {a}"]}),
                    ("Thèmes et disciplines", ["Unité pédagogique", "Disciplines à renforcer", f"Thèmes d'animation {AB.annee_suivante(a)}"],
                     [[u["nom"], ", ".join(u["faibles"]), " ; ".join(u["themes"])] for u in ups], {"titre_haut": [cs["nom"], "Disciplines à renforcer et thèmes programmés"]})]
        try:
            buf = OX.classeur(feuilles)
        except OX.ExcelIndisponible:
            abort(501)
        return send_file(buf, mimetype=OX.MIME_XLSX, as_attachment=True, download_name=nom_fichier(a, cs) + ".xlsx")
