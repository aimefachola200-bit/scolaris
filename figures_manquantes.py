# -*- coding: utf-8 -*-
"""v2.9.96 - Figures de geometrie des epreuves dont l'enonce renvoie a « la figure ci-dessous » sans la donner.
Seules sont dessinees les figures ENTIEREMENT determinees par l'enonce (solide et noms des sommets, milieux, centres) ;
aucune longueur-reponse n'est ecrite. Les epreuves dont la figure depend d'un dessin non decrit n'en recoivent pas."""
import math
import os

import figures as F

NOIR, BLEU, GRIS = F.NOIR, F.BLEU, F.GRIS
_K = 0.5


def _p3(v, s, ox, oy):
    x, y, z = v
    return (ox + (x + _K * y * 0.866) * s, oy - (z + _K * y * 0.5) * s)


def _dans_enveloppe(p, pts):
    """Vrai si p est a l'interieur de l'enveloppe convexe de pts."""
    pts = sorted(set(pts))
    if len(pts) < 3:
        return False
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    h = []
    for seq in (pts, pts[::-1]):
        part = []
        for q in seq:
            while len(part) >= 2 and cr(part[-2], part[-1], q) <= 0:
                part.pop()
            part.append(q)
        h += part[:-1]
    return all(cr(h[i], h[(i + 1) % len(h)], p) > 1 for i in range(len(h)))


def _solide(sommets, aretes, cachees=(), faces=(), points=(), s=60, ox=70, oy=205, remplis=()):
    """sommets {nom:(x,y,z)} ; aretes [(a,b)] ; cachees = aretes en pointilles ; points = [(nom,(x,y,z))] (milieux...)."""
    P = {k: _p3(v, s, ox, oy) for k, v in sommets.items()}
    P.update({k: _p3(v, s, ox, oy) for k, v in points})
    xs = [p[0] for p in P.values()]
    ys = [p[1] for p in P.values()]
    # recentrage dans le cadre 360x240
    dx = (F.W - (max(xs) + min(xs))) / 2
    dy = (F.H - (max(ys) + min(ys))) / 2
    P = {k: (x + dx, y + dy) for k, (x, y) in P.items()}
    cx = sum(p[0] for p in P.values()) / len(P)
    cy = sum(p[1] for p in P.values()) / len(P)
    o = []
    for f in remplis:
        o.append(F._poly([P[k] for k in f], "#e3eefa", "none", 0))
    ch = {tuple(sorted(a)) for a in cachees}
    for a, b in aretes:
        o.append(F._line(P[a], P[b], NOIR, 2, tuple(sorted((a, b))) in ch))
    for k, (x, y) in P.items():
        pt = k in dict(points)
        if pt:
            o.append(F._circ((x, y), 2.5, NOIR, NOIR, 1))
        vx, vy = x - cx, y - cy
        n = math.hypot(vx, vy) or 1
        if pt:
            o.append(F._txt((x + 10, y - 7), k, 15, BLEU))
        elif _dans_enveloppe((x, y), [q for kk, q in P.items() if kk != k]):
            o.append(F._txt((x + 11, y + 17), k, 15, BLEU if pt else NOIR))
        else:
            o.append(F._txt((x + 13 * vx / n, y + 13 * vy / n + 5), k, 15, BLEU if pt else NOIR))
    return o


def _cube_pts(n="ABCDEFGH", a=1.0, h=None):
    h = a if h is None else h
    A, B, C, D, E, Fp, G, H = n
    return {A: (0, 0, 0), B: (a, 0, 0), C: (a, a, 0), D: (0, a, 0), E: (0, 0, h), Fp: (a, 0, h), G: (a, a, h), H: (0, a, h)}


def _cube_aretes(n="ABCDEFGH"):
    A, B, C, D, E, Fp, G, H = n
    return [(A, B), (B, C), (C, D), (D, A), (E, Fp), (Fp, G), (G, H), (H, E), (A, E), (B, Fp), (C, G), (D, H)], [(D, A), (D, C), (D, H)]


def cube(noms="ABCDEFGH", pyramide="", **_):
    """Cube ABCDEFGH (ABCD en bas, EFGH en haut). pyramide='EBGF' : pyramide tracee a l'interieur (pointilles)."""
    S = _cube_pts(noms)
    ar, ca = _cube_aretes(noms)
    ca = list(ca)
    if pyramide:
        a, b, c, d = pyramide
        extra = [(a, b), (a, c), (a, d), (b, c), (b, d), (c, d)]
        ar = ar + [e for e in extra if tuple(sorted(e)) not in {tuple(sorted(x)) for x in ar}]
    return _solide(S, ar, ca, s=95, oy=215)


