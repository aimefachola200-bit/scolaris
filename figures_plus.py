# -*- coding: utf-8 -*-
"""v2.9.50 : figures supplémentaires pour les épreuves (mathématiques du primaire au secondaire, éveil).

Mêmes primitives que ``figures.py`` (poly, line, circ, rect, txt) : le dessin sort en SVG, en PNG (PDF / Word) et en HTML.
Les figures reçoivent les LONGUEURS DE L'ÉNONCÉ (étiquettes), pas de légende qui donnerait la réponse."""
import math

import figures as F

NOIR, ROUGE, VERT, BLEU, GRIS = F.NOIR, F.ROUGE, F.VERT, F.BLEU, F.GRIS
W, H = F.W, F.H


def _t(p, s, size=15, fill=NOIR, anchor="middle"):
    return F._txt(p, s, size, fill, anchor)


def _angle_droit(a, u, v, k=14):
    """Petit carré d'angle droit au sommet a, entre les directions u et v (vecteurs unitaires)."""
    p1 = (a[0] + u[0] * k, a[1] + u[1] * k)
    p2 = (a[0] + (u[0] + v[0]) * k, a[1] + (u[1] + v[1]) * k)
    p3 = (a[0] + v[0] * k, a[1] + v[1] * k)
    return F._poly([p1, p2, p3], "none", NOIR, 2)


def triangle_rectangle(a="A", b="B", c="C", ab="", ac="", bc="", angle="", **_):
    """Triangle rectangle en A (A en bas à gauche) : étiquettes des côtés (ab, ac, bc) et d'un angle (en B ou C)."""
    A, B, C = (95, 190), (95, 40), (300, 190)
    o = [F._poly([A, B, C], "#eef5fb", NOIR, 2), _angle_droit(A, (0, -1), (1, 0))]
    o += [_t((A[0] - 18, A[1] + 6), a, 17), _t((B[0] - 18, B[1] + 2), b, 17), _t((C[0] + 16, C[1] + 6), c, 17)]
    if ab:
        o.append(_t((A[0] - 42, 118), ab, 14, BLEU))
    if ac:
        o.append(_t((200, A[1] + 22), ac, 14, BLEU))
    if bc:
        o.append(_t((215, 100), bc, 14, BLEU))
    if angle:
        o.append(_t((B[0] + 28, B[1] + 38), angle, 14, ROUGE))
    return o


def thales(ab="", ad="", ac="", ae="", de="", bc="", **_):
    """Triangle ABC, D sur [AB], E sur [AC], (DE) // (BC)."""
    A, B, C = (180, 30), (50, 200), (320, 200)
    k = 0.45
    D = (A[0] + k * (B[0] - A[0]), A[1] + k * (B[1] - A[1]))
    E = (A[0] + k * (C[0] - A[0]), A[1] + k * (C[1] - A[1]))
    o = [F._poly([A, B, C], "#fff8e6", NOIR, 2), F._line(D, E, ROUGE, 3)]
    o += [F._circ(D, 3, NOIR), F._circ(E, 3, NOIR)]
    o += [_t((A[0], A[1] - 8), "A", 17), _t((B[0] - 14, B[1] + 8), "B", 17), _t((C[0] + 14, C[1] + 8), "C", 17), _t((D[0] - 14, D[1]), "D", 17), _t((E[0] + 14, E[1]), "E", 17)]
    if ad:
        o.append(_t(((A[0] + D[0]) / 2 - 24, (A[1] + D[1]) / 2), ad, 13, BLEU))
    if ab:
        o.append(_t(((D[0] + B[0]) / 2 - 24, (D[1] + B[1]) / 2), ab, 13, BLEU))
    if ac:
        o.append(_t(((E[0] + C[0]) / 2 + 24, (E[1] + C[1]) / 2), ac, 13, BLEU))
    if ae:
        o.append(_t(((A[0] + E[0]) / 2 + 24, (A[1] + E[1]) / 2), ae, 13, BLEU))
    if de:
        o.append(_t(((D[0] + E[0]) / 2, D[1] - 8), de, 13, BLEU))
    if bc:
        o.append(_t(((B[0] + C[0]) / 2, B[1] + 20), bc, 13, BLEU))
    return o


