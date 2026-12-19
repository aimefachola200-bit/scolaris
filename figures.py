# -*- coding: utf-8 -*-
"""v2.9.28 — Bibliothèque de figures pédagogiques (géométrie, monnaie, circulation, schémas).

Chaque figure est une liste de primitives dessinée en SVG (écran) et en PNG (PDF / Word) à partir de la même
description : ``svg(nom, **p)``, ``png(nom, **p)``, ``html(nom, **p)``. Dessins originaux, schématiques."""
import base64
import io
import math

W, H = 360, 240
NOIR, ROUGE, ORANGE, VERT, BLEU, GRIS = "#222", "#c0392b", "#e67e22", "#2e8b57", "#2c6fbb", "#e8e8e8"


def _poly(pts, fill="none", stroke=NOIR, w=2):
    return ("poly", pts, fill, stroke, w)


def _line(a, b, stroke=NOIR, w=2, dash=False):
    return ("line", a, b, stroke, w, dash)


def _circ(c, r, fill="none", stroke=NOIR, w=2):
    return ("circ", c, r, fill, stroke, w)


def _rect(x, y, w, h, fill="none", stroke=NOIR, sw=2, r=0):
    return ("rect", x, y, w, h, fill, stroke, sw, r)


def _txt(p, s, size=16, fill=NOIR, anchor="middle"):
    return ("txt", p, s, size, fill, anchor)


def _pts(*a):
    return [tuple(x) for x in a]


def triangle(a="A", b="B", c="C", **_):
    A, B, C = (60, 200), (300, 200), (150, 40)
    return [_poly([A, B, C], "#eef5ff", BLEU), _txt((A[0] - 14, A[1] + 6), a), _txt((B[0] + 14, B[1] + 6), b),
            _txt((C[0], C[1] - 10), c)]


def rectangle(l="L", w="l", **_):
    return [_rect(60, 60, 240, 120, "#fff6e5", ORANGE), _txt((180, 52), l), _txt((46, 124), w)]


def carre(c="c", **_):
    return [_rect(110, 40, 150, 150, "#eafaf1", VERT), _txt((185, 32), c), _txt((96, 120), c)]


def cercle(**_):
    return [_circ((180, 120), 90, "#eef5ff", BLEU), _circ((180, 120), 3, NOIR, NOIR), _txt((172, 138), "O"),
            _line((180, 120), (270, 120), ROUGE), _txt((228, 112), "r"), _line((90, 120), (180, 120), ROUGE, 1, True)]


def angle_au_centre(deg=72, **_):
    r, cx, cy = 95, 180, 125
    t = math.radians(deg)
    A = (cx + r, cy)
    B = (cx + r * math.cos(t), cy - r * math.sin(t))
    return [_circ((cx, cy), r, "none", BLEU), _line((cx, cy), A, ROUGE), _line((cx, cy), B, ROUGE),
            _line(A, B, NOIR, 1, True), _txt((cx - 14, cy + 6), "O"), _txt((A[0] + 14, A[1] + 6), "A"),
            _txt((B[0], B[1] - 10), "B"), _txt((cx + 38, cy - 10), "%d°" % deg, 14, ROUGE)]


def paralleles(**_):
    return [_line((40, 80), (320, 80), BLEU), _line((40, 160), (320, 160), BLEU), _line((120, 30), (240, 210), ROUGE),
            _txt((330, 76), "(d1)", 14), _txt((330, 166), "(d2)", 14)]


def feu_tricolore(allume="rouge", **_):
    c = {"rouge": ROUGE, "orange": ORANGE, "vert": VERT}
    el = [_rect(140, 20, 80, 200, "#333", "#111", 2, 12)]
    for i, n in enumerate(("rouge", "orange", "vert")):
        el.append(_circ((180, 62 + i * 58), 22, c[n] if n == allume else "#555", "#111", 2))
    return el + [_txt((260, 66), "Stop", 14), _txt((262, 124), "Attention", 14), _txt((258, 182), "Passe", 14)]


def carrefour(**_):
    g = "#cfcfcf"
    return [_rect(0, 90, 360, 60, g, g), _rect(150, 0, 60, 240, g, g), _line((0, 120), (150, 120), "#fff", 2, True),
            _line((210, 120), (360, 120), "#fff", 2, True), _line((180, 0), (180, 90), "#fff", 2, True),
            _line((180, 150), (180, 240), "#fff", 2, True), _txt((180, 124), "Carrefour", 13, "#555"),
            _txt((60, 80), "Route 1", 13), _txt((290, 175), "Route 1", 13), _txt((236, 30), "Route 2", 13)]