def pyramide(base="ABCD", sommet="S", centre="O", **_):
    """Pyramide reguliere a base carree, hauteur [SO] en pointilles."""
    A, B, C, D = base
    S = {A: (0, 0, 0), B: (1.5, 0, 0), C: (1.5, 1.5, 0), D: (0, 1.5, 0), sommet: (0.75, 0.75, 1.5)}
    ar = [(A, B), (B, C), (C, D), (D, A), (sommet, A), (sommet, B), (sommet, C), (sommet, D)]
    ca = [(D, A), (D, C), (sommet, D)]
    # centre O et hauteur
    pts = [(centre, (0.75, 0.75, 0))]
    ar.append((sommet, centre))
    ca.append((sommet, centre))
    return _solide(S, ar, ca, points=pts, s=80, oy=215)


def tetraedre(S="S", M="M", N="N", Q="Q", milieux=("K", "L", "P"), **_):
    """Tetraedre SMNQ (base MNQ), milieux K de [SM], L de [SN], P de [SQ]."""
    V = {M: (0, 0, 0), N: (2, 0, 0), Q: (1.9, 1.5, 0), S: (0.9, 0.5, 1.8)}
    ar = [(M, N), (N, Q), (Q, M), (S, M), (S, N), (S, Q)]
    ca = [(Q, M)]
    mid = lambda a, b: tuple((x + y) / 2 for x, y in zip(V[a], V[b]))
    K, L, P = milieux
    pts = [(K, mid(S, M)), (L, mid(S, N)), (P, mid(S, Q))]
    ar += [(K, L), (K, P), (L, P)]
    ca += [(K, P)]
    return _solide(V, ar, ca, points=pts, s=85, oy=215)


def bipyramide(base="ABCD", hauts=("E", "F"), centre="I", **_):
    """Deux pyramides identiques de base commune carree ABCD de centre I (sommets E au-dessus, F au-dessous)."""
    A, B, C, D = base
    E, Fp = hauts
    V = {A: (0, 0, 0), B: (1.4, 0, 0), C: (1.4, 1.4, 0), D: (0, 1.4, 0), E: (0.7, 0.7, 1.2), Fp: (0.7, 0.7, -1.2)}
    ar = [(A, B), (B, C), (C, D), (D, A)] + [(E, x) for x in base] + [(Fp, x) for x in base]
    ca = [(D, A), (D, C), (E, D), (Fp, D)]
    return _solide(V, ar, ca, points=[(centre, (0.7, 0.7, 0))], s=70, oy=150)


def pave_pyramide(noms="ABCDEFGH", sommet="S", centre="O", milieu_gh="I", centre_bcgf="J", **_):
    """Pave droit ABCDEFGH (base EFGH carree) surmonte d'une pyramide reguliere SEFGH ; I milieu de [GH], J centre de BCGF."""
    A, B, C, D, E, Fp, G, H = noms
    a, h = 1.4, 1.0
    V = _cube_pts(noms, a, h)
    V[sommet] = (a / 2, a / 2, h + 1.0)
    ar, ca = _cube_aretes(noms)
    ar = ar + [(sommet, E), (sommet, Fp), (sommet, G), (sommet, H)]
    ca = list(ca) + [(sommet, H)]
    pts = [(centre, (a / 2, a / 2, h)), (milieu_gh, (a / 2, a, h)), (centre_bcgf, (a, a / 2, h / 2))]
    return _solide(V, ar, ca, points=pts, s=62, oy=215)


def cube_pyramide(noms="ABCDEFGH", sommet="S", **_):
    """Cube ABCDEFGH surmonte de la pyramide reguliere SEFGH."""
    A, B, C, D, E, Fp, G, H = noms
    V = _cube_pts(noms, 1.2, 1.2)
    V[sommet] = (0.6, 0.6, 2.0)
    ar, ca = _cube_aretes(noms)
    ar = ar + [(sommet, E), (sommet, Fp), (sommet, G), (sommet, H)]
    ca = list(ca) + [(sommet, H)]
    return _solide(V, ar, ca, s=62, oy=215)


