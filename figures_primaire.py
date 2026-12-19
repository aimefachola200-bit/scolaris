# -*- coding: utf-8 -*-
"""v2.9.99 - Figures des epreuves du primaire (CI au CM2) : formes, symetrie axiale, rectangle et ses axes, carre, triangle rectangle,
cercle et diametre, angles, segment. Le SUJET montre les donnees (figure a completer) ; le CORRIGE TYPE montre la construction attendue."""
import math

import figures as F

NOIR, BLEU, GRIS, ROUGE, VERT = F.NOIR, F.BLEU, F.GRIS, F.ROUGE, F.VERT
W, H = F.W, F.H


def _t(p, s, size=15, fill=NOIR, anchor="middle"):
    return F._txt(p, s, size, fill, anchor)


def _grille(x0, y0, nx, ny, c):
    o = []
    for i in range(nx + 1):
        o.append(F._line((x0 + i * c, y0), (x0 + i * c, y0 + ny * c), "#c9d3df", 1))
    for j in range(ny + 1):
        o.append(F._line((x0, y0 + j * c), (x0 + nx * c, y0 + j * c), "#c9d3df", 1))
    return o


def formes_ci(**_):
    """Un rond, un carre, un triangle et un rectangle (a colorier / entourer)."""
    return [F._circ((60, 120), 38, "none", NOIR, 3), F._rect(125, 82, 76, 76, "none", NOIR, 3, 0),
            F._poly([(230, 160), (290, 160), (260, 98)], "none", NOIR, 3), F._rect(300, 100, 50, 56, "none", NOIR, 3, 0)][:3] + \
        [F._rect(116, 190, 130, 36, "none", NOIR, 3, 0)]


def symetrie(pts=((2, 2), (5, 2), (3, 6)), axe=7, corrige=False, noms=("A", "B", "C"), **_):
    """Quadrillage 14 x 9, axe de symetrie vertical (droite d) a x = axe, figure donnee a gauche ; corrige = figure symetrique tracee."""
    c, x0, y0 = 24, 12, 12
    P = lambda g: (x0 + g[0] * c, y0 + g[1] * c)
    o = _grille(x0, y0, 14, 9, c)
    o.append(F._line(P((axe, -0.3)), P((axe, 9.3)), ROUGE, 2, True))
    o.append(_t(P((axe + 0.5, -0.1)), "(d)", 14, ROUGE))
    o.append(F._poly([P(g) for g in pts], "#e3eefa", NOIR, 2))
    for g, n in zip(pts, noms):
        o.append(_t((P(g)[0] - 10, P(g)[1] - 6), n, 14))
    if corrige:
        sy = [(2 * axe - g[0], g[1]) for g in pts]
        o.append(F._poly([P(g) for g in sy], "#e8f6ea", VERT, 2))
        for g, n in zip(sy, noms):
            o.append(_t((P(g)[0] + 12, P(g)[1] - 6), n + "'", 14, VERT))
        for g, s in zip(pts, sy):
            o.append(F._line(P(g), P(s), GRIS, 1, True))
    return o


def rectangle_axes(L="", l="", **_):
    """Rectangle avec ses deux axes de symetrie (corrige)."""
    x, y, w, h = 60, 55, 240, 130
    o = [F._rect(x, y, w, h, "#fff6e5", NOIR, 2, 0), F._line((x + w / 2, y - 14), (x + w / 2, y + h + 14), ROUGE, 2, True),
         F._line((x - 14, y + h / 2), (x + w + 14, y + h / 2), ROUGE, 2, True)]
    if L:
        o.append(_t((x + w / 2, y + h + 32), L, 15, BLEU))
    if l:
        o.append(_t((x + w + 38, y + h / 2 + 5), l, 15, BLEU))
    return o


