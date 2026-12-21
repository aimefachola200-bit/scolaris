# -*- coding: utf-8 -*-
"""Bilan et perspectives de l'UP (GESCOL / SCOLARIS Circonscription et DDEMP).

  - suggestions d'animations pedagogiques d'apres les resultats par discipline des examens blancs du CEP des ecoles de l'UP
    (disciplines dont le taux de reussite est le plus faible) ; une suggestion peut etre programmee dans le tableau des UP ;
  - themes d'animation de l'annee suivante : liste modifiable, proposee d'apres les suggestions, PDF ;
  - resultats de fin d'annee : passage (saisi), examens blancs (calcules), CEP (repris des saisies de la circonscription),
    avec pourcentages par sexe et PDF.
Tables : jur_up_themes(up_id, annee, texte) ; jur_up_bilan(up_id, annee, cle, chiffres par sexe).
Routes : /juridiction/up/<id>/bilan, /bilan/themes, /bilan/passage, /bilan/programmer, /bilan/themes.pdf, /bilan/resultats.pdf.
"""
import json
import re
import unicodedata

from flask import abort, flash, redirect, render_template, request, url_for

import a_up as AU
import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS jur_up_themes (
    up_id INTEGER NOT NULL, annee TEXT NOT NULL, texte TEXT, maj TEXT, PRIMARY KEY (up_id, annee));
CREATE TABLE IF NOT EXISTS jur_up_bilan (
    up_id INTEGER NOT NULL, annee TEXT NOT NULL, cle TEXT NOT NULL,
    ins_g INTEGER, ins_f INTEGER, pre_g INTEGER, pre_f INTEGER, adm_g INTEGER, adm_f INTEGER, maj TEXT,
    PRIMARY KEY (up_id, annee, cle));
"""
CHAMPS = ("ins_g", "ins_f", "pre_g", "pre_f", "adm_g", "adm_f")

THEMES = [
    (r"franc|lecture|expression|redaction|dictee|grammaire|orthograph|conjug|vocab|ecrit|oral", [
        "Production d'écrits : de la phrase au texte, avec la grille critériée",
        "Lecture et compréhension de l'écrit : démarche d'une séquence",
        "Dictée : préparation, correction collective et remédiation orthographique"]),
    (r"math|calcul|geom|numer|probleme", [
        "Résolution de problèmes : démarche de la situation-problème",
        "Calcul mental et numération : consolider les acquis de base",
        "Géométrie et mesures : manipulation et construction de figures"]),
    (r"scientif|science|svt|\best\b|technolog", [
        "Éducation scientifique et technologique : démarche d'investigation",
        "Expérimentation avec le matériel local en EST"]),
    (r"social|histoire|geograph|civique|morale|\bes\b", [
        "Éducation sociale : morale, civisme, histoire et géographie par la stratégie d'enquête",
        "Évaluer en éducation sociale : situations et grilles"]),
    (r"anglais", ["Anglais au primaire : comprendre et parler à partir de situations simples"]),
    (r"\beps\b|sport|physique", ["EPS : déroulement d'une leçon (activités préparatoires, réalisation, retour au calme)"]),
    (r"\bart|dessin|musique|chant|plastique", ["Éducation artistique : chant, danse, dessin et travaux manuels avec le matériel local"]),
]


def norm(s):
    t = unicodedata.normalize("NFD", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn")).strip()


def themes_pour(matiere):
    n = norm(matiere)
    for motif, liste in THEMES:
        if re.search(motif, n):
            return list(liste)
    return [f"Remédiation en {matiere} : analyse des erreurs et exercices ciblés"]


def pourcent(n, d):
    return round(100.0 * n / d, 1) if d else None


def entier(v):
    try:
        x = int(str(v).strip())
    except (TypeError, ValueError):
        return None
    return x if x >= 0 else None


def suggestions(agregats):
    """agregats : [{matiere, ok, tot}] -> suggestions (taux < 60 %, sinon les trois plus faibles), plus faibles d'abord."""
    m = sorted((dict(a, taux=pourcent(a["ok"], a["tot"])) for a in agregats if a["tot"]), key=lambda a: a["taux"])
    liste = [a for a in m if a["taux"] < 60] or m[:3]
    return [{"matiere": a["matiere"], "taux": a["taux"], "theme": t} for a in liste for t in themes_pour(a["matiere"])]


