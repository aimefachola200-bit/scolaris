# -*- coding: utf-8 -*-
"""Compilation des bilans des UP (tests). Lancer : python3 -m unittest tests.bilans_cs_corps_3054"""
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
_D = tempfile.mkdtemp(prefix="gescol_bilans_cs_")
os.environ.setdefault("GESCOL_DATA", _D)
os.environ.setdefault("SCOLARIS_DATA", _D)

from app import app  # noqa: E402
import config  # noqa: E402
import a_up_bilan_cs as BC  # noqa: E402
import demo_juridiction  # noqa: E402


def txt(r):
    return html_mod.unescape(r.data.decode())


class TestBilansCS(unittest.TestCase):
    def test_calculs_purs(self):
        b1 = {"pre_g": 4, "pre_f": 6, "adm_g": 2, "adm_f": 3, "ins_g": 5, "ins_f": 6}
        b2 = {"pre_g": 6, "pre_f": 4, "adm_g": 4, "adm_f": 1, "ins_g": 6, "ins_f": 4}
        s = BC.somme([b1, b2])
        self.assertEqual((s["pre_g"], s["pre_f"], s["adm_g"], s["adm_f"]), (10, 10, 6, 4))
        self.assertEqual(s["pt"], 50.0)
        self.assertIsNone(BC.somme([{"pre_g": None, "pre_f": None, "adm_g": None, "adm_f": None, "ins_g": None, "ins_f": None}]))
        self.assertEqual(BC.cellules(None), ["", "", "", "", ""])
        self.assertEqual(BC.cellules(s)[:2], [20, 10])
        rows, tot = BC.tableau_resultats([{"nom": "UP 1", "rup": "X", "blocs": {"passage": s, "blanc": None, "cep": s}},
                                          {"nom": "UP 2", "rup": "", "blocs": {"passage": s, "blanc": None, "cep": None}}])
        self.assertEqual(len(rows), 2)
        self.assertEqual(tot[0], "TOTAL DE LA CS")
        self.assertEqual(tot[2], 40)       # passage : 20 + 20 presentes
        self.assertEqual(tot[12], 20)      # CEP : une seule UP renseignee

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
            ecoles = [r["id"] for r in q("SELECT id FROM jur_ecoles WHERE actif=1 ORDER BY id LIMIT 4")]
            zone = q("SELECT id FROM jur_zones WHERE cs_id=? ORDER BY ordre", (cs,), un=True)["id"]
            annee = config.ANNEE_ACTIVE
        uids = []
        for i, nom in enumerate(("UP COMPIL 1", "UP COMPIL 2")):
            r = c.post("/juridiction/up/nouvelle", data={"nom": nom, "zone_id": str(zone), "rup_nom": f"RUP {i}"})
            uid = int(r.headers["Location"].rstrip("/").split("/")[-1])
            uids.append(uid)
            c.post(f"/juridiction/up/{uid}/ecoles", data={"ecole": [str(ecoles[2 * i]), str(ecoles[2 * i + 1])]})
        with app.app_context():
            ex("DELETE FROM jur_cep_saisies WHERE annee=?", (annee,))
            ex("INSERT INTO jur_cep_saisies (ecole_id, annee, candidats_g, candidats_f, admis_g, admis_f) VALUES (?,?,?,?,?,?)", (ecoles[0], annee, 10, 10, 8, 6))
            ex("INSERT INTO jur_cep_saisies (ecole_id, annee, candidats_g, candidats_f, admis_g, admis_f) VALUES (?,?,?,?,?,?)", (ecoles[2], annee, 5, 5, 2, 3))
        for uid, v in ((uids[0], ("20", "20", "18", "18", "9", "18")), (uids[1], ("10", "10", "10", "10", "5", "5"))):
            c.post(f"/juridiction/up/{uid}/bilan/passage", data={"annee": annee, "ins_g": v[0], "ins_f": v[1], "pre_g": v[2], "pre_f": v[3], "adm_g": v[4], "adm_f": v[5]})
        c.post(f"/juridiction/up/{uids[0]}/bilan/themes", data={"annee": annee, "texte": "Thème alpha\nThème bêta"})
        t = txt(c.get(f"/juridiction/up/bilans?annee={annee}"))
        self.assertIn("Compilation des bilans des UP", t)
        self.assertIn("UP COMPIL 1", t)
        self.assertIn("UP COMPIL 2", t)
        self.assertIn("TOTAL DE LA CS", t)
        self.assertIn("Thème alpha", t)
        self.assertIn("75 %", t)             # UP 1 : passage 27 / 36
        self.assertIn("70 %", t)             # CEP UP 1 : 14 / 20
        self.assertIn("63,3 %", t)           # total CEP : 19 / 30
        r = c.get(f"/juridiction/up/bilans.pdf?annee={annee}")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.data.startswith(b"%PDF"))
        r = c.get(f"/juridiction/up/bilans.xlsx?annee={annee}")
        self.assertIn(r.status_code, (200, 501))
        if r.status_code == 200:
            self.assertTrue(r.data.startswith(b"PK"))
        self.assertEqual(c.get("/juridiction/up/bilans?annee=abc").status_code, 200)


if __name__ == "__main__":
    unittest.main()
