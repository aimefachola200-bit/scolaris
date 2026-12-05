# -*- coding: utf-8 -*-
"""v2.9.27 : versions Word (.docx) des cahiers (dictees, conjugaison, calcul mental, calcul) : chaque cahier se telecharge en PDF et en Word.
Le contenu est construit en HTML simple puis converti par export_doc (sans dependance exterieure)."""
from xml.sax.saxutils import escape as e

LIGNE_NOM = "Nom et prénoms : ______________________________   Classe : ________   Date : ____________"


def _rep(t):
    return "<p><i>→ " + e(t) + "</i></p>"


def html_dictees(niv, ens):
    import cahiers_dictees as D
    h = [f"<h1>Cahier de dictées - {e(niv)}</h1>", "<h3>" + ("Cahier de l'enseignant (textes à dicter et corrigés)" if ens else "Cahier de l'élève") + "</h3>"]
    h.append("<p>" + ("Une dictée par notion, avec cinq exercices. La dernière dictée est la « dictée du champion »." if ens else e(LIGNE_NOM)) + "</p>")
    h.append("<h2>Sommaire</h2><ol>" + "".join(f"<li>{e(t)} — {e(n)}</li>" for _r, t, n in D.sommaire(niv)) + "</ol>")
    h.append("<p><b>Barème :</b> une faute d'orthographe = 1 point en moins ; une faute sur un mot à apprendre ou sur la notion étudiée = 2 points en moins (sur 20).</p>")
    for d in D.dictees(niv):
        h.append(f"<h2>Dictée n°{d['rang']} - {e(d['titre'])}</h2>")
        for n in d["notions"]:
            h.append(f"<p><b>Notion : {e(n['titre'])}</b> ({e(n['type'])})</p><p><b>Je retiens :</b> {e(n['regle'])}</p>")
        for j, x in enumerate(d["exercices"], 1):
            h.append(f"<p><b>Exercice {j}.</b> {e(x['consigne'])}</p>")
            for q, a in x["items"]:
                h.append("<p>" + e(q) + "</p>")
                if ens:
                    h.append(_rep(a))
        h.append("<p><b>Mots à apprendre :</b> " + " - ".join(e(m) for m in d["mots"]) + "</p>")
        if ens:
            h.append(f"<p><b>Texte de la dictée ({d['nb_mots']} mots) :</b></p><p>{e(d['texte'])}</p>")
        else:
            h.append("<p><b>Ma dictée :</b></p>" + "<p>" + "_" * 80 + "</p>" * 1 * 0 + "".join("<p>" + "_" * 80 + "</p>" for _ in range(6)))
    return "".join(h)


