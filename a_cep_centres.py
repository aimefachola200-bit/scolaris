# -*- coding: utf-8 -*-
"""CEP : centres de composition, ecoles de provenance et recapitulatif des candidats (GESCOL / SCOLARIS, CS et DDEMP).

  - « Ecoles ayant le CM2 » : liste des ecoles de la circonscription qui ont des eleves de CM2 cette annee (effectifs transmis ou
    candidats du CEP), effectif de CM2 modifiable (motif), et centre de composition de l'ecole POUR CETTE SAISON ;
  - un onglet par centre : ecoles de provenance (ajout / retrait chaque saison), candidats officiels, handicapes, candidats libres,
    ayant compose et admis, par sexe (valeurs proposees d'apres le CM2 et les resultats du CEP des ecoles, modifiables) ;
  - recapitulatif par centre, avec le total de la circonscription (PDF paysage et Excel).
Tables : jur_cep_centres (liste des centres par CS et saison), jur_cep_provenance (une ligne par ecole et saison).
Routes : /juridiction/cep/centres, /centres/ecoles, /centres/centre, /centres.pdf|xlsx et les actions POST associees.
"""
import re

from flask import abort, flash, redirect, render_template, request, url_for

import a_cep as AC
import config
import jur_calc as JC
import m_juridiction as J

CENTRES_POBE = ["POBE-CENTRE", "POBE-NORD", "OKE-OLA", "OKE-ATA", "ONIGBOLO", "TOWE"]
SCHEMA = """
CREATE TABLE IF NOT EXISTS jur_cep_centres (
    cs_id INTEGER NOT NULL, annee TEXT NOT NULL, centre TEXT NOT NULL, ordre INTEGER DEFAULT 0,
    PRIMARY KEY (cs_id, annee, centre));
CREATE TABLE IF NOT EXISTS jur_cep_provenance (
    annee TEXT NOT NULL, ecole_id INTEGER NOT NULL, centre TEXT, cm2_g INTEGER, cm2_f INTEGER, motif TEXT,
    off_g INTEGER, off_f INTEGER, off_h INTEGER, lib_g INTEGER, lib_f INTEGER, lib_h INTEGER,
    comp_g INTEGER, comp_f INTEGER, adm_g INTEGER, adm_f INTEGER, maj TEXT,
    PRIMARY KEY (annee, ecole_id));
"""
RECAP = {}          # recap(annee, cs) expose pour les tests
CH_SAISIE = ("off_g", "off_f", "off_h", "lib_g", "lib_f", "lib_h", "comp_g", "comp_f", "adm_g", "adm_f")


def entier(v):
    try:
        x = int(str(v).strip())
    except (TypeError, ValueError):
        return None
    return x if x >= 0 else None


def n0(v):
    return v or 0


def pct(a, b):
    return round(100.0 * a / b, 1) if b else None


def total_vide():
    return {k: 0 for k in ("cm2_g", "cm2_f", "off_g", "off_f", "off_h", "lib_g", "lib_f", "lib_h", "comp_g", "comp_f", "adm_g", "adm_f")}


def completer(l):
    """Ajoute les totaux d'une ligne (ou d'un regroupement) : officiels + libres, par sexe, dont handicapes, taux."""
    l["off_t"] = n0(l["off_g"]) + n0(l["off_f"])
    l["lib_t"] = n0(l["lib_g"]) + n0(l["lib_f"])
    l["tot_g"] = n0(l["off_g"]) + n0(l["lib_g"])
    l["tot_f"] = n0(l["off_f"]) + n0(l["lib_f"])
    l["tot_t"] = l["tot_g"] + l["tot_f"]
    l["tot_h"] = n0(l["off_h"]) + n0(l["lib_h"])
    l["comp_t"] = n0(l["comp_g"]) + n0(l["comp_f"])
    l["adm_t"] = n0(l["adm_g"]) + n0(l["adm_f"])
    l["taux"] = pct(l["adm_t"], l["comp_t"])
    return l


def ajouter(t, l):
    for k in t:
        t[k] += n0(l.get(k))
    return t


