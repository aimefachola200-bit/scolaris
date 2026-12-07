# -*- coding: utf-8 -*-
"""Calcul mental CE2 -> CM2 : progression réorganisée en trois périodes par classe, une fiche par thème (règle, exemple, calcul à brûle-pourpoint,
cadran opératoire, problèmes à résoudre mentalement, application). La structure de séance (récitation de table, brûle-pourpoint, cadran,
problèmes, règle, application, 10 min) suit la pratique des fiches de calcul mental ; les calculs et situations (francs CFA, marché,
mobile money, forage…) sont ORIGINAUX et leurs réponses sont calculées par le programme."""
import io
import random
from fractions import Fraction

NIVEAUX = ["CE2", "CM1", "CM2"]


def n(x):
    if isinstance(x, Fraction):
        x = float(x)
    if isinstance(x, float):
        if abs(x - round(x)) < 1e-9:
            x = int(round(x))
        else:
            s = f"{x:.4f}".rstrip("0").rstrip(".")
            e, d = s.split(".")
            return f"{int(e):,}".replace(",", " ") + "," + d
    return f"{x:,}".replace(",", " ")


# (niveau, période, code, titre, règle, exemple)
THEMES = [
    # ---------------- CE2 ----------------
    ("CE2", 1, "tab2_5", "Les tables de 2, 3, 4 et 5", "Je connais par cœur les tables de 2, 3, 4 et 5 ; je sais les dire dans le désordre.", "4 × 6 = 24 ; 5 × 7 = 35"),
    ("CE2", 1, "double", "Doubles et moitiés", "Le double, c'est × 2. La moitié, c'est ÷ 2. Pour la moitié d'un nombre pair, je prends la moitié des dizaines puis celle des unités.", "Le double de 35 = 70 ; la moitié de 86 = 43"),
    ("CE2", 1, "comp10", "Compléments à 10 et à 100", "Pour aller à 10, je cherche ce qui manque ; pour aller à 100, je complète les unités à 10 et les dizaines à 9.", "100 − 64 = 36 ; 10 − 7 = 3"),
    ("CE2", 1, "add_u", "Ajouter un nombre d'un chiffre sans retenue puis avec retenue", "J'ajoute les unités. Avec retenue, j'arrondis à la dizaine puis je retire ce que j'ai ajouté en trop.", "47 + 6 = 47 + 3 + 3 = 53"),
    ("CE2", 1, "mul10", "Multiplier un entier par 10 et par 100", "Multiplier par 10 ou 100, c'est écrire 1 ou 2 zéros à droite du nombre.", "37 × 10 = 370 ; 37 × 100 = 3 700"),
    ("CE2", 1, "add_d", "Additionner des dizaines et des centaines exactes", "J'additionne les chiffres des dizaines (ou des centaines) et j'écris le ou les zéros.", "40 + 70 = 110 ; 300 + 500 = 800"),
    ("CE2", 2, "tab6_9", "Les tables de 6, 7, 8 et 9", "Je connais les tables de 6 à 9. Pour × 9, je fais × 10 puis je retire le nombre.", "9 × 7 = 70 − 7 = 63"),
    ("CE2", 2, "sub_u", "Soustraire un nombre d'un chiffre", "Je soustrais les unités ; si je ne peux pas, je descends à la dizaine puis je retire le reste.", "52 − 7 = 52 − 2 − 5 = 45"),
    ("CE2", 2, "mulx0", "Multiplier un nombre de dizaines exactes par un nombre d'un chiffre", "Je multiplie sans le zéro, puis j'écris le zéro.", "30 × 4 = 120 ; 60 × 5 = 300"),
    ("CE2", 2, "div_tab", "Diviser avec les tables", "Pour diviser, je cherche dans la table : « combien de fois dans ? ».", "56 ÷ 7 = 8 car 7 × 8 = 56"),
    ("CE2", 2, "mul5", "Multiplier par 5", "× 5, c'est × 10 puis la moitié.", "18 × 5 = 180 ÷ 2 = 90"),
    ("CE2", 2, "monnaie", "Rendre la monnaie (pièces et billets)", "Je complète à la dizaine, puis à la centaine, puis au billet.", "On paie 750 F avec 1 000 F : 750 + 250 = 1 000, on rend 250 F"),
    ("CE2", 3, "tiers", "Tiers, quart et moitié", "Le tiers, c'est ÷ 3 ; le quart, c'est ÷ 4 (deux fois la moitié).", "Le quart de 48 = moitié de la moitié = 12"),
    ("CE2", 3, "add_dc", "Additionner deux nombres de deux chiffres", "Je décompose : dizaines avec dizaines, unités avec unités.", "46 + 38 = 40 + 30 + 6 + 8 = 84"),
    ("CE2", 3, "sub_d", "Soustraire un nombre de deux chiffres", "Je retire d'abord les dizaines puis les unités.", "83 − 27 = 83 − 20 − 7 = 56"),
    ("CE2", 3, "comp1000", "Compléments à 1 000 et monnaie", "Je complète à la centaine puis au millier.", "1 000 − 350 = 650"),
    ("CE2", 3, "div10", "Diviser par 10 et par 100 (entiers exacts)", "Diviser par 10 ou 100, c'est enlever 1 ou 2 zéros à droite d'un nombre qui en a.", "4 500 ÷ 10 = 450 ; 4 500 ÷ 100 = 45"),
    ("CE2", 3, "heure", "Lire et calculer les heures (heures et minutes)", "1 h = 60 min. J'ajoute les minutes en passant par l'heure pleine.", "7 h 45 + 30 min = 8 h 15"),
    # ---------------- CM1 ----------------
    ("CM1", 1, "mul10", "Multiplier un entier par 10, 100, 1 000", "Pour multiplier par 10, 100 ou 1 000, j'écris 1, 2 ou 3 zéros à la droite du nombre.", "52 × 100 = 5 200 ; 4 000 sacs × 50 kg : 4 × 50 = 200 → 200 000 kg"),
    ("CM1", 1, "mul10d", "Multiplier un décimal par 10, 100, 1 000", "Je déplace la virgule de 1, 2 ou 3 rangs vers la droite ; au besoin j'écris des zéros.", "0,90 × 100 = 90 ; 6,55 × 1 000 = 6 550"),
    ("CM1", 1, "div10", "Diviser un entier par 10, 100, 1 000", "Je sépare par une virgule 1, 2 ou 3 chiffres à la droite du nombre.", "250 ÷ 100 = 2,5 ; 560 ÷ 1 000 = 0,56"),
    ("CM1", 1, "div10d", "Diviser un décimal par 10, 100, 1 000", "Je déplace la virgule de 1, 2 ou 3 rangs vers la gauche ; au besoin j'écris des zéros.", "45,6 ÷ 10 = 4,56 ; 7,5 ÷ 100 = 0,075"),
    ("CM1", 1, "double", "Moitié et double d'un nombre", "Moitié = ÷ 2 ; double = × 2. Pour la moitié, je coupe en deux centaines, dizaines et unités.", "Moitié de 346 = 173 ; double de 475 = 950"),
    ("CM1", 1, "mul5", "Multiplier par 5 et par 50", "× 5 : × 10 puis moitié. × 50 : × 100 puis moitié (ou moitié puis × 100).", "46 × 5 = 230 ; 46 × 50 = 2 300"),
    ("CM1", 2, "mul20", "Multiplier et diviser par 20", "× 20 : × 2 puis un zéro. ÷ 20 : ÷ 2 puis ÷ 10.", "35 × 20 = 700 ; 360 ÷ 20 = 18"),
    ("CM1", 2, "mul25", "Multiplier par 25 et par 0,25", "× 25 : × 100 puis ÷ 4. × 0,25 : ÷ 4.", "28 × 25 = 2 800 ÷ 4 = 700 ; 36 × 0,25 = 9"),
    ("CM1", 2, "mul9", "Multiplier par 9 et par 11", "× 9 : × 10 puis retire le nombre. × 11 : × 10 puis ajoute le nombre.", "35 × 9 = 350 − 35 = 315 ; 35 × 11 = 385"),
    ("CM1", 2, "div5", "Diviser par 5 et par 25", "÷ 5 : × 2 puis ÷ 10. ÷ 25 : ÷ 100 puis × 4.", "350 ÷ 5 = 70 ; 600 ÷ 25 = 24"),
    ("CM1", 2, "add_ret", "Ajouter avec retenue par arrondi (compensation)", "J'arrondis un nombre à la dizaine ou à la centaine, j'additionne puis je corrige.", "358 + 99 = 358 + 100 − 1 = 457"),
    ("CM1", 2, "sub_comp", "Soustraire par compensation", "Pour retirer 99, 98, 101… je retire 100 puis je corrige.", "754 − 98 = 754 − 100 + 2 = 656"),
    ("CM1", 3, "mulx0", "Multiplier des dizaines et centaines exactes", "Je multiplie les chiffres significatifs puis j'ajoute les zéros.", "40 × 300 = 12 000"),
    ("CM1", 3, "dec_add", "Additionner des décimaux simples", "J'additionne les entiers et les dixièmes séparément.", "3,5 + 2,8 = 6,3"),
    ("CM1", 3, "dec_cmp", "Compléter à l'unité (décimaux)", "Je cherche ce qui manque pour atteindre l'entier suivant.", "5 − 3,6 = 1,4"),
    ("CM1", 3, "frac", "Prendre une fraction simple d'un nombre (1/2, 1/4, 3/4)", "a/b d'un nombre : je divise par b puis je multiplie par a.", "3/4 de 80 = 20 × 3 = 60"),
    ("CM1", 3, "mesure", "Convertir mentalement (m, cm, kg, g, L, cL)", "1 m = 100 cm ; 1 kg = 1 000 g ; 1 L = 100 cL.", "3,5 kg = 3 500 g ; 250 cm = 2,5 m"),
    ("CM1", 3, "durees", "Durées : heures, minutes", "Je passe par l'heure pleine pour calculer une durée.", "De 9 h 40 à 11 h 15 : 20 min + 1 h + 15 min = 1 h 35 min"),
    # ---------------- CM2 ----------------
    ("CM2", 1, "mul10d", "Multiplier et diviser des décimaux par 10, 100, 1 000", "Je déplace la virgule vers la droite (×) ou vers la gauche (÷).", "0,07 × 1 000 = 70 ; 4,5 ÷ 100 = 0,045"),
    ("CM2", 1, "mul05", "Multiplier un entier par 0,5 et par 0,25", "× 0,5 : ÷ 2. × 0,25 : ÷ 4.", "64 × 0,5 = 32 ; 64 × 0,25 = 16"),
    ("CM2", 1, "mul50", "Multiplier et diviser par 50 et par 25", "× 50 : ÷ 2 puis × 100. × 25 : × 100 puis ÷ 4. ÷ 25 : ÷ 100 puis × 4.", "46 × 50 = 2 300 ; 750 ÷ 25 = 30"),
    ("CM2", 1, "mul11", "Multiplier par 9, 11, 99 et 101", "× 99 : × 100 puis retire le nombre. × 101 : × 100 puis ajoute le nombre.", "27 × 99 = 2 700 − 27 = 2 673"),
    ("CM2", 1, "dist", "Distributivité : calculer par décomposition", "Je décompose un facteur : 14 × 12 = 14 × 10 + 14 × 2.", "15 × 14 = 150 + 60 = 210"),
    ("CM2", 1, "comp_dec", "Compléments décimaux à 1, 10 et 100", "Je cherche le complément chiffre par chiffre (9 pour les chiffres, 10 pour le dernier).", "1 − 0,35 = 0,65 ; 10 − 6,4 = 3,6"),
    ("CM2", 2, "pct", "Pourcentages simples : 10 %, 50 %, 25 %, 20 %, 75 %", "10 % = ÷ 10 ; 50 % = ÷ 2 ; 25 % = ÷ 4 ; 20 % = ÷ 5 ; 75 % = 3 × 25 %.", "25 % de 2 400 = 600"),
    ("CM2", 2, "frac", "Fractions d'un nombre", "a/b d'un nombre : je divise par b puis je multiplie par a.", "2/5 de 150 = 30 × 2 = 60"),
    ("CM2", 2, "dec_add", "Additionner et soustraire des décimaux", "J'aligne les rangs : dixièmes avec dixièmes, centièmes avec centièmes.", "4,75 + 2,5 = 7,25"),
    ("CM2", 2, "mul_dec", "Multiplier un décimal par un entier simple", "Je multiplie sans la virgule puis je remets la virgule.", "2,5 × 4 = 10 ; 0,75 × 8 = 6"),
    ("CM2", 2, "div_dec", "Diviser un décimal par un entier simple", "Je divise comme avec des entiers puis je place la virgule.", "7,5 ÷ 5 = 1,5 ; 9,6 ÷ 3 = 3,2"),
    ("CM2", 2, "prix", "Prix, quantité et monnaie rendue", "Prix total = prix unitaire × quantité ; la monnaie rendue = somme donnée − prix total.", "3 cahiers à 400 F = 1 200 F ; avec 2 000 F on rend 800 F"),
    ("CM2", 3, "prop", "Proportionnalité mentale (règle de trois simple)", "Je cherche le prix (ou la valeur) d'une unité puis je multiplie, ou j'utilise un rapport simple (×2, ×3, ÷2).", "6 kg coûtent 1 800 F ; 2 kg coûtent 600 F ; 9 kg coûtent 2 700 F"),
    ("CM2", 3, "vitesse", "Vitesse, distance et durée (nombres simples)", "Distance = vitesse × durée. Si je roule à 60 km/h, en 30 min je fais 30 km.", "80 km/h pendant 1 h 30 = 120 km"),
    ("CM2", 3, "aire", "Périmètres et aires faciles", "Rectangle : périmètre = 2 × (L + l), aire = L × l.", "12 m sur 5 m : périmètre 34 m ; aire 60 m²"),
    ("CM2", 3, "durees", "Durées et calendrier", "1 h = 60 min ; 1 jour = 24 h ; 1 semaine = 7 jours.", "2 h 45 min + 3 h 30 min = 6 h 15 min"),
    ("CM2", 3, "interet", "Intérêts et remises mentaux", "5 % = 10 % ÷ 2. Remise de 20 % = retirer le cinquième.", "20 % de 15 000 F = 3 000 F ; prix soldé 12 000 F"),
    ("CM2", 3, "mesure", "Convertir mentalement (km, m, cm, kg, g, L, cL, ha)", "Je déplace la virgule selon l'unité : 1 km = 1 000 m ; 1 ha = 100 a = 10 000 m².", "2,5 km = 2 500 m ; 3 ha = 30 000 m²"),
]


