# -*- coding: utf-8 -*-
"""v2.9.49 : epreuves de mathematiques du secondaire pour chaque classe (6e a Tle) et chaque periode
(3 trimestres au 1er cycle, 2 semestres au 2nd cycle). Toutes les reponses sont CALCULEES par le programme.
Donnees pures (sans Flask). Les enonces sont originaux ; les situations viennent de la vie courante au Benin."""
import math
import random
from fractions import Fraction

PERIODES_1C = ["1er trimestre", "2e trimestre", "3e trimestre"]
PERIODES_2C = ["1er semestre", "2e semestre"]
NIVEAUX_1C = ["6e", "5e", "4e", "3e"]
NIVEAUX_2C = ["2nde", "1ère", "Tle"]


def n(x, d=None):
    """Nombre au format francais (virgule, espace insecable pour les milliers)."""
    if isinstance(x, Fraction):
        x = float(x)
    if d is None:
        s = ("%.10g" % x)
        if "e" in s:
            s = "%.6f" % x
        d = len(s.split(".")[1]) if "." in s else 0
    s = f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
    return s.replace(" ", " ") if abs(x) >= 10000 else s


def fr(a, b):
    f = Fraction(a, b)
    return f"{f.numerator}/{f.denominator}" if f.denominator != 1 else str(f.numerator)


def g_dec_add(r):
    a, b = r.randint(120, 990) / 10, r.randint(105, 899) / 100
    return f"Calcule {n(a)} + {n(b)}.", f"{n(a)} + {n(b)} = {n(round(a + b, 2))}."


def g_dec_mul(r):
    a, b = r.randint(21, 89) / 10, r.randint(12, 48) / 10
    return f"Calcule {n(a)} × {n(b)}.", f"{n(a)} × {n(b)} = {n(round(a * b, 2))}."


def g_div_euclid(r):
    d = r.randint(7, 19)
    q = r.randint(20, 60)
    rest = r.randint(1, d - 1)
    a = d * q + rest
    return f"Effectue la division euclidienne de {a} par {d} et écris l'égalité correspondante.", f"{a} = {d} × {q} + {rest} avec {rest} < {d}."


def g_ordre(r):
    L = r.sample([3.4, 3.04, 3.45, 3.5, 3.045, 2.99, 3.404], 5)
    L = sorted(set(L))
    mel = L[:]
    r.shuffle(mel)
    return "Range dans l'ordre croissant : " + " ; ".join(n(x) for x in mel) + ".", " < ".join(n(x) for x in L) + "."


def g_frac_add(r):
    b = r.choice([5, 7, 8, 9, 11, 12])
    a, c = r.randint(1, b - 2), r.randint(1, b - 2)
    s = Fraction(a + c, b)
    return f"Calcule {a}/{b} + {c}/{b} puis simplifie si possible.", f"{a}/{b} + {c}/{b} = {a + c}/{b}" + ("" if s.denominator == b else f" = {fr(s.numerator, s.denominator)}") + (" (fraction irréductible)." if s.denominator == b else ".")


def g_prop(r):
    k = r.choice([5, 6, 8, 12])
    p = r.choice([150, 175, 250, 300, 450])
    m = r.choice([3, 7, 9, 10, 15])
    return (f"{k} cahiers coûtent {n(k * p)} F. Quel est le prix de {m} cahiers ?", f"Prix d'un cahier : {n(k * p)} ÷ {k} = {n(p)} F ; {m} cahiers coûtent {m} × {n(p)} = {n(m * p)} F.")


def g_perim_aire(r):
    L, l = r.randint(20, 60), r.randint(8, 19)
    return ("Calcule le périmètre puis l'aire de ce champ rectangulaire.", f"Périmètre : 2 × ({L} + {l}) = {2 * (L + l)} m ; aire : {L} × {l} = {L * l} m².",
            f"Le champ a la forme d'un rectangle de {L} m de long et de {l} m de large.", ("rectangle_cote", {"L": f"{L} m", "l": f"{l} m"}, "Le champ (schéma non à l'échelle)"))


def g_angle_compl(r):
    a = r.randint(20, 70)
    return f"Deux angles sont complémentaires. L'un mesure {a}°. Quelle est la mesure de l'autre ? Et celle de son supplémentaire ?", f"Autre angle : 90° − {a}° = {90 - a}° ; supplémentaire de {a}° : 180° − {a}° = {180 - a}°."


