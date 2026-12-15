# -*- coding: utf-8 -*-
"""v2.9.48 : nettoyage de la banque d'epreuves du secondaire (static/banque_secondaire.json).
 - supprime les noms d'etablissements, adresses, telephones, devises de l'etablissement, annees scolaires ;
 - scinde les documents qui regroupent plusieurs matieres ou plusieurs classes (un document = une epreuve) ;
 - normalise la classe, la matiere et la periode (trimestre ou semestre) ;
 - range les epreuves par classe puis matiere puis periode.
Donnees pures (sans Flask) : testable seul."""
import re

CLASSES = ["6e", "5e", "4e", "3e", "2nde", "1ère", "Tle", "BEPC", "BAC", "Classe à préciser"]

_MAT = [
    ("philosophie", "Philosophie", re.compile(r"philosophi", re.I)),
    ("hg", "Histoire-Géographie", re.compile(r"histoire|g[ée]ographie|\bH\s*-\s*G\b", re.I)),
    ("maths", "Mathématiques", re.compile(r"math[ée]matiques|\bmaths?\b", re.I)),
    ("francais", "Français", re.compile(r"fran[cç]ais", re.I)),
    ("anglais", "Anglais", re.compile(r"anglais|english", re.I)),
    ("allemand", "Allemand", re.compile(r"allemand|deutsch", re.I)),
    ("espagnol", "Espagnol", re.compile(r"espagnol|espa[ñn]ol", re.I)),
    ("svt", "SVT", re.compile(r"\bSVT\b|sciences de la vie", re.I)),
    ("pct", "Physique-Chimie-Technologie", re.compile(r"physique|chimie|\bPCT\b", re.I)),
]
_CL = [
    ("6e", re.compile(r"\b6\s*(?:[èeé]me|e|eme|ème)\b|sixi[èe]me", re.I)),
    ("5e", re.compile(r"\b5\s*(?:[èeé]me|e|eme|ème)\b|cinqui[èe]me", re.I)),
    ("4e", re.compile(r"\b4\s*(?:[èeé]me|e|eme|ème)s?\b|quatri[èe]me", re.I)),
    ("3e", re.compile(r"\b3\s*(?:[èeé]me|e|eme|ème)\b|troisi[èe]me", re.I)),
    ("2nde", re.compile(r"\b2\s*(?:nde|nd|de)\b|seconde", re.I)),
    ("1ère", re.compile(r"\b1\s*(?:[èe]re|ere|ère)\b|premi[èe]re", re.I)),
    ("Tle", re.compile(r"\bT\s*(?:le|LE)\b|terminale", re.I)),
]
_MARQUEUR = re.compile(r"^\s*(FACH\s*:|[EÉ]PREUVE\s*(?:DE|D['’]|:)|[EÉ]preuve\s*:|S[ée]rie\s*:|SERIE\s*:)", re.I)

# lignes qui identifient l'etablissement (a supprimer en entier)
_LIGNE_ETAB = re.compile(
    r"(\b(?:CEG|CES|CEC|CS|COMPLEXE|INSTITUT|LYC[EÉ]E|LTA|LT|ESCAM)\b[^a-zà-ÿ]{0,4}(?:[A-ZÉ“\"‘'’\d]|$)"
    r"|coll[eè]ge\s+(?:d['’]\s*enseignement|catholique|protestant|priv|saint|sainte|notre|les|la)\b"
    r"|enseignement\s+g[ée]n[ée]ral\b.*\b[A-Z]{3,}"
    r"|^\s*(?:COLL[EÈ]GE|LYC[EÉ]E)\b"
    r"|(?<![A-Za-z])\d{0,2}\s?B\.?\s?P\s?[:.]?\s*\d{2,}|\bT[ée]l\.?\s*[:.]?\s*[+\d(]|\bTEL\.?\s*\d|\+229|\bBP\s*\d+"
    r"|ann[ée]e\s+scolaire\s*:?|schuljahr|\bDDESTFP\b|\bDDEMP\b|\bDDEST\b|quartier\s*:|«\s*si quelqu.un ne veut pas travailler|2\s*Thessaloniciens"
    r"|\bDirection\s+d[ée]partementale\b|inspection\s+g[ée]n[ée]rale|r[ée]publique\s+du\s+b[ée]nin|minist[èe]re\s+des\s+enseignements)",
    re.I)
