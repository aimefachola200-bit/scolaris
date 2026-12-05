# -*- coding: utf-8 -*-
"""Livret de conjugaison CE1 -> CM2 : leçons (règle, tableaux modèles), 5 exercices par leçon et évaluation sur 20. Tout est calculé par le moteur de conjugaison
(conjugaison.py) : aucune réponse n'est saisie à la main. Exercices originaux, situations de la vie courante au Bénin."""
import io
import random

import conjugaison as C

NIVEAUX = ["CE1", "CE2", "CM1", "CM2"]

# sujets : (texte, personne 0-5, genre 'm'/'f'/None, pluriel)
SUJETS = [("Le maître", 2, "m"), ("Awa", 2, "f"), ("Mon frère", 2, "m"), ("La fillette", 2, "f"), ("Koffi", 2, "m"), ("Ma tante", 2, "f"), ("Le cultivateur", 2, "m"),
          ("Les élèves", 5, "m"), ("Les enfants", 5, "m"), ("Les voisines", 5, "f"), ("Les femmes du village", 5, "f"), ("Les pêcheurs", 5, "m"),
          ("Koffi et moi", 3, "m"), ("Awa et moi", 3, "f"), ("Mes sœurs et moi", 3, "f"), ("Ton frère et toi", 4, "m"), ("Toi et Awa", 4, "f")]
PRONS = [("Je", 0), ("Tu", 1), ("Il", 2), ("Elle", 2), ("On", 2), ("Nous", 3), ("Vous", 4), ("Ils", 5), ("Elles", 5)]

TITRES = {
    "présent": "Le présent de l'indicatif", "imparfait": "L'imparfait de l'indicatif", "futur simple": "Le futur simple", "passé composé": "Le passé composé",
    "passé simple": "Le passé simple", "plus-que-parfait": "Le plus-que-parfait", "conditionnel présent": "Le conditionnel présent", "subjonctif présent": "Le subjonctif présent",
    "impératif": "L'impératif présent"}

REGLES = {
    ("présent", 1): "Au présent, les verbes du 1er groupe (infinitif en -er) se terminent par -e, -es, -e, -ons, -ez, -ent. Exemple : je chante, tu chantes, il chante, nous chantons, vous chantez, ils chantent.",
    ("présent", 2): "Au présent, les verbes du 2e groupe (infinitif en -ir, participe présent en -issant) se terminent par -is, -is, -it, -issons, -issez, -issent. Exemple : je finis, nous finissons.",
    ("présent", 3): "Les verbes du 3e groupe ont des terminaisons variées : il faut apprendre leurs formes par cœur. Retiens aussi : à la 3e personne du pluriel, la terminaison est -ent (sauf être : ils sont ; avoir : ils ont ; aller : ils vont ; faire : ils font).",
    ("imparfait", 0): "À l'imparfait, on part du radical de la forme « nous » du présent et on ajoute -ais, -ais, -ait, -ions, -iez, -aient. Exemple : nous chantons → je chantais. L'imparfait exprime une habitude ou une action qui dure dans le passé.",
    ("futur simple", 0): "Au futur simple, on ajoute à l'infinitif (ou au radical du futur) les terminaisons -ai, -as, -a, -ons, -ez, -ont. Exemple : je chanterai. Radicaux irréguliers : être → ser-, avoir → aur-, aller → ir-, faire → fer-, venir → viendr-, voir → verr-, pouvoir → pourr-.",
    ("passé composé", 0): "Le passé composé se forme avec l'auxiliaire avoir ou être au présent + le participe passé du verbe. Exemple : j'ai chanté. Avec être (aller, venir, arriver, partir…), le participe passé s'accorde avec le sujet : elle est allée, ils sont arrivés.",
    ("passé simple", 0): "Le passé simple s'emploie dans les récits écrits. Verbes en -er : -ai, -as, -a, -âmes, -âtes, -èrent. Autres verbes : -is, -is, -it, -îmes, -îtes, -irent ou -us, -us, -ut, -ûmes, -ûtes, -urent. À la 3e personne : il chanta, ils chantèrent ; il finit, ils finirent ; il eut, ils eurent.",
    ("plus-que-parfait", 0): "Le plus-que-parfait se forme avec l'auxiliaire avoir ou être à l'imparfait + le participe passé. Il exprime une action passée antérieure à une autre action passée. Exemple : quand je suis arrivé, il avait déjà fini.",
    ("conditionnel présent", 0): "Le conditionnel présent se forme avec le radical du futur + les terminaisons de l'imparfait : -ais, -ais, -ait, -ions, -iez, -aient. Exemple : je chanterais. Il exprime un souhait, une politesse ou une condition : si j'avais le temps, je viendrais.",
    ("subjonctif présent", 0): "Le subjonctif présent s'emploie après « il faut que », « je veux que », « pour que »… Terminaisons : -e, -es, -e, -ions, -iez, -ent. Exemple : il faut que je chante, que tu finisses. Retiens : que je sois, que j'aie, que j'aille, que je fasse.",
    ("impératif", 0): "L'impératif sert à donner un ordre, un conseil. Il n'a que trois personnes (tu, nous, vous) et s'emploie sans sujet. Aux verbes du 1er groupe, la forme en « tu » perd son -s : chante ! (mais chantons, chantez). Cas particuliers : sois, soyons, soyez ; aie, ayons, ayez ; va.",
}

