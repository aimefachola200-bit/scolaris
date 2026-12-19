# -*- coding: utf-8 -*-
"""v2.9.99 - Rattache aux questions des epreuves de mathematiques du primaire leur figure :
  x["fig"]  : figure du SUJET (donnees : quadrillage et figure a completer, formes, dimensions de l'enonce) ;
  x["figr"] : figure du CORRIGE TYPE (construction attendue).
Les figures sont deduites du TEXTE de la question et du contexte (jamais de reponse numerique sur la figure du sujet)."""
import re

import figures_primaire  # noqa: F401  (enregistre les figures)


def _nb(m, i=1):
    return m.group(i)


_REGLES = [
    # (motif de la question, fabrique(m, ctx, memoire) -> (fig, figr))
    (r"Colorie le rond .* entoure le carr", lambda m, c, mem: (["formes_ci", {}, "Figures données"], None)),
    (r"Construis le sym[eé]trique d'un triangle", lambda m, c, mem: (
        ["symetrie", {"corrige": False}, "Figure donnée et axe de symétrie (d)"], ["symetrie", {"corrige": True}, "Figure symétrique tracée"])),
    (r"Trace un rectangle de (\d+) cm sur (\d+) cm puis ses axes de sym", lambda m, c, mem: (
        None, ["rectangle_axes", {"L": m.group(1) + " cm", "l": m.group(2) + " cm"}, "Rectangle et ses 2 axes de symétrie"])),
    (r"Trace un rectangle de (\d+) cm sur (\d+) cm", lambda m, c, mem: (
        mem.update(rect=(m.group(1), m.group(2))) or None, ["rectangle_diagonales", {"L": m.group(1) + " cm", "l": m.group(2) + " cm"}, "Rectangle tracé"])),
    (r"Trace les deux diagonales de ce rectangle", lambda m, c, mem: (
        None, ["rectangle_diagonales", {"L": mem["rect"][0] + " cm", "l": mem["rect"][1] + " cm"}, "Rectangle et ses deux diagonales"]) if mem.get("rect") else (None, None)),
    (r"Trace un carr[eé] de (\d+) cm", lambda m, c, mem: (None, ["carre_trace", {"cote": m.group(1) + " cm"}, "Carré tracé"])),
    (r"Trace un triangle rectangle de (\d+) cm et (\d+) cm", lambda m, c, mem: (
        None, ["triangle_rectangle", {"ab": m.group(2) + " cm", "ac": m.group(1) + " cm"}, "Triangle rectangle tracé"])),
    (r"Trace un cercle de (\d+) cm de rayon", lambda m, c, mem: (None, ["cercle_diametre", {"rayon": m.group(1) + " cm"}, "Cercle et un diamètre"])),
    (r"Trace un angle droit ABC puis un angle de (\d+)", lambda m, c, mem: (None, ["angles", {"deg": int(m.group(1))}, "Angle droit ABC et angle de %s°" % m.group(1)])),
    (r"Trace un (?:segment|trait droit) de (\d+) cm", lambda m, c, mem: (None, ["segment_trace", {"longueur": m.group(1) + " cm"}, "Segment tracé"])),
    (r"p[eé]rim[eè]tre du champ", lambda m, c, mem: ((["rectangle_cote", {"L": c["champ"][0] + " m", "l": c["champ"][1] + " m"}, "Le champ"], None)
                                                      if c.get("champ") else (None, None))),
    (r"volume de la citerne", lambda m, c, mem: ((["pave", {"L": c["citerne"][0] + " m", "l": c["citerne"][1] + " m", "h": c["citerne"][2] + " m"}, "La citerne"], None)
                                                  if c.get("citerne") else (None, None))),
]


def annoter(contexte, consignes):
    """Ajoute fig / figr aux questions des consignes (modifie en place) ; renvoie le nombre de figures posees."""
    ctx = {}
    m = re.search(r"(\d+) m de long sur (\d+) m", contexte or "")
    if m:
        ctx["champ"] = (m.group(1), m.group(2))
    m = re.search(r"citerne de (\d+) m sur (\d+) m sur (\d+) m", contexte or "")
    if m:
        ctx["citerne"] = (m.group(1), m.group(2), m.group(3))
    n = 0
    for it in consignes or []:
        mem = {}
        for x in it.get("questions", []):
            q = re.sub(r"^[a-h]\)\s*", "", x.get("q", ""))
            for motif, f in _REGLES:
                m = re.search(motif, q)
                if not m:
                    continue
                fig, figr = f(m, ctx, mem)
                if fig:
                    x["fig"] = fig
                    n += 1
                if figr:
                    x["figr"] = figr
                    n += 1
                break
    return n


def image_pdf(fig, largeur_mm=70):
    """Flowable ReportLab d'une figure [nom, params, legende]."""
    import io
    import figures as F
    from reportlab.lib.units import mm
    from reportlab.platypus import Image
    nom, p, _leg = fig
    w = largeur_mm * mm
    im = Image(io.BytesIO(F.png(nom, **p)), width=w, height=w * F.H / F.W)
    im.hAlign = "LEFT"
    return im


def image_html(fig):
    import figures as F
    nom, p, leg = fig
    return F.html(nom, leg, **p)