_MOT_ETAB = re.compile(
    r"\b(CEG|CES|CEC|CS|COLL[EÈ]GE CATHOLIQUE|Coll[eè]ge Catholique)\s+(?:“|\"|‘|'|’|«)*\s*(?:[A-ZÉ][A-Za-zÉéèêëïôûçÀ-ÿ\-’']+(?:[ /\-][A-ZÉ0-9][A-Za-zÉéèêëïôûçÀ-ÿ\-’'0-9]*){0,3})(?:\s*[”\"’'»]+)?")
_ANNEE = re.compile(r"\b20\d\d\s*[-–/]\s*(?:20)?\d\d\b")


def _generique(m):
    mot = m.group(1).upper()
    return {"CS": "CS"}.get(mot, "CEG") if not mot.startswith("COLL") else "collège"


def nettoyer_texte(t):
    """Supprime les lignes d'identification de l'etablissement et neutralise les noms cites dans le sujet."""
    sortie = []
    for ligne in t.split("\n"):
        s = ligne.strip()
        if s and ((_LIGNE_ETAB.search(s) and len(s) <= 140) or re.match(r"^[\"“«]?\s*les\s+hibiscus\b", s, re.I)):
            continue
        ligne = _MOT_ETAB.sub(_generique, ligne)
        ligne = re.sub(r"\bat\s+[A-Z][\w’']+\s+((?:secondary|high)\s+school)", r"at a \1", ligne)
        sortie.append(ligne)
    t2 = "\n".join(sortie)
    t2 = re.sub(r"\n{3,}", "\n\n", t2)
    return t2.strip()


def _detecte_mat(s):
    for code, nom, r in _MAT:
        if r.search(s):
            return nom
    return ""


def _detecte_classe(s):
    for nom, r in _CL:
        if r.search(s):
            return nom
    return ""


def segmenter(texte, mat0="", cl0=""):
    """Coupe un document en epreuves quand un entete annonce une autre (matiere, classe). Renvoie [(matiere, classe, texte)]."""
    lignes = texte.split("\n")
    marques = []
    for i, l in enumerate(lignes):
        if _MARQUEUR.search(l):
            bloc_suiv = " ".join(lignes[i:i + 4])
            bloc_prec = " ".join(lignes[max(0, i - 2):i + 1])
            m = _detecte_mat(" ".join(lignes[i:i + 3]))
            c = _detecte_classe(bloc_suiv) or _detecte_classe(bloc_prec)
            if m or c:
                marques.append((i, m, c))
    for i, l in enumerate(lignes):
        for nom_l, rl in _LECTURE_LANGUE:
            if rl.search(l) and i >= 8:
                marques.append((max(0, i - 1), nom_l, ""))
    marques.sort(key=lambda x: x[0])
    coupures = []
    cur = (mat0 or None, cl0 or None)
    for i, m, c in marques:
        nm, nc = m or cur[0], c or cur[1]
        if cur != (None, None) and (nm, nc) != cur and i >= 8 and (m or c) and not (nm == cur[0] and not c):
            coupures.append((i, nm, nc))
        cur = (nm, nc)
        if not coupures and cur[0] is None:
            cur = (nm, nc)
    if not coupures:
        return [("", "", texte)]
    morceaux, debut = [], 0
    labels = [("", "")] + [(m, c) for _, m, c in coupures]
    bornes = [i for i, _, _ in coupures] + [len(lignes)]
    for k, fin in enumerate(bornes):
        seg = "\n".join(lignes[debut:fin]).strip()
        if len(seg.split()) >= 60:
            morceaux.append((labels[k][0], labels[k][1], seg))
        debut = fin
    return morceaux or [("", "", texte)]


