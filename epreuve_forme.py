# -*- coding: utf-8 -*-
"""v2.9.50 : mise en forme APC des épreuves de la banque (textes importés de PDF/Word).

Le texte importé arrive « en vrac » (lignes coupées au gré de la page, figures éparpillées, « Problème 1 » rejeté à la fin).
``structurer(texte)`` le remet dans l'ordre d'un sujet APC :
    titre -> situation d'évaluation (contexte, support, texte, tâche) -> consignes (problèmes / compétences, items, sous-items)
et chaque item ou consigne tient sur SA ligne. Fonction pure (sans Flask), idempotente, sans perte de texte utile."""
import re

_JUNK = re.compile(r"^(archidioc[eè]se|direction dioc[eé]saine|enseignement catholique|er cycle|minist[eè]re|r[eé]publique du b[eé]nin|-{3,}|\*{3,})", re.I)
_SIT = re.compile(r"^(situation\s+d.?\s*[ée]valuation|situation\s+d.?\s*int[ée]gration)\b\s*[:.]?\s*(.*)$", re.I)
_LAB = re.compile(r"^(contexte|support|texte|document|t[âa]che|consignes?|mat[ée]riel|circonstance|donn[ée]es)\s*(?:n°\s*\d+)?\s*[:.]\s*(.*)$", re.I)
_PB = re.compile(r"^((?:probl[èe]me|exercice|activit[ée]|partie|situation)\s*(?:n°\s*)?[0-9IVX]+\s*[:.\-–]?)\s*(.*)$", re.I)
_COMP = re.compile(r"^(C\s?[1-4]\s*[-–:.]\s*.*)$")
_ITEM = re.compile(r"^(\d{1,2})\s*(?:[°o]\s*\)|[-–.)°])\s*(.*)$")
_SUB = re.compile(r"^([a-h])\s*(?:[-–]\s*\)|\)\s*[-–]?|[-–.])\s*(.*)$")
_PUCE = re.compile(r"^[-•·]\s+(.*)$")
_CUT_ITEM = re.compile(r"(?<=[.?!:»”\)])\s+(?=(?:\d{1,2}\s?(?:°\)|[-–])\s?[A-ZÉÈÀ«\"(]|C\s?[1-4]\s?[-–]\s?[A-ZÉÈÀ]))|(?<=[A-Za-zéèàêîôûç])\s+(?=[1-9]\s?[-–]\s?[A-ZÉÈÀ«\"(][a-zéèàêîôûç])")
_CUT_SUB = re.compile(r"(?<=[.?!;»”])\s+(?=[a-h]\s?(?:[-–]\s?\)|\))\s?[A-ZÉÈÀ«\"(])")
_STOP_FIG = re.compile(r"^(figure|fig\.)\s*(n°\s*)?\d*\s*$", re.I)


def _etiquettes(lignes):
    """Retire les suites de légendes de figure (« A », « B », « (C ) », « O »…) et signale la figure."""
    out, run, vu = [], [], False
    def vider():
        nonlocal run, vu
        if len(run) >= 3:
            vu = True
            out.append("\x00FIG")
        else:
            out.extend(run)
        run = []
    for l in lignes:
        s = l.strip()
        court = 0 < len(s) <= 7 and not _ITEM.match(s) and not s.endswith((".", ":", "?", "!"))
        if court:
            run.append(l)
        else:
            vider()
            out.append(l)
    vider()
    return out, vu


def _paragraphes(texte):
    """Lignes physiques -> paragraphes logiques (une ligne de coupe PDF est recollée)."""
    brut = [l.rstrip() for l in (texte or "").replace("\r", "").split("\n")]
    brut, fig = _etiquettes(brut)
    paras, cur = [], ""
    def nouveau(s):
        return bool(_SIT.match(s) or _LAB.match(s) or _PB.match(s) or _COMP.match(s) or _ITEM.match(s) or _SUB.match(s) or _PUCE.match(s) or s == "\x00FIG")
    for l in brut:
        s = l.strip()
        if not s:
            if cur:
                paras.append(cur)
                cur = ""
            continue
        if _JUNK.match(s):
            continue
        if re.match(r"^([A-Z]{1,2}\s+){0,6}(figure|fig\.)\s*(n°\s*)?\d*$", s, re.I):
            s = "\x00FIG"
        if nouveau(s):
            if cur:
                paras.append(cur)
            cur = s
        else:
            cur = (cur + " " + s) if cur else s
    if cur:
        paras.append(cur)
    # coupes internes : plusieurs items collés dans un même paragraphe, « Problème 1 1 – … »
    sortie = []
    for p in paras:
        m = re.match(r"^(Probl[èe]me\s*\d+)\s+(\d{1,2}\s?[-–])", p, re.I)
        if m:
            sortie.append(m.group(1))
            p = p[len(m.group(1)):].strip()
        for q in _CUT_ITEM.split(p):
            for r in _CUT_SUB.split(q):
                r = r.strip()
                m = re.match(r"^(\d{1,2}\s*(?:°\)|[-–.)]+))\s*([a-h]\s?(?:[-–]\s?\)|\))\s?.*)$", r)
                if m:
                    sortie.append(m.group(1))
                    sortie.append(m.group(2))
                elif r:
                    sortie.append(r)
    return sortie, fig