def carre_inscrit(noms="ABCD", pts="MNPQ", **_):
    """Carre ABCD ; M sur [AB], N sur [BC], P sur [CD], Q sur [AD] avec AM = BN = CP = DQ (= x)."""
    A, B, C, D = noms
    M, N, P, Q = pts
    x0, y0, c = 90, 20, 190
    t = 0.32
    a = (x0, y0 + c)
    b = (x0 + c, y0 + c)
    cc = (x0 + c, y0)
    d = (x0, y0)
    pa = lambda u, v, k: (u[0] + (v[0] - u[0]) * k, u[1] + (v[1] - u[1]) * k)
    m, n, p, q = pa(a, b, t), pa(b, cc, t), pa(cc, d, t), pa(d, a, t)
    o = [F._poly([a, b, cc, d], "#eef5fb", NOIR, 2), F._poly([m, n, p, q], "#cfdff0", BLEU, 2)]
    for pt, nm, dx, dy in ((a, A, -14, 16), (b, B, 14, 16), (cc, C, 14, -4), (d, D, -14, -4), (m, M, 0, 18), (n, N, 14, 5), (p, P, 0, -8), (q, Q, -14, 5)):
        o.append(F._txt((pt[0] + dx, pt[1] + dy), nm, 15, BLEU if nm in pts else NOIR))
    o.append(F._txt((pa(a, m, .5)[0], a[1] + 16), "x", 14, GRIS and "#555"))
    return o


def quadrilatere_milieux(noms="ABCD", milieux="IJKL", **_):
    """Quadrilatere ABCD quelconque ; I, J, K, L milieux de [AB], [BC], [CD], [DA] (leur quadrilatere est trace)."""
    A, B, C, D = noms
    I, J, K, L = milieux
    a, b, c, d = (70, 190), (290, 205), (250, 45), (95, 40)
    mid = lambda u, v: ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2)
    i, j, k, l = mid(a, b), mid(b, c), mid(c, d), mid(d, a)
    o = [F._poly([a, b, c, d], "#eef5fb", NOIR, 2), F._poly([i, j, k, l], "#cfdff0", BLEU, 2)]
    for pt, nm, dx, dy in ((a, A, -14, 14), (b, B, 14, 14), (c, C, 14, -2), (d, D, -14, -2), (i, I, 0, 20), (j, J, 15, 6), (k, K, 0, -9), (l, L, -15, 6)):
        o.append(F._txt((pt[0] + dx, pt[1] + dy), nm, 15, BLEU if nm in milieux else NOIR))
    return o


def losange(noms="ABDC", centre="I", **_):
    """Losange ABDC (diagonales [AD] et [BC] se coupant en I)."""
    A, B, D, C = noms
    cx, cy = 180, 120
    a, d = (cx, cy - 95), (cx, cy + 95)
    b, c = (cx - 70, cy), (cx + 70, cy)
    o = [F._poly([a, b, d, c], "#eef5fb", NOIR, 2), F._line(a, d, NOIR, 1, True), F._line(b, c, NOIR, 1, True)]
    o.append(F._txt((a[0], a[1] - 8), A, 15))
    o.append(F._txt((b[0] - 14, b[1] + 5), B, 15))
    o.append(F._txt((d[0], d[1] + 18), D, 15))
    o.append(F._txt((c[0] + 14, c[1] + 5), C, 15))
    o.append(F._txt((cx + 10, cy - 5), centre, 14, BLEU))
    return o


NOUVELLES = {"cube": cube, "pyramide": pyramide, "tetraedre": tetraedre, "bipyramide": bipyramide, "pave_pyramide": pave_pyramide,
             "cube_pyramide": cube_pyramide, "carre_inscrit": carre_inscrit, "quadrilatere_milieux": quadrilatere_milieux, "losange": losange}
F.FIGURES.update(NOUVELLES)