_MOTS = {
    "Physique-Chimie-Technologie": r"[ée]lectris|circuit|courant|tension|r[ée]sistance|\bmasse\b|\bforce\b|chimique|r[ée]action|atome|\bacide|\bion|m[ée]lange|solution|[ée]nergie|lumi[èe]re|ampoule|dilatation|poids|temp[ée]rature",
    "SVT": r"cellule|organisme|digestion|respiration|reproduction|[ée]cosyst[èe]me|plante|chromosome|nutriment|photosynth|microbe|vaccin|organe|tissu|ADN|g[èe]ne",
    "Mathématiques": r"triangle|cercle|[ée]quation|fraction|p[ée]rim[èe]tre|\bangle|calcul|fonction|\bsuite|d[ée]riv[ée]e|probabilit|\bdroite|vecteur|nombres? ",
    "Histoire-Géographie": r"royaume|colonisation|climat|relief|population|guerre|ind[ée]pendance|\bcarte\b|empire|traite|esclav|fleuve|agricultur",
    "Français": r"\btexte\b|auteur|conjugu|grammaire|dissertation|po[èe]me|narrateur|adjectif|\bverbe|figure de style|contraction|phrase|nom commun|compl[ée]ment",
}
_LECTURE_LANGUE = [("Allemand", re.compile(r"^\s*(?:I+\s*[-–.]\s*)?(?:LESEVERSTEHEN|Leseverstehen)\b")), ("Espagnol", re.compile(r"^\s*(?:I+\s*[-–.]\s*)?(?:COMPRENSI[OÓ]N|Comprensi[oó]n)\s+(?:LECTORA|lectora|ESCRITA)")) ]


def matiere_dominante(texte, etiquette):
    """Matiere reelle d'apres le contenu quand l'etiquette est manifestement fausse (ex. sujet de physique classe en francais)."""
    if etiquette not in _MOTS:
        return etiquette
    score = {m: len(re.findall(r, texte, re.I)) for m, r in _MOTS.items()}
    haut = max(score, key=score.get)
    if haut != etiquette and score[haut] >= 8 and score[haut] >= 2.5 * max(1, score[etiquette]):
        return haut
    return etiquette


def periode(texte, deja=""):
    t = texte[:1500].lower()
    if re.search(r"1(?:er|re|ʳᵉ)?\s*trimestre|premier\s+trimestre|trimestre\s*1\b|1ᵉʳ trimestre", t):
        return "1er trimestre"
    if re.search(r"2(?:e|ème|nd|ᵉ)?\s*trimestre|deuxi[èe]me\s+trimestre|second\s+trimestre", t):
        return "2e trimestre"
    if re.search(r"3(?:e|ème|ᵉ)?\s*trimestre|troisi[èe]me\s+trimestre", t):
        return "3e trimestre"
    if re.search(r"1(?:er|re|ʳᵉ)?\s*semestre|premier\s+semestre", t):
        return "1er semestre"
    if re.search(r"2(?:e|ème|nd|ᵉ)?\s*semestre|deuxi[èe]me\s+semestre|second\s+semestre", t):
        return "2e semestre"
    d = (deja or "").lower()
    for k, v in (("1er trimestre", "1er trimestre"), ("1ᵉʳ trimestre", "1er trimestre"), ("2nd semestre", "2e semestre"), ("2ᵉ semestre", "2e semestre"), ("1er semestre", "1er semestre")):
        if k in d:
            return v
    return "Période non précisée"


def decouper_items(texte):
    """Reconstitue les parties d'une epreuve (situation, taches, parties, sujets) a partir de son texte."""
    motif = re.compile(r"^\s*(SITUATION D.[EÉ]VALUATION|Situation d.[ée]valuation|T[âa]che\s*\d*\s*:|Partie\s*\d|PARTIE\s*\d|SUJET\s*\d|Sujet\s*\d|(?:I{1,3}V?|IV|V)\s*[-–.]\s+\S|Consigne|Comp[ée]tence)")
    items, titre, buf = [], "Épreuve", []
    for l in texte.split("\n"):
        if motif.match(l):
            if "".join(buf).strip():
                items.append({"titre": titre, "texte": "\n".join(buf).strip()})
            titre, buf = l.strip()[:80], []
        else:
            buf.append(l)
    if "".join(buf).strip():
        items.append({"titre": titre, "texte": "\n".join(buf).strip()})
    return items or [{"titre": "Épreuve", "texte": texte}]


_PRIMAIRE = re.compile(r"^\s*[EÉ]PREUVE\s+DE\s*:\s*(LECTURE|EXPRESSION\s+[EÉ]CRITE|[EÉ]DUCATION\s+(SOCIALE|SCIENTIFIQUE)|DICT[EÉ]E)", re.I | re.M)


def est_primaire(texte):
    """Document du primaire (CEP) range par erreur dans la banque du secondaire."""
    return len(_PRIMAIRE.findall(texte)) >= 2