# leçons : (temps, verbes modèles, titre précis, personnes utilisées ou None, groupe de règle)
LECONS = {
    "CE1": [("présent", ["être", "avoir"], "Le présent : être et avoir", None, 3), ("présent", ["chanter", "parler", "jouer", "regarder"], "Le présent des verbes du 1er groupe", None, 1),
            ("présent", ["aller", "faire"], "Le présent : aller et faire", None, 3), ("présent", ["dire", "venir", "prendre"], "Le présent : dire, venir, prendre", None, 3),
            ("futur simple", ["chanter", "être", "avoir"], "Le futur simple : verbes en -er, être et avoir", None, 0), ("passé composé", ["chanter", "finir", "faire", "prendre"], "Le passé composé avec avoir", None, 0),
            ("imparfait", ["chanter", "être", "avoir"], "L'imparfait : verbes en -er, être et avoir", None, 0), ("présent", ["finir", "choisir", "grandir"], "Le présent des verbes du 2e groupe", None, 2)],
    "CE2": [("présent", ["être", "avoir"], "Le présent : être et avoir", None, 3), ("présent", ["manger", "commencer", "appeler"], "Le présent : manger, commencer, appeler", None, 1),
            ("présent", ["finir", "choisir", "réussir"], "Le présent des verbes du 2e groupe", None, 2), ("présent", ["aller", "faire", "dire", "venir"], "Le présent : aller, faire, dire, venir", None, 3),
            ("présent", ["prendre", "pouvoir", "vouloir", "voir"], "Le présent : prendre, pouvoir, vouloir, voir", None, 3), ("futur simple", ["chanter", "finir", "être", "avoir"], "Le futur simple des verbes réguliers, être et avoir", None, 0),
            ("futur simple", ["aller", "faire", "venir", "voir", "pouvoir"], "Le futur simple des verbes irréguliers", None, 0), ("imparfait", ["manger", "commencer", "finir", "faire"], "L'imparfait", None, 0),
            ("passé composé", ["chanter", "finir", "prendre", "faire"], "Le passé composé avec avoir", None, 0), ("passé composé", ["aller", "venir", "arriver", "partir"], "Le passé composé avec être", None, 0),
            ("impératif", ["chanter", "finir", "faire", "aller"], "L'impératif présent", None, 0)],
    "CM1": [("présent", ["savoir", "mettre", "partir", "lire", "écrire"], "Le présent de verbes du 3e groupe", None, 3), ("présent", ["ouvrir", "courir", "devoir"], "Le présent : ouvrir, courir, devoir", None, 3),
            ("futur simple", ["appeler", "courir", "devoir", "savoir", "mettre"], "Le futur simple : radicaux particuliers", None, 0), ("imparfait", ["écrire", "lire", "voir", "pouvoir", "manger"], "L'imparfait", None, 0),
            ("passé composé", ["écrire", "lire", "ouvrir", "mettre", "courir"], "Le passé composé avec avoir", None, 0), ("passé composé", ["aller", "venir", "arriver", "partir"], "Le passé composé avec être : l'accord du participe", None, 0),
            ("passé simple", ["chanter", "finir", "être", "avoir", "aller"], "Le passé simple : 3e personnes (récit)", (2, 5), 0), ("plus-que-parfait", ["chanter", "finir", "aller"], "Le plus-que-parfait", None, 0),
            ("impératif", ["lire", "écrire", "ouvrir", "être", "avoir"], "L'impératif présent", None, 0)],
    "CM2": [("présent", ["boire", "recevoir", "connaître", "devoir", "ouvrir"], "Le présent de verbes du 3e groupe", None, 3), ("futur simple", ["recevoir", "connaître", "boire", "appeler", "voir"], "Le futur simple : radicaux particuliers", None, 0),
            ("imparfait", ["boire", "recevoir", "connaître", "commencer"], "L'imparfait", None, 0), ("passé composé", ["boire", "recevoir", "connaître", "prendre", "venir"], "Le passé composé", None, 0),
            ("passé simple", ["chanter", "finir", "prendre", "venir", "faire"], "Le passé simple : toutes les personnes", None, 0), ("plus-que-parfait", ["recevoir", "partir", "prendre", "venir"], "Le plus-que-parfait", None, 0),
            ("conditionnel présent", ["chanter", "finir", "être", "avoir", "aller", "faire"], "Le conditionnel présent", None, 0), ("subjonctif présent", ["chanter", "finir", "être", "avoir", "aller", "faire"], "Le subjonctif présent", None, 0),
            ("impératif", ["prendre", "boire", "recevoir", "être", "avoir", "aller"], "L'impératif présent", None, 0)],
}


