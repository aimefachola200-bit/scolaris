# -*- coding: utf-8 -*-
"""v2.9.33 — Cahiers d'écriture CE1 -> CM2 (suite du cahier CI-CP), sur lignes Seyes.

Une page par séance : consigne, modèle en gris à repasser, puis lignes à remplir. Progression : lettres et liaisons, mots, phrases,
chiffres et dates, proverbes, textes à recopier, écriture rapide et soignée. Cahier de l'élève et cahier de l'enseignant
(consignes de séance, grille d'évaluation de l'écriture). Textes originaux. Le modèle est composé en italique (écriture penchée)."""
import io

NIVEAUX = ["CE1", "CE2", "CM1", "CM2"]
_BASE = {
    "CE1": dict(taille=17, lignes=7, rythme="Écris lentement, lettre après lettre, sans lever le crayon dans un mot."),
    "CE2": dict(taille=15, lignes=8, rythme="Lie les lettres entre elles : un mot s'écrit d'un seul geste."),
    "CM1": dict(taille=14, lignes=9, rythme="Garde la même inclinaison et la même hauteur sur toute la ligne."),
    "CM2": dict(taille=13, lignes=10, rythme="Écris vite sans perdre la lisibilité : c'est l'écriture du collège."),
}
LETTRES = [("a o c d g q", "Les lettres rondes"), ("i u t l e", "Les lettres à pont et à boucle"), ("b h k f", "Les grandes boucles"),
           ("j p y g z", "Les lettres qui descendent"), ("m n r s v w x", "Les ponts et les liaisons"),
           ("A B C D E F G", "Les majuscules (1)"), ("H I J K L M N", "Les majuscules (2)"), ("O P Q R S T U", "Les majuscules (3)"),
           ("V W X Y Z", "Les majuscules (4)")]
MOTS = {
    "CE1": ["le soleil brille", "la maison de Koffi", "un petit chat noir", "mon cahier propre", "l'école de mon village", "le marché du samedi"],
    "CE2": ["la rivière coule doucement", "mon frère cultive le maïs", "les enfants jouent dans la cour", "la maîtresse écrit au tableau", "nous partons au marché"],
    "CM1": ["la récolte du coton commence en novembre", "le directeur salue les élèves", "les pêcheurs rentrent du lac Nokoué", "la pirogue glisse sur l'eau calme"],
    "CM2": ["la coopérative vend le karité aux commerçants de la région", "le conseil de classe félicite les élèves studieux", "les agriculteurs attendent la saison des pluies avec confiance"],
}
PROVERBES = ["Petit à petit, l'oiseau fait son nid.", "Un seul doigt ne peut pas ramasser une graine.", "La patience est la clé de la réussite.",
             "Celui qui travaille aujourd'hui récolte demain.", "L'union fait la force du village.", "Mieux vaut apprendre tard que jamais.",
             "Une bonne écriture est le miroir d'un esprit soigneux.", "Le courage ouvre toutes les portes."]
TEXTES = {
    "CE1": "Le matin, Adjoa se lave et prend son cartable. Elle marche avec ses amies jusqu'à l'école. Elle salue la maîtresse et s'assoit à sa place.",
    "CE2": "Au village, le marché se tient tous les quatre jours. Les femmes arrivent tôt avec leurs paniers pleins de tomates, de piment et de manioc. Les enfants les aident à porter les sacs.",
    "CM1": "Chaque année, à la fin de la saison sèche, les paysans préparent leurs champs. Ils brûlent les herbes, retournent la terre et attendent les premières pluies pour semer le maïs et le haricot.",
    "CM2": "L'école est le lieu où l'on apprend à lire, à écrire et à compter, mais aussi à vivre ensemble. Chaque élève y découvre le plaisir de comprendre, le goût de l'effort et le respect des autres. C'est ainsi que se prépare l'avenir du pays.",
}
GRILLE = [("Lisibilité", "Toutes les lettres sont reconnaissables."), ("Régularité", "Hauteur, largeur et inclinaison constantes."),
          ("Respect des lignes", "Les lettres posent sur la ligne et respectent les interlignes."), ("Liaisons", "Les lettres d'un mot sont liées, sans lever le crayon."),
          ("Soin", "Page propre, marges respectées, pas de ratures."), ("Rythme", "Écrit sans traîner ni se crisper.")]


