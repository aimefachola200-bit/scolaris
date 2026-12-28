# -*- coding: utf-8 -*-
"""Statistiques du CEP de l'ecole (GESCOL / SCOLARIS, editions ecole : publique, privee, autonome ; primaire).

Fiche de statistiques du CEP de l'ecole pour chaque session :
  - candidats inscrits : officiels (repris automatiquement des fiches d'inscription au CEP, sinon des eleves de CM2, modifiables)
    et libres (saisis), par sexe, dont handicapes par sexe ;
  - ont compose et admis, par sexe, dont handicapes par sexe (les admis sont partages avec la transmission a la circonscription) ;
  - taux de presence, de reussite et d'admission, par sexe ; parite et ecart filles - garcons ;
  - historique de toutes les sessions saisies ; exports PDF, Word et Excel.
Donnees : documents_modules, cle e<ecole>:cepstats:<annee>. Routes : /cep/statistiques (+ .pdf .docx .xlsx).
A appliquer apres maj-cep-centres-3051.js (reutilise ses tableaux : a_cep_centres).
"""
import re

from flask import abort, flash, g, redirect, render_template, request, send_file, url_for

import a_cep_centres as AC
import config

CH = ("off_g", "off_f", "va_g", "va_f", "lib_g", "lib_f", "ins_hg", "ins_hf", "comp_g", "comp_f", "comp_hg", "comp_hf", "adm_g", "adm_f", "adm_hg", "adm_hf")
RE_ANNEE = re.compile(r"^\d{4}-\d{4}$")


def entier(v):
    s = str(v if v is not None else "").strip()
    return int(s) if s.isdigit() else None


def session_de(annee):
    return str(int(annee[:4]) + 1) if RE_ANNEE.match(annee or "") else ""


def totaux(d):
    """d : dict de saisies (None = non renseigne) -> totaux par sexe au format de a_cep_centres.spec_synthese."""
    n = lambda k: d.get(k) or 0  # noqa: E731
    t = {"va_g": n("va_g"), "va_f": n("va_f"), "off_g": n("off_g"), "off_f": n("off_f"), "lib_g": n("lib_g"), "lib_f": n("lib_f")}
    ins_g, ins_f = n("off_g") + n("lib_g"), n("off_f") + n("lib_f")
    vals = {"ins": (ins_g, ins_f, n("ins_hg"), n("ins_hf")), "comp": (n("comp_g"), n("comp_f"), n("comp_hg"), n("comp_hf")),
            "adm": (n("adm_g"), n("adm_f"), n("adm_hg"), n("adm_hf"))}
    for p, (a, b, c, e) in vals.items():
        t.update({f"{p}_g": a, f"{p}_f": b, f"{p}_t": a + b, f"{p}_hg": c, f"{p}_hf": e, f"{p}_h": c + e})
    return t


def controler(d):
    """Liste des incoherences d'une saisie (vide = coherente)."""
    n = lambda k: d.get(k) or 0  # noqa: E731
    err = []
    for s, lib in (("g", "garçons"), ("f", "filles")):
        if n("va_" + s) > n("off_" + s):
            err.append(f"Vie active ({lib}) : {n('va_' + s)} dépasse les candidats de l'école ({n('off_' + s)}).")
        ins = n("off_" + s) + n("lib_" + s)
        if d.get("comp_" + s) is not None and n("comp_" + s) > ins:
            err.append(f"Ont composé ({lib}) : {n('comp_' + s)} dépasse les inscrits ({ins}).")
        base = d.get("comp_" + s) if d.get("comp_" + s) is not None else ins
        if d.get("adm_" + s) is not None and n("adm_" + s) > (base or 0):
            err.append(f"Admis ({lib}) : {n('adm_' + s)} dépasse les candidats ({base}).")
    for p, lib, hs, base in (("ins", "inscrits", "ins", None), ("comp", "ont composé", "comp", None), ("adm", "admis", "adm", None)):
        for s, nom in (("g", "garçons"), ("f", "filles")):
            tot = (n("off_" + s) + n("lib_" + s)) if p == "ins" else n(p + "_" + s)
            if n(f"{p}_h{s}") > tot:
                err.append(f"Handicapés {lib} ({nom}) : {n(f'{p}_h{s}')} dépasse l'effectif ({tot}).")
    return err


AGE_MIN = {"g": 16, "f": 17}   # vie active : garçon de 16 ans et plus, fille de 17 ans et plus, l'année de l'examen