def AU(temps):
    return ("à l'" + temps) if temps == "imparfait" else ("au " + temps)


def _tab(inf, temps, idx=None):
    if temps == "impératif":
        im = C.imperatif(inf)
        return [("(tu) " + im[0]), ("(nous) " + im[1]), ("(vous) " + im[2])], im
    ids = idx or range(6)
    return [C.ligne(inf, temps, i) for i in ids], [C.forme(inf, temps, i) for i in ids]


def _accorde(inf, temps, p, genre):
    """forme du verbe pour la personne p ; accord du participe avec le genre du sujet pour les verbes conjugués avec être."""
    f = C.forme(inf, temps, p)
    d = C.V[inf]
    if temps in ("passé composé", "plus-que-parfait") and d["aux"] == "être":
        aux = (C.present if temps == "passé composé" else C.imparfait)("être")[p]
        pp = d["pp"] + ("e" if genre == "f" else "") + ("s" if p in (3, 4, 5) and not (genre == "f" and False) else "")
        if genre == "f" and p in (3, 4, 5):
            pp = d["pp"] + "es"
        return aux + " " + pp
    return f


def _phrase(rnd, inf, temps, pers=None, avec_prons=True):
    """(texte avec trou, réponse, phrase complète)."""
    d = C.V[inf]; compl = rnd.choice(d["compl"]) if d["compl"] else ""
    etre = d["aux"] == "être" and temps in ("passé composé", "plus-que-parfait")
    pool = [s for s in SUJETS if (pers is None or s[1] in pers)]
    if avec_prons and not etre:
        pool += [(t, p, None) for t, p in PRONS if pers is None or p in pers]
    if etre:
        pool = [s for s in pool if s[2]]
    t, p, g = rnd.choice(pool)
    f = _accorde(inf, temps, p, g)
    if t == "Je" and f[0].lower() in C.VOY:
        sujet, f_aff = "J'", f
    else:
        sujet, f_aff = t, f
    if compl and compl[0].lower() in "aàeéèhiîou" and False:
        pass
    pr = (sujet + " ") if sujet != "J'" else "J'"
    return f"{pr}({inf}) {compl}.".replace("  ", " "), f_aff, f"{pr}{f_aff} {compl}.".replace("  ", " ")