def piece(valeur=100, devise="FCFA", **_):
    return [_circ((180, 120), 80, "#d9d9d9", "#888", 4), _circ((180, 120), 64, "none", "#aaa", 2),
            _txt((180, 128), str(valeur), 40), _txt((180, 164), devise, 16)]


_BILLETS = {"FCFA": ("#8ab6d6", "BANQUE CENTRALE"), "EUR": ("#9fd3a8", "EURO"), "USD": ("#bcd6a3", "DOLLAR")}


def billet(valeur=1000, devise="FCFA", **_):
    f, titre = _BILLETS.get(devise, _BILLETS["FCFA"])
    return [_rect(30, 55, 300, 130, f, "#555", 3, 8), _rect(42, 67, 276, 106, "none", "#555", 1, 4),
            _txt((180, 98), titre, 14), _txt((180, 142), "%s %s" % (valeur, devise), 30),
            _txt((180, 172), "Schéma pédagogique", 10, "#555")]


FIGURES = {"triangle": triangle, "rectangle": rectangle, "carre": carre, "cercle": cercle,
           "angle_au_centre": angle_au_centre, "paralleles": paralleles, "feu_tricolore": feu_tricolore,
           "carrefour": carrefour, "piece": piece, "billet": billet}


def _proj(lon, lat):
    return (95 + (lon - 0.7) * 62, 228 - (lat - 6.2) * 33)


_BENIN = [(1.62, 6.28), (2.70, 6.40), (2.78, 7.0), (2.74, 7.8), (3.05, 8.5), (3.6, 9.5), (3.85, 10.5), (3.7, 11.4), (3.3, 11.9),
          (2.4, 12.4), (1.6, 12.0), (1.2, 11.2), (0.8, 10.8), (0.77, 10.3), (1.4, 9.7), (1.6, 8.6), (1.65, 7.5)]
_VILLES = [("Porto-Novo", 2.63, 6.5), ("Cotonou", 2.42, 6.37), ("Abomey", 1.99, 7.18), ("Parakou", 2.6, 9.34),
           ("Natitingou", 1.38, 10.3), ("Kandi", 2.94, 11.13)]


def carte_benin(**_):
    el = [_poly([_proj(*p) for p in _BENIN], "#fdf3d0", NOIR, 2)]
    for n, lo, la in _VILLES:
        x, y = _proj(lo, la)
        el += [_circ((x, y), 3, ROUGE, ROUGE, 1)] + ([_txt((x - 6, y + 12), n, 11, NOIR, "end")] if n == "Cotonou" else [_txt((x + 6, y + 4), n, 11, NOIR, "start")])
    el += [_txt((300, 20), "NIGER", 12, "#555"), _txt((310, 130), "NIGÉRIA", 12, "#555"), _txt((38, 130), "TOGO", 12, "#555"),
           _txt((40, 60), "BURKINA", 11, "#555"), _txt((110, 233), "Océan Atlantique", 12, BLEU),
           _txt((6, 12), "Carte schématique, non à l'échelle", 9, "#777", "start")]
    return el


def circuit_electrique(**_):
    return [_rect(60, 50, 240, 140, "none", NOIR, 3), _rect(40, 100, 20, 40, "#fff", NOIR, 3), _txt((22, 124), "Pile", 11),
            _circ((180, 190), 18, "#fff7c2", ORANGE, 3), _txt((180, 226), "Lampe", 12),
            _rect(150, 42, 60, 16, "#fff", "#fff", 1), _line((150, 50), (200, 28), ROUGE, 3), _txt((180, 18), "Interrupteur", 12),
            _txt((330, 124), "Fil", 12)]


def cellule(**_):
    return [_circ((180, 120), 95, "#e7f5e7", VERT, 3), _circ((180, 120), 30, "#c9b4e8", "#6a4aa0", 3),
            _circ((180, 120), 8, "#6a4aa0", "#6a4aa0", 1), _txt((180, 164), "Noyau", 12), _txt((180, 70), "Cytoplasme", 12),
            _txt((180, 12), "Membrane", 12), _line((180, 16), (180, 26), NOIR, 1)]


def frise(**_):
    el = [_line((30, 120), (330, 120), NOIR, 4), _poly([(330, 112), (346, 120), (330, 128)], NOIR, NOIR, 1)]
    for i, (a, t) in enumerate((("1625", "Royaume d'Allada"), ("1894", "Chute d'Abomey"), ("1960", "Indépendance"))):
        x = 70 + i * 110
        el += [_line((x, 108), (x, 132), ROUGE, 3), _txt((x, 100), a, 14, ROUGE), _txt((x, 154), t, 10)]
    return el + [_txt((180, 200), "Frise chronologique (exemple à adapter)", 10, "#777")]


