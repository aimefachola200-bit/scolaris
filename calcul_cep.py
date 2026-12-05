# -*- coding: utf-8 -*-
"""v2.9.27 : chapitres de preparation au CEP pour les cahiers de calcul : grands nombres (classes des milliers, des millions et des milliards,
tableau de numeration), monnaie (franc CFA, euro, dollar), series d'exercices et sujets d'entrainement APC (support, tache, 3 items de 3 questions).
Toutes les reponses sont calculees par le programme."""
import random

import epreuves_maths as EM
from epreuves_maths import chiffre, francs, lettres, nb

EURO = EM.EURO
NOMS = EM.NOMS
LIEUX = EM.LIEUX


def tableau_numeration(x):
    """ligne de tableau de numeration pour x (jusqu'aux centaines de milliards)."""
    s = str(int(x)).rjust(12, "0")
    gr = [s[i:i + 3] for i in range(0, 12, 3)]
    noms = ["milliards", "millions", "mille", "unités simples"]
    return " | ".join(f"{nm} : {' '.join(g)}" for nm, g in zip(noms, gr) if int(g) or nm == "unités simples")


REGLE_GN = ("Un grand nombre se lit par classes de trois chiffres, de droite à gauche : classe des unités simples (c d u), classe des mille (c d u), classe des millions (c d u), "
            "classe des milliards (c d u). 1 000 unités = 1 mille ; 1 000 mille = 1 million ; 1 000 millions = 1 milliard. On laisse un espace entre les classes : 3 405 060 078. "
            "Tableau de numération : [milliards : c d u] [millions : c d u] [mille : c d u] [unités simples : c d u]. Exemple : 2 345 067 890 = " + tableau_numeration(2345067890) + ".")
REGLE_MONNAIE = ("Le franc CFA est lié à l'euro par une parité fixe : 1 € = 655,957 F, soit environ 656 F. Pour passer des euros aux francs, on multiplie ; pour passer des francs aux euros, on divise. "
                 "Le dollar américain ($) n'a pas de parité fixe : le taux est donné dans chaque exercice. Euros → francs : montant × 656 ; francs → euros : montant ÷ 656 ; dollars → francs : montant × taux.")


def _gn(niv, r):
    maxd = 9 if niv == "CM2" else 7    # CM2 : jusqu'aux milliards ; CM1 : jusqu'aux millions
    L = []

    def N(d=None):
        d = d or r.randint(7 if niv == "CM2" else 6, maxd)
        return r.randint(10 ** (d - 1), 10 ** d - 1)
    a = N(); L.append((f"Écris en lettres : {nb(a)}.", lettres(a)))
    b = N(); L.append((f"Écris en chiffres : {lettres(b)}.", nb(b)))
    c = N(); L.append((f"Place {nb(c)} dans le tableau de numération (classes des unités simples, des mille, des millions" + (", des milliards" if c >= 10 ** 9 else "") + ").", tableau_numeration(c)))
    d_ = N(); k = r.choice([3, 4, 5, 6])
    ch = chiffre(d_, k); noms = {3: "mille", 4: "dizaines de mille", 5: "centaines de mille", 6: "millions"}
    L.append((f"Dans {nb(d_)}, quel est le chiffre des {noms[k]} ? Quelle est la valeur de ce chiffre ?", f"chiffre {ch} ; valeur {nb(ch * 10 ** k)}"))
    e_ = N(); mil, rest = divmod(e_, 10 ** 6)
    L.append((f"Combien de millions et combien de mille contient {nb(e_)} ?", f"{nb(mil)} millions ; {nb(e_ // 1000)} mille"))
    f_ = N(); s = f"{f_ // 10 ** 9} milliard(s) " if f_ >= 10 ** 9 else ""
    L.append((f"Décompose {nb(f_)} en milliards, millions, mille et unités.", (s + f"{f_ // 10 ** 6 % 1000} millions {f_ // 1000 % 1000} mille {f_ % 1000} unités").strip()))
    g1, g2 = N(maxd), N(maxd - 1)
    L.append((f"Compare avec < ou > : {nb(g1)} … {nb(g2)}.", f"{nb(g1)} {'>' if g1 > g2 else '<'} {nb(g2)}"))
    tab = sorted({N() for _ in range(4)})
    mel = tab[:]; r.shuffle(mel)
    L.append((f"Range du plus petit au plus grand : {' ; '.join(nb(x) for x in mel)}.", " < ".join(nb(x) for x in tab)))
    h = N(); L.append((f"Écris le nombre qui précède et le nombre qui suit {nb(h)}.", f"{nb(h - 1)} et {nb(h + 1)}"))
    i_ = N(); m = round(i_, -6)
    L.append((f"Arrondis {nb(i_)} au million le plus proche.", nb(m)))
    j = r.randint(2, 9) * 10 ** 6; L.append((f"Encadre {nb(j + r.randint(1, 900000))} entre deux millions consécutifs.", "voir le corrigé calculé ci-dessous"))
    L.pop()
    jj = r.randint(2, 800) * 10 ** 6 + r.randint(1, 999999)
    L.append((f"Encadre {nb(jj)} entre deux millions consécutifs.", f"{nb(jj // 10 ** 6 * 10 ** 6)} < {nb(jj)} < {nb((jj // 10 ** 6 + 1) * 10 ** 6)}"))
    L.append(("Complète : 1 milliard = … millions = … mille = … unités.", "1 000 millions = 1 000 000 mille = 1 000 000 000 unités"))
    p1, p2 = N(8), N(8)
    L.append((f"Un pays compte {nb(p1)} habitants et un autre {nb(p2)}. Lequel est le plus peuplé ? Quelle est la différence ?", f"{'le premier' if p1 > p2 else 'le second'} ; {nb(abs(p1 - p2))} habitants"))
    bud = r.randint(2, 9) * 10 ** 9 + r.randint(100, 999) * 10 ** 6
    L.append((f"Le budget d'un État est de {francs(bud)}. Écris ce nombre en chiffres.", nb(bud)))
    q1, q2 = r.randint(100, 900) * 10 ** 6, r.randint(100, 900) * 10 ** 6
    L.append((f"Une société verse {nb(q1)} F à ses actionnaires et {nb(q2)} F à ses employés. Quelle somme totale a-t-elle versée ? Écris-la en lettres.", f"{nb(q1 + q2)} F ; {francs(q1 + q2)}"))
    return L


