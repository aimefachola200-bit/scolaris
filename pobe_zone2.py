# -*- coding: utf-8 -*-
"""3117 (edition CS de Pobe) : EPP IHORO et EPP OSSOMOU (Zone 2, absentes des donnees de rentree) + retrait des directeurs retraites des ecoles privees.

1) static/pobe-zone2-2026.json : ces deux ecoles sont creees si elles manquent, puis recoivent classes autorisees/ouvertes, effectifs, personnel
   (etat nominatif de la CS) et directeur officiels. Tout reste modifiable : une section deja saisie n'est jamais ecrasee.
2) Dans les ecoles PRIVEES, un directeur retraite de la fonction publique (statut « Retraité », matricule « Retraité », ou grade de la fonction
   publique avec statut prive) n'est plus dans les listes : fiche personnel, directeur de l'ecole et cellules du rapport de rentree.
"""
import json
import os

import annuaire_plateau as AP
from db import ex, q

CLE = "pobe-zone2-retraites-2026-1"
NIV = ("CI", "CP", "CE1", "CE2", "CM1", "CM2")


def _donnees():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "pobe-zone2-2026.json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def est_retraite(p):
    """Directeur retraite de la fonction publique qui dirige une ecole privee."""
    if not isinstance(p, dict) or p.get("role") != "directeur":
        return False
    st = str(p.get("statut_source") or p.get("statut") or "").strip().lower()
    mat = str(p.get("matricule") or "").strip().lower()
    return st.startswith("retrait") or mat.startswith("retrait") or (bool(str(p.get("grade") or "").strip()) and st in ("privé", "prive"))


def _meme(nom, autre):
    a, b = set(AP._n(nom or "").split()), set(AP._n(autre or "").split())
    i = len(a & b)
    return bool(a and b) and i >= 2 and i >= 0.8 * min(len(a), len(b)) or (len(a) == len(b) == 1 and a == b)


def appliquer(force=False):
    ex("CREATE TABLE IF NOT EXISTS jur_migrations (cle TEXT PRIMARY KEY, date TEXT)")
    if not force and q("SELECT 1 FROM jur_migrations WHERE cle=?", (CLE,), un=True):
        return None
    import m_juridiction as J
    bilan = {"creees": 0, "ecoles": 0, "retires": []}
    cs_ids = [c["id"] for c in q("SELECT * FROM jur_cs")
              if AP._n(c["departement"]) == "PLATEAU" and (AP._n(c["nom"]) == "POBE" or AP._n(c["nom"]).startswith("POBE "))]
    if not cs_ids:
        return bilan
    annee = J.annee()
    zones = {AP._n(z["nom"])[-1:]: z["id"] for z in q("SELECT * FROM jur_zones WHERE cs_id=?", (cs_ids[0],))}
    # 1) IHORO et OSSOMOU
    for x in _donnees()["ecoles"]:
        e = next((r for r in q("SELECT * FROM jur_ecoles WHERE actif=1") if r["cs_id"] in cs_ids and AP._n(r["nom"]) == AP._n(x["n"])), None)
        if not e:
            code = "POBE-EP-" + AP._n(x["n"]).replace(" ", "")
            eid, _ = J.enregistrer_ecole({"code": code, "nom": x["n"], "type": "EP", "secteur": "public", "commune": "Pobè",
                                          "directeur_titre": "Directeur"}, cs_ids[0], zones.get(AP._n(x["z"])[-1:]))
            e = q("SELECT * FROM jur_ecoles WHERE id=?", (eid,), un=True)
            bilan["creees"] += 1
        eid = e["id"]
        bilan["ecoles"] += 1
        rap = J.section(eid, "rapports", annee) or {}
        doc = rap.get("rentree-ep") if isinstance(rap.get("rentree-ep"), dict) else {}
        val = dict(doc.get("valeurs") or {})
        val.setdefault("nom_ecole", x["n"]); val.setdefault("statut", "Public"); val.setdefault("commune", "Pobè"); val.setdefault("departement", "Plateau")
        val.setdefault("cs", "Pobè"); val.setdefault("directeur_nom", x["dir"].strip())
        val["classes_autorisees"], val["classes_ouvertes"] = str(x["aut"]), str(x["ouv"])
        for n in NIV:
            g, f = x["eff"][n]
            if (g or f) and not val.get(f"eff.nb.{n}_G"):
                val[f"eff.nb.{n}_G"], val[f"eff.nb.{n}_F"] = str(g), str(f)
        rap["rentree-ep"] = {"annee": annee, "valeurs": val, "source": doc.get("source") or "donnees officielles DOSP / memp-cp"}
        J.ecrire_section(eid, "rapports", rap, annee, source="pobe-zone2")
        eff = J.section(eid, "effectifs", annee)
        if not (eff and eff.get("classes")):
            cl = [{"nom": n, "niveau": n, "garcons": x["eff"][n][0], "filles": x["eff"][n][1], "redoublants_g": 0, "redoublants_f": 0,
                   "titulaire_nom": "", "titulaire_sexe": "", "groupe": "simple"} for n in NIV if any(x["eff"][n])]
            J.ecrire_section(eid, "effectifs", {"classes": cl, "handicapes": [0, 0]}, annee, source="pobe-zone2")
        if not J.section(eid, "personnel", annee):
            J.ecrire_section(eid, "personnel", x["p"], annee, source="pobe-zone2")
        ex("UPDATE jur_ecoles SET directeur_nom=?, directeur_tel=?, zone_id=COALESCE(zone_id, ?), maj=datetime('now','localtime') WHERE id=?",
           (x["dir"].strip(), str(x["tel"]).strip(), zones.get(AP._n(x["z"])[-1:]), eid))
    # 2) directeurs retraites des ecoles privees
    for e in q("SELECT * FROM jur_ecoles WHERE actif=1"):
        if e["cs_id"] not in cs_ids or e["secteur"] != "prive":
            continue
        pers = J.section(e["id"], "personnel", annee)
        sortants = [p for p in (pers if isinstance(pers, list) else []) if est_retraite(p)]
        if not sortants:
            continue
        noms = [((p.get("nom") or "") + " " + (p.get("prenoms") or "")).strip() for p in sortants]
        J.ecrire_section(e["id"], "personnel", [p for p in pers if p not in sortants], annee, source="pobe-zone2")
        bilan["retires"] += [(e["nom"], n) for n in noms]
        if any(_meme(e["directeur_nom"], n) for n in noms):
            ex("UPDATE jur_ecoles SET directeur_nom='', directeur_tel='', maj=datetime('now','localtime') WHERE id=?", (e["id"],))
        rap = J.section(e["id"], "rapports", annee) or {}
        change = False
        for cle in ("rentree-ep", "rentree-em"):
            val = (rap.get(cle) or {}).get("valeurs") if isinstance(rap.get(cle), dict) else None
            if not val:
                continue
            if any(_meme(val.get("directeur_nom"), n) for n in noms):
                val["directeur_nom"] = ""; val["directeur_titre"] = ""; change = True
            for k in [k for k in list(val) if k.startswith("pers.") and k.endswith(".nom")]:
                if any(_meme(val[k], n) for n in noms):
                    pre = k[:-3]
                    for kk in [kk for kk in list(val) if kk.startswith(pre)]:
                        val.pop(kk)
                    change = True
        if change:
            J.ecrire_section(e["id"], "rapports", rap, annee, source="pobe-zone2")
    if not force:
        ex("INSERT OR REPLACE INTO jur_migrations (cle, date) VALUES (?, datetime('now','localtime'))", (CLE,))
    return bilan
