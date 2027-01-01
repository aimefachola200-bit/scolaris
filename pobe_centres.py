# -*- coding: utf-8 -*-
"""3120 (edition CS de Pobe) : centres de composition du CEP 2027 d'apres la liste officielle de la CS (8 centres, 106 ecoles).

Une seule fois (jur_migrations) : cree les 8 centres de la saison 2026-2027 avec leur responsable (nom, telephone) et affecte chaque ecole
a son centre (jur_cep_provenance). Une affectation deja modifiee a la main n'est jamais ecrasee ; tout reste modifiable ensuite.
"""
import json
import os

import annuaire_plateau as AP
from db import ex, q

CLE = "pobe-centres-2026-1"
SCHEMA = """CREATE TABLE IF NOT EXISTS jur_cep_centre_resp (
    cs_id INTEGER NOT NULL, annee TEXT NOT NULL, centre TEXT NOT NULL, resp_nom TEXT, resp_tel TEXT,
    PRIMARY KEY (cs_id, annee, centre))"""


def _json():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "pobe-centres-2026.json"), encoding="utf-8") as f:
        return json.load(f)


def _ligne(ex_):
    return ex_["s"] or ex_["n"]


def charger(cs_id, force=False):
    """Centres + responsables + affectation des ecoles de la CS cs_id. Renvoie un bilan."""
    d = _json()
    a = d["annee"]
    ex(SCHEMA)
    bilan = {"centres": 0, "affectees": 0, "deja": 0, "non_trouvees": []}
    for i, c in enumerate(d["centres"], 1):
        if not q("SELECT 1 FROM jur_cep_centres WHERE cs_id=? AND annee=? AND centre=?", (cs_id, a, c["c"]), un=True):
            ex("INSERT INTO jur_cep_centres (cs_id, annee, centre, ordre) VALUES (?,?,?,?)", (cs_id, a, c["c"], i))
            bilan["centres"] += 1
        if not q("SELECT 1 FROM jur_cep_centre_resp WHERE cs_id=? AND annee=? AND centre=?", (cs_id, a, c["c"]), un=True):
            ex("INSERT INTO jur_cep_centre_resp (cs_id, annee, centre, resp_nom, resp_tel) VALUES (?,?,?,?,?)", (cs_id, a, c["c"], c["nom"], c["tel"]))
    ecoles = [e for e in q("SELECT * FROM jur_ecoles WHERE actif=1 AND cs_id=?", (cs_id,)) if e["type"] == "EP"]
    # 1re passe : noms du rapport de rentree ; 2e passe : noms de la liste officielle
    trouve = {}
    for cle in ("s", "n"):
        restant = [x for x in d["ecoles"] if id(x) not in trouve and (x["s"] if cle == "s" else x["n"])]
        libres = [e for e in ecoles if e["id"] not in {v["id"] for v in trouve.values()}]
        for en, e in AP._apparier([{"n": x["s"] if cle == "s" else x["n"], "x": x} for x in restant], libres):
            trouve[id(en["x"])] = e
    for x in d["ecoles"]:
        e = trouve.get(id(x))
        if not e:
            bilan["non_trouvees"].append(x["n"])
            continue
        p = q("SELECT * FROM jur_cep_provenance WHERE annee=? AND ecole_id=?", (a, e["id"]), un=True)
        if p and (p["centre"] or "") == x["c"]:
            bilan["deja"] += 1
            continue
        if p and p["centre"] and p["maj"] and not force:
            bilan["deja"] += 1          # affectation faite a la main : conservee
            continue
        if not p:
            ex("INSERT INTO jur_cep_provenance (annee, ecole_id, centre, motif) VALUES (?,?,?,?)", (a, e["id"], x["c"], ""))
        else:
            ex("UPDATE jur_cep_provenance SET centre=? WHERE annee=? AND ecole_id=?", (x["c"], a, e["id"]))
        bilan["affectees"] += 1
    return bilan


def appliquer(force=False):
    ex("CREATE TABLE IF NOT EXISTS jur_migrations (cle TEXT PRIMARY KEY, date TEXT)")
    if not force and q("SELECT 1 FROM jur_migrations WHERE cle=?", (CLE,), un=True):
        return None
    bilan = {"centres": 0, "affectees": 0, "deja": 0, "non_trouvees": []}
    for c in q("SELECT * FROM jur_cs"):
        if AP._n(c["departement"]) == "PLATEAU" and (AP._n(c["nom"]) == "POBE" or AP._n(c["nom"]).startswith("POBE ")):
            b = charger(c["id"], force)
            for k in ("centres", "affectees", "deja"):
                bilan[k] += b[k]
            bilan["non_trouvees"] += b["non_trouvees"]
    if not force:
        ex("INSERT OR REPLACE INTO jur_migrations (cle, date) VALUES (?, datetime('now','localtime'))", (CLE,))
    return bilan
