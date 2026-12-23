# -*- coding: utf-8 -*-
"""Transmission des epreuves retenues par les UP vers les ecoles (GESCOL / SCOLARIS, edition Circonscription et DDEMP).

Cote CS : pour chaque unite pedagogique, un fichier « .epup » (JSON compresse + controle d'integrite) contient les epreuves
RETENUES par l'UP (version modifiee par l'UP, sinon version de la banque), avec leur date prevue et leur remarque, et la liste
des ecoles de l'UP. Le fichier est remis aux ecoles par WhatsApp, courriel ou cle ; chaque ecole l'importe dans son application
(menu Evaluations > « Epreuves de mon UP »), ou dans l'application web de l'ecole.
Routes : /juridiction/up/epreuves-envoi (liste des UP), /juridiction/up/<id>/epreuves-envoi.epup (fichier).
"""
import gzip
import hashlib
import json
import re

from flask import abort, render_template, request, Response

import config

FORMAT = "epreuves-up-1"
RE_CLE = re.compile(r"^(CI|CP|CE1|CE2|CM1|CM2)-([A-Z]{1,2}\d|FA)-(comp|expr|math|est|es|ea|eps|dictee)$")


def empaqueter(corps):
    """Dict -> octets .epup (gzip du JSON, controle sha256 du contenu des epreuves)."""
    brut = json.dumps(corps["epreuves"], ensure_ascii=False, sort_keys=True).encode("utf-8")
    corps = dict(corps, controle=hashlib.sha256(brut).hexdigest())
    return gzip.compress(json.dumps(corps, ensure_ascii=False).encode("utf-8"))


def depaqueter(octets, limite=30_000_000):
    """Octets .epup -> dict ; ValueError si le fichier est illisible, modifie ou d'un autre format."""
    try:
        with gzip.GzipFile(fileobj=__import__("io").BytesIO(octets)) as g:
            brut = g.read(limite + 1)
        if len(brut) > limite:
            raise ValueError("Fichier trop volumineux.")
        c = json.loads(brut.decode("utf-8"))
    except (OSError, EOFError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Ce fichier n'est pas un fichier d'épreuves d'UP (.epup).") from exc
    if not isinstance(c, dict) or c.get("format") != FORMAT or not isinstance(c.get("epreuves"), list):
        raise ValueError("Ce fichier n'est pas un fichier d'épreuves d'UP (.epup).")
    ctl = hashlib.sha256(json.dumps(c["epreuves"], ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    if ctl != c.get("controle"):
        raise ValueError("Le fichier a été modifié ou est incomplet : demandez-le de nouveau à la circonscription.")
    for e in c["epreuves"]:
        if not isinstance(e, dict) or not RE_CLE.match(str(e.get("cle", ""))) or not isinstance(e.get("donnees"), dict):
            raise ValueError("Une épreuve du fichier est invalide.")
    return c


def enregistrer(app, H):
    q = H.q

    def garde():
        if not config.juridiction() or config.SECONDAIRE:
            abort(404)

    def up_ou_404(uid):
        r = q("SELECT u.*, c.nom cs_nom FROM jur_up u LEFT JOIN jur_cs c ON c.id=u.cs_id WHERE u.id=?", (uid,), un=True)
        if not r:
            abort(404)
        cc = H.jur_cs_courante() if config.EDITION == "cs" else None
        if cc and r["cs_id"] and r["cs_id"] != cc["id"]:
            abort(404)
        return r

    def annee_de(args):
        a = (args.get("annee") or "").strip()
        return a if re.match(r"^\d{4}-\d{4}$", a) else H.jur_annee()

    def retenues(uid, annee):
        return [dict(r) for r in q("SELECT * FROM jur_up_epreuves WHERE up_id=? AND annee=? AND statut='retenue' ORDER BY cle", (uid, annee))]

    def corps(u, annee):
        import banque_epreuves as B
        eco = [dict(e) for e in q("SELECT e.code, e.nom FROM jur_up_ecoles x JOIN jur_ecoles e ON e.id=x.ecole_id WHERE x.up_id=? ORDER BY e.nom", (u["id"],))]
        liste = []
        for r in retenues(u["id"], annee):
            m = RE_CLE.match(r["cle"])
            if not m or m.group(2) not in B.PER:
                continue
            cours, per, code = m.groups()
            if r.get("donnees"):
                d = json.loads(r["donnees"])
            elif hasattr(H, "prep_ep_originale"):
                d = H.prep_ep_originale(r["cle"])
            else:
                continue
            d = {k: v for k, v in d.items() if not str(k).startswith("_")}
            disc = next((x["discipline"] for x in B.organigramme(cours, B.PER[per][2]) if x["code"] == code), code)
            liste.append({"cle": r["cle"], "cours": cours, "evaluation": B.PER[per][1], "discipline": disc,
                          "date_prevue": r.get("date_prevue") or "", "remarque": r.get("remarque") or "",
                          "modifiee": bool(r.get("donnees")), "donnees": d})
        return {"format": FORMAT, "annee": annee, "cs": u["cs_nom"] or "", "up": u["nom"], "rup": u["rup_nom"] or "",
                "ecoles": eco, "cree_le": H.maintenant(), "epreuves": liste}

    @app.route("/juridiction/up/epreuves-envoi")
    @H.connexion_requise("jur_cp_bilan")
    def jur_up_epreuves_envoi():
        garde()
        annee = annee_de(request.args)
        sql = "SELECT u.*, z.nom zone_nom FROM jur_up u LEFT JOIN jur_zones z ON z.id=u.zone_id WHERE u.actif=1"
        args = []
        cc = H.jur_cs_courante() if config.EDITION == "cs" else None
        if cc:
            sql += " AND u.cs_id=?"
            args.append(cc["id"])
        lignes = []
        for u in q(sql + " ORDER BY z.ordre, u.nom", tuple(args)):
            n = len(retenues(u["id"], annee))
            ne = q("SELECT COUNT(*) n FROM jur_up_ecoles WHERE up_id=?", (u["id"],), un=True)["n"]
            lignes.append({"u": u, "n": n, "ne": ne})
        return render_template("jur_up_epreuves_envoi.html", lignes=lignes, annee=annee)

    @app.route("/juridiction/up/<int:uid>/epreuves-envoi.epup")
    @H.connexion_requise("jur_cp_bilan")
    def jur_up_epreuves_envoi_fichier(uid):
        garde()
        u = up_ou_404(uid)
        annee = annee_de(request.args)
        c = corps(u, annee)
        if not c["epreuves"]:
            abort(404)
        H.journal("jur_up_epreuves_envoi", f"{u['nom']} {annee} : {len(c['epreuves'])} épreuve(s)")
        nom = re.sub(r"[^A-Za-z0-9_-]+", "_", f"epreuves_{u['nom']}_{annee}")[:80] + ".epup"
        return Response(empaqueter(c), mimetype="application/octet-stream",
                        headers={"Content-Disposition": f'attachment; filename="{nom}"'})
