# -*- coding: utf-8 -*-
"""CEP : centres de composition, ecoles de provenance et statistiques (GESCOL / SCOLARIS, CS et DDEMP).

  - « Ecoles ayant le CM2 » : ecoles de la circonscription ayant des eleves de CM2 cette annee (effectifs transmis ou candidats du
    CEP), effectif de CM2 modifiable (motif) et centre de composition de l'ecole POUR CETTE SAISON ;
  - CHAQUE CENTRE a son onglet et TROIS tableaux (les noms des ecoles n'apparaissent que la) :
      1. liste des ecoles de provenance : candidats inscrits (officiels, libres, total ; garcons, filles, dont handicapes par sexe) ;
      2. ont compose et admis, ecole par ecole (par sexe, dont handicapes par sexe, % d'admis) ;
      3. synthese du centre : inscrits, ont compose, admis par sexe dont handicapes, et taux (presence, reussite) ;
  - LA CIRCONSCRIPTION a DEUX tableaux, compiles a partir des centres (une ligne par centre, sans noms d'ecoles) :
      1. recapitulatif des centres : candidats inscrits ; 2. synthese totale : inscrits, ont compose, admis par sexe dont handicapes, taux ;
  - exports PDF paysage, Word (.docx) et Excel (un classeur, une feuille par tableau), pour la circonscription et pour chaque centre.
Tables : jur_cep_centres (liste des centres par CS et saison), jur_cep_provenance (une ligne par ecole et saison).
"""
import io
import re
import zipfile
from xml.sax.saxutils import escape

from flask import abort, flash, redirect, render_template, request, send_file, url_for

import a_cep as AC
import config
import jur_calc as JC
import m_juridiction as J

CENTRES_POBE = ["POBE-CENTRE", "POBE-NORD", "OKE-OLA", "OKE-ATA", "ONIGBOLO", "TOWE", "POBE/C", "ZONE RESIDENTIELLE"]
CH_SAISIE = ("off_g", "off_f", "off_hg", "off_hf", "lib_g", "lib_f", "lib_hg", "lib_hf",
             "comp_g", "comp_f", "comp_hg", "comp_hf", "adm_g", "adm_f", "adm_hg", "adm_hf")
SCHEMA = """
CREATE TABLE IF NOT EXISTS jur_cep_centres (
    cs_id INTEGER NOT NULL, annee TEXT NOT NULL, centre TEXT NOT NULL, ordre INTEGER DEFAULT 0,
    PRIMARY KEY (cs_id, annee, centre));
CREATE TABLE IF NOT EXISTS jur_cep_provenance (
    annee TEXT NOT NULL, ecole_id INTEGER NOT NULL, centre TEXT, cm2_g INTEGER, cm2_f INTEGER, motif TEXT, maj TEXT,
    PRIMARY KEY (annee, ecole_id));
"""
RECAP = {}          # recap(annee, cs) et specs, exposes pour les tests
RUBRIQUES = ("cm2_g", "cm2_f") + CH_SAISIE


def entier(v):
    try:
        x = int(str(v).strip())
    except (TypeError, ValueError):
        return None
    return x if x >= 0 else None


def n0(v):
    return v or 0


def pct(a, b):
    return round(100.0 * a / b, 1) if b else None


def total_vide():
    return {k: 0 for k in RUBRIQUES}


def completer(l):
    """Totaux derives d'une ligne (ecole, centre ou circonscription) : officiels, libres, inscrits, composes, admis, taux."""
    g = lambda k: n0(l.get(k))
    for p in ("off", "lib"):
        l[f"{p}_t"], l[f"{p}_h"] = g(f"{p}_g") + g(f"{p}_f"), g(f"{p}_hg") + g(f"{p}_hf")
    l["ins_g"], l["ins_f"] = g("off_g") + g("lib_g"), g("off_f") + g("lib_f")
    l["ins_hg"], l["ins_hf"] = g("off_hg") + g("lib_hg"), g("off_hf") + g("lib_hf")
    l["ins_t"], l["ins_h"] = l["ins_g"] + l["ins_f"], l["ins_hg"] + l["ins_hf"]
    for p in ("comp", "adm"):
        l[f"{p}_t"], l[f"{p}_h"] = g(f"{p}_g") + g(f"{p}_f"), g(f"{p}_hg") + g(f"{p}_hf")
    return l


def ajouter(t, l):
    for k in t:
        t[k] += n0(l.get(k))
    return t


