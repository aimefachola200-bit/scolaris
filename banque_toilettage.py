# -*- coding: utf-8 -*-
"""v2.9.88 : toilettage de la banque d'epreuves du secondaire (passe apres banque_nettoyage.nettoyer_banque).
 1. supprime ce qui reste des en-tetes et pieds de page : ministere, direction departementale, adresses, noms d'etablissements en tete,
    classe / duree / coefficient / annee, « Page 2 sur 4 », « Tournez la page » ;
 2. range chaque epreuve dans l'ordre pedagogique : situation / contexte / support, puis tache, puis consignes et items ;
 3. corrige la matiere quand la langue du texte ne correspond pas (contenu d'anglais classe en francais, etc.) ;
 4. signale les epreuves trop pauvres apres nettoyage (elles ne sont pas montrees).
Donnees pures (sans Flask) : testable seul."""
import re

# ---------------------------------------------------------------- 1. en-tetes et pieds de page
_ENTETE = [re.compile(p, re.I) for p in (
    r"^\s*(r[ée]publique\s+du\s+b[ée]nin|minist[èe]re\b|mestfp\b|mesrs\b|memp\b|direction\s+(d[ée]partementale|g[ée]n[ée]rale|de\s+l)|ddestfp\b|ddemp\b|inspection\b|circonscription\b)",
    r"^\s*(des\s+enseignements\s+secondaire|enseignements?\s+secondaire|secondaire,?\s+technique|technique\s+et\s+de\s+la\s+formation|et\s+de\s+la\s+formation\s+professionnelle|formation\s+professionnelle\b)",
    r"^\s*(fraternit[ée]\s*[-–]\s*justice|b\.?\s?p\.?\s*\d+|bp\s*:?\s*\d+|t[ée]l\s*[:.]|tel\s*[:.]|e-?mail\b|courriel\b|site\s+web\b|www\.)",
    r"^\s*(rue\b|avenue\b|carr[ée]\b|quartier\b|[a-zéèêï\-]+,\s*\d+\s*[èe]me\s*arr)",
    r"^\s*(coll[èe]ge|lyc[ée]e|ceg|cem|ces|cs|complexe\s+scolaire|c\.e\.g\.?)\b[^\n.;?!]{0,70}$",
    r"^\s*(page\s*)?\d+\s*(/|sur)\s*\d+\s*$",
    r"^\s*[-–—]\s*\d{1,3}\s*[-–—]\s*$",
    r"^\s*tournez\s+(la|svp)\b.*$",
    r"^\s*(coef(ficient)?|dur[ée]e|classe|s[ée]rie|ann[ée]e(\s+scolaire)?|session|niveau|date|nom(\s+et\s+pr[ée]noms?)?|pr[ée]noms?|note|n°\s*de\s*table|matricule)\s*[:\-]\s*[^\n]{0,60}$",
    r"^\s*(\d+\s*(nde|[èe]re|[èe]me|e|le)\b[^\n]{0,40}(coef|dur[ée]e)[^\n]*)$",
    r"^\s*(\d{1,2}\s*(er|e|[èe]me)\s+(trimestre|semestre)|(premier|deuxi[èe]me|troisi[èe]me|1er|2e|3e|2[èe]me)\s+(trimestre|semestre|devoir)|devoir\s+(surveill[ée]|n°?\s*\d|de\s+synth[èe]se)|composition\s+(du|de)\s)[^\n]{0,50}$",
    r"^\s*(fin\s*(du\s+sujet)?|bonne\s+(chance|composition|r[ée]ussite)\s*!*|bon\s+travail\s*!*)\s*[.!]*\s*$",
    r"^\s*(\d{4}\s*[-–/]\s*\d{2,4})\s*$",
)]
_TETE = re.compile(r"^\s*[A-ZÉÈÀÂÊÎÔÛÇ'’\-\.,\s]{14,}$")          # ligne entierement en majuscules, longue : titre administratif


def retirer_entetes(texte):
    lignes = texte.split("\n")
    out = []
    for i, l in enumerate(lignes):
        s = l.strip()
        if not s:
            out.append(l)
            continue
        if any(p.match(l) for p in _ENTETE):
            continue
        # titre administratif tout en majuscules : seulement dans les 12 premieres lignes ou s'il contient un mot d'administration
        if _TETE.match(l) and (i < 12 or re.search(r"MINIST|DIRECTION|DEPARTEMENT|D[ÉE]PARTEMENT|FORMATION|ENSEIGNEMENT|LITTORAL|ATLANTIQUE|BORGOU|ALIBORI|COLLINES|ZOU|MONO|OU[ÉE]M[ÉE]|PLATEAU|DONGA|ATACORA|COUFFO", s)):
            if not re.search(r"SITUATION|CONTEXTE|T[ÂA]CHE|CONSIGNE|EXERCICE|PARTIE|PROBL[ÈE]ME|TEXTE|SUPPORT|[ÉE]PREUVE", s):
                continue
        out.append(l)
    t = "\n".join(out)
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()