def html_conjugaison(niv, ens):
    import livret_conjugaison as L
    h = [f"<h1>Livret de conjugaison - {e(niv)}</h1>", "<h3>" + ("Livret de l'enseignant (avec corrigés)" if ens else "Livret de l'élève") + "</h3>"]
    if not ens:
        h.append("<p>" + e(LIGNE_NOM) + "</p>")
    h.append("<h2>Tableaux de référence : les groupes, les formes personnelles et impersonnelles</h2>")
    for t in L.references(niv):
        h.append(f"<p><b>{e(t['titre'])}</b></p><p>{e(t['note'])}</p><table><tr>" + "".join(f"<th>{e(x)}</th>" for x in t["entetes"]) + "</tr>"
                 + "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in t["lignes"]) + "</table>")
    for i, l in enumerate(L.lecons(niv), 1):
        h.append(f"<h2>Leçon {i} - {e(l['titre'])}</h2><p><b>Je retiens :</b> {e(l['regle'])}</p>")
        cells = [[f"<b>{e(t['inf'])}</b> ({e(t['temps'])})"] + [e(x) for x in t["lignes"]] for t in l["tableaux"]]
        if cells:
            n = max(len(c) for c in cells)
            h.append("<table>" + "".join("<tr>" + "".join(("<th>" if k == 0 else "<td>") + (c[k] if k < len(c) else "") + ("</th>" if k == 0 else "</td>") for c in cells) + "</tr>" for k in range(n)) + "</table>")
        for j, x in enumerate(l["exercices"], 1):
            h.append(f"<p><b>Exercice {j}.</b> {e(x['consigne'])}</p>")
            for k, (q, a) in enumerate(x["items"], 1):
                h.append(f"<p>{k}) {e(q)}</p>")
                if ens:
                    h.append(_rep(a))
    h.append("<h2>Évaluation (20 points)</h2>")
    for k, (q, a, pts) in enumerate(L.evaluation(niv), 1):
        h.append(f"<p><b>{k}.</b> {e(q)} <i>({pts} pts)</i></p>")
        if ens:
            h.append("<p><i>Corrigé : " + e(a) + "</i></p>")
    return "".join(h)


def html_mental(niv, ens):
    import calcul_mental as M
    fs = M.fiches(niv)
    h = [f"<h1>Calcul mental - {e(niv)}</h1>", "<h3>" + ("Cahier du maître (avec réponses)" if ens else "Cahier de l'élève") + "</h3>"]
    if not ens:
        h.append("<p>" + e(LIGNE_NOM) + "</p>")
    h.append("<h2>Progression de l'année</h2>")
    for per in (1, 2, 3):
        h.append(f"<p><b>Période {per}</b> : " + " ; ".join(f"{x['rang']}. {e(x['titre'])}" for x in fs if x["periode"] == per) + "</p>")
    for x in fs:
        h.append(f"<h2>Fiche {x['rang']} - Période {x['periode']} - {e(x['titre'])}</h2>")
        h.append(f"<p><b>Durée :</b> 10 min. <b>Récitation :</b> table de multiplication de {x['table']}</p>")
        h.append("<p><b>Retiens :</b> " + e(x["regle"]) + " <b>Exemple :</b> " + e(x["exemple"]) + "</p>")
        h.append("<p><b>Calcul à brûle-pourpoint</b></p><p>" + "   ".join(f"({i}) {e(q)} = " + (f"<b>{e(a)}</b>" if ens else "____") for i, (q, a) in enumerate(x["brule"], 1)) + "</p>")
        h.append("<p><b>Cadran opératoire</b></p><p>" + "   ".join(f"{e(q)} = " + (f"<b>{e(a)}</b>" if ens else "____") for q, a in x["cadran"]) + "</p>")
        h.append("<p><b>Problèmes à résoudre mentalement</b></p>")
        for i, (q, a) in enumerate(x["problemes"], 1):
            h.append(f"<p>{i}) {e(q)}" + ("" if ens else "  ________") + "</p>")
            if ens:
                h.append("<p><i>Réponse : " + e(a) + "</i></p>")
    return "".join(h)


def html_calcul(niv, ens):
    import cahiers_calcul as C
    h = [f"<h1>Cahier de calcul - {e(niv)}</h1>", "<h3>" + ("Cahier de l'enseignant (avec corrigés)" if ens else "Cahier de l'élève") + "</h3>"]
    if not ens:
        h.append("<p>" + e(LIGNE_NOM) + "</p>")
    k = 0
    for j, (titre, regle, its) in enumerate(C.donnees(niv), 1):
        h.append(f"<h2>{j}. {e(titre)}</h2><p><b>Retiens :</b> {e(regle)}</p>")
        for q, a in its:
            k += 1
            h.append(f"<p>{k}. {e(q)}" + ("" if ens else "  ______________________") + "</p>")
            if ens:
                h.append("<p><i>Corrigé : " + e(a) + "</i></p>")
    h.append("<h2>Évaluation (20 points)</h2>")
    for j, (q, a, bar) in enumerate(C.evaluation(niv), 1):
        h.append(f"<p>{j}. {e(q)} <b>(5 pts)</b></p>")
        if ens:
            h.append("<p><i>Corrigé : " + e(a) + " — Barème : " + e(bar) + "</i></p>")
    return "".join(h)


GENRES = {"dictees": html_dictees, "conjugaison": html_conjugaison, "mental": html_mental, "calcul": html_calcul}
TITRES = {"dictees": "Cahier de dictées", "conjugaison": "Livret de conjugaison", "mental": "Calcul mental", "calcul": "Cahier de calcul"}


def word(genre, niv, ens, pied=None):
    import export_doc as X
    titre = f"{TITRES[genre]} {niv}"
    return X.docx(X.blocs(GENRES[genre](niv, ens)), titre=titre, pied=pied)
