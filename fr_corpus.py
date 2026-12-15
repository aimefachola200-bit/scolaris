# -*- coding: utf-8 -*-
"""Constructeur d'epreuves de francais (1ere, Tle) au format APC : un corpus de trois textes sur un meme theme
et les trois genres : contraction de texte, commentaire compose, dissertation. Textes originaux."""

P = (5, 5, 5, 3)


def construire(E, mat, niv, comp, duree, themes):
    out = []
    for th in themes:
        t1, t2, t3 = th["textes"]
        nb = len(t1.split())
        quart = max(10, round(nb / 4))
        sup = ("CORPUS : « %s »\n\nTexte A\n%s\n\nTexte B\n%s\n\nTexte C\n%s"
               % (th["theme"], t1, t2, t3))
        items = [
            ("Sujet 1 - Contraction de texte (Texte A, environ %d mots). I. Résumez le texte au quart de son volume, soit environ %d mots (marge de 10 %%), et indiquez le nombre de mots. "
             "II. Expliquez selon le contexte les mots ou expressions marqués d'un astérisque. III. Discussion : %s"
             % (nb, quart, th["discussion"]),
             "Résumé modèle (%d mots) : %s Vocabulaire : %s Discussion : %s" % (len(th["resume"].split()), th["resume"], th["vocab"], th["discussion_c"])),
            ("Sujet 2 - Commentaire composé (Texte B). %s" % th["comment_consigne"],
             "Axes possibles : %s" % th["comment_axes"]),
            ("Sujet 3 - Dissertation (en vous appuyant sur le Texte C et sur vos lectures). %s" % th["dissert"],
             "Plan possible : %s" % th["dissert_plan"]),
            ("Prolongement : en une dizaine de lignes, dégagez ce que les trois textes du corpus ont en commun et en quoi ils se complètent.",
             th["lien"]),
        ]
        items = [(q, P[i], r) for i, (q, r) in enumerate(items)]
        ctx = th["contexte"]
        tache = ("Tu es invité(e) à traiter, au choix de ton professeur, les trois genres de la composition française à partir du corpus : contraction de texte, "
                 "commentaire composé et dissertation.")
        out.append(E(mat, niv, duree, comp, ctx, sup, tache, items))
    return out
