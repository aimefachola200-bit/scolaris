# -*- coding: utf-8 -*-
"""v2.9.76 : constructeur commun des epreuves de langues (Allemand, Espagnol) au format APC."""
P = (5, 5, 5, 3)


def construire(E, mat, niv, comp, duree, data):
    out = []
    for ctx, texte, qs in data:
        items = [(q, P[i], r) for i, (q, r) in enumerate(qs)]
        out.append(E(mat, niv, duree, comp, ctx, texte, "Lis le texte puis réponds aux consignes.", items))
    return out