def _transpose_pairs(rnd, inf, temps_src, temps_dst, n, pers=None):
    out = []
    seen = set()
    tries = 0
    while len(out) < n and tries < 60:
        tries += 1
        r2 = random.Random(rnd.random())
        # même sujet/complément pour les deux temps
        d = C.V[inf]; compl = r2.choice(d["compl"]) if d["compl"] else ""
        etre = d["aux"] == "être" and (temps_src in ("passé composé", "plus-que-parfait") or temps_dst in ("passé composé", "plus-que-parfait"))
        pool = [s for s in SUJETS if (pers is None or s[1] in pers)]
        if not etre:
            pool += [(t, p, None) for t, p in PRONS if pers is None or p in pers]
        else:
            pool = [s for s in pool if s[2]]
        t, p, g = r2.choice(pool)
        a, b = _accorde(inf, temps_src, p, g), _accorde(inf, temps_dst, p, g)
        pre = "J'" if t == "Je" and b[0].lower() in C.VOY else t + " "
        pre_a = "J'" if t == "Je" and a[0].lower() in C.VOY else t + " "
        q = f"{pre_a}{a} {compl}.".replace("  ", " ")
        if q in seen:
            continue
        seen.add(q)
        out.append((q, f"{pre}{b} {compl}.".replace("  ", " ")))
    return out