def seances(niv):
    """Liste de séances : (titre, consigne, [modèles à recopier])."""
    b = _BASE[niv]
    s = [("Je m'installe pour écrire", "Position du corps, de la feuille et du crayon. Trace des traits, des ponts et des vagues.", ["/ / / / / /", "n n n n n n", "~ ~ ~ ~ ~ ~"])]
    for modele, titre in LETTRES:
        s.append((titre, "Repasse le modèle, puis écris les lettres de la ligne en respectant les hauteurs.", [modele, modele.replace(" ", "")]))
    for i, m in enumerate(MOTS[niv]):
        s.append(("Les mots et les groupes de mots (%d)" % (i + 1), b["rythme"], [m]))
    s.append(("Les chiffres et les nombres", "Écris les chiffres de 0 à 9, puis des nombres.", ["0 1 2 3 4 5 6 7 8 9", "125   2 460   18 305"]))
    s.append(("Les jours et les mois", "Écris sans faute les jours de la semaine et les mois.",
              ["lundi mardi mercredi jeudi vendredi samedi dimanche", "janvier février mars avril mai juin juillet août septembre octobre novembre décembre"]))
    for i, p in enumerate(PROVERBES[: 6 if niv in ("CE1", "CE2") else 8]):
        s.append(("Je recopie un proverbe (%d)" % (i + 1), "Recopie le proverbe avec soin, puis relis-le à haute voix.", [p]))
    s.append(("Je recopie un petit texte", "Recopie le texte en allant à la ligne comme le modèle.", [TEXTES[niv]]))
    s.append(("Je m'évalue", "Écris sous dictée ou recopie, puis coche la grille d'évaluation de l'écriture.", [TEXTES[niv].split(".")[0] + "."]))
    return s


def sommaire(niv):
    return [(i + 1, t) for i, (t, _c, _m) in enumerate(seances(niv))]


def _decouper(txt, police, taille, largeur):
    from reportlab.pdfbase.pdfmetrics import stringWidth
    out, ligne = [], ""
    for mot in txt.split():
        t = (ligne + " " + mot).strip()
        if stringWidth(t, police, taille) <= largeur:
            ligne = t
        else:
            out.append(ligne)
            ligne = mot
    return out + ([ligne] if ligne else [])


def police_cursive():
    """Police d'écriture cursive scolaire : static/fonts/cursive.ttf (ou ecriture*.ttf, belle*.ttf, seyes*.ttf) si elle est présente,
    sinon italique de la police du cahier. Retourne (nom_police, est_cursive)."""
    import glob
    import os
    try:
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        dossier = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "fonts")
        for motif in ("cursive*.ttf", "ecriture*.ttf", "belle*.ttf", "seyes*.ttf", "Cursive*.ttf", "Belle*.ttf", "Seyes*.ttf"):
            for chemin in glob.glob(os.path.join(dossier, motif)):
                pdfmetrics.registerFont(TTFont("ECR-CURSIVE", chemin))
                return "ECR-CURSIVE", True
    except Exception:  # noqa: BLE001
        pass
    return None, False


_TAILLE = {"CE1": 30, "CE2": 24, "CM1": 20, "CM2": 17}            # points : hauteur des petites lettres 3,5 à 2,5 mm (cursive)