def annee_suivante(a):
    m = re.match(r"^(\d{4})-(\d{4})$", a or "")
    return f"{int(m.group(1)) + 1}-{int(m.group(2)) + 1}" if m else ""


def ligne_pct(d):
    pg, pf, ag, af = (d.get(k) or 0 for k in ("pre_g", "pre_f", "adm_g", "adm_f"))
    return pourcent(ag, pg), pourcent(af, pf), pourcent(ag + af, pg + pf)


def enregistrer(app, H):
    q, ex = H.q, H.ex
    H.schema(SCHEMA)

    def up_ou_404(uid):
        if not config.juridiction():
            abort(404)
        r = q("SELECT u.*, c.nom cs_nom FROM jur_up u LEFT JOIN jur_cs c ON c.id=u.cs_id WHERE u.id=?", (uid,), un=True)
        if not r:
            abort(404)
        cc = H.jur_cs_courante() if config.EDITION == "cs" else None
        if cc and r["cs_id"] and r["cs_id"] != cc["id"]:
            abort(404)
        return r

    def annee_demandee(args):
        a = (args.get("annee") or "").strip()
        return a if AU.RE_ANNEE.match(a) else H.jur_annee()

    def ecoles_ids(uid):
        return [r["id"] for r in q("SELECT e.id FROM jur_ecoles e JOIN jur_up_ecoles l ON l.ecole_id=e.id "
                                   "WHERE l.up_id=? AND e.actif=1", (uid,))]

    # ------------------------------------------------------------------ donnees
    def blancs(uid, annee):
        """Examens blancs de l'annee : agregats par discipline et lignes de resultats (inscrits / presents / maitrise par sexe)."""
        import m_cep as MC
        ids = ecoles_ids(uid)
        agreg, lignes = {}, []
        if not ids:
            return [], lignes
        for s in q("SELECT * FROM jur_cep_blanc_sessions WHERE annee=? ORDER BY numero, id", (annee,)):
            sess = MC.session_dict(s)
            cands = [dict(r) for r in q("SELECT * FROM jur_cep_blanc_resultats WHERE session_id=? AND ecole_id IN (%s)"
                                        % ",".join("?" * len(ids)), (s["id"],) + tuple(ids))]
            if not cands:
                continue
            res = MC.resultats_blanc(sess, cands)
            st = MC.stats_blanc(res)
            for i, mat in enumerate(sess["mats"]):
                vals = [l["notes"][i] for l in res if i < len(l["notes"]) and l["notes"][i] is not None]
                a = agreg.setdefault(mat, {"matiere": mat, "ok": 0, "tot": 0})
                a["ok"] += sum(1 for v in vals if v >= 10)
                a["tot"] += len(vals)
            nom = sess.get("nom") or f"Examen blanc n° {sess['numero']}"
            lignes.append({"cle": f"blanc{s['id']}", "lib": nom, "auto": True,
                           "ins_g": st["inscrits"]["G"], "ins_f": st["inscrits"]["F"], "pre_g": st["presents"]["G"],
                           "pre_f": st["presents"]["F"], "adm_g": st["maitrise"]["G"], "adm_f": st["maitrise"]["F"]})
        return list(agreg.values()), lignes

    def cep(uid, annee):
        ids = ecoles_ids(uid)
        if not ids:
            return None
        rows = q("SELECT * FROM jur_cep_saisies WHERE annee=? AND ecole_id IN (%s)" % ",".join("?" * len(ids)), (annee,) + tuple(ids))
        if not rows:
            return None
        s = lambda k: sum(r[k] or 0 for r in rows)
        connu = any(r["admis_g"] is not None or r["admis_f"] is not None for r in rows)
        return {"cle": "cep", "lib": "CEP (résultats de la session)", "auto": True, "ins_g": s("candidats_g"), "ins_f": s("candidats_f"),
                "pre_g": s("candidats_g"), "pre_f": s("candidats_f"),
                "adm_g": s("admis_g") if connu else None, "adm_f": s("admis_f") if connu else None}

    def passage(uid, annee):
        r = q("SELECT * FROM jur_up_bilan WHERE up_id=? AND annee=? AND cle='passage'", (uid, annee), un=True)
        d = dict(r) if r else {k: None for k in CHAMPS}
        d.update({"cle": "passage", "lib": "Passage en classe supérieure (évaluation de fin d'année)", "auto": False})
        return d

    def tout(u, annee):
        agreg, lb = blancs(u["id"], annee)
        sg = suggestions(agreg)
        lignes = [passage(u["id"], annee)] + lb
        c = cep(u["id"], annee)
        if c:
            lignes.append(c)
        for l in lignes:
            l["pg"], l["pf"], l["pt"] = ligne_pct(l)
        r = q("SELECT texte FROM jur_up_themes WHERE up_id=? AND annee=?", (u["id"], annee), un=True)
        auto = "\n".join(dict.fromkeys(s["theme"] for s in sg))
        return sg, lignes, (r["texte"] if r and r["texte"] is not None else auto), auto, r is not None

    def saisie():
        return H.peut("jur_up")

    app.extensions["up_bilan_tout"] = tout   # utilise par a_up_bilan_cs (compilation pour la circonscription)

    # ------------------------------------------------------------------ pages
    @app.route("/juridiction/up/<int:uid>/bilan")
    @H.connexion_requise()
    def rup_bilan(uid):
        u = up_ou_404(uid)
        annee = annee_demandee(request.args)
        sg, lignes, texte, auto, _ = tout(u, annee)
        return render_template("jur_up_bilan.html", u=u, annee=annee, annee_suiv=annee_suivante(annee), sg=sg, lignes=lignes,
                               texte=texte, auto=auto, annees=H.jur_annees(), saisie=saisie(), pct=AU.pct)

    @app.route("/juridiction/up/<int:uid>/bilan/themes", methods=["POST"])
    @H.connexion_requise("jur_up")
    def rup_bilan_themes(uid):
        u = up_ou_404(uid)
        annee = annee_demandee(request.form)
        texte = "\n".join(t.strip() for t in (request.form.get("texte") or "").splitlines() if t.strip())[:6000]
        ex("INSERT INTO jur_up_themes (up_id, annee, texte, maj) VALUES (?,?,?,?) ON CONFLICT(up_id, annee) "
           "DO UPDATE SET texte=excluded.texte, maj=excluded.maj", (uid, annee, texte, H.maintenant()))
        H.journal("jur_up_themes", f"{u['nom']} {annee}")
        flash("Thèmes enregistrés.", "success")
        return redirect(url_for("rup_bilan", uid=uid, annee=annee))

    @app.route("/juridiction/up/<int:uid>/bilan/passage", methods=["POST"])
    @H.connexion_requise("jur_up")
    def rup_bilan_passage(uid):
        u = up_ou_404(uid)
        annee = annee_demandee(request.form)
        v = [entier(request.form.get(k)) for k in CHAMPS]
        ex("INSERT INTO jur_up_bilan (up_id, annee, cle, ins_g, ins_f, pre_g, pre_f, adm_g, adm_f, maj) VALUES (?,?,?,?,?,?,?,?,?,?) "
           "ON CONFLICT(up_id, annee, cle) DO UPDATE SET ins_g=excluded.ins_g, ins_f=excluded.ins_f, pre_g=excluded.pre_g, "
           "pre_f=excluded.pre_f, adm_g=excluded.adm_g, adm_f=excluded.adm_f, maj=excluded.maj",
           (uid, annee, "passage", *v, H.maintenant()))
        H.journal("jur_up_bilan", f"{u['nom']} {annee} passage")
        flash("Résultats du passage enregistrés.", "success")
        return redirect(url_for("rup_bilan", uid=uid, annee=annee))

    @app.route("/juridiction/up/<int:uid>/bilan/programmer", methods=["POST"])
    @H.connexion_requise("jur_up")
    def rup_bilan_programmer(uid):
        u = up_ou_404(uid)
        annee = annee_demandee(request.form)
        theme = (request.form.get("theme") or "").strip()[:250]
        if not theme:
            abort(400)
        if q("SELECT 1 FROM jur_up_activites WHERE up_id=? AND annee=? AND theme=?", (uid, annee, theme), un=True):
            flash("Ce thème est déjà dans le tableau des activités de l'UP.", "info")
        else:
            ex("INSERT INTO jur_up_activites (up_id, annee, date, theme, type, prevue, executee, observations, maj) "
               "VALUES (?,?,?,?,?,1,0,?,?)", (uid, annee, "", theme, AU.TYPES_ACTIVITE[0],
                                              "Suggérée d'après les résultats de l'année.", H.maintenant()))
            flash("Thème programmé : fixez la date dans les activités de l'UP.", "success")
        return redirect(url_for("rup_bilan", uid=uid, annee=annee))

    def infos_haut(u):
        s = H.jur_structure() or {}
        infos = [("DDEMP", s.get("departement") or "")]
        if config.EDITION == "cs":
            infos.append(("CS", s.get("cs") or ""))
        elif u["cs_nom"]:
            infos.append(("CS", u["cs_nom"]))
        return infos

    @app.route("/juridiction/up/<int:uid>/bilan/themes.pdf")
    @H.connexion_requise()
    def rup_bilan_themes_pdf(uid):
        u = up_ou_404(uid)
        annee = annee_demandee(request.args)
        _, _, texte, _, _ = tout(u, annee)
        liste = [t for t in texte.splitlines() if t.strip()]
        data = [[i, t] for i, t in enumerate(liste, 1)] or [["", "Aucun thème."]]
        pdf = H.pdfs.document_tableau(
            "THÈMES D'ANIMATION PÉDAGOGIQUE", ["N", "Thème"], data, taille=9, largeurs=[8, 150],
            sous_titre=f"{u['nom']} - année scolaire {annee_suivante(annee)}", infos_haut=infos_haut(u),
            signatures=[("LE RESPONSABLE DE L'UNITÉ PÉDAGOGIQUE", u["rup_nom"] or "", None, False)])
        return H.pdf_reponse(pdf, f"themes_up_{annee_suivante(annee)}.pdf")

    @app.route("/juridiction/up/<int:uid>/bilan/resultats.pdf")
    @H.connexion_requise()
    def rup_bilan_resultats_pdf(uid):
        u = up_ou_404(uid)
        annee = annee_demandee(request.args)
        _, lignes, _, _, _ = tout(u, annee)
        f = lambda v: "" if v is None else v
        cols = ["Évaluation", "Inscrits", "Présentés", "Admis", "Réussite G", "Réussite F", "Réussite"]
        data = [[l["lib"], (l["ins_g"] or 0) + (l["ins_f"] or 0), (l["pre_g"] or 0) + (l["pre_f"] or 0),
                 (l["adm_g"] or 0) + (l["adm_f"] or 0), AU.pct(l["pg"]), AU.pct(l["pf"]), AU.pct(l["pt"])] for l in lignes]
        pdf = H.pdfs.document_tableau(
            "BILAN DE FIN D'ANNÉE - RÉSULTATS", cols, data, taille=8.5, largeurs=[70, 18, 18, 18, 22, 22, 22],
            sous_titre=f"{u['nom']} - année scolaire {annee}", infos_haut=infos_haut(u),
            signatures=[("LE RESPONSABLE DE L'UNITÉ PÉDAGOGIQUE", u["rup_nom"] or "", None, False)],
            notes_bas=["Examens blancs : taux de maîtrise ; CEP : admis ÷ candidats ; passage : saisi par l'UP."])
        return H.pdf_reponse(pdf, f"bilan_fin_annee_up_{annee}.pdf")