# ---------------------------------------------------------------------- specifications de tableaux
# Une specification de tableau sert a l'ecran, au PDF, au Word et a l'Excel :
#   {"titre", "head": [[(texte, colspan, rowspan), ...], ...], "rows": [[...]], "total": [...] | None, "pctcols": {indices}}
def _h(t, cs=1, rs=1):
    return (t, cs, rs)


SOUS = ["G", "F", "T", "H-G", "H-F"]


def spec_inscrits(titre, premiere, lignes, total_label="TOTAL"):
    """lignes : [(libelle, ligne_completee)] ; derniere ligne = total."""
    def cel(l):
        return [l["off_g"], l["off_f"], l["off_t"], l["off_hg"], l["off_hf"], l["lib_g"], l["lib_f"], l["lib_t"], l["lib_hg"], l["lib_hf"],
                l["ins_g"], l["ins_f"], l["ins_t"], l["ins_hg"], l["ins_hf"]]
    rows = [[lib] + cel(l) for lib, l in lignes[:-1]]
    return {"titre": titre,
            "head": [[_h(premiere, 1, 2), _h("Candidats officiels", 5), _h("Candidats libres", 5), _h("Total des candidats inscrits", 5)],
                     [_h(s) for s in SOUS * 3]],
            "rows": rows, "total": [lignes[-1][0]] + cel(lignes[-1][1]) if lignes else None, "pctcols": set(),
            "note": "G = garçons ; F = filles ; T = total ; H-G = dont handicapés garçons ; H-F = dont handicapés filles."}


def spec_resultats(titre, premiere, lignes):
    def cel(l):
        return [l["comp_g"], l["comp_f"], l["comp_t"], l["comp_hg"], l["comp_hf"], l["adm_g"], l["adm_f"], l["adm_t"], l["adm_hg"], l["adm_hf"],
                pct(n0(l["adm_g"]), n0(l["comp_g"])), pct(n0(l["adm_f"]), n0(l["comp_f"])), pct(l["adm_t"], l["comp_t"])]
    return {"titre": titre,
            "head": [[_h(premiere, 1, 2), _h("Ont composé", 5), _h("Admis", 5), _h("Pourcentage d'admis", 3)],
                     [_h(s) for s in SOUS * 2] + [_h("G"), _h("F"), _h("T")]],
            "rows": [[lib] + cel(l) for lib, l in lignes[:-1]], "total": [lignes[-1][0]] + cel(lignes[-1][1]) if lignes else None,
            "pctcols": {11, 12, 13},
            "note": "Pourcentage d'admis = admis ÷ ont composé. H-G / H-F = dont handicapés garçons / filles."}


def spec_synthese(titre, t):
    """Statistique totale : inscrits, ont compose, admis (par sexe, dont handicapes par sexe) et taux de pourcentage."""
    def ligne(lib, p):
        return [lib, t[f"{p}_g"], t[f"{p}_f"], t[f"{p}_t"], t[f"{p}_hg"], t[f"{p}_hf"], t[f"{p}_h"]]
    ins, comp, adm = ligne("Candidats inscrits", "ins"), ligne("Ont composé", "comp"), ligne("Admis", "adm")

    def taux(lib, a, b):
        return [lib] + [pct(n0(a[i]), n0(b[i])) for i in range(1, 7)]
    rows = [ins, comp, adm,
            taux("Taux de présence (ont composé ÷ inscrits)", comp, ins),
            taux("Taux de réussite (admis ÷ ont composé)", adm, comp),
            taux("Admis ÷ inscrits", adm, ins)]
    return {"titre": titre,
            "head": [[_h("Rubrique", 1, 2), _h("Ensemble des candidats", 3), _h("Dont handicapés", 3)],
                     [_h(s) for s in ("Garçons", "Filles", "Total", "Garçons", "Filles", "Total")]],
            "rows": rows, "total": None, "pctrows": {3, 4, 5}, "pctcols": set(),
            "note": "Les taux sont exprimés en pourcentage."}


def fmt(v, pc=False):
    if v is None:
        return "" if not pc else "—"
    if isinstance(v, float) or pc:
        return f"{v:.1f}".replace(".", ",") + " %"
    return str(v)