def _lecon(niv, k, spec):
    temps, verbes, titre, pers, grp = spec
    rnd = random.Random(f"conj-{niv}-{k}-2026")
    imp = temps == "impératif"
    regle = REGLES[(temps, grp if temps == "présent" else 0)]
    if imp:
        regle = REGLES[("impératif", 0)]
    t = "présent" if imp else temps
    tableaux = []
    for inf in verbes[:2] if len(verbes) > 2 else verbes:
        lignes, formes = _tab(inf, temps, pers)
        tableaux.append({"inf": inf, "temps": temps, "lignes": lignes})
    ex = []
    # 1. compléter le tableau
    v1 = verbes[-1] if len(verbes) > 1 else verbes[0]
    if imp:
        lig, form = _tab(v1, "impératif")
        ex.append({"consigne": f"Écris le verbe « {v1} » à l'impératif présent.", "items": [(f"({p}) ……………", f) for p, f in zip(["tu", "nous", "vous"], form)]})
    else:
        ids = list(pers) if pers else list(range(6))
        ex.append({"consigne": f"Complète le tableau : verbe « {v1} » {AU(temps)}.", "items": [(C.PERS[i] + " ……………", C.forme(v1, temps, i)) for i in ids]})
    # 2. conjuguer
    items = []
    seen = set()
    for _ in range(40):
        inf = rnd.choice(verbes)
        if temps == "impératif":
            continue
        q, a, full = _phrase(rnd, inf, temps, pers)
        if q in seen:
            continue
        seen.add(q); items.append((q, a))
        if len(items) == 6:
            break
    if imp:
        items = []
        for inf in verbes[:6]:
            lig, form = _tab(inf, "impératif")
            c = rnd.choice(C.V[inf]["compl"]) if C.V[inf]["compl"] else ""
            p = rnd.choice([0, 1, 2])
            items.append((f"({inf}, {['tu', 'nous', 'vous'][p]}) …………… {c} !", form[p] + " " + c + " !"))
    ex.append({"consigne": "Conjugue le verbe entre parenthèses." if not imp else "Écris l'ordre à l'impératif présent.", "items": items})
    # 3. choix de la bonne forme
    items = []
    for _ in range(40):
        inf = rnd.choice(verbes)
        if imp:
            lig, form = _tab(inf, "impératif"); i = rnd.randrange(3); bonne = form[i]
            autre = [x for x in C.present(inf) if x != bonne]; mauvaise = rnd.choice(autre)
            q = f"({['tu', 'nous', 'vous'][i]}) {inf} : {bonne} / {mauvaise}"
            a = bonne
        else:
            p = rnd.choice(list(pers) if pers else range(6)); bonne = _accorde(inf, temps, p, "m" if C.V[inf]["aux"] == "être" else None)
            autres = [C.forme(inf, temps, j) for j in range(6) if C.forme(inf, temps, j) != C.forme(inf, temps, p)]
            mauvaise = rnd.choice(autres)
            sj = ["Je", "Tu", "Il", "Nous", "Vous", "Ils"][p] if not (C.V[inf]["aux"] == "être" and temps in ("passé composé", "plus-que-parfait")) else ["Il", "Il", "Il", "Ils", "Ils", "Ils"][p]
            if C.V[inf]["aux"] == "être" and temps in ("passé composé", "plus-que-parfait"):
                pp = _accorde(inf, temps, 2 if p < 3 else 5, "m"); bonne = pp
                mauvaise = C.forme(inf, "présent", 2 if p < 3 else 5)
                p = 2 if p < 3 else 5; sj = "Il" if p == 2 else "Ils"
            if sj == "Je" and bonne[0].lower() in C.VOY:
                sj = "J'"
            ordre = [bonne, mauvaise]; rnd.shuffle(ordre)
            q = f"{sj if sj.endswith(chr(39)) else sj + ' '}({ordre[0]} / {ordre[1]})"
            a = bonne
        items.append((q, a))
        if len(items) == 5:
            break
    ex.append({"consigne": "Entoure la bonne forme (écris-la).", "items": items})
    # 4. transposition
    if temps == "présent" and niv in ("CE1", "CE2"):
        dst = "futur simple" if niv == "CE1" else "imparfait"
    elif imp:
        dst = None
    else:
        dst = {"présent": "imparfait", "imparfait": "présent", "futur simple": "présent", "passé composé": "présent", "passé simple": "imparfait", "plus-que-parfait": "passé composé",
               "conditionnel présent": "futur simple", "subjonctif présent": "présent"}[temps]
    if dst:
        inf = rnd.choice(verbes) if len(verbes) < 2 else verbes[0]
        prs = _transpose_pairs(rnd, rnd.choice(verbes), temps, dst, 4, pers) if True else []
        # varier les verbes
        prs = []
        for inf in (verbes * 3)[:4]:
            prs += _transpose_pairs(rnd, inf, temps, dst, 1, pers)
        ex.append({"consigne": f"Réécris chaque phrase {AU(dst)}.", "items": prs[:4]})
    else:
        its = []
        for inf in verbes[:4]:
            c = rnd.choice(C.V[inf]["compl"]) if C.V[inf]["compl"] else ""
            im = C.imperatif(inf)
            its.append((f"Tu {C.present(inf)[1]} {c}. → Ordonne-le à ton ami (tu)", f"{im[0].capitalize()} {c} !"))
        ex.append({"consigne": "Transforme la phrase en ordre.", "items": its})
    # 5. retrouver l'infinitif
    items = []
    if imp:
        for inf in verbes[:5]:
            lig, form = _tab(inf, "impératif"); items.append((form[1] + " …………… (infinitif)", inf))
    else:
        for inf in (verbes * 2)[:5]:
            p = rnd.choice(list(pers) if pers else range(6))
            fa = _accorde(inf, temps, p, "m" if C.V[inf]["aux"] == "être" else None)
            if C.V[inf]["aux"] == "être" and temps in ("passé composé", "plus-que-parfait"):
                fa = _accorde(inf, temps, 2 if p < 3 else 5, "m")
            items.append((f"« {fa} » → infinitif : ……………", inf))
    ex.append({"consigne": "Écris l'infinitif de chaque verbe conjugué.", "items": items})
    return {"titre": titre, "temps": temps, "regle": regle, "tableaux": tableaux, "exercices": ex}