import calcul_mental_monnaie as _MM
# v2.9.46 : grands nombres, euro et dollar (CM1 et CM2), en fin de progression de chaque niveau
for _niv in ("CM1", "CM2"):
    _pos = max(i for i, t in enumerate(THEMES) if t[0] == _niv) + 1
    THEMES[_pos:_pos] = [t for t in _MM.NOUVEAUX if t[0] == _niv]


def F(x):
    return n(x) + " F"


OBJ = [("sac de riz", "sacs de riz"), ("cahier", "cahiers"), ("pagne", "pagnes"), ("bidon d'huile", "bidons d'huile"), ("carte de recharge", "cartes de recharge"), ("régime de bananes", "régimes de bananes"), ("sachet d'eau", "sachets d'eau"), ("ballon", "ballons")]


def _tab(r, lo, hi):
    return [(f"{a} × {b}", str(a * b)) for a, b in [(r.randint(lo, hi), r.randint(2, 9)) for _ in range(6)]]


def _mulk(r, k, lo, hi, dec=False):
    out = []
    for _ in range(6):
        a = r.randint(lo, hi)
        out.append((f"{a} × {n(k)}", n(a * k) if not isinstance(k, float) else n(round(a * k, 4))))
    return out


def _divk(r, k, lo, hi):
    out = []
    for _ in range(6):
        q = r.randint(lo, hi)
        out.append((f"{n(q * k)} ÷ {k}", n(q)))
    return out


