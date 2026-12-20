# -*- coding: utf-8 -*-
"""Espace du RUP (responsable d'unite pedagogique) des applications GESCOL / SCOLARIS Circonscription (CS) et DDEMP.

Chaine : ecole -> UP -> CS -> DDEMP. Ce module complete a_up (UP, RUP, activites) avec :
  - le rattachement des ecoles a une UP (table jur_up_ecoles) ;
  - la liste des membres de l'UP, remplie automatiquement d'apres le personnel transmis par les ecoles
    (directeurs, adjoints, enseignants), avec leur fonction et leur ecole de provenance ;
  - les seances d'animation pedagogique avec emargement : liste pre-remplie et modifiable, presents, absents avec motif,
    absents sans motif, signature a l'ecran (tablette, telephone Android), observations du RUP, signature du RUP ;
  - le pourcentage de participation de chaque membre sur l'annee ;
  - le PDF d'emargement et le PDF de participation.
Une seance enregistree alimente automatiquement l'activite correspondante du tableau des UP (prevue, executee,
participants, taux de participation).

Tables : jur_up_ecoles(up_id, ecole_id) ; jur_up_seances ; jur_up_presences.
Routes (sous /juridiction/up) : /<id>/ecoles, /<id>/seances, /<id>/seances/nouvelle, /seances/<sid>, /seances/<sid>/supprimer,
/seances/<sid>.pdf, /<id>/participation, /<id>/participation.pdf.
"""
import base64
import html as html_mod
import io
import json
import re
import unicodedata

from flask import abort, flash, redirect, render_template, request, url_for

import a_up as AU
import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS jur_up_ecoles (
    up_id INTEGER NOT NULL, ecole_id INTEGER NOT NULL, PRIMARY KEY (up_id, ecole_id));
CREATE INDEX IF NOT EXISTS i_jur_up_ecoles_e ON jur_up_ecoles(ecole_id);
CREATE TABLE IF NOT EXISTS jur_up_seances (
    id INTEGER PRIMARY KEY AUTOINCREMENT, up_id INTEGER NOT NULL, annee TEXT NOT NULL,
    date TEXT, theme TEXT, type TEXT, lieu TEXT, obs_rup TEXT, signature_rup TEXT, activite_id INTEGER, maj TEXT);
CREATE INDEX IF NOT EXISTS i_jur_up_seances ON jur_up_seances(up_id, annee);
CREATE TABLE IF NOT EXISTS jur_up_presences (
    seance_id INTEGER NOT NULL, rang INTEGER NOT NULL, cle TEXT, nom TEXT, fonction TEXT, ecole TEXT,
    statut TEXT DEFAULT 'present', motif TEXT, signature TEXT, PRIMARY KEY (seance_id, rang));
CREATE TABLE IF NOT EXISTS jur_up_epreuves (
    up_id INTEGER NOT NULL, annee TEXT NOT NULL, cle TEXT NOT NULL, statut TEXT DEFAULT 'proposee',
    date_prevue TEXT, remarque TEXT, donnees TEXT, maj TEXT, PRIMARY KEY (up_id, annee, cle));
"""

STATUTS = {"present": "Présent(e)", "absent_motive": "Absent(e) avec motif", "absent_sans": "Absent(e) sans motif"}
ROLES_MEMBRES = ("directeur", "adjoint", "enseignant")
LIB_ROLE = {"directeur": "Directeur", "adjoint": "Adjoint", "enseignant": "Enseignant"}
MAX_SIGNATURE = 250000
STATUTS_EP = {"proposee": "Proposée", "retenue": "Retenue par l'UP", "ecartee": "Écartée"}
RE_CLE_EP = re.compile(r"^(CI|CP|CE1|CE2|CM1|CM2)-([A-Z]{1,2}\d|FA)-(comp|expr|math|est|es|ea|eps|dictee)$")


def norm(s):
    t = unicodedata.normalize("NFD", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn")).strip()


def pourcent(n, d):
    return round(100.0 * n / d, 1) if d else None


def signature_valide(v):
    v = str(v or "")
    return v if v.startswith("data:image/png;base64,") and len(v) <= MAX_SIGNATURE else ""


def calcul_participation(lignes):
    """lignes : [(cle, statut)] sur l'ensemble des seances -> {cle: {seances, presents, motives, sans, pct}}."""
    out = {}
    for cle, st in lignes:
        d = out.setdefault(cle, {"seances": 0, "presents": 0, "motives": 0, "sans": 0})
        d["seances"] += 1
        if st == "present":
            d["presents"] += 1
        elif st == "absent_motive":
            d["motives"] += 1
        else:
            d["sans"] += 1
    for d in out.values():
        d["pct"] = pourcent(d["presents"], d["seances"])
    return out


