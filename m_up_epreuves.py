# -*- coding: utf-8 -*-
"""Epreuves de mon UP (GESCOL / SCOLARIS, editions ecole) : reception des epreuves retenues par l'unite pedagogique.

La circonscription remet a l'ecole un fichier « .epup » (voir a_up_epreuves_envoi). L'ecole l'importe ici ; les epreuves sont
rangees par cours et par evaluation, avec la date prevue par l'UP ; sujet, corrige et grille se lisent, s'impriment (PDF)
et se telechargent (Word). Une epreuve reimportee remplace la precedente.
Table : ecole_up_epreuves. Routes : /epreuves-up, /epreuves-up/importer, /epreuves-up/<id>.pdf|.docx, /epreuves-up/<id>/supprimer.
"""
import json
import re

from flask import abort, flash, redirect, render_template, request, url_for

import a_up_epreuves_envoi as EV
import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS ecole_up_epreuves (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ecole_id INTEGER NOT NULL DEFAULT 1, annee TEXT NOT NULL, up TEXT NOT NULL, cle TEXT NOT NULL,
    cours TEXT, evaluation TEXT, discipline TEXT, date_prevue TEXT, remarque TEXT, modifiee INTEGER DEFAULT 0, donnees TEXT NOT NULL,
    recu_le TEXT, UNIQUE (ecole_id, annee, up, cle));
"""
COURS = ["CI", "CP", "CE1", "CE2", "CM1", "CM2"]


def enregistrer(app, H):
    q, ex = H.q, H.ex
    H.schema(SCHEMA)

    def garde():
        if config.juridiction():
            abort(404)

    def eco():
        return H.eco()

    def annee_de(args):
        a = (args.get("annee") or "").strip()
        return a if re.match(r"^\d{4}-\d{4}$", a) else config.ANNEE_ACTIVE

    def partie():
        p = request.args.get("partie") or "sujet"
        if p not in ("sujet", "corrige", "grille"):
            abort(404)
        return p

    def epreuve(eid):
        r = q("SELECT * FROM ecole_up_epreuves WHERE id=? AND ecole_id=?", (eid, eco()), un=True)
        if not r:
            abort(404)
        d = json.loads(r["donnees"])
        ent = d.get("entete") if isinstance(d.get("entete"), dict) else {}
        if not ent.get("ecole"):
            ent["ecole"] = config.ECOLE.get("nom", "")
        d["entete"] = ent
        return r, d

    @app.route("/epreuves-up")
    @H.connexion_requise("epreuves")
    def epreuves_up():
        garde()
        a = annee_de(request.args)
        cours = request.args.get("cours") if request.args.get("cours") in COURS else ""
        rows = [dict(r) for r in q("SELECT id, annee, up, cle, cours, evaluation, discipline, date_prevue, remarque, modifiee, recu_le "
                                   "FROM ecole_up_epreuves WHERE ecole_id=? AND annee=? ORDER BY cours, date_prevue, evaluation, discipline",
                                   (eco(), a))]
        rows.sort(key=lambda r: (COURS.index(r["cours"]) if r["cours"] in COURS else 9, r["date_prevue"] or "9", r["evaluation"] or "", r["discipline"] or ""))
        nb = {c: sum(1 for r in rows if r["cours"] == c) for c in COURS}
        if cours:
            rows = [r for r in rows if r["cours"] == cours]
        annees = sorted({r["annee"] for r in q("SELECT DISTINCT annee FROM ecole_up_epreuves WHERE ecole_id=?", (eco(),))} | {a}, reverse=True)
        ups = sorted({r["up"] for r in rows})
        return render_template("epreuves_up.html", rows=rows, a=a, cours=cours, COURS=COURS, nb=nb, annees=annees, ups=ups,
                               peut_importer=H.peut("ecoles"))

    @app.route("/epreuves-up/importer", methods=["POST"])
    @H.connexion_requise("ecoles")
    def epreuves_up_importer():
        garde()
        f = request.files.get("fichier")
        if not f or not f.filename:
            flash("Choisissez le fichier .epup reçu de la circonscription.", "warning")
            return redirect(url_for("epreuves_up"))
        try:
            c = EV.depaqueter(f.read())
        except ValueError as exc:
            flash(str(exc), "danger")
            return redirect(url_for("epreuves_up"))
        a = c.get("annee") if re.match(r"^\d{4}-\d{4}$", str(c.get("annee"))) else config.ANNEE_ACTIVE
        up = str(c.get("up") or "UP")[:120]
        n = 0
        for e in c["epreuves"]:
            ex("INSERT OR REPLACE INTO ecole_up_epreuves (ecole_id, annee, up, cle, cours, evaluation, discipline, date_prevue, remarque, "
               "modifiee, donnees, recu_le) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
               (eco(), a, up, e["cle"], str(e.get("cours", ""))[:5], str(e.get("evaluation", ""))[:120], str(e.get("discipline", ""))[:120],
                str(e.get("date_prevue", ""))[:10], str(e.get("remarque", ""))[:300], 1 if e.get("modifiee") else 0,
                json.dumps(e["donnees"], ensure_ascii=False), H.maintenant()))
            n += 1
        H.journal("epreuves_up_import", f"{up} {a} : {n} épreuve(s)")
        flash(f"{n} épreuve(s) reçue(s) de {up} ({a}).", "success")
        return redirect(url_for("epreuves_up", annee=a))

    @app.route("/epreuves-up/<int:eid>.pdf")
    @H.connexion_requise("epreuves")
    def epreuves_up_pdf(eid):
        garde()
        r, d = epreuve(eid)
        return H.pdf_reponse(H.prep_pdf_epreuves([d], partie(), "auto"), f"epreuve_{r['cle']}_{partie()}.pdf")

    @app.route("/epreuves-up/<int:eid>.docx")
    @H.connexion_requise("epreuves")
    def epreuves_up_docx(eid):
        garde()
        r, d = epreuve(eid)
        return H.reponse_docx(H.prep_doc_epreuves([d], partie()), f"epreuve_{r['cle']}_{partie()}.docx", "Épreuve")

    @app.route("/epreuves-up/<int:eid>/supprimer", methods=["POST"])
    @H.connexion_requise("ecoles")
    def epreuves_up_supprimer(eid):
        garde()
        r, _ = epreuve(eid)
        ex("DELETE FROM ecole_up_epreuves WHERE id=?", (r["id"],))
        flash("Épreuve retirée.", "success")
        return redirect(url_for("epreuves_up", annee=r["annee"]))
