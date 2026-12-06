# -*- coding: utf-8 -*-
"""Cahiers de dictées CE1 -> CM2 : une dictée par notion (texte original, contexte béninois), 5 exercices, mots à apprendre, « Je retiens » et corrigés.
Exercices construits automatiquement à partir de la banque de notions et du texte (dictée à trous, mots à compléter) : réponses toujours cohérentes."""
import io
import re

import dictees_notions as N
import dictees_textes as T
import dictees_suites as SU

NIVEAUX = ["CE1", "CE2", "CM1", "CM2"]
VOYELLES = "aeiouyàâäéèêëîïôöùûüœ"


def _trous(texte, cibles):
    out, pos, rep = [], 0, []
    for c in cibles:
        i = texte.find(c, pos)
        if i < 0:
            continue
        out.append(texte[pos:i]); out.append("........."); rep.append(c); pos = i + len(c)
    out.append(texte[pos:])
    return "".join(out), rep


def _mot_troue(m):
    base = re.sub(r"^(l'|la |le |les |un |une |se |s')", "", m)
    pre = m[:len(m) - len(base)]
    s = "".join("." if ch in VOYELLES else ch for ch in base)
    return pre + s


def dictees(niv):
    out = []
    for k, (titre, notions, texte, cibles, mots) in enumerate(T.T[niv], 1):
        champion = "champion" in titre
        suite = SU.suite(niv, titre)   # v2.9.40 : suite du texte (dictée plus longue)
        ex = []
        n1 = notions[0]; n2 = notions[1] if len(notions) > 1 else notions[0]
        p1 = N.phrases(n1); p2 = N.phrases(n2)
        ex.append({"consigne": f"Complète avec la bonne écriture ({N.N[n1][0]}).", "items": p1[:4]})
        ex.append({"consigne": f"Complète avec la bonne écriture ({N.N[n2][0]}).", "items": (p2[:4] if n2 != n1 else p1[4:8])})
        tr, rep = _trous(texte, cibles[:10])
        if suite:
            tr = tr + " " + suite
        ex.append({"consigne": "Complète le texte avec les mots ou groupes de mots qui conviennent (le texte de la dictée sera lu ensuite).", "items": [(tr, " ; ".join(rep))]})
        ex.append({"consigne": "Retrouve les mots à connaître par cœur (les voyelles ont disparu).", "items": [(_mot_troue(m), m) for m in mots]})
        ex.append({"consigne": "Écris une courte phrase avec chacun des deux premiers mots à apprendre.", "items": [(m, "Phrase libre contenant « " + m + " ».") for m in mots[:2]]})
        out.append({"rang": k, "titre": titre, "champion": champion, "notions": [{"titre": N.N[n][0], "type": N.N[n][1], "regle": N.N[n][2]} for n in notions],
                    "texte": (texte + " " + suite).strip(), "mots": mots, "exercices": ex, "nb_mots": len((texte + " " + suite).split())})
    return out


def sommaire(niv):
    return [(d["rang"], d["titre"], " ; ".join(n["titre"] for n in d["notions"])) for d in dictees(niv)]