def rectangle_diagonales(L="", l="", noms="ABCD", **_):
    x, y, w, h = 60, 55, 240, 130
    A, B, C, D = (x, y + h), (x + w, y + h), (x + w, y), (x, y)
    o = [F._rect(x, y, w, h, "#fff6e5", NOIR, 2, 0), F._line(A, C, ROUGE, 2), F._line(B, D, ROUGE, 2), F._circ((x + w / 2, y + h / 2), 3, NOIR, NOIR, 1),
         _t((A[0] - 12, A[1] + 14), noms[0]), _t((B[0] + 12, B[1] + 14), noms[1]), _t((C[0] + 12, C[1] - 6), noms[2]), _t((D[0] - 12, D[1] - 6), noms[3])]
    if L:
        o.append(_t((x + w / 2, y + h + 34), L, 15, BLEU))
    if l:
        o.append(_t((x - 34, y + h / 2 + 5), l, 15, BLEU))
    return o


def carre_trace(cote="", noms="ABCD", **_):
    x, y, s = 100, 40, 150
    A, B, C, D = (x, y + s), (x + s, y + s), (x + s, y), (x, y)
    o = [F._rect(x, y, s, s, "#eaf6ee", NOIR, 2, 0)]
    for p, u, v in ((A, (0, -1), (1, 0)), (B, (0, -1), (-1, 0)), (C, (0, 1), (-1, 0)), (D, (0, 1), (1, 0))):
        o.append(F._poly([(p[0] + u[0] * 12, p[1] + u[1] * 12), (p[0] + (u[0] + v[0]) * 12, p[1] + (u[1] + v[1]) * 12), (p[0] + v[0] * 12, p[1] + v[1] * 12)], "none", NOIR, 1))
    o += [_t((A[0] - 14, A[1] + 14), noms[0]), _t((B[0] + 14, B[1] + 14), noms[1]), _t((C[0] + 14, C[1] - 6), noms[2]), _t((D[0] - 14, D[1] - 6), noms[3])]
    if cote:
        o += [_t((x + s / 2, y + s + 30), cote, 15, BLEU), _t((x - 40, y + s / 2 + 5), cote, 15, BLEU)]
    return o


def cercle_diametre(rayon="", **_):
    cx, cy, r = 180, 115, 85
    o = [F._circ((cx, cy), r, "#eef5fb", NOIR, 2), F._line((cx - r, cy), (cx + r, cy), ROUGE, 2), F._circ((cx, cy), 3, NOIR, NOIR, 1),
         _t((cx - r - 12, cy + 5), "A"), _t((cx + r + 12, cy + 5), "B"), _t((cx, cy + 20), "O")]
    if rayon:
        o += [F._line((cx, cy), (cx + r * 0.7, cy - r * 0.7), BLEU, 2), _t((cx + r * 0.35 - 14, cy - r * 0.35 - 12), rayon, 14, BLEU)]
    return o


def angles(deg=60, **_):
    """Angle droit ABC et angle de `deg` degres CBD (rapporteur)."""
    B = (100, 190)
    r = 190
    o = [F._line(B, (B[0], B[1] - r + 40), NOIR, 2), F._line(B, (B[0] + r + 40, B[1]), NOIR, 2)]
    a = math.radians(deg)
    D = (B[0] + (r - 40) * math.cos(a), B[1] - (r - 40) * math.sin(a))
    o.append(F._line(B, D, ROUGE, 2))
    o.append(F._poly([(B[0], B[1] - 16), (B[0] + 16, B[1] - 16), (B[0] + 16, B[1])], "none", NOIR, 2))
    o.append(_t((B[0] + 68, B[1] - 14), "%d°" % deg, 14, ROUGE))
    o += [_t((B[0] - 12, B[1] + 14), "B"), _t((B[0] - 12, B[1] - r + 34), "A"), _t((B[0] + r + 52, B[1] + 6), "C"), _t((D[0] + 12, D[1] - 2), "D")]
    return o


def segment_trace(longueur="", **_):
    o = [F._line((50, 120), (310, 120), NOIR, 3), _t((38, 126), "A"), _t((322, 126), "B")]
    for i in range(0, 11):
        o.append(F._line((50 + i * 26, 112), (50 + i * 26, 128), NOIR, 1))
    if longueur:
        o.append(_t((180, 92), longueur, 16, BLEU))
    return o


F.FIGURES.update({"formes_ci": formes_ci, "symetrie": symetrie, "rectangle_axes": rectangle_axes, "rectangle_diagonales": rectangle_diagonales,
                  "carre_trace": carre_trace, "cercle_diametre": cercle_diametre, "angles": angles, "segment_trace": segment_trace})
