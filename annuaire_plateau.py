# -*- coding: utf-8 -*-
"""v2.9.13 : directeurs des écoles du Plateau (cahiers de contrôle de la DDEMP).

Static : static/annuaire_plateau.json  {"cs": {"POBE": [{"n": nom de l'école, "d": directeur, "tel": téléphone}], ...}}
* Circonscription de POBE : la liste REMPLACE les directeurs enregistrés (une seule fois, à la mise à jour) : directeurs partis
  en retraite ou mutés, aucun doublon.
* Autres circonscriptions du Plateau (Adja-Ouèrè, Ifangni, Kétou, Sakété) : seules les cases VIDES sont remplies.
* Une école est reconnue par son nom (type EP/EM, sans « (COMMUNE) » ni « EX … »), puis par un nom très proche (unique).
"""
import difflib
import json
import os
import re
import unicodedata

from db import ex, q

CLE = "annuaire-plateau-v1"
_FAIT = False


def _n(t):
    t = unicodedata.normalize("NFD", str(t or "")).encode("ascii", "ignore").decode().upper()
    return " ".join(re.sub(r"[^A-Z0-9]+", " ", t).split())


def _cle(nom):
    s = str(nom or "").upper()
    s = re.sub(r"\((EX|ANNEXE)[^)]*\)", "", s)
    s = re.sub(r"\([^)]*\)\s*$", "", s)
    s = re.sub(r"\bEX\b.*$", "", s)
    s = re.sub(r"^(EPP|EPPU|EP|EM|EMP)\s+", "", _n(s))
    return s.replace(" ", "")


def _type(nom, type_=""):
    if type_ in ("EP", "EM"):
        return type_
    return "EM" if str(nom).strip().upper().startswith("EM") else "EP"


def _donnees():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "annuaire_plateau.json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)["cs"]


def _apparier(entrees, ecoles):
    """[(entrée, école)] : exact, puis très proche et unique. Une école et une entrée ne servent qu'une fois."""
    par = {}
    for e in ecoles:
        par.setdefault((_type(e["nom"], e["type"]), _cle(e["nom"])), []).append(e)
    pris, res, reste = set(), [], []
    for en in entrees:
        k = (_type(en["n"]), _cle(en["n"]))
        lib = [e for e in par.get(k, []) if e["id"] not in pris]
        if lib:
            pris.add(lib[0]["id"])
            res.append((en, lib[0]))
        else:
            reste.append((en, k))
    for en, k in reste:
        cles = {}
        for (t, c), lst in par.items():
            if t == k[0]:
                for e in lst:
                    if e["id"] not in pris:
                        cles.setdefault(c, e)
        proches = difflib.get_close_matches(k[1], list(cles), n=2, cutoff=0.87)
        if len(proches) == 1 or (len(proches) == 2 and difflib.SequenceMatcher(None, k[1], proches[0]).ratio() - difflib.SequenceMatcher(None, k[1], proches[1]).ratio() > 0.08):
            e = cles[proches[0]]
            pris.add(e["id"])
            res.append((en, e))
    return res


def appliquer(force=False):
    """Renvoie {cs: (écoles mises à jour, entrées sans école)}. force=True : cases vides seulement, partout."""
    ex("CREATE TABLE IF NOT EXISTS jur_migrations (cle TEXT PRIMARY KEY, date TEXT)")
    if not force and q("SELECT 1 FROM jur_migrations WHERE cle=?", (CLE,), un=True):
        return {}
    data = _donnees()
    sortie = {}
    cs_tous = [c for c in q("SELECT * FROM jur_cs") if _n(c["departement"]) == "PLATEAU"]
    for cle_cs, entrees in data.items():
        cs_ids = [c["id"] for c in cs_tous if _n(c["nom"]) == cle_cs or _n(c["nom"]).startswith(cle_cs + " ")]
        if not cs_ids:
            continue
        ecoles = [e for e in q("SELECT * FROM jur_ecoles WHERE actif=1") if e["cs_id"] in cs_ids]
        remplace = cle_cs == "POBE" and not force
        maj = 0
        liees = _apparier(entrees, ecoles)
        for en, e in liees:
            nom_dir, tel = en["d"], en["tel"]
            if remplace:
                nouveau_nom, nouveau_tel = nom_dir, (tel if tel else (e["directeur_tel"] if _n(e["directeur_nom"]) == _n(nom_dir) else ""))
            else:
                nouveau_nom = e["directeur_nom"] or nom_dir
                nouveau_tel = e["directeur_tel"] or (tel if (not e["directeur_nom"] or _n(e["directeur_nom"]) == _n(nom_dir)) else "")
            if (nouveau_nom or "") != (e["directeur_nom"] or "") or (nouveau_tel or "") != (e["directeur_tel"] or ""):
                ex("UPDATE jur_ecoles SET directeur_nom=?, directeur_tel=?, directeur_titre=COALESCE(NULLIF(directeur_titre,''),'Directeur'), "
                   "maj=datetime('now','localtime') WHERE id=?", (nouveau_nom, nouveau_tel, e["id"]))
                maj += 1
        if remplace:   # école de Pobè non citée dont l'ancien directeur dirige maintenant une autre école : case vidée
            citees = {e["id"] for _, e in liees}
            noms = [_n(en["d"]) for en in entrees]
            for e in ecoles:
                if e["id"] not in citees and e["directeur_nom"] and _n(e["directeur_nom"]) in noms:
                    ex("UPDATE jur_ecoles SET directeur_nom='', directeur_tel='', maj=datetime('now','localtime') WHERE id=?", (e["id"],))
                    maj += 1
        sortie[cle_cs] = (maj, len(entrees) - len(liees))
    if not force:
        ex("INSERT OR REPLACE INTO jur_migrations (cle, date) VALUES (?, datetime('now','localtime'))", (CLE,))
    return sortie


def au_demarrage():
    """Appelée à la première requête d'une juridiction configurée : applique la liste une seule fois."""
    global _FAIT
    if _FAIT:
        return
    try:
        if not q("SELECT 1 FROM jur_structure WHERE id=1", un=True):
            return
        _FAIT = True
        appliquer()
    except Exception:  # noqa: BLE001 - ne jamais bloquer l'application
        _FAIT = True