def pdf(niveau, enseignant, police=None, filigrane=None, pied=None):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from reportlab.pdfgen import canvas
    pl = police or {"normal": "Helvetica", "gras": "Helvetica-Bold", "italique": "Helvetica-Oblique"}
    cur, vraie = police_cursive()
    fm = cur or pl["italique"]
    W, H = A4
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle("Cahier d'écriture %s" % niveau)
    g = 8 * mm                                              # grande ligne Seyes : 8 mm ; trois interlignes de 2 mm au-dessus
    gauche, droite = 20 * mm, W - 14 * mm
    taille0 = _TAILLE[niveau] * (1 if vraie else 0.82)

    def entete(titre, n, sous):
        c.setFont(pl["gras"], 15)
        c.setFillColorRGB(0.12, 0.37, 0.23)
        c.drawString(gauche, H - 18 * mm, "Mon cahier d'écriture — %s" % niveau)
        c.setFont(pl["normal"], 9)
        c.setFillColorRGB(0.35, 0.35, 0.35)
        c.drawRightString(droite, H - 18 * mm, "Séance %d" % n)
        c.setFont(pl["gras"], 12)
        c.setFillColorRGB(0, 0, 0)
        c.drawString(gauche, H - 27 * mm, titre)
        c.setFont(pl["italique"], 9.5)
        c.setFillColorRGB(0.25, 0.25, 0.25)
        for i, l in enumerate(_decouper(sous, pl["italique"], 9.5, droite - gauche)):
            c.drawString(gauche, H - (33 + 4.5 * i) * mm, l)

    def reglure(y_haut, nb):
        """nb lignes d'écriture : chaque ligne = trait foncé en bas (la ligne d'écriture) + 3 interlignes clairs au-dessus (2 mm)."""
        for i in range(nb):
            base = y_haut - (i + 1) * g
            for k in (1, 2, 3):
                c.setStrokeColorRGB(0.8, 0.86, 0.97)
                c.setLineWidth(0.3)
                c.line(gauche, base + k * g / 4, droite, base + k * g / 4)
            c.setStrokeColorRGB(0.45, 0.58, 0.85)
            c.setLineWidth(0.8)
            c.line(gauche, base, droite, base)
        bas = y_haut - nb * g
        c.setStrokeColorRGB(0.85, 0.35, 0.35)
        c.setLineWidth(0.6)
        c.line(gauche + 14 * mm, y_haut, gauche + 14 * mm, bas)

    def modele(texte, base, taille, pointille):
        x = gauche + 16 * mm
        if pointille:                                       # contour en pointillés gris : le modèle à repasser
            c.saveState()
            c.setStrokeColorRGB(0.45, 0.5, 0.75)
            c.setLineWidth(0.45)
            c.setDash(0.6, 1.5)
            t = c.beginText(x, base)
            t.setFont(fm, taille)
            t.setTextRenderMode(1)
            t.textOut(texte)
            c.drawText(t)
            c.restoreState()
        else:
            c.setFillColorRGB(0.04, 0.16, 0.42)
            c.setFont(fm, taille)
            c.drawString(x, base, texte)

    for n, (titre, consigne, modeles) in enumerate(seances(niveau), 1):
        entete(titre, n, consigne)
        y = H - 46 * mm
        nb = int((y - 24 * mm) // g)
        reglure(y, nb)
        rang = 0                                            # numéro de la ligne d'écriture (0 = première sous l'en-tête)
        largeur = droite - gauche - 18 * mm
        for m in modeles:
            taille = taille0
            while stringWidth(m, fm, taille) > largeur and taille > 9:
                taille -= 0.5
            lignes = _decouper(m, fm, taille, largeur) if stringWidth(m, fm, taille) > largeur else [m]
            for ligne in lignes:
                if rang + 3 >= nb:
                    break
                base = y - (rang + 1) * g
                modele(ligne, base, taille, False)           # ligne 1 : le modèle, en couleur
                w = stringWidth(ligne + "   ", fm, taille)
                x2, k = 0, 0
                base2 = base - g
                modele(ligne, base2, taille, True)           # ligne 2 : le modèle en pointillés à repasser
                x2 = w
                while x2 + stringWidth(ligne, fm, taille) <= largeur and w < largeur / 2:
                    c.saveState()
                    c.setStrokeColorRGB(0.45, 0.5, 0.75)
                    c.setLineWidth(0.45)
                    c.setDash(0.6, 1.5)
                    t = c.beginText(gauche + 16 * mm + x2, base2)
                    t.setFont(fm, taille)
                    t.setTextRenderMode(1)
                    t.textOut(ligne)
                    c.drawText(t)
                    c.restoreState()
                    x2 += w
                rang += 3                                    # modèle, pointillés, ligne libre
        if enseignant:
            c.setFillColorRGB(0.08, 0.33, 0.18)
            c.setFont(pl["italique"], 9)
            c.drawString(gauche, 20 * mm, "Enseignant : modèle au tableau, tracé dans l'air puis sur l'ardoise ; passer dans les rangs ; faire relire.")
        c.setFillColorRGB(0.45, 0.45, 0.45)
        c.setFont(pl["normal"], 9)
        c.drawString(gauche, 14 * mm, "Je colorie l'étoile quand j'ai bien travaillé :  ☆")
        c.drawRightString(droite, 14 * mm, "Nom : ____________________")
        c.showPage()
    c.setFont(pl["gras"], 15)
    c.setFillColorRGB(0.12, 0.37, 0.23)
    c.drawString(gauche, H - 22 * mm, "Grille d'évaluation de l'écriture — %s" % niveau)
    c.setFillColorRGB(0, 0, 0)
    y = H - 36 * mm
    c.setFont(pl["normal"], 10.5)
    for crit, desc in GRILLE:
        c.rect(gauche, y - 1 * mm, 4 * mm, 4 * mm)
        c.drawString(gauche + 7 * mm, y, crit + " : " + desc)
        y -= 10 * mm
    c.setFont(pl["italique"], 10)
    c.drawString(gauche, y - 4 * mm, "Barème conseillé : 6 critères × 1 point = 6 points ; ramener sur 20 pour la rubrique écriture.")
    if enseignant:
        c.drawString(gauche, y - 12 * mm, "Conseil : évaluer sur un texte copié et sur une dictée, à deux moments de l'année.")
    c.showPage()
    c.save()
    return buf.getvalue()
