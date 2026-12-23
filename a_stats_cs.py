# -*- coding: utf-8 -*-
"""Statistiques de la circonscription scolaire (GESCOL / SCOLARIS, edition Circonscription et DDEMP).

Meme module que « Statistiques de la CS » de memp-cp-pobe et de cs-pobe :
  - public et prive SEPARES (chacun avec sa synthese) et bilan de la circonscription qui combine toutes les ecoles ;
  - chaque zone pedagogique a ses donnees : un CP ne voit et ne modifie que les ecoles de SA zone ; le CCS / responsable voit tout ;
  - classes du primaire (EP) et sections de la maternelle (EM) comptees a part, jamais additionnees ;
  - CEP de juin 2027 (CM2 de l'annee) et prevision du CEP de juin 2028 (CM1 x taux de passage, taux du public et du prive) ;
  - import Excel (modele = export « Par ecole »), conversion PDF -> Excel (page /conversion-pdf), exports Excel, PDF et Word.
Tables : jur_stats_ecoles (une ligne par ecole, CS et annee), jur_stats_params (taux, candidats prevus), jur_stats_cp (CP -> zone).
Routes : /juridiction/statistiques-cs, /juridiction/statistiques-cs/export.<xlsx|pdf|docx> et les actions POST associees.
"""
import html as _html
import io
import json
import os
import re
import unicodedata

from flask import abort, flash, g, redirect, render_template, request, url_for

import config
import m_juridiction as J

CLS = ["CI", "CP", "CE1", "CE2", "CM1", "CM2"]
EMS = ["pet", "gra"]
LIB = {"CI": "CI", "CP": "CP", "CE1": "CE1", "CE2": "CE2", "CM1": "CM1", "CM2": "CM2", "pet": "Petits", "gra": "Grands"}
STAT = [("FE", "FE"), ("ACDPE", "ACDPE"), ("AME", "AME"), ("AUT", "Autres")]
SECT = {"pub": "Public", "pri": "Privé"}
ONGLETS = [("circ", "Circonscription"), ("pub", "Public"), ("pri", "Privé"), ("zones", "Par zone"), ("ecoles", "Par école"),
           ("classes", "Classes et sections"), ("cep27", "CEP 2027"), ("cep28", "Prévision CEP 2028"), ("io", "Import / Export")]
SEED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modeles", "stats_pobe_2026_2027.json")

SCHEMA = """
CREATE TABLE IF NOT EXISTS jur_stats_ecoles (
    cs_id INTEGER NOT NULL, annee TEXT NOT NULL, cle TEXT NOT NULL, zone_id INTEGER, donnees TEXT NOT NULL, maj TEXT,
    PRIMARY KEY (cs_id, annee, cle));
CREATE TABLE IF NOT EXISTS jur_stats_params (
    cs_id INTEGER NOT NULL, annee TEXT NOT NULL, cle TEXT NOT NULL, donnees TEXT NOT NULL, maj TEXT,
    PRIMARY KEY (cs_id, annee, cle));
CREATE TABLE IF NOT EXISTS jur_stats_cp (user_id INTEGER PRIMARY KEY, zone_id INTEGER NOT NULL);
"""


# ======================================================================== calculs (purs)
def maj_txt(s):
    t = unicodedata.normalize("NFD", str(s or "").upper().replace("Œ", "OE"))
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def nk(s):
    return re.sub(r"[^A-Z0-9]+", "", maj_txt(s))


def entier(v):
    try:
        x = float(str(v if v is not None else "").replace("\u00a0", "").replace(" ", "").replace(",", "."))
    except ValueError:
        return 0
    return int(round(x)) if x > 0 else 0


def niveaux(e):
    return EMS if e.get("niv") == "EM" else CLS


def effectif(e, bloc="ins"):
    g = f = 0
    d = e.get(bloc) or {}
    for l in niveaux(e):
        v = d.get(l)
        if v:
            g += v[0]
            f += v[1]
    return g, f


def classes_ouvertes(e):
    """Classes (primaire) ou sections (maternelle) ouvertes : valeur du fichier ; a defaut (prive) un cours renseigne = une classe (estimation)."""
    cl = e.get("cl") or {}
    if cl.get("ouv"):
        return cl["ouv"], False
    d = e.get("ins") or {}
    n = sum(1 for l in niveaux(e) if d.get(l) and d[l][0] + d[l][1] > 0)
    return n, n > 0