def _prob_mul(r, k_lo, k_hi, pu_lo=2, pu_hi=20, unit=100):
    o, op = r.choice(OBJ); q = r.randint(k_lo, k_hi); pu = r.randint(pu_lo, pu_hi) * unit
    return (f"{q} {op if q > 1 else o} à {F(pu)} l'un : quel est le prix total ?", F(q * pu))


def _prob_div(r, q_lo, q_hi, pu_lo=2, pu_hi=20, unit=100):
    o, op = r.choice(OBJ); q = r.randint(q_lo, q_hi); pu = r.randint(pu_lo, pu_hi) * unit
    return (f"{q} {op} coûtent {F(q * pu)} : quel est le prix d'un {o} ?", F(pu))


def _cadran(r, t):
    L = []
    for _ in range(3):
        x, y = r.randint(2, 9), r.randint(1, 5); s = r.choice("+-")
        v = t * x + y if s == "+" else t * x - y
        L.append((f"({t} × {x}) {s.replace('-', '−')} {y}", str(v)))
    return L


def contenu(niv, code, rang):
    """Fiche d'un thème : brûle-pourpoint (6 calculs différents), cadran opératoire (3), problèmes (2), application (1). Déterministe."""
    for essai in range(200):
        d = _contenu(niv, code, rang, essai)
        if len({q for q, _ in d["brule"]}) == 6 and len({q for q, _ in d["cadran"]}) == 3:
            return d
    return d


