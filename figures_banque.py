# -*- coding: utf-8 -*-
"""v2.9.88 - Figures tirees des DONNEES de l'enonce (mathematiques, physique-chimie-technologie, SVT).
Une figure n'est produite que si l'enonce donne de quoi la dessiner sans erreur (noms de points, longueurs) ;
sinon rien : mieux vaut pas de figure qu'une figure fausse. Les reponses ne sont jamais ecrites sur la figure."""
import re

_NUM = r"(\d+(?:[.,]\d+)?)"
_UNI = r"\s*(cm|mm|dm|dam|hm|m|km)\b"
_UNI0 = r"(?:\s*(cm|mm|dm|dam|hm|m|km)\b)?"
_SCI = ("mathematiques", "physique", "svt", "sciences")


def _na(t):
    import unicodedata
    return unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower()


def _mesures(t):
    """{'AB': '3 cm', ...} pour les ecritures AB = 3 cm / [AB] = 3 cm / AB=3cm."""
    d = {}
    for m in re.finditer(r"[\[\(]?\b([A-Z])([A-Z])\b[\]\)]?\s*=\s*" + _NUM + _UNI0, t):
        k = "".join(sorted(m.group(1) + m.group(2)))
        d.setdefault(k, ("%s %s" % (m.group(3).replace(".", ","), m.group(4))) if m.group(4) else m.group(3).replace(".", ","))
    return d


def _triangle_rectangle(t):
    m = re.search(r"triangle\s+([A-Z])([A-Z])([A-Z])\s+(?:est\s+(?:un\s+triangle\s+)?)?rectangle\s+en\s+([A-Z])\b", t)
    if not m or re.search(r"(?:justifi|d[eé]montr|prouv|montr|v[eé]rifi)\w*[^.\n]{0,60}rectangle\s+en", t, re.I):
        return None
    p = list(m.group(1, 2, 3))
    r = m.group(4)
    if r not in p:
        return None
    o = [x for x in p if x != r]
    me = _mesures(t)
    cle = lambda a, b: "".join(sorted(a + b))
    prm = dict(a=r, b=o[0], c=o[1], ab=me.get(cle(r, o[0]), ""), ac=me.get(cle(r, o[1]), ""), bc=me.get(cle(o[0], o[1]), ""))
    vals = [v for v in (prm["ab"], prm["ac"], prm["bc"]) if v]
    if len(vals) < 2 or any(re.fullmatch(r"\d+,\d{3,}|\d+", v) is None and " " not in v for v in vals):
        return None
    return ("triangle_rectangle", prm, "Triangle %s%s%s rectangle en %s" % (p[0], p[1], p[2], r))


def _thales(t):
    if not re.search(r"thal[eè]s|\([A-Z][A-Z]\)\s*(?://|//|\u2225|parall)", t, re.I):
        return None
    if not re.search(r"triangle\s+ABC", t) or not re.search(r"\(\s*DE\s*\)\s*(?://|\u2225|est parall[eè]le (?:à|a) )\s*\(\s*BC\s*\)", t):
        return None
    me = _mesures(t)
    g = lambda k: me.get(k, "")
    prm = dict(ab=g("AB"), ad=g("AD"), ac=g("AC"), ae=g("AE"), de=g("DE"), bc=g("BC"))
    return ("thales", prm, "Triangle ABC, D sur [AB], E sur [AC], (DE) // (BC)")


def _repere(t):
    pts = []
    for m in re.finditer(r"\b([A-Z])\s*\(\s*(\d{1,2})\s*;\s*(\d{1,2})\s*\)", t):
        if m.group(1) not in [p[0] for p in pts]:
            pts.append((m.group(1), int(m.group(2)), int(m.group(3))))
    if not 2 <= len(pts) <= 5 or max(max(p[1], p[2]) for p in pts) > 8:
        return None
    return ("repere", dict(points=[list(p) for p in pts], xmax=max(p[1] for p in pts) + 1, ymax=max(p[2] for p in pts) + 1), "Repere orthonorme")


def _dim(t, mot):
    m = re.search(mot + r"[^.\n]{0,40}?" + _NUM + _UNI, t, re.I)
    return ("%s %s" % (m.group(1).replace(".", ","), m.group(2))) if m else ""


def _solides(t):
    n = _na(t)
    out = []
    if re.search(r"\bcylindre\b", n):
        r, h = _dim(t, r"rayon"), _dim(t, r"hauteur")
        if r and h:
            out.append(("cylindre", dict(r="r = " + r, h="h = " + h), "Cylindre"))
    if re.search(r"\bcone\b", n):
        r, h = _dim(t, r"rayon"), _dim(t, r"hauteur")
        if r and h:
            out.append(("cone", dict(r="r = " + r, h="h = " + h), "Cone"))
    if re.search(r"\bpave\b|parallelepipede", n):
        L, l, h = _dim(t, r"longueur"), _dim(t, r"largeur"), _dim(t, r"hauteur")
        if L and l and h:
            out.append(("pave", dict(L=L, l=l, h=h), "Pave droit"))
    if not out and re.search(r"\brectangle\b", n) and not re.search(r"triangle\s+\w+\s+rectangle", n):
        L, l = _dim(t, r"longueur"), _dim(t, r"largeur")
        if L and l:
            out.append(("rectangle_cote", dict(L=L, l=l), "Rectangle"))
    return out


def figures_pour(e):
    """Liste de [nom, parametres, legende] pour une epreuve (liste vide si aucune figure sure)."""
    if not any(_na(e.get("matiere", "")).startswith(s) for s in _SCI):
        return []
    import unicodedata
    try:                                                     # v2.9.97 : figures deduites des enonces (solides, losange, milieux)
        import figures_manquantes as FM
        fm = FM.figures_pour(e)
        if fm:
            return fm
    except Exception:  # noqa: BLE001
        pass
    t = unicodedata.normalize("NFKC", e.get("texte", ""))
    res = []
    for f in (_triangle_rectangle(t), _thales(t), _repere(t)):
        if f:
            res.append(f)
    res += _solides(t)
    return [[n, p, l] for n, p, l in res][:3]