def enseignants(e):
    if e.get("per"):
        h = sum(e["per"].get(k, [0, 0])[0] for k, _ in STAT)
        f = sum(e["per"].get(k, [0, 0])[1] for k, _ in STAT)
        return {"h": h, "f": f, "x": 0, "t": h + f}
    if e.get("pr"):
        return {"h": e["pr"][0], "f": e["pr"][1], "x": 0, "t": e["pr"][0] + e["pr"][1]}
    p = (e.get("pt") or {}).get("present") or 0
    return {"h": 0, "f": 0, "x": p, "t": p}


def totaux(liste):
    T = {"n": len(liste), "cla": 0, "sec": 0, "est": 0, "G": 0, "F": 0, "EPT": 0, "EMT": 0, "h": 0, "f": 0, "x": 0, "ens": 0,
         "cls": {l: [0, 0] for l in CLS + EMS}}
    for e in liste:
        d = e.get("ins") or {}
        for l in niveaux(e):
            if d.get(l):
                T["cls"][l][0] += d[l][0]
                T["cls"][l][1] += d[l][1]
        g, f = effectif(e)
        T["G"] += g
        T["F"] += f
        T["EMT" if e.get("niv") == "EM" else "EPT"] += g + f
        n, est = classes_ouvertes(e)
        T["sec" if e.get("niv") == "EM" else "cla"] += n
        if est:
            T["est"] += n
        en = enseignants(e)
        T["h"] += en["h"]
        T["f"] += en["f"]
        T["x"] += en["x"]
        T["ens"] += en["t"]
    T["T"] = T["G"] + T["F"]
    return T


def pct(a, b):
    return round(1000.0 * a / b) / 10 if b else None


def fp(x):
    return "" if x is None else (f"{x:.1f}".replace(".", ",") + " %")


def fd(x, d=1):
    return "" if x is None else f"{x:.{d}f}".replace(".", ",")


def cl_sec(T):
    return " + ".join(x for x in (f"{T['cla']} classe" + ("s" if T["cla"] > 1 else "") if T["cla"] else "",
                                  f"{T['sec']} section" + ("s" if T["sec"] > 1 else "") if T["sec"] else "") if x) or "0"


def taux_de(par, sect, zone):
    tz = (par.get("tz") or {}).get(str(zone or "0")) or {}
    if sect == "pri" and tz.get("p"):
        return tz["p"]
    if tz.get("d"):
        return tz["d"]
    if sect == "pri" and par.get("pri"):
        return par["pri"]
    return par.get("defaut") or [90, 90]


def lignes_cep(ecoles, par):
    """Ecoles primaires ayant des eleves au CM2 ou au CM1 : candidats prevus (modifiables) et prevision de l'an prochain."""
    out = []
    for e in sorted(ecoles, key=lambda x: (0 if x["sect"] == "pub" else 1, str(x.get("zone") or ""), x["nom"])):
        if e.get("niv") != "EP":
            continue
        d = e.get("ins") or {}
        cm2, cm1 = d.get("CM2") or [0, 0], d.get("CM1") or [0, 0]
        if cm2[0] + cm2[1] + cm1[0] + cm1[1] <= 0:
            continue
        o = (par.get("cep") or {}).get(e["k"]) or {}
        cg = entier(o["cg"]) if o.get("cg") not in (None, "") else cm2[0]
        cf = entier(o["cf"]) if o.get("cf") not in (None, "") else cm2[1]
        tg, tf = taux_de(par, e["sect"], e.get("zone"))
        out.append({"e": e, "cm2": cm2, "cm1": cm1, "cg": cg, "cf": cf, "tg": tg, "tf": tf,
                    "pg": round(cm1[0] * tg / 100.0), "pf": round(cm1[1] * tf / 100.0)})
    return out


def num_zone(nom, ordre):
    m = re.search(r"\d+", nom or "")
    if m:
        return int(m.group())
    m = re.search(r"\b(III|II|IV|I|V)\b", maj_txt(nom))
    if m:
        return {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}[m.group(1)]
    return ordre


