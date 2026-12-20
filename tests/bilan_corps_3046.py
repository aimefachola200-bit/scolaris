# -*- coding: utf-8 -*-
"""Bilan et perspectives de l'UP (tests). Lancer : python3 -m unittest tests.bilan_corps_3046"""
import html as html_mod
import json
import os
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.environ.setdefault("GESCOL_EDITION", "cs")
os.environ.setdefault("SCOLARIS_EDITION", "cs")
_D = tempfile.mkdtemp(prefix="gescol_bilan_")
os.environ.setdefault("GESCOL_DATA", _D)
os.environ.setdefault("SCOLARIS_DATA", _D)

from app import app  # noqa: E402
import config  # noqa: E402
import a_up_bilan as B  # noqa: E402
import demo_juridiction  # noqa: E402


def txt(r):
    return html_mod.unescape(r.data.decode())


class TestBilan(unittest.TestCase):
    def test_calculs_purs(self):
        sg = B.suggestions([{"matiere": "Mathématiques", "ok": 3, "tot": 10}, {"matiere": "Français", "ok": 9, "tot": 10},
                            {"matiere": "Anglais", "ok": 0, "tot": 0}])
        self.assertTrue(sg and all(s["matiere"] == "Mathématiques" and s["taux"] == 30.0 for s in sg))
        self.assertTrue(B.themes_pour("Éducation sociale")[0].startswith("Éducation sociale"))
        self.assertIn("Remédiation en Poterie", B.themes_pour("Poterie")[0])
        self.assertEqual(B.annee_suivante("2026-2027"), "2027-2028")
        self.assertEqual(B.ligne_pct({"pre_g": 4, "pre_f": 6, "adm_g": 2, "adm_f": 3}), (50.0, 50.0, 50.0))
        self.assertEqual(B.entier("-3"), None)

    def test_parcours(self):
        if config.EDITION != "cs":
            raise unittest.SkipTest("edition CS requise")
        app.config["TESTING"] = True
        demo_juridiction.main()
        c = app.test_client()
        self.assertEqual(c.post("/login", data={"identifiant": "responsable", "mdp": "demo1234"}).status_code, 302)
        from app import q, ex
        with app.app_context():
            cs = q("SELECT id FROM jur_cs ORDER BY numero, nom", un=True)["id"]
            ecoles = [r["id"] for r in q("SELECT id FROM jur_ecoles WHERE actif=1 ORDER BY id LIMIT 2")]
            zone = q("SELECT id FROM jur_zones WHERE cs_id=? ORDER BY ordre", (cs,), un=True)["id"]
            annee = config.ANNEE_ACTIVE
        r = c.post("/juridiction/up/nouvelle", data={"nom": "UP BILAN", "zone_id": str(zone), "rup_nom": "BIAOU Clarisse"})
        uid = int(r.headers["Location"].rstrip("/").split("/")[-1])
        c.post(f"/juridiction/up/{uid}/ecoles", data={"ecole": [str(e) for e in ecoles]})
        with app.app_context():
            for e in ecoles:
                ex("DELETE FROM jur_cep_blanc_resultats WHERE ecole_id=?", (e,))
            sid = ex("INSERT INTO jur_cep_blanc_sessions (annee, numero, nom, date, niveau, matieres, seuil, cree_le) "
                     "VALUES (?,?,?,?,?,?,?,datetime('now'))", (annee, 1, "Examen blanc n° 1", "2027-03-01", "CM2",
                                                                json.dumps(["Mathématiques", "Français"]), 1))
            for i in range(10):
                ex("INSERT INTO jur_cep_blanc_resultats (session_id, ecole_id, nom, prenoms, sexe, notes) VALUES (?,?,?,?,?,?)",
                   (sid, ecoles[0], f"ELEVE{i}", "X", "M" if i % 2 else "F", json.dumps({"Mathématiques": 4 if i < 7 else 14, "Français": 15})))
            ex("DELETE FROM jur_cep_saisies WHERE annee=? AND ecole_id IN (?,?)", (annee, ecoles[0], ecoles[1]))
            ex("INSERT INTO jur_cep_saisies (ecole_id, annee, candidats_g, candidats_f, admis_g, admis_f) VALUES (?,?,?,?,?,?)",
               (ecoles[0], annee, 10, 10, 8, 6))
        t = txt(c.get(f"/juridiction/up/{uid}/bilan?annee={annee}"))
        self.assertIn("Suggestions d'animations", t)
        self.assertIn("Résolution de problèmes", t)          # mathematiques : 30 %
        self.assertNotIn("Production d'écrits", t)            # francais : 100 %, non suggere
        self.assertIn("70 %", t)                            # CEP 14/20
        r = c.post(f"/juridiction/up/{uid}/bilan/passage", data={"annee": annee, "ins_g": "20", "ins_f": "20", "pre_g": "18", "pre_f": "18",
                                                                  "adm_g": "9", "adm_f": "18"})
        self.assertEqual(r.status_code, 302)
        t = txt(c.get(f"/juridiction/up/{uid}/bilan?annee={annee}"))
        self.assertIn("75 %", t)                            # 27/36
        r = c.post(f"/juridiction/up/{uid}/bilan/themes", data={"annee": annee, "texte": "Thème un\n\n Thème deux "})
        self.assertEqual(r.status_code, 302)
        self.assertIn("Thème deux", txt(c.get(f"/juridiction/up/{uid}/bilan?annee={annee}")))
        th = "Résolution de problèmes : démarche de la situation-problème"
        for _ in range(2):
            self.assertEqual(c.post(f"/juridiction/up/{uid}/bilan/programmer", data={"annee": annee, "theme": th}).status_code, 302)
        with app.app_context():
            self.assertEqual(q("SELECT COUNT(*) n FROM jur_up_activites WHERE up_id=? AND theme=?", (uid, th), un=True)["n"], 1)
        for u in ("themes.pdf", "resultats.pdf"):
            r = c.get(f"/juridiction/up/{uid}/bilan/{u}?annee={annee}")
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.data.startswith(b"%PDF"))
        self.assertEqual(c.post(f"/juridiction/up/{uid}/bilan/programmer", data={"annee": annee, "theme": ""}).status_code, 400)


if __name__ == "__main__":
    unittest.main()