def _bloc(p):
    if p == "\x00FIG":
        return dict(k="figure", t="")
    m = _SIT.match(p)
    if m:
        return dict(k="situation", t=m.group(2).strip())
    m = _LAB.match(p)
    if m:
        return dict(k="label", lab=m.group(1).capitalize(), t=m.group(2).strip())
    m = _PB.match(p)
    if m and len(m.group(1)) < 24:
        return dict(k="probleme", lab=m.group(1).strip(" -–:."), t=m.group(2).strip())
    if _COMP.match(p):
        return dict(k="comp", t=p)
    m = _ITEM.match(p)
    if m:
        return dict(k="item", n=int(m.group(1)), t=m.group(2).strip())
    m = _SUB.match(p)
    if m:
        return dict(k="sub", n=m.group(1), t=m.group(2).strip())
    m = _PUCE.match(p)
    if m:
        return dict(k="puce", t=m.group(1).strip())
    return dict(k="texte", t=p)


def _est_consigne(b):
    return b["k"] in ("probleme", "comp", "item", "sub")


def structurer(texte, matiere=""):
    """Retourne une liste de blocs ordonnés : {k: titre|situation|label|texte|figure|probleme|comp|item|sub|puce, t, [lab], [n]}."""
    paras, fig = _paragraphes(texte)
    blocs = [_bloc(p) for p in paras]
    if not blocs:
        return []
    # --- remise en ordre : la situation d'évaluation passe avant les consignes qui la précèdent dans le fichier source
    idx = next((i for i, b in enumerate(blocs) if b["k"] == "situation"), None)
    if idx is not None and idx > 0 and any(_est_consigne(b) for b in blocs[:idx]):
        avant, apres = blocs[:idx], blocs[idx:]
        j = next((i for i, b in enumerate(apres) if _est_consigne(b)), len(apres))
        sit, reste = apres[:j], apres[j:]
        # consignes de tête : la 1re numérotée doit être « 1 » ou « Problème 1 »; sinon, ce qui suit la situation passe devant
        prem = next((b for b in avant if b["k"] in ("item", "probleme")), None)
        num = None
        if prem is not None:
            num = prem.get("n") if prem["k"] == "item" else int(re.sub(r"\D", "", prem["lab"]) or 0)
        tete = [b for b in avant if b["k"] in ("figure", "texte")] if not any(b["k"] == "texte" and len(b["t"]) > 120 for b in avant) else []
        cons_av = [b for b in avant if b not in tete]
        if reste and num not in (None, 0, 1):
            blocs = tete + sit + reste + cons_av
        else:
            blocs = tete + sit + cons_av + reste
    # --- une seule marque de figure d'affilée ; une tâche par défaut si le sujet n'en porte pas
    net = []
    for b in blocs:
        if b["k"] == "figure" and net and net[-1]["k"] == "figure":
            continue
        net.append(b)
    return net


def titre_court(blocs):
    return next((b["t"] for b in blocs if b["k"] == "titre"), "")


def nb_items(blocs):
    return sum(1 for b in blocs if b["k"] in ("item", "sub"))


_GENERIQUE = {"épreuve", "epreuve", "sujet"}


def texte_complet(e):
    """Recolle les sections importées (« Épreuve », « Situation d'évaluation », « Consignes »…) en un seul texte à structurer."""
    out = []
    for it in e.get("items", []):
        t = (it.get("titre") or "").strip()
        if t and t.lower().strip(" :") not in _GENERIQUE:
            out.append(t if t.endswith((":", ".")) else t + " :")
        out.append(it.get("texte") or "")
    return "\n\n".join(out)


def blocs_epreuve(e):
    return structurer(texte_complet(e), e.get("matiere", ""))