FIGURES.update({"carte_benin": carte_benin, "circuit_electrique": circuit_electrique, "cellule": cellule, "frise": frise})


def svg(nom, **p):
    if nom == "image":
        import figures_manquantes as _FM
        return _FM.image_svg(**p)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" '
           'aria-label="%s">' % (W, H, W, H, nom.replace("_", " ")), '<rect width="100%" height="100%" fill="#fff"/>']
    for e in FIGURES[nom](**p):
        k = e[0]
        if k == "poly":
            out.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (
                " ".join("%g,%g" % q for q in e[1]), e[2], e[3], e[4]))
        elif k == "line":
            out.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%s"%s/>' % (
                e[1][0], e[1][1], e[2][0], e[2][1], e[3], e[4], ' stroke-dasharray="6 4"' if e[5] else ""))
        elif k == "circ":
            out.append('<circle cx="%g" cy="%g" r="%g" fill="%s" stroke="%s" stroke-width="%s"/>' % (
                e[1][0], e[1][1], e[2], e[3], e[4], e[5]))
        elif k == "rect":
            out.append('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" stroke="%s" stroke-width="%s"/>' % (
                e[1], e[2], e[3], e[4], e[8], e[5], e[6], e[7]))
        else:
            s = str(e[2]).replace("&", "&amp;").replace("<", "&lt;")
            out.append('<text x="%g" y="%g" font-size="%s" fill="%s" text-anchor="%s" font-family="sans-serif">%s</text>' % (
                e[1][0], e[1][1], e[3], e[4], e[5], s))
    return "".join(out) + "</svg>"


def _police(taille):
    from PIL import ImageFont
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
              "DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(p, int(taille))
        except Exception:
            continue
    return ImageFont.load_default()


def png(nom, echelle=2, **p):
    if nom == "image":
        import figures_manquantes as _FM
        return _FM.image_png(**p)
    from PIL import Image, ImageDraw
    s = echelle
    im = Image.new("RGB", (W * s, H * s), "white")
    d = ImageDraw.Draw(im)
    for e in FIGURES[nom](**p):
        k = e[0]
        if k == "poly":
            d.polygon([(x * s, y * s) for x, y in e[1]], fill=None if e[2] == "none" else e[2], outline=e[3], width=e[4] * s)
        elif k == "line":
            if e[5]:
                (x1, y1), (x2, y2) = e[1], e[2]
                L = math.hypot(x2 - x1, y2 - y1) or 1
                t = 0.0
                while t < L:
                    u = min(t + 6, L)
                    d.line([((x1 + (x2 - x1) * t / L) * s, (y1 + (y2 - y1) * t / L) * s), ((x1 + (x2 - x1) * u / L) * s, (y1 + (y2 - y1) * u / L) * s)], fill=e[3], width=e[4] * s)
                    t += 10
            else:
                d.line([(e[1][0] * s, e[1][1] * s), (e[2][0] * s, e[2][1] * s)], fill=e[3], width=e[4] * s)
        elif k == "circ":
            (x, y), r = e[1], e[2]
            d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=None if e[3] == "none" else e[3],
                      outline=e[4], width=e[5] * s)
        elif k == "rect":
            d.rounded_rectangle([e[1] * s, e[2] * s, (e[1] + e[3]) * s, (e[2] + e[4]) * s], radius=e[8] * s,
                                fill=None if e[5] == "none" else e[5], outline=e[6], width=e[7] * s)
        else:
            f = _police(e[3] * s)
            t = str(e[2])
            w = d.textlength(t, font=f)
            x = e[1][0] * s - (w / 2 if e[5] == "middle" else 0)
            d.text((x, e[1][1] * s - e[3] * s * 0.8), t, fill=e[4], font=f)
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def html(nom, legende="", **p):
    img = "data:image/png;base64," + base64.b64encode(png(nom, **p)).decode()
    leg = "<figcaption>%s</figcaption>" % legende if legende else ""
    return '<figure class="fig-ped"><img class="fig-ped" src="%s" alt="%s" style="max-width:100%%">%s</figure>' % (
        img, nom.replace("_", " "), leg)


import re as _re

