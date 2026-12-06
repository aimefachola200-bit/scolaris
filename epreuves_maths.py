# -*- coding: utf-8 -*-
"""v2.9.27 : epreuves de mathematiques conformes aux normes APC (modele INFRE / annales du CEP) pour le primaire.

Une epreuve = une situation de depart (support) + une tache + trois items qui relient les notions etudiees :
  Item 1 : numeration et calcul (arithmetique), Item 2 : mesures (longueurs, masses, capacites, temps, monnaie, vitesse, volume), Item 3 : geometrie.
Chaque item compte au moins trois questions a), b), c), une par ligne (6 points par item) ; 2 points de presentation (total 20).
Toutes les reponses sont calculees par le programme."""
import hashlib
import random

EURO = 656      # 1 euro = 655,957 F CFA (parite fixe), arrondie a l'unite dans les sujets
NOMS = ["Koffi", "Awa", "Sika", "Bio", "Rachida", "Tobi", "Akim", "Nafissa", "Codjo", "Ayaba", "Issa", "Mariam"]
LIEUX = ["Pobè", "Kétou", "Dassa", "Parakou", "Lokossa", "Abomey", "Natitingou", "Bohicon", "Savalou", "Kandi"]
LET = "abcd"
TACHE = "Tu es invité(e) à lire attentivement la situation ci-dessus puis à répondre aux trois items (numération et calcul, mesures, géométrie) ; réponds à chaque question sur une ligne."


def _rng(*cle):
    return random.Random(int(hashlib.sha1("|".join(map(str, cle)).encode()).hexdigest()[:12], 16))


def nb(n):
    if isinstance(n, float) and not n.is_integer():
        return f"{n:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{int(n):,}".replace(",", " ")


def lettres(n):
    try:
        import pdfs
        return pdfs.en_lettres(int(n))
    except Exception:    # pragma: no cover
        return nb(n)


def francs(n):
    """montant en toutes lettres : « cinq millions de francs » (de devant millions et milliards ronds)."""
    return lettres(n) + (" de francs" if n % 1_000_000 == 0 and n >= 1_000_000 else " francs")