def enregistrer(app, H):
    q, ex = H.q, H.ex
    H.schema(SCHEMA)

    def juridiction_ou_404():
        if not config.juridiction():
            abort(404)

    def up_ou_404(uid):
        r = q("SELECT u.*, c.nom cs_nom, z.nom zone_nom FROM jur_up u LEFT JOIN jur_cs c ON c.id=u.cs_id "
              "LEFT JOIN jur_zones z ON z.id=u.zone_id WHERE u.id=?", (uid,), un=True)
        if not r:
            abort(404)
        cc = H.jur_cs_courante() if config.EDITION == "cs" else None
        if cc and r["cs_id"] and r["cs_id"] != cc["id"]:
            abort(404)
        return r

    def seance_ou_404(sid):
        s = q("SELECT * FROM jur_up_seances WHERE id=?", (sid,), un=True)
        if not s:
            abort(404)
        return s, up_ou_404(s["up_id"])

    def annee_demandee(args):
        a = (args.get("annee") or "").strip()
        return a if AU.RE_ANNEE.match(a) else H.jur_annee()

    def saisie():
        return H.peut("jur_up")

    # ------------------------------------------------------------------ membres (auto)
    def membres(up, annee):
        """Personnel transmis par les ecoles de l'UP (derniere annee disponible <= annee demandee)."""
        ecoles = q("SELECT e.id, e.nom FROM jur_ecoles e JOIN jur_up_ecoles l ON l.ecole_id=e.id "
                   "WHERE l.up_id=? AND e.actif=1 ORDER BY e.nom", (up["id"],))
        out, vus = [], set()
        rup, corup = norm(up["rup_nom"]), norm(up["corup_nom"])
        for e in ecoles:
            r = q("SELECT donnees FROM jur_sections WHERE ecole_id=? AND section='personnel' AND annee<=? "
                  "ORDER BY annee DESC LIMIT 1", (e["id"], annee), un=True)
            if not r:
                continue
            try:
                liste = json.loads(r["donnees"])
            except ValueError:
                continue
            if isinstance(liste, dict):
                liste = liste.get("personnel") or liste.get("personnes") or []
            for p in liste if isinstance(liste, list) else []:
                if not isinstance(p, dict) or p.get("actif") in (False, 0, "0"):
                    continue
                role = (p.get("role") or "").lower()
                if role and role not in ROLES_MEMBRES:
                    continue
                nom = " ".join(x for x in (str(p.get("nom") or "").strip().upper(), str(p.get("prenoms") or "").strip()) if x)
                if not nom:
                    continue
                ident = norm(p.get("nip") or p.get("matricule") or nom)
                cle = f"{e['id']}|{ident}"
                if cle in vus:
                    continue
                vus.add(cle)
                fonction = (p.get("fonction") or LIB_ROLE.get(role) or "Enseignant").strip()
                n = norm(nom)
                if rup and (n in rup or rup in n):
                    fonction = "RUP - " + fonction
                elif corup and (n in corup or corup in n):
                    fonction = "Co-RUP - " + fonction
                out.append({"cle": cle, "nom": nom, "fonction": fonction, "ecole": e["nom"],
                            "tel": p.get("telephone") or "", "statut": "present", "motif": "", "signature": ""})
        out.sort(key=lambda m: (norm(m["nom"]), m["ecole"]))
        return out

    # ------------------------------------------------------------------ ecoles de l'UP
    @app.route("/juridiction/up/<int:uid>/ecoles", methods=["GET", "POST"])
    @H.connexion_requise()
    def rup_ecoles(uid):
        juridiction_ou_404()
        u = up_ou_404(uid)
        if request.method == "POST":
            if not saisie():
                abort(403)
            ids = []
            for x in request.form.getlist("ecole"):
                if x.isdigit():
                    ids.append(int(x))
            ex("DELETE FROM jur_up_ecoles WHERE up_id=?", (uid,))
            for eid in dict.fromkeys(ids):
                ex("DELETE FROM jur_up_ecoles WHERE ecole_id=?", (eid,))
                ex("INSERT INTO jur_up_ecoles (up_id, ecole_id) VALUES (?,?)", (uid, eid))
            ex("UPDATE jur_up SET nb_ecoles=?, maj=? WHERE id=?", (len(set(ids)), H.maintenant(), uid))
            H.journal("jur_up_ecoles", f"{u['nom']} : {len(set(ids))} ecole(s)")
            flash("Écoles de l'unité pédagogique enregistrées.", "success")
            return redirect(url_for("rup_ecoles", uid=uid))
        sql = ("SELECT e.id, e.nom, e.type, e.secteur, e.commune, l.up_id, u2.nom up_nom FROM jur_ecoles e "
               "LEFT JOIN jur_up_ecoles l ON l.ecole_id=e.id LEFT JOIN jur_up u2 ON u2.id=l.up_id WHERE e.actif=1")
        args = []
        if u["cs_id"]:
            sql += " AND (e.cs_id=? OR e.cs_id IS NULL)"
            args.append(u["cs_id"])
        ecoles = q(sql + " ORDER BY e.nom", tuple(args))
        return render_template("jur_up_ecoles.html", u=u, ecoles=ecoles, saisie=saisie(), annee=annee_demandee(request.args))

    # ------------------------------------------------------------------ seances
    def charger_presences(sid):
        return [dict(r) for r in q("SELECT * FROM jur_up_presences WHERE seance_id=? ORDER BY rang", (sid,))]

    def stats(pres):
        n = len(pres)
        p = sum(1 for x in pres if x["statut"] == "present")
        m = sum(1 for x in pres if x["statut"] == "absent_motive")
        return {"total": n, "presents": p, "motives": m, "sans": n - p - m, "pct": pourcent(p, n)}

    @app.route("/juridiction/up/<int:uid>/seances")
    @H.connexion_requise()
    def rup_seances(uid):
        juridiction_ou_404()
        u = up_ou_404(uid)
        annee = annee_demandee(request.args)
        lignes = []
        for s in q("SELECT * FROM jur_up_seances WHERE up_id=? AND annee=? ORDER BY date, id", (uid, annee)):
            d = dict(s)
            d["st"] = stats(charger_presences(s["id"]))
            lignes.append(d)
        annees = sorted({r["annee"] for r in q("SELECT DISTINCT annee FROM jur_up_seances WHERE up_id=?", (uid,))} | {annee},
                        reverse=True)
        return render_template("jur_up_seances.html", u=u, seances=lignes, annee=annee, annees=annees, saisie=saisie(),
                               date_fr=AU.date_fr, pct=AU.pct)

    def lire_seance(form, annee):
        date_ = AU.lire_date(form.get("date"))
        err = []
        if not date_:
            err.append("La date de la séance est obligatoire.")
        theme = (form.get("theme") or "").strip()[:250]
        if not theme:
            err.append("Le thème est obligatoire.")
        pres = []
        noms, cles = form.getlist("nom"), form.getlist("cle")
        fonc, eco = form.getlist("fonction"), form.getlist("ecole")
        sts, mot, sig = form.getlist("statut"), form.getlist("motif"), form.getlist("sig")
        for i, nom in enumerate(noms):
            nom = nom.strip()[:150]
            if not nom:
                continue
            st = sts[i] if i < len(sts) and sts[i] in STATUTS else "present"
            m = (mot[i] if i < len(mot) else "").strip()[:200]
            pres.append({"cle": (cles[i] if i < len(cles) else "")[:120] or "x|" + norm(nom),
                         "nom": nom, "fonction": (fonc[i] if i < len(fonc) else "").strip()[:120],
                         "ecole": (eco[i] if i < len(eco) else "").strip()[:150], "statut": st,
                         "motif": m if st == "absent_motive" else "",
                         "signature": signature_valide(sig[i] if i < len(sig) else "") if st == "present" else ""})
        if not pres:
            err.append("La liste d'émargement est vide.")
        for p in pres:
            if p["statut"] == "absent_motive" and not p["motif"]:
                err.append(f"Motif manquant pour {p['nom']} (ou choisissez : absent sans motif).")
        d = {"date": date_.isoformat() if date_ else "", "annee": AU.annee_de(date_) if date_ else annee, "theme": theme,
             "type": (form.get("type") or AU.TYPES_ACTIVITE[0]).strip()[:60], "lieu": (form.get("lieu") or "").strip()[:150],
             "obs_rup": (form.get("obs_rup") or "").strip()[:3000], "signature_rup": signature_valide(form.get("sig_rup"))}
        return d, pres, err

    def ecrire_seance(u, sid, d, pres):
        st = stats(pres)
        champs_act = (d["annee"], d["date"], d["theme"], d["type"], st["presents"], st["pct"], d["obs_rup"])
        s = q("SELECT activite_id FROM jur_up_seances WHERE id=?", (sid,), un=True) if sid else None
        aid = s["activite_id"] if s else None
        if aid and q("SELECT 1 FROM jur_up_activites WHERE id=?", (aid,), un=True):
            ex("UPDATE jur_up_activites SET annee=?, date=?, theme=?, type=?, prevue=1, executee=1, participants=?, "
               "taux_participation=?, observations=?, maj=? WHERE id=?", champs_act + (H.maintenant(), aid))
        else:
            aid = ex("INSERT INTO jur_up_activites (up_id, annee, date, theme, type, prevue, executee, participants, "
                     "taux_participation, observations, maj) VALUES (?,?,?,?,?,1,1,?,?,?,?)",
                     (u["id"],) + champs_act + (H.maintenant(),))
        vals = (d["annee"], d["date"], d["theme"], d["type"], d["lieu"], d["obs_rup"], d["signature_rup"], aid, H.maintenant())
        if sid:
            ex("UPDATE jur_up_seances SET annee=?, date=?, theme=?, type=?, lieu=?, obs_rup=?, signature_rup=?, activite_id=?, "
               "maj=? WHERE id=?", vals + (sid,))
            ex("DELETE FROM jur_up_presences WHERE seance_id=?", (sid,))
        else:
            sid = ex("INSERT INTO jur_up_seances (up_id, annee, date, theme, type, lieu, obs_rup, signature_rup, activite_id, maj) "
                     "VALUES (?,?,?,?,?,?,?,?,?,?)", (u["id"],) + vals)
        for i, p in enumerate(pres):
            ex("INSERT INTO jur_up_presences (seance_id, rang, cle, nom, fonction, ecole, statut, motif, signature) "
               "VALUES (?,?,?,?,?,?,?,?,?)", (sid, i, p["cle"], p["nom"], p["fonction"], p["ecole"], p["statut"], p["motif"],
                                              p["signature"]))
        return sid

    @app.route("/juridiction/up/<int:uid>/seances/nouvelle", methods=["GET", "POST"])
    @app.route("/juridiction/up/seances/<int:sid>", methods=["GET", "POST"])
    @H.connexion_requise()
    def rup_seance_form(uid=None, sid=None):
        juridiction_ou_404()
        s, pres = None, None
        if sid:
            s, u = seance_ou_404(sid)
        else:
            u = up_ou_404(uid)
        annee = (s["annee"] if s else annee_demandee(request.args))
        if request.method == "POST":
            if not saisie():
                abort(403)
            d, p, err = lire_seance(request.form, annee)
            if err:
                for m in err:
                    flash(m, "danger")
                v = dict(request.form.items())
                return render_template("jur_up_seance_form.html", u=u, s=s, v=v, pres=p, annee=annee, TYPES=AU.TYPES_ACTIVITE,
                                       STATUTS=STATUTS, saisie=True, st=stats(p), sig_rup=d["signature_rup"]), 400
            sid = ecrire_seance(u, sid, d, p)
            H.journal("jur_up_seance", f"{sid} {u['nom']} {d['date']} {d['theme']}")
            flash("Séance et émargement enregistrés.", "success")
            return redirect(url_for("rup_seance_form", sid=sid))
        if s:
            pres = charger_presences(sid)
            v = dict(s)
        else:
            pres = membres(u, annee)
            v = {"date": "", "theme": "", "type": AU.TYPES_ACTIVITE[0], "lieu": u["ecole_siege"] or "", "obs_rup": ""}
        return render_template("jur_up_seance_form.html", u=u, s=s, v=v, pres=pres, annee=annee, TYPES=AU.TYPES_ACTIVITE,
                               STATUTS=STATUTS, saisie=saisie(), st=stats(pres), sig_rup=(s or {}).get("signature_rup") or "")

    @app.route("/juridiction/up/seances/<int:sid>/supprimer", methods=["POST"])
    @H.connexion_requise("jur_up")
    def rup_seance_supprimer(sid):
        juridiction_ou_404()
        s, u = seance_ou_404(sid)
        ex("DELETE FROM jur_up_presences WHERE seance_id=?", (sid,))
        ex("DELETE FROM jur_up_seances WHERE id=?", (sid,))
        if s["activite_id"]:
            ex("DELETE FROM jur_up_activites WHERE id=?", (s["activite_id"],))
        H.journal("jur_up_seance_suppression", f"{sid} {u['nom']} {s['date']}")
        flash("Séance supprimée.", "warning")
        return redirect(url_for("rup_seances", uid=u["id"], annee=s["annee"]))

    def en_tete_infos(u):
        s = H.jur_structure() or {}
        infos = [("DDEMP", s.get("departement") or "")]
        if config.EDITION == "cs":
            infos.append(("CS", s.get("cs") or ""))
        elif u["cs_nom"]:
            infos.append(("CS", u["cs_nom"]))
        return infos

    def image_cellule(data_url, larg=26, haut=10):
        from reportlab.lib.units import mm
        from reportlab.platypus import Image
        try:
            octets = base64.b64decode(data_url.split(",", 1)[1])
            return Image(io.BytesIO(octets), width=larg * mm, height=haut * mm, kind="proportional")
        except Exception:  # noqa: BLE001
            return ""

    def paragraphe_texte(P, titre, texte):
        t = html_mod.escape(texte or "").replace("\n", "<br/>")
        return [P.paragraphe(titre, 9.5, True, espace=6), P.paragraphe(t or "-", 8.5, False, espace=2)]

    @app.route("/juridiction/up/seances/<int:sid>.pdf")
    @H.connexion_requise()
    def rup_seance_pdf(sid):
        juridiction_ou_404()
        s, u = seance_ou_404(sid)
        pres = charger_presences(sid)
        st = stats(pres)
        P = H.pdfs
        cols = ["N", "Nom et prenoms", "Fonction", "École de provenance", "Présence", "Motif de l'absence", "Signature"]
        rows = []
        for i, p in enumerate(pres, 1):
            rows.append([i, p["nom"], p["fonction"], p["ecole"], STATUTS[p["statut"]], p["motif"] or "",
                         image_cellule(p["signature"]) if p["signature"] else ""])
        titre_rup = "LE RESPONSABLE DE L'UNITÉ PÉDAGOGIQUE"
        pdf = P.document_tableau(
            "LISTE D'ÉMARGEMENT – ANIMATION PÉDAGOGIQUE", cols, rows, paysage=True, taille=7.5,
            largeurs=[5, 34, 24, 32, 16, 28, 26],
            sous_titre=f"{u['nom']} - année scolaire {s['annee']}",
            infos=[("Thème", s["theme"]), ("Date", AU.date_fr(s["date"])), ("Lieu", s["lieu"] or ""),
                   ("Type", s["type"] or ""), ("Présents", f"{st['presents']} / {st['total']}"),
                   ("Participation", AU.pct(st["pct"])), ("Absents avec motif", st["motives"]),
                   ("Absents sans motif", st["sans"]), ("Zone pédagogique", u["zone_nom"] or "")],
            infos_haut=en_tete_infos(u),
            apres=paragraphe_texte(P, "Observations du RUP", s["obs_rup"]),
            signatures=[(titre_rup, u["rup_nom"] or "", P.image_data_url(s["signature_rup"]), False)])
        H.journal("jur_up_seance_pdf", f"{sid}")
        return H.pdf_reponse(pdf, f"emargement_up_{sid}.pdf")

    # ------------------------------------------------------------------ participation
    def tableau_participation(u, annee):
        seances = q("SELECT id FROM jur_up_seances WHERE up_id=? AND annee=?", (u["id"], annee))
        ids = [s["id"] for s in seances]
        info, lignes = {}, []
        for sid in ids:
            for p in charger_presences(sid):
                lignes.append((p["cle"], p["statut"]))
                info.setdefault(p["cle"], p)
        cal = calcul_participation(lignes)
        for m in membres(u, annee):            # membres sans seance : 0 / 0
            info.setdefault(m["cle"], m)
        rows = []
        for cle, p in info.items():
            d = cal.get(cle) or {"seances": 0, "presents": 0, "motives": 0, "sans": 0, "pct": None}
            rows.append({"cle": cle, "nom": p["nom"], "fonction": p["fonction"], "ecole": p["ecole"], **d})
        rows.sort(key=lambda r: (norm(r["nom"])))
        tp = sum(r["presents"] for r in rows)
        tt = sum(r["seances"] for r in rows)
        return rows, len(ids), pourcent(tp, tt)

    @app.route("/juridiction/up/<int:uid>/participation")
    @H.connexion_requise()
    def rup_participation(uid):
        juridiction_ou_404()
        u = up_ou_404(uid)
        annee = annee_demandee(request.args)
        rows, ns, glob = tableau_participation(u, annee)
        return render_template("jur_up_participation.html", u=u, rows=rows, ns=ns, glob=glob, annee=annee,
                               annees=H.jur_annees(), pct=AU.pct)

    @app.route("/juridiction/up/<int:uid>/participation.pdf")
    @H.connexion_requise()
    def rup_participation_pdf(uid):
        juridiction_ou_404()
        u = up_ou_404(uid)
        annee = annee_demandee(request.args)
        rows, ns, glob = tableau_participation(u, annee)
        P = H.pdfs
        cols = ["N", "Nom et prenoms", "Fonction", "École", "Séances", "Présences", "Abs. motivées", "Abs. sans motif", "Participation"]
        data = [[i, r["nom"], r["fonction"], r["ecole"], r["seances"], r["presents"], r["motives"], r["sans"], AU.pct(r["pct"])]
                for i, r in enumerate(rows, 1)] or [["", "Aucun membre.", "", "", "", "", "", "", ""]]
        pdf = P.document_tableau(
            "PARTICIPATION AUX ANIMATIONS PÉDAGOGIQUES", cols, data, paysage=True, taille=7.5,
            largeurs=[5, 36, 26, 34, 10, 11, 12, 13, 13], sous_titre=f"{u['nom']} - année scolaire {annee}",
            infos=[("Séances tenues", ns), ("Membres", len(rows)), ("Participation moyenne", AU.pct(glob))],
            infos_haut=en_tete_infos(u),
            signatures=[("LE RESPONSABLE DE L'UNITÉ PÉDAGOGIQUE", u["rup_nom"] or "", None, False)],
            notes_bas=["Participation = nombre de présences ÷ nombre de séances tenues dans l'année."])
        return H.pdf_reponse(pdf, f"participation_up_{annee}.pdf")


    # ================================================================== épreuves proposées par l'UP (format APC de la banque)
    def banque():
        import banque_epreuves as B
        return B

    def cle_ep(cle):
        B = banque()
        m = RE_CLE_EP.match(cle or "")
        if not m or m.group(2) not in B.PER:
            abort(404)
        cours, per, code = m.groups()
        if per not in [p[0] for p in B.periodes_du_cours(cours)] or code not in [e["code"] for e in B.organigramme(cours, B.PER[per][2])]:
            abort(404)
        return cours, per, code

    def donnees_ep(uid, annee, cle, original=False):
        """Épreuve de la banque (générée d'après la planification annuelle) ou version modifiée par l'UP."""
        cle_ep(cle)
        if not original:
            r = q("SELECT donnees FROM jur_up_epreuves WHERE up_id=? AND annee=? AND cle=?", (uid, annee, cle), un=True)
            if r and r["donnees"]:
                d = json.loads(r["donnees"])
                d["_origine"] = "modifiee"
                return d
        if not hasattr(H, "prep_ep_originale"):
            abort(404)
        d = H.prep_ep_originale(cle)
        d["_origine"] = "banque"
        return d

    def etat_ep(uid, annee):
        return {r["cle"]: dict(r) for r in q("SELECT * FROM jur_up_epreuves WHERE up_id=? AND annee=?", (uid, annee))}

    @app.route("/juridiction/up/<int:uid>/epreuves")
    @H.connexion_requise()
    def rup_epreuves(uid):
        juridiction_ou_404()
        u = up_ou_404(uid)
        B = banque()
        annee = annee_demandee(request.args)
        cours = request.args.get("cours") if request.args.get("cours") in B.COURS else "CM2"
        typ = request.args.get("type") if request.args.get("type") in B.TYPES else ""
        etat = etat_ep(uid, annee)
        lignes = []
        for p in B.periodes_du_cours(cours):
            if typ and p[2] != typ:
                continue
            eps = []
            for e in B.organigramme(cours, p[2]):
                cle = f"{cours}-{p[0]}-{e['code']}"
                eps.append({"cle": cle, "discipline": e["discipline"], "duree": e.get("duree"), "etat": etat.get(cle) or {}})
            lignes.append({"periode": p, "epreuves": eps})
        return render_template("jur_up_epreuves.html", u=u, annee=annee, cours=cours, typ=typ, lignes=lignes, COURS=B.COURS,
                               TYPES=B.TYPES, STATUTS_EP=STATUTS_EP, saisie=saisie(), MENTION=B.MENTION,
                               dispo=hasattr(H, "prep_ep_originale"))

    @app.route("/juridiction/up/<int:uid>/epreuves/statuts", methods=["POST"])
    @H.connexion_requise("jur_up")
    def rup_epreuves_statuts(uid):
        juridiction_ou_404()
        u = up_ou_404(uid)
        annee = annee_demandee(request.form)
        cles, sts = request.form.getlist("cle"), request.form.getlist("statut")
        dts, rqs = request.form.getlist("date"), request.form.getlist("remarque")
        n = 0
        for i, cle in enumerate(cles):
            cle_ep(cle)
            st = sts[i] if i < len(sts) and sts[i] in STATUTS_EP else "proposee"
            dt = AU.lire_date(dts[i] if i < len(dts) else "")
            rq = (rqs[i] if i < len(rqs) else "").strip()[:300]
            ex("INSERT INTO jur_up_epreuves (up_id, annee, cle, statut, date_prevue, remarque, maj) VALUES (?,?,?,?,?,?,?) "
               "ON CONFLICT(up_id, annee, cle) DO UPDATE SET statut=excluded.statut, date_prevue=excluded.date_prevue, "
               "remarque=excluded.remarque, maj=excluded.maj",
               (uid, annee, cle, st, dt.isoformat() if dt else "", rq, H.maintenant()))
            n += 1
        H.journal("jur_up_epreuves", f"{u['nom']} : {n} epreuve(s)")
        flash("Choix de l'UP enregistrés.", "success")
        return redirect(url_for("rup_epreuves", uid=uid, annee=annee, cours=request.form.get("cours") or "",
                                type=request.form.get("type") or ""))

    @app.route("/juridiction/up/<int:uid>/epreuves/<cle>")
    @H.connexion_requise()
    def rup_epreuve(uid, cle):
        juridiction_ou_404()
        u = up_ou_404(uid)
        annee = annee_demandee(request.args)
        d = donnees_ep(uid, annee, cle, bool(request.args.get("original")))
        vue = request.args.get("onglet") if request.args.get("onglet") in ("sujet", "corrige", "grille") else "tout"
        return render_template("jur_up_epreuve.html", u=u, d=d, cle=cle, annee=annee, vue=vue, saisie=saisie(),
                               original=bool(request.args.get("original")), fnb=banque().nb)

    @app.route("/juridiction/up/<int:uid>/epreuves/<cle>/modifier", methods=["GET", "POST"])
    @H.connexion_requise("jur_up")
    def rup_epreuve_modifier(uid, cle):
        juridiction_ou_404()
        u = up_ou_404(uid)
        annee = annee_demandee(request.values)
        d = donnees_ep(uid, annee, cle)
        if request.method == "POST":
            f = request.form
            for k in ("contexte", "tache", "support_titre", "support", "duree", "corrige_note"):
                if k in f:
                    d[k] = (f.get(k) or "").strip()[:6000]
            if any(f"entete_{k}" in f for k in ("ecole", "date", "classe")):
                d["entete"] = {k: (f.get(f"entete_{k}") or "").strip()[:120] for k in ("ecole", "date", "classe")}
            for i, it in enumerate(d.get("consignes") or []):
                for j, x in enumerate(it["questions"]):
                    if f"q_{i}_{j}" in f:
                        x["q"] = (f.get(f"q_{i}_{j}") or "").strip()[:1500]
                        x["r"] = (f.get(f"r_{i}_{j}") or "").strip()[:2500]
                        p = (f.get(f"p_{i}_{j}") or "").replace(",", ".").strip()
                        try:
                            x["pts"] = float(p) if p else None
                            if x["pts"] is not None and (x["pts"] < 0 or x["pts"] > 20):
                                raise ValueError
                        except ValueError:
                            flash("Points invalides : un nombre entre 0 et 20 est attendu.", "danger")
                            return render_template("jur_up_epreuve_form.html", u=u, d=d, cle=cle, annee=annee), 400
            for i, gr in enumerate(d.get("grille") or []):
                if f"gc_{i}" in f:
                    gr["critere"] = (f.get(f"gc_{i}") or "").strip()[:300]
                    gr["indicateurs"] = [x.strip() for x in (f.get(f"gi_{i}") or "").split("\n") if x.strip()][:12]
                    try:
                        gr["points"] = float((f.get(f"gp_{i}") or "0").replace(",", "."))
                    except ValueError:
                        gr["points"] = 0
            d = {k: v for k, v in d.items() if not k.startswith("_")}
            ex("INSERT INTO jur_up_epreuves (up_id, annee, cle, statut, donnees, maj) VALUES (?,?,?,'proposee',?,?) "
               "ON CONFLICT(up_id, annee, cle) DO UPDATE SET donnees=excluded.donnees, maj=excluded.maj",
               (uid, annee, cle, json.dumps(d, ensure_ascii=False), H.maintenant()))
            H.journal("jur_up_epreuve_modifiee", f"{u['nom']} {cle}")
            flash("Version de l'UP enregistrée (l'original de la banque est conservé).", "success")
            return redirect(url_for("rup_epreuve", uid=uid, cle=cle, annee=annee))
        return render_template("jur_up_epreuve_form.html", u=u, d=d, cle=cle, annee=annee)

    @app.route("/juridiction/up/<int:uid>/epreuves/<cle>/original", methods=["POST"])
    @H.connexion_requise("jur_up")
    def rup_epreuve_original(uid, cle):
        juridiction_ou_404()
        up_ou_404(uid)
        annee = annee_demandee(request.form)
        cle_ep(cle)
        ex("UPDATE jur_up_epreuves SET donnees=NULL, maj=? WHERE up_id=? AND annee=? AND cle=?", (H.maintenant(), uid, annee, cle))
        flash("Retour à l'épreuve d'origine de la banque.", "success")
        return redirect(url_for("rup_epreuve", uid=uid, cle=cle, annee=annee))

    def partie_ep():
        p = request.args.get("partie") or "sujet"
        if p not in ("sujet", "corrige", "grille"):
            abort(404)
        return p

    @app.route("/juridiction/up/<int:uid>/epreuves/<cle>.pdf")
    @H.connexion_requise()
    def rup_epreuve_pdf(uid, cle):
        juridiction_ou_404()
        up_ou_404(uid)
        annee = annee_demandee(request.args)
        p = partie_ep()
        pp = request.args.get("par_page") if request.args.get("par_page") in ("auto", "1", "2") else "auto"
        d = donnees_ep(uid, annee, cle, bool(request.args.get("original")))
        return H.pdf_reponse(H.prep_pdf_epreuves([d], p, pp), f"epreuve_{cle}_{p}.pdf")

    @app.route("/juridiction/up/<int:uid>/epreuves/<cle>.docx")
    @H.connexion_requise()
    def rup_epreuve_docx(uid, cle):
        juridiction_ou_404()
        up_ou_404(uid)
        annee = annee_demandee(request.args)
        p = partie_ep()
        return H.reponse_docx(H.prep_doc_epreuves([donnees_ep(uid, annee, cle)], p), f"epreuve_{cle}_{p}.docx", "Épreuve")

    @app.route("/juridiction/up/<int:uid>/epreuves-jeu.<fmt>")
    @H.connexion_requise()
    def rup_epreuves_jeu(uid, fmt):
        juridiction_ou_404()
        up_ou_404(uid)
        if fmt not in ("pdf", "docx"):
            abort(404)
        B = banque()
        annee = annee_demandee(request.args)
        cours, per = request.args.get("cours") or "", request.args.get("periode") or ""
        if cours not in B.COURS or per not in [p[0] for p in B.periodes_du_cours(cours)]:
            abort(404)
        p = partie_ep()
        liste = [donnees_ep(uid, annee, f"{cours}-{per}-{e['code']}") for e in B.organigramme(cours, B.PER[per][2])]
        if fmt == "pdf":
            return H.pdf_reponse(H.prep_pdf_epreuves(liste, p, "auto"), f"epreuves_{cours}_{per}_{p}.pdf")
        return H.reponse_docx(H.prep_doc_epreuves(liste, p), f"epreuves_{cours}_{per}_{p}.docx", "Épreuves")

    @app.route("/juridiction/up/<int:uid>/epreuves-calendrier.pdf")
    @H.connexion_requise()
    def rup_epreuves_calendrier(uid):
        juridiction_ou_404()
        u = up_ou_404(uid)
        B = banque()
        annee = annee_demandee(request.args)
        rows = []
        for cle, e in sorted(etat_ep(uid, annee).items(), key=lambda kv: (B.COURS.index(kv[0].split("-")[0]), kv[1].get("date_prevue") or "9")):
            if e["statut"] != "retenue":
                continue
            cours, per, code = cle.split("-")
            disc = next((x["discipline"] for x in B.organigramme(cours, B.PER[per][2]) if x["code"] == code), code)
            rows.append([cours, B.PER[per][1], disc, AU.date_fr(e.get("date_prevue")), "oui" if e.get("donnees") else "non", e.get("remarque") or ""])
        rows = rows or [["", "Aucune épreuve retenue.", "", "", "", ""]]
        pdf = H.pdfs.document_tableau(
            "ÉPREUVES RETENUES PAR L'UNITÉ PÉDAGOGIQUE", ["Cours", "Évaluation", "Épreuve", "Date prévue", "Modifiée", "Remarque"], rows,
            paysage=True, taille=8, largeurs=[8, 40, 40, 14, 9, 40], sous_titre=f"{u['nom']} - année scolaire {annee}",
            infos_haut=en_tete_infos(u), signatures=[("LE RESPONSABLE DE L'UNITÉ PÉDAGOGIQUE", u["rup_nom"] or "", None, False)],
            notes_bas=[B.MENTION])
        return H.pdf_reponse(pdf, f"epreuves_up_{annee}.pdf")