def g_moyenne(r):
    N = [r.randint(6, 18) for _ in range(5)]
    return ("Calcule la moyenne de cet élève.", f"({' + '.join(map(str, N))}) ÷ 5 = {sum(N)} ÷ 5 = {n(sum(N) / 5)}.", f"Notes obtenues par un élève : {', '.join(map(str, N))}.", None)


def g_relatifs_add(r):
    a, b = r.randint(-15, -2), r.randint(3, 18)
    return f"Calcule : ({a}) + (+{b}) et ({a}) − (+{b}).", f"({a}) + (+{b}) = {a + b} ; ({a}) − (+{b}) = {a - b}."


def g_droite_rel(r):
    a, b = r.sample(range(-5, 6), 2)
    return ("Lis l'abscisse de chacun des points A et B, puis calcule leur distance.", f"A({a}) et B({b}) ; AB = |{b} − ({a})| = {abs(b - a)}.",
            "Les points A et B sont placés sur la droite graduée.", ("droite_graduee", {"a": -6, "b": 6, "points": (("A", a), ("B", b))}, "Droite graduée"))


def g_histo(r):
    v = [r.randint(5, 25) for _ in range(4)]
    return ("Lis l'effectif de chaque jour, puis calcule l'effectif total et l'effectif moyen.", f"Effectifs : {', '.join(map(str, v))} ; total = {sum(v)} ; moyenne = {sum(v)} ÷ 4 = {n(sum(v) / 4)}.",
            "Le diagramme donne le nombre d'élèves présents à la bibliothèque du collège de lundi à jeudi.",
            ("histogramme", {"valeurs": tuple(v), "etiquettes": ("Lun", "Mar", "Mer", "Jeu"), "titre": "Élèves présents"}, "Diagramme en bâtons"))


def g_courbe(r):
    a, b = r.randint(1, 3), r.randint(0, 3)
    return ("Détermine graphiquement f(0) et f(4), puis écris l'expression de f(x).", f"f(0) = {b} ; f(4) = {4 * a + b} ; pente = ({4 * a + b} − {b}) ÷ 4 = {a} ; f(x) = {a}x + {b}.",
            "La droite ci-contre est la représentation graphique d'une fonction affine f.", ("courbe_affine", {"a": a, "b": b, "xmax": 5}, "Représentation graphique de f"))


def g_relatifs_mul(r):
    a, b = r.randint(-9, -2), r.randint(3, 9)
    return f"Calcule : ({a}) × (+{b}) et ({a}) × ({-b}).", f"({a}) × (+{b}) = {a * b} ; ({a}) × ({-b}) = {a * -b}."


def g_simplif(r):
    d = r.choice([3, 4, 6, 7, 9])
    p, q = r.randint(2, 5), r.choice([7, 9, 11, 13])
    a, b = p * d, q * d
    f = Fraction(a, b)
    return f"Simplifie la fraction {a}/{b}.", f"{a}/{b} = {f.numerator}/{f.denominator} (division par {d})."


def g_pourcent(r):
    p = r.choice([10, 15, 20, 25, 30, 40])
    v = r.choice([480, 600, 750, 1200, 2500])
    return "Calcule le montant de la remise puis le prix à payer.", f"Remise : {n(v)} × {p}/100 = {n(v * p / 100)} F ; prix à payer : {n(v)} − {n(v * p / 100)} = {n(v - v * p / 100)} F.", f"Un commerçant accorde une remise de {p} % sur un article de {n(v)} F.", None


def g_aire_triangle_disque(r):
    b, h = r.randint(6, 18), r.randint(4, 14)
    R = r.randint(3, 9)
    return f"Calcule l'aire d'un triangle de base {b} cm et de hauteur {h} cm, puis l'aire d'un disque de rayon {R} cm (π = 3,14).", f"Triangle : ({b} × {h}) ÷ 2 = {n(b * h / 2)} cm² ; disque : 3,14 × {R}² = {n(round(3.14 * R * R, 2))} cm²."


def g_volume_pave(r):
    a, b, c = r.randint(3, 9), r.randint(4, 12), r.randint(2, 8)
    return ("Calcule le volume de ce bac en dm³ puis sa contenance en litres.", f"V = {a} × {b} × {c} = {a * b * c} dm³ = {a * b * c} L.",
            f"Le bac est un pavé droit : {a} dm de long, {b} dm de large, {c} dm de haut.", ("pave", {"L": f"{a} dm", "l": f"{b} dm", "h": f"{c} dm"}, "Le bac (pavé droit)"))