def classe_annoncee(texte):
    """Classe lue dans une ligne d'entete (KLASSE :, Classe :, Niveau :) des premieres lignes."""
    for l in texte.split("\n")[:25]:
        if re.search(r"(?i)\b(KLASSE|CLASSE|NIVEAU)\b\s*:", l):
            c = _detecte_classe(l)
            if c:
                return c
    return ""


# ---- v2.9.51 : reparation des epreuves melangees ou incompletes (ex. Francais 4e suivi de PCT et de Maths) ----
_RESTE = re.compile(r"^\s*(archidioc[eè]se.*|direction dioc[eé]saine.*|enseignement catholique|(?:1\s*)?er\s+cycle|ab|mestfp|g[eé]n[eé]ral de .*|general de .*|20\d\d\s*[-–/]\s*(?:20)?\d\d|"
                    r"(?:1er|2e|2nd|premier|second)?\s*semestre|0|\d{1,2})\s*$", re.I)
_BANDEAU = re.compile(r"^\s*(premi[eè]re?|deuxi[eè]me|second|troisi[eè]me|1er|2e|3e)\s+(devoir|production)\b.*$", re.I | re.M)
_PCT_A = re.compile(r"^\s*(Comp[ée]tences?\s+disciplinaires?\s+[ée]valu[ée]es?\b|A\s*[-–]\s*CHIMIE)", re.I)
_PCT_B = re.compile(r"^\s*B\s*[-–]\s*PHYSIQUE", re.I)
PCT_NOM = "Physique-Chimie-Technologie"


def _purger(t):
    """Retire les restes d'en-tete et de pied de page (Archidiocese, ER CYCLE, 0 isole, bandeaux) et les blancs superflus."""
    L = [l for l in t.split("\n") if not re.match(r"^\s*(archidioc[eè]se|direction dioc[eé]saine)", l, re.I)]
    while L and (not L[0].strip() or _RESTE.match(L[0]) or _BANDEAU.match(L[0])):
        L.pop(0)
    while L and (not L[-1].strip() or _RESTE.match(L[-1]) or _BANDEAU.match(L[-1])):
        L.pop()
    return re.sub(r"\n{3,}", "\n\n", "\n".join(L)).strip()


def _sans_doublon(t):
    """Supprime une 'Situation d'evaluation' repetee."""
    out, vus = [], set()
    for p in re.split(r"(?m)^(?=\s*Situation\s+d.\s*[ée]valuation)", t):
        cle = re.sub(r"\W+", "", p.lower())[:200]
        if cle and cle in vus and len(p.split()) > 20:
            continue
        vus.add(cle)
        out.append(p)
    return "".join(out).strip()


def _matiere_section(s, defaut):
    if _PCT_A.match(s) or _PCT_B.match(s) or re.search(r"(?i)comp[ée]tences? disciplinaires? [ée]valu|CHIMIE ET TECHNOLOGIE|PHYSIQUE ET TECHNOLOGIE", s[:600]):
        return PCT_NOM
    sc = {m: len(re.findall(r, s, re.I)) for m, r in _MOTS.items()}
    haut = max(sc, key=sc.get)
    if haut != defaut and sc[haut] >= 6 and sc[haut] >= 2 * max(1, sc.get(defaut, 0)):
        return haut
    return defaut


def _debut_valide(t):
    """Une epreuve de francais composable commence par sa situation / son texte, pas par des questions orphelines."""
    L = [l for l in t.split("\n") if l.strip()]
    if not L:
        return False
    p = L[0].strip()
    if p[:1].islower() or re.match(r"^[a-h]\s*[-–)]|^\d{1,2}\s*[-–.)]|^C\s?[1-4]\b", p):
        return False
    if re.match(r"(?i)^consignes?\b", p) and not re.search(r"(?i)situation", t[:400]):
        return False
    return True