# Regles : (niveau, [fragments du texte], figures [nom, parametres, legende]). Les ids de la banque ne sont pas uniques
# d'un lot a l'autre : on reconnait l'epreuve a son niveau et a des fragments caracteristiques de son enonce.
REGLES = [
    ("2nde", ["tétraèdre SMQN"], [["tetraedre", dict(S="S", M="M", N="N", Q="Q", milieux=("K", "L", "P")), "Tétraèdre SMQN"]]),
    ("1ère", ["pyramide régulière SABCD", "Carole"], [["pyramide", dict(base="ABCD", sommet="S", centre="O"), "Pyramide régulière SABCD"]]),
    ("1ère", ["citerne du vieux Codjo"], [["cube", dict(noms="ABCDEFGH", pyramide="EBGF"), "Cube ABCDEFGH"]]),
    ("Tle", ["pyramide régulière SEFGH"], [["cube_pyramide", dict(noms="ABCDEFGH", sommet="S"), "Cube ABCDEFGH surmonté de la pyramide SEFGH"]]),
    ("Tle", ["pavé droit ABCDEFGH surmonté"], [["pave_pyramide", dict(noms="ABCDEFGH", sommet="S"), "Pavé droit surmonté d'une pyramide"]]),
    ("Tle", ["ADECBF"], [["bipyramide", dict(base="ABCD", hauts=("E", "F"), centre="I"), "Solide ADECBF"]]),
    ("2nde", ["SABCD à base carrée de côté 5m", "cube ABCDEFGH"], [["cube", dict(noms="ABCDEFGH"), "Cube ABCDEFGH"]]),
    ("Tle", ["AM = BN = CP = DQ"], [["carre_inscrit", dict(noms="ABCD", pts="MNPQ"), "Carré ABCD et quadrilatère MNPQ"]]),
    ("4e", ["ABCD est un quadrilatère. I, J, K et L sont les milieux"], [["quadrilatere_milieux", dict(noms="ABCD", milieux="IJKL"), "Quadrilatère ABCD"]]),
    ("6e", ["losange ABDC"], [["losange", dict(noms="ABDC", centre="I"), "Losange ABDC"]]),
]


# ---- figures copiees des sujets d'origine (images recadrees) -------------------------------------------------------
_DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "figures_epreuves")


def _chemin(src):
    src = os.path.basename(str(src or ""))
    return os.path.join(_DOSSIER, src) if src else ""


def image_png(src="", echelle=2, **_):
    """Figure copiee du sujet d'origine : PNG tel quel (carre blanc de 8 x 8 si le fichier manque)."""
    p = _chemin(src)
    if p and os.path.exists(p):
        with open(p, "rb") as f:
            return f.read()
    import io
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (8, 8), "white").save(b, "PNG")
    return b.getvalue()


def image_svg(src="", **_):
    import base64
    import io
    from PIL import Image
    d = image_png(src)
    w, h = Image.open(io.BytesIO(d)).size
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="figure">'
            '<image href="data:image/png;base64,%s" width="%d" height="%d"/></svg>' % (w, h, w, h, base64.b64encode(d).decode(), w, h))


F.FIGURES["image"] = lambda **_: []

# Regles « figure copiee » : (niveau, [fragment de l'enonce], [fichiers]) ; les fichiers sont dans static/figures_epreuves/
IMAGES = [
 [
  "5e",
  [
   "raphie « La Grace » de réaliser l’é"
  ],
  [
   "ep19_495_0.png"
  ]
 ],
 [
  "4e",
  [
   "icien. A sa mort, ses fils ont déco"
  ],
  [
   "ep44_497_0.png",
   "ep44_497_1.png"
  ]
 ],
 [
  "3e",
  [
   " conçu la maquette représentant une"
  ],
  [
   "ep57_726_1.png"
  ]
 ],
 [
  "4e",
  [
   ". Ce tableau est subdivisé en trois"
  ],
  [
   "ep30_256_0.png"
  ]
 ],
 [
  "4e",
  [
   "tte promotion des cadeaux dont un g"
  ],
  [
   "ep28_48_1.png"
  ]
 ],
 [
  "1ère",
  [
   "marché de vente du coton situé à un"
  ],
  [
   "ep73_347_0.png"
  ]
 ],
 [
  "6e",
  [
   " photonique (figur3) montre la figu"
  ],
  [
   "ep206_535_0.png"
  ]
 ],
 [
  "2nde",
  [
   "t prévues. L’itinéraire des marcheu"
  ],
  [
   "ep71_501_0.png"
  ]
 ]
]


def figures_pour(e):
    """Figures decrites sans ambiguite par l'enonce (liste vide sinon)."""
    import re
    import unicodedata
    mat = str(e.get("matiere", "")).lower()
    t = re.sub(r"\s+", " ", unicodedata.normalize("NFKC", e.get("texte", "")))
    for niv, frag, figs in (REGLES if mat.startswith("math") else ()):
        if e.get("niveau") == niv and all(f in t for f in frag):
            return [list(f) for f in figs]
    for niv, frag, fichiers in IMAGES:
        if e.get("niveau") == niv and all(unicodedata.normalize("NFKC", f) in t for f in frag):
            return [["image", {"src": x}, "Figure du sujet"] for x in fichiers if os.path.exists(_chemin(x))]
    return []
