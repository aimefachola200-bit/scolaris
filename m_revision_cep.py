# -*- coding: utf-8 -*-
"""3111 — Révision du CEP : épreuves de CM2 avec corrigés types (mathématiques, éducation sociale, EST, expression écrite).

Pour l'enseignant (préparation des séances de révision, devoirs, examens blancs) et pour l'élève de CM2 (entraînement seul, puis
vérification avec le corrigé). Présentation selon l'approche par les compétences : support, tâche, items, corrigé type.
Chaque épreuve s'affiche à l'écran et se télécharge en PDF (sujet seul ou sujet + corrigé).
"""
import io
import json
import os
from xml.sax.saxutils import escape

from flask import abort, render_template, request, url_for

DOSSIER = os.path.dirname(os.path.abspath(__file__))
MATIERES = [("maths", "Mathématiques"), ("es", "Éducation sociale"), ("est", "Éducation scientifique et technologique"),
            ("expression", "Expression écrite"), ("questions", "Questions-réponses (civisme, morale, histoire, géographie, EST)"),
            ("cartes", "Cartes du Bénin"), ("dictees", "Dictées")]
_cache = {}


def donnees():
    if "d" not in _cache:
        with open(os.path.join(DOSSIER, "static", "revision_cep.json"), encoding="utf-8") as f:
            _cache["d"] = json.load(f)
    return _cache["d"]


def libelle(m):
    return dict(MATIERES).get(m, m)


def intitule(m, e):
    """Titre court d'une épreuve : son titre propre (dictée, carte, série de questions) ou « Épreuve n »."""
    return e.get("titre") or f"Épreuve {e['num']}"


def epreuve(m, n):
    for e in donnees().get(m, []):
        if e["num"] == n:
            return e
    abort(404)


def _pdf(m, e, avec_corrige):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    ss = getSampleStyleSheet()
    n = ParagraphStyle("n", parent=ss["Normal"], fontSize=10.5, leading=14.5, spaceAfter=3)
    t = ParagraphStyle("t", parent=ss["Title"], fontSize=15, textColor=colors.HexColor("#006633"))
    h = ParagraphStyle("h", parent=ss["Heading2"], fontSize=12, textColor=colors.HexColor("#b00020"), spaceBefore=10)

    def blocs(lignes):
        res = []
        for l in lignes:
            if isinstance(l, dict) and "img" in l:
                chemin = os.path.join(DOSSIER, "static", "revision_cep", os.path.basename(l["img"]))
                if os.path.exists(chemin):
                    from PIL import Image as PIm
                    from reportlab.platypus import Image as RImage
                    w, hh = PIm.open(chemin).size
                    k = min(150 * mm / w, 200 * mm / hh)
                    res += [RImage(chemin, width=w * k, height=hh * k, hAlign="LEFT"), Spacer(1, 5)]
            elif isinstance(l, dict):
                rows = [[Paragraph(escape(c), n) for c in r] for r in l["table"]]
                if rows:
                    tb = Table(rows, hAlign="LEFT")
                    tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
                    res += [tb, Spacer(1, 5)]
            else:
                res.append(Paragraph(escape(l.replace("✓", "-")), n))
        return res
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title=f"CEP {libelle(m)} — {intitule(m, e)}")
    s = [Paragraph(f"Préparation au CEP — {libelle(m)}", t), Paragraph(f"{intitule(m, e)} · classe de CM2", ss["Heading3"]), Spacer(1, 4)]
    s += blocs(e["sujet"])
    if avec_corrige:
        s += [Paragraph("Corrigé type", h)] + blocs(e["corrige"])
    doc.build(s)
    return buf.getvalue()


def enregistrer(app, H):
    H.DROITS["revision_cep"] = {"admin", "fondateur", "directeur", "secretaire", "responsable", "chef_service", "cp", "agent", "enseignant",
                                "comptable", "surveillant"}

    app.jinja_env.globals["rev_intitule"] = intitule

    def page(m, n, base, retour, pdf_ep):
        e = epreuve(m, n)
        voir = request.args.get("corrige") == "1"
        autres = [x["num"] for x in donnees()[m]]
        return render_template("revision_cep_epreuve.html", base=base, m=m, mat=libelle(m), e=e, voir=voir, retour=retour, autres=autres,
                               pdf_ep=pdf_ep)

    def index(base, ep_epreuve):
        return render_template("revision_cep.html", base=base, matieres=[(k, v, [(x["num"], intitule(k, x)) for x in donnees().get(k, [])]) for k, v in MATIERES],
                               ep_epreuve=ep_epreuve)

    @app.route("/revision-cep")
    @H.connexion_requise("revision_cep")
    def revision_cep():
        return index("base.html", "revision_cep_epreuve")

    @app.route("/revision-cep/<m>/<int:n>")
    @H.connexion_requise("revision_cep")
    def revision_cep_epreuve(m, n):
        return page(m, n, "base.html", url_for("revision_cep"), "revision_cep_pdf")

    @app.route("/revision-cep/<m>/<int:n>.pdf")
    @H.connexion_requise("revision_cep")
    def revision_cep_pdf(m, n):
        return H.pdf_reponse(_pdf(m, epreuve(m, n), request.args.get("corrige") == "1"), f"CEP_{m}_epreuve_{n}.pdf")

    @app.route("/eleve/revision-cep")
    @H.eleve_requis
    def eleve_revision_cep():
        return index("espace_eleve_base.html", "eleve_revision_cep_epreuve")

    @app.route("/eleve/revision-cep/<m>/<int:n>")
    @H.eleve_requis
    def eleve_revision_cep_epreuve(m, n):
        return page(m, n, "espace_eleve_base.html", url_for("eleve_revision_cep"), "eleve_revision_cep_pdf")

    @app.route("/eleve/revision-cep/<m>/<int:n>.pdf")
    @H.eleve_requis
    def eleve_revision_cep_pdf(m, n):
        return H.pdf_reponse(_pdf(m, epreuve(m, n), request.args.get("corrige") == "1"), f"CEP_{m}_epreuve_{n}.pdf")
