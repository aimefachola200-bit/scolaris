# -*- coding: utf-8 -*-
"""Rapports de rentrée 2026-2027 de la CS de Pobè (Zones 1, 2 et 3) : préremplissage de l'édition CS.

Static : static/pobe-rentree-2026.json  {"annee", "ecoles": [{"n": nom, "o": "P"|"M", "v": valeurs du rapport de rentrée, "p": [personnes]}]}
Une seule fois (jur_migrations), pour chaque école de la circonscription de Pobè reconnue par son nom, et SANS jamais écraser
une donnée déjà transmise ou saisie : rapport de rentrée (section « rapports »), personnel, effectifs par classe, et cases
d'identité vides (téléphone, e-mail, année de création).
"""
import json
import os

import annuaire_plateau as AP
from db import ex, q

CLE = "pobe-rentree-2026-1"
NIV = ["CI", "CP", "CE1", "CE2", "CM1", "CM2"]


def _donnees():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "pobe-rentree-2026.json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _ent(x):
    try:
        return int(float(str(x).strip()))
    except (TypeError, ValueError):
        return 0


def _classes(v):
    out = []
    for n in NIV:
        g, f = _ent(v.get(f"eff.nb.{n}_G")), _ent(v.get(f"eff.nb.{n}_F"))
        if not (g or f):
            continue
        out.append({"nom": n, "niveau": n, "garcons": g, "filles": f, "redoublants_g": _ent(v.get(f"eff.red.{n}_G")),
                    "redoublants_f": _ent(v.get(f"eff.red.{n}_F")), "titulaire_nom": "", "titulaire_sexe": "",
                    "groupe": "simple"})
    return out


STATUT = {"FE": "FE", "ACDPE": "ACE", "ACE": "ACE", "APE": "ACE", "Privé": "PRIVE", "Aspirant": "Aspirant", "Contractuel": "Autre",
          "AME": "Autre", "Mairie": "Autre", "Retraité": "Autre"}


def _enrichi(doc, v, e, personnes):
    """Valeurs du rapport + identité de l'école, état nominatif du personnel et cellules calculées (totaux)."""
    import m_rapports as MR
    v = dict(v)
    dirs = [p for p in personnes if p.get("role") == "directeur"]
    v.setdefault("nom_ecole", e["nom"] or "")
    v.setdefault("statut", "Privé" if e["secteur"] == "prive" else "Public")
    for k, val in (("cs", e["cs_nom"] if "cs_nom" in e.keys() else ""), ("commune", e["commune"]), ("departement", "Plateau")):
        if val and not v.get(k):
            v[k] = val
    if dirs and not v.get("directeur_nom"):
        v["directeur_nom"] = (dirs[0]["nom"] + " " + (dirs[0].get("prenoms") or "")).strip()
        v["directeur_titre"] = "Directrice" if dirs[0].get("sexe") == "F" else "Directeur"
    if personnes and not v.get("pers.1.nom"):
        ordre = sorted(personnes, key=lambda p: 0 if p.get("role") == "directeur" else 1)[:MR.PERS_MAX]
        for i, p in enumerate(ordre, 1):
            pre = f"pers.{i}."
            v[pre + "nom"] = (p["nom"] + " " + (p.get("prenoms") or "")).strip()
            for cle, src in (("sexe", "sexe"), ("mat", "matricule"), ("naiss", "date_naissance"), ("dacad", "diplome_academique"),
                             ("grade", "grade"), ("cours", "classe")):
                if p.get(src) and (cle != "cours" or doc == "rentree-ep"):
                    v[pre + cle] = str(p[src])
            st = STATUT.get(p.get("statut_source") or "", "")
            if st:
                v[pre + "statut"] = st
            if p.get("ceap") or p.get("cap"):
                v[pre + "dprof"] = "CAP" if p.get("cap") else "CEAP"
            v[pre + "fonction"] = ("Directrice" if p.get("sexe") == "F" else "Directeur") if p.get("role") == "directeur" else "Adjoint"
        v["pers_n"] = str(len(ordre))
    return MR.valeurs_calculees(doc, v)