def cellules(l):
    """Colonnes de chiffres du recapitulatif (identiques a l'ecran, au PDF et a l'Excel)."""
    return [l["off_g"], l["off_f"], l["off_t"], l["off_h"], l["lib_g"], l["lib_f"], l["lib_t"], l["lib_h"],
            l["tot_g"], l["tot_f"], l["tot_t"], l["tot_h"], l["comp_g"], l["comp_f"], l["comp_t"],
            l["adm_g"], l["adm_f"], l["adm_t"], l["taux"]]


def enregistrer(app, H):
    q, ex = H.q, H.ex
    H.schema(SCHEMA)

    def garde():
        if not config.juridiction() or config.SECONDAIRE:
            abort(404)

    def ecrire_requis():
        if not H.peut("jur_cep"):
            abort(403)

    def ddemp():
        return config.EDITION == "ddemp"

    def contexte():
        """Annee et CS de travail : la CS elle-meme, ou la CS choisie dans la DDEMP."""
        a = request.values.get("annee") or J.annee()
        if not re.match(r"^\d{4}-\d{4}$", a):
            a = J.annee()
        if ddemp():
            liste = J.cs_liste()
            cid = request.values.get("cs") or ""
            cs = next((c for c in liste if str(c["id"]) == cid), liste[0] if liste else None)
        else:
            cs = J.cs_courante()
        if not cs:
            abort(404)
        return a, cs

    def retour(a, cs, **extra):
        p = {"annee": a, **extra}
        if ddemp():
            p["cs"] = cs["id"]
        return redirect(url_for("jur_cep_centres", **p))

    # ------------------------------------------------------------------ donnees
    def centres_de(a, cs):
        rows = [r["centre"] for r in q("SELECT centre FROM jur_cep_centres WHERE cs_id=? AND annee=? ORDER BY ordre, centre", (cs["id"], a))]
        return rows

    def ecoles_cm2(a, cs):
        """Ecoles de la CS ayant des eleves de CM2 (ou deja affectees a un centre) : effectif auto, saisies, centre."""
        effs = J.sections("effectifs", a)
        st = AC.stats(a, cs["id"])["par_ecole"]
        pv = {r["ecole_id"]: dict(r) for r in q("SELECT * FROM jur_cep_provenance WHERE annee=?", (a,))}
        out = []
        for e in J.ecoles(cs_id=cs["id"]):
            if e["type"] != "EP":
                continue
            niv = JC.effectifs(effs.get(e["id"]))["par_niveau"].get("CM2") if effs.get(e["id"]) else None
            s = st.get(e["id"]) or {}
            auto = (niv[0], niv[1]) if niv else (n0(s.get("candidats_g")), n0(s.get("candidats_f")))
            p = pv.get(e["id"]) or {}
            if not (auto[0] + auto[1]) and not p.get("centre") and p.get("cm2_g") is None:
                continue
            cm2 = (p["cm2_g"] if p.get("cm2_g") is not None else auto[0], p["cm2_f"] if p.get("cm2_f") is not None else auto[1])
            l = total_vide()
            l.update(ecole_id=e["id"], nom=e["nom"], zone=e["zone_nom"] or "", centre=p.get("centre") or "", motif=p.get("motif") or "",
                     auto_g=auto[0], auto_f=auto[1], cm2_g=cm2[0], cm2_f=cm2[1], modif=(cm2 != auto),
                     saisi={k: p.get(k) for k in CH_SAISIE})
            for k in CH_SAISIE:                       # valeur effective : saisie, sinon proposee
                v = p.get(k)
                if v is None:
                    if k == "off_g": v = cm2[0]
                    elif k == "off_f": v = cm2[1]
                    elif k == "comp_g": v = s.get("candidats_g")
                    elif k == "comp_f": v = s.get("candidats_f")
                    elif k == "adm_g": v = s.get("admis_g")
                    elif k == "adm_f": v = s.get("admis_f")
                    else: v = 0
                l[k] = v
            l["propose"] = {k: p.get(k) is None for k in CH_SAISIE}
            completer(l)
            out.append(l)
        return out

    def recap(a, cs):
        centres = centres_de(a, cs)
        ecoles = ecoles_cm2(a, cs)
        groupes, glob = [], total_vide()
        noms = list(centres) + [c for c in dict.fromkeys(l["centre"] for l in ecoles if l["centre"]) if c not in centres]
        for c in noms:
            es = [l for l in ecoles if l["centre"] == c]
            t = total_vide()
            for l in es:
                ajouter(t, l)
            ajouter(glob, t)
            groupes.append({"centre": c, "ecoles": es, "t": completer(t)})
        sans = [l for l in ecoles if not l["centre"]]
        return {"annee": a, "cs": cs, "groupes": groupes, "total": completer(glob), "sans_centre": sans, "ecoles": ecoles,
                "centres": noms}

    RECAP["f"] = recap

    # ------------------------------------------------------------------ pages
    @app.route("/juridiction/cep/centres")
    @H.connexion_requise()
    def jur_cep_centres():
        garde()
        a, cs = contexte()
        r = recap(a, cs)
        onglet = request.args.get("onglet") or "recap"
        if onglet not in ("recap", "ecoles", "centres") and onglet not in r["centres"]:
            onglet = "recap"
        return render_template("jur_cep_centres.html", r=r, a=a, cs=cs, onglet=onglet, annees=sorted(set(J.annees()) | {a}, reverse=True),
                               cs_liste=J.cs_liste(), DDEMP=ddemp(), saisie=H.peut("jur_cep"), pct=AC.pct, cellules=cellules,
                               libres=[l for l in r["ecoles"] if l["centre"] != onglet and not l["centre"]],
                               CENTRES_POBE=CENTRES_POBE, session=AC.session_de(a))

    @app.route("/juridiction/cep/centres/centres", methods=["POST"])
    @H.connexion_requise("jur_cep")
    def jur_cep_centres_liste():
        garde()
        a, cs = contexte()
        act = request.form.get("action")
        if act == "pobe":
            n = 0
            for i, nom in enumerate(CENTRES_POBE, 1):
                if not q("SELECT 1 FROM jur_cep_centres WHERE cs_id=? AND annee=? AND centre=?", (cs["id"], a, nom), un=True):
                    ex("INSERT INTO jur_cep_centres (cs_id, annee, centre, ordre) VALUES (?,?,?,?)", (cs["id"], a, nom, i))
                    n += 1
            flash(f"{n} centre(s) de la CS de Pobè ajouté(s)." if n else "Les centres de la CS de Pobè sont déjà dans la liste.", "success")
        elif act == "ajouter":
            nom = re.sub(r"\s+", " ", (request.form.get("centre") or "").strip().upper())[:80]
            if nom and not q("SELECT 1 FROM jur_cep_centres WHERE cs_id=? AND annee=? AND centre=?", (cs["id"], a, nom), un=True):
                m = q("SELECT COALESCE(MAX(ordre),0)+1 n FROM jur_cep_centres WHERE cs_id=? AND annee=?", (cs["id"], a), un=True)["n"]
                ex("INSERT INTO jur_cep_centres (cs_id, annee, centre, ordre) VALUES (?,?,?,?)", (cs["id"], a, nom, m))
                flash("Centre ajouté.", "success")
        elif act == "supprimer":
            nom = request.form.get("centre") or ""
            ex("UPDATE jur_cep_provenance SET centre='' WHERE annee=? AND centre=? AND ecole_id IN (SELECT id FROM jur_ecoles WHERE cs_id=?)",
               (a, nom, cs["id"]))
            ex("DELETE FROM jur_cep_centres WHERE cs_id=? AND annee=? AND centre=?", (cs["id"], a, nom))
            flash("Centre supprimé ; ses écoles de provenance sont à réaffecter.", "success")
        elif act == "reprendre":
            prec = f"{int(a[:4]) - 1}-{int(a[5:]) - 1}"
            n = 0
            for r in q("SELECT centre, ordre FROM jur_cep_centres WHERE cs_id=? AND annee=?", (cs["id"], prec)):
                if not q("SELECT 1 FROM jur_cep_centres WHERE cs_id=? AND annee=? AND centre=?", (cs["id"], a, r["centre"]), un=True):
                    ex("INSERT INTO jur_cep_centres (cs_id, annee, centre, ordre) VALUES (?,?,?,?)", (cs["id"], a, r["centre"], r["ordre"]))
                    n += 1
            flash(f"{n} centre(s) repris de la saison précédente (les écoles de provenance sont à refaire).", "success")
        H.journal("jur_cep_centres", f"{a} {act}")
        return retour(a, cs, onglet="centres")

    def maj_prov(a, eid, **vals):
        if not q("SELECT 1 FROM jur_cep_provenance WHERE annee=? AND ecole_id=?", (a, eid), un=True):
            ex("INSERT INTO jur_cep_provenance (annee, ecole_id) VALUES (?,?)", (a, eid))
        cols = ", ".join(f"{k}=?" for k in vals)
        ex(f"UPDATE jur_cep_provenance SET {cols}, maj=? WHERE annee=? AND ecole_id=?", (*vals.values(), H.maintenant(), a, eid))

    def ecole_de_la_cs(eid, cs):
        e = J.ecole(eid)
        if not e or e["cs_id"] != cs["id"]:
            abort(404)
        return e

    @app.route("/juridiction/cep/centres/ecoles", methods=["POST"])
    @H.connexion_requise("jur_cep")
    def jur_cep_centres_ecoles():
        """Onglet « Ecoles ayant le CM2 » : effectif de CM2 modifiable (avec motif) et centre de chaque ecole."""
        garde()
        a, cs = contexte()
        centres = set(centres_de(a, cs))
        n = 0
        for l in ecoles_cm2(a, cs):
            eid = l["ecole_id"]
            g, f = entier(request.form.get(f"g_{eid}")), entier(request.form.get(f"f_{eid}"))
            centre = (request.form.get(f"c_{eid}") or "").strip()
            if centre and centre not in centres:
                centre = ""
            vals = {"centre": centre, "motif": (request.form.get(f"m_{eid}") or "").strip()[:200]}
            vals["cm2_g"] = None if g is None or g == l["auto_g"] else g
            vals["cm2_f"] = None if f is None or f == l["auto_f"] else f
            maj_prov(a, eid, **vals)
            n += 1
        H.journal("jur_cep_centres", f"{a} ecoles CM2 {n}")
        flash("Écoles de provenance et effectifs de CM2 enregistrés.", "success")
        return retour(a, cs, onglet="ecoles")

    @app.route("/juridiction/cep/centres/centre", methods=["POST"])
    @H.connexion_requise("jur_cep")
    def jur_cep_centres_centre():
        """Onglet d'un centre : ajout / retrait d'une ecole de provenance, saisie des candidats de chaque ecole."""
        garde()
        a, cs = contexte()
        centre = request.form.get("centre") or ""
        if centre not in centres_de(a, cs):
            abort(404)
        act = request.form.get("action")
        if act == "ajouter":
            e = ecole_de_la_cs(entier(request.form.get("ecole")) or 0, cs)
            maj_prov(a, e["id"], centre=centre)
            flash(f"{e['nom']} ajoutée au centre {centre}.", "success")
        elif act == "retirer":
            e = ecole_de_la_cs(entier(request.form.get("ecole")) or 0, cs)
            maj_prov(a, e["id"], centre="")
            flash(f"{e['nom']} retirée du centre {centre}.", "success")
        elif act == "reinit":
            e = ecole_de_la_cs(entier(request.form.get("ecole")) or 0, cs)
            maj_prov(a, e["id"], **{k: None for k in CH_SAISIE})
            flash("Valeurs reprises du CM2 et des résultats du CEP de l'école.", "success")
        else:
            n = 0
            for l in ecoles_cm2(a, cs):
                if l["centre"] != centre:
                    continue
                vals = {}
                for k in CH_SAISIE:
                    v = entier(request.form.get(f"{k}_{l['ecole_id']}"))
                    defaut = l[k] if l["propose"][k] else None
                    vals[k] = None if (v is None or (l["propose"][k] and v == defaut)) else v
                maj_prov(a, l["ecole_id"], **vals)
                n += 1
            flash(f"Centre {centre} : {n} école(s) enregistrée(s).", "success")
        H.journal("jur_cep_centres", f"{a} {centre} {act or 'saisie'}")
        return retour(a, cs, onglet=centre)

    # ------------------------------------------------------------------ exports
    def lignes_export(r):
        corps, surl = [], {}
        for g in r["groupes"]:
            surl[len(corps)] = "#D9E4F2"
            corps.append([g["centre"]] + [None] * 19)
            for l in g["ecoles"]:
                        corps.append([l["nom"]] + cellules(l))
            surl[len(corps)] = "#EEF3FA"
            corps.append(["Total " + g["centre"]] + cellules(g["t"]))
        return corps, surl

    def entete_pdf(cs):
        s = J.structure() or {}
        return [("DDEMP", s.get("departement") or ""), ("CS", cs["nom"])]

    @app.route("/juridiction/cep/centres.pdf")
    @H.connexion_requise()
    def jur_cep_centres_pdf():
        garde()
        a, cs = contexte()
        r = recap(a, cs)
        corps, surl = lignes_export(r)
        fmt = lambda row: [("" if v is None else (AC.pct(v) if isinstance(v, float) else v)) for v in row]
        corps = [[row[0]] + fmt(row[1:]) if any(v is not None for v in row[1:]) else [row[0]] + [""] * 19 for row in corps]
        cols = [["École de provenance / centre", "Candidats officiels", None, None, None, "Candidats libres", None, None, None,
                 "Total présentés (officiels + libres)", None, None, None, "Ont composé", None, None, "Admis", None, None, "% admis"],
                ["^"] + ["G", "F", "T", "H"] * 3 + ["G", "F", "T"] * 2 + ["^"]]
        tot = ["TOTAL CIRCONSCRIPTION"] + fmt(cellules(r["total"]))
        pdf = H.pdfs.document_tableau(
            f"RÉCAPITULATIF DES CANDIDATS AU CEP PAR CENTRE DE COMPOSITION – {AC.session_de(a)}", cols, corps,
            sous_titre=f"Circonscription scolaire de {cs['nom']} – année scolaire {a}", infos_haut=entete_pdf(cs),
            largeurs=[52] + [9] * 19, paysage=True, taille=6.5, total=tot, surlignes=surl,
            apres=[H.pdfs.paragraphe("G = garçons ; F = filles ; T = total ; H = dont handicapés. Officiels : élèves de CM2 des écoles de "
                                     "provenance du centre ; libres : candidats libres.", 7.5)])
        return H.pdf_reponse(pdf, f"centres_cep_{a}.pdf")

    @app.route("/juridiction/cep/centres.xlsx")
    @H.connexion_requise()
    def jur_cep_centres_xlsx():
        garde()
        a, cs = contexte()
        r = recap(a, cs)
        ent = ["École de provenance / centre"] + [f"{b} {s}" for b in ("Officiels", "Libres", "Total") for s in ("G", "F", "T", "H")] + \
              ["Composé G", "Composé F", "Composé T", "Admis G", "Admis F", "Admis T", "% admis"]
        corps = []
        for g in r["groupes"]:
            corps.append([g["centre"]] + [""] * 19)
            corps += [[l["nom"]] + cellules(l) for l in g["ecoles"]]
            corps.append(["Total " + g["centre"]] + cellules(g["t"]))
        corps.append(["TOTAL CIRCONSCRIPTION"] + cellules(r["total"]))
        return H.xlsx.reponse_xlsx(f"centres_cep_{a}.xlsx", ent, corps, "Centres CEP",
                                   [cs["nom"], f"Récapitulatif des candidats au CEP par centre - {AC.session_de(a)}"])