def g_equation1(r):
    a = r.randint(2, 9)
    x = r.randint(-6, 12)
    b = r.randint(1, 15)
    c = a * x + b
    return f"Résous l'équation {a}x + {b} = {c}.", f"{a}x = {c} − {b} = {c - b} ; x = {c - b}/{a} = {x}."


def g_equation2(r):
    a, c = r.randint(5, 9), r.randint(2, 4)
    x = r.randint(-5, 10)
    b = r.randint(-9, 9)
    d = (a - c) * x + b
    return f"Résous l'équation {a}x + {b} = {c}x + {d}.".replace("+ -", "− "), f"{a - c}x = {d - b} ; x = {d - b}/{a - c} = {x}."


def g_puissances(r):
    a, p, q = r.choice([2, 3, 5]), r.randint(2, 5), r.randint(2, 4)
    return f"Écris sous la forme d'une seule puissance puis calcule : {a}^{p} × {a}^{q}.", f"{a}^{p} × {a}^{q} = {a}^{p + q} = {n(a ** (p + q))}."


def g_developper(r):
    a, b = r.randint(2, 7), r.randint(-6, 6)
    s1, p1 = a + b, a * b
    if s1 == 0:
        corr = "x² " + ("+ " if p1 >= 0 else "− ") + str(abs(p1))
    else:
        corr = "x² " + ("+ " if s1 >= 0 else "− ") + (f"{abs(s1)}x " if abs(s1) != 1 else "x ") + ("+ " if p1 >= 0 else "− ") + str(abs(p1))
    return f"Développe et réduis : (x + {a})(x {'+' if b >= 0 else '−'} {abs(b)}).", corr + "."


def g_pythagore(r):
    t = r.choice([(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17), (9, 12, 15)])
    return ("Calcule la longueur BC.", f"BC² = {t[0]}² + {t[1]}² = {t[0] ** 2 + t[1] ** 2} ; BC = {t[2]} cm.",
            f"ABC est un triangle rectangle en A tel que AB = {t[0]} cm et AC = {t[1]} cm.", ("triangle_rectangle", {"ab": f"AB = {t[0]} cm", "ac": f"AC = {t[1]} cm", "bc": "BC = ?"}, "Triangle ABC rectangle en A"))