def spec_candidats(titre, d, cm2):
    """Candidats de l'école (CEP + entrée en 6è, vie active) et candidats libres (registre de la DDEMP) ; taux de présentation.
    d : saisies ; cm2 : (garçons, filles) des élèves de CM2."""
    n = lambda k: d.get(k) or 0  # noqa: E731
    six = [max(n("off_g") - n("va_g"), 0), max(n("off_f") - n("va_f"), 0)]
    va = [n("va_g"), n("va_f")]
    eco = [n("off_g"), n("off_f")]
    lib = [n("lib_g"), n("lib_f")]
    tot = lambda a: [a[0], a[1], a[0] + a[1]]  # noqa: E731
    rows = [["Candidats « CEP + entrée en 6è »"] + tot(six), ["Candidats « Vie active »"] + tot(va), ["Candidats de l'école"] + tot(eco),
            ["Élèves de CM2"] + tot(list(cm2)),
            ["Taux de présentation (candidats de l'école ÷ élèves de CM2)"] + [AC.pct(eco[0], cm2[0]), AC.pct(eco[1], cm2[1]), AC.pct(eco[0] + eco[1], cm2[0] + cm2[1])],
            ["Candidats libres (candidats autonomes, au registre de la DDEMP)"] + tot(lib)]
    return {"titre": titre, "head": [[AC._h("Rubrique", 1, 2), AC._h("Effectifs", 3)], [AC._h("Garçons"), AC._h("Filles"), AC._h("Total")]],
            "rows": rows, "total": None, "pctrows": {4}, "pctcols": set(),
            "note": "Candidats de l'école = CEP + entrée en 6è et vie active (élèves encore scolarisés rattrapés par le critère d'âge : garçon de 16 ans et plus, fille de 17 ans et plus, l'année de l'examen). Les candidats libres sont des candidats autonomes, non scolarisés : ils ne comptent pas parmi les candidats de l'école."}


def taux_ligne(annee, d):
    t = totaux(d)
    pg = AC.pct(t["adm_g"], t["comp_g"] or t["ins_g"])
    pf = AC.pct(t["adm_f"], t["comp_f"] or t["ins_f"])
    pt = AC.pct(t["adm_t"], t["comp_t"] or t["ins_t"])
    return t, (pg, pf, pt)


def spec_historique(lignes):
    """lignes : [(session, d)] -> tableau d'historique."""
    h = AC._h
    rows = []
    for sess, d in lignes:
        t, (pg, pf, pt) = taux_ligne(sess, d)
        ecart = f"{pf - pg:+.1f}".replace(".", ",") if pf is not None and pg is not None else "—"
        rows.append([sess, t["comp_t"], AC.pct(t["comp_t"], t["ins_t"]), ecart, t["ins_g"], t["ins_f"], t["ins_t"], t["adm_g"], t["adm_f"], t["adm_t"], pg, pf, pt])
    return {"titre": "Historique des sessions du CEP",
            "head": [[h("Session", 1, 2), h("Ont composé", 1, 2), h("Présence", 1, 2), h("Écart F - G (points)", 1, 2), h("Inscrits", 3), h("Admis", 3), h("Taux de réussite", 3)],
                     [h("G"), h("F"), h("T"), h("G"), h("F"), h("T"), h("G"), h("F"), h("T")]],
            "rows": rows, "total": None, "pctcols": {2, 10, 11, 12}, "note": "Taux de réussite = admis ÷ ont composé (à défaut, ÷ inscrits). Écart en points de pourcentage (filles - garçons)."}


