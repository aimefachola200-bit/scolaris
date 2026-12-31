# -*- coding: utf-8 -*-
"""3114 — Numéros de table des examens blancs et des examens (école, UP, circonscription, centre).

Numéro de table = préfixe (code de l'école, de l'UP, de la CS ou du centre) + année (2 derniers chiffres de l'année scolaire)
+ « S » + n° de salle (2 chiffres) + rang dans la salle (3 chiffres, 001 à 030 selon l'effectif de la salle).
Exemple : PCE + 27 + S01 + 001 = PCE27S01001. L'année suit l'année scolaire active : les numéros se régénèrent chaque rentrée.
"""
import hashlib
import io
import re
import unicodedata
from datetime import date

from flask import request, render_template, redirect, url_for, flash

import config

MOTS_VIDES = {"EPP", "EPV", "EPC", "EM", "CEG", "LYCEE", "COLLEGE", "COMPLEXE", "SCOLAIRE", "ECOLE", "DE", "DU", "DES", "LA", "LE", "LES", "ET", "D", "L"}
CENTRES_POBE = [("POBE-NORD", "PNO"), ("POBE/C", "PBC"), ("OKE-OLA", "OLA"), ("ONIGBOLO", "ONI"), ("TOWE", "TOW"),
                ("ZONE RESIDENTIELLE", "ZRE"), ("POBE-CENTRE", "PCE"), ("OKE-ATA", "ATA")]


def sans_accent(t):
    return "".join(c for c in unicodedata.normalize("NFD", t or "") if not unicodedata.combining(c))


def code_par_defaut(nom):
    """Code proposé à partir du nom de l'école : initiales des mots utiles (3 lettres au plus)."""
    mots = [m for m in re.findall(r"[A-Za-z]+", sans_accent(nom).upper()) if m not in MOTS_VIDES]
    if not mots:
        return "ECO"
    if len(mots) == 1:
        return mots[0][:3]
    return "".join(m[0] for m in mots[:3])


def annee_court(annee=None):
    """« 2026-2027 » -> « 27 »."""
    m = re.findall(r"\d{4}", annee or config.ANNEE_ACTIVE or "")
    return (m[-1] if m else str(date.today().year))[-2:]


def largeur_ok(v, defaut=3):
    try:
        return min(max(int(v), 2), 5)
    except (TypeError, ValueError):
        return defaut


def capacite_ok(v, defaut=30):
    try:
        return min(max(int(v), 1), 200)
    except (TypeError, ValueError):
        return defaut


def prefixe_ok(v):
    return re.sub(r"[^A-Z0-9]", "", sans_accent(v or "").upper())[:8]


def numero(prefixe, yy, salle, rang, largeur=3):
    return f"{prefixe}{yy}S{salle:02d}{rang:0{largeur}d}"


def numerotation(n, prefixe, yy, capacite=30, premiere_salle=1, largeur=3):
    """Liste de (n° de table, salle, rang) pour n candidats."""
    res = []
    for k in range(n):
        salle = premiere_salle + k // capacite
        rang = k % capacite + 1
        res.append((numero(prefixe, yy, salle, rang, largeur), salle, rang))
    return res


def ordre_cle(e, ordre, annee):
    if ordre == "melange":     # tirage reproductible : même résultat tant que la liste ne change pas
        return hashlib.sha1(f"{annee}|{e['matricule'] or e['id']}".encode()).hexdigest()
    return (sans_accent(e["nom"]).upper(), sans_accent(e["prenoms"]).upper())


def _styles():
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    ss = getSampleStyleSheet()
    return colors, ParagraphStyle, ss


