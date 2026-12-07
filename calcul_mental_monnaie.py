# -*- coding: utf-8 -*-
"""v2.9.46 : calcul mental, CM1 et CM2 : grands nombres (milliers, millions, milliards), euro et dollar.
Situations originales ; toutes les réponses sont calculées par le programme (parité 1 € = 655,957 F arrondie à 656 F comme dans les sujets)."""
EURO = 656

NOUVEAUX = [
    ("CM1", 3, "gn_mil", "Calculer avec les milliers et les millions", "Un million = 1 000 milliers. Je calcule sur les milliers (ou les millions) puis j'écris les zéros qui restent.", "2 500 000 + 500 000 = 3 000 000 ; 45 000 × 10 = 450 000"),
    ("CM1", 3, "euro_p", "Euros et francs CFA : petits montants", "1 € = 656 F (parité fixe, arrondie). Pour passer des euros aux francs, je multiplie par 656 : 2 € = 1 312 F ; 10 € = 6 560 F.", "5 € = 3 280 F ; 10 € = 6 560 F"),
    ("CM2", 3, "gn_mrd", "Grands nombres : millions et milliards", "1 milliard = 1 000 millions. × 1 000 : je décale de trois rangs vers la gauche ; ÷ 1 000 : de trois rangs vers la droite.", "3 400 000 × 1 000 = 3 400 000 000 ; 6 000 000 ÷ 1 000 = 6 000"),
    ("CM2", 3, "euro", "Convertir euros et francs CFA", "1 € = 656 F. Euros → francs : × 656 (je calcule × 600, puis × 56 ; pour estimer, × 650). Francs → euros : ÷ 656.", "10 € = 6 560 F ; 13 120 F = 20 €"),
    ("CM2", 3, "dollar", "Le dollar : utiliser un taux de change donné", "Le taux du dollar change chaque jour : il est donné dans l'énoncé. Dollars → francs : × le taux ; francs → dollars : ÷ le taux.", "Si 1 $ = 600 F : 5 $ = 3 000 F ; 12 000 F = 20 $"),
]


def n(x):
    return f"{x:,}".replace(",", " ")


def F(x):
    return n(x) + " F"


def extra(code, r):
    """(brûle-pourpoint, problèmes) du thème, ou None si le code n'est pas géré ici."""
    if code == "gn_mil":
        a, b, c = r.sample(range(2, 10), 3)
        B = [(f"{n(a * 10000)} + {n(b * 10000)}", n((a + b) * 10000)),
             (f"{n(a * 100000)} × 10", n(a * 1000000)),
             (f"{n((a + b) * 1000000)} − {n(b * 1000000)}", n(a * 1000000)),
             (f"{n(c * 1000)} × 100", n(c * 100000)),
             (f"{n(b * 100000)} ÷ 10", n(b * 10000)),
             (f"{n(a * 1000000)} + {n(c * 500000)}", n(a * 1000000 + c * 500000))]
        h1, h2 = r.randint(2, 9) * 100000, r.randint(2, 9) * 50000
        P = [(f"Un département compte {n(h1)} habitants et un autre {n(h2)}. Combien d'habitants en tout ?", n(h1 + h2)),
             (f"Une usine produit {n(a * 1000)} sachets par jour. Combien en 100 jours ?", n(a * 100000))]
        return B, P
    if code == "euro_p":
        es = r.sample([2, 3, 4, 5, 6, 8, 10, 20, 50, 100], 6)
        B = [(f"{e} € en francs CFA (1 € = {EURO} F)", F(e * EURO)) for e in es]
        e1, e2 = r.sample([2, 3, 5, 10, 20], 2)
        P = [(f"Un livre coûte {e1} € à Paris. Quel est son prix en francs CFA (1 € = {EURO} F) ?", F(e1 * EURO)),
             (f"Un touriste change {e2} € à Cotonou (1 € = {EURO} F). Combien de francs reçoit-il ?", F(e2 * EURO))]
        return B, P
    if code == "gn_mrd":
        a, b, c = r.sample(range(2, 10), 3)
        B = [(f"{n(a * 1000000)} × 1 000", n(a * 1000000000)),
             (f"{n(b * 1000000000)} ÷ 1 000", n(b * 1000000)),
             (f"{n(c * 1000000)} ÷ 1 000", n(c * 1000)),
             (f"{n((a + b) * 1000000000)} − {n(b * 1000000000)}", n(a * 1000000000)),
             (f"{n(a * 1000000)} + {n(b * 1000000)}", n((a + b) * 1000000)),
             (f"{n(c * 100000)} × 1 000", n(c * 100000000))]
        P = [(f"Un projet routier coûte {a + b} milliards de francs. On a déjà payé {b} milliards. Combien reste-t-il à payer ?", f"{a} milliards de francs"),
             (f"Une ville compte {n(c * 1000000)} habitants ; chaque habitant paie 1 000 F d'une taxe. Quel est le total collecté ?", F(c * 1000000000))]
        return B, P
    if code == "euro":
        es = r.sample([5, 10, 20, 30, 40, 50, 100, 200], 6)
        B = [(f"{e} € en francs CFA (1 € = {EURO} F)", F(e * EURO)) for e in es[:3]] + [(f"{F(e * EURO)} en euros (1 € = {EURO} F)", f"{e} €") for e in es[3:]]
        e1, e2 = r.sample([10, 20, 50, 100], 2)
        P = [(f"Un fils vivant en France envoie {e1} € à sa mère à Pobè (1 € = {EURO} F). Combien de francs reçoit-elle ?", F(e1 * EURO)),
             (f"Un ordinateur coûte {F(e2 * EURO)}. Quel est son prix en euros (1 € = {EURO} F) ?", f"{e2} €")]
        return B, P
    if code == "dollar":
        t = r.choice([500, 550, 600, 650])
        ds = r.sample([2, 4, 5, 10, 20, 50, 100], 6)
        B = [(f"{d} $ en francs CFA (1 $ = {t} F)", F(d * t)) for d in ds[:3]] + [(f"{F(d * t)} en dollars (1 $ = {t} F)", f"{d} $") for d in ds[3:]]
        d1, d2 = r.sample([10, 20, 50, 100], 2)
        P = [(f"Un article coûte {d1} $ sur un site américain. Le taux du jour est 1 $ = {t} F. Quel est son prix en francs CFA ?", F(d1 * t)),
             (f"Un commerçant dispose de {F(d2 * t)}. Combien de dollars peut-il acheter au taux de 1 $ = {t} F ?", f"{d2} $")]
        return B, P
    return None
