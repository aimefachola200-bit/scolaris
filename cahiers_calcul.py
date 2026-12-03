# -*- coding: utf-8 -*-
"""Cahier de calcul CM1 / CM2 : même progression que les manuels classiques de calcul (numération, quatre opérations, règle de trois,
fractions, nombres complexes, pourcentages, intérêt, système métrique, géométrie), avec des situations d'aujourd'hui (francs CFA,
marché, transfert d'argent par mobile, citernes, forages, lotissement) et des exercices ORIGINAUX dont les corrigés sont calculés
par le programme : aucun énoncé d'un recueil existant n'est repris. Cahier de l'élève et cahier de l'enseignant en PDF."""
import io
import random
from fractions import Fraction
from math import gcd

NIVEAUX = ["CM1", "CM2"]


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
        L.append((f"Calcule {a} × {b} puis fais la preuve par 9.", f"{a * b} ; reste de {a} = {a % 9}, de {b} = {b % 9}, produit des restes = {(a % 9) * (b % 9)} → reste {(a * b) % 9} ✓"))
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
        L.append((f"Un capital de {f(c)} est placé à {t} % par an pendant {a} an{"s" if a > 1 else ""}. Calcule l'intérêt.", f(c * t * a // 100)))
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
# chapitres retenus par classe
PLAN = {"CM1": [0, 1, 2, 3, 4, 6, 7, 8, 9, 12, 13], "CM2": [0, 2, 3, 5, 7, 8, 9, 10, 11, 12, 13]}


def donnees(niv):
    r = random.Random(f"calcul-{niv}-2026")
    ch = []
    for i in PLAN[niv]:
        titre, regle = CH_TITRES[i]
        ch.append((titre, regle, chapitre_data(niv, i, r)))
    return ch


def pdf(niveau, enseignant):
    from xml.sax.saxutils import escape as e
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, KeepTogether
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=17)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=colors.HexColor("#0b4f6c"))
    cr = ParagraphStyle("cr", parent=ss["BodyText"], fontSize=10.5, leading=15)
    rg = ParagraphStyle("rg", parent=cr, backColor=colors.HexColor("#eef6fb"), borderPadding=4, leftIndent=4)
    rep = ParagraphStyle("rep", parent=cr, textColor=colors.HexColor("#14532d"), fontName="Helvetica-Oblique", leftIndent=14)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title=f"Cahier de calcul {niveau}")
    h = [Paragraph(f"Cahier de calcul - {e(niveau)}", h1), Paragraph("Cahier de l'enseignant (avec corrigés)" if enseignant else "Cahier de l'élève", ss["Heading3"]),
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
    doc.build(h)
    return buf.getvalue()