_REGLES = [
    (r"feux? tricolores?|feux? de (?:signalisation|circulation)", [("feu_tricolore", {"allume": "rouge"}, "Feu rouge : je m'arrête."),
                                                                   ("feu_tricolore", {"allume": "vert"}, "Feu vert : je passe.")]),
    (r"carrefour|code de la route|securit[eé] routi[eè]re|circulation routi[eè]re", [("carrefour", {}, "Un carrefour : deux routes qui se croisent.")]),
    (r"\bfrancs?\b|fcfa|\bcfa\b|pi[eè]ces? de monnaie|\bbillets? de banque|monnaie", [
        ("piece", {"valeur": 100, "devise": "FCFA"}, "Pièce de 100 FCFA"), ("piece", {"valeur": 500, "devise": "FCFA"}, "Pièce de 500 FCFA"),
        ("billet", {"valeur": 1000, "devise": "FCFA"}, "Billet de 1 000 FCFA"), ("billet", {"valeur": 5000, "devise": "FCFA"}, "Billet de 5 000 FCFA")]),
    (r"\beuros?\b|€", [("billet", {"valeur": 10, "devise": "EUR"}, "Billet de 10 euros"), ("billet", {"valeur": 50, "devise": "EUR"}, "Billet de 50 euros")]),
    (r"dollars?|\$", [("billet", {"valeur": 20, "devise": "USD"}, "Billet de 20 dollars")]),
    (r"angle au centre", [("angle_au_centre", {"deg": 72}, "Angle au centre AOB")]),
    (r"cercle|disque|diam[eè]tre|\brayon\b", [("cercle", {}, "Un cercle de centre O et de rayon r")]),
    (r"triangle", [("triangle", {}, "Le triangle ABC")]),
    (r"rectangle", [("rectangle", {}, "Un rectangle de longueur L et de largeur l")]),
    (r"\bcarr[eé]s?\b", [("carre", {}, "Un carré de côté c")]),
    (r"carte du b[eé]nin|situer le b[eé]nin|localisation du b[eé]nin|villes? du b[eé]nin|d[eé]partements? du b[eé]nin|le b[eé]nin et ses voisins", [("carte_benin", {}, "Carte schématique du Bénin et de ses voisins")]),
    (r"circuit (?:[eé]lectrique|simple)|courant [eé]lectrique|[eé]lectrisation", [("circuit_electrique", {}, "Un circuit électrique simple")]),
    (r"cellule", [("cellule", {}, "Une cellule vivante")]),
    (r"frise chronologique|royaume d.allada|ind[eé]pendance du b[eé]nin|dahomey", [("frise", {}, "Une frise chronologique")]),
    (r"parall[eè]les?", [("paralleles", {}, "Deux droites parallèles coupées par une sécante")]),
]


def pour_lecon(texte, maxi=4):  # texte : titre de la leçon
    """Figures utiles à une leçon (d'après son titre / contenus) : liste de (nom, paramètres, légende), au plus ``maxi``."""
    t = (texte or "").lower()
    sortie = []
    for motif, figs in _REGLES:
        if _re.search(motif, t):
            for f in figs:
                if f not in sortie:
                    sortie.append(f)
    return sortie[:maxi]


def bloc_html(texte, titre="Supports visuels"):
    figs = pour_lecon(texte)
    if not figs:
        return ""
    return "<h3>%s</h3><div class=\"fig-ligne\">%s</div>" % (titre, "".join(html(n, l, **p) for n, p, l in figs))


def flowable_pdf(texte, largeur_mm=52, par_ligne=3, SER=None):
    """Tableau ReportLab de figures (légende sous chaque image) ou None."""
    figs = pour_lecon(texte)
    if not figs:
        return None
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Image, Paragraph, Table, TableStyle
    st = ParagraphStyle("figleg", fontName=(SER or {}).get("italique", "Helvetica-Oblique"), fontSize=9, leading=11, alignment=1)
    cases = []
    for n, p, l in figs:
        w = largeur_mm * mm
        im = Image(io.BytesIO(png(n, **p)), width=w, height=w * H / W)
        cases.append([im, Paragraph(l.replace("&", "&amp;"), st)])
    lignes = []
    for i in range(0, len(cases), par_ligne):
        grp = cases[i:i + par_ligne]
        lignes.append([c[0] for c in grp] + [""] * (par_ligne - len(grp)))
        lignes.append([c[1] for c in grp] + [""] * (par_ligne - len(grp)))
    t = Table(lignes, colWidths=[(largeur_mm + 2) * mm] * par_ligne)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t



import figures_manquantes  # noqa: E402,F401  (v2.9.97 : figures deduites des enonces)
import figures_primaire  # noqa: E402,F401  (v2.9.99 : figures des epreuves du primaire)
import figures_plus  # noqa: E402,F401  (v2.9.50 : figures supplémentaires et règles de détection)