def pdf(niveau, enseignant, police=None, filigrane=None, pied=None):
    from xml.sax.saxutils import escape as e
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    ss = getSampleStyleSheet()
    pl = police or {"normal": "Helvetica", "gras": "Helvetica-Bold", "italique": "Helvetica-Oblique"}
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=17, fontName=pl["gras"])
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName=pl["gras"], textColor=colors.HexColor("#1f5f3a"), spaceBefore=4)
    cr = ParagraphStyle("cr", parent=ss["BodyText"], fontName=pl["normal"], fontSize=10.5, leading=14.5)
    rg = ParagraphStyle("rg", parent=cr, backColor=colors.HexColor("#eef7f1"), borderPadding=4, leftIndent=4)
    rep = ParagraphStyle("rep", parent=cr, textColor=colors.HexColor("#14532d"), fontName=pl["italique"], leftIndent=14)
    tx = ParagraphStyle("tx", parent=cr, backColor=colors.HexColor("#fff8e1"), borderPadding=5, fontSize=11.5, leading=17)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title=f"Cahier de dictées {niveau}")
    D = dictees(niveau)
    h = [Paragraph(f"Cahier de dictées - {e(niveau)}", h1), Paragraph("Cahier de l'enseignant (textes à dicter et corrigés)" if enseignant else "Cahier de l'élève", ParagraphStyle("h3", parent=ss["Heading3"], fontName=pl["gras"])),
         Paragraph("Une dictée par notion, avec cinq exercices à faire avant la dictée (pour se tester) ou après (pour s'améliorer). La dernière dictée est la « dictée du champion », qui réunit plusieurs difficultés. "
                   "Les textes et les exercices sont originaux ; les mots à apprendre sont à retenir par cœur." if enseignant else
                   "Nom et prénoms : ______________________________   Classe : ________   Année scolaire : ____________", cr), Spacer(1, 6), Paragraph("Sommaire", h2)]
    rows = [[Paragraph("<b>N°</b>", cr), Paragraph("<b>Dictée</b>", cr), Paragraph("<b>Notions</b>", cr)]]
    for r, t, n in sommaire(niveau):
        rows.append([Paragraph(str(r), cr), Paragraph(e(t), cr), Paragraph(e(n), cr)])
    tb = Table(rows, colWidths=[12 * mm, 62 * mm, 98 * mm], hAlign="LEFT")
    tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dcefe3")), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    h += [tb, Spacer(1, 8), Paragraph("Comment relire sa dictée ?", h2),
          Paragraph("1. Je vérifie les majuscules et les points. 2. Je cherche les verbes, puis leur sujet, et j'accorde. 3. Je repère les noms et leurs adjectifs : s'accordent-ils ? "
                    "4. Je contrôle les homophones (a / à, et / est, on / ont…) en essayant de remplacer le mot. 5. Je compare avec le modèle et je recopie les mots mal écrits trois fois.", cr),
          Paragraph("Barème : une faute d'orthographe = 1 point en moins ; une faute sur un mot à apprendre ou sur la notion étudiée = 2 points en moins (sur 20).", rg), PageBreak()]
    for d in D:
        b = [Paragraph(f"Dictée n°{d['rang']} - {e(d['titre'])}", h2)]
        for n in d["notions"]:
            b.append(Paragraph(f"<b>Notion : {e(n['titre'])}</b> ({e(n['type'])})", cr))
            b.append(Paragraph("<b>Je retiens :</b> " + e(n["regle"]), rg))
        b.append(Spacer(1, 3))
        for j, x in enumerate(d["exercices"], 1):
            blk = [Paragraph(f"<b>Exercice {j}.</b> {e(x['consigne'])}", cr)]
            for q, a in x["items"]:
                blk.append(Paragraph(e(q) + ("" if j in (4,) else ""), cr))
                if enseignant:
                    blk.append(Paragraph("→ " + e(a), rep))
            b.append(KeepTogether(blk)); b.append(Spacer(1, 3))
        b.append(Paragraph("<b>Mots à apprendre :</b> " + " - ".join(e(m) for m in d["mots"]), cr))
        if enseignant:
            b.append(Paragraph(f"<b>Texte de la dictée ({d['nb_mots']} mots) :</b>", cr)); b.append(Paragraph(e(d["texte"]), tx))
        else:
            b.append(Paragraph("<b>Ma dictée :</b>", cr))
            for _ in range(7):
                b.append(Paragraph("_" * 86, ParagraphStyle("l", parent=cr, textColor=colors.grey)))
        h.append(KeepTogether(b[:2])); h.extend(b[2:]); h.append(PageBreak())

    def deco(c, d):
        c.saveState()
        if filigrane:
            c.setFont(pl["italique"], 34); c.setFillGray(0.9); c.translate(105 * mm, 148 * mm); c.rotate(50)
            for dy in (-90, 0, 90):
                c.drawCentredString(0, dy, filigrane)
        c.restoreState(); c.saveState(); c.setFont(pl["normal"], 8); c.setFillGray(0.4)
        c.drawCentredString(105 * mm, 8 * mm, (pied + "   -   " if pied else "") + f"Page {d.page}")
        c.restoreState()
    doc.build(h, onFirstPage=deco, onLaterPages=deco)
    return buf.getvalue()