def cellules_txt(spec):
    """Spec -> (entetes aplatis, lignes de texte, total de texte) pour Excel / Word."""
    pc = spec.get("pctcols") or set()
    pr = spec.get("pctrows") or set()

    def ligne(r, i=None):
        return [(fmt(v, (j in pc) or (i in pr and j > 0)) if j > 0 else str(v)) for j, v in enumerate(r)]
    rows = [ligne(r, i) for i, r in enumerate(spec["rows"])]
    return rows, (ligne(spec["total"]) if spec["total"] else None)


def entetes_plats(spec):
    """En-tetes d'Excel : une seule ligne (groupe + sous-intitule)."""
    h0, h1 = spec["head"][0], spec["head"][1]
    out, k = [], 0
    for t, cs, rs in h0:
        if rs == 2:
            out.append(t)
        else:
            out += [f"{t} - {h1[k + i][0]}" for i in range(cs)]
            k += cs
    return out


# ---------------------------------------------------------------------- rendus : Word et PDF
def docx_paysage(titre, sous_titres, specs, pied):
    """Document Word paysage (.docx) minimal : titre, sous-titres, puis chaque tableau (en-tetes fusionnes, petite police)."""
    W = 15840 - 2 * 700                                    # largeur utile (A4 paysage, marges 1,2 cm) en vingtiemes de point

    def run(t, gras=False, taille=16, coul=None):
        return (f'<w:r><w:rPr>{"<w:b/>" if gras else ""}{f"<w:color w:val={chr(34)}{coul}{chr(34)}/>" if coul else ""}'
                f'<w:sz w:val="{taille}"/></w:rPr><w:t xml:space="preserve">{escape(str(t))}</w:t></w:r>')

    def para(t, gras=False, taille=20, centre=False, avant=0, apres=60, coul=None):
        return (f'<w:p><w:pPr><w:spacing w:before="{avant}" w:after="{apres}"/>{"<w:jc w:val=%scenter%s/>" % (chr(34), chr(34)) if centre else ""}</w:pPr>'
                f'{run(t, gras, taille, coul)}</w:p>')

    def tableau(spec):
        ncol = len(spec["rows"][0] if spec["rows"] else spec["total"]) if (spec["rows"] or spec["total"]) else sum(c[1] for c in spec["head"][0])
        w0 = 4200 if ncol <= 8 else 2300
        wn = (W - w0) // max(ncol - 1, 1)
        grille = f'<w:gridCol w:w="{w0}"/>' + "".join(f'<w:gridCol w:w="{wn}"/>' for _ in range(ncol - 1))
        bord = "".join(f'<w:{b} w:val="single" w:sz="4" w:space="0" w:color="666666"/>' for b in ("top", "left", "bottom", "right", "insideH", "insideV"))
        out = [f'<w:tbl><w:tblPr><w:tblW w:w="{W}" w:type="dxa"/><w:tblBorders>{bord}</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>{grille}</w:tblGrid>']

        def cell(t, larg, span=1, vm=None, fond=None, gras=False, droite=False, coul=None, gauche=False):
            pr = f'<w:tcW w:w="{larg}" w:type="dxa"/>' + (f'<w:gridSpan w:val="{span}"/>' if span > 1 else "") + \
                 (f'<w:vMerge w:val="{vm}"/>' if vm else "") + (f'<w:shd w:val="clear" w:color="auto" w:fill="{fond}"/>' if fond else "")
            p = (f'<w:p><w:pPr><w:spacing w:before="20" w:after="20"/><w:jc w:val="{"right" if droite else ("left" if gauche else "center")}"/></w:pPr>'
                 f'{run(t, gras, 15, coul)}</w:p>') if t is not None else '<w:p/>'
            return f'<w:tc><w:tcPr>{pr}</w:tcPr>{p}</w:tc>'
        # en-tete a deux lignes (la premiere colonne est fusionnee verticalement)
        for ri, hrow in enumerate(spec["head"]):
            cells, col = [], 0
            if ri == 1:
                cells.append(cell(None, w0, vm="continue", fond="1F4E79"))
                col = 1
            for t, cs, rs in hrow:
                larg = w0 if col == 0 else wn * cs
                cells.append(cell(t, larg, span=cs, vm="restart" if rs == 2 else None, fond="1F4E79", gras=True, coul="FFFFFF"))
                col += cs
            out.append(f'<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>{"".join(cells)}</w:tr>')
        rows, tot = cellules_txt(spec)
        for i, r in enumerate(rows):
            out.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(
                cell(v, w0 if j == 0 else wn, droite=j > 0, gauche=j == 0, gras=(i in (spec.get("pctrows") or ())) and j == 0) for j, v in enumerate(r)) + "</w:tr>")
        if tot:
            out.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(
                cell(v, w0 if j == 0 else wn, droite=j > 0, gauche=j == 0, gras=True, fond="E4ECF5") for j, v in enumerate(tot)) + "</w:tr>")
        out.append("</w:tbl>")
        return "".join(out)
    corps = [para(titre, True, 28, True, 0, 40, "1F4E79")]
    corps += [para(s, False, 20, True, 0, 40) for s in sous_titres]
    for sp in specs:
        corps.append(para(sp["titre"], True, 22, False, 200, 60, "1F4E79"))
        corps.append(tableau(sp))
        if sp.get("note"):
            corps.append(para(sp["note"], False, 15, False, 40, 60))
    corps.append(para(pied, False, 14, True, 200, 0, "808080"))
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           f'<w:body>{"".join(corps)}<w:sectPr><w:pgSz w:w="16838" w:h="11906" w:orient="landscape"/>'
           '<w:pgMar w:top="700" w:right="700" w:bottom="700" w:left="700" w:header="400" w:footer="400" w:gutter="0"/></w:sectPr></w:body></w:document>')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr("word/document.xml", doc)
    return buf.getvalue()