def appliquer(force=False):
    """Renvoie {"ecoles", "rapports", "personnel", "effectifs", "creees"} (None si déjà fait)."""
    ex("CREATE TABLE IF NOT EXISTS jur_migrations (cle TEXT PRIMARY KEY, date TEXT)")
    if not force and q("SELECT 1 FROM jur_migrations WHERE cle=?", (CLE,), un=True):
        return None
    import m_juridiction as J
    d = _donnees()
    annee = d.get("annee") or J.annee()
    cs_ids = [c["id"] for c in q("SELECT * FROM jur_cs")
              if AP._n(c["departement"]) == "PLATEAU" and (AP._n(c["nom"]) == "POBE" or AP._n(c["nom"]).startswith("POBE "))]
    bilan = {"ecoles": 0, "rapports": 0, "personnel": 0, "effectifs": 0, "creees": 0}
    if not cs_ids:
        return bilan
    ecoles = [e for e in q("SELECT * FROM jur_ecoles WHERE actif=1") if e["cs_id"] in cs_ids]
    entrees = [{"n": e["n"], "o": e["o"], "x": e} for e in d["ecoles"]]
    liees = AP._apparier(entrees, ecoles)
    zones = {AP._n(z["nom"])[-1:]: z["id"] for z in q("SELECT * FROM jur_zones WHERE cs_id=?", (cs_ids[0],))}
    pris = {id(en) for en, _ in liees}
    for en in entrees:                     # école absente de la liste officielle (privées, annexes) : créée dans la circonscription
        if id(en) in pris:
            continue
        x = en["x"]
        typ = "EM" if x["o"] == "M" else "EP"
        code = "POBE-" + typ + "-" + AP._n(x["n"]).replace(" ", "")[:50]
        deja = q("SELECT * FROM jur_ecoles WHERE code=?", (code,), un=True)
        if deja:
            liees.append((en, deja))
            continue
        eid, _ = J.enregistrer_ecole({"code": code, "nom": x["n"], "type": typ, "secteur": "prive" if x.get("s") == "Privé" else "public",
                                      "commune": "Pobè", "directeur_titre": "Directeur"}, cs_ids[0], zones.get(AP._n(x.get("z", ""))[-1:]))
        liees.append((en, q("SELECT * FROM jur_ecoles WHERE id=?", (eid,), un=True)))
        bilan["creees"] = bilan.get("creees", 0) + 1
    for en, e in liees:
        x, v = en["x"], en["x"].get("v") or {}
        eid, bilan["ecoles"] = e["id"], bilan["ecoles"] + 1
        cle = "rentree-em" if (x["o"] == "M" or e["type"] == "EM") else "rentree-ep"
        if v:
            rap = J.section(eid, "rapports", annee) or {}
            if not (isinstance(rap.get(cle), dict) and rap[cle].get("valeurs")):
                rap[cle] = {"annee": annee, "valeurs": _enrichi(cle, v, e, x.get("p") or []), "source": "rapport de rentrée Pobè"}
                J.ecrire_section(eid, "rapports", rap, annee, source="pobe-rentree")
                bilan["rapports"] += 1
            if cle == "rentree-ep":
                eff = J.section(eid, "effectifs", annee)
                if not (eff and eff.get("classes")):
                    cl = _classes(v)
                    if cl:
                        J.ecrire_section(eid, "effectifs", {"classes": cl, "handicapes": [
                            sum(_ent(v.get(f"eff.handic.{n}_G")) for n in NIV), sum(_ent(v.get(f"eff.handic.{n}_F")) for n in NIV)]},
                            annee, source="pobe-rentree")
                        bilan["effectifs"] += 1
            maj = {}
            for col, k in (("telephone", "telephone"), ("email", "email"), ("annee_creation", "annee_creation")):
                if v.get(k) and not (e[col] or "").strip():
                    maj[col] = str(v[k]).strip()
            if maj:
                ex("UPDATE jur_ecoles SET " + ", ".join(f"{c}=?" for c in maj) + ", maj=datetime('now','localtime') WHERE id=?",
                   tuple(maj.values()) + (eid,))
        if x.get("p") and not J.section(eid, "personnel", annee):
            J.ecrire_section(eid, "personnel", x["p"], annee, source="pobe-rentree")
            bilan["personnel"] += 1
    if not force:
        ex("INSERT OR REPLACE INTO jur_migrations (cle, date) VALUES (?, datetime('now','localtime'))", (CLE,))
    return bilan