# ---------------------------------------------------------------- 1b. coordonnees et noms d'etablissements dans le texte
_CONTACT = re.compile(r"(?i)(e-?mail|courriel|@[\w.-]+\.\w{2,}|\bt[ée]l\.?\s*[:.]?\s*\d|\bcell\.?\s*:|\b\d{2}\s?BP\s?\d|\bBP\s?\d{2,}|\(?00229\)?\s?\d|^\s*DISCIPLINE\b.*TRAVAIL|^\s*UNION\b.*TRAVAIL|^\s*FRATERNIT[ÉE]\b.*TRAVAIL)")
_ETAB = re.compile(r"\b(CEG|CEC|CEM|CES|CPEG|CSP|CEFA|CS|Lyc[ée]e|Coll[èe]ge|Complexe\s+Scolaire|Coll\.)\s+(?!(?:de|du|des|la|le|les|d|l|et|est|a|en|au|aux|agricole|technique|scientifique)\b)([A-ZÉÈ][\wÉÈéèêçô'’\-]*(?:[ \t]+[A-ZÉÈ][\wÉÈéèêçô'’\-]*){0,3}[ \t]?)")
_CORRIGE = re.compile(r"(?i)cl[ée]s?\s+de\s+correction|corrig[ée]\s+(?:type|de\s+l|du\s+devoir)|bar[eè]me\s+de\s+correction|proposition\s+de\s+corrig")


def anonymiser(texte):
    """Retire les lignes de coordonnees (courriel, telephone, BP) et remplace « CEG ZONGO », « Lycee TOFFA » par « CEG », « Lycee »."""
    lignes = [l for l in texte.split("\n") if not _CONTACT.search(l)]
    t = "\n".join(lignes)
    t = _ETAB.sub(lambda m: m.group(1) + (m.group(2)[-1] if m.group(2)[-1:].isspace() else ""), t)
    return t


def est_corrige(texte):
    return bool(_CORRIGE.search(texte[:400]))

# ---------------------------------------------------------------- 2. ordre pedagogique
_H_SUP = re.compile(r"^\s*(?:[IVX]+\s*[-–.)]\s*|\d+\s*[-–.)]\s*)?(situation(?:\s+d['’]\s*[ée]valuation)?|contexte(?:\s+d['’]\s*[ée]valuation)?|support|texte|document\s*\d*|corpus|[ée]nonc[ée])\s*(?:[:.\-–]\s*(.*))?$", re.I)
_H_TACHE = re.compile(r"^\s*(t[âa]ches?)\s*(?:[:.\-–]\s*(.*))?$", re.I)
_H_CONS = re.compile(r"^\s*(consignes?|questions?|travail\s+[àa]\s+faire|items?)\s*(?:[:.\-–]\s*(.*))?$", re.I)
_H_PARTIE = re.compile(r"^\s*(?:(?:partie|exercice|probl[èe]me|activit[ée]|volet)\s*(?:[ivx]+|\d+|[a-d])?\b\s*[:.\-–]?|[IVX]+\s*[-–.)]\s+\S)", re.I)
_ITEM = re.compile(r"^\s*(?:\d{1,2}\s*[-–.)]|[a-e]\s*[-–.)]|c\d\s*[-–.:]|consigne\s*\d)", re.I)


def _type_ligne(l):
    s = l.strip()
    if not s or len(s) > 90:
        return None
    m = _H_SUP.match(s)
    if m and (len(s) < 60) and (m.group(2) is None or len(m.group(2)) < 60):
        return "sup"
    if _H_TACHE.match(s):
        return "tache"
    if _H_CONS.match(s):
        return "cons"
    return None


def reordonner(texte):
    """Dans chaque partie (exercice, situation d'evaluation...), met le support avant la tache, puis les consignes."""
    lignes = texte.split("\n")
    # decoupe en parties
    parties, cur = [], []
    for l in lignes:
        if _H_PARTIE.match(l) and cur and any(x.strip() for x in cur) and len(l.strip()) < 90 and not _ITEM.match(l):
            parties.append(cur)
            cur = []
        cur.append(l)
    parties.append(cur)
    sortie = []
    for p in parties:
        blocs, courant, genre = [], [], "tete"
        for l in p:
            g = _type_ligne(l)
            if g:
                if courant:
                    blocs.append((genre, courant))
                courant, genre = [l], g
            elif genre != "cons" and _ITEM.match(l) and genre != "item":
                if courant:
                    blocs.append((genre, courant))
                courant, genre = [l], "item"
            else:
                courant.append(l)
        if courant:
            blocs.append((genre, courant))
        genres = [g for g, _ in blocs]
        # reordonner seulement si un support suit des consignes/items/tache de la meme partie
        ordre_ok = True
        vu_cons = False
        for g in genres:
            if g in ("cons", "item", "tache"):
                vu_cons = True
            if g == "sup" and vu_cons:
                ordre_ok = False
        if ordre_ok:
            sortie.extend(p)
            continue
        rang = {"tete": 0, "sup": 1, "tache": 2, "cons": 3, "item": 3}
        idx = list(range(len(blocs)))
        idx.sort(key=lambda i: (rang[blocs[i][0]], i))
        for i in idx:
            sortie.extend(blocs[i][1])
    t = "\n".join(sortie)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