def _contenu(niv, code, rang, essai):
    r = random.Random(f"cm-{niv}-{code}-{rang}-{essai}-2026")
    big = niv != "CE2"
    cm2 = niv == "CM2"
    B, P = [], []
    _x = _MM.extra(code, r)
    if _x:
        B, P = _x
    elif code in ("tab2_5", "tab6_9"):
        lo, hi = (2, 5) if code == "tab2_5" else (6, 9)
        B = _tab(r, lo, hi); P = [_prob_mul(r, 3, 9, 2, 9, 100), _prob_div(r, 3, 9, 2, 9, 100)]
    elif code == "double":
        xs = [r.randint(11, 99) if not big else r.randint(120, 990) for _ in range(3)]
        B = [(f"Double de {n(x)}", n(2 * x)) for x in xs] + [(f"Moitié de {n(2 * x)}", n(x)) for x in xs]
        a = r.randint(12, 48) * 100
        P = [(f"Awa a {F(a)} et Kofi a le double. Combien a Kofi ?", F(2 * a)), (f"Une pirogue transporte {n(a // 100 * 2)} sacs de maïs ; on en décharge la moitié. Combien en reste-t-il ?", n(a // 100))]
    elif code == "comp10":
        B = [(f"10 − {x}", str(10 - x)) for x in r.sample(range(1, 10), 3)] + [(f"100 − {x}", str(100 - x)) for x in r.sample(range(11, 99), 3)]
        x = r.randint(3, 9) * 10 + r.randint(1, 9)
        P = [(f"Un billet de 100 F sert à payer un article de {x} F. Combien rend-on ?", F(100 - x)), (f"Il manque combien pour aller de {x} à 100 ?", str(100 - x))]
    elif code == "add_u":
        B = [(f"{a} + {b}", str(a + b)) for a, b in [(r.randint(21, 89), r.randint(2, 9)) for _ in range(6)]]
        a, b = r.randint(34, 78), r.randint(4, 9)
        P = [(f"Un élève a {a} billes et en gagne {b}. Combien en a-t-il ?", str(a + b)), (f"Il y a {a} mangues dans un panier ; on en ajoute {b}. Combien y en a-t-il ?", str(a + b))]
    elif code in ("mul10", "mul10d" if niv != "CM2" else "never"):
        if code == "mul10":
            ks = [10, 100] if niv == "CE2" else [10, 100, 1000]
            B = [(f"{n(a)} × {n(k)}", n(a * k)) for a, k in [(r.randint(12, 98) if niv == "CE2" else r.randint(12, 980), r.choice(ks)) for _ in range(6)]]
            q = r.randint(2, 9) * (100 if niv != "CE2" else 10); pu = r.choice([10, 100]) if niv == "CE2" else r.choice([10, 100, 1000])
            P = [(f"Une classe achète {q // 10 if niv == 'CE2' else q} cahiers à {F(pu)} l'un. Quel est le prix ?", F((q // 10 if niv == 'CE2' else q) * pu)), (f"Un sac contient {r.randint(2, 9)}0 kg de riz. Quelle est la masse de 100 sacs ?", "voir calcul")]
            kg = r.randint(2, 9) * 10; P[1] = (f"Un sac contient {kg} kg de riz. Quelle est la masse de 100 sacs ?", f"{n(kg * 100)} kg")
        else:
            B = [(f"{n(a)} × {n(k)}", n(round(a * k, 4))) for a, k in [(r.choice([0.9, 2.5, 6.55, 1.2, 0.35, 4.8, 7.25, 3.05]), r.choice([10, 100, 1000])) for _ in range(6)]]
            P = [(f"Un cultivateur fait des pas de 0,90 m. Quelle distance pour 100 pas ?", "90 m"), (f"Un cycliste parcourt 6,55 m à chaque tour de pédale. Quelle distance en 1 000 tours ?", "6 550 m")]
    elif code == "mul10d":
        B = [(f"{n(a)} × {n(k)}", n(round(a * k, 5))) for a, k in [(r.choice([0.9, 2.5, 6.55, 1.2, 0.35, 4.8, 7.25, 3.05, 0.07]), r.choice([10, 100, 1000])) for _ in range(3)]]
        B += [(f"{n(a)} ÷ {n(k)}", n(round(a / k, 6))) for a, k in [(r.choice([45.6, 7.5, 320, 8, 0.6, 12.4]), r.choice([10, 100, 1000])) for _ in range(3)]]
        P = [(f"Un ruban mesure 2,45 m. Quelle longueur pour 100 rubans ?", "245 m"), (f"Un bidon de 25 L est partagé en 100 verres égaux. Quelle contenance a un verre ?", "0,25 L")]
    elif code == "div10":
        if niv == "CE2":
            B = [(f"{n(a * 10 if k == 10 else a * 100)} ÷ {k}", n(a)) for a, k in [(r.randint(12, 98), r.choice([10, 100])) for _ in range(6)]]
            P = [(f"On partage {F(3600)} entre 10 enfants. Combien chacun reçoit-il ?", F(360)), ("Un sac de 5 000 g est vendu en 10 parts égales. Quelle masse par part ?", "500 g")]
        else:
            B = [(f"{n(a)} ÷ {n(k)}", n(round(a / k, 4))) for a, k in [(r.choice([250, 560, 45, 7, 3250, 18, 920, 36]), r.choice([10, 100, 1000])) for _ in range(6)]]
            P = [(f"Une école achète 250 m de tissu pour habiller 100 élèves. Quelle longueur par élève ?", "2,5 m"), (f"Un marcheur fait 1 000 pas pour parcourir 560 m. Quelle est la longueur de son pas ?", "0,56 m")]
    elif code == "div10d":
        B = [(f"{n(a)} ÷ {n(k)}", n(round(a / k, 6))) for a, k in [(r.choice([45.6, 7.5, 32.4, 8.5, 0.6, 12.4, 73.5, 9.2]), r.choice([10, 100, 1000])) for _ in range(6)]]
        P = [(f"Un câble de 45,6 m est coupé en 10 morceaux égaux. Quelle longueur par morceau ?", "4,56 m"), (f"On verse 7,5 L dans 100 petits flacons égaux. Quelle quantité par flacon ?", "0,075 L")]
    elif code == "add_d":
        B = [(f"{a * 10} + {b * 10}", str(a * 10 + b * 10)) for a, b in [(r.randint(2, 9), r.randint(2, 9)) for _ in range(3)]] + [(f"{a * 100} + {b * 100}", str(a * 100 + b * 100)) for a, b in [(r.randint(2, 9), r.randint(2, 9)) for _ in range(3)]]
        a, b = r.randint(2, 9) * 100, r.randint(2, 9) * 100
        P = [(f"Un livre coûte {F(a)} et un cahier {F(b)}. Quel est le total ?", F(a + b)), (f"Awa économise {F(a // 10 * 10)} puis {F(b)} : combien a-t-elle économisé ?", F(a // 10 * 10 + b))]
    elif code == "sub_u":
        B = [(f"{a} − {b}", str(a - b)) for a, b in [(r.randint(31, 92), r.randint(2, 9)) for _ in range(6)]]
        a, b = r.randint(41, 92), r.randint(3, 9)
        P = [(f"Il y avait {a} mangues ; on en mange {b}. Combien en reste-t-il ?", str(a - b)), (f"Kofi a {a} F et dépense {b} F. Combien lui reste-t-il ?", F(a - b))]
    elif code == "mulx0":
        if niv == "CM1":
            B = [(f"{a * 10} × {b * 10}", n(a * b * 100)) for a, b in [(r.randint(2, 9), r.randint(2, 9)) for _ in range(3)]] + [(f"{a * 10} × {b * 100}", n(a * b * 1000)) for a, b in [(r.randint(2, 9), r.randint(2, 9)) for _ in range(3)]]
            P = [(f"Un lot compte 40 cahiers ; une école en commande 300 lots. Combien de cahiers ?", "12 000"), (f"Une camionnette transporte 60 sacs par voyage. Combien de sacs en 200 voyages ?", "12 000")]
        else:
            B = [(f"{a * 10} × {b}", str(a * b * 10)) for a, b in [(r.randint(2, 9), r.randint(2, 9)) for _ in range(6)]]
            P = [(f"Un paquet contient 30 bonbons. Combien dans 4 paquets ?", "120"), (f"Un champ a 6 rangées de 50 pieds de maïs. Combien de pieds ?", "300")]
    elif code == "div_tab":
        B = [(f"{a * b} ÷ {b}", str(a)) for a, b in [(r.randint(3, 9), r.randint(3, 9)) for _ in range(6)]]
        P = [_prob_div(r, 3, 9, 2, 9, 100), (f"On range {r.randint(3, 9) * 6} œufs dans des plateaux de 6. Combien de plateaux ?", "voir")]
        k = r.randint(3, 9); P[1] = (f"On range {k * 6} œufs dans des plateaux de 6. Combien de plateaux ?", str(k))
    elif code == "mul5":
        B = _mulk(r, 5, 12, 98 if niv == "CE2" else 480)
        P = [_prob_mul(r, 12, 48, 1, 9, 5 * 20), (f"Un stylo coûte 50 F. Quel est le prix de {r.randint(12, 48)} stylos ?", "voir")]
        q = r.randint(12, 48); P[1] = (f"Un stylo coûte 50 F. Quel est le prix de {q} stylos ?", F(q * 50))
    elif code == "monnaie":
        L = []
        for _ in range(6):
            p = r.randint(11, 98) * 10; b = 1000 if p > 500 else 500
            L.append((f"On paie {F(p)} avec {F(b)} : combien rend-on ?", F(b - p)))
        B = L[:3] + [(q.replace("On paie", "Achat de"), a) for q, a in L[3:]]
        p = r.randint(21, 98) * 10; P = [(f"Un sachet de lait coûte {F(p)}. Je donne 1 000 F. Que me rend-on ?", F(1000 - p)), (f"Une boisson coûte {F(p)} ; j'ai 500 F de plus que ce prix. Combien ai-je ?", F(p + 500))]
    elif code == "tiers":
        B = [(f"Moitié de {x * 2}", str(x)) for x in [r.randint(6, 48)]] + [(f"Quart de {x * 4}", str(x)) for x in [r.randint(5, 30), r.randint(5, 30)]] + [(f"Tiers de {x * 3}", str(x)) for x in [r.randint(5, 40), r.randint(5, 40), r.randint(5, 40)]]
        a = r.randint(4, 12) * 12
        P = [(f"On partage {a} billes entre 3 enfants. Combien chacun en reçoit-il ?", str(a // 3)), (f"Le quart de {a} élèves vont à la bibliothèque. Combien d'élèves ?", str(a // 4))]
    elif code == "add_dc":
        B = [(f"{a} + {b}", str(a + b)) for a, b in [(r.randint(21, 69), r.randint(21, 69)) for _ in range(6)]]
        a, b = r.randint(21, 69), r.randint(21, 69)
        P = [(f"Une classe a {a} élèves et une autre {b} élèves. Combien d'élèves en tout ?", str(a + b)), (f"Deux paniers contiennent {a} et {b} oranges. Combien d'oranges ?", str(a + b))]
    elif code == "sub_d":
        B = [(f"{a} − {b}", str(a - b)) for a, b in [(r.randint(62, 98), r.randint(21, 59)) for _ in range(6)]]
        a, b = r.randint(62, 98), r.randint(21, 59)
        P = [(f"Un marchand a {a} mangues et en vend {b}. Combien lui en reste-t-il ?", str(a - b)), (f"Un puits fait {a} m ; on a creusé {b} m. Combien reste-t-il à creuser ?", f"{a - b} m")]
    elif code == "comp1000":
        B = [(f"1 000 − {x}", n(1000 - x)) for x in [r.randint(11, 98) * 10 + r.choice([0, 5]) for _ in range(6)]]
        x = r.randint(11, 98) * 10 + 50
        P = [(f"Un article coûte {F(x)} ; je paie avec un billet de 1 000 F. Que me rend-on ?", F(1000 - x)), (f"Il manque combien pour aller de {F(x)} à 1 000 F ?", F(1000 - x))]
    elif code == "heure":
        L = []
        for _ in range(6):
            h, m, d = r.randint(6, 9), r.choice([15, 30, 45]), r.choice([15, 30, 45])
            t = h * 60 + m + d
            L.append((f"{h} h {m:02d} + {d} min", f"{t // 60} h {t % 60:02d}"))
        B = L
        h = r.randint(7, 9)
        P = [(f"Le cours commence à {h} h 00 et dure 45 min. À quelle heure finit-il ?", f"{h} h 45"), (f"Un car part à {h} h 30 et roule 1 h 15 min. À quelle heure arrive-t-il ?", f"{h + 1} h 45")]
    elif code == "mul20":
        B = _mulk(r, 20, 12, 98)[:3] + [(f"{n(a * 20)} ÷ 20", n(a)) for a in [r.randint(12, 98) for _ in range(3)]]
        P = [_prob_mul(r, 12, 48, 1, 9, 20 * 10), (f"{r.randint(12, 48) * 20} F sont partagés entre 20 enfants. Combien chacun ?", "voir")]
        q = r.randint(12, 48); P[1] = (f"{n(q * 20)} F sont partagés entre 20 enfants. Combien reçoit chacun ?", F(q))
    elif code == "mul25":
        B = [(f"{a} × 25", n(a * 25)) for a in [r.choice([4, 8, 12, 16, 20, 24, 28, 32, 36, 44, 48]) for _ in range(4)]] + [(f"{a} × 0,25", n(a / 4)) for a in [r.choice([8, 12, 20, 36, 44]) for _ in range(2)]]
        a = r.choice([8, 12, 16, 24, 32])
        P = [(f"Un sachet coûte 25 F. Quel est le prix de {a} sachets ?", F(a * 25)), (f"Un bidon de {a * 4} L est partagé en 4 parts égales. Quelle quantité par part ?", f"{a} L")]
    elif code == "mul9":
        B = [(f"{a} × 9", str(a * 9)) for a in [r.randint(12, 48) for _ in range(3)]] + [(f"{a} × 11", str(a * 11)) for a in [r.randint(12, 48) for _ in range(3)]]
        a = r.randint(12, 48)
        P = [(f"Un cahier coûte 9 F de moins que 10 F... ", "")]
        P = [(f"Un paquet contient 9 craies. Combien de craies dans {a} paquets ?", str(a * 9)), (f"Une équipe de football compte 11 joueurs. Combien de joueurs dans {r.randint(12, 30)} équipes ?", "voir")]
        k = r.randint(12, 30); P[1] = (f"Une équipe de football compte 11 joueurs. Combien de joueurs dans {k} équipes ?", str(k * 11))
    elif code == "div5":
        B = [(f"{n(a * 5)} ÷ 5", n(a)) for a in [r.randint(12, 98) * 2 for _ in range(3)]] + [(f"{n(a * 25)} ÷ 25", n(a)) for a in [r.choice([4, 8, 12, 16, 20, 24]) for _ in range(3)]]
        a = r.randint(12, 48)
        P = [(f"{n(a * 500)} F sont partagés entre 5 personnes. Combien chacune ?", F(a * 100)), (f"{n(a * 25)} F permettent d'acheter des billets à 25 F. Combien de billets ?", str(a))]
    elif code == "add_ret":
        B = [(f"{a} + 99", n(a + 99)) for a in [r.randint(120, 880) for _ in range(2)]] + [(f"{a} + 98", n(a + 98)) for a in [r.randint(120, 880)]] + [(f"{a} + 199", n(a + 199)) for a in [r.randint(120, 780)]] + [(f"{a} + {b}", n(a + b)) for a, b in [(r.randint(120, 880), r.choice([9, 19])), (r.randint(120, 880), r.choice([29, 39]))]]
        a = r.randint(120, 880) * 10
        P = [(f"Un sac coûte {F(a)} et son transport {F(990)}. Combien en tout ?", F(a + 990)), (f"Une facture de {F(a)} est augmentée de {F(1990)} de frais. Combien à payer ?", F(a + 1990))]
    elif code == "sub_comp":
        B = [(f"{a} − 99", n(a - 99)) for a in [r.randint(320, 980) for _ in range(2)]] + [(f"{a} − 98", n(a - 98)) for a in [r.randint(320, 980)]] + [(f"{a} − 101", n(a - 101)) for a in [r.randint(320, 980)]] + [(f"{a} − 199", n(a - 199)) for a in [r.randint(320, 980)]] + [(f"{a} − 49", n(a - 49)) for a in [r.randint(320, 980)]]
        a = r.randint(32, 98) * 100
        P = [(f"Un compte contient {F(a)}. On retire {F(990)}. Combien reste-t-il ?", F(a - 990)), (f"Un voyage coûte {F(a)} ; on obtient {F(1990)} de réduction. Quel est le prix à payer ?", F(a - 1990))]
    elif code == "dec_add":
        B = [(f"{n(a)} + {n(b)}", n(round(a + b, 3))) for a, b in [(round(r.randint(11, 99) / 10, 1), round(r.randint(11, 99) / 10, 1)) for _ in range(4)]] + [(f"{n(a)} − {n(b)}", n(round(a - b, 3))) for a, b in [(round(r.randint(80, 99) / 10, 1), round(r.randint(11, 79) / 10, 1)) for _ in range(2)]]
        a, b = round(r.randint(21, 49) / 10, 1), round(r.randint(21, 49) / 10, 1)
        P = [(f"Deux planches mesurent {n(a)} m et {n(b)} m. Quelle longueur en tout ?", n(round(a + b, 1)) + " m"), (f"Un tissu de {n(round(a + b, 1))} m : on en coupe {n(a)} m. Combien reste-t-il ?", n(b) + " m")]
        if cm2:
            B = [(f"{n(a)} + {n(b)}", n(round(a + b, 3))) for a, b in [(round(r.randint(101, 499) / 100, 2), round(r.randint(101, 499) / 100, 2)) for _ in range(4)]] + [(f"{n(a)} − {n(b)}", n(round(a - b, 3))) for a, b in [(round(r.randint(500, 899) / 100, 2), round(r.randint(101, 499) / 100, 2)) for _ in range(2)]]
    elif code == "dec_cmp":
        B = [(f"{x + 1} − {n(round(x + y / 10, 1))}".replace(f"{x + 1} − ", f"{x + 1} − ", 1), n(round(1 - y / 10, 1))) for x, y in [(r.randint(1, 9), r.randint(1, 9)) for _ in range(6)]]
        a = round(r.randint(11, 99) / 10, 1)
        P = [(f"Il manque combien à {n(a)} m pour atteindre {int(a) + 1} m ?", n(round(int(a) + 1 - a, 1)) + " m"), (f"Un sac pèse {n(a)} kg. Combien manque-t-il pour atteindre {int(a) + 1} kg ?", n(round(int(a) + 1 - a, 1)) + " kg")]
    elif code == "frac":
        B = []
        for _ in range(6):
            b = r.choice([2, 4, 5, 10] if cm2 else [2, 4]); a = r.randint(1, b - 1); N = b * r.randint(2, 9) * 10 // (2 if b == 4 else 1)
            N = N - N % b
            B.append((f"{a}/{b} de {n(N)}", n(N // b * a)))
        N = r.randint(4, 12) * 40
        P = [(f"Un champ de {n(N)} m² : les 3/4 sont plantés. Quelle surface est plantée ?", n(N // 4 * 3) + " m²"), (f"Un sac de {n(N)} kg : on a vendu 1/4. Quelle masse a été vendue ?", n(N // 4) + " kg")]
    elif code == "mesure":
        B = [("3,5 kg en g", "3 500 g"), ("250 cm en m", "2,5 m"), ("1,5 L en cL", "150 cL"), ("4 800 m en km", "4,8 km"), ("750 g en kg", "0,75 kg"), ("2,4 m en cm", "240 cm")] if not cm2 else [("2,5 km en m", "2 500 m"), ("3 ha en m²", "30 000 m²"), ("350 cL en L", "3,5 L"), ("0,6 kg en g", "600 g"), ("45 dam en m", "450 m"), ("5 000 m² en a", "50 a")]
        P = [(f"Un sac de {r.randint(2, 9)},5 kg : quelle masse en grammes ?", "voir")]
        k = r.randint(2, 9); P = [(f"Un sac pèse {k},5 kg. Quelle masse en grammes ?", f"{n(k * 1000 + 500)} g"), (f"Un tuyau mesure {k * 100 + 50} cm. Quelle longueur en mètres ?", f"{n((k * 100 + 50) / 100)} m")]
    elif code == "durees":
        L = []
        for _ in range(6):
            h1, m1 = r.randint(6, 10), r.choice([10, 20, 30, 40, 45, 50]); d = r.randint(35, 135); t = h1 * 60 + m1 + d
            L.append((f"{h1} h {m1:02d} + {d // 60} h {d % 60:02d}" if d >= 60 else f"{h1} h {m1:02d} + {d} min", f"{t // 60} h {t % 60:02d}"))
        B = L
        h = r.randint(7, 10)
        P = [(f"De {h} h 40 à {h + 1} h 15, quelle est la durée ?", "35 min"), (f"Un film dure 1 h 45 min et finit à 21 h 30. À quelle heure a-t-il commencé ?", "19 h 45")]
        if cm2:
            B = [(f"{a} h {b:02d} + {c} h {d:02d}", f"{(a * 60 + b + c * 60 + d) // 60} h {(a * 60 + b + c * 60 + d) % 60:02d}") for a, b, c, d in [(r.randint(1, 4), r.choice([15, 30, 45, 50]), r.randint(1, 3), r.choice([20, 30, 40, 45])) for _ in range(6)]]
    elif code == "mul05":
        B = [(f"{a} × 0,5", n(a / 2)) for a in [r.randint(5, 49) * 2 for _ in range(3)]] + [(f"{a} × 0,25", n(a / 4)) for a in [r.randint(3, 25) * 4 for _ in range(3)]]
        a = r.randint(5, 30) * 4
        P = [(f"Un litre d'huile coûte 1 000 F. Quel est le prix de 0,5 L ? de 0,25 L ?", "500 F ; 250 F"), (f"On achète {a} kg de maïs, la moitié est destinée aux poules. Combien de kg ?", f"{a // 2} kg")]
    elif code == "mul50":
        B = [(f"{a} × 50", n(a * 50)) for a in [r.randint(12, 98) for _ in range(2)]] + [(f"{a} × 25", n(a * 25)) for a in [r.choice([4, 8, 12, 16, 24, 28, 32]) for _ in range(2)]] + [(f"{n(a * 25)} ÷ 25", n(a)) for a in [r.choice([4, 8, 12, 16, 24]) for _ in range(2)]]
        a = r.randint(12, 60)
        P = [(f"Un billet de transport coûte 50 F. {a} élèves voyagent. Combien en tout ?", F(a * 50)), (f"{n(a * 25)} F permettent d'acheter des sachets à 25 F. Combien de sachets ?", str(a))]
    elif code == "mul11":
        B = [(f"{a} × 99", n(a * 99)) for a in [r.randint(12, 48) for _ in range(2)]] + [(f"{a} × 101", n(a * 101)) for a in [r.randint(12, 48) for _ in range(2)]] + [(f"{a} × 9", n(a * 9)) for a in [r.randint(12, 48)]] + [(f"{a} × 11", n(a * 11)) for a in [r.randint(12, 48)]]
        a = r.randint(12, 48)
        P = [(f"Un stylo coûte 99 F. Quel est le prix de {a} stylos ?", F(a * 99)), (f"Un carton contient 101 œufs. Combien d'œufs dans {a} cartons ?", n(a * 101))]
    elif code == "dist":
        B = [(f"{a} × {b}", str(a * b)) for a, b in [(r.randint(12, 25), r.randint(12, 16)) for _ in range(6)]]
        a, b = r.randint(12, 25), r.randint(12, 16)
        P = [(f"Un carré a un côté de {a} m : calcule {b} fois ce côté.", f"{a * b} m"), (f"{b} élèves versent chacun {F(a * 10)}. Quel total ?", F(a * b * 10))]
    elif code == "comp_dec":
        B = [(f"1 − {n(a)}", n(round(1 - a, 2))) for a in [round(r.randint(11, 99) / 100, 2) for _ in range(3)]] + [(f"10 − {n(a)}", n(round(10 - a, 2))) for a in [round(r.randint(11, 99) / 10, 1) for _ in range(3)]]
        a = round(r.randint(11, 99) / 10, 1)
        P = [(f"Un ruban de 10 m : on en utilise {n(a)} m. Quelle longueur reste-t-il ?", n(round(10 - a, 1)) + " m"), (f"Il manque combien pour passer de {n(a)} à 10 ?", n(round(10 - a, 1)))]
    elif code == "pct":
        B = []
        for _ in range(6):
            p = r.choice([10, 50, 25, 20, 75]); N = r.choice([200, 400, 600, 800, 1000, 1200, 2000, 2400, 4000, 8000])
            B.append((f"{p} % de {n(N)}", n(N * p // 100)))
        N = r.choice([6000, 8000, 12000, 20000, 24000])
        P = [(f"Un écran coûte {F(N)}. La remise est de 25 %. Quel est le montant de la remise ? le prix à payer ?", f"{F(N // 4)} ; {F(N - N // 4)}"), (f"Une école a {n(N // 20)} élèves, dont 50 % de filles. Combien de filles ?", n(N // 40))]
    elif code == "prix":
        o, op = r.choice(OBJ); q = r.randint(3, 9); pu = r.choice([200, 250, 300, 400, 500, 600, 750]); b = (q * pu // 1000 + 1) * 1000
        B = [(f"{k} × {F(p)}", F(k * p)) for k, p in [(r.randint(3, 9), r.choice([150, 200, 250, 300, 400, 500, 750])) for _ in range(6)]]
        P = [(f"{q} {op} à {F(pu)} l'un. Je donne {F(b)}. Combien me rend-on ?", F(b - q * pu)), (f"{F(q * pu)} permettent d'acheter {q} articles identiques : quel est le prix d'un article ?", F(pu))]
    elif code == "prop":
        L = []
        for _ in range(6):
            k = r.choice([2, 3, 4, 5]); u = r.choice([300, 400, 500, 600, 800]); q = r.choice([2, 3, 4, 5, 6]) * 2
            L.append((f"{q} kg coûtent {F(q * u)}. Combien coûtent {q * k // 2 if q * k % 2 == 0 else q * k} kg ?", F((q * k // 2 if q * k % 2 == 0 else q * k) * u)))
        B = L
        u = r.choice([300, 400, 500, 600, 800])
        P = [(f"5 cahiers coûtent {F(5 * u)}. Combien coûtent 10 cahiers ? 3 cahiers ?", f"{F(10 * u)} ; {F(3 * u)}"), (f"Un robinet remplit 12 L en 4 min. Quelle quantité en 10 min ?", "30 L")]
    elif code == "vitesse":
        B = [(f"{v} km/h pendant {t} h", f"{v * t} km") for v, t in [(r.choice([40, 50, 60, 80, 90]), r.randint(2, 5)) for _ in range(3)]] + [(f"{v} km/h pendant 30 min", f"{v // 2} km") for v in [r.choice([40, 60, 80, 90]) for _ in range(2)]] + [(f"{v} km à {v // 2} km/h : durée", "2 h") for v in [r.choice([60, 80, 100])]]
        P = [(f"Une moto roule à 60 km/h pendant 2 h 30 min. Quelle distance ?", "150 km"), (f"Un car fait 240 km en 3 h. Quelle est sa vitesse moyenne ?", "80 km/h")]
    elif code == "aire":
        L = []
        for _ in range(3):
            Lo, la = r.randint(6, 20), r.randint(3, 12)
            L.append((f"Rectangle {Lo} m sur {la} m : périmètre", f"{2 * (Lo + la)} m")); L.append((f"Rectangle {Lo} m sur {la} m : aire", f"{Lo * la} m²"))
        B = L
        c = r.randint(5, 15)
        P = [(f"Un terrain carré de {c} m de côté : quelle est son aire ? son périmètre ?", f"{c * c} m² ; {4 * c} m"), (f"Un grillage entoure un enclos rectangulaire de 20 m sur 15 m. Quelle longueur de grillage ?", "70 m")]
    elif code == "interet":
        B = [(f"{p} % de {n(N)} F", F(N * p // 100)) for p, N in [(r.choice([5, 10, 20]), r.choice([10000, 20000, 40000, 50000, 80000])) for _ in range(4)]] + [("20 % de 15 000 F (remise)", "3 000 F"), ("5 % de 12 000 F", "600 F")]
        N = r.choice([15000, 20000, 25000, 40000])
        P = [(f"Un article de {F(N)} est soldé à −20 %. Quel est le prix soldé ?", F(N - N // 5)), (f"Un placement de {F(N * 5)} rapporte 10 % par an. Quel intérêt en 1 an ? en 6 mois ?", f"{F(N * 5 // 10)} ; {F(N * 5 // 20)}")]
    else:
        B = _tab(r, 2, 9); P = [_prob_mul(r, 3, 9), _prob_div(r, 3, 9)]
    B = B[:6]
    t = 2 + rang % 8
    cadran = _cadran(r, t)
    app = P[0]
    return {"table": t, "brule": B, "cadran": cadran, "problemes": P, "application": app}


def fiches(niv):
    out = []
    for rang, (nv, per, code, titre, regle, ex) in enumerate([x for x in THEMES if x[0] == niv]):
        d = contenu(niv, code, rang)
        out.append(dict(niveau=niv, periode=per, rang=rang + 1, code=code, titre=titre, regle=regle, exemple=ex, **d))
    return out


def pdf(niveau, enseignant, police=None, filigrane=None, pied=None):
    from xml.sax.saxutils import escape as e
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer
    ss = getSampleStyleSheet()
    pl = police or {"normal": "Helvetica", "gras": "Helvetica-Bold", "italique": "Helvetica-Oblique"}
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=17, fontName=pl["gras"])
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName=pl["gras"], textColor=colors.HexColor("#0b4f6c"), spaceBefore=4)
    cr = ParagraphStyle("cr", parent=ss["BodyText"], fontName=pl["normal"], fontSize=10.5, leading=14.5)
    rg = ParagraphStyle("rg", parent=cr, backColor=colors.HexColor("#eef6fb"), borderPadding=4, leftIndent=4)
    rep = ParagraphStyle("rep", parent=cr, textColor=colors.HexColor("#14532d"), fontName=pl["italique"], leftIndent=14)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title=f"Calcul mental {niveau}")
    fs = fiches(niveau)
    h = [Paragraph(f"Calcul mental - {e(niveau)}", h1), Paragraph("Cahier du maître (avec réponses)" if enseignant else "Cahier de l'élève", ParagraphStyle("h3", parent=ss["Heading3"], fontName=pl["gras"])),
         Paragraph("Séance de 10 minutes : récitation d'une table, calcul à brûle-pourpoint, cadran opératoire, problèmes à résoudre mentalement, règle à retenir, application. "
                   "Les calculs et les situations sont originaux ; les réponses sont calculées par le programme." if enseignant else
                   "Nom et prénoms : ______________________________   Classe : ________   Date : ____________", cr), Spacer(1, 6), Paragraph("Progression de l'année", h2)]
    for per in (1, 2, 3):
        h.append(Paragraph(f"<b>Période {per}</b> : " + " ; ".join(f"{x['rang']}. {e(x['titre'])}" for x in fs if x["periode"] == per), cr))
    h.append(PageBreak())
    for x in fs:
        b = [Paragraph(f"Fiche {x['rang']} - Période {x['periode']} - {e(x['titre'])}", h2),
             Paragraph(f"<b>Durée :</b> 10 min   <b>Récitation :</b> table de multiplication de {x['table']}", cr),
             Paragraph("<b>Retiens :</b> " + e(x["regle"]) + "<br/><b>Exemple :</b> " + e(x["exemple"]), rg), Spacer(1, 3),
             Paragraph("<b>Calcul à brûle-pourpoint</b>", cr)]
        b.append(Paragraph("   ".join(f"({i}) {e(q)} = " + (f"<b>{e(a)}</b>" if enseignant else "____") for i, (q, a) in enumerate(x["brule"], 1)), cr))
        b.append(Paragraph("<b>Cadran opératoire</b>", cr))
        b.append(Paragraph("   ".join(f"{e(q)} = " + (f"<b>{e(a)}</b>" if enseignant else "____") for q, a in x["cadran"]), cr))
        b.append(Paragraph("<b>Problèmes à résoudre mentalement</b>", cr))
        for i, (q, a) in enumerate(x["problemes"], 1):
            b.append(Paragraph(f"{i}) {e(q)}" + ("" if enseignant else "  ________"), cr))
            if enseignant:
                b.append(Paragraph("Réponse : " + e(a), rep))
        h.append(KeepTogether(b))
        h.append(Spacer(1, 8))
    def deco(c, d):
        c.saveState()
        if filigrane:
            c.setFont(pl["italique"], 34); c.setFillGray(0.9); c.translate(105 * mm, 148 * mm); c.rotate(50)
            for dy in (-90, 0, 90):
                c.drawCentredString(0, dy, filigrane)
        c.restoreState(); c.saveState(); c.setFont(pl["normal"], 8); c.setFillGray(0.4)
        c.drawCentredString(105 * mm, 8 * mm, (pied + "   -   " if pied else "") + f"Page {d.page}")
        c.restoreState()
    doc.build(h, onFirstPage=deco, onLaterPages=deco)
    return buf.getvalue()
