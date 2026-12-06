# -*- coding: utf-8 -*-
"""v2.9.31 — Première connexion : chaque utilisateur d'une application nationale indique son département, sa circonscription
scolaire (CS), sa commune et son périmètre (école, enseignant, circonscription, département). L'application l'identifie alors
tout de suite dans sa circonscription : les documents, l'annuaire et les synchronisations s'y rattachent.

Données : liste officielle (static/referentiel_ecoles.json : 12 départements, 118 circonscriptions). Enregistrées dans
``parametres`` (loc_departement, loc_cs, loc_commune, loc_perimetre, loc_ecole, loc_ok) et recopiées dans la fiche de l'école
quand elle est vide. Page : /ma-localisation (modifiable à tout moment)."""
import json
import os
from flask import flash, g, redirect, render_template, request, session, url_for

import referentiel_ecoles as RE

PERIMETRES = [("ecole", "Mon école (directeur, directrice, enseignant(e) d'une école)"),
              ("enseignant", "Enseignant(e) personnel(le), sans école enregistrée"),
              ("cs", "Ma circonscription scolaire (chef de circonscription, conseiller pédagogique)"),
              ("ddemp", "Mon département (direction départementale)")]
LIBRES = ("static", "login", "logout", "mon_compte", "ma_localisation", "ma_localisation_passer")


def arbre():
    """{département: {circonscription: [communes]}} d'après la liste officielle."""
    d = RE.donnees()
    cs = d["cs"]
    out = {}
    for dep, communes in d["d"]:
        out[dep] = {}
        for c in communes:
            for i in d["co"].get("%s|%s" % (dep, c[0]), []):
                out[dep].setdefault(cs[i], []).append(c[0])
    # circonscriptions absentes de la table des communes : rattachées par leurs écoles, sinon par la ressemblance du nom
    placees = {c for m in out.values() for c in m}
    for i, nom in enumerate(cs):
        if nom in placees:
            continue
        cible = None
        for dep, communes in d["d"]:
            for c in communes:
                if any(e[3] == i for z in c[1] for e in z[1]):
                    cible = (dep, c[0])
        if not cible:
            racine = nom.split()[0].replace("-", "")[:4].lower()
            for dep, communes in d["d"]:
                for c in communes:
                    if c[0].replace("-", "").lower().startswith(racine):
                        cible = (dep, c[0])
        if cible:
            out[cible[0]].setdefault(nom, []).append(cible[1])
    return {k: {c: sorted(set(v)) for c, v in sorted(m.items())} for k, m in sorted(out.items())}


def valide(dep, cs, commune=""):
    a = arbre()
    return dep in a and cs in a[dep] and (not commune or commune in a[dep][cs])


def enregistrer(app, H):
    q, ex = H.q, H.ex

    def lire(cle):
        r = q("SELECT valeur FROM parametres WHERE cle=?", (cle,), un=True)
        return r["valeur"] if r else ""

    def ecrire(cle, val):
        ex("INSERT INTO parametres (cle, valeur) VALUES (?,?) ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur", (cle, val))

    def localisation():
        return {k: lire("loc_" + k) for k in ("departement", "cs", "commune", "perimetre", "ecole", "ok")}

    app.jinja_env.globals["ma_localisation"] = localisation

    @app.before_request
    def exiger_localisation():
        if (app.testing and not app.config.get("LOC_FORCE")) or request.endpoint in LIBRES or request.endpoint is None or request.method != "GET":
            return None
        if request.path != "/" or session.get("loc_demande"):      # une seule invitation, au premier écran après la connexion
            return None
        if any(k.endswith("_SANS_PRECHARGEMENT") for k in os.environ) and not app.config.get("LOC_FORCE"):   # tests automatiques
            return None
        if not getattr(g, "user", None) or g.user["doit_changer_mdp"] or lire("loc_ok"):
            return None
        try:
            e = q("SELECT departement, cs FROM ecoles ORDER BY id LIMIT 1", un=True)
        except Exception:  # noqa: BLE001
            e = None
        if e and e["departement"] and e["cs"]:               # installation déjà identifiée : rien à demander
            ecrire("loc_ok", "1")
            return None
        session["loc_demande"] = True
        return redirect(url_for("ma_localisation", suivant=request.path))

    @app.route("/ma-localisation", methods=["GET", "POST"])
    @H.connexion_requise()
    def ma_localisation():
        a = arbre()
        if request.method == "POST":
            dep, cs = request.form.get("departement", ""), request.form.get("cs", "")
            commune, per = request.form.get("commune", ""), request.form.get("perimetre", "ecole")
            if per == "ddemp" and dep in a:
                cs = ""
            elif not valide(dep, cs, commune):
                flash("Choisissez un département, puis une circonscription de la liste.", "danger")
                return redirect(url_for("ma_localisation"))
            for k, v in (("departement", dep), ("cs", cs), ("commune", commune), ("perimetre", per),
                         ("ecole", request.form.get("ecole", "").strip()[:120]), ("ok", "1")):
                ecrire("loc_" + k, v)
            e = q("SELECT id, departement, cs, commune FROM ecoles ORDER BY id LIMIT 1", un=True)
            if e and per in ("ecole", "enseignant"):
                ex("UPDATE ecoles SET departement=COALESCE(NULLIF(departement,''),?), cs=COALESCE(NULLIF(cs,''),?), "
                   "commune=COALESCE(NULLIF(commune,''),?) WHERE id=?", (dep, cs, commune, e["id"]))
            flash("Votre circonscription est enregistrée : %s%s." % (cs or "tout le département", " — " + dep), "success")
            suivant = request.args.get("suivant", "")
            return redirect(suivant if suivant.startswith("/") and not suivant.startswith("//") else url_for("accueil"))
        return render_template("ma_localisation.html", arbre_json=json.dumps(a, ensure_ascii=False), loc=localisation(),
                               perimetres=PERIMETRES)

    @app.route("/ma-localisation/passer", methods=["POST"])
    @H.connexion_requise()
    def ma_localisation_passer():
        ecrire("loc_ok", "passe")
        return redirect(url_for("accueil"))