def _monnaie(niv, r):
    L = []
    e1 = r.choice([5, 10, 20, 50]); L.append((f"Sachant que 1 € = {EURO} F, convertis en francs : 1 € ; {e1} € ; 100 €.", f"{EURO} F ; {nb(e1 * EURO)} F ; {nb(100 * EURO)} F"))
    e2 = r.choice([120, 150, 250, 300]); L.append((f"Un touriste change {e2} € à l'aéroport de Cotonou (1 € = {EURO} F). Combien de francs reçoit-il ?", f"{e2} × {EURO} = {nb(e2 * EURO)} F"))
    e3 = r.choice([25, 40, 75, 90]); L.append((f"Un commerçant dépose {nb(e3 * EURO)} F à la banque et veut des euros (1 € = {EURO} F). Combien d'euros obtient-il ?", f"{nb(e3 * EURO)} ÷ {EURO} = {e3} €"))
    t = r.choice([580, 600, 610, 620]); d1 = r.choice([10, 20, 50, 100])
    L.append((f"Le jour du change, 1 $ = {t} F. Convertis en francs : 1 $ ; {d1} $ ; 250 $.", f"{t} F ; {nb(d1 * t)} F ; {nb(250 * t)} F"))
    d2 = r.choice([5, 8, 12, 15]); L.append((f"Une casquette coûte {d2} $ dans une boutique de New York (1 $ = {t} F). Quel est son prix en francs CFA ?", f"{d2} × {t} = {nb(d2 * t)} F"))
    e4, d3 = r.choice([60, 80, 100]), r.choice([60, 80, 100])
    L.append((f"Quel montant est le plus grand : {e4} € ou {d3} $ ? (1 € = {EURO} F ; 1 $ = {t} F)", f"{e4} € = {nb(e4 * EURO)} F ; {d3} $ = {nb(d3 * t)} F ; " + (f"{e4} € est plus grand" if e4 * EURO > d3 * t else f"{d3} $ est plus grand" if d3 * t > e4 * EURO else "ils sont égaux")))
    L.append(("Complète le tableau de change (1 € = 656 F) : 1 € ; 5 € ; 10 € ; 50 € ; 200 €.", " ; ".join(f"{x} € = {nb(x * EURO)} F" for x in (1, 5, 10, 50, 200))))
    env = r.choice([100, 150, 200, 300]); fr = r.choice([2, 3, 5])
    L.append((f"Un fils vivant en France envoie {env} € à sa mère à Pobè. Les frais de transfert sont de {fr} % du montant. Combien de francs la mère reçoit-elle (1 € = {EURO} F) ?", f"{env} × {EURO} = {nb(env * EURO)} F ; frais {nb(env * EURO * fr // 100)} F ; reçu {nb(env * EURO - env * EURO * fr // 100)} F"))
    p_f = r.choice([32800, 65600, 98400, 131200])
    L.append((f"Un téléphone coûte {nb(p_f)} F. Quel est son prix en euros (1 € = {EURO} F) ?", f"{nb(p_f)} ÷ {EURO} = {p_f // EURO} €"))
    eu = r.choice([2, 3, 4, 5]); L.append((f"Un livre coûte {eu * 4} € en librairie à Paris et {nb(eu * 4 * EURO - 1000)} F à Cotonou (1 € = {EURO} F). Où est-il moins cher ?", f"à Paris : {nb(eu * 4 * EURO)} F ; à Cotonou : {nb(eu * 4 * EURO - 1000)} F ; moins cher à Cotonou"))
    c = r.choice([1.08, 1.10, 1.12]); e5 = r.choice([100, 200, 500])
    L.append((f"Le jour du change, 1 € = {nb(c)} $. Combien de dollars obtient-on avec {e5} € ?", f"{e5} × {nb(c)} = {nb(round(e5 * c, 2))} $"))
    L.append(("Explique en une phrase pourquoi le franc CFA est lié à l'euro par une parité fixe, alors que le taux du dollar change.", "RP : la parité 1 € = 655,957 F est fixée par accord ; le dollar a un taux variable donné chaque jour."))
    return L


