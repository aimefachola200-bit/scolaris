# -*- coding: utf-8 -*-
"""v2.9.82 : recueils d'epreuves par matiere et par classe (PDF), dans l'application et hors application.
Fonction pure : construire_pdf(...) -> octets PDF. Aucune dependance a Flask."""
import io
import re
from datetime import date
from xml.sax.saxutils import escape

NIVEAUX = ["6e", "5e", "4e", "3e", "2nde", "1ère", "Tle", "BEPC", "BAC"]


def _net(t):
    t = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(t or ""))
    for c in ("\u2002", "\u00a0"):
        t = t.replace(c, " ")
    return t.replace("\uf0b7", "-").replace("\u25aa", "-")


_BRUIT = re.compile(r"^[A-ZÉÈÊÀÂÎÔÛÇ ,'’\-\.\(\)]{8,}$")
_MOTS = ("MINIST", "SECONDAIRE, TECHNIQUE", "FORMATION PROFESSIONNELLE", "CABINET", "REPUBLIQUE", "RÉPUBLIQUE", "FRATERNIT", "DIRECTION DES", "DIRECTION DÉPARTEMENTALE", "TECHNIQUE ET DE LA", "PROFESSIONNELLE DE")


def _sans_bruit(t):
    """Retire les lignes d'en-tete de ministere restees dans les textes importes."""
    return "\n".join(l for l in str(t or "").split("\n") if not (_BRUIT.match(l.strip()) and any(m in l.upper() for m in _MOTS)))


def _par(t):
    """Texte brut -> balisage reportlab (retours a la ligne conserves)."""
    return escape(_net(t)).replace("\n", "<br/>")


def selection(matiere, niveau, apc, banque):
    a = [e for e in apc if e["matiere"] == matiere and e["niveau"] == niveau]
    b = [e for e in banque if e["matiere"] == matiere and e["niveau"] == niveau]
    return a, b


def comptes(apc, banque):
    """{(matiere, niveau): (nb_apc, nb_banque)}."""
    c = {}
    for e in apc:
        k = (e["matiere"], e["niveau"])
        c[k] = (c.get(k, (0, 0))[0] + 1, c.get(k, (0, 0))[1])
    for e in banque:
        k = (e["matiere"], e["niveau"])
        c[k] = (c.get(k, (0, 0))[0], c.get(k, (0, 0))[1] + 1)
    return c


def construire_pdf(matiere, niveau, apc, banque, ecole="", corriges=True):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import CondPageBreak, PageBreak, Paragraph, SimpleDocTemplate, Spacer
    import pdfs
    f = pdfs.police_serif()
    N = ParagraphStyle("n", fontName=f["normal"], fontSize=10.5, leading=13.5)
    G = ParagraphStyle("g", parent=N, fontName=f["gras"])
    I = ParagraphStyle("i", parent=N, fontName=f["italique"], textColor=colors.HexColor("#444444"))
    H1 = ParagraphStyle("h1", parent=G, fontSize=13, leading=16, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#14532d"))
    H0 = ParagraphStyle("h0", parent=G, fontSize=24, leading=28, alignment=1, spaceAfter=10)
    C = ParagraphStyle("c", parent=N, alignment=1, fontSize=13, leading=17)
    COR = ParagraphStyle("cor", parent=N, leftIndent=8, textColor=colors.HexColor("#1e3a8a"))
    a, b = selection(matiere, niveau, apc, banque)
    el = []
    el += [Spacer(1, 50 * mm), Paragraph("RECUEIL D'ÉPREUVES", H0), Paragraph(_par(matiere), H0), Paragraph("Classe : %s" % _par(niveau), C), Spacer(1, 8 * mm),
           Paragraph("%d épreuve(s) par compétences (APC), avec corrigés" % len(a) if a else "Épreuves de la banque", C),
           Paragraph("%d épreuve(s) issues de devoirs surveillés" % len(b), C), Spacer(1, 8 * mm)]
    if ecole:
        el.append(Paragraph(_par(ecole), C))
    el += [Paragraph("Édité le %s" % date.today().strftime("%d/%m/%Y"), C), PageBreak()]
    el.append(Paragraph("Sommaire", H1))
    if a:
        el.append(Paragraph("Partie A : épreuves APC (%d), numérotées A1 à A%d." % (len(a), len(a)), N))
    if b:
        el.append(Paragraph("Partie B : épreuves de devoirs surveillés (%d), numérotées B1 à B%d." % (len(b), len(b)), N))
    if a and corriges:
        el.append(Paragraph("Partie C : corrigés des épreuves APC.", N))
    el.append(PageBreak())
    if a:
        el.append(Paragraph("PARTIE A - ÉPREUVES APC", H1))
        for n, e in enumerate(a, 1):
            el += [CondPageBreak(70 * mm), Paragraph("Épreuve A%d - %s %s - %s%s" % (n, _par(e["matiere"]), _par(e["niveau"]), _par(e.get("duree", "")),
                                                                                   (" - " + _par(e["periode"])) if e.get("periode") else ""), H1)]
            if e.get("competence"):
                el.append(Paragraph("<b>Compétence :</b> " + _par(e["competence"]), N))
            if e.get("situation"):
                el.append(Paragraph("<b>Situation d'évaluation :</b> " + _par(e["situation"]), N))
            if e.get("support"):
                el.append(Paragraph("<b>Support :</b><br/>" + _par(e["support"]), N))
            if e.get("tache"):
                el.append(Paragraph("<b>Tâche :</b> " + _par(e["tache"]), N))
            for k, it in enumerate(e["items"], 1):
                el.append(Paragraph("%d. %s <i>(%s pts)</i>" % (k, _par(it["consigne"]), it["points"]), N))
            el.append(Paragraph("<i>Perfectionnement : %s points - Total : %s points</i>" % (e.get("perfectionnement", 2), e.get("total", 20)), I))
            el.append(Spacer(1, 5 * mm))
        el.append(PageBreak())
    if b:
        el.append(Paragraph("PARTIE B - ÉPREUVES DE DEVOIRS SURVEILLÉS", H1))
        for n, e in enumerate(b, 1):
            ent = " - ".join(x for x in (e.get("type"), e.get("periode"), e.get("duree"), ("série " + e["serie"]) if e.get("serie") else "") if x)
            el += [CondPageBreak(60 * mm), Paragraph("Épreuve B%d%s" % (n, (" - " + _par(ent)) if ent else ""), H1), Paragraph(_par(_sans_bruit(e.get("texte", ""))), N), Spacer(1, 5 * mm)]
        el.append(PageBreak())
    if a and corriges:
        el.append(Paragraph("PARTIE C - CORRIGÉS DES ÉPREUVES APC", H1))
        for n, e in enumerate(a, 1):
            el += [CondPageBreak(40 * mm), Paragraph("Corrigé de l'épreuve A%d" % n, G)]
            for k, it in enumerate(e["items"], 1):
                el.append(Paragraph("%d. %s" % (k, _par(it["correction"])), COR))
            el.append(Spacer(1, 3 * mm))
    buf = io.BytesIO()
    titre = "Recueil %s %s" % (matiere, niveau)

    def pied(c, d):
        c.saveState()
        c.setFont(f["normal"], 8)
        c.drawCentredString(A4[0] / 2, 10 * mm, "%s - classe de %s - page %d" % (_net(matiere), _net(niveau), d.page))
        c.restoreState()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=20 * mm, bottomMargin=20 * mm, title=titre, author="SCOLARIS")
    doc.build(el, onFirstPage=pied, onLaterPages=pied)
    return buf.getvalue()