def g_thales(r):
    ab, ad = r.choice([(6, 4), (9, 6), (12, 8)])
    ac = (ab // math.gcd(ad, ab)) * r.randint(2, 6)
    ae = Fraction(ad, ab) * ac
    return ("Calcule AE en justifiant avec le théorème de Thalès.", f"Comme (DE) // (BC), AD/AB = AE/AC ; donc AE = AD × AC ÷ AB = {ad} × {ac} ÷ {ab} = {n(float(ae))} cm.",
            f"Dans le triangle ABC, D est sur [AB] et E sur [AC], les droites (DE) et (BC) sont parallèles ; AB = {ab} cm, AD = {ad} cm et AC = {ac} cm.",
            ("thales", {"ab": f"AB = {ab} cm", "ad": f"AD = {ad} cm", "ac": f"AC = {ac} cm"}, "Figure de l'énoncé (non à l'échelle)"))


def g_racines(r):
    k, m = r.choice([(2, 2), (3, 2), (4, 3), (5, 2)])
    v = k * k * m
    return f"Écris √{v} sous la forme a√b avec b le plus petit possible.", f"√{v} = √({k * k} × {m}) = {k}√{m}."


def g_systeme(r):
    x, y = r.randint(1, 8), r.randint(1, 8)
    c, d = 2, r.choice([1, 3, 4])
    s1, s2 = x + y, c * x + d * y
    return f"Résous le système : x + y = {s1} et {c}x + {d}y = {s2}.", f"Par substitution : y = {s1} − x ; {c}x + {d}({s1} − x) = {s2} donne {c - d}x = {s2 - d * s1} ; x = {x} et y = {y}."


def g_affine(r):
    a, b = r.randint(2, 6), r.randint(-5, 8)
    x0 = r.randint(2, 7)
    return f"Soit f la fonction affine définie par f(x) = {a}x {'+' if b >= 0 else '−'} {abs(b)}. Calcule f({x0}) puis l'antécédent de {a * 5 + b}.", f"f({x0}) = {a * x0 + b} ; f(x) = {a * 5 + b} équivaut à x = 5."


def g_trigo(r):
    h = r.choice([5, 10, 13, 20])
    a = r.choice([(30, 0.5), (60, 0.866)])
    return ("Calcule la longueur AC.", f"AC = BC × sin B = {h} × {n(a[1])} = {n(round(h * a[1], 2))} cm.",
            f"ABC est un triangle rectangle en A ; BC = {h} cm et l'angle B mesure {a[0]}° (sin {a[0]}° = {n(a[1])}).",
            ("triangle_rectangle", {"bc": f"BC = {h} cm", "angle": f"{a[0]}°"}, "Triangle ABC rectangle en A"))


def g_cone(r):
    R, h = r.randint(3, 6), r.randint(6, 12)
    return ("Calcule le volume de cet entonnoir conique (π = 3,14).", f"V = (1/3) × 3,14 × {R}² × {h} = {n(round(3.14 * R * R * h / 3, 2))} cm³.",
            f"L'entonnoir est un cône de rayon {R} cm et de hauteur {h} cm.", ("cone", {"r": f"r = {R} cm", "h": f"h = {h} cm"}, "L'entonnoir (cône)"))


def g_mediane(r):
    N = sorted(r.sample(range(4, 19), 7))
    mel = N[:]
    r.shuffle(mel)
    return ("Détermine la médiane et l'étendue de cette série.", f"Rangées : {', '.join(map(str, N))} ; médiane = {N[3]} ; étendue = {N[-1] - N[0]}.",
            f"Notes de sept élèves : {', '.join(map(str, mel))}.", None)


def g_intervalles(r):
    a, b = r.randint(-5, 0), r.randint(2, 8)
    return f"Écris sous forme d'intervalle l'ensemble des réels x tels que {a} ≤ x < {b}, puis donne un entier relatif qui lui appartient et un qui ne lui appartient pas.", f"[{a} ; {b}[ ; par exemple {a} appartient à l'intervalle et {b} n'y appartient pas."


def g_vecteurs(r):
    xa, ya, xb, yb = r.randint(0, 2), r.randint(0, 3), r.randint(3, 6), r.randint(0, 5)
    d = math.sqrt((xb - xa) ** 2 + (yb - ya) ** 2)
    return ("Calcule les coordonnées du vecteur AB puis la distance AB.", f"AB({xb - xa} ; {yb - ya}) ; AB = √({(xb - xa) ** 2} + {(yb - ya) ** 2}) = √{(xb - xa) ** 2 + (yb - ya) ** 2} ≈ {n(round(d, 2))}.",
            f"Dans le repère orthonormé ci-contre, A({xa} ; {ya}) et B({xb} ; {yb}).", ("repere", {"points": (("A", xa, ya), ("B", xb, yb)), "xmax": 6, "ymax": 5, "relier": True}, "Repère orthonormé"))


def g_second_degre(r):
    x1, x2 = r.randint(-5, 2), r.randint(3, 8)
    b, c = -(x1 + x2), x1 * x2
    delta = b * b - 4 * c
    return f"Résous dans ℝ l'équation x² {'+' if b >= 0 else '−'} {abs(b)}x {'+' if c >= 0 else '−'} {abs(c)} = 0.", f"Δ = ({b})² − 4 × ({c}) = {delta} ; x₁ = {x1} et x₂ = {x2}."


def g_suite_arith(r):
    u0, q = r.randint(2, 9), r.randint(2, 7)
    k = r.randint(8, 15)
    return f"(uₙ) est la suite arithmétique de premier terme u₀ = {u0} et de raison {q}. Calcule u_{k} puis la somme u₀ + u₁ + … + u_{k}.", f"u_{k} = {u0} + {k} × {q} = {u0 + k * q} ; S = ({k} + 1)({u0} + {u0 + k * q})/2 = {(k + 1) * (u0 + u0 + k * q) // 2}."


def g_suite_geo(r):
    u0, q = r.choice([2, 3, 5]), r.choice([2, 3])
    k = r.randint(4, 6)
    return f"(vₙ) est la suite géométrique de premier terme v₀ = {u0} et de raison {q}. Calcule v_{k}.", f"v_{k} = {u0} × {q}^{k} = {u0 * q ** k}."


def g_derivee(r):
    a, b, c = r.randint(2, 6), r.randint(-6, 6), r.randint(1, 9)
    return f"Calcule la dérivée de f(x) = {a}x³ {'+' if b >= 0 else '−'} {abs(b)}x² + {c}x et la valeur de f'(1).", f"f'(x) = {3 * a}x² {'+' if 2 * b >= 0 else '−'} {abs(2 * b)}x + {c} ; f'(1) = {3 * a + 2 * b + c}."


def g_produit_scalaire(r):
    u = (r.randint(-3, 4), r.randint(1, 5))
    v = (r.randint(1, 5), r.randint(-4, 3))
    ps = u[0] * v[0] + u[1] * v[1]
    return f"Calcule le produit scalaire des vecteurs u({u[0]} ; {u[1]}) et v({v[0]} ; {v[1]}). Ces vecteurs sont-ils orthogonaux ?", f"u·v = {u[0]} × {v[0]} + {u[1]} × {v[1]} = {ps} ; " + ("orthogonaux." if ps == 0 else "non orthogonaux (produit non nul).")


def g_proba(r):
    r_, b_ = r.randint(3, 6), r.randint(2, 5)
    t = r_ + b_
    return f"Une urne contient {r_} boules rouges et {b_} boules blanches indiscernables au toucher. On tire une boule au hasard. Calcule la probabilité d'obtenir une boule rouge, puis celle d'obtenir deux boules rouges en deux tirages avec remise.", f"P(rouge) = {r_}/{t} ; deux tirages avec remise : ({r_}/{t})² = {r_ * r_}/{t * t}."


def g_limite(r):
    a, b = r.randint(2, 6), r.randint(1, 9)
    return f"Calcule la limite en +∞ de f(x) = ({a}x² + {b}x) / (x² + 1).", f"En +∞, f(x) tend vers {a} (rapport des termes de plus haut degré)."


def g_log(r):
    k = r.randint(2, 6)
    return f"Résous dans ℝ l'équation ln x = {k} puis l'équation eˣ = {k}.", f"x = e^{k} ; x = ln {k}."


def g_integrale(r):
    a, b = r.randint(1, 3), r.randint(4, 6)
    return f"Calcule l'intégrale de {a} à {b} de x² dx.", f"[x³/3] de {a} à {b} = {b ** 3}/3 − {a ** 3}/3 = {fr(b ** 3 - a ** 3, 3)}."


def g_complexe(r):
    a, b = r.randint(1, 5), r.randint(1, 5)
    return f"Soit z = {a} + {b}i. Calcule |z|², le conjugué de z et le produit z × conjugué de z.", f"|z|² = {a}² + {b}² = {a * a + b * b} ; conjugué = {a} − {b}i ; z × z̄ = {a * a + b * b}."


def g_binomiale(r):
    p = r.choice([Fraction(1, 2), Fraction(1, 3), Fraction(1, 4)])
    nn = r.randint(3, 5)
    k = 2
    pr = math.comb(nn, k) * p ** k * (1 - p) ** (nn - k)
    q = 1 - p
    return f"X suit la loi binomiale B({nn} ; {fr(p.numerator, p.denominator)}). Calcule P(X = {k}).", f"P(X = {k}) = C({nn},{k}) × ({fr(p.numerator, p.denominator)})² × ({fr(q.numerator, q.denominator)})^{nn - k} = {fr(pr.numerator, pr.denominator)}."


PROGRAMME = {
    ("6e", 0): ["dec_add", "dec_mul", "div_euclid", "ordre", "perim_aire"],
    ("6e", 1): ["frac_add", "histo", "angle_compl", "prop", "moyenne"],
    ("6e", 2): ["perim_aire", "volume_pave", "prop", "histo", "frac_add"],
    ("5e", 0): ["relatifs_add", "droite_rel", "equation1", "pourcent", "simplif"],
    ("5e", 1): ["relatifs_mul", "droite_rel", "equation1", "prop", "aire_triangle_disque"],
    ("5e", 2): ["aire_triangle_disque", "volume_pave", "pourcent", "histo", "equation1"],
    ("4e", 0): ["puissances", "droite_rel", "equation2", "pythagore", "moyenne"],
    ("4e", 1): ["developper", "equation2", "pythagore", "histo", "pourcent"],
    ("4e", 2): ["pythagore", "pourcent", "moyenne", "equation2", "volume_pave"],
    ("3e", 0): ["racines", "developper", "thales", "equation2", "mediane"],
    ("3e", 1): ["systeme", "affine", "developper", "thales", "racines"],
    ("3e", 2): ["trigo", "cone", "histo", "systeme", "pythagore"],
    ("2nde", 0): ["intervalles", "equation2", "vecteurs", "developper", "histo"],
    ("2nde", 1): ["affine", "vecteurs", "second_degre", "histo", "proba"],
    ("1ère", 0): ["second_degre", "suite_arith", "suite_geo", "developper", "vecteurs"],
    ("1ère", 1): ["derivee", "produit_scalaire", "courbe", "second_degre", "suite_geo"],
    ("Tle", 0): ["limite", "derivee", "log", "courbe", "second_degre"],
    ("Tle", 1): ["integrale", "complexe", "binomiale", "courbe", "limite"],
}

_COMP = {
    "6e": "Traiter une situation relevant de la numération, des opérations et de la géométrie plane.",
    "5e": "Traiter une situation relevant des nombres relatifs, des fractions et des mesures.",
    "4e": "Traiter une situation relevant du calcul littéral, des puissances et de la géométrie (théorème de Pythagore).",
    "3e": "Traiter une situation relevant des racines carrées, des équations, des fonctions et de la géométrie (Thalès, trigonométrie).",
    "2nde": "Traiter une situation relevant des ensembles de nombres, des fonctions et de la géométrie analytique.",
    "1ère": "Traiter une situation relevant du second degré, des suites, de la dérivation et des probabilités.",
    "Tle": "Traiter une situation relevant des limites, du logarithme et de l'exponentielle, du calcul intégral, des nombres complexes et des probabilités.",
}
_SITU = {
    "6e": ["Au marché de ta localité, tu aides ta mère à faire les comptes de la journée et tu dois répondre à plusieurs questions de calcul.", "Ton école organise une fête de fin d'année : tu es chargé(e) des achats et des mesures du terrain.", "Ton père veut clôturer un petit champ derrière la maison et te demande de l'aider à calculer."],
    "5e": ["Le club scientifique de ton collège prépare une exposition ; il faut effectuer des calculs avec des nombres relatifs et des fractions.", "Pour réaliser un jardin scolaire, tu dois calculer des aires et des proportions.", "À la fin de l'année, la direction du collège te demande d'analyser les résultats d'une classe."],
    "4e": ["Un menuisier de ton quartier doit réaliser une échelle, une table et un portail, et il te consulte pour ses calculs.", "Une coopérative de producteurs de maïs veut comprendre ses résultats ; elle fait appel à toi.", "La mairie veut aménager une aire de jeux triangulaire et te demande des mesures."],
    "3e": ["Le comité des parents d'élèves organise une tombola et la construction d'une salle ; il a besoin de calculs précis.", "Un artisan fabrique des entonnoirs coniques et des abris ; il te demande des calculs de longueurs et de volumes.", "À l'approche du BEPC, ton professeur te propose un problème de synthèse."],
    "2nde": ["Une entreprise de transport de Parakou modélise ses coûts par une fonction et te demande de l'étudier.", "Un cabinet d'architecture te confie des calculs de coordonnées pour un plan de lotissement."],
    "1ère": ["Un entrepreneur place un capital et étudie sa croissance ; il te demande d'utiliser les suites et la dérivation.", "Un laboratoire étudie un phénomène modélisé par un polynôme du second degré."],
    "Tle": ["Une société de télécommunication étudie l'évolution du nombre de ses abonnés et te demande de justifier une modélisation.", "Un statisticien examine un jeu de hasard et te demande des calculs de probabilités."],
}

RAPPEL = {
    "equation1": "Rappel : pour résoudre ax + b = c, on isole x.",
    "equation2": "Rappel : on regroupe les x d'un côté et les nombres de l'autre.",
    "puissances": "Rappel : aⁿ × aᵖ = aⁿ⁺ᵖ.",
    "developper": "Rappel : (x + a)(x + b) = x² + (a + b)x + ab.",
    "racines": "Rappel : √(a² × b) = a√b.",
    "systeme": "Rappel : méthode de substitution ou d'addition.",
    "affine": "Rappel : f(x) = ax + b ; l'antécédent de y est le nombre x tel que f(x) = y.",
    "second_degre": "Rappel : Δ = b² − 4ac ; si Δ > 0, x = (−b ± √Δ) / 2a.",
    "suite_arith": "Rappel : uₙ = u₀ + nr et u₀ + … + uₙ = (n + 1)(u₀ + uₙ)/2.",
    "suite_geo": "Rappel : vₙ = v₀ × qⁿ.",
    "derivee": "Rappel : (xⁿ)' = nxⁿ⁻¹.",
    "produit_scalaire": "Rappel : u(a ; b) · v(c ; d) = ac + bd.",
    "limite": "Rappel : en +∞, une fraction rationnelle a la même limite que le quotient de ses termes de plus haut degré.",
    "log": "Rappel : ln x = k équivaut à x = eᵏ ; eˣ = k équivaut à x = ln k.",
    "integrale": "Rappel : une primitive de x² est x³/3.",
    "complexe": "Rappel : |a + bi|² = a² + b² ; conjugué de a + bi : a − bi.",
    "binomiale": "Rappel : P(X = k) = C(n,k) pᵏ (1 − p)ⁿ⁻ᵏ.",
    "proba": "Rappel : P(A) = nombre de cas favorables / nombre de cas possibles.",
    "relatifs_add": "Rappel : soustraire un nombre, c'est ajouter son opposé.",
    "relatifs_mul": "Rappel : le produit de deux nombres de même signe est positif.",
    "intervalles": "Rappel : [a ; b[ contient a mais pas b.",
    "frac_add": "Rappel : on additionne les numérateurs si les dénominateurs sont égaux.",
    "dec_add": "Rappel : on aligne les virgules.", "dec_mul": "Rappel : on multiplie comme des entiers puis on place la virgule.",
    "div_euclid": "Rappel : a = b × q + r avec r < b.", "ordre": "Rappel : on compare d'abord les parties entières, puis les dixièmes, centièmes…",
    "angle_compl": "Rappel : deux angles complémentaires ont pour somme 90° ; supplémentaires : 180°.",
    "prop": "Rappel : on calcule d'abord le prix d'une unité.",
    "simplif": "Rappel : on divise numérateur et dénominateur par un même nombre.",
    "aire_triangle_disque": "Rappel : A(triangle) = b × h ÷ 2 ; A(disque) = π × r².",
}

_G = {k[2:]: v for k, v in globals().items() if k.startswith("g_")}


def periodes(niveau):
    return PERIODES_1C if niveau in NIVEAUX_1C else PERIODES_2C


def construire(E, niveau, p):
    """Une epreuve de mathematiques pour (niveau, periode p = indice 0..) : situation, SUPPORT (donnees, rappels, figures), TACHE, consignes."""
    r = random.Random(f"{niveau}-{p}-maths")
    gens = PROGRAMME[(niveau, p)]
    pts = [4, 4, 4, 3, 3]
    items, donnees, figs = [], [], []
    for g, pt in zip(gens, pts):
        res = _G[g](r)
        consigne, corr = res[0], res[1]
        d = res[2] if len(res) > 2 and res[2] else RAPPEL.get(g, "")
        f = res[3] if len(res) > 3 else None
        k = len(items) + 1
        if d:
            donnees.append(f"Pour la consigne {k} — {d}")
        if f:
            figs.append(f)
        items.append((consigne, pt, corr))
    liste = _SITU[niveau]
    situ = liste[p % len(liste)]
    tache = "Tu es invité(e) à mobiliser tes connaissances de " + ("la classe de " + niveau) + " pour répondre, dans l'ordre, aux consignes ci-après, en t'appuyant sur le support."
    e = E("Mathématiques", niveau, "2 h" if niveau in NIVEAUX_1C else "3 h", _COMP[niveau], situ, "\n".join(donnees), tache, items)
    e["periode"] = periodes(niveau)[p]
    e["type"] = "Devoir de " + ("trimestre" if niveau in NIVEAUX_1C else "semestre")
    e["figures"] = [[n_, dict(p_), l_] for n_, p_, l_ in figs]
    return e


def epreuves(E):
    out = []
    for niv in NIVEAUX_1C + NIVEAUX_2C:
        for p in range(len(periodes(niv))):
            out.append(construire(E, niv, p))
    return out