def lecons(niv):
    return [_lecon(niv, k, s) for k, s in enumerate(LECONS[niv])]


def evaluation(niv):
    """4 questions de 5 points : (énoncé, corrigé) calculés par le moteur."""
    rnd = random.Random(f"conj-eval-{niv}-2026")
    spec = LECONS[niv]
    out = []
    temps_list = [s for s in spec if s[0] != "impératif"]
    for q in range(4):
        temps, verbes, titre, pers, grp = rnd.choice(temps_list)
        verbe = rnd.choice(verbes)
        if q == 0:
            ids = list(pers) if pers else [0, 1, 2, 3, 4, 5]
            out.append((f"Conjugue « {verbe} » {AU(temps)} : " + ", ".join(C.PERS[i] for i in ids[:5]) + ".", " ; ".join(C.ligne(verbe, temps, i) for i in ids[:5]), 5))
        elif q == 1:
            lst = []
            for _ in range(5):
                inf = rnd.choice(verbes); qq, a, full = _phrase(rnd, inf, temps, pers)
                lst.append((qq, a))
            out.append(("Conjugue les verbes : " + " ".join(f"({i + 1}) {x[0]}" for i, x in enumerate(lst)), " ; ".join(f"({i + 1}) {x[1]}" for i, x in enumerate(lst)), 5))
        elif q == 2:
            dst = {"présent": "imparfait", "imparfait": "présent", "futur simple": "présent", "passé composé": "présent", "passé simple": "imparfait", "plus-que-parfait": "passé composé",
                   "conditionnel présent": "futur simple", "subjonctif présent": "présent"}[temps]
            prs = []
            for inf in (verbes * 3)[:3]:
                prs += _transpose_pairs(rnd, inf, temps, dst, 1, pers)
            out.append((f"Réécris chaque phrase {AU(dst)} : " + " ".join(f"({i + 1}) {a}" for i, (a, b) in enumerate(prs)), " ".join(f"({i + 1}) {b}" for i, (a, b) in enumerate(prs)), 5))
        else:
            vs = (verbes * 2)[:5]
            out.append(("Écris l'infinitif de chaque forme : " + ", ".join(_accorde(v, temps, rnd.choice(list(pers) if pers else [0, 1, 3, 5]) if C.V[v]["aux"] != "être" else 2, "m") for v in vs) + ".", ", ".join(vs), 5))
    return out