def pdf_document(mode, titre, lignes, prefixe, ecole, yy):
    """lignes : liste de dicts {numero, salle, rang, nom, classe}. mode : liste | etiquettes | emargement."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    colors, PS, ss = _styles()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=12 * mm, rightMargin=12 * mm, topMargin=12 * mm, bottomMargin=12 * mm,
                            title=titre)
    tt = PS("t", parent=ss["Title"], fontSize=14, textColor=colors.HexColor("#006633"), spaceAfter=2)
    nn = PS("n", parent=ss["Normal"], fontSize=9.5, leading=12)
    gros = PS("g", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=22, leading=26, alignment=1)
    pet = PS("p", parent=ss["Normal"], fontSize=9, leading=11, alignment=1)
    el = []
    if mode == "etiquettes":
        cartes = []
        for l in lignes:
            cartes.append([Paragraph(f"<font size=8>{ecole} — {titre}</font>", pet), Paragraph(l["numero"], gros),
                           Paragraph(f"<b>{l['nom'] or '..............................'}</b>", pet),
                           Paragraph(f"Salle {l['salle']:02d} · Table {l['rang']}", pet)])
        rangs = [cartes[i:i + 2] for i in range(0, len(cartes), 2)]
        for pg in range(0, len(rangs), 6):
            data = []
            for r in rangs[pg:pg + 6]:
                data.append([c for c in r] + [""] * (2 - len(r)))
            data = [[x for x in row] for row in data]
            rows = [[cell if cell != "" else "" for cell in row] for row in data]
            # une cellule = un petit tableau vertical
            tab = []
            for row in rows:
                tab.append([Table([[p] for p in cell], colWidths=[88 * mm]) if cell != "" else "" for cell in row])
            t = Table(tab, colWidths=[93 * mm, 93 * mm], rowHeights=[42 * mm] * len(tab))
            t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0, colors.white), ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#999999")),
                                   ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
            el.append(t)
            if pg + 6 < len(rangs):
                el.append(PageBreak())
    elif mode == "emargement":
        salles = sorted({l["salle"] for l in lignes})
        for i, s in enumerate(salles):
            el += [Paragraph(f"{ecole}", nn), Paragraph(f"Feuille d'émargement — {titre}", tt),
                   Paragraph(f"Salle {s:02d} · Année scolaire {config.ANNEE_ACTIVE}", nn), Spacer(1, 5)]
            data = [["N° de table", "Nom et prénoms", "Classe", "Signature", "Observations"]]
            for l in [x for x in lignes if x["salle"] == s]:
                data.append([l["numero"], l["nom"], l["classe"], "", ""])
            t = Table(data, colWidths=[30 * mm, 66 * mm, 20 * mm, 40 * mm, 30 * mm], repeatRows=1)
            t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#006633")),
                                   ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTSIZE", (0, 0), (-1, -1), 9),
                                   ("TOPPADDING", (0, 1), (-1, -1), 5), ("BOTTOMPADDING", (0, 1), (-1, -1), 5)]))
            el += [t, Spacer(1, 12), Paragraph("Surveillants : ................................   ................................", nn)]
            if i < len(salles) - 1:
                el.append(PageBreak())
    else:
        el += [Paragraph(ecole, nn), Paragraph(f"{titre} — numéros de table", tt),
               Paragraph(f"Année scolaire {config.ANNEE_ACTIVE} · préfixe {prefixe} · année {yy}", nn), Spacer(1, 6)]
        data = [["N° de table", "Salle", "Rang", "Nom et prénoms", "Classe"]]
        for l in lignes:
            data.append([l["numero"], f"{l['salle']:02d}", l["rang"], l["nom"], l["classe"]])
        t = Table(data, colWidths=[34 * mm, 15 * mm, 15 * mm, 90 * mm, 30 * mm], repeatRows=1)
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#006633")),
                               ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTSIZE", (0, 0), (-1, -1), 9),
                               ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F7F4")])]))
        el.append(t)
    if not el:
        el.append(Paragraph("Aucun candidat.", nn))
    doc.build(el)
    return buf.getvalue()


def xlsx_document(lignes, titre):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Numéros de table"
    ws.append(["N° de table", "Salle", "Rang", "Nom et prénoms", "Classe"])
    for l in lignes:
        ws.append([l["numero"], l["salle"], l["rang"], l["nom"], l["classe"]])
    for col, w in zip("ABCDE", (18, 8, 8, 40, 14)):
        ws.column_dimensions[col].width = w
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def enregistrer(app, H):
    from db import q, ex
    H.DROITS["numeros_table"] = {"admin", "fondateur", "directeur", "secretaire", "responsable", "chef_service", "cp", "agent", "enseignant",
                                 "surveillant", "censeur", "proviseur"}
    ECR = {"admin", "fondateur", "directeur", "secretaire", "responsable", "chef_service", "cp", "proviseur", "censeur"}

    def param(cle, defaut):
        try:
            r = q("SELECT valeur FROM parametres WHERE cle=?", (cle,), un=True)
        except Exception:  # noqa: BLE001
            r = None
        return (r["valeur"] if r and r["valeur"] not in (None, "") else defaut)

    def role():
        from flask import g
        u = g.get("user")
        return (u["role"] if u and "role" in u.keys() else "")

    def classes():
        return [dict(r) for r in q("SELECT id, nom, niveau FROM classes ORDER BY niveau, nom")]

    def defaut_classes(cl):
        cibles = ("CM2", "3e", "3ème", "Tle", "Terminale", "Tle A", "Tle D")
        sel = [c["id"] for c in cl if (c["niveau"] or "").strip() in cibles]
        return sel or [c["id"] for c in cl[:1]]

    def lire():
        cl = classes()
        a = request.args
        yy = annee_court()
        pref = prefixe_ok(a.get("prefixe") or param("numtable_prefixe", "") or code_par_defaut(config.ECOLE.get("nom", "")))
        cap = capacite_ok(a.get("capacite") or param("numtable_capacite", 30))
        larg = largeur_ok(a.get("largeur") or param("numtable_largeur", 3))
        try:
            s0 = max(1, int(a.get("salle0") or 1))
        except ValueError:
            s0 = 1
        ids = [int(x) for x in a.getlist("classe") if x.isdigit()] if a.get("go") else defaut_classes(cl)
        ordre = a.get("ordre") if a.get("ordre") in ("alpha", "melange") else "alpha"
        titre = (a.get("titre") or "Examen blanc").strip()[:80]
        lignes = []
        if ids:
            marq = ",".join("?" * len(ids))
            els = [dict(r) for r in q(f"""SELECT e.id, e.matricule, e.nom, e.prenoms, c.nom AS classe FROM eleves e JOIN classes c ON c.id=e.classe_id
                                          WHERE e.classe_id IN ({marq}) AND e.statut='inscrit'""", tuple(ids))]
            els.sort(key=lambda e: ordre_cle(e, ordre, config.ANNEE_ACTIVE))
            for e, (num, s, r) in zip(els, numerotation(len(els), pref, yy, cap, s0, larg)):
                lignes.append({"numero": num, "salle": s, "rang": r, "nom": f"{e['nom']} {e['prenoms']}", "classe": e["classe"]})
        return dict(cl=cl, ids=ids, pref=pref, cap=cap, larg=larg, s0=s0, ordre=ordre, titre=titre, yy=yy, lignes=lignes)

    @app.route("/numeros-table")
    @H.connexion_requise("numeros_table")
    def numeros_table():
        d = lire()
        # mode « par effectifs » (UP, circonscription, centre) : sans liste de noms
        try:
            n = max(0, min(5000, int(request.args.get("n") or 0)))
        except ValueError:
            n = 0
        pe = prefixe_ok(request.args.get("pe") or "")
        eff = None
        if pe and n:
            eff = numerotation(n, pe, d["yy"], d["cap"], d["s0"], d["larg"])
        return render_template("numeros_table.html", d=d, n=n, pe=pe, eff=eff, ecr=role() in ECR, centres=CENTRES_POBE,
                               qs=request.query_string.decode(), annee=config.ANNEE_ACTIVE, ecole=config.ECOLE.get("nom", ""))

    @app.route("/numeros-table/parametres", methods=["POST"])
    @H.connexion_requise("numeros_table")
    def numeros_table_parametres():
        if role() in ECR:
            for cle, v in (("numtable_prefixe", prefixe_ok(request.form.get("prefixe"))),
                           ("numtable_capacite", str(capacite_ok(request.form.get("capacite")))),
                           ("numtable_largeur", str(largeur_ok(request.form.get("largeur"))))):
                ex("INSERT OR REPLACE INTO parametres (cle, valeur) VALUES (?,?)", (cle, v))
            flash("Paramètres des numéros de table enregistrés.")
        return redirect(url_for("numeros_table"))

    @app.route("/numeros-table/<fmt>")
    @H.connexion_requise("numeros_table")
    def numeros_table_fichier(fmt):
        d = lire()
        mode = fmt.rsplit(".", 1)[0]
        if fmt == "liste.xlsx":
            data = xlsx_document(d["lignes"], d["titre"])
            from flask import send_file
            return send_file(io.BytesIO(data), as_attachment=True, download_name="numeros_de_table.xlsx",
                             mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        if fmt not in ("liste.pdf", "etiquettes.pdf", "emargement.pdf", "effectifs.pdf"):
            from flask import abort
            abort(404)
        ecole = config.ECOLE.get("nom", "")
        if fmt == "effectifs.pdf":
            try:
                n = max(0, min(5000, int(request.args.get("n") or 0)))
            except ValueError:
                n = 0
            pe = prefixe_ok(request.args.get("pe") or "")
            lignes = [{"numero": a, "salle": s, "rang": r, "nom": "", "classe": ""} for a, s, r in numerotation(n, pe, d["yy"], d["cap"], d["s0"], d["larg"])]
            return H.pdf_reponse(pdf_document("liste", d["titre"], lignes, pe, ecole, d["yy"]), f"numeros_de_table_{pe}.pdf")
        return H.pdf_reponse(pdf_document(mode, d["titre"], d["lignes"], d["pref"], ecole, d["yy"]), f"{mode}_numeros_de_table.pdf")
