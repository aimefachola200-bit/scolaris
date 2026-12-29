# -*- coding: utf-8 -*-
"""v3.0 : dernier toilettage de la banque d'epreuves du secondaire (college et lycee : 2nde, 1ere, Tle), norme APC.
 1. caracteres parasites des PDF (coupures de mots « \\x02 ») et pieds de page courants (« COMPOSITION DU 2e TRIMESTRE 2021-2022 / ... Page 7 sur 16 ») ;
 2. ordre de l'epreuve : situation d'evaluation et supports (textes, corpus, documents) AVANT les consignes et les items,
    y compris quand le sujet scanne place les consignes en tete ;
 3. controle : le rangement ne perd ni n'ajoute jamais un mot.
Donnees pures (sans Flask) : testable seul."""
import re

_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_PIED = [re.compile(p, re.I) for p in (
    r"^\s*(composition|devoir|[ée]valuation|contr[ôo]le)\s+(du|de|d['’])\s*[^\n]{0,60}\b(20\d\d)\s*[-–/]\s*(20)?\d\d\b[^\n]{0,80}$",
    r"^\s*[^\n]{0,60}\bpage\s*\d+\s*(sur|/)\s*\d*\s*$",
    r"^\s*(erste|zweite|dritte)\s+klassenaufgabe[^\n]{0,60}$",
    r"^\s*(?:discipline\s*)?(20\d\d\s*[-–/]\s*(20)?\d\d)\s*(?:g[ée]n|gen)?\s*$",
)]
_SIT = re.compile(r"^\s*(?:[IVX]+\s*[-–.)]\s*)?(situation\s+d['’]?\s*[ée]valuation|corpus(?:\s+de\s+textes?)?|texte\s*\d*|support\s*\d*|document\s*\d*)\s*(?:[:.\-–].{0,60})?$", re.I)
_SIT_FORT = re.compile(r"^\s*(?:[IVX]+\s*[-–.)]\s*)?(situation\s+d['’]?\s*[ée]valuation|corpus(?:\s+de\s+textes?)?)\b", re.I)
_CONS = re.compile(r"^\s*(consignes?|questions?|travail\s+[àa]\s+faire)\s*[:.\-–]?\s*$", re.I)


def _mots(t):
    return sorted(re.findall(r"\w+", t.lower()))


def nettoyer(t):
    """Caracteres parasites et pieds de page courants."""
    t = t.replace("\x02", "-").replace("\xad", "")
    t = _CTRL.sub("", t)
    garde = [l for l in t.split("\n") if not any(p.match(l) for p in _PIED)]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(garde)).strip()


def ordonner(t):
    """Situation et supports avant les consignes. Renvoie le texte (inchange si l'ordre est deja bon ou incertain)."""
    L = t.split("\n")
    cons = [i for i, l in enumerate(L) if len(l) < 40 and _CONS.match(l)]
    if not cons:
        return t
    c = cons[0]
    s = next((i for i, l in enumerate(L) if i > c and len(l) < 90 and _SIT_FORT.match(l)), None)
    if s is None:
        s = next((i for i, l in enumerate(L) if i > c and len(l) < 90 and _SIT.match(l)), None)
    if s is None:
        return t
    fin = next((i for i in cons if i > s), len(L))
    # une consigne placee juste apres l'en-tete du bloc deplace n'est pas un nouveau bloc de consignes
    bloc = L[s:fin]
    if len("\n".join(bloc)) < 150 or len("\n".join(L[c:s]).strip()) < 20:
        return t
    return "\n".join(L[:c] + bloc + L[c:s] + L[fin:])


def corriger(t):
    """Texte d'epreuve -> texte nettoye et range. Le rangement est refuse s'il changeait le contenu."""
    n = nettoyer(t)
    if len(_mots(t)) - len(_mots(n)) > 30 and len(_mots(n)) < 0.8 * len(_mots(t)):      # trop retire : on garde l'original
        n = t.replace("\x02", "-")
    r = ordonner(n)
    return r if _mots(r) == _mots(n) else n