def pdf(niveau, enseignant, police=None, filigrane=None, pied=None):
    from xml.sax.saxutils import escape as e
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    ss = getSampleStyleSheet()
    pl = police or {"normal": "Helvetica", "gras": "Helvetica-Bold", "italique": "Helvetica-Oblique"}
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=17, fontName=pl["gras"])
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName=pl["gras"], textColor=colors.HexColor("#7a1f4a"), spaceBefore=4)
    cr = ParagraphStyle("cr", parent=ss["BodyText"], fontName=pl["normal"], fontSize=10.5, leading=14.5)
    rg = ParagraphStyle("rg", parent=cr, backColor=colors.HexColor("#fbeef5"), borderPadding=4, leftIndent=4)
    rep = ParagraphStyle("rep", parent=cr, textColor=colors.HexColor("#14532d"), fontName=pl["italique"], leftIndent=14)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title=f"Livret de conjugaison {niveau}")
    L = lecons(niveau)
    h = [Paragraph(f"Livret de conjugaison - {e(niveau)}", h1), Paragraph("Livret de l'enseignant (avec corrigés)" if enseignant else "Livret de l'élève", ParagraphStyle("h3", parent=ss["Heading3"], fontName=pl["gras"])),
         Paragraph("Chaque leçon comprend la règle, des tableaux modèles et cinq exercices ; une évaluation sur 20 termine le livret. Les formes verbales sont calculées par le programme." if enseignant else
                   "Nom et prénoms : ______________________________   Classe : ________   Date : ____________", cr), Spacer(1, 6), Paragraph("Sommaire", h2)]
    for i, l in enumerate(L, 1):
        h.append(Paragraph(f"{i}. {e(l['titre'])}", cr))
    h.append(PageBreak())
    h.append(Paragraph("Tableaux de référence : les groupes, les formes personnelles et impersonnelles", h2))
    for t in references(niveau):
        h.append(Paragraph("<b>" + e(t["titre"]) + "</b>", cr)); h.append(Paragraph(e(t["note"]), rg)); h.append(Spacer(1, 3))
        cs = ParagraphStyle("cs", parent=cr, fontSize=8.6, leading=11)
        rows = [[Paragraph("<b>" + e(x) + "</b>", cs) for x in t["entetes"]]] + [[Paragraph(e(x), cs) for x in r] for r in t["lignes"]]
        tb = Table(rows, hAlign="LEFT", repeatRows=1, colWidths=([27 * mm] + [24.5 * mm] * 6) if len(t["entetes"]) == 7 else None)
        tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f2dbe7")), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        h.append(tb); h.append(Spacer(1, 8))
    h.append(PageBreak())
    for i, l in enumerate(L, 1):
        h.append(Paragraph(f"Leçon {i} - {e(l['titre'])}", h2))
        h.append(Paragraph("<b>Je retiens :</b> " + e(l["regle"]), rg)); h.append(Spacer(1, 4))
        cells = []
        for t in l["tableaux"]:
            cells.append([Paragraph(f"<b>{e(t['inf'])}</b> ({e(t['temps'])})", cr)] + [Paragraph(e(x), cr) for x in t["lignes"]])
        if cells:
            n = max(len(c) for c in cells)
            data = [[c[k] if k < len(c) else "" for c in cells] for k in range(n)]
            tb = Table(data, hAlign="LEFT")
            tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f2dbe7")), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            h.append(tb); h.append(Spacer(1, 5))
        for j, x in enumerate(l["exercices"], 1):
            b = [Paragraph(f"<b>Exercice {j}.</b> {e(x['consigne'])}", cr)]
            for k, (q, a) in enumerate(x["items"], 1):
                b.append(Paragraph(f"{k}) {e(q)}" + ("" if enseignant else ""), cr))
                if enseignant:
                    b.append(Paragraph("→ " + e(a), rep))
            h.append(KeepTogether(b)); h.append(Spacer(1, 3))
        h.append(PageBreak())
    ev = evaluation(niveau)
    h.append(Paragraph("Évaluation (20 points)", h2))
    h.append(Paragraph("Durée : 45 minutes. Chaque question est notée sur 5 points." if not enseignant else "Chaque question est notée sur 5 points.", cr))
    for k, (q, a, pts) in enumerate(ev, 1):
        h.append(Paragraph(f"<b>{k}.</b> {e(q)} <i>({pts} pts)</i>", cr))
        if enseignant:
            h.append(Paragraph("Corrigé : " + e(a), rep))
        h.append(Spacer(1, 4))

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


# ------------------------------------------------------------------ v2.9.27 : tableaux de référence (groupes, formes personnelles et impersonnelles)
_VERBES_REF = {"CE1": ["chanter", "manger", "finir", "être", "avoir", "aller", "faire", "prendre"],
               "CE2": ["chanter", "manger", "finir", "choisir", "être", "avoir", "aller", "faire", "prendre", "venir"],
               "CM1": ["chanter", "commencer", "finir", "choisir", "être", "avoir", "aller", "faire", "prendre", "venir", "voir", "pouvoir"],
               "CM2": ["chanter", "commencer", "finir", "choisir", "être", "avoir", "aller", "faire", "prendre", "venir", "voir", "pouvoir", "vouloir", "savoir"]}