def repere(points=(("A", 1, 2), ("B", 4, 3)), xmax=6, ymax=5, relier=False, **_):
    """Repère orthonormé quadrillé avec des points nommés."""
    x0, y0, u = 40, 205, 34
    o = []
    for i in range(xmax + 1):
        o.append(F._line((x0 + i * u, y0), (x0 + i * u, y0 - ymax * u), "#ddd", 1))
        o.append(_t((x0 + i * u, y0 + 16), str(i), 11))
    for j in range(ymax + 1):
        o.append(F._line((x0, y0 - j * u), (x0 + xmax * u, y0 - j * u), "#ddd", 1))
        o.append(_t((x0 - 12, y0 - j * u + 4), str(j), 11))
    o += [F._line((x0, y0), (x0 + xmax * u + 10, y0), NOIR, 2), F._line((x0, y0), (x0, y0 - ymax * u - 10), NOIR, 2)]
    pts = [(n, x0 + x * u, y0 - y * u) for n, x, y in points]
    if relier and len(pts) > 1:
        for a, b in zip(pts, pts[1:]):
            o.append(F._line((a[1], a[2]), (b[1], b[2]), ROUGE, 2))
    for n, px, py in pts:
        o += [F._circ((px, py), 4, ROUGE, ROUGE), _t((px + 10, py - 8), n, 14, ROUGE)]
    return o


def droite_graduee(a=-3, b=5, points=(("A", -2), ("B", 3)), **_):
    """Droite graduée de a à b avec des points nommés (leur abscisse n'est PAS écrite)."""
    x0, x1, y = 30, 330, 120
    n = b - a
    u = (x1 - x0) / n
    o = [F._line((x0 - 10, y), (x1 + 14, y), NOIR, 2)]
    for i in range(n + 1):
        x = x0 + i * u
        o += [F._line((x, y - 6), (x, y + 6), NOIR, 2), _t((x, y + 24), str(a + i), 12)]
    for nom, v in points:
        px = x0 + (v - a) * u
        o += [F._circ((px, y), 4, ROUGE, ROUGE), _t((px, y - 14), nom, 15, ROUGE)]
    return o


def pave(L="", l="", h="", **_):
    """Pavé droit en perspective cavalière avec les trois dimensions."""
    dx, dy = 60, -40
    x0, y0, w, hh = 60, 190, 170, 100
    f = [(x0, y0), (x0 + w, y0), (x0 + w, y0 - hh), (x0, y0 - hh)]
    g = [(x + dx, y + dy) for x, y in f]
    o = [F._poly(f, "#eef5fb", NOIR, 2), F._poly([f[3], f[2], g[2], g[3]], "#dde9f5", NOIR, 2), F._poly([f[1], g[1], g[2], f[2]], "#cfdff0", NOIR, 2)]
    o.append(F._line(f[0], g[0], NOIR, 2, True))
    o += [_t((x0 + w / 2, y0 + 20), L, 14, BLEU), _t((x0 + w + dx + 34, y0 - hh / 2 + dy / 2 + 6), h, 14, BLEU), _t((x0 + w + dx / 2 + 26, y0 + dy / 2 + 12), l, 14, BLEU)]
    return o


def cylindre(r="", h="", **_):
    cx, top, bas, rx, ry = 160, 60, 180, 70, 18
    o = [F._rect(cx - rx, top, 2 * rx, bas - top, "#eef5fb", "#eef5fb", 1), F._line((cx - rx, top), (cx - rx, bas), NOIR, 2), F._line((cx + rx, top), (cx + rx, bas), NOIR, 2)]
    # ellipses approximées par des polygones
    def ell(cy, plein=True):
        return [(cx + rx * math.cos(t / 20 * math.pi), cy + ry * math.sin(t / 20 * math.pi) * (1 if plein else 1)) for t in range(0, 41 if plein else 21)]
    o.append(F._poly(ell(top), "#dde9f5", NOIR, 2))
    o.append(F._poly([(cx + rx * math.cos(t / 20 * math.pi), bas + ry * math.sin(t / 20 * math.pi)) for t in range(0, 21)], "none", NOIR, 2))
    o.append(F._line((cx, top), (cx + rx, top), ROUGE, 2, True))
    if r:
        o.append(_t((cx + rx / 2, top - 6), r, 14, ROUGE))
    if h:
        o.append(_t((cx + rx + 28, (top + bas) / 2), h, 14, BLEU))
    return o


def cone(r="", h="", **_):
    cx, top, bas, rx, ry = 160, 40, 180, 80, 20
    o = [F._poly([(cx, top), (cx - rx, bas), (cx + rx, bas)], "#eef5fb", NOIR, 2)]
    o.append(F._poly([(cx + rx * math.cos(t / 20 * math.pi), bas + ry * math.sin(t / 20 * math.pi)) for t in range(0, 21)], "none", NOIR, 2))
    o += [F._line((cx, top), (cx, bas), ROUGE, 2, True), F._line((cx, bas), (cx + rx, bas), ROUGE, 2, True)]
    if h:
        o.append(_t((cx - 16, (top + bas) / 2), h, 14, BLEU))
    if r:
        o.append(_t((cx + rx / 2, bas + 16), r, 14, ROUGE))
    return o