def _serie(niv, r, nb_ex=10):
    """exercices de preparation au CEP : numeration, operations, fractions, proportionnalite, pourcentage, mesures, geometrie."""
    cm2 = niv == "CM2"
    G = []

    def g_add():
        a, b = r.randint(10000, 900000) * (10 if cm2 else 1), r.randint(10000, 900000)
        return (f"Pose et effectue : {nb(a)} + {nb(b)} ; {nb(a + b)} − {nb(b)}.", f"{nb(a + b)} ; {nb(a)}")
    G.append(g_add)

    def g_mul():
        a, b = r.randint(120, 980), r.randint(12, 89)
        return (f"Calcule : {nb(a)} × {b} ; {nb(a * b)} ÷ {b}.", f"{nb(a * b)} ; {nb(a)}")
    G.append(g_mul)

    def g_div():
        a, b = r.randint(2000, 9999), r.choice([7, 8, 9, 12, 15, 25])
        return (f"Effectue la division euclidienne de {nb(a)} par {b}.", f"{nb(a)} = {b} × {a // b} + {a % b} (quotient {a // b}, reste {a % b})")
    G.append(g_div)

    def g_dec():
        a, b = r.randint(125, 985) / 10, r.randint(12, 95) / 10
        return (f"Calcule : {nb(a)} + {nb(b)} ; {nb(a)} − {nb(b)} ; {nb(a)} × 10 ; {nb(a)} ÷ 100.", f"{nb(round(a + b, 2))} ; {nb(round(a - b, 2))} ; {nb(round(a * 10, 2))} ; {nb(round(a / 100, 3))}")
    G.append(g_dec)

    def g_frac():
        n_, d_ = r.choice([(2, 5), (3, 4), (3, 5), (1, 4), (2, 3)]); tot = d_ * r.randint(20, 120)
        return (f"Un cultivateur récolte {nb(tot)} kg d'ignames et vend les {n_}/{d_} de sa récolte. Quelle masse vend-il ? Quelle masse lui reste-t-il ?", f"{nb(tot // d_ * n_)} kg ; {nb(tot - tot // d_ * n_)} kg")
    G.append(g_frac)

    def g_pct():
        p, pc = r.choice([15000, 24000, 36000, 48000, 60000, 85000]), r.choice([10, 15, 20, 25, 30])
        return (f"Un pagne coûte {nb(p)} F. Le commerçant accorde une remise de {pc} %. Quel est le montant de la remise ? Quel est le nouveau prix ?", f"{nb(p * pc // 100)} F ; {nb(p - p * pc // 100)} F")
    G.append(g_pct)

    def g_prop():
        k, pu = r.randint(3, 9), r.choice([450, 600, 750, 1250, 1500]); k2 = r.randint(12, 30)
        return (f"{k} kg de riz coûtent {nb(k * pu)} F. Combien coûtent {k2} kg de ce riz ?", f"1 kg = {nb(pu)} F ; {k2} kg = {nb(k2 * pu)} F")
    G.append(g_prop)

    def g_vit():
        v, t = r.choice([40, 60, 75, 80, 90]), r.choice([2, 3, 4, 5])
        return (f"Un taxi-brousse roule à {v} km/h pendant {t} heures. Quelle distance parcourt-il ? À quelle vitesse moyenne ferait-il {v * t} km en {t + 1} h ?", f"{v * t} km ; {nb(v * t / (t + 1))} km/h")
    G.append(g_vit)

    def g_geo():
        L_, l_ = r.randint(12, 60), r.randint(8, 30)
        return (f"Un champ rectangulaire mesure {L_} m de long et {l_} m de large. Calcule son périmètre et son aire. Combien de mètres de grillage faut-il pour l'entourer ?", f"périmètre {2 * (L_ + l_)} m ; aire {nb(L_ * l_)} m² ; grillage {2 * (L_ + l_)} m")
    G.append(g_geo)

    def g_vol():
        a, b, c = r.randint(2, 9), r.randint(2, 6), r.randint(1, 4)
        return (f"Une citerne a la forme d'un pavé droit de {a} m de long, {b} m de large et {c} m de haut. Calcule son volume en m³ puis sa contenance en litres.", f"{a * b * c} m³ ; {nb(a * b * c * 1000)} L")
    G.append(g_vol)

    def g_dur():
        h1, m1, d = r.randint(6, 10), r.choice([15, 30, 45]), r.randint(95, 250)
        fin = h1 * 60 + m1 + d
        return (f"Un car part de Pobè à {h1} h {m1} min. Le voyage dure {d // 60} h {d % 60} min. À quelle heure arrive-t-il ?", f"{fin // 60} h {fin % 60} min")
    G.append(g_dur)

    def g_conv():
        a, b = r.randint(2, 9), r.randint(100, 900)
        return (f"Convertis : {a} km {b} m en mètres ; {a} kg {b} g en grammes ; {a} L {b // 10} cL en centilitres.", f"{nb(a * 1000 + b)} m ; {nb(a * 1000 + b)} g ; {nb(a * 100 + b // 10)} cL")
    G.append(g_conv)

    def g_moy():
        n_ = [r.randint(6, 17) for _ in range(5)]; s = sum(n_)
        return (f"Voici les notes de Koffi en calcul : {' ; '.join(map(str, n_))}. Calcule sa moyenne.", f"{s} ÷ 5 = {nb(s / 5)}")
    G.append(g_moy)

    def g_ech():
        cm, ech = r.randint(3, 15), r.choice([10000, 20000, 50000, 100000])
        return (f"Sur une carte à l'échelle 1/{nb(ech)}, deux villages sont distants de {cm} cm. Quelle est la distance réelle en km ?", f"{nb(cm * ech / 100000)} km")
    G.append(g_ech)

    def g_gn():
        a = r.randint(2, 9) * 10 ** 6 + r.randint(100, 999) * 1000
        return (f"Écris en lettres {nb(a)} puis range dans l'ordre décroissant {nb(a)} ; {nb(a + 100000)} ; {nb(a - 100000)}.", f"{lettres(a)} ; {nb(a + 100000)} > {nb(a)} > {nb(a - 100000)}")
    G.append(g_gn)

    def g_eur():
        e, t = r.choice([30, 50, 80, 120]), r.choice([590, 600, 610])
        return (f"Un étudiant change {e} € (1 € = {EURO} F). Combien de francs reçoit-il ? Même question pour {e} $ avec 1 $ = {t} F.", f"{nb(e * EURO)} F ; {nb(e * t)} F")
    G.append(g_eur)
    r.shuffle(G)
    return [g() for g in G[:nb_ex]]