def flowable_pdf(spec, utile):
    """Tableau reportlab (flowable) d'une specification, pour les tableaux suivant le premier dans un PDF."""
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, Table, TableStyle
    taille = 7
    st = ParagraphStyle("c", fontName="Helvetica", fontSize=taille, leading=taille + 1.5, alignment=2)
    stg = ParagraphStyle("g", parent=st, alignment=0)
    sth = ParagraphStyle("h", parent=st, fontName="Helvetica-Bold", textColor=colors.white, alignment=1)
    stb = ParagraphStyle("b", parent=st, fontName="Helvetica-Bold")
    stbg = ParagraphStyle("bg", parent=stb, alignment=0)
    rows, tot = cellules_txt(spec)
    ncol = len(spec["rows"][0] if spec["rows"] else spec["total"])
    data = [[""] * ncol for _ in range(2)]
    style = []
    col = 0
    for ri, hrow in enumerate(spec["head"]):
        col = 1 if ri == 1 else 0
        for t, cs, rs in hrow:
            data[ri][col] = Paragraph(escape(t), sth)
            if cs > 1:
                style.append(("SPAN", (col, ri), (col + cs - 1, ri)))
            if rs == 2:
                style.append(("SPAN", (col, 0), (col, 1)))
            col += cs
    for i, r in enumerate(rows):
        gras = i in (spec.get("pctrows") or ())
        data.append([Paragraph(escape(v), (stbg if gras else stg) if j == 0 else (stb if gras else st)) for j, v in enumerate(r)])
    if tot:
        data.append([Paragraph(escape(v), stbg if j == 0 else stb) for j, v in enumerate(tot)])
        style.append(("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E4ECF5")))
    w0 = (95 if ncol <= 8 else 55) * 2.8346              # premiere colonne en points (mm x 2,8346)
    t = Table(data, colWidths=[w0] + [(utile - w0) / max(ncol - 1, 1)] * (ncol - 1), repeatRows=2)
    t.setStyle(TableStyle(style + [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#667085")), ("BACKGROUND", (0, 0), (-1, 1), colors.HexColor("#1F4E79")),
                                   ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
    return t


def enregistrer(app, H):
    q, ex = H.q, H.ex
    H.schema(SCHEMA)
    for k in CH_SAISIE:                                     # tables creees par une version anterieure : colonnes ajoutees
        H.ajouter_colonne("jur_cep_provenance", k, "INTEGER")

    def garde():
        if not config.juridiction() or config.SECONDAIRE:
            abort(404)

    def ddemp():
        return config.EDITION == "ddemp"

    def contexte():
        """Annee et CS de travail : la CS elle-meme, ou la CS choisie dans la DDEMP."""
        a = request.values.get("annee") or J.annee()
        if not re.match(r"^\d{4}-\d{4}$", a):
            a = J.annee()
        if ddemp():
            liste = J.cs_liste()
            cid = request.values.get("cs") or ""
            cs = next((c for c in liste if str(c["id"]) == cid), liste[0] if liste else None)
        else:
            cs = J.cs_courante()
        if not cs:
            abort(404)
        return a, cs

    def retour(a, cs, **extra):
        p = {"annee": a, **extra}
        if ddemp():
            p["cs"] = cs["id"]
        return redirect(url_for("jur_cep_centres", **p))

    # ------------------------------------------------------------------ donnees
    def centres_de(a, cs):
        return [r["centre"] for r in q("SELECT centre FROM jur_cep_centres WHERE cs_id=? AND annee=? ORDER BY ordre, centre", (cs["id"], a))]

    def ecoles_cm2(a, cs):
        """Ecoles de la CS ayant des eleves de CM2 (ou deja affectees) : effectif auto, saisies, centre ; valeurs proposees sinon."""
        effs = J.sections("effectifs", a)
        st = AC.stats(a, cs["id"])["par_ecole"]
        pv = {r["ecole_id"]: dict(r) for r in q("SELECT * FROM jur_cep_provenance WHERE annee=?", (a,))}
        out = []
        for e in J.ecoles(cs_id=cs["id"]):
            if e["type"] != "EP":
                continue
            niv = JC.effectifs(effs.get(e["id"]))["par_niveau"].get("CM2") if effs.get(e["id"]) else None
            s = st.get(e["id"]) or {}
            auto = (niv[0], niv[1]) if niv else (n0(s.get("candidats_g")), n0(s.get("candidats_f")))
            p = pv.get(e["id"]) or {}
            if not (auto[0] + auto[1]) and not p.get("centre") and p.get("cm2_g") is None:
                continue
            cm2 = (p["cm2_g"] if p.get("cm2_g") is not None else auto[0], p["cm2_f"] if p.get("cm2_f") is not None else auto[1])
            l = total_vide()
            l.update(ecole_id=e["id"], nom=e["nom"], zone=e["zone_nom"] or "", centre=p.get("centre") or "", motif=p.get("motif") or "",
                     auto_g=auto[0], auto_f=auto[1], cm2_g=cm2[0], cm2_f=cm2[1], modif=(cm2 != auto))
            propose = {}
            defauts = {"off_g": cm2[0], "off_f": cm2[1], "comp_g": s.get("candidats_g"), "comp_f": s.get("candidats_f"),
                       "adm_g": s.get("admis_g"), "adm_f": s.get("admis_f")}
            for k in CH_SAISIE:
                v = p.get(k)
                propose[k] = v is None
                l[k] = v if v is not None else defauts.get(k, 0)
            l["propose"] = propose
            completer(l)
            out.append(l)
        return out

    def recap(a, cs):
        centres = centres_de(a, cs)
        ecoles = ecoles_cm2(a, cs)
        groupes, glob = [], total_vide()
        noms = list(centres) + [c for c in dict.fromkeys(l["centre"] for l in ecoles if l["centre"]) if c not in centres]
        for c in noms:
            es = [l for l in ecoles if l["centre"] == c]
            t = total_vide()
            for l in es:
                ajouter(t, l)
            ajouter(glob, t)
            groupes.append({"centre": c, "ecoles": es, "t": completer(t)})
        ex("CREATE TABLE IF NOT EXISTS jur_cep_centre_resp (cs_id INTEGER NOT NULL, annee TEXT NOT NULL, centre TEXT NOT NULL, resp_nom TEXT, resp_tel TEXT, PRIMARY KEY (cs_id, annee, centre))")
        resp = {x["centre"]: {"nom": x["resp_nom"] or "", "tel": x["resp_tel"] or ""}
                for x in q("SELECT * FROM jur_cep_centre_resp WHERE cs_id=? AND annee=?", (cs["id"], a))}
        return {"annee": a, "cs": cs, "groupes": groupes, "total": completer(glob), "ecoles": ecoles, "centres": noms, "resp": resp,
                "sans_centre": [l for l in ecoles if not l["centre"]]}

    def tableaux_centre(g, a):
        """Les TROIS tableaux d'un centre : inscrits par ecole, resultats par ecole, synthese."""
        lg = [(l["nom"], l) for l in g["ecoles"]] + [(f"Total {g['centre']}", g["t"])]
        return [spec_inscrits(f"Centre {g['centre']} - liste des écoles de provenance : candidats inscrits", "École de provenance", lg),
                spec_resultats(f"Centre {g['centre']} - ont composé et admis, école par école", "École de provenance", lg),
                spec_synthese(f"Centre {g['centre']} - synthèse : statistiques et taux", g["t"])]

    def tableaux_cs(r):
        lg = [(g["centre"], g["t"]) for g in r["groupes"]] + [("TOTAL CIRCONSCRIPTION", r["total"])]
        return [spec_inscrits("Récapitulatif des centres de composition : candidats inscrits", "Centre de composition", lg),
                spec_synthese("Synthèse de la circonscription : statistiques totales et taux", r["total"])]

    RECAP.update(f=recap, centre=tableaux_centre, cs=tableaux_cs)

    # ------------------------------------------------------------------ pages
    @app.route("/juridiction/cep/centres")
    @H.connexion_requise()
    def jur_cep_centres():
        garde()
        a, cs = contexte()
        r = recap(a, cs)
        onglet = request.args.get("onglet") or "recap"
        if onglet not in ("recap", "ecoles", "centres") and onglet not in r["centres"]:
            onglet = "recap"
        specs = tableaux_cs(r) if onglet == "recap" else []
        g = None
        if onglet in r["centres"]:
            g = next(x for x in r["groupes"] if x["centre"] == onglet)
            specs = tableaux_centre(g, a)
        return render_template("jur_cep_centres.html", r=r, a=a, cs=cs, onglet=onglet, annees=sorted(set(J.annees()) | {a}, reverse=True),
                               cs_liste=J.cs_liste(), DDEMP=ddemp(), saisie=H.peut("jur_cep"), pct=AC.pct, specs=specs, gc=g, fmt=fmt,
                               CENTRES_POBE=CENTRES_POBE, session=AC.session_de(a), CH_SAISIE=CH_SAISIE)

    @app.route("/juridiction/cep/centres/centres", methods=["POST"])
    @H.connexion_requise("jur_cep")
    def jur_cep_centres_liste():
        garde()
        a, cs = contexte()
        act = request.form.get("action")
        if act == "pobe":
            n = 0
            for i, nom in enumerate(CENTRES_POBE, 1):
                if not q("SELECT 1 FROM jur_cep_centres WHERE cs_id=? AND annee=? AND centre=?", (cs["id"], a, nom), un=True):
                    ex("INSERT INTO jur_cep_centres (cs_id, annee, centre, ordre) VALUES (?,?,?,?)", (cs["id"], a, nom, i))
                    n += 1
            flash(f"{n} centre(s) de la CS de Pobè ajouté(s)." if n else "Les centres de la CS de Pobè sont déjà dans la liste.", "success")
            if a == "2026-2027":
                try:
                    import pobe_centres
                    b = pobe_centres.charger(cs["id"])
                    flash(f"Liste officielle 2026-2027 : {b['affectees']} école(s) affectée(s) à leur centre, responsables de centre renseignés.", "success")
                except Exception:  # noqa: BLE001
                    pass
        elif act == "resp":
            ex("CREATE TABLE IF NOT EXISTS jur_cep_centre_resp (cs_id INTEGER NOT NULL, annee TEXT NOT NULL, centre TEXT NOT NULL, resp_nom TEXT, resp_tel TEXT, PRIMARY KEY (cs_id, annee, centre))")
            nom = request.form.get("centre") or ""
            ex("INSERT OR REPLACE INTO jur_cep_centre_resp (cs_id, annee, centre, resp_nom, resp_tel) VALUES (?,?,?,?,?)",
               (cs["id"], a, nom, (request.form.get("resp_nom") or "").strip()[:80], (request.form.get("resp_tel") or "").strip()[:30]))
            flash("Responsable du centre enregistré.", "success")
        elif act == "ajouter":
            nom = re.sub(r"\s+", " ", (request.form.get("centre") or "").strip().upper())[:80]
            if nom and not q("SELECT 1 FROM jur_cep_centres WHERE cs_id=? AND annee=? AND centre=?", (cs["id"], a, nom), un=True):
                m = q("SELECT COALESCE(MAX(ordre),0)+1 n FROM jur_cep_centres WHERE cs_id=? AND annee=?", (cs["id"], a), un=True)["n"]
                ex("INSERT INTO jur_cep_centres (cs_id, annee, centre, ordre) VALUES (?,?,?,?)", (cs["id"], a, nom, m))
                flash("Centre ajouté.", "success")
        elif act == "supprimer":
            nom = request.form.get("centre") or ""
            ex("UPDATE jur_cep_provenance SET centre='' WHERE annee=? AND centre=? AND ecole_id IN (SELECT id FROM jur_ecoles WHERE cs_id=?)",
               (a, nom, cs["id"]))
            ex("DELETE FROM jur_cep_centres WHERE cs_id=? AND annee=? AND centre=?", (cs["id"], a, nom))
            flash("Centre supprimé ; ses écoles de provenance sont à réaffecter.", "success")
        elif act == "reprendre":
            prec = f"{int(a[:4]) - 1}-{int(a[5:]) - 1}"
            n = 0
            for r in q("SELECT centre, ordre FROM jur_cep_centres WHERE cs_id=? AND annee=?", (cs["id"], prec)):
                if not q("SELECT 1 FROM jur_cep_centres WHERE cs_id=? AND annee=? AND centre=?", (cs["id"], a, r["centre"]), un=True):
                    ex("INSERT INTO jur_cep_centres (cs_id, annee, centre, ordre) VALUES (?,?,?,?)", (cs["id"], a, r["centre"], r["ordre"]))
                    n += 1
            flash(f"{n} centre(s) repris de la saison précédente (les écoles de provenance sont à refaire).", "success")
        H.journal("jur_cep_centres", f"{a} {act}")
        return retour(a, cs, onglet="centres")

    def maj_prov(a, eid, **vals):
        if not q("SELECT 1 FROM jur_cep_provenance WHERE annee=? AND ecole_id=?", (a, eid), un=True):
            ex("INSERT INTO jur_cep_provenance (annee, ecole_id) VALUES (?,?)", (a, eid))
        cols = ", ".join(f"{k}=?" for k in vals)
        ex(f"UPDATE jur_cep_provenance SET {cols}, maj=? WHERE annee=? AND ecole_id=?", (*vals.values(), H.maintenant(), a, eid))

    def ecole_de_la_cs(eid, cs):
        e = J.ecole(eid)
        if not e or e["cs_id"] != cs["id"]:
            abort(404)
        return e

    @app.route("/juridiction/cep/centres/ecoles", methods=["POST"])
    @H.connexion_requise("jur_cep")
    def jur_cep_centres_ecoles():
        """Onglet « Ecoles ayant le CM2 » : effectif de CM2 modifiable (avec motif) et centre de chaque ecole."""
        garde()
        a, cs = contexte()
        centres = set(centres_de(a, cs))
        n = 0
        for l in ecoles_cm2(a, cs):
            eid = l["ecole_id"]
            g, f = entier(request.form.get(f"g_{eid}")), entier(request.form.get(f"f_{eid}"))
            centre = (request.form.get(f"c_{eid}") or "").strip()
            if centre and centre not in centres:
                centre = ""
            vals = {"centre": centre, "motif": (request.form.get(f"m_{eid}") or "").strip()[:200]}
            vals["cm2_g"] = None if g is None or g == l["auto_g"] else g
            vals["cm2_f"] = None if f is None or f == l["auto_f"] else f
            maj_prov(a, eid, **vals)
            n += 1
        H.journal("jur_cep_centres", f"{a} ecoles CM2 {n}")
        flash("Écoles de provenance et effectifs de CM2 enregistrés.", "success")
        return retour(a, cs, onglet="ecoles")

    @app.route("/juridiction/cep/centres/centre", methods=["POST"])
    @H.connexion_requise("jur_cep")
    def jur_cep_centres_centre():
        """Onglet d'un centre : ajout / retrait d'une ecole de provenance, saisie des candidats de chaque ecole."""
        garde()
        a, cs = contexte()
        centre = request.form.get("centre") or ""
        if centre not in centres_de(a, cs):
            abort(404)
        act = request.form.get("action")
        if act == "ajouter":
            e = ecole_de_la_cs(entier(request.form.get("ecole")) or 0, cs)
            maj_prov(a, e["id"], centre=centre)
            flash(f"{e['nom']} ajoutée au centre {centre}.", "success")
        elif act == "retirer":
            e = ecole_de_la_cs(entier(request.form.get("ecole")) or 0, cs)
            maj_prov(a, e["id"], centre="")
            flash(f"{e['nom']} retirée du centre {centre}.", "success")
        elif act == "reinit":
            e = ecole_de_la_cs(entier(request.form.get("ecole")) or 0, cs)
            maj_prov(a, e["id"], **{k: None for k in CH_SAISIE})
            flash("Valeurs reprises du CM2 et des résultats du CEP de l'école.", "success")
        else:
            n = 0
            for l in ecoles_cm2(a, cs):
                if l["centre"] != centre:
                    continue
                vals = {}
                for k in CH_SAISIE:
                    v = entier(request.form.get(f"{k}_{l['ecole_id']}"))
                    vals[k] = None if (v is None or (l["propose"][k] and v == l[k])) else v
                maj_prov(a, l["ecole_id"], **vals)
                n += 1
            flash(f"Centre {centre} : {n} école(s) enregistrée(s).", "success")
        H.journal("jur_cep_centres", f"{a} {centre} {act or 'saisie'}")
        return retour(a, cs, onglet=centre)

    # ------------------------------------------------------------------ exports : PDF, Word, Excel
    def document(a, cs, centre):
        """(titre, sous-titres, specs, nom de fichier) du document de la circonscription ou d'un centre."""
        r = recap(a, cs)
        sess = AC.session_de(a)
        if centre:
            g = next((x for x in r["groupes"] if x["centre"] == centre), None)
            if not g:
                abort(404)
            return (f"CEP - CENTRE DE COMPOSITION {centre} - {sess}", [f"Circonscription scolaire de {cs['nom']} - année scolaire {a}"],
                    tableaux_centre(g, a), f"centre_{re.sub(r'[^A-Za-z0-9]+', '_', centre)}_{a}")
        return (f"CEP - STATISTIQUES DES CENTRES DE COMPOSITION - {sess}", [f"Circonscription scolaire de {cs['nom']} - année scolaire {a}"],
                tableaux_cs(r), f"centres_cep_{a}")

    def args_export():
        a, cs = contexte()
        return a, cs, (request.args.get("centre") or None)

    @app.route("/juridiction/cep/centres.pdf")
    @H.connexion_requise()
    def jur_cep_centres_pdf():
        garde()
        a, cs, centre = args_export()
        titre, sous, specs, nom = document(a, cs, centre)
        s = J.structure() or {}
        entete = [("DDEMP", s.get("departement") or ""), ("CS", cs["nom"])]
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.units import mm
        from reportlab.platypus import Spacer
        utile = landscape(A4)[0] - 24 * mm
        p0 = specs[0]
        cols = [[x for (t, cs_, rs) in p0["head"][0] for x in ([t] + [None] * (cs_ - 1))],
                ["^"] + [t for (t, cs_, rs) in p0["head"][1]]]
        rows, tot = cellules_txt(p0)
        apres = [H.pdfs.paragraphe(p0.get("note") or "", 7)]
        for sp in specs[1:]:
            apres += [Spacer(1, 8), H.pdfs.paragraphe(f"<b>{escape(sp['titre'])}</b>", 9), flowable_pdf(sp, utile), H.pdfs.paragraphe(sp.get("note") or "", 7)]
        pdf = H.pdfs.document_tableau(titre, cols, rows, sous_titre=f"{sous[0]}<br/><b>{escape(p0['titre'])}</b>", infos_haut=entete,
                                      largeurs=[60] + [11] * (len(cols[1]) - 1), paysage=True, taille=7, total=tot, apres=apres)
        return H.pdf_reponse(pdf, nom + ".pdf")

    @app.route("/juridiction/cep/centres.docx")
    @H.connexion_requise()
    def jur_cep_centres_docx():
        garde()
        a, cs, centre = args_export()
        titre, sous, specs, nom = document(a, cs, centre)
        pied = ""
        import m_export
        return m_export.reponse_fichier(docx_paysage(titre, sous, specs, pied), nom + ".docx",
                                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document")

    @app.route("/juridiction/cep/centres.xlsx")
    @H.connexion_requise()
    def jur_cep_centres_xlsx():
        garde()
        a, cs, centre = args_export()
        titre, sous, specs, nom = document(a, cs, centre)
        import outils_xlsx as OX
        feuilles = []
        for i, sp in enumerate(specs, 1):
            lignes = [["" if v is None else v for v in r] for r in sp["rows"] + ([sp["total"]] if sp["total"] else [])]
            feuilles.append((f"Tableau {i}", entetes_plats(sp), lignes,
                             {"titre_haut": [cs["nom"], titre, sp["titre"]]}))
        try:
            buf = OX.classeur(feuilles)
        except OX.ExcelIndisponible:
            abort(501)
        return send_file(buf, mimetype=OX.MIME_XLSX, as_attachment=True, download_name=nom + ".xlsx")