def histogramme(valeurs=(4, 7, 5, 9, 6), etiquettes=("A", "B", "C", "D", "E"), titre="", **_):
    """Diagramme en bâtons / histogramme dont les graduations de l'axe vertical sont écrites."""
    x0, y0, hmax = 50, 200, 150
    m = max(valeurs)
    pas = 1 if m <= 10 else 2 if m <= 20 else 5 if m <= 50 else 10 if m <= 100 else 50
    top = (m // pas + 1) * pas
    o = [F._line((x0, y0), (x0, y0 - hmax - 10), NOIR, 2), F._line((x0, y0), (x0 + 290, y0), NOIR, 2)]
    for v in range(0, top + 1, pas):
        y = y0 - v / top * hmax
        o += [F._line((x0 - 4, y), (x0, y), NOIR, 2), _t((x0 - 14, y + 4), str(v), 11)]
    n = len(valeurs)
    bw = 250 / n
    for i, v in enumerate(valeurs):
        x = x0 + 14 + i * bw
        hv = v / top * hmax
        o += [F._rect(x, y0 - hv, bw * 0.62, hv, "#9cc3e8", NOIR, 2, 0), _t((x + bw * 0.31, y0 + 16), str(etiquettes[i]) if i < len(etiquettes) else "", 12)]
    if titre:
        o.append(_t((190, 22), titre, 14))
    return o


def courbe_affine(a=1, b=0, xmax=5, **_):
    """Droite représentant x ↦ ax + b dans un repère quadrillé (graduations seules)."""
    ymin, ymax = min(0, b, a * xmax + b), max(a * xmax + b, b, 1)
    x0, u = 60, 280 / xmax
    yb = 190
    uy = 150 / max(ymax - ymin, 1)
    o = []
    for i in range(xmax + 1):
        x = x0 + i * u
        o += [F._line((x, 40), (x, yb), "#e4e4e4", 1), _t((x, yb + 16), str(i), 11)]
    for v in range(int(math.floor(ymin)), int(math.ceil(ymax)) + 1):
        y = yb - (v - ymin) * uy
        o += [F._line((x0, y), (x0 + 280, y), "#e4e4e4", 1), _t((x0 - 12, y + 4), str(v), 11)]
    o += [F._line((x0, 40), (x0, yb), NOIR, 2), F._line((x0, yb - (0 - ymin) * uy), (x0 + 285, yb - (0 - ymin) * uy), NOIR, 2)]
    p1, p2 = (x0, yb - (b - ymin) * uy), (x0 + xmax * u, yb - (a * xmax + b - ymin) * uy)
    o.append(F._line(p1, p2, ROUGE, 3))
    return o


def rectangle_cote(L="", l="", **_):
    """Rectangle avec ses dimensions (le périmètre et l'aire ne sont pas donnés)."""
    x, y, w, h = 70, 60, 220, 120
    return [F._rect(x, y, w, h, "#eaf6ee", NOIR, 2, 0), _t((x + w / 2, y + h + 22), L, 15, BLEU), _t((x - 26, y + h / 2 + 4), l, 15, BLEU)]


def cycle_eau(**_):
    """Cycle de l'eau : mer, évaporation, nuage, pluie, ruissellement."""
    o = [F._rect(0, 175, 360, 65, "#a9d3ee", "#a9d3ee", 1, 0), F._poly([(200, 175), (260, 110), (330, 175)], "#8fb98f", NOIR, 2)]
    o.append(F._circ((60, 40), 18, "#ffd34d", "#e6a800"))
    for cx, cy, r in ((160, 60, 22), (185, 50, 26), (212, 62, 22)):
        o.append(F._circ((cx, cy), r, "#f2f2f2", "#bbb"))
    for x in (60, 90, 120):
        o += [F._line((x, 170), (x, 110), "#e67e22", 2, True), _t((x, 100), "↑", 16, "#e67e22")]
    for x in (170, 190, 210):
        o += [F._line((x, 92), (x - 6, 125), BLEU, 2), ]
    o += [_t((90, 215), "mer", 14), _t((260, 150), "montagne", 12), _t((100, 70), "soleil", 11, "#7a5a00")]
    return o


def chaine_alimentaire(maillons=("herbe", "sauterelle", "oiseau", "serpent"), **_):
    """Chaîne alimentaire : maillons reliés par des flèches « est mangé par »."""
    n = len(maillons)
    w = 318 / n
    o = []
    for i, m in enumerate(maillons):
        x = 30 + i * (w + 8)
        o += [F._rect(x, 90, w - 18, 50, "#fff1c9" if i else "#d8efc8", NOIR, 2, 8), _t((x + (w - 18) / 2, 120), m, 12)]
        if i < n - 1:
            o += [F._line((x + w - 18, 115), (x + w - 2, 115), ROUGE, 2), _t((x + w - 5, 111), "›", 18, ROUGE)]
    return o


def thermometre(t=37, mini=30, maxi=42, **_):
    """Thermomètre médical gradué : on lit la température."""
    x, y0, y1 = 170, 190, 40
    o = [F._rect(x - 9, y1, 18, y0 - y1, "#fff", NOIR, 2, 9), F._circ((x, y0 + 8), 15, ROUGE, NOIR, 2)]
    h = (t - mini) / (maxi - mini) * (y0 - y1 - 14)
    o.append(F._rect(x - 4, y0 - h, 8, h + 6, ROUGE, ROUGE, 1, 0))
    for v in range(mini, maxi + 1):
        y = y0 - (v - mini) / (maxi - mini) * (y0 - y1 - 14)
        o += [F._line((x + 9, y), (x + (18 if v % 2 == 0 else 14), y), NOIR, 2)]
        if v % 2 == 0:
            o.append(_t((x + 34, y + 4), str(v), 11))
    return o


def balance(gauche="", droite="", **_):
    """Balance de Roberval : masses marquées (le sens de l'inclinaison reste à interpréter)."""
    o = [F._line((180, 60), (180, 190), NOIR, 4), F._line((130, 190), (230, 190), NOIR, 5), F._line((80, 60), (280, 60), NOIR, 4)]
    for cx, lab in ((80, gauche), (280, droite)):
        o += [F._line((cx, 60), (cx - 30, 120), NOIR, 2), F._line((cx, 60), (cx + 30, 120), NOIR, 2), F._line((cx - 40, 120), (cx + 40, 120), NOIR, 4), _t((cx, 108), lab, 13, ROUGE)]
    return o


def polygone_regulier(n=5, nom=True, **_):
    c, r = (180, 120), 90
    pts = [(c[0] + r * math.sin(2 * math.pi * k / n), c[1] - r * math.cos(2 * math.pi * k / n)) for k in range(n)]
    o = [F._poly(pts, "#eef5fb", NOIR, 2), F._circ(c, 3, NOIR)]
    if nom:
        for k, (x, y) in enumerate(pts):
            o.append(_t((c[0] + (x - c[0]) * 1.16, c[1] + (y - c[1]) * 1.16 + 5), chr(65 + k), 15))
    return o


F.FIGURES.update({"triangle_rectangle": triangle_rectangle, "thales": thales, "repere": repere, "droite_graduee": droite_graduee, "pave": pave,
                  "cylindre": cylindre, "cone": cone, "histogramme": histogramme, "courbe_affine": courbe_affine, "rectangle_cote": rectangle_cote,
                  "cycle_eau": cycle_eau, "chaine_alimentaire": chaine_alimentaire, "thermometre": thermometre, "balance": balance,
                  "polygone_regulier": polygone_regulier})


# règles de détection (texte d'une épreuve ou d'une leçon -> figures) ajoutées à celles de figures.py
F._REGLES.extend([
    (r"th[ée]or[èe]me de thal[èe]s|thal[èe]s", [("thales", {}, "Triangle et droites parallèles (Thalès)")]),
    (r"pythagore|triangle rectangle|rectangle en [A-Z]\b", [("triangle_rectangle", {}, "Triangle rectangle")]),
    (r"rep[èe]re orthonorm|rep[èe]re cart[ée]sien|coordonn[ée]es d.un point", [("repere", {"points": (("A", 1, 2), ("B", 4, 3))}, "Repère orthonormé")]),
    (r"droite gradu[ée]e|abscisse d.un point", [("droite_graduee", {"a": -4, "b": 4, "points": (("A", -2), ("B", 3))}, "Droite graduée")]),
    (r"parall[ée]l[ée]pip[èe]de|pav[ée] droit|\bpav[ée]\b", [("pave", {}, "Pavé droit")]),
    (r"cylindre", [("cylindre", {}, "Cylindre")]),
    (r"\bc[ôo]ne\b|entonnoir", [("cone", {}, "Cône")]),
    (r"cycle de l.eau|[ée]vaporation|condensation", [("cycle_eau", {}, "Le cycle de l'eau")]),
    (r"cha[iî]ne alimentaire|pr[ée]dateur", [("chaine_alimentaire", {}, "Une chaîne alimentaire")]),
    (r"pentagone|polygone r[ée]gulier", [("polygone_regulier", {"n": 5}, "Pentagone régulier")]),
    (r"hexagone", [("polygone_regulier", {"n": 6}, "Hexagone régulier")]),
])