def classes(n):
    """tableau de numeration : 'classe des milliards : 2 ; classe des millions : 345 ; ...' (classes non nulles)."""
    s = str(int(n))
    s = s.rjust(((len(s) + 2) // 3) * 3, "0")
    noms = ["unités simples", "mille", "millions", "milliards"]
    gr = [s[i:i + 3] for i in range(0, len(s), 3)][::-1]
    return " ; ".join(f"classe des {noms[i]} : {int(g)}" for i, g in enumerate(gr) if i < 4)[::1]


def chiffre(n, rang):
    """chiffre de rang donne (0 = unites, 1 = dizaines, ...)."""
    return int(str(int(n)).rjust(rang + 1, "0")[-(rang + 1)])


def de(lieu):
    return ("d'" if lieu[0] in "AEIOUÉ" else "de ") + lieu


def _rep(total, n=3):
    base = int(total / n * 2) / 2
    out = [base] * n
    out[-1] = round(total - base * (n - 1), 1)
    return out


def _item(i, domaine, qs):
    pts = _rep(6, len(qs))
    return {"titre": f"Item {i} — {domaine}", "questions": [{"q": f"{LET[j]}) {q}", "r": r, "pts": p} for j, ((q, r), p) in enumerate(zip(qs, pts))]}


def _presentation():
    return {"titre": "Présentation", "questions": [{"q": "Présentation de la copie (propreté, lisibilité).", "r": "Copie propre et lisible.", "pts": 2}]}


def _cmp(a, b):
    return ">" if a > b else "<" if a < b else "="


def _maths_base(cours, per, k, variante=None):
    """Retourne (support, tache, items) ; k = rang de la periode dans l'annee (0 a 9) ; variante : scenario (0 = voyage d'etudes, 1 et 2 = autres situations CM1 / CM2)."""
    r = _rng("math27", cours, per)
    n1, n2, lieu = r.choice(NOMS), r.choice(NOMS), r.choice(LIEUX)
    if cours in VARIANTES:
        v = r.randrange(1 + len(VARIANTES[cours])) if variante is None else variante % (1 + len(VARIANTES[cours]))
        if v > 0:
            ctx, it = VARIANTES[cours][v - 1](r, k, lieu)
            return ctx, TACHE, it + [_presentation()]
    if cours == "CI":
        a, b = r.randint(3, 5 + k // 2), r.randint(1, 3 + k // 3)
        ctx = f"{n1} range des bâtonnets avec son camarade {n2}. Il en a {a} ; {n2} lui en donne {b}. Un bâtonnet coûte 5 F."
        it = [_item(1, "Numération et calcul", [(f"Dessine {a} bâtonnets.", f"{a} bâtonnets dessinés"), (f"Combien {n1} a-t-il de bâtonnets en tout ?", f"{a} + {b} = {a + b}"),
                                                 (f"Compare {a} et {b} avec le signe < , > ou =.", f"{a} {_cmp(a, b)} {b}")]),
              _item(2, "Mesures", [("Mesure le trait tracé au tableau avec ta règle graduée.", "longueur exacte en cm"), (f"Combien coûtent 2 bâtonnets ?", "5 + 5 = 10 F"),
                                   ("Quel jour vient après lundi ? Quel jour vient avant mercredi ?", "mardi ; mardi")]),
              _item(3, "Géométrie", [("Colorie le rond en rouge et entoure le carré (figures données).", "rond colorié, carré entouré"), ("Qui est devant toi ? Qui est derrière toi ?", "RP : se repérer devant / derrière"),
                                     ("Trace un trait droit de 5 cm avec ta règle.", "segment de 5 cm tracé")])]
    elif cours == "CP":
        a, b = r.randint(14 + 6 * k, 38 + 6 * k), r.randint(5, 9 + 2 * k)
        prix = r.choice([25, 50, 100])
        ctx = f"Au marché de {lieu}, {n1} vend des oranges. Le matin, elle a {a} oranges. Elle en vend {b}. Une orange coûte {prix} F. Le marché ouvre à 7 h et ferme à 12 h."
        it = [_item(1, "Numération et calcul", [(f"Écris en lettres le nombre {a}.", lettres(a)), (f"Décompose {a} en dizaines et unités.", f"{a // 10} dizaines et {a % 10} unités"),
                                                 (f"Combien d'oranges reste-t-il après la vente ?", f"{a} − {b} = {a - b}")]),
              _item(2, "Mesures", [("Combien coûtent 2 oranges ?", f"{prix} + {prix} = {2 * prix} F"), ("Pendant combien d'heures le marché reste-t-il ouvert ?", "12 − 7 = 5 heures"),
                                   ("Mesure avec ta règle le trait tracé au tableau et écris sa longueur en cm.", "longueur exacte en cm")]),
              _item(3, "Géométrie", [("Trace un segment de 7 cm.", "segment de 7 cm tracé à la règle"), ("Combien de côtés a un triangle ? un carré ?", "3 côtés ; 4 côtés"),
                                     ("Trace un carré de 3 cm de côté.", "carré de 3 cm tracé avec l'équerre")])]
    elif cours == "CE1":
        a = r.randint(120 + 60 * k, 300 + 80 * k)
        b, c, t = r.randint(80, 250), r.randint(60, 200), r.choice([2, 3, 4, 5])
        pu = r.choice([50, 75, 100, 150])
        ctx = (f"Pour la fête de l'école de {lieu}, le directeur reçoit {b} cahiers rouges et {c} cahiers bleus. L'école compte {a} élèves. "
               f"Un cahier coûte {pu} F. Le directeur paie avec un billet de 1 000 F. La fête commence à 9 h et dure 3 heures.")
        pay = pu * 5
        it = [_item(1, "Numération et calcul", [(f"Décompose le nombre {a}.", f"{a // 100} centaines {a // 10 % 10} dizaines {a % 10} unités"), ("Calcule le nombre total de cahiers reçus.", f"{b} + {c} = {b + c}"),
                                                 (f"Range par ordre croissant : {b} ; {c} ; {a}.", " < ".join(map(str, sorted([a, b, c]))))]),
              _item(2, "Mesures", [(f"Calcule le prix de 5 cahiers puis la monnaie rendue sur 1 000 F.", f"5 × {pu} = {pay} F ; 1 000 − {pay} = {1000 - pay} F"),
                                   ("À quelle heure la fête se termine-t-elle ?", "9 h + 3 h = 12 h"), ("Convertis : 2 m en cm ; 3 m 20 cm en cm.", "200 cm ; 320 cm")]),
              _item(3, "Géométrie", [("Trace un carré de 4 cm de côté.", "carré de 4 cm tracé à la règle et à l'équerre"), ("Calcule le périmètre de ce carré.", "4 × 4 = 16 cm"),
                                     ("Combien un rectangle a-t-il d'angles droits ? de côtés ?", "4 angles droits ; 4 côtés")])]
    elif cours == "CE2":
        a = r.randint(2000 + 3000 * k, 6000 + 4000 * k)
        p, q_ = r.randint(12, 35), r.randint(150, 450)
        l, lg = r.randint(8, 20), r.randint(21, 40)
        ctx = (f"La coopérative de {lieu} a récolté {nb(a)} kg de maïs. Elle vend des sacs de {p} kg à {nb(q_ * 10)} F le sac. Son champ rectangulaire mesure {lg} m de long "
               f"sur {l} m de large. Le chargement du camion commence à 8 h 30 et dure 1 h 45 min.")
        sacs, reste = divmod(a, p)
        h, m = 8 * 60 + 30 + 105, 0
        fin = f"{(8 * 60 + 30 + 105) // 60} h {(8 * 60 + 30 + 105) % 60} min"
        it = [_item(1, "Numération et calcul", [(f"Écris en lettres : {nb(a)}.", lettres(a)), (f"Donne la valeur du chiffre des milliers de {nb(a)}.", f"{chiffre(a, 3)} milliers"),
                                                 (f"Combien de sacs pleins peut-on remplir ? Reste-t-il du maïs ?", f"{nb(a)} ÷ {p} = {nb(sacs)} sacs, reste {reste} kg")]),
              _item(2, "Mesures", [("Calcule la somme reçue pour la vente de 12 sacs.", f"12 × {nb(q_ * 10)} = {nb(12 * q_ * 10)} F"), ("Convertis 3 kg 250 g en grammes.", "3 250 g"),
                                   ("À quelle heure le chargement se termine-t-il ?", fin)]),
              _item(3, "Géométrie", [("Calcule le périmètre du champ.", f"({lg} + {l}) × 2 = {(lg + l) * 2} m"), (f"Trace un rectangle de 6 cm sur 3 cm.", "rectangle 6 cm × 3 cm tracé"),
                                     ("Trace les deux diagonales de ce rectangle. Que remarques-tu ?", "elles se coupent en leur milieu et ont la même longueur")])]
    elif cours == "CM1":
        a = r.randint(1_200_000 + 800_000 * k, 3_000_000 + 900_000 * k)
        fn, fd = r.choice([(1, 4), (2, 5), (3, 4), (3, 5), (2, 3)])
        tot = r.choice([1200, 1500, 1800, 2400, 3000])
        L, lb = r.randint(25, 60), r.randint(12, 24)
        euros = r.choice([20, 50, 100, 200])
        ctx = (f"Un groupement de producteurs de {lieu} a vendu sa récolte de riz pour {nb(a)} F. Il possède un champ rectangulaire de {L} m sur {lb} m "
               f"et un stock de {nb(tot)} kg dont les {fn}/{fd} sont destinés à la vente. Un visiteur étranger achète des produits locaux et change {euros} € "
               f"(1 € = {EURO} F). Une citerne contient 2 500 L d'eau.")
        it = [_item(1, "Numération et calcul", [(f"Écris {nb(a)} en lettres puis donne le nombre de millions qu'il contient.", f"{lettres(a)} ; {a // 1_000_000} millions"),
                                                 (f"Arrondis {nb(a)} à la centaine de mille près.", nb(round(a, -5))),
                                                 (f"Calcule la masse destinée à la vente.", f"{nb(tot)} × {fn} ÷ {fd} = {nb(tot * fn // fd)} kg")]),
              _item(2, "Mesures", [("Calcule l'aire du champ en m².", f"{L} × {lb} = {nb(L * lb)} m²"), (f"Combien de francs le visiteur reçoit-il pour {euros} € ?", f"{euros} × {EURO} = {nb(euros * EURO)} F"),
                                   ("Exprime la contenance de la citerne en hectolitres puis en mètres cubes.", "2 500 L = 25 hL = 2,5 m³")]),
              _item(3, "Géométrie", [("Trace un triangle rectangle de 6 cm et 4 cm de côtés de l'angle droit.", "triangle rectangle tracé avec l'équerre"),
                                     ("Mesure son troisième côté puis calcule son périmètre.", "hypoténuse ≈ 7,2 cm ; périmètre ≈ 17,2 cm"),
                                     ("Trace un cercle de 3 cm de rayon et un de ses diamètres.", "cercle de rayon 3 cm, diamètre de 6 cm tracé")])]
    else:   # CM2 : sujets du CEP
        prix = r.choice([45000, 60000, 75000, 90000, 120000])
        pct = r.choice([10, 15, 20, 25])
        d_km, h = r.choice([(120, 2), (150, 3), (180, 3), (200, 4), (90, 2)])
        ech = r.choice([10000, 25000, 50000])
        cm = r.randint(4, 12)
        L, l, hh = r.randint(3, 8), r.randint(2, 5), r.randint(1, 3)
        budget = r.choice([2_450_000, 14_380_500, 125_600_000, 1_250_000_000, 3_075_400_000])
        eu, dol = r.choice([50, 100, 150, 200]), r.choice([100, 200, 300])
        taux_d = r.choice([580, 600, 620])
        rayon = r.choice([5, 7, 10, 14])
        ctx = (f"Pour le voyage d'études des élèves de CM2 {de(lieu)}, l'école loue un car à {nb(prix)} F ; la mairie prend en charge {pct} % du prix. Le budget annuel de la commune est de "
               f"{nb(budget)} F. Le car parcourt {d_km} km en {h} h. Sur la carte à l'échelle 1/{nb(ech)}, l'itinéraire mesure {cm} cm. Un parent change {eu} € et un autre {dol} $ "
               f"(1 € = {EURO} F ; 1 $ = {taux_d} F). À l'arrivée, on remplit une citerne de {L} m sur {l} m sur {hh} m. La place du village est un disque de {rayon} m de rayon (π = 3,14).")
        part = prix * pct // 100
        v = d_km / h
        it = [_item(1, "Numération et calcul", [(f"Écris en lettres le budget de la commune : {nb(budget)} F.", francs(budget)),
                                                 (f"Dans ce nombre, donne le chiffre des dizaines de mille et la classe des millions.", f"dizaines de mille : {chiffre(budget, 4)} ; classe des millions : {budget // 1_000_000 % 1000}"),
                                                 (f"Calcule la part payée par la mairie puis la somme restant à payer par l'école.", f"{nb(prix)} × {pct} ÷ 100 = {nb(part)} F ; {nb(prix)} − {nb(part)} = {nb(prix - part)} F")]),
              _item(2, "Mesures", [("Calcule la vitesse moyenne du car en km/h.", f"{d_km} ÷ {h} = {nb(v if v != int(v) else int(v))} km/h"),
                                   (f"Calcule en francs la somme totale reçue par les deux parents.", f"{eu} × {EURO} = {nb(eu * EURO)} F ; {dol} × {taux_d} = {nb(dol * taux_d)} F ; total {nb(eu * EURO + dol * taux_d)} F"),
                                   ("Calcule le volume de la citerne en m³ puis en litres.", f"{L} × {l} × {hh} = {L * l * hh} m³ = {nb(L * l * hh * 1000)} L")]),
              _item(3, "Géométrie", [("Calcule la distance réelle représentée sur la carte (en km).", f"{cm} × {nb(ech)} = {nb(cm * ech)} cm = {nb(cm * ech / 100000)} km"),
                                     (f"Calcule la longueur de la clôture de la place (périmètre du disque, π = 3,14).", f"2 × 3,14 × {rayon} = {nb(round(2 * 3.14 * rayon, 2))} m"),
                                     ("Construis le symétrique d'un triangle par rapport à une droite.", "figure symétrique correcte (vérification par pliage)")])]
    return ctx, TACHE, it + [_presentation()]


# ------------------------------------------------------------------ autres scenarios (CM1, CM2)
def _cm2_b(r, k, lieu):
    fn, fd = r.choice([(1, 4), (2, 5), (3, 4), (3, 5), (2, 3)])
    sacs, kg = fd * r.randint(200, 900), r.choice([25, 50])
    pu, eu = r.choice([8000, 9500, 12000, 15000]), r.choice([800, 1500, 2400, 3000])
    L, l_, b, hh = r.randint(12, 30), r.randint(8, 16), r.choice([20, 30, 40, 50]), r.choice([12, 16, 24, 30])
    h1, m1, d, dm = r.randint(5, 9), r.choice([0, 15, 30, 45]), r.randint(3, 8), r.choice([0, 20, 40])
    fin = h1 * 60 + m1 + d * 60 + dm
    exp = sacs // fd * fn
    loc = sacs - exp
    ctx = (f"La coopérative {'d' + chr(39) if lieu[0] in 'AEIOUÉ' else 'de '}{lieu} produit du gari. Cette année, elle a produit {nb(sacs)} sacs de {kg} kg. Elle exporte les {fn}/{fd} de sa production et vend le reste "
           f"sur le marché local à {nb(pu)} F le sac. Un client étranger paie une commande de {nb(eu)} € (1 € = {EURO} F). Le hangar est un rectangle de {L} m sur {l_} m ; un terrain d'essai "
           f"triangulaire a pour base {b} m et pour hauteur {hh} m. Le camion de livraison part à {h1} h {m1:02d} min et roule pendant {d} h {dm:02d} min.")
    it = [_item(1, "Numération et calcul", [("Calcule la masse totale produite en kilogrammes puis écris-la en lettres.", f"{nb(sacs)} × {kg} = {nb(sacs * kg)} kg ; {lettres(sacs * kg)} kilogrammes"),
                                             ("Calcule le nombre de sacs exportés et le nombre de sacs vendus sur le marché local.", f"{nb(sacs)} ÷ {fd} × {fn} = {nb(exp)} sacs exportés ; {nb(sacs)} − {nb(exp)} = {nb(loc)} sacs vendus localement"),
                                             ("Calcule la recette de la vente locale puis écris-la en lettres.", f"{nb(loc)} × {nb(pu)} = {nb(loc * pu)} F ; {francs(loc * pu)}")]),
          _item(2, "Mesures", [("À quelle heure le camion arrive-t-il ?", f"{fin // 60} h {fin % 60:02d} min"), (f"Convertis la commande du client étranger en francs CFA.", f"{nb(eu)} × {EURO} = {nb(eu * EURO)} F"),
                               ("Exprime la masse totale produite en tonnes.", f"{nb(sacs * kg)} kg = {nb(sacs * kg / 1000)} t")]),
          _item(3, "Géométrie", [("Calcule l'aire du hangar.", f"{L} × {l_} = {L * l_} m²"), ("Calcule l'aire du terrain triangulaire.", f"{b} × {hh} ÷ 2 = {nb(b * hh / 2)} m²"),
                                 ("Trace un angle droit ABC puis un angle de 60° avec ton rapporteur.", "angle droit tracé à l'équerre ; angle de 60° tracé au rapporteur")])]
    return ctx, it


def _cm2_c(r, k, lieu):
    nc, L, l_ = r.choice([3, 4, 6]), r.choice([8, 9]), r.choice([6, 7])
    devis, pct = r.choice([18_500_000, 24_750_000, 36_000_000, 52_400_000]), r.choice([60, 70, 75, 80])
    vol, cap = r.choice([48, 60, 72, 90]), r.choice([6, 8, 12])
    dol, t = r.choice([500, 800, 1200]), r.choice([580, 600, 620])
    mois, jr = r.choice([4, 5, 6]), r.choice([10, 15, 20])
    etat = devis * pct // 100
    ctx = (f"La commune {'d' + chr(39) if lieu[0] in 'AEIOUÉ' else 'de '}{lieu} fait construire une école de {nc} salles de classe. Chaque salle est un rectangle de {L} m sur {l_} m. Le devis est de {nb(devis)} F ; "
           f"l'État finance {pct} % du devis et la population le reste. Le sable est livré par camions de {cap} m³ ; il en faut {vol} m³. Du matériel acheté à l'étranger coûte {nb(dol)} $ "
           f"(1 $ = {t} F). Les travaux durent {mois} mois et {jr} jours (un mois = 30 jours).")
    camions = -(-vol // cap)
    it = [_item(1, "Numération et calcul", [(f"Écris le devis en lettres : {nb(devis)} F.", francs(devis)), ("Calcule la part financée par l'État puis la part payée par la population.", f"{nb(devis)} × {pct} ÷ 100 = {nb(etat)} F ; {nb(devis)} − {nb(etat)} = {nb(devis - etat)} F"),
                                             ("Calcule le coût moyen d'une salle de classe.", f"{nb(devis)} ÷ {nc} = {nb(devis // nc)} F")]),
          _item(2, "Mesures", [("Combien de camions de sable faut-il au minimum ?", f"{vol} ÷ {cap} = {nb(vol / cap)} → {camions} camions"), ("Calcule en francs CFA le prix du matériel acheté à l'étranger.", f"{nb(dol)} × {t} = {nb(dol * t)} F"),
                               ("Exprime la durée des travaux en jours.", f"{mois} × 30 + {jr} = {mois * 30 + jr} jours")]),
          _item(3, "Géométrie", [("Calcule l'aire d'une salle puis l'aire totale des salles.", f"{L} × {l_} = {L * l_} m² ; {nc} × {L * l_} = {nc * L * l_} m²"), ("Calcule le périmètre d'une salle.", f"2 × ({L} + {l_}) = {2 * (L + l_)} m"),
                                 (f"Une salle est dessinée à l'échelle 1/100. Quelles sont ses dimensions sur le plan ?", f"{L} m = {L * 100} cm sur le terrain ; sur le plan {L} cm sur {l_} cm")])]
    return ctx, it


def _cm1_b(r, k, lieu):
    poules, pu, plateau = r.choice([240, 300, 360, 450]), r.choice([75, 100, 125]), 30
    sac, pcs = r.choice([25, 50]), r.choice([8, 12, 15])
    L, l_ = r.randint(12, 25), r.randint(6, 12)
    eu = r.choice([20, 30, 50])
    oeufs = poules * 20
    pl = oeufs // plateau
    ctx = (f"Madame Fifa élève {poules} poules à {lieu}. Chaque poule pond environ 20 œufs par mois. Les œufs sont vendus par plateaux de {plateau} à {nb(plateau * pu)} F le plateau. "
           f"Le poulailler est un rectangle de {L} m sur {l_} m. Les poules mangent {pcs} sacs d'aliment de {sac} kg par semaine. Un client étranger paie {eu} € (1 € = {EURO} F).")
    it = [_item(1, "Numération et calcul", [("Calcule le nombre d'œufs pondus en un mois.", f"{poules} × 20 = {nb(oeufs)} œufs"), (f"Combien de plateaux de {plateau} œufs peut-elle remplir ?", f"{nb(oeufs)} ÷ {plateau} = {pl} plateaux"),
                                             ("Calcule la recette de la vente de tous les plateaux.", f"{pl} × {nb(plateau * pu)} = {nb(pl * plateau * pu)} F")]),
          _item(2, "Mesures", [("Calcule la masse d'aliment consommée par semaine, en kg puis en tonnes.", f"{pcs} × {sac} = {pcs * sac} kg = {nb(pcs * sac / 1000)} t"), ("Convertis le paiement du client étranger en francs.", f"{eu} × {EURO} = {nb(eu * EURO)} F"),
                               ("Le ramassage commence à 6 h 30 min et dure 1 h 45 min. À quelle heure finit-il ?", "8 h 15 min")]),
          _item(3, "Géométrie", [("Calcule le périmètre du poulailler.", f"2 × ({L} + {l_}) = {2 * (L + l_)} m"), ("Calcule l'aire du poulailler.", f"{L} × {l_} = {L * l_} m²"),
                                 ("Trace un rectangle de 5 cm sur 3 cm puis ses axes de symétrie.", "rectangle tracé ; 2 axes de symétrie (médiatrices des côtés)")])]
    return ctx, it


VARIANTES = {"CM2": [_cm2_b, _cm2_c], "CM1": [_cm1_b]}


def maths(cours, per, k, variante=None):
    """v2.9.38 : pour le CM1 et le CM2, la situation est enrichie d'un paragraphe complémentaire et chaque item compte une question de plus (4 questions, 18 points + 2)."""
    ctx, tache, items = _maths_base(cours, per, k, variante)
    if cours in ("CM1", "CM2"):
        import volume_textes as VT
        r = _rng("long38", cours, per)
        para, extra = VT.maths_long(cours, r, r.choice(LIEUX), r.sample(NOMS, 2))
        ctx = ctx + para
        for it, (q, rep) in zip(items[:3], extra):
            qs = [(x["q"][3:], x["r"]) for x in it["questions"]] + [(q, rep)]
            it["questions"] = _item(0, "", qs)["questions"]
    return ctx, tache, items