_PART_PRES = {"être": "étant", "avoir": "ayant", "savoir": "sachant"}


def part_present(inf):
    """participe présent : radical de « nous » au présent + -ant (exceptions : étant, ayant, sachant)."""
    if inf in _PART_PRES:
        return _PART_PRES[inf]
    nous = C.forme(inf, "présent", 3)
    return nous[:-3] + "ant" if nous.endswith("ons") else nous + "ant"


def gerondif(inf):
    return "en " + part_present(inf)


def references(niv):
    """tableaux de référence : [{titre, note, entetes, lignes}] ; formes calculées par le moteur."""
    vs = [v for v in _VERBES_REF[niv] if v in C.V]
    groupes = {"chanter": "1er groupe", "manger": "1er groupe", "commencer": "1er groupe", "finir": "2e groupe", "choisir": "2e groupe"}
    t1 = {"titre": "Les trois groupes de verbes",
          "note": "Pour trouver le groupe, on regarde l'infinitif. 1er groupe : infinitif en -er (sauf aller). 2e groupe : infinitif en -ir et participe présent en -issant. 3e groupe : tous les autres verbes (aller, venir, prendre, voir, pouvoir, être, avoir…).",
          "entetes": ["Groupe", "Infinitif en…", "Présent : je / nous", "Exemples"],
          "lignes": [["1er groupe", "-er", "je chante / nous chantons", "chanter, manger, commencer, jouer, aimer"],
                     ["2e groupe", "-ir (-issant)", "je finis / nous finissons", "finir, choisir, grandir, réussir, remplir"],
                     ["3e groupe", "-ir, -oir, -re, -oire, aller", "je prends / nous prenons", "aller, venir, prendre, voir, pouvoir, faire, dire"]]}
    t2 = {"titre": "Formes impersonnelles du verbe (sans sujet)",
          "note": "Les formes impersonnelles ne changent pas avec la personne : l'infinitif, le participe présent, le participe passé et le gérondif.",
          "entetes": ["Infinitif", "Groupe", "Participe présent", "Participe passé", "Gérondif"],
          "lignes": [[v, groupes.get(v, "3e groupe"), part_present(v), C.V[v]["pp"], gerondif(v)] for v in vs]}
    t3 = {"titre": "Formes personnelles du verbe (avec un sujet) : présent de l'indicatif",
          "note": "Les formes personnelles changent selon la personne (je, tu, il / elle / on, nous, vous, ils / elles), le temps et le mode.",
          "entetes": ["Verbe", "je", "tu", "il / elle / on", "nous", "vous", "ils / elles"],
          "lignes": [[v] + [C.forme(v, "présent", i) for i in range(6)] for v in vs]}
    tab = [t1, t2, t3]

    def _fe(v, tps, i):
        f = C.forme(v, tps, i)
        if C.V[v]["aux"] == "être" and tps in ("passé composé", "plus-que-parfait") and "(e)" not in f:
            f = f + "(e)" if i == 2 else f[:-1] + "(e)s" if i == 5 and f.endswith("s") else f
        return f
    for tps in (["imparfait", "futur simple"] if niv == "CE1" else ["imparfait", "futur simple", "passé composé", "passé simple"]):
        tab.append({"titre": f"Tableau des verbes : {tps}", "note": "Les formes sont données avec les six personnes.",
                    "entetes": ["Verbe", "je", "tu", "il / elle / on", "nous", "vous", "ils / elles"],
                    "lignes": [[v] + [_fe(v, tps, i) for i in range(6)] for v in vs]})
    return tab
