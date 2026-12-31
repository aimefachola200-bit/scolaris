# -*- coding: utf-8 -*-
"""3119 (edition CS de Pobe) : personnel du prive a part, directeurs retraites conserves, dates de naissance corrigees.

Une seule fois (jur_migrations) :
 1) les directeurs retraites de la fonction publique qui dirigent une ecole PRIVEE restent directeurs et membres de l'ecole : ils sont
    (re)ajoutes s'ils ont ete retires par la 3117, et marques « retraite_fp » (ils ne figurent plus dans la carriere ni dans les departs a la retraite) ;
 2) les agents de la CS (static/pobe-agents-2026.json) completent et corrigent la fiche de chaque agent du public : matricule complet,
    date de naissance exacte (corrige les annees erronees), grade, telephone, prises de service (seulement les cases vides pour les prises de service).
"""
import json
import os

import annuaire_plateau as AP
from db import ex, q
from pobe_zone2 import est_retraite

CLE = "pobe-prive-carriere-2026-1"


def _json(nom):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", nom), encoding="utf-8") as f:
        return json.load(f)


def _toks(nom, pre=""):
    return {t for t in AP._n((nom or "") + " " + (pre or "")).split() if t not in ("EPSE", "EPOUSE")}


def _meme(a, b):
    i = len(a & b)
    return bool(a and b) and i >= 2 and i >= 0.8 * min(len(a), len(b)) or (len(a) == 1 and a == b)


def trouver(p, agents):
    mat = str(p.get("matricule") or "").strip()
    if mat:
        for a in agents:
            if a["mat"] and a["mat"] == mat:
                return a
    t = _toks(p.get("nom"), p.get("prenoms"))
    cand = [a for a in agents if _meme(t, _toks(a["nom"], a["pre"]))]
    if len(cand) == 1:
        return cand[0]
    if mat and cand:
        c2 = [a for a in cand if a["mat"].startswith(mat)]
        if len(c2) == 1:
            return c2[0]
    nom = AP._n(p.get("nom") or "")
    c3 = [a for a in agents if AP._n(a["nom"]) == nom]
    return c3[0] if len(c3) == 1 else None


def completer(p, a):
    """Complete / corrige une fiche d'agent avec l'enregistrement de la CS. Renvoie True si la fiche a change."""
    ch = False
    if a["mat"] and str(p.get("matricule") or "").strip() != a["mat"]:
        p["matricule"] = a["mat"]; ch = True
    dn = (a.get("dn") or "")[:10]
    if dn and str(p.get("date_naissance") or "")[:10] != dn:
        p["date_naissance"] = dn; ch = True
    for cle, src in (("grade", "gr"), ("telephone", "tel"), ("date_premiere_ps", "ps"), ("date_ps_ecole", "pe"), ("date_ps_departement", "pd")):
        v = (a.get(src) or "").strip()
        if v and not str(p.get(cle) or "").strip():
            p[cle] = v; ch = True
    return ch


def appliquer(force=False):
    ex("CREATE TABLE IF NOT EXISTS jur_migrations (cle TEXT PRIMARY KEY, date TEXT)")
    if not force and q("SELECT 1 FROM jur_migrations WHERE cle=?", (CLE,), un=True):
        return None
    import m_juridiction as J
    bilan = {"restaures": [], "marques": 0, "corriges": 0, "naissances": 0, "agents": 0}
    cs_ids = [c["id"] for c in q("SELECT * FROM jur_cs")
              if AP._n(c["departement"]) == "PLATEAU" and (AP._n(c["nom"]) == "POBE" or AP._n(c["nom"]).startswith("POBE "))]
    if not cs_ids:
        return bilan
    annee = J.annee()
    ecoles = [e for e in q("SELECT * FROM jur_ecoles WHERE actif=1") if e["cs_id"] in cs_ids]
    # 1) directeurs retraites des ecoles privees
    seed = _json("pobe-rentree-2026.json")["ecoles"]
    entrees = [{"n": s["n"], "o": s["o"], "x": s} for s in seed]
    for en, e in AP._apparier(entrees, ecoles):
        if e["secteur"] != "prive":
            continue
        pers = J.section(e["id"], "personnel", annee)
        if not isinstance(pers, list):
            continue
        change = False
        for p in en["x"].get("p") or []:
            if not est_retraite(p):
                continue
            t = _toks(p.get("nom"), p.get("prenoms"))
            ici = next((x for x in pers if _meme(t, _toks(x.get("nom"), x.get("prenoms")))), None)
            if ici is None:
                ici = dict(p)
                pers.append(ici)
                bilan["restaures"].append((e["nom"], (p["nom"] + " " + (p.get("prenoms") or "")).strip()))
                change = True
            if not ici.get("retraite_fp"):
                ici["retraite_fp"] = True
                bilan["marques"] += 1
                change = True
            if ici.get("actif") is False:
                ici["actif"] = True
        if change:
            J.ecrire_section(e["id"], "personnel", pers, annee, source="pobe-prive")
    # 2) agents de la CS : matricule, naissance, grade, telephone, prises de service
    for en, e in AP._apparier([{"n": s["n"], "o": "M" if s["n"].startswith("EM") else "P", "x": s} for s in _json("pobe-agents-2026.json")["ecoles"]], ecoles):
        pers = J.section(e["id"], "personnel", annee)
        if not isinstance(pers, list):
            continue
        change = False
        for p in pers:
            if not isinstance(p, dict) or p.get("retraite_fp"):
                continue
            a = trouver(p, en["x"]["ag"])
            if not a:
                continue
            bilan["agents"] += 1
            avant = str(p.get("date_naissance") or "")[:4]
            if completer(p, a):
                change = True
                bilan["corriges"] += 1
                if avant and avant != (a.get("dn") or "")[:4] and a.get("dn"):
                    bilan["naissances"] += 1
        if change:
            J.ecrire_section(e["id"], "personnel", pers, annee, source="pobe-prive")
    if not force:
        ex("INSERT OR REPLACE INTO jur_migrations (cle, date) VALUES (?, datetime('now','localtime'))", (CLE,))
    return bilan