def sujets(niv, n):
    """n sujets d'entrainement APC (support, tache, 3 items de 3 questions) : liste de (titre, regle, [(question, reponse)])."""
    out = []
    for i in range(1, n + 1):
        per = f"CEP{i}"
        ctx, tache, its = EM.maths(niv, per, 4 + i % 5, variante=i - 1)
        lignes = []
        for it in its:
            if it["titre"] == "Présentation":
                continue
            for q in it["questions"]:
                lignes.append((f"{it['titre'].split(' — ')[0]} ({it['titre'].split(' — ')[1]}) — {q['q']}", q["r"]))
        out.append((f"Sujet d'entraînement au CEP n° {i}", "Situation : " + ctx + " Tâche : " + tache + " Barème : 6 points par item, 2 points de présentation.", lignes))
    return out


def chapitres(niv):
    if niv not in ("CM1", "CM2"):
        return []
    r = random.Random(f"cep-{niv}-2927")
    ch = [("Les grands nombres : classes des milliers, des millions et des milliards", REGLE_GN, _gn(niv, r)),
          ("Monnaie : franc CFA, euro et dollar", REGLE_MONNAIE, _monnaie(niv, r))]
    for i in range(1, (5 if niv == "CM2" else 3)):
        ch.append((f"Préparation au CEP : série n° {i}", "Série mêlant numération, opérations, fractions, proportionnalité, pourcentages, mesures et géométrie. Lis chaque énoncé deux fois, écris l'opération, encadre le résultat avec son unité.",
                   _serie(niv, r, 10)))
    for t, rg, its in sujets(niv, 6 if niv == "CM2" else 3):
        ch.append((t, rg, its))
    return ch