def _reparer_groupe(ep):
    """Apres nettoyage : coupe aux bandeaux de page, range chaque morceau dans sa matiere (Francais / PCT / Maths),
    reconstitue la PCT (partie A puis partie B), purge les restes d'en-tete, elimine les doublons et ecarte les fragments sans debut."""
    morceaux = []
    for n in ep:
        parts, last = [], 0
        for m in _BANDEAU.finditer(n["texte"]):
            parts.append(n["texte"][last:m.start()])
            last = m.end()
        parts.append(n["texte"][last:])
        parts = [p for p in parts if p.strip()]
        if len(parts) >= 2 and all(len(p.split()) >= 40 for p in parts):
            prec = None
            for p in parts:
                mat = _matiere_section(p.strip(), n.get("matiere", ""))
                if prec is not None and prec["matiere"] == mat:
                    prec["texte"] += "\n\n" + p        # bandeau = simple en-tete de page : on recolle
                else:
                    prec = dict(n, texte=p, matiere=mat)
                    morceaux.append(prec)
        else:
            morceaux.append(dict(n))
    # reconstitution de la PCT : A puis B d'un meme niveau
    res, A, B = [], {}, {}
    for n in morceaux:
        t = _purger(n["texte"])
        n = dict(n, texte=t)
        if n.get("matiere") == PCT_NOM and _PCT_A.match(t):
            A.setdefault(n.get("niveau"), []).append(n)
            continue
        if n.get("matiere") == PCT_NOM and _PCT_B.match(t):
            B.setdefault(n.get("niveau"), []).append(n)
            continue
        res.append(n)
    utilises = set()
    for niv, lb in B.items():
        la = A.get(niv, [])
        for k, b in enumerate(lb):
            a = la[min(k, len(la) - 1)] if la else None
            if a is not None and re.sub(r"\W+", "", a["texte"])[:80] not in re.sub(r"\W+", "", b["texte"]):
                b = dict(b, texte=a["texte"] + "\n\n" + b["texte"])
                utilises.add(id(a))
            res.append(b)
    for niv, la in A.items():
        for a in la:
            if id(a) not in utilises:
                res.append(a)
    # purge finale, doublons internes, fragments, doublons entre epreuves
    final, vus = [], set()
    for n in res:
        t = _purger(n["texte"])
        if n.get("matiere") == "Français":
            t = _sans_doublon(t)
        if n.get("matiere") == "Français" and not _debut_valide(t):
            m = re.search(r"(?m)^\s*Situation\s+d.\s*[ée]valuation", t)
            if m and m.start() > 0:
                t = t[m.start():].strip()
            else:
                continue
        if len(t.split()) < 40 or n.get("matiere") == "Mathématiques":
            continue   # les maths 4e existent deja en entier dans la banque
        cle = re.sub(r"\W+", "", t.lower())
        if cle in vus:
            continue
        vus.add(cle)
        final.append(dict(n, texte=t, items=decouper_items(t)))
    return final


def reparer_banque(ep):
    """Ne touche que les epreuves de 4e en Francais / PCT / Mathematiques (sujets importes en un seul PDF) ; les autres restent intactes."""
    cible = [n for n in ep if n.get("niveau") == "4e" and n.get("matiere") in ("Français", PCT_NOM)]
    reste = [n for n in ep if not (n.get("niveau") == "4e" and n.get("matiere") in ("Français", PCT_NOM))]
    return reste + _reparer_groupe(cible)



def nettoyer_banque(ep):
    """Liste d'epreuves brutes -> liste nettoyee, scindee, normalisee et triee."""
    out, nid = [], 1
    for e in ep:
        for mat, cl, seg in segmenter(e["texte"], e.get("matiere", ""), e.get("niveau", "") if e.get("niveau") not in ("BAC", "BEPC", "Classe à préciser") else ""):
            if est_primaire(seg):
                continue
            n = dict(e)
            n["texte"] = nettoyer_texte(seg)
            m2 = mat or e.get("matiere", "")
            if m2 and mat and mat != e.get("matiere"):
                n["matiere"] = mat
            if e.get("niveau") not in ("BAC", "BEPC") and cl:
                n["niveau"] = cl
            if n.get("niveau") in ("Classe à préciser", "", None):
                n["niveau"] = classe_annoncee(seg) or "Classe à préciser"
            n["matiere"] = matiere_dominante(n["texte"], n.get("matiere", ""))
            n["periode"] = periode(n["texte"], e.get("periode") or e.get("type") or "")
            n["items"] = decouper_items(n["texte"])
            n["id"] = nid
            nid += 1
            out.append(n)
    out = reparer_banque(out)
    ordre = {c: i for i, c in enumerate(CLASSES)}
    out.sort(key=lambda x: (ordre.get(x.get("niveau"), 99), x.get("matiere", ""), x.get("periode", "")))
    for i, x in enumerate(out, 1):
        x["id"] = i
    return out