# ---------------------------------------------------------------- 3. langue et matiere
_FR = set("le la les des une un est dans pour que qui sur avec par du de et au aux ce cette son sa ses on nous vous il elle sont être ne pas plus ou".split())
_EN = set("the of and to in is that for with as are was this by on be at from or an it which his her their you your they have has not what why how".split())
_DE = set("der die das und ist nicht ein eine mit von zu den dem auf für sich auch als wir sie ich wie wo was hat sind".split())
_ES = set("el la los las de que y en un una es por con para se su del al como más pero sus lo qué cómo dónde".split())


def langue(t):
    w = re.findall(r"[a-zàâçéèêëîïôûùüÿäößñáíóú]+", t.lower())
    if len(w) < 30:
        return "?"
    s = {k: sum(x in S for x in w) / len(w) for k, S in (("fr", _FR), ("en", _EN), ("de", _DE), ("es", _ES))}
    k = max(s, key=s.get)
    return k if s[k] > 0.12 else "?"


_LANGUES = {"Anglais": "en", "Allemand": "de", "Espagnol": "es"}
_SUJETS = [("Mathématiques", re.compile(r"\b(triangle|cercle|fonction|[ée]quation|vecteur|limite|d[ée]riv|probabilit|g[ée]om[ée]tr|calcule|racine|angle|aire)\w*", re.I)),
           ("Physique-Chimie-Technologie", re.compile(r"\b(circuit|r[ée]sistance|[ée]lectrique|tension|intensit|chimique|mol[ée]cule|[ée]nergie|force|mouvement|acide|solution|r[ée]action)\w*", re.I)),
           ("SVT", re.compile(r"\b(cellule|organisme|g[èe]ne|chromosome|photosynth|respiration|digest|nutrition|musc|sang|reproduction|plante|animal)\w*", re.I)),
           ("Histoire-Géographie", re.compile(r"\b(colonisation|empire|guerre|royaume|r[ée]volution|continent|climat|population|relief|[ée]conomie)\w*", re.I)),
           ("Français", re.compile(r"\b(texte|auteur|narrateur|po[èe]me|grammaire|conjugu|dict[ée]e|r[ée]daction|figure de style|commentaire)\w*", re.I))]


def corriger_matiere(e):
    """Renvoie (matiere, ok). ok = False quand la matiere declaree contredit la langue du texte et qu'on ne sait pas corriger."""
    mat = e.get("matiere", "")
    L = langue(e["texte"])
    if L == "?":
        return mat, True
    attendu = _LANGUES.get(mat)
    if attendu:
        if L == attendu:
            return mat, True
        if L == "fr":                      # epreuve de langue ecrite en francais : mal classee ou melange
            nb = {m: len(p.findall(e["texte"])) for m, p in _SUJETS}
            m, n = max(nb.items(), key=lambda x: x[1])
            if n >= 6:
                return m, True
            return mat, False
        for nom, code in _LANGUES.items():
            if L == code:
                return nom, True
        return mat, False
    for nom, code in _LANGUES.items():     # matiere non linguistique mais texte dans une langue etrangere
        if L == code and nom != mat:
            return nom, True
    return mat, True


# ---------------------------------------------------------------- 4. assemblage
def _mots(t):
    return re.findall(r"\w+", t.lower())


def toiletter(ep):
    """Liste d'epreuves nettoyees (banque_nettoyage) -> liste toilettee. Les epreuves inexploitables sont ecartees."""
    import banque_nettoyage as BN
    out = []
    for e in ep:
        n = dict(e)
        if est_corrige(e["texte"]):                              # cle de correction : pas un sujet
            continue
        t = retirer_entetes(anonymiser(e["texte"]))
        if len(_mots(t)) < 0.75 * len(_mots(e["texte"])):      # trop de texte retire : on ne touche pas aux en-tetes de cette epreuve
            t = anonymiser(e["texte"]).strip()
        r = reordonner(t)
        if sorted(_mots(r)) == sorted(_mots(t)):                # le rangement ne doit jamais perdre ni ajouter un mot
            t = r
        try:                                                     # v3.0 : norme APC (supports avant consignes), sans parasites
            import banque_ordre as BO
            t = BO.corriger(t)
        except Exception:  # noqa: BLE001
            pass
        n["texte"] = t
        mat, ok = corriger_matiere(n)
        if not ok:
            continue
        n["matiere"] = mat
        if len(re.findall(r"\w+", t)) < 50:
            continue
        n["items"] = BN.decouper_items(t)
        try:
            import figures_banque as FB
            n["figures"] = FB.figures_pour(n)
        except Exception:  # noqa: BLE001
            n["figures"] = []
        out.append(n)
    ordre = {c: i for i, c in enumerate(BN.CLASSES)}
    out.sort(key=lambda x: (ordre.get(x.get("niveau"), 99), x.get("matiere", ""), x.get("periode", "")))
    for i, x in enumerate(out, 1):
        x["id"] = i
    return out