def enregistrer(app, H):
    q = H.q

    def garde():
        if config.juridiction() or config.SECONDAIRE:
            abort(404)

    def cle(annee):
        return f"e{H.eco()}:cepstats:{annee}"

    def cle_transmission(annee):
        return f"e{H.eco()}:transmission:cep:{annee}"

    def annee_demandee():
        a = (request.values.get("annee") or "").strip()
        return a if RE_ANNEE.match(a) else config.ANNEE_ACTIVE

    def automatiques():
        """Officiels de l'annee en cours : fiches d'inscription au CEP, sinon eleves de CM2 inscrits."""
        cls = [c["id"] for c in H.classes_autorisees() if c["niveau"] == "CM2"]
        if not cls:
            return None
        marques = ",".join("?" * len(cls))
        el = list(q(f"SELECT * FROM eleves WHERE statut='inscrit' AND classe_id IN ({marques})", cls))
        fiches, va = set(), set()
        try:
            if el:
                for r in q("SELECT eleve_id, option FROM cep_fiches WHERE eleve_id IN (" + ",".join("?" * len(el)) + ")", [e["id"] for e in el]):
                    fiches.add(r["eleve_id"])
                    if (r["option"] or "") == "Vie active":
                        va.add(r["eleve_id"])
        except Exception:  # noqa: BLE001
            fiches, va = set(), set()
        cand = [e for e in el if e["id"] in fiches] or el
        f = lambda e: (e["sexe"] or "").upper() == "F"  # noqa: E731
        return {"off_g": sum(1 for e in cand if not f(e)), "off_f": sum(1 for e in cand if f(e)),
                "va_g": sum(1 for e in cand if not f(e) and e["id"] in va), "va_f": sum(1 for e in cand if f(e) and e["id"] in va)}

    def lire(annee):
        """Saisies de la session : stockees, avec officiels / admis par defaut."""
        d = H.doc_lire(cle(annee), None)
        d = dict(d) if isinstance(d, dict) else {}
        tr = H.doc_lire(cle_transmission(annee), None)
        tr = tr if isinstance(tr, dict) else {}
        auto = automatiques() if annee == config.ANNEE_ACTIVE else None
        defauts = {}
        if auto:
            defauts.update(auto)
        for k in ("adm_g", "adm_f"):
            if tr.get(k.replace("adm", "admis")) is not None:
                defauts[k] = tr[k.replace("adm", "admis")]
        for k in CH:
            if d.get(k) is None and k in defauts:
                d[k] = defauts[k]
        return d, defauts

    def annees_saisies():
        pre = f"e{H.eco()}:cepstats:"
        return sorted({r["cle"][len(pre):] for r in q("SELECT cle FROM documents_modules WHERE cle LIKE ?", (pre + "%",))} | {config.ANNEE_ACTIVE})

    def historique():
        out = []
        for a in annees_saisies():
            d, _ = lire(a)
            if any(d.get(k) for k in CH):
                out.append((session_de(a) + " (" + a + ")", d))
        return out

    def ecole():
        e = g.get("ecole")
        return dict(e) if e else {}

    def eleves_cm2(a):
        """Élèves inscrits de CM2 de l'année en cours, avec l'option de leur fiche d'inscription au CEP."""
        if a != config.ANNEE_ACTIVE:
            return []
        cls = [c["id"] for c in H.classes_autorisees() if c["niveau"] == "CM2"]
        if not cls:
            return []
        marques = ",".join("?" * len(cls))
        try:
            return list(q(f"SELECT e.id, e.nom, e.prenoms, e.sexe, e.date_naissance, f.option AS option FROM eleves e LEFT JOIN cep_fiches f ON f.eleve_id=e.id "
                          f"WHERE e.statut='inscrit' AND e.classe_id IN ({marques})", cls))
        except Exception:  # noqa: BLE001
            return []

    def effectif_cm2(a):
        el = eleves_cm2(a)
        return (sum(1 for e in el if (e["sexe"] or "").upper() != "F"), sum(1 for e in el if (e["sexe"] or "").upper() == "F"))

    def alertes_age(a):
        """Vie active sous l'âge requis ; élèves inscrits « CEP + entrée en 6è » qui ont déjà l'âge de la vie active."""
        an = (int(a[:4]) + 1) if RE_ANNEE.match(a or "") else None
        out = []
        for e in eleves_cm2(a):
            ne = (e["date_naissance"] or "")[:4]
            if not an or not ne.isdigit() or not e["option"]:
                continue
            age = an - int(ne)
            s = "f" if (e["sexe"] or "").upper() == "F" else "g"
            nom = f"{e['nom']} {e['prenoms'] or ''}".strip()
            if e["option"] == "Vie active" and age < AGE_MIN[s]:
                out.append(f"{nom} ({age} ans) : inscrit en vie active, sous l'âge requis ({AGE_MIN[s]} ans).")
            elif e["option"] != "Vie active" and age >= AGE_MIN[s]:
                out.append(f"{nom} ({age} ans) : a l'âge de la vie active, inscrit « CEP + entrée en 6è ».")
        return out

    def tableaux(a):
        d, _ = lire(a)
        t, _taux = taux_ligne(a, d)
        sess = session_de(a)
        return [AC.spec_synthese(f"Statistiques du CEP {sess} - candidats, résultats et taux", t),
                spec_candidats(f"Candidats du CEP {sess} - candidats de l'école et candidats libres", d, effectif_cm2(a)), spec_historique(historique())]

    @app.route("/cep/statistiques")
    @H.connexion_requise("cep")
    def cep_statistiques():
        garde()
        a = annee_demandee()
        d, defauts = lire(a)
        specs = tableaux(a)
        return render_template("cep_stats.html", a=a, d=d, defauts=defauts, specs=specs, AC=AC, session=session_de(a), annees=annees_saisies(),
                               erreurs=controler(d), fmt=AC.fmt, saisie=True, alertes=alertes_age(a))

    @app.route("/cep/statistiques/enregistrer", methods=["POST"])
    @H.connexion_requise("cep")
    def cep_statistiques_enregistrer():
        garde()
        a = annee_demandee()
        d = {k: entier(request.form.get(k)) for k in CH}
        d["maj"] = H.maintenant()
        err = controler(d)
        if err:
            for m in err:
                flash(m, "danger")
            return redirect(url_for("cep_statistiques", annee=a))
        H.doc_ecrire(cle(a), d)
        tr = H.doc_lire(cle_transmission(a), None)
        tr = dict(tr) if isinstance(tr, dict) else {}
        if d.get("adm_g") is not None and d.get("adm_f") is not None:
            tr.update(admis_g=d["adm_g"], admis_f=d["adm_f"], session=session_de(a), maj=H.maintenant(), par=g.user["nom"])
            H.doc_ecrire(cle_transmission(a), tr)
        H.journal("cep_statistiques", f"session {session_de(a)}")
        flash("Statistiques du CEP enregistrées.", "success")
        return redirect(url_for("cep_statistiques", annee=a))

    def document(a):
        e = ecole()
        sess = session_de(a)
        return (f"CEP - STATISTIQUES DE L'ÉCOLE - SESSION {sess}", [f"{e.get('nom') or ''} - année scolaire {a}"], tableaux(a),
                f"cep_statistiques_{a}")

    @app.route("/cep/statistiques.pdf")
    @H.connexion_requise("cep")
    def cep_statistiques_pdf():
        garde()
        a = annee_demandee()
        titre, sous, specs, nom = document(a)
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.units import mm
        from reportlab.platypus import Spacer
        utile = landscape(A4)[0] - 24 * mm
        p0 = specs[0]
        cols = [[x for (t, cs_, rs) in p0["head"][0] for x in ([t] + [None] * (cs_ - 1))], ["^"] + [t for (t, cs_, rs) in p0["head"][1]]]
        rows, tot = AC.cellules_txt(p0)
        apres = [H.pdfs.paragraphe(p0.get("note") or "", 7)]
        for sp in specs[1:]:
            apres += [Spacer(1, 8), H.pdfs.paragraphe(f"<b>{sp['titre']}</b>", 9), AC.flowable_pdf(sp, utile), H.pdfs.paragraphe(sp.get("note") or "", 7)]
        pdf = H.pdfs.document_tableau(titre, cols, rows, sous_titre=f"{sous[0]}<br/><b>{p0['titre']}</b>", infos_haut=[("École", ecole().get("nom") or "")],
                                      largeurs=[60] + [20] * (len(cols[1]) - 1), paysage=True, taille=8, total=tot, apres=apres)
        return H.pdf_reponse(pdf, nom + ".pdf")

    @app.route("/cep/statistiques.docx")
    @H.connexion_requise("cep")
    def cep_statistiques_docx():
        garde()
        a = annee_demandee()
        titre, sous, specs, nom = document(a)
        import m_export
        pied = f"Conception : {getattr(config, 'CONCEPTEUR', 'Maître Aimé FACHOLA')}"
        return m_export.reponse_fichier(AC.docx_paysage(titre, sous, specs, pied), nom + ".docx",
                                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document")

    @app.route("/cep/statistiques.xlsx")
    @H.connexion_requise("cep")
    def cep_statistiques_xlsx():
        garde()
        a = annee_demandee()
        titre, sous, specs, nom = document(a)
        import outils_xlsx as OX
        feuilles = []
        for i, sp in enumerate(specs, 1):
            rows, tot = AC.cellules_txt(sp)
            feuilles.append((f"Tableau {i}", AC.entetes_plats(sp), rows + ([tot] if tot else []), {"titre_haut": [ecole().get("nom") or "", titre, sp["titre"]]}))
        try:
            buf = OX.classeur(feuilles)
        except OX.ExcelIndisponible:
            abort(501)
        return send_file(buf, mimetype=OX.MIME_XLSX, as_attachment=True, download_name=nom + ".xlsx")
