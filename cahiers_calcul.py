# -*- coding: utf-8 -*-
"""Cahier de calcul CM1 / CM2 : même progression que les manuels classiques de calcul (numération, quatre opérations, règle de trois,
fractions, nombres complexes, pourcentages, intérêt, système métrique, géométrie), avec des situations d'aujourd'hui (francs CFA,
marché, transfert d'argent par mobile, citernes, forages, lotissement) et des exercices ORIGINAUX dont les corrigés sont calculés
par le programme : aucun énoncé d'un recueil existant n'est repris. Cahier de l'élève et cahier de l'enseignant en PDF."""
import io
import random
from fractions import Fraction
from math import gcd

NIVEAUX = ["CE1", "CE2", "CM1", "CM2"]


def n(x):
    """Entier ou décimal à la française (virgule, groupes de 3 chiffres)."""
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


def f(x):
    return n(x) + " F"


def frac(a, b):
    return f"{a}/{b}"


def fr(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


NOMS = [("Kofi", "Il", "lui"), ("Awa", "Elle", "lui"), ("Fatou", "Elle", "lui"), ("Rodrigue", "Il", "lui"), ("Mariam", "Elle", "lui"), ("Codjo", "Il", "lui"), ("Nadège", "Elle", "lui"), ("Ahmed", "Il", "lui")]
PRODUITS = [("sac de riz", "sacs de riz", 18500), ("bidon d'huile", "bidons d'huile", 14000), ("régime de bananes", "régimes de bananes", 3500), ("cahier de 96 pages", "cahiers de 96 pages", 400), ("sac de ciment", "sacs de ciment", 5600), ("pagne", "pagnes", 6500), ("sac de maïs", "sacs de maïs", 24000), ("carte de recharge", "cartes de recharge", 1000)]


def chapitre_data(niv, i, r):
    cm2 = niv == "CM2"
    L = []
    if i == 0:  # grands nombres
        for _ in range(3):
            a = r.randint(100000, 9999999) if cm2 else r.randint(10000, 999999)
            L.append((f"Écris en chiffres le nombre formé de {n(a // 1000)} milliers et {a % 1000} unités, puis lis-le à haute voix.", f"{n(a)}"))
        a = r.randint(10000, 99999) * (100 if cm2 else 10)
        L.append((f"Range du plus petit au plus grand : {n(a)} ; {n(a + 1000)} ; {n(a - 1000)} ; {n(a + 10)}.", " < ".join(n(v) for v in sorted([a, a + 1000, a - 1000, a + 10]))))
        q = r.randint(120, 480) * 1000
        L.append((f"Une commune a reçu {n(q)} F pour l'entretien de ses pistes. Quel est le chiffre des dizaines de mille de ce nombre ?", str(q // 10000 % 10)))
    elif i == 1:  # addition / soustraction
        a, b, c = r.randint(12000, 90000), r.randint(8000, 60000), r.randint(2000, 30000)
        L.append((f"Calcule : {n(a)} + {n(b)} + {n(c)}.", n(a + b + c)))
        L.append((f"Calcule : {n(a + b)} − {n(c)}.", n(a + b - c)))
        s = r.randint(150000, 400000); d1, d2 = r.randint(20000, 60000), r.randint(10000, 55000)
        L.append((f"{(P := r.choice(NOMS))[0]} reçoit {f(s)} par transfert mobile. {P[1]} paie {f(d1)} de loyer puis {f(d2)} de provisions. Combien lui reste-t-il ?", f(s - d1 - d2)))
        x = r.randint(10000, 99999)
        L.append((f"Par quel nombre faut-il compléter {n(x)} pour obtenir {n(x + 4750)} ?", n(4750)))
        L.append((f"Vérifie par la preuve : {n(a + b)} − {n(b)} = ?", n(a)))
    elif i == 2:  # décimaux (+ -)
        a, b = r.randint(100, 9999) / 100, r.randint(100, 9999) / 100
        L.append((f"Calcule : {n(a)} + {n(b)}.", n(round(a + b, 2))))
        hi, lo = max(a, b), min(a, b)
        L.append((f"Calcule : {n(hi)} − {n(lo)}.", n(round(hi - lo, 2))))
        t = [round(r.randint(150, 450) / 100, 2) for _ in range(3)]
        L.append((f"Trois pièces de tissu mesurent {n(t[0])} m, {n(t[1])} m et {n(t[2])} m. Quelle est la longueur totale ?", n(round(sum(t), 2)) + " m"))
        v = round(r.randint(300, 1200) / 100, 2)
        L.append((f"Un bidon de 20 L est utilisé : on en verse {n(v)} L dans un arrosoir. Combien reste-t-il dans le bidon ?", n(round(20 - v, 2)) + " L"))
    elif i == 3:  # multiplication
        a, b = (r.randint(120, 980), r.randint(12, 89)) if cm2 else (r.randint(50, 480), r.randint(6, 59))
        L.append((f"Calcule : {n(a)} × {n(b)}.", n(a * b)))
        c = r.randint(25, 95)
        L.append((f"Calcule rapidement : {n(c)} × 100 ; {n(c)} × 1 000 ; {n(c)} × 10.", f"{n(c * 100)} ; {n(c * 1000)} ; {n(c * 10)}"))
        p, ps, pr = r.choice(PRODUITS); q = r.randint(7, 36)
        L.append((f"Un commerçant achète {q} {ps} à {f(pr)} l'un. Combien paie-t-il ?", f(q * pr)))
        d = round(r.randint(120, 950) / 100, 2); m = r.randint(6, 25)
        L.append((f"Un tuyau mesure {n(d)} m. Quelle est la longueur de {m} tuyaux ?", n(round(d * m, 2)) + " m"))
        h = r.randint(6, 14); deb = r.randint(30, 90) * 10
        L.append((f"Un forage fournit {n(deb)} L par heure. Combien de litres en {h} heures ?", n(deb * h) + " L"))
    elif i == 4:  # division
        b = r.randint(7, 45); q = r.randint(120, 900); rest = r.randint(1, b - 1); a = b * q + rest
        L.append((f"Effectue la division de {n(a)} par {b} : quotient et reste.", f"quotient {n(q)}, reste {rest}"))
        k = r.randint(8, 30); u = r.randint(250, 1400); tot = k * u
        L.append((f"{k} élèves se partagent équitablement {f(tot)} de bourse. Combien chacun reçoit-il ?", f(u)))
        sac = r.randint(25, 50); tot = r.randint(2000, 9000)
        L.append((f"On remplit des sacs de {sac} kg avec {n(tot)} kg de maïs. Combien de sacs pleins et combien de kg restent ?", f"{tot // sac} sacs pleins, reste {tot % sac} kg"))
        pl = r.choice([45, 50, 60]); el = r.randint(300, 700)
        L.append((f"Un autocar de {pl} places doit transporter {el} élèves. Combien de voyages faut-il ?", str(-(-el // pl))))
        L.append((f"Vérifie : {n(a)} = {b} × {n(q)} + {rest}. Cette égalité est-elle exacte ?", "Oui, c'est la preuve de la division."))
    elif i == 5:  # division décimaux / quotient décimal
        k = r.randint(4, 12); u = r.randint(150, 950) / 100; tot = round(u * k, 2)
        L.append((f"Divise {n(tot)} par {k}.", n(u)))
        k2 = r.choice([2, 4, 5, 8]); a = r.randint(10, 99)
        L.append((f"Calcule le quotient exact de {a} par {k2}.", n(a / k2)))
        d = r.randint(6, 18); t = r.randint(3, 9) * d * 5
        L.append((f"Un ruban de {n(t / 2)} m est coupé en {d} morceaux égaux. Quelle est la longueur d'un morceau ? (donne la valeur exacte)", n(t / 2 / d) + " m"))
        a = r.randint(300, 900) / 10
        L.append((f"Calcule : {n(a)} ÷ 10 ; {n(a)} ÷ 100.", f"{n(round(a / 10, 3))} ; {n(round(a / 100, 4))}"))
    elif i == 6:  # preuve par 9
        a, b = r.randint(120, 999), r.randint(12, 99)
        L.append((f"Calcule {a} × {b} puis fais la preuve par 9.", f"{a * b} ; reste de {a} = {a % 9}, de {b} = {b % 9}, produit des restes = {(a % 9) * (b % 9)} → reste {(a * b) % 9} (juste)"))
        a2, b2 = r.randint(1200, 9999), r.randint(120, 999)
        L.append((f"Fais la preuve par 9 de l'addition {a2} + {b2} = {a2 + b2}.", f"restes {a2 % 9} + {b2 % 9} = {(a2 % 9) + (b2 % 9)} ; reste de {a2 + b2} = {(a2 + b2) % 9} → {'exact' if (a2 % 9 + b2 % 9) % 9 == (a2 + b2) % 9 else 'faux'}"))
        L.append((f"Awa écrit 47 × 23 = 1 071. Sa preuve par 9 permet-elle de détecter une erreur ?", f"restes 2 et 5 → 10 → 1 ; reste de 1 071 = 9 → 0 ; 1 ≠ 0 : il y a une erreur (le produit exact est {47 * 23})."))
    elif i == 7:  # règle de trois
        p, ps, pr = r.choice(PRODUITS); a = r.randint(3, 9); b = a + r.randint(2, 9)
        L.append((f"{a} {ps} coûtent {f(a * pr)}. Combien coûtent {b} {ps} ?", f(b * pr)))
        k = r.randint(4, 8); u = r.randint(8, 20) * 100; h = r.randint(2, 6)
        L.append((f"Un ouvrier gagne {f(u * h)} pour {h} jours de travail. Combien gagnera-t-il en {h + k} jours ?", f(u * (h + k))))
        m1 = r.choice([4, 6, 8, 12]); d1 = r.choice([12, 18, 24]); m2 = m1 * 2
        L.append((f"{m1} maçons construisent un mur en {d1} jours. Combien de jours faudrait-il à {m2} maçons travaillant au même rythme ?", f"{d1 // 2} jours (plus d'ouvriers, moins de jours : proportionnalité inverse)"))
        v = r.randint(3, 9) * 5; L.append((f"Un cycliste parcourt {v * 3} km en 3 heures à vitesse constante. Combien de km en 5 heures ?", f"{v * 5} km"))
    elif i == 8:  # fractions
        a, b = r.randint(1, 4), r.choice([5, 6, 8, 10]); c = r.randint(1, 4)
        L.append((f"Calcule : {a}/{b} + {c}/{b}.", fr(Fraction(a + c, b))))
        d = r.choice([3, 4, 5, 6]); e = r.choice([2, 3, 4]); 
        L.append((f"Calcule : 1/{d} + 1/{e}.", fr(Fraction(1, d) + Fraction(1, e))))
        L.append((f"Simplifie la fraction {18 * 2}/{24 * 2}.", fr(Fraction(36, 48))))
        tot = r.randint(4, 12) * 600
        L.append((f"Les 3/4 d'un champ de {n(tot)} m² sont cultivés en manioc. Quelle surface est cultivée en manioc ?", n(tot * 3 // 4) + " m²"))
        s = r.randint(5, 12) * 4000
        L.append((f"Les 2/5 d'une somme valent {f(s)}. Quelle est la somme totale ?", f(s * 5 // 2)))
        L.append((f"Calcule : 3/4 × 2/5 ; puis 3/4 ÷ 2/5.", f"{fr(Fraction(3, 4) * Fraction(2, 5))} ; {fr(Fraction(3, 4) / Fraction(2, 5))}"))
    elif i == 9:  # nombres complexes
        h1, m1, h2, m2 = r.randint(1, 4), r.randint(20, 55), r.randint(1, 3), r.randint(15, 50)
        t = (h1 * 60 + m1) + (h2 * 60 + m2)
        L.append((f"Calcule : {h1} h {m1} min + {h2} h {m2} min.", f"{t // 60} h {t % 60} min"))
        d = r.randint(8, 12) * 60 + r.randint(5, 50); a = d + r.randint(95, 320)
        L.append((f"Un car part à {d // 60} h {d % 60:02d} et arrive à {a // 60} h {a % 60:02d}. Quelle est la durée du voyage ?", f"{(a - d) // 60} h {(a - d) % 60} min"))
        s = r.randint(2500, 9000)
        L.append((f"Convertis {n(s)} secondes en heures, minutes et secondes.", f"{s // 3600} h {s % 3600 // 60} min {s % 60} s"))
        L.append((f"Multiplie 2 h 25 min par 3.", f"{(2 * 60 + 25) * 3 // 60} h {(2 * 60 + 25) * 3 % 60} min"))
    elif i == 10:  # pourcentage
        p = r.choice([5, 10, 15, 20, 25, 30]); s = r.randint(4, 20) * 5000
        L.append((f"Calcule {p} % de {f(s)}.", f(s * p // 100)))
        rem = r.choice([10, 20, 25]); pr = r.randint(5, 30) * 1000
        L.append((f"Un téléphone coûte {f(pr)}. Pendant les soldes, il baisse de {rem} %. Quel est le nouveau prix ?", f(pr - pr * rem // 100)))
        tot = r.choice([40, 50, 60, 80]); adm = tot * r.choice([50, 60, 75, 80]) // 100
        L.append((f"Sur {tot} candidats, {adm} sont admis. Quel est le pourcentage de réussite ?", f"{n(adm * 100 / tot)} %"))
        ht = r.randint(2, 9) * 10000
        L.append((f"Un article coûte {f(ht)} hors taxe ; la TVA est de 18 %. Calcule la TVA et le prix toutes taxes comprises.", f"TVA {f(ht * 18 // 100)} ; prix TTC {f(ht + ht * 18 // 100)}"))
    elif i == 11:  # intérêt
        c = r.randint(2, 10) * 50000; t = r.choice([4, 5, 6, 8, 10]); a = r.randint(1, 4)
        L.append((f"Un capital de {f(c)} est placé à {t} % par an pendant {a} an{'s' if a > 1 else ''}. Calcule l'intérêt.", f(c * t * a // 100)))
        c2 = r.randint(2, 6) * 100000; i2 = c2 * 6 // 100
        L.append((f"Un capital de {f(c2)} rapporte {f(i2)} en 1 an. Calcule le taux.", "6 %"))
        t3 = r.choice([5, 8, 10]); i3 = r.randint(2, 6) * 10000
        L.append((f"Un placement à {t3} % rapporte {f(i3)} d'intérêt en 1 an. Quel capital a été placé ?", f(i3 * 100 // t3)))
        L.append((f"Un capital de {f(200000)} placé à 5 % rapporte {f(30000)} d'intérêt. Pendant combien de temps ?", "3 ans (10 000 F par an)"))
    elif i == 12:  # système métrique
        a = r.randint(12, 980)
        L.append((f"Convertis {a} dam en m ; {a} cm en m ; {a} dm en km.", f"{n(a * 10)} m ; {n(a / 100)} m ; {n(a / 10000)} km"))
        cl = r.randint(2, 99) * 25
        L.append((f"Convertis {n(cl)} cL en L ; 3,5 kg en g ; 4 t en kg.", f"{n(cl / 100)} L ; 3 500 g ; 4 000 kg"))
        e = r.choice([5000, 10000, 20000, 25000])
        d = r.randint(3, 9)
        L.append((f"Sur une carte à l'échelle 1/{n(e)}, deux villages sont distants de {d} cm. Quelle est la distance réelle en mètres ? en km ?", f"{n(d * e / 100)} m ; {n(d * e / 100000)} km"))
        L.append((f"Une citerne de 6 m³ est remplie d'eau. Combien de litres ? Combien pèse l'eau (1 L d'eau pèse 1 kg) ?", "6 000 L ; 6 000 kg soit 6 t"))
        ha = r.randint(2, 9)
        L.append((f"Convertis {ha} ha en ares et en m² ; puis {n(ha * 350)} ca en a.", f"{ha * 100} a ; {n(ha * 10000)} m² ; {n(ha * 3.5)} a"))
    else:  # géométrie
        l, w = r.randint(12, 60), r.randint(8, 40)
        L.append((f"Un terrain rectangulaire mesure {l} m sur {w} m. Calcule son périmètre et son aire.", f"périmètre {2 * (l + w)} m ; aire {n(l * w)} m²"))
        b, h = r.randint(8, 40), r.randint(5, 30)
        L.append((f"Calcule l'aire d'un triangle de base {b} m et de hauteur {h * 2} m.", f"{n(b * h)} m²"))
        D, d = r.randint(5, 12) * 2, r.randint(3, 8) * 2
        L.append((f"Un losange a pour diagonales {D} cm et {d} cm. Calcule son aire.", f"{n(D * d // 2)} cm²"))
        L.append((f"Un parallélogramme a pour base {b} m et pour hauteur {h} m. Calcule son aire.", f"{n(b * h)} m²"))
        if cm2:
            rr = r.choice([7, 14, 21]); L.append((f"Calcule la circonférence et l'aire d'un cercle de rayon {rr} m (π ≈ 22/7).", f"circonférence {n(44 * rr // 7)} m ; aire {n(22 * rr * rr // 7)} m²"))
            a, bb, c = r.randint(2, 9), r.randint(2, 6), r.randint(2, 5)
            L.append((f"Calcule le volume d'un bassin de {a * 2} m de long, {bb} m de large et {c} m de profondeur, puis sa capacité en litres.", f"{n(a * 2 * bb * c)} m³ ; {n(a * 2 * bb * c * 1000)} L"))
        else:
            c = r.randint(2, 9); L.append((f"Calcule le périmètre d'un carré de côté {c * 3} m, puis son aire.", f"{c * 12} m ; {n((c * 3) ** 2)} m²"))
    return L


CH_TITRES = [
    ("Les grands nombres", "Un nombre se lit par tranches de trois chiffres : unités, milliers, millions. On range les nombres en comparant d'abord le nombre de chiffres, puis les chiffres de gauche à droite."),
    ("Addition et soustraction", "On additionne chiffre par chiffre en posant les unités sous les unités. La soustraction est l'opération inverse de l'addition : la preuve se fait en additionnant le résultat et le plus petit nombre."),
    ("Les nombres décimaux : addition et soustraction", "On aligne les virgules, virgule sous virgule, et on complète par des zéros si besoin."),
    ("La multiplication", "Multiplier par 10, 100, 1 000 déplace la virgule de 1, 2, 3 rangs vers la droite. Pour un produit de décimaux, on multiplie comme des entiers puis on place la virgule (autant de décimales que dans les deux facteurs)."),
    ("La division avec reste", "Dividende = diviseur × quotient + reste, avec reste < diviseur. Le partage équitable et la recherche du nombre de parts se traitent par la division."),
    ("La division des nombres décimaux", "On peut diviser un décimal par un entier en continuant la division après la virgule. Diviser par 10, 100, 1 000 déplace la virgule vers la gauche."),
    ("La preuve par 9", "On remplace chaque nombre par le reste de sa division par 9. Pour une multiplication, le reste du produit est égal au reste du produit des restes. Si les restes ne concordent pas, il y a une erreur."),
    ("La règle de trois", "Quand deux grandeurs sont proportionnelles, on cherche la valeur d'une unité (réduction à l'unité), puis on multiplie. Si l'une augmente quand l'autre diminue (ouvriers et jours), la proportionnalité est inverse."),
    ("Les fractions", "Pour additionner deux fractions, on les réduit au même dénominateur. Prendre a/b d'un nombre : on divise par b puis on multiplie par a. Diviser par une fraction, c'est multiplier par son inverse."),
    ("Les nombres complexes (durées)", "1 h = 60 min ; 1 min = 60 s. On convertit en retenant par 60 et non par 10."),
    ("Le pourcentage", "Calculer p % d'une quantité, c'est la multiplier par p et la diviser par 100. Remise : on retire le pourcentage ; taxe : on l'ajoute."),
    ("Calcul de l'intérêt", "Intérêt = capital × taux × temps ÷ 100 (temps en années). On peut retrouver le taux, le capital ou le temps par l'opération inverse."),
    ("Le système métrique", "Longueur : km hm dam m dm cm mm. Capacité : L, dL, cL, mL. Masse : t, kg, g. Surfaces agraires : 1 ha = 100 a = 10 000 m². 1 m³ = 1 000 L. Échelle 1/e : 1 cm sur la carte = e cm sur le terrain."),
    ("La géométrie : périmètres, aires, volumes", "Rectangle : L × l. Triangle : base × hauteur ÷ 2. Parallélogramme : base × hauteur. Losange : D × d ÷ 2. Cercle : 2 × π × r et π × r². Pavé : L × l × h."),
]
def chapitre_extra(niv, i, r):
    """Exercices supplémentaires par leçon (calculs, problèmes, oral) : corrigés calculés."""
    cm2 = niv == "CM2"
    L = []
    P = lambda: r.choice(NOMS)
    if i == 0:
        a = r.randint(100, 999) * 1000 + r.randint(0, 999)
        L.append((f"Décompose {n(a)} en milliers, centaines, dizaines et unités.", f"{a // 1000} milliers, {a % 1000 // 100} centaines, {a % 100 // 10} dizaines, {a % 10} unités"))
        b = r.randint(10, 99) * (100000 if cm2 else 1000)
        L.append((f"Écris le nombre qui vient juste avant {n(b)} et celui qui vient juste après.", f"{n(b - 1)} et {n(b + 1)}"))
        c = r.randint(1000, 9999) * 100
        L.append((f"Arrondis {n(c + 37)} à la centaine la plus proche, puis au millier le plus proche.", f"{n(round((c + 37) / 100) * 100)} ; {n(round((c + 37) / 1000) * 1000)}"))
        x, y = r.randint(2, 9), r.randint(1, 9)
        L.append((f"Un stade peut accueillir {x * 10000 + y * 1000} spectateurs. Écris ce nombre en chiffres avec les espaces et dis combien il y a de milliers.", f"{n(x * 10000 + y * 1000)} ; {x * 10 + y} milliers"))
    elif i == 1:
        a, b = r.randint(20000, 80000), r.randint(5000, 19999)
        L.append((f"Calcule de tête : {n(a)} + 1 000 ; {n(a)} − 10 000 ; {n(a)} + 500.", f"{n(a + 1000)} ; {n(a - 10000)} ; {n(a + 500)}"))
        t, d = r.randint(300000, 700000), r.randint(40000, 120000)
        L.append((f"Une école reçoit {f(t)} de subvention et dépense {f(d)} en fournitures. Quelle somme lui reste-t-il ?", f(t - d)))
        v1, v2, v3 = r.randint(2000, 9000), r.randint(2000, 9000), r.randint(2000, 9000)
        L.append((f"Au marché, {P()[0]} achète du riz à {f(v1)}, de l'huile à {f(v2)} et du poisson à {f(v3)}. Elle donne un billet de {f(((v1 + v2 + v3) // 5000 + 1) * 5000)}. Combien lui rend-on ?", f(((v1 + v2 + v3) // 5000 + 1) * 5000 - v1 - v2 - v3)))
        L.append((f"Trouve le nombre manquant : {n(a)} + ... = {n(a + b)}.", n(b)))
        L.append((f"Une pirogue transporte {r.randint(150, 400)} kg le matin et {r.randint(150, 400)} kg le soir.", "à compléter"))
        L.pop()
        m, s2 = r.randint(150, 400), r.randint(150, 400)
        L.append((f"Une pirogue transporte {m} kg de poisson le matin et {s2} kg le soir. Quelle est la charge de la journée ?", f"{m + s2} kg"))
    elif i == 2:
        a, b = r.randint(100, 900) / 10, r.randint(10, 99) / 10
        L.append((f"Pose et calcule : {n(a)} + {n(b)} + 2,75.", n(round(a + b + 2.75, 2))))
        L.append((f"Complète à l'unité supérieure : 3,4 → ... ; 12,75 → ... ; 0,9 → ... (ajoute le nombre qui manque).", "0,6 ; 0,25 ; 0,1"))
        h = r.randint(130, 175) / 100; h2 = round(h + r.randint(5, 25) / 100, 2)
        L.append((f"Awa mesure {n(h)} m et son frère mesure {n(h2)} m. Quelle est la différence de taille ?", f"{n(round(h2 - h, 2))} m"))
        p1, p2 = r.randint(15, 99) / 10, r.randint(15, 99) / 10
        L.append((f"Un colis pèse {n(p1)} kg et un autre {n(p2)} kg. Quel est le poids total ? Quelle est la différence entre les deux ?", f"{n(round(p1 + p2, 2))} kg ; {n(round(abs(p1 - p2), 2))} kg"))
        L.append((f"Range du plus petit au plus grand : 4,5 ; 4,05 ; 4,55 ; 4,505.", "4,05 < 4,5 < 4,505 < 4,55"))
    elif i == 3:
        a, b = r.randint(15, 95), r.randint(110, 980)
        L.append((f"Calcule : {n(b)} × {a} ; puis {n(b)} × {a * 10}.", f"{n(b * a)} ; {n(b * a * 10)}"))
        L.append((f"Calcule de tête : 25 × 4 ; 50 × 6 ; 125 × 8 ; 15 × 20.", "100 ; 300 ; 1 000 ; 300"))
        pa, pb = r.randint(12, 45), r.randint(500, 2500)
        L.append((f"Un cahier coûte {f(pb)}. Quel est le prix de {pa} cahiers ?", f(pa * pb)))
        c, d = r.randint(25, 95) / 10, r.randint(3, 9) / 10
        L.append((f"Calcule : {n(c)} × {n(d)}.", n(round(c * d, 2))))
        sal = r.randint(40, 90) * 1000; mois = r.randint(6, 12)
        L.append((f"Un gardien gagne {f(sal)} par mois. Combien gagne-t-il en {mois} mois ?", f(sal * mois)))
    elif i == 4:
        a = r.randint(1500, 9500); b = r.choice([6, 7, 8, 9, 12, 15, 25])
        L.append((f"Divise {n(a)} par {b} (quotient et reste).", f"quotient {n(a // b)}, reste {a % b}"))
        pr = r.randint(600, 4000); q = r.randint(6, 25)
        L.append((f"{q} carnets coûtent {f(pr * q)}. Quel est le prix d'un carnet ?", f(pr)))
        pl = r.randint(30, 90); ou = r.randint(8, 30)
        L.append((f"Un planteur répartit {n(pl * ou + r.randint(1, ou - 1))} plants en rangées de {ou}. Combien de rangées complètes obtient-il ? (le reste est donné dans le corrigé)", "à calculer"))
        L.pop()
        tot = r.randint(600, 1500); rg = r.choice([12, 15, 18, 20, 25])
        L.append((f"Un planteur répartit {n(tot)} plants en rangées de {rg}. Combien de rangées complètes obtient-il et combien de plants restent ?", f"{tot // rg} rangées, reste {tot % rg} plants"))
        L.append((f"Calcule de tête : 480 ÷ 10 ; 4 800 ÷ 100 ; 360 ÷ 6 ; 1 000 ÷ 8.", "48 ; 48 ; 60 ; 125"))
    elif i == 5:
        a = r.randint(11, 99) / 10; k = r.choice([2, 4, 5])
        L.append((f"Calcule {n(a)} ÷ {k}.", n(round(a / k, 4))))
        tot = r.randint(10, 60) * 5; k2 = r.choice([4, 8, 10])
        L.append((f"On partage {f(tot * 100)} entre {k2} personnes. Combien reçoit chacune ?", f(tot * 100 / k2)))
        d = r.randint(2, 9); L.append((f"Une corde de {n(d * 2.5)} m est coupée en {d} morceaux égaux. Quelle est la longueur d'un morceau ?", f"{n(2.5)} m"))
        L.append((f"Combien de bouteilles de 1,5 L peut-on remplir avec un fût de 60 L ?", "40 bouteilles"))
    elif i == 6:
        a, b = r.randint(1000, 9999), r.randint(100, 999)
        L.append((f"Calcule {a} − {b} puis vérifie par la preuve par 9.", f"{a - b} ; restes {a % 9} − {b % 9} → {(a - b) % 9} (juste)"))
        a2 = r.randint(20, 99)
        L.append((f"Donne le reste de la division de {a2 * 111 + 7} par 9 en additionnant ses chiffres.", f"{(a2 * 111 + 7) % 9}"))
        L.append((f"Kofi trouve 36 × 14 = 494. Utilise la preuve par 9 pour savoir s'il s'est trompé.", f"restes 0 et 5 → produit 0 ; reste de 494 = 8 → 0 ≠ 8 : erreur. Le bon résultat est {36 * 14}."))
    elif i == 7:
        a = r.randint(3, 8); pu = r.randint(5, 20) * 100
        L.append((f"{a} cahiers coûtent {f(a * pu)}. Quel est le prix de 12 cahiers ?", f(12 * pu)))
        km = r.randint(4, 9) * 10; L.append((f"Une moto consomme {r.randint(2, 4)} L pour {km} km.", "à compléter")); L.pop()
        L1 = r.randint(2, 4); k = r.randint(3, 8) * 10
        L.append((f"Une moto consomme {L1} L d'essence pour {k} km. Combien de litres pour {k * 5} km ?", f"{L1 * 5} L"))
        m, j = r.choice([5, 6, 10]), r.choice([12, 15, 20])
        L.append((f"{m} ouvriers creusent un puits en {j} jours. Combien de jours faudrait-il à {m * 2} ouvriers ?", f"{j // 2} jours"))
        r1 = r.randint(2, 5) * 100; L.append((f"{r.randint(3, 6)} kg de tomates coûtent ...", "à compléter")); L.pop()
        kg = r.randint(3, 6); prk = r.randint(3, 9) * 100
        L.append((f"{kg} kg de tomates coûtent {f(kg * prk)}. Combien coûtent 2,5 kg ?", f(prk * 2.5)))
        L.append((f"Un robinet remplit un seau de 12 L en 4 minutes. Combien de litres en 10 minutes ?", "30 L"))
    elif i == 8:
        L.append((f"Écris les fractions : trois quarts ; cinq huitièmes ; sept dixièmes.", "3/4 ; 5/8 ; 7/10"))
        L.append((f"Compare : 3/4 et 5/8 ; 2/3 et 3/5 (réduis au même dénominateur).", "3/4 > 5/8 (6/8 > 5/8) ; 2/3 > 3/5 (10/15 > 9/15)"))
        a, b = r.choice([(2, 3), (3, 5), (1, 6), (5, 8)])
        L.append((f"Calcule {fr(Fraction(7, 8))} − {fr(Fraction(1, 4))}.", fr(Fraction(7, 8) - Fraction(1, 4))))
        tot = r.randint(3, 9) * 800
        L.append((f"Un sac de {n(tot)} g est vendu : on a vendu les 3/8 du sac. Quelle masse a été vendue ? Quelle masse reste-t-il ?", f"{n(tot * 3 // 8)} g vendus ; {n(tot - tot * 3 // 8)} g restent"))
        L.append((f"Écris 0,75 ; 0,5 et 0,2 sous forme de fractions simplifiées.", "3/4 ; 1/2 ; 1/5"))
        L.append((f"Calcule : 2/3 de 90 ; 3/5 de 250 ; 5/6 de 1 200.", "60 ; 150 ; 1 000"))
    elif i == 9:
        L.append((f"Convertis 2 h 45 min en minutes ; 195 min en heures et minutes.", "165 min ; 3 h 15 min"))
        h, m = r.randint(6, 9), r.choice([10, 15, 20, 30, 40, 45])
        L.append((f"Le cours commence à {h} h {m:02d} et dure 1 h 35 min. À quelle heure finit-il ?", f"{(h * 60 + m + 95) // 60} h {(h * 60 + m + 95) % 60:02d}"))
        L.append((f"Calcule : 5 h 20 min − 2 h 45 min.", "2 h 35 min"))
        L.append((f"Un trajet dure 1 h 30 min. Combien de temps pour 4 trajets ?", "6 h"))
        L.append((f"Une émission dure {r.randint(2, 5) * 20} minutes. Exprime cette durée en heures et minutes.", "voir calcul"))
        L.pop()
        mn = r.randint(100, 300)
        L.append((f"Une émission dure {mn} minutes. Exprime cette durée en heures et minutes.", f"{mn // 60} h {mn % 60} min"))
    elif i == 10:
        L.append((f"Écris sous forme de pourcentage : 1/2 ; 1/4 ; 3/4 ; 1/10.", "50 % ; 25 % ; 75 % ; 10 %"))
        pr = r.randint(2, 8) * 5000
        L.append((f"Un commerçant augmente le prix d'un article de {f(pr)} de 20 %. Quel est le nouveau prix ?", f(pr + pr // 5)))
        tot = r.choice([200, 250, 400, 500])
        L.append((f"Une école compte {tot} élèves dont 56 % de filles. Combien de filles ? Combien de garçons ?", f"{tot * 56 // 100} filles ; {tot - tot * 56 // 100} garçons"))
        L.append((f"Calcule 15 % de 80 000 F et 12,5 % de 40 000 F.", "12 000 F ; 5 000 F"))
        L.append((f"Un salaire de 90 000 F subit une retenue de 4 %. Quelle somme reste-t-il ?", "86 400 F"))
    elif i == 11:
        c = r.randint(2, 8) * 100000
        L.append((f"Calcule l'intérêt de {f(c)} placés à 5 % pendant 1 an, puis pendant 3 ans.", f"{f(c * 5 // 100)} ; {f(c * 5 * 3 // 100)}"))
        L.append((f"Un capital de 150 000 F rapporte 9 000 F en 1 an. Quel est le taux ?", "6 %"))
        L.append((f"Après 2 ans à 4 %, un capital de 250 000 F a rapporté combien d'intérêt ? Quelle somme possède alors le déposant ?", "20 000 F ; 270 000 F"))
        L.append((f"Pendant 6 mois à 10 % par an, quel est l'intérêt de 120 000 F ?", "6 000 F"))
    elif i == 12:
        L.append((f"Convertis : 2,5 km en m ; 350 cm en m ; 4 800 m en km.", "2 500 m ; 3,5 m ; 4,8 km"))
        L.append((f"Une bouteille contient 75 cL. Combien de bouteilles pour remplir 15 L ?", "20 bouteilles"))
        L.append((f"Un sac de ciment pèse 50 kg. Quelle est la masse de 36 sacs en tonnes ?", "1,8 t"))
        L.append((f"Sur un plan à l'échelle 1/200, une pièce mesure 4,5 cm de long. Quelle est sa longueur réelle ?", "9 m"))
        L.append((f"Un champ de 2,5 ha est divisé en parcelles de 5 a. Combien de parcelles ?", "50 parcelles"))
        L.append((f"Une cuve contient 3,6 m³. Combien de seaux de 12 L peut-on remplir ?", "300 seaux"))
    else:
        L.append((f"Un champ carré a 36 m de côté. Calcule son périmètre, son aire en m² puis en ares.", "144 m ; 1 296 m² ; 12,96 a"))
        L.append((f"Un rectangle a un périmètre de 70 m et une longueur de 20 m. Calcule sa largeur puis son aire.", "15 m ; 300 m²"))
        L.append((f"Un trapèze a pour bases 12 m et 8 m et pour hauteur 5 m. Calcule son aire.", "50 m²"))
        L.append((f"Un clos rectangulaire de 30 m sur 20 m est entouré d'un grillage vendu {f(1500)} le mètre. Quel est le prix du grillage ?", f(2 * (30 + 20) * 1500)))
        if cm2:
            L.append((f"Une citerne cylindrique a un rayon de 7 dm et une hauteur de 10 dm. Calcule son volume (π ≈ 22/7) et sa capacité en litres.", "1 540 dm³ ; 1 540 L"))
            L.append((f"Un cube a 4 m d'arête. Calcule son volume.", "64 m³"))
        else:
            L.append((f"Un pavé mesure 5 cm, 4 cm et 3 cm. Calcule son volume.", "60 cm³"))
            L.append((f"Un cube a 4 cm d'arête. Calcule son volume.", "64 cm³"))
    return L


CEOBJ = [("cahier", "cahiers", 200), ("stylo", "stylos", 100), ("sachet d'eau", "sachets d'eau", 50), ("mangue", "mangues", 100), ("beignet", "beignets", 50), ("ballon", "ballons", 500), ("pagne", "pagnes", 2500), ("règle", "règles", 150)]


def chapitre_ce(niv, i, r):
    """Chapitres CE1 / CE2 : exercices originaux (corrigés calculés)."""
    return _ce(niv, i, r) + _ce_plus(niv, i, random.Random(f"plus-{niv}-{i}-2026"))


def _ce(niv, i, r):
    ce2 = niv == "CE2"
    L = []
    P = lambda: r.choice(NOMS)
    ob = lambda: r.choice(CEOBJ)
    if i == 0:  # nombres
        top = 9999 if ce2 else 999
        for _ in range(2):
            a = r.randint(120, top)
            L.append((f"Décompose {n(a)} : combien de milliers, de centaines, de dizaines, d'unités ?" if ce2 else f"Décompose {a} : combien de centaines, de dizaines, d'unités ?",
                      (f"{a // 1000} millier{'s' if a // 1000 > 1 else ''}, {a % 1000 // 100} centaine{'s' if a % 1000 // 100 > 1 else ''}, {a % 100 // 10} dizaine{'s' if a % 100 // 10 > 1 else ''}, {a % 10} unité{'s' if a % 10 > 1 else ''}" if ce2 else f"{a // 100} centaine{'s' if a // 100 > 1 else ''}, {a % 100 // 10} dizaine{'s' if a % 100 // 10 > 1 else ''}, {a % 10} unité{'s' if a % 10 > 1 else ''}")))
        a = r.randint(120, top - 3)
        L.append((f"Écris le nombre qui vient juste avant {n(a)} et celui qui vient juste après.", f"{n(a - 1)} et {n(a + 1)}"))
        v = sorted(r.sample(range(100, top), 4))
        w = v[:]; r.shuffle(w)
        L.append((f"Range du plus petit au plus grand : {' ; '.join(n(x) for x in w)}.", " < ".join(n(x) for x in v)))
        s = r.choice([10, 100]) if not ce2 else r.choice([100, 1000]); b = r.randint(2, 9) * s
        L.append((f"Continue la suite de {n(s)} en {n(s)} : {n(b)}, {n(b + s)}, {n(b + 2 * s)}, ...", f"{n(b + 3 * s)}, {n(b + 4 * s)}, {n(b + 5 * s)}"))
        c = r.randint(2, 8)
        L.append((f"Combien y a-t-il de dizaines dans {c * 100 + r.randint(0, 9) * 10 + 0}?".replace("?", " ?"), "—"))
        L.pop()
        L.append((f"Combien y a-t-il de dizaines entières dans {n(c * 100)} ?", n(c * 10)))
    elif i == 1:  # addition
        a, b = (r.randint(120, 480), r.randint(110, 450)) if not ce2 else (r.randint(1200, 4800), r.randint(1100, 4500))
        L.append((f"Pose et calcule : {n(a)} + {n(b)}.", n(a + b)))
        c = r.randint(26, 69) if not ce2 else r.randint(260, 690)
        d = r.randint(27, 58) if not ce2 else r.randint(270, 580)
        L.append((f"Calcule avec retenue : {n(c)} + {n(d)}.", n(c + d)))
        x, y = r.randint(35, 85) * 10, r.randint(2, 9) * 100
        pn = P()
        L.append((f"{pn[0]} a {f(x)} et reçoit {f(y)}. Combien a-t-{pn[1].lower()} maintenant ?", f(x + y)))
        L.append((f"Complète : {n(c)} + ... = {n(c + 50)}.", "50"))
        t = r.randint(2, 4)
        L.append((f"Ajoute 10 puis 100 à {n(a)}.", f"{n(a + 10)} puis {n(a + 110)}"))
    elif i == 2:  # soustraction
        a = r.randint(500, 990) if not ce2 else r.randint(5000, 9900); b = r.randint(120, 480) if not ce2 else r.randint(1200, 4800)
        L.append((f"Pose et calcule : {n(a)} − {n(b)}.", n(a - b)))
        c = r.randint(62, 98) * (1 if not ce2 else 10); d = r.randint(23, 59) * (1 if not ce2 else 10)
        L.append((f"Calcule : {n(c)} − {n(d)}.", n(c - d)))
        tot = r.randint(5, 9) * 100; dep = r.randint(120, 380)
        L.append((f"Un commerçant a {tot} mangues et en vend {dep}. Combien lui en reste-t-il ?", str(tot - dep)))
        L.append((f"Vérifie par l'addition : {n(a)} − {n(b)} = {n(a - b)}. Calcule {n(a - b)} + {n(b)}.", n(a)))
        L.append((f"Complète : {n(a)} − ... = {n(a - 100)}.", "100"))
    elif i == 3:  # tables
        t = [2, 3, 4, 5] if not ce2 else [6, 7, 8, 9]
        L.append((f"Écris la table de {t[0]} (de {t[0]} × 1 à {t[0]} × 10).", " ; ".join(str(t[0] * k) for k in range(1, 11))))
        L.append((f"Écris la table de {t[1]} (de {t[1]} × 1 à {t[1]} × 10).", " ; ".join(str(t[1] * k) for k in range(1, 11))))
        L += [(f"{a} × {b}", str(a * b)) for a, b in [(r.choice(t), r.randint(2, 9)) for _ in range(3)]]
        a = r.choice(t)
        L.append((f"Une boîte contient {a} crayons. Combien de crayons dans {r.randint(3, 9)} boîtes ?", "à calculer"))
        L.pop()
        k = r.randint(3, 9)
        L.append((f"Une boîte contient {a} crayons. Combien de crayons dans {k} boîtes ?", str(a * k)))
    elif i == 4:  # multiplication
        a, b = (r.randint(12, 49), r.randint(2, 5)) if not ce2 else (r.randint(125, 480), r.randint(3, 9))
        L.append((f"Pose et calcule : {a} × {b}.", n(a * b)))
        c, d = (r.randint(2, 9) * 10, r.randint(2, 5)) if not ce2 else (r.randint(21, 49), r.randint(12, 29))
        L.append((f"Calcule : {c} × {d}.", n(c * d)))
        o, op, pr = ob(); q = r.randint(3, 9)
        L.append((f"{q} {op} à {f(pr)} l'un : quel est le prix total ?", f(q * pr)))
        L.append((f"Calcule : {a} × 10 ; {a} × 100.", f"{n(a * 10)} ; {n(a * 100)}"))
        L.append((f"Le double de {n(a)} est ... ; le triple de {n(a)} est ...", f"{n(a * 2)} ; {n(a * 3)}"))
    elif i == 5:  # partage / division
        if not ce2:
            a = r.randint(6, 24) * 2
            L.append((f"Quelle est la moitié de {a} ? le double de {a} ?", f"{a // 2} ; {a * 2}"))
            q = r.randint(3, 9); k = r.choice([2, 3, 4, 5])
            L.append((f"On partage {q * k} bonbons entre {k} enfants. Combien chacun en reçoit-il ?", str(q)))
            L.append((f"On range {r.randint(3, 9) * 5} œufs par plateaux de 5. Combien de plateaux ?", "à calculer")); L.pop()
            m = r.randint(3, 9)
            L.append((f"On range {m * 5} œufs par plateaux de 5. Combien de plateaux ?", str(m)))
            L.append((f"Combien de fois 4 dans 20 ? dans 36 ? dans 28 ?", "5 ; 9 ; 7"))
            L.append((f"Quel est le quart de 40 ? le tiers de 30 ?", "10 ; 10"))
        else:
            a, b = r.randint(150, 950), r.choice([3, 4, 5, 6, 7, 8, 9])
            L.append((f"Divise {a} par {b} : quotient et reste.", f"quotient {a // b}, reste {a % b}"))
            L.append((f"Vérifie : {b} × {a // b} + {a % b} = ?", str(a)))
            q = r.randint(12, 48); k = r.choice([3, 4, 5, 6, 7])
            L.append((f"{k} amis se partagent équitablement {f(q * k * 10)}. Combien chacun reçoit-il ?", f(q * 10)))
            tot = r.randint(80, 190); pl = r.choice([4, 6, 8])
            L.append((f"On range {tot} billes dans des sachets de {pl}. Combien de sachets pleins ? combien de billes restent ?", f"{tot // pl} sachets ; {tot % pl} billes"))
            L.append((f"Calcule de tête : 24 ÷ 3 ; 40 ÷ 5 ; 63 ÷ 7 ; 72 ÷ 9.", "8 ; 8 ; 9 ; 8"))
    elif i == 6:  # monnaie
        x = r.randint(21, 89) * 10
        L.append((f"Je dois {f(x)}. Je donne un billet de 1 000 F. Combien me rend-on ?", f(1000 - x)))
        L.append((f"Avec une pièce de 500 F, une de 200 F, une de 100 F et deux de 50 F, quelle somme ai-je ?", f(500 + 200 + 100 + 100)))
        a, b, c = r.randint(2, 9) * 100, r.randint(2, 9) * 100, r.randint(1, 5) * 50
        L.append((f"J'achète un cahier à {f(a)}, un crayon à {f(c)} et un livre à {f(b)}. Combien dois-je payer ?", f(a + b + c)))
        L.append((f"J'ai {f(5000)}. Je dépense {f(a + b)}. Combien me reste-t-il ?", f(5000 - a - b)))
        L.append((f"Écris deux façons de former {f(750)} avec des pièces de 500 F, 200 F, 100 F et 50 F.", "500 + 200 + 50 ; 500 + 100 + 100 + 50"))
    elif i == 7:  # longueurs
        a = r.randint(2, 9)
        L.append((f"Convertis : {a} m en cm ; {a} dm en cm ; {a * 100} cm en m.", f"{a * 100} cm ; {a * 10} cm ; {a} m"))
        if ce2:
            k = r.randint(2, 9)
            L.append((f"Convertis : {k} km en m ; {k} hm en m ; {k} dam en m ; {n(k * 1000 + 250)} m en km et m.", f"{n(k * 1000)} m ; {k * 100} m ; {k * 10} m ; {k} km {250} m"))
            L.append((f"Un village est à {n(k * 1000 + 500)} m de l'école. Exprime cette distance en km et m, puis en km avec une virgule.", f"{k} km 500 m ; {k},5 km"))
        else:
            L.append((f"Une corde mesure {a * 100 + 40} cm. Combien de mètres et de centimètres ?", f"{a} m {40} cm"))
            L.append((f"Compare : 3 m et 250 cm ; 1 m et 99 cm.", "3 m > 250 cm ; 1 m > 99 cm"))
        l1, l2 = r.randint(2, 9) * 50, r.randint(2, 9) * 50
        L.append((f"Deux tuyaux mesurent {l1} cm et {l2} cm. Quelle longueur mis bout à bout ?", f"{l1 + l2} cm = {n((l1 + l2) / 100)} m"))
        L.append((f"Une table mesure 1 m 20 cm de long. Quelle est sa longueur en cm ?", "120 cm"))
    elif i == 8:  # masses, capacités
        k = r.randint(2, 9)
        L.append((f"Convertis : {k} kg en g ; {k} L en cL ; {n(k * 1000)} g en kg.", f"{n(k * 1000)} g ; {k * 100} cL ; {k} kg"))
        L.append((f"Un sac de riz pèse 25 kg. Combien pèsent {k} sacs ?", f"{25 * k} kg"))
        L.append((f"Un bidon de 20 L est rempli avec des seaux de 5 L. Combien de seaux ?", "4 seaux"))
        L.append((f"Un colis pèse 1 kg 500 g. Combien de grammes ?", "1 500 g"))
        L.append((f"Une bouteille contient 1 L. Combien de verres de 25 cL peut-on remplir ?", "4 verres"))
    elif i == 9:  # durées
        L.append((f"Combien de minutes dans 1 h ? dans 2 h ? dans 1 h 30 min ?", "60 min ; 120 min ; 90 min"))
        h, m = r.randint(6, 9), r.choice([15, 30, 45])
        L.append((f"L'école commence à {h} h et finit à {h + 4} h {m:02d}. Quelle est la durée ?", f"4 h {m:02d} min"))
        L.append((f"Écris dans l'ordre les jours de la semaine, puis dis combien il y a de jours en 2 semaines.", "lundi, mardi, mercredi, jeudi, vendredi, samedi, dimanche ; 14 jours"))
        L.append((f"Combien de mois dans une année ? Combien de jours dans une semaine ?", "12 mois ; 7 jours"))
        d = r.randint(20, 90)
        L.append((f"Un film dure {d} min. Écris cette durée en heures et minutes.", f"{d // 60} h {d % 60} min" if d >= 60 else f"0 h {d} min"))
    elif i == 10:  # géométrie
        c = r.randint(3, 9)
        L.append((f"Calcule le périmètre d'un carré de côté {c} cm.", f"{4 * c} cm"))
        lo, la = r.randint(6, 20), r.randint(3, 5)
        L.append((f"Calcule le périmètre d'un rectangle de {lo} cm sur {la} cm.", f"{2 * (lo + la)} cm"))
        L.append((f"Combien un carré a-t-il de côtés ? un rectangle ? un triangle ?", "4 ; 4 ; 3"))
        if ce2:
            L.append((f"Calcule l'aire d'un rectangle de {lo} cm sur {la} cm.", f"{lo * la} cm²"))
            L.append((f"Un champ carré a {c * 10} m de côté. Calcule son périmètre et son aire.", f"{c * 40} m ; {n((c * 10) ** 2)} m²"))
        else:
            L.append((f"Trace un carré de {c} cm de côté puis un rectangle de {c + 2} cm sur {c - 1 if c > 2 else 2} cm.", "tracés à vérifier à la règle et à l'équerre"))
            L.append((f"Combien d'angles droits a un carré ?", "4"))
    elif i == 11:  # proportionnalité
        o, op, pr = ob(); k = r.randint(2, 6)
        L.append((f"{k} {op} coûtent {f(k * pr)}. Combien coûtent {2 * k} {op} ?", f(2 * k * pr)))
        L.append((f"{k} cahiers coûtent {f(k * 300)}. Quel est le prix d'un cahier ? de {k + 3} cahiers ?", f"{f(300)} ; {f((k + 3) * 300)}"))
        u = r.randint(2, 6) * 100
        L.append((f"Un ouvrier gagne {f(u)} par jour. Combien gagne-t-il en 6 jours ? en 10 jours ?", f"{f(6 * u)} ; {f(10 * u)}"))
        L.append((f"Une moto consomme 2 L pour 60 km. Combien de litres pour 180 km ?", "6 L"))
        L.append((f"3 kg de tomates coûtent {f(3 * 400)}. Combien coûtent 6 kg ?", f(2400)))
    else:  # problèmes
        a, b = r.randint(3, 9) * 100, r.randint(2, 8) * 100; pr = r.randint(3, 9) * 100
        L.append((f"{P()[0]} achète un cahier à {f(a)} et un stylo à {f(b)}, puis donne {f((a + b) // 1000 * 1000 + 1000)}. Combien lui rend-on ?", f((a + b) // 1000 * 1000 + 1000 - a - b)))
        t = r.randint(4, 9) * 6
        L.append((f"Une école a {t} élèves en classe : on forme des groupes de 6. Combien de groupes ?", str(t // 6)))
        x, y = r.randint(120, 480), r.randint(120, 380)
        L.append((f"Un marché compte {x} vendeurs le matin et {y} le soir. Combien de vendeurs dans la journée ?", str(x + y)))
        q = r.randint(3, 8); u = r.randint(2, 9) * 100
        L.append((f"{q} élèves paient chacun {f(u)} de cotisation, puis on dépense {f(u)}. Combien reste-t-il ?", f(q * u - u)))
        L.append((f"Invente une question pour le problème : « Il y a 24 élèves et 6 bancs. » Résous-la.", "ex. : combien d'élèves par banc ? 24 ÷ 6 = 4"))
    return [(q, a) for q, a in L if a != "—" and a != "à calculer"]


CE_TITRES = [
    ("Les nombres", "Je lis, j'écris, je décompose, je compare et je range les nombres ; je continue des suites."),
    ("L'addition", "J'additionne en posant unités sous unités, dizaines sous dizaines ; je n'oublie pas la retenue."),
    ("La soustraction", "Je soustrais en posant l'opération ; avec retenue, je transforme une dizaine en dix unités. Je vérifie par l'addition."),
    ("Les tables de multiplication", "Une table, c'est des paquets égaux : 4 × 6 = 6 + 6 + 6 + 6. Je les apprends par cœur."),
    ("La multiplication", "Je multiplie unités, dizaines, centaines l'une après l'autre. Multiplier par 10, c'est ajouter un zéro."),
    ("Partager : moitié, quart, division", "Partager en parts égales, c'est diviser. Moitié = ÷ 2 ; tiers = ÷ 3 ; quart = ÷ 4. Dividende = diviseur × quotient + reste."),
    ("La monnaie (francs CFA)", "Pour rendre la monnaie, je complète le prix jusqu'à la somme donnée."),
    ("Les longueurs", "1 m = 100 cm = 10 dm. 1 km = 1 000 m. Pour comparer, j'exprime dans la même unité."),
    ("Masses et capacités", "1 kg = 1 000 g ; 1 L = 100 cL. Je compte avec les mêmes unités."),
    ("Heures, jours, semaines et mois", "1 h = 60 min ; 1 semaine = 7 jours ; 1 année = 12 mois. Pour une durée, je passe par l'heure pleine."),
    ("Figures et périmètres", "Le périmètre est la longueur du tour d'une figure. Carré : 4 × côté. Rectangle : 2 × (longueur + largeur). Aire du rectangle : L × l."),
    ("Proportionnalité (prix, quantités)", "Si je connais le prix d'un objet, je multiplie ; si je connais le total, je divise."),
    ("Problèmes", "Je lis l'énoncé, je cherche ce qu'on me demande, je choisis l'opération, je calcule, je vérifie et j'écris une phrase-réponse."),
]


def _ce_plus(niv, i, r):
    ce2 = niv == "CE2"
    L = []
    if i == 0:
        a = r.randint(200, 990) if not ce2 else r.randint(2000, 9900)
        L.append((f"Écris {n(a)} en ajoutant ses unités de chaque ordre.", (f"{n(a // 1000 * 1000)} + {a % 1000 // 100 * 100} + {a % 100 // 10 * 10} + {a % 10}" if ce2 else f"{a // 100 * 100} + {a % 100 // 10 * 10} + {a % 10}")))
        L.append((f"Compare avec < , > ou = : {n(a)} ... {n(a + 10)} ; {n(a)} ... {n(a - 10)}.", "< ; >"))
        L.append((f"Arrondis {n(a)} à la dizaine la plus proche.", n(round(a / 10 + 0.0001) * 10)))
        L.append((f"Écris le plus grand nombre de 3 chiffres que l'on peut former avec 4, 9 et 6.", "964"))
    elif i == 1:
        a, b, c = r.randint(20, 90), r.randint(20, 90), r.randint(20, 90)
        L.append((f"Calcule : {a} + {b} + {c}.", str(a + b + c)))
        L.append((f"Trouve la somme de {n(a * 10)} et de {n(b * 10)}.", n(a * 10 + b * 10)))
        L.append((f"Une classe a {a} élèves ; une autre en a {b} de plus. Combien d'élèves dans la deuxième classe ? dans les deux ?", f"{a + b} ; {a + a + b}"))
        L.append((f"Calcule de tête : 45 + 20 ; 45 + 9 ; 45 + 50.", "65 ; 54 ; 95"))
    elif i == 2:
        a = r.randint(60, 99)
        L.append((f"Calcule de tête : {a} − 10 ; {a} − 9 ; {a} − 20.", f"{a - 10} ; {a - 9} ; {a - 20}"))
        L.append((f"Combien faut-il ajouter à {a} pour aller à 100 ?", str(100 - a)))
        x, y = r.randint(300, 900), r.randint(100, 290)
        L.append((f"Un sac contient {x} g de riz ; on en retire {y} g. Combien reste-t-il ?", f"{x - y} g"))
        L.append((f"La différence entre {x} et {y} est ...", str(x - y)))
    elif i == 3:
        L.append((f"Complète : 7 × ... = 56 ; ... × 4 = 36 ; 9 × ... = 81 ; ... × 5 = 40.", "8 ; 9 ; 9 ; 8"))
        L.append((f"Recopie et complète la table de 3 ou de 6 en sautant de 3 en 3 (de 3 à 30).", "3 ; 6 ; 9 ; 12 ; 15 ; 18 ; 21 ; 24 ; 27 ; 30"))
        a = r.randint(2, 9)
        L.append((f"Calcule : {a} × 6 + {a} ; {a} × 4 − {a}.", f"{a * 7} ; {a * 3}"))
        L.append((f"Trouve le produit de 7 et 8, puis de 9 et 6.", "56 ; 54"))
    elif i == 4:
        a = r.randint(11, 29)
        L.append((f"Calcule : {a} × 2 ; {a} × 3 ; {a} × 4.", f"{a * 2} ; {a * 3} ; {a * 4}"))
        L.append((f"Un cahier de 48 pages. Combien de pages dans 5 cahiers ?", "240 pages"))
        L.append((f"Un bureau pèse 12 kg. Combien pèsent 6 bureaux ?", "72 kg"))
        L.append((f"Une rangée a {a} plants ; il y a 5 rangées. Combien de plants ?", str(a * 5)))
    elif i == 5:
        a = r.randint(4, 9)
        L.append((f"Écris la moitié de {a * 4}, le quart de {a * 4}.", f"{a * 2} ; {a}"))
        L.append((f"On partage {a * 6} F entre 6 enfants. Quelle est la part de chacun ?", f"{a} F"))
        L.append((f"{a * 3} bananes sont réparties en 3 paniers égaux. Combien par panier ?", str(a)))
        L.append((f"Vrai ou faux : 7 × 5 = 35, donc 35 ÷ 5 = 7.", "Vrai"))
    elif i == 6:
        a = r.randint(2, 7) * 100
        L.append((f"Combien de pièces de 100 F pour {f(a)} ? Combien de pièces de 50 F ?", f"{a // 100} pièces ; {a // 50} pièces"))
        L.append((f"Je paie {f(a + 50)} avec 1 000 F. On me rend ...", f(1000 - a - 50)))
        L.append((f"Un billet de 2 000 F vaut combien de billets de 1 000 F ? de pièces de 500 F ?", "2 billets ; 4 pièces"))
        L.append((f"{f(a)} + {f(a)} + {f(a)} = ...", f(3 * a)))
    elif i == 7:
        a = r.randint(2, 9)
        L.append((f"Range du plus court au plus long : {a} m ; {a * 100 + 1} cm ; {a * 10} dm.", f"{a * 100 + 1} cm > {a * 100} cm... " if False else f"{a} m = {a * 10} dm < {a * 100 + 1} cm"))
        L.append((f"Un fil de {a} m est coupé en morceaux de 50 cm. Combien de morceaux ?", str(a * 2)))
        L.append((f"La salle de classe mesure {a + 5} m de long. Combien de pas d'un mètre pour la traverser ?", f"{a + 5} pas"))
        L.append((f"Un élève mesure 1 m 30 cm. Exprime sa taille en cm.", "130 cm"))
    elif i == 8:
        a = r.randint(2, 9)
        L.append((f"Combien de bouteilles de 1 L dans un bidon de {a * 5} L ?", str(a * 5)))
        L.append((f"{a} kg 500 g = ... g.", f"{n(a * 1000 + 500)} g"))
        L.append((f"Une balance indique 2 kg ; on ajoute 500 g. Que marque-t-elle ?", "2 kg 500 g"))
        L.append((f"Un seau contient 10 L. Combien de seaux pour remplir un fût de {a * 10} L ?", str(a)))
    elif i == 9:
        L.append((f"Quelle heure est-il 30 min après 7 h 45 ?", "8 h 15"))
        L.append((f"Combien de jours dans 3 semaines ? dans 4 semaines ?", "21 jours ; 28 jours"))
        L.append((f"Un cours de {r.choice([45, 50, 60])} minutes commence à 8 h : à quelle heure finit-il ?", "voir"))
        L.pop()
        d = r.choice([45, 50, 60]); L.append((f"Un cours de {d} minutes commence à 8 h : à quelle heure finit-il ?", "8 h 45" if d == 45 else "8 h 50" if d == 50 else "9 h"))
        L.append((f"Quel mois vient après mars ? avant juillet ?", "avril ; juin"))
    elif i == 10:
        a, b = r.randint(3, 8), r.randint(2, 5)
        L.append((f"Un enclos rectangulaire mesure {a + 4} m sur {b + 3} m. Quel est le périmètre ?", f"{2 * (a + 4 + b + 3)} m"))
        L.append((f"Un triangle a des côtés de {a} cm, {a + 1} cm et {a + 2} cm. Quel est son périmètre ?", f"{3 * a + 3} cm"))
        L.append((f"Un carré a un périmètre de {a * 4} cm. Quelle est la longueur de son côté ?", f"{a} cm"))
        L.append((f"Combien de petits carreaux d'1 cm² dans un rectangle de {a} cm sur {b + 1} cm ?", f"{a * (b + 1)} carreaux"))
    elif i == 11:
        L.append((f"Un cahier coûte 250 F. Combien coûtent 4 cahiers ? 8 cahiers ?", "1 000 F ; 2 000 F"))
        L.append((f"Un sac de 25 kg coûte 12 500 F. Combien coûte 1 kg ? 50 kg ?", "500 F ; 25 000 F"))
        L.append((f"3 stylos coûtent 300 F. Quel est le prix de 5 stylos ?", "500 F"))
    else:
        a, b = r.randint(120, 480), r.randint(30, 90)
        L.append((f"Un marchand a {a} sachets d'eau ; il en vend {b} le matin et {b + 20} l'après-midi. Combien lui en reste-t-il ?", str(a - b - b - 20)) if a > 2 * b + 20 else (f"Un marchand a {a} sachets d'eau ; il en vend {b}. Combien lui en reste-t-il ?", str(a - b)))
        L.append((f"Une classe de 42 élèves va au stade. 6 élèves par table : combien de tables ?", "7 tables"))
        L.append((f"J'ai 1 500 F. J'achète 3 cahiers à 200 F. Combien me reste-t-il ?", "900 F"))
    return L


def evaluation(niv):
    """Évaluation notée sur 20 (4 questions de 5 points), corrigé et barème calculés."""
    r = random.Random(f"eval-{niv}-2026")
    if niv in ("CE1", "CE2"):
        return evaluation_ce(niv, r)
    cm2 = niv == "CM2"
    a, b = (r.randint(2400, 9800), r.randint(35, 87)) if cm2 else (r.randint(240, 980), r.randint(12, 49))
    c = r.randint(15000, 80000) // 100 * 100; d = r.randint(8000, 40000) // 100 * 100
    pu, k = r.randint(5, 20) * 100, r.randint(4, 9)
    q1 = (f"Opérations. Calcule : {n(a)} × {b} ; {n(c)} + {n(d)} ; {n(c + d)} − {n(d)}.",
          f"{n(a * b)} ; {n(c + d)} ; {n(c)}", "1,5 pt par opération bien posée et exacte, 0,5 pt pour la présentation")
    if cm2:
        pr = r.randint(4, 9) * 10000; tx = r.choice([10, 20, 25])
        q2 = (f"Problème. Une moto coûte {f(pr)}. Pendant la promotion, son prix baisse de {tx} %. Calcule la remise, puis le prix à payer.",
              f"remise {f(pr * tx // 100)} ; prix {f(pr - pr * tx // 100)}", "1 pt la méthode (p % de la somme), 2 pts la remise, 2 pts le prix à payer")
    else:
        q2 = (f"Problème. {k} cahiers coûtent {f(k * pu)}. Quel est le prix de {k + 5} cahiers ? Écris la réponse en phrase.",
              f(pu * (k + 5)), "2 pts le prix d'un cahier (réduction à l'unité), 2 pts le prix final, 1 pt la phrase-réponse")
    h, m = r.randint(7, 9), r.choice([15, 20, 30, 45])
    t = r.randint(2, 4) * 60 + r.choice([20, 35, 50])
    L = r.randint(3, 8) * 10
    q3 = (f"Mesures. 1) Un car part à {h} h {m:02d} et roule {t // 60} h {t % 60} min : à quelle heure arrive-t-il ? 2) Convertis {L} dm en m, {L * 25} cL en L.",
          f"{(h * 60 + m + t) // 60} h {(h * 60 + m + t) % 60:02d} ; {n(L / 10)} m ; {n(L * 25 / 100)} L", "2 pts l'heure d'arrivée, 1,5 pt par conversion exacte")
    lo, la = r.randint(15, 40), r.randint(4, 7) * 2
    if cm2:
        ray = r.choice([7, 14])
        q4 = (f"Géométrie. Un terrain rectangulaire mesure {lo} m sur {la} m : calcule son périmètre et son aire. Un bassin rond a un rayon de {ray} m : calcule son aire (π ≈ 22/7).",
              f"{2 * (lo + la)} m ; {lo * la} m² ; {22 * ray * ray // 7} m²", "1 pt le périmètre, 1,5 pt l'aire du rectangle, 2 pts l'aire du cercle, 0,5 pt les unités")
    else:
        q4 = (f"Géométrie. Un terrain rectangulaire mesure {lo} m sur {la} m : calcule son périmètre et son aire. Un triangle a pour base {lo} m et pour hauteur {la} m : calcule son aire.",
              f"{2 * (lo + la)} m ; {lo * la} m² ; {lo * la // 2} m²", "1,5 pt le périmètre, 1,5 pt l'aire du rectangle, 1,5 pt l'aire du triangle, 0,5 pt les unités")
    return [q1, q2, q3, q4]

def evaluation_ce(niv, r):
    ce2 = niv == "CE2"
    a, b = (r.randint(2400, 4800), r.randint(1200, 3500)) if ce2 else (r.randint(240, 480), r.randint(120, 350))
    c, d = (r.randint(26, 69), r.randint(2, 9))
    q1 = (f"Opérations. Calcule : {n(a)} + {n(b)} ; {n(a)} − {n(b)} ; {c} × {d}.", f"{n(a + b)} ; {n(a - b)} ; {c * d}", "1,5 pt par opération bien posée et exacte, 0,5 pt pour la présentation")
    x = r.randint(21, 89) * 10
    q2 = (f"Monnaie. Un cahier coûte {f(x)}. Je donne un billet de 1 000 F. Combien me rend-on ? Écris une phrase-réponse.", f(1000 - x), "2 pts le calcul, 2 pts le résultat, 1 pt la phrase-réponse")
    k = r.randint(3, 9); t = r.choice([2, 3, 4, 5]) if not ce2 else r.randint(6, 9)
    q3 = (f"Tables et partage. 1) Complète : {t} × {k} = ... ; {t * k} ÷ {t} = ... 2) On partage {k * 4} bonbons entre 4 enfants : combien chacun en reçoit-il ?", f"{t * k} ; {k} ; {k} bonbons", "1 pt par égalité exacte, 3 pts pour le partage (opération, résultat, phrase)")
    lo, la = r.randint(8, 20), r.randint(3, 7)
    q4 = (f"Mesures et figures. Un rectangle mesure {lo} cm sur {la} cm : calcule son périmètre. Convertis {r.randint(2, 9)} m en cm et 3 kg en g.", None, None)
    m = int(q4[0].split("Convertis ")[1].split(" m")[0])
    q4 = (q4[0], f"{2 * (lo + la)} cm ; {m * 100} cm ; 3 000 g", "2 pts le périmètre, 1,5 pt par conversion exacte")
    return [q1, q2, q3, q4]


# chapitres retenus par classe
PLAN = {"CE1": list(range(11)) + [11, 12], "CE2": list(range(13)), "CM1": [0, 1, 2, 3, 4, 6, 7, 8, 9, 12, 13], "CM2": [0, 2, 3, 5, 7, 8, 9, 10, 11, 12, 13]}


def donnees(niv):
    r = random.Random(f"calcul-{niv}-2026")
    ch = []
    for i in PLAN[niv]:
        if niv in ("CE1", "CE2"):
            titre, regle = CE_TITRES[i]
            its = chapitre_ce(niv, i, r)
            ch.append((titre, regle, its))
            continue
        titre, regle = CH_TITRES[i]
        its = chapitre_data(niv, i, r) + chapitre_extra(niv, i, random.Random(f"extra-{niv}-{i}-2026"))
        ch.append((titre, regle, its))
    import calcul_cep as CEP     # v2.9.27 : grands nombres, monnaie, series et sujets d'entrainement au CEP (CM1, CM2)
    return ch + CEP.chapitres(niv)


def pdf(niveau, enseignant, police=None, filigrane=None, pied=None):
    from xml.sax.saxutils import escape as e
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, KeepTogether
    ss = getSampleStyleSheet()
    pl = police or {"normal": "Helvetica", "gras": "Helvetica-Bold", "italique": "Helvetica-Oblique"}
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=17, fontName=pl["gras"])
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName=pl["gras"], textColor=colors.HexColor("#0b4f6c"))
    cr = ParagraphStyle("cr", parent=ss["BodyText"], fontName=pl["normal"], fontSize=10.5, leading=15)
    rg = ParagraphStyle("rg", parent=cr, backColor=colors.HexColor("#eef6fb"), borderPadding=4, leftIndent=4)
    rep = ParagraphStyle("rep", parent=cr, textColor=colors.HexColor("#14532d"), fontName=pl["italique"], leftIndent=14)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title=f"Cahier de calcul {niveau}")
    h = [Paragraph(f"Cahier de calcul - {e(niveau)}", h1), Paragraph("Cahier de l'enseignant (avec corrigés)" if enseignant else "Cahier de l'élève", ParagraphStyle("h3", parent=ss["Heading3"], fontName=pl["gras"])),
         Paragraph("Nom et prénoms : ______________________________   Classe : ________   Date : ____________" if not enseignant else
                   "Exercices originaux, situations d'aujourd'hui (francs CFA, transferts mobiles, forages, lotissements). Corrigés calculés par le programme.", cr), Spacer(1, 6)]
    k = 0
    for j, (titre, regle, items) in enumerate(donnees(niveau), 1):
        bloc = [Paragraph(f"{j}. {e(titre)}", h2), Paragraph("<b>Retiens :</b> " + e(regle), rg), Spacer(1, 4)]
        for q, a in items:
            k += 1
            bloc.append(Paragraph(f"{k}. {e(q)}" + ("" if enseignant else "  ______________________"), cr))
            if enseignant:
                bloc.append(Paragraph("Corrigé : " + e(a), rep))
        h.append(KeepTogether(bloc[:4]))
        h.extend(bloc[4:])
        h.append(Spacer(1, 6))
    h.append(Paragraph("Évaluation (20 points)", h2))
    h.append(Paragraph("Durée : 45 minutes. Chaque question est notée sur 5 points ; soigne la présentation et écris les unités." if not enseignant else "Chaque question est notée sur 5 points. Barème proposé ci-dessous.", cr))
    for j, (q, a, bar) in enumerate(evaluation(niveau), 1):
        h.append(Paragraph(f"{j}. {e(q)} <b>(5 pts)</b>" + ("" if enseignant else "<br/>______________________________________________<br/>______________________________________________"), cr))
        if enseignant:
            h.append(Paragraph("Corrigé : " + e(a), rep))
            h.append(Paragraph("Barème : " + e(bar), rep))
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