# ======================================================================== enregistrement
def enregistrer(app, H):
    q, ex = H.q, H.ex
    H.schema(SCHEMA)

    def role_reel():
        return g.get("role_reel") or (g.user["role"] if g.get("user") else "")

    def garde():
        if not config.juridiction() or config.SECONDAIRE:
            abort(404)

    def contexte():
        a = request.values.get("annee") or J.annee()
        if not re.match(r"^\d{4}-\d{4}$", a):
            a = J.annee()
        if config.EDITION == "ddemp":
            liste = J.cs_liste()
            cid = request.values.get("cs") or ""
            cs = next((c for c in liste if str(c["id"]) == cid), liste[0] if liste else None)
        else:
            cs = J.cs_courante()
        if not cs:
            abort(404)
        return a, cs

    def zones_cs(cs_id):
        return [dict(z, num=num_zone(z["nom"], i + 1)) for i, z in enumerate(J.zones(cs_id))]

    def zone_de_num(cs_id, n):
        for z in zones_cs(cs_id):
            if z["num"] == n:
                return z["id"]
        return None

    def ma_zone(cs_id):
        """Zone du CP connecte (identifiant -> zone defini ici, sinon nom du CP de la zone). None : toutes les zones."""
        if role_reel() != "cp":
            return None
        r = q("SELECT zone_id FROM jur_stats_cp WHERE user_id=?", (g.user["id"],), un=True)
        if r:
            return r["zone_id"]
        nu = nk(g.user["nom"])
        for z in zones_cs(cs_id):
            if nu and nk(z.get("cp_nom")) == nu:
                return z["id"]
        return None

    def charger(cs_id, a):
        out = {}
        for r in q("SELECT cle, zone_id, donnees FROM jur_stats_ecoles WHERE cs_id=? AND annee=?", (cs_id, a)):
            d = json.loads(r["donnees"])
            d["k"] = r["cle"]
            d["zone_id"] = r["zone_id"]
            out[r["cle"]] = d
        return out

    def sauver(cs_id, a, d, zone_id):
        d = {k: v for k, v in d.items() if k not in ("zone_id",)}
        ex("INSERT OR REPLACE INTO jur_stats_ecoles (cs_id, annee, cle, zone_id, donnees, maj) VALUES (?,?,?,?,?,?)",
           (cs_id, a, d["k"], zone_id, json.dumps(d, ensure_ascii=False), H.maintenant()))

    def params(cs_id, a):
        r = q("SELECT donnees FROM jur_stats_params WHERE cs_id=? AND annee=? AND cle='p'", (cs_id, a), un=True)
        p = json.loads(r["donnees"]) if r else {}
        p.setdefault("defaut", [90, 90])
        p.setdefault("pri", None)
        p.setdefault("tz", {})
        p.setdefault("cep", {})
        return p

    def sauver_params(cs_id, a, p):
        ex("INSERT OR REPLACE INTO jur_stats_params (cs_id, annee, cle, donnees, maj) VALUES (?,?,?,?,?)",
           (cs_id, a, "p", json.dumps(p, ensure_ascii=False), H.maintenant()))

    def peut_ecrire():
        return H.peut("jur_stats_cs")

    def visibles(tous, zid):
        return [e for e in tous.values() if not zid or e.get("zone_id") == zid]

    # ------------------------------------------------------------------ tableaux (meme source : ecran, Excel, PDF, Word)
    def libzone(zid, zs):
        z = next((x for x in zs if x["id"] == zid), None)
        return z["nom"] if z else "Sans zone"

    def spec_bilan(ecoles, titre):
        rows = []
        for lib, niv, sect in (("Écoles primaires publiques", "EP", "pub"), ("Écoles primaires privées", "EP", "pri"),
                               ("Écoles maternelles publiques", "EM", "pub"), ("Écoles maternelles privées", "EM", "pri")):
            T = totaux([e for e in ecoles if e["niv"] == niv and e["sect"] == sect])
            rows.append(("", [lib, T["n"], T["cla"] or "", T["sec"] or "", T["G"], T["F"], T["T"], fp(pct(T["F"], T["T"])), T["ens"] or "",
                              fd(T["T"] / (T["cla"] + T["sec"]) if T["cla"] + T["sec"] else None)]))
        T = totaux(ecoles)
        rows.append(("tot", ["TOTAL", T["n"], T["cla"], T["sec"], T["G"], T["F"], T["T"], fp(pct(T["F"], T["T"])), T["ens"] or "",
                             fd(T["T"] / (T["cla"] + T["sec"]) if T["cla"] + T["sec"] else None)]))
        return {"titre": titre, "note": "Classes = écoles primaires ; sections = écoles maternelles (comptées à part, jamais additionnées aux classes). "
                "Les classes du privé sont estimées (un cours renseigné = une classe) lorsque le fichier ne les donne pas.",
                "head": ["Catégorie", "Écoles", "Classes (primaire)", "Sections (maternelle)", "Garçons", "Filles", "Total", "% filles",
                         "Enseignants", "Apprenants par classe ou section"], "rows": rows}

    def spec_cours(ecoles, titre):
        rows = []
        for niv, nivs in (("EP", CLS), ("EM", EMS)):
            L = [e for e in ecoles if e["niv"] == niv]
            if not L:
                continue
            T = totaux(L)
            for l in nivs:
                g, f = T["cls"][l]
                rows.append(("", [("Primaire" if niv == "EP" else "Maternelle"), LIB[l], g, f, g + f]))
        return {"titre": titre, "head": ["Cycle", "Cours", "Garçons", "Filles", "Total"], "rows": rows}

    def spec_zones(ecoles, zs, titre):
        rows = []
        ids = [z["id"] for z in zs] + [None]
        for zid in ids:
            L = [e for e in ecoles if e.get("zone_id") == zid]
            if not L:
                continue
            P, V = totaux([e for e in L if e["sect"] == "pub"]), totaux([e for e in L if e["sect"] == "pri"])
            T = totaux(L)
            rows.append(("", [libzone(zid, zs), P["n"], V["n"], T["cla"], T["sec"], P["T"], V["T"], T["G"], T["F"], T["T"],
                              fp(pct(V["T"], T["T"])), T["ens"] or ""]))
        T = totaux(ecoles)
        P, V = totaux([e for e in ecoles if e["sect"] == "pub"]), totaux([e for e in ecoles if e["sect"] == "pri"])
        rows.append(("tot", ["TOTAL CS", P["n"], V["n"], T["cla"], T["sec"], P["T"], V["T"], T["G"], T["F"], T["T"],
                             fp(pct(V["T"], T["T"])), T["ens"] or ""]))
        return {"titre": titre, "note": "Chaque zone a ses données : le CP ne voit que sa zone, le CCS voit toutes les zones et le total de la circonscription.",
                "head": ["Zone", "Écoles publiques", "Écoles privées", "Classes (primaire)", "Sections (maternelle)", "Apprenants public",
                         "Apprenants privé", "Garçons", "Filles", "Total", "Part du privé", "Enseignants"], "rows": rows}

    def lignes_ecole(e, zs):
        d = e.get("ins") or {}
        g, f = effectif(e)
        n, est = classes_ouvertes(e)
        en = enseignants(e)
        row = [e["k"], e["nom"], e["niv"], SECT[e["sect"]], libzone(e.get("zone_id"), zs), n if n else "", en["h"] or "", en["f"] or ""]
        for l in CLS + EMS:
            v = d.get(l)
            row += [v[0] if v else "", v[1] if v else ""]
        return row

    ENT_ECOLE = ["Code", "École", "Type", "Secteur", "Zone", "Classes ou sections", "Enseignants H", "Enseignants F"] + \
        [f"{LIB[l]} {s}" for l in CLS + EMS for s in ("G", "F")]

    def spec_ecoles(ecoles, zs, titre):
        rows = []
        for e in sorted(ecoles, key=lambda x: (x["niv"], x["sect"], str(libzone(x.get("zone_id"), zs)), x["nom"])):
            g, f = effectif(e)
            n, est = classes_ouvertes(e)
            en = enseignants(e)
            rows.append(("", [e["nom"], e["niv"], SECT[e["sect"]], libzone(e.get("zone_id"), zs), (str(n) + (" *" if est else "")) if n else "",
                              g, f, g + f, en["t"] or ""]))
        return {"titre": titre, "note": "* classes estimées.", "head": ["École", "Type", "Secteur", "Zone", "Classes ou sections", "Garçons",
                                                                         "Filles", "Total", "Enseignants"], "rows": rows}

    def spec_cep27(L, titre):
        rows = []
        for l in L:
            rows.append(("", [l["e"]["nom"], SECT[l["e"]["sect"]], l["cg"], l["cf"], l["cg"] + l["cf"]]))
        tg, tf = sum(l["cg"] for l in L), sum(l["cf"] for l in L)
        rows.append(("tot", ["TOTAL", "", tg, tf, tg + tf]))
        return {"titre": titre, "note": "Candidats prévus = effectif du CM2 de l'année (modifiable école par école).",
                "head": ["École", "Secteur", "Garçons", "Filles", "Total"], "rows": rows}

    def spec_cep28(L, titre):
        rows = []
        for l in L:
            rows.append(("", [l["e"]["nom"], SECT[l["e"]["sect"]], l["cm1"][0], l["cm1"][1], l["cm1"][0] + l["cm1"][1],
                              l["tg"], l["tf"], l["pg"], l["pf"], l["pg"] + l["pf"]]))
        m1g, m1f = sum(l["cm1"][0] for l in L), sum(l["cm1"][1] for l in L)
        pg, pf = sum(l["pg"] for l in L), sum(l["pf"] for l in L)
        rows.append(("tot", ["TOTAL", "", m1g, m1f, m1g + m1f, fp(pct(pg, m1g)), fp(pct(pf, m1f)), pg, pf, pg + pf]))
        return {"titre": titre, "note": "Effectif prévu = effectif du CM1 par sexe x taux de passage (taux du public et du privé modifiables).",
                "head": ["École", "Secteur", "CM1 G", "CM1 F", "CM1 T", "Taux G (%)", "Taux F (%)", "Prévus G", "Prévus F", "Prévus T"], "rows": rows}

    def construire(onglet, a, cs, zid):
        zs = zones_cs(cs["id"])
        tous = charger(cs["id"], a)
        par = params(cs["id"], a)
        E = visibles(tous, zid)
        lib = (libzone(zid, zs) if zid else f"CS de {cs['nom']}")
        if onglet == "pub":
            L = [e for e in E if e["sect"] == "pub"]
            return [spec_bilan(L, f"Public – synthèse – {lib}"), spec_cours(L, "Public – effectifs par cours"), spec_zones(L, zs, "Public – par zone")]
        if onglet == "pri":
            L = [e for e in E if e["sect"] == "pri"]
            return [spec_bilan(L, f"Privé – synthèse – {lib}"), spec_cours(L, "Privé – effectifs par cours"), spec_zones(L, zs, "Privé – par zone")]
        if onglet == "zones":
            return [spec_zones(E, zs, f"Effectifs par zone pédagogique – {lib}")]
        if onglet == "ecoles":
            return [spec_ecoles(E, zs, f"Écoles – {lib}")]
        if onglet == "classes":
            sp = spec_bilan(E, f"Classes (primaire) et sections (maternelle) – {lib}")
            return [sp, spec_zones(E, zs, "Classes et sections par zone")]
        if onglet == "cep27":
            return [spec_cep27(lignes_cep(E, par), f"CEP de juin {a[-4:]} – candidats prévus – {lib}")]
        if onglet == "cep28":
            return [spec_cep28(lignes_cep(E, par), f"Prévision du CEP de juin {int(a[-4:]) + 1} – {lib}")]
        return [spec_bilan(E, f"Bilan de la circonscription – {lib}"), spec_cours(E, "Effectifs par cours"),
                spec_zones(E, zs, "Par zone pédagogique")]

    def contexte_zone(cs):
        """(zone du CP ou None, zone choisie dans le filtre par le CCS)."""
        mz = ma_zone(cs["id"])
        if mz:
            return mz
        z = request.values.get("zone", type=int)
        return z or None

    # ------------------------------------------------------------------ pages
    @app.route("/juridiction/statistiques-cs")
    @H.connexion_requise("jur_stats_cs")
    def jur_stats_cs():
        garde()
        a, cs = contexte()
        onglet = request.args.get("onglet") or "circ"
        if onglet not in {k for k, _ in ONGLETS}:
            onglet = "circ"
        mz = ma_zone(cs["id"])
        zid = contexte_zone(cs)
        zs = zones_cs(cs["id"])
        tous = charger(cs["id"], a)
        par = params(cs["id"], a)
        specs = [] if onglet == "io" else construire(onglet, a, cs, zid)
        E = visibles(tous, zid)
        cep = lignes_cep(E, par) if onglet == "cep27" else []
        tg, tf = taux_de(par, "pub", zid and next((z["num"] for z in zs if z["id"] == zid), None))
        vg, vf = taux_de(par, "pri", zid and next((z["num"] for z in zs if z["id"] == zid), None))
        cps = q("SELECT u.id, u.nom, u.identifiant, c.zone_id FROM utilisateurs u LEFT JOIN jur_stats_cp c ON c.user_id=u.id "
                "WHERE u.role='cp' AND u.actif=1 ORDER BY u.nom") if onglet == "io" and not mz and peut_ecrire() else []
        return render_template("jur_stats_cs.html", a=a, cs=cs, onglet=onglet, onglets=ONGLETS, specs=specs, zs=zs, zid=zid, mz=mz,
                               nb=len(tous), nb_vis=len(E), cep=cep, ecrire=peut_ecrire(), DDEMP=config.EDITION == "ddemp",
                               cs_liste=J.cs_liste(), annees=sorted(set(J.annees()) | {a}, reverse=True), taux=(tg, tf, vg, vf),
                               cps=cps, libzone=libzone(zid, zs) if zid else f"CS de {cs['nom']}", seed=os.path.exists(SEED))

    def retour(a, cs, onglet, zid=None):
        return redirect(url_for("jur_stats_cs", annee=a, cs=cs["id"] if config.EDITION == "ddemp" else None, onglet=onglet, zone=zid))

    def ecrire_requis():
        if not peut_ecrire():
            abort(403)

    @app.route("/juridiction/statistiques-cs/charger", methods=["POST"])
    @H.connexion_requise("jur_stats_cs")
    def jur_stats_cs_charger():
        garde()
        ecrire_requis()
        a, cs = contexte()
        if ma_zone(cs["id"]) or role_reel() == "cp":
            abort(403)
        try:
            with open(SEED, encoding="utf-8") as fh:
                src = json.load(fh)["ecoles"]
        except OSError:
            flash("Les données de Pobè ne sont pas disponibles dans cette installation.", "danger")
            return retour(a, cs, "io")
        n = 0
        for k, e in src.items():
            e = dict(e)
            zid = zone_de_num(cs["id"], entier(e.get("zone")))
            e.pop("zone_id", None)
            sauver(cs["id"], a, e, zid)
            n += 1
        H.journal("stats_cs_charger", f"{n} écoles {a}")
        flash(f"{n} écoles chargées (points des apprenants et du personnel 2026-2027 de la CS de Pobè).", "success")
        return retour(a, cs, "circ")

    @app.route("/juridiction/statistiques-cs/taux", methods=["POST"])
    @H.connexion_requise("jur_stats_cs")
    def jur_stats_cs_taux():
        garde()
        ecrire_requis()
        a, cs = contexte()
        mz = ma_zone(cs["id"])
        zid = mz or request.form.get("zone", type=int)
        par = params(cs["id"], a)

        def duo(g, f):
            x, y = request.form.get(g, ""), request.form.get(f, "")
            return [min(100, entier(x)), min(100, entier(y))] if x != "" and y != "" else None
        pub, pri = duo("tg", "tf"), duo("vg", "vf")
        if zid:
            z = next((z for z in zones_cs(cs["id"]) if z["id"] == zid), None)
            if z:
                par["tz"][str(z["num"])] = {"d": pub, "p": pri}
        else:
            if pub:
                par["defaut"] = pub
            par["pri"] = pri
        sauver_params(cs["id"], a, par)
        flash("Taux de passage enregistrés.", "success")
        return retour(a, cs, "cep28", zid if not mz else None)

    @app.route("/juridiction/statistiques-cs/cep", methods=["POST"])
    @H.connexion_requise("jur_stats_cs")
    def jur_stats_cs_cep():
        garde()
        ecrire_requis()
        a, cs = contexte()
        mz = ma_zone(cs["id"])
        zid = mz or request.form.get("zone", type=int)
        par = params(cs["id"], a)
        tous = visibles(charger(cs["id"], a), zid)
        ok = {e["k"] for e in tous}
        for k in ok:
            g, f = request.form.get("g:" + k, ""), request.form.get("f:" + k, "")
            if g == "" and f == "":
                par["cep"].pop(k, None)
            else:
                par["cep"][k] = {"cg": entier(g), "cf": entier(f)}
        sauver_params(cs["id"], a, par)
        flash("Candidats prévus enregistrés.", "success")
        return retour(a, cs, "cep27", zid if not mz else None)

    @app.route("/juridiction/statistiques-cs/cp", methods=["POST"])
    @H.connexion_requise("jur_stats_cs")
    def jur_stats_cs_cp():
        garde()
        ecrire_requis()
        a, cs = contexte()
        if role_reel() == "cp":
            abort(403)
        zones_ok = {z["id"] for z in zones_cs(cs["id"])}
        for u in q("SELECT id FROM utilisateurs WHERE role='cp'"):
            z = request.form.get(f"cp{u['id']}", type=int)
            if z in zones_ok:
                ex("INSERT OR REPLACE INTO jur_stats_cp (user_id, zone_id) VALUES (?,?)", (u["id"], z))
            else:
                ex("DELETE FROM jur_stats_cp WHERE user_id=?", (u["id"],))
        flash("Zone de chaque conseiller pédagogique enregistrée.", "success")
        return retour(a, cs, "io")

    # ------------------------------------------------------------------ import Excel
    def lire_excel(fichier):
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(fichier.read()), data_only=True, read_only=True)
        ws = wb[wb.sheetnames[0]]
        lignes = [list(r) for r in ws.iter_rows(values_only=True)]
        for i, r in enumerate(lignes):
            cles = [nk(c) for c in r]
            if "ECOLE" in cles and any(c in cles for c in ("TYPE", "SECTEUR", "ZONE")):
                return cles, lignes[i + 1:]
        raise ValueError("Colonnes « École », « Type », « Secteur » et « Zone » introuvables : utilisez l'export « Par école ».")

    @app.route("/juridiction/statistiques-cs/import", methods=["POST"])
    @H.connexion_requise("jur_stats_cs")
    def jur_stats_cs_import():
        garde()
        ecrire_requis()
        a, cs = contexte()
        mz = ma_zone(cs["id"])
        f = request.files.get("fichier")
        if not f or not f.filename.lower().endswith((".xlsx", ".xlsm")):
            flash("Choisissez un classeur Excel (.xlsx). Pour un PDF, convertissez-le d'abord en Excel (bouton ci-dessous).", "warning")
            return retour(a, cs, "io")
        try:
            cles, lignes = lire_excel(f)
        except Exception as exc:  # noqa: BLE001
            flash(str(exc) if isinstance(exc, ValueError) else "Fichier Excel illisible.", "danger")
            return retour(a, cs, "io")
        col = {c: i for i, c in enumerate(cles) if c and c not in ("",)}
        existants = charger(cs["id"], a)
        par_nom = {(nk(e["nom"]), e["sect"]): e for e in existants.values()}
        zs = zones_cs(cs["id"])
        zid_de = {nk(z["nom"]): z["id"] for z in zs}
        zid_de.update({str(z["num"]): z["id"] for z in zs})
        nouv = maj = ign = 0

        def cell(r, nom):
            i = col.get(nk(nom))
            return r[i] if i is not None and i < len(r) else None
        for r in lignes:
            nom = str(cell(r, "École") or "").strip()
            if not nom:
                continue
            sect = "pri" if nk(cell(r, "Secteur"))[:3] in ("PRI",) else "pub"
            niv = "EM" if nk(cell(r, "Type")) == "EM" or nk(nom).startswith("EM") and not nk(nom).startswith("EP") else "EP"
            zraw = cell(r, "Zone")
            zk = nk(zraw)
            zid = zid_de.get(zk) or zid_de.get(str(entier(zraw)))
            if mz and zid != mz:
                ign += 1                      # un CP ne charge que sa zone
                continue
            e = par_nom.get((nk(nom), sect))
            est_nouv = e is None
            if est_nouv:
                e = {"k": f"{sect}:{niv}:{nk(nom)}", "nom": nom, "sect": sect, "niv": niv, "ins": {}}
            e["niv"] = niv
            ins = {}
            for l in CLS + EMS:
                g, fe = cell(r, f"{LIB[l]} G"), cell(r, f"{LIB[l]} F")
                if (g not in (None, "")) or (fe not in (None, "")):
                    ins[l] = [entier(g), entier(fe)]
            if ins:
                e["ins"] = ins
            n = entier(cell(r, "Classes ou sections"))
            if n:
                e["cl"] = dict(e.get("cl") or {}, ouv=n)
            h, fm = cell(r, "Enseignants H"), cell(r, "Enseignants F")
            if h not in (None, "") or fm not in (None, ""):
                e["pr"] = [entier(h), entier(fm)]
                e.pop("per", None)
            sauver(cs["id"], a, e, zid or e.get("zone_id"))
            nouv += est_nouv
            maj += not est_nouv
        H.journal("stats_cs_import", f"{nouv} nouvelles, {maj} mises à jour")
        flash(f"Import terminé : {nouv} école(s) ajoutée(s), {maj} mise(s) à jour" + (f", {ign} ignorée(s) (autre zone)." if ign else "."), "success")
        return retour(a, cs, "ecoles")

    # ------------------------------------------------------------------ exports
    def corps_html(a, cs, specs):
        out = [f"<h1>Statistiques de la circonscription scolaire de {_html.escape(cs['nom'])} – {a}</h1>"]
        for sp in specs:
            out.append(f"<h2>{_html.escape(sp['titre'])}</h2><table border='1' cellpadding='3'><tr>" +
                       "".join(f"<th>{_html.escape(str(h))}</th>" for h in sp["head"]) + "</tr>")
            for s, row in sp["rows"]:
                b = ("<b>", "</b>") if s == "tot" else ("", "")
                out.append("<tr>" + "".join(f"<td>{b[0]}{_html.escape(str(v))}{b[1]}</td>" for v in row) + "</tr>")
            out.append("</table>")
            if sp.get("note"):
                out.append(f"<p><i>{_html.escape(sp['note'])}</i></p>")
        return "".join(out)

    @app.route("/juridiction/statistiques-cs/export.<fmt>")
    @H.connexion_requise("jur_stats_cs")
    def jur_stats_cs_export(fmt):
        garde()
        a, cs = contexte()
        onglet = request.args.get("onglet") or "circ"
        if onglet not in {k for k, _ in ONGLETS}:
            onglet = "circ"
        zid = contexte_zone(cs)
        zs = zones_cs(cs["id"])
        nom = f"statistiques_cs_{onglet}_{a}"
        if onglet == "io":
            onglet = "ecoles"
        if fmt == "xlsx" and onglet == "ecoles":
            E = sorted(visibles(charger(cs["id"], a), zid), key=lambda e: (e["niv"], e["sect"], e["nom"]))
            return H.xlsx.reponse_xlsx(nom + ".xlsx", ENT_ECOLE, [lignes_ecole(e, zs) for e in E], "Par école",
                                       [cs["nom"], f"Statistiques par école – {a}"])
        specs = construire(onglet, a, cs, zid)
        if fmt == "xlsx":
            feuilles = [(re.sub(r"[\[\]:*?/\\]", " ", sp["titre"])[:31], sp["head"], [r for _, r in sp["rows"]],
                         {"titre_haut": [cs["nom"], sp["titre"]]}) for sp in specs]
            return H.xlsx.reponse_classeur(nom + ".xlsx", feuilles)
        if fmt == "pdf":
            sp = specs[0]
            apres = []
            from reportlab.lib import colors
            from reportlab.platypus import Table, TableStyle
            for s2 in specs[1:]:
                tb = Table([[str(h) for h in s2["head"]]] + [[str(v) for v in r] for _, r in s2["rows"]], repeatRows=1)
                tb.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 7), ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9E4F2"))]))
                apres += [H.pdfs.paragraphe(s2["titre"], 9, gras=True), tb]
            rows = [r for _, r in sp["rows"]]
            tot = rows.pop() if sp["rows"] and sp["rows"][-1][0] == "tot" else None
            pdf = H.pdfs.document_tableau(sp["titre"], sp["head"], rows, sous_titre=f"Circonscription scolaire de {cs['nom']} – année {a}",
                                          paysage=True, taille=7, total=tot,
                                          apres=([H.pdfs.paragraphe(sp["note"], 7.5)] if sp.get("note") else []) + apres)
            return H.pdf_reponse(pdf, nom + ".pdf")
        if fmt == "docx":
            return H.reponse_docx(corps_html(a, cs, specs), nom + ".docx", "Statistiques de la CS")
        abort(404)
