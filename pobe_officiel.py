# -*- coding: utf-8 -*-
"""3116 : mise en conformite de l'edition CS de Pobe avec DOSP / memp-cp (donnees officielles 2026-2027).

Static : static/pobe-officiel-2026.json {"ecoles": [{"n": nom (comme pobe-rentree-2026.json), "o": "P"|"M", "aut", "ouv" (classes ou sections
autorisees / ouvertes officielles), "dir", "tel" (directeur et contact, liste officielle 2026-2027), "ag": [agents avec telephone]}]}
Une seule fois (jur_migrations) :
  * classes (EP) ou sections (EM) AUTORISEES et OUVERTES du rapport de rentree = valeurs officielles (elles remplacent celles du seed) ;
  * directeur : nom et contact officiels (jur_ecoles.directeur_nom / directeur_tel) ;
  * agents : telephone ajoute dans les cases vides (matricule, sinon nom).
Les effectifs et le personnel saisis ou transmis par les ecoles ne sont jamais touches.
"""
import json
import os

import annuaire_plateau as AP
from db import ex, q

CLE = "pobe-officiel-2026-1"


def _donnees():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "pobe-officiel-2026.json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _nom_complet(p):
    return AP._n((p.get("nom") or "") + " " + (p.get("prenoms") or ""))


def _tel_agents(pers, agents):
    """Ajoute le telephone aux agents du personnel qui n'en ont pas. Renvoie le nombre de fiches completees."""
    if not isinstance(pers, list):
        return 0, pers
    par_mat = {str(a.get("mat") or "").strip(): a for a in agents if str(a.get("mat") or "").strip()}
    par_nom = {}
    for a in agents:
        par_nom[AP._n((a.get("nom") or "") + " " + (a.get("prenoms") or ""))] = a
    nb = 0
    for p in pers:
        if not isinstance(p, dict) or str(p.get("telephone") or "").strip():
            continue
        a = par_mat.get(str(p.get("matricule") or "").strip()) or par_nom.get(_nom_complet(p))
        if not a:
            nom = AP._n(p.get("nom") or "")
            cand = [x for x in agents if AP._n(x.get("nom") or "") == nom]
            a = cand[0] if len(cand) == 1 else None
        if a and a.get("tel"):
            p["telephone"] = a["tel"]
            nb += 1
    return nb, pers


def appliquer(force=False):
    """Renvoie {"ecoles", "classes", "directeurs", "agents"} (None si deja fait)."""
    ex("CREATE TABLE IF NOT EXISTS jur_migrations (cle TEXT PRIMARY KEY, date TEXT)")
    if not force and q("SELECT 1 FROM jur_migrations WHERE cle=?", (CLE,), un=True):
        return None
    import m_juridiction as J
    d = _donnees()
    bilan = {"ecoles": 0, "classes": 0, "directeurs": 0, "agents": 0}
    cs_ids = [c["id"] for c in q("SELECT * FROM jur_cs")
              if AP._n(c["departement"]) == "PLATEAU" and (AP._n(c["nom"]) == "POBE" or AP._n(c["nom"]).startswith("POBE "))]
    if not cs_ids:
        return bilan
    annee = J.annee()
    ecoles = [e for e in q("SELECT * FROM jur_ecoles WHERE actif=1") if e["cs_id"] in cs_ids]
    entrees = [{"n": e["n"], "o": e["o"], "x": e} for e in d["ecoles"]]
    for en, e in AP._apparier(entrees, ecoles):
        x, eid = en["x"], e["id"]
        bilan["ecoles"] += 1
        em = x["o"] == "M" or e["type"] == "EM"
        cle = "rentree-em" if em else "rentree-ep"
        if x.get("aut") is not None:
            rap = J.section(eid, "rapports", annee) or {}
            doc = rap.get(cle) if isinstance(rap.get(cle), dict) else {}
            val = dict(doc.get("valeurs") or {})
            if em:
                val.update(sections_autorisees=str(x["aut"]), sections_ouvertes=str(x["ouv"]))
                val.pop("sections_existantes", None)
            else:
                val.update(classes_autorisees=str(x["aut"]), classes_ouvertes=str(x["ouv"]))
                val.pop("classes_existantes", None)
            val.setdefault("nom_ecole", e["nom"] or "")
            rap[cle] = {"annee": annee, "valeurs": val, "source": doc.get("source") or "donnees officielles DOSP / memp-cp"}
            J.ecrire_section(eid, "rapports", rap, annee, source="pobe-officiel")
            bilan["classes"] += 1
        maj = {}
        if x.get("dir"):
            maj["directeur_nom"] = x["dir"].strip()
        if x.get("tel"):
            maj["directeur_tel"] = str(x["tel"]).strip()
        if maj:
            ex("UPDATE jur_ecoles SET " + ", ".join(f"{c}=?" for c in maj) + ", maj=datetime('now','localtime') WHERE id=?",
               tuple(maj.values()) + (eid,))
            bilan["directeurs"] += 1
        if x.get("ag"):
            pers = J.section(eid, "personnel", annee)
            nb, pers = _tel_agents(pers, x["ag"])
            if nb:
                J.ecrire_section(eid, "personnel", pers, annee, source="pobe-officiel")
                bilan["agents"] += nb
    if not force:
        ex("INSERT OR REPLACE INTO jur_migrations (cle, date) VALUES (?, datetime('now','localtime'))", (CLE,))
    return bilan
