# -*- coding: utf-8 -*-
"""Test du tableau « Les effectifs » (a_tab_effectifs) : page, corrections enregistrées, Excel. Lancer : python3 -m unittest tests.test_tab_effectifs"""
import html as html_mod
import io
import os
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
EDITION = os.environ.get("SCOLARIS_EDITION_TEST", "cs")
os.environ["SCOLARIS_EDITION"] = EDITION
os.environ["SCOLARIS_DATA"] = tempfile.mkdtemp(prefix=f"scolaris_tabeff_{EDITION}_")

from app import app  # noqa: E402
import demo_juridiction  # noqa: E402


class TestTabEffectifs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        demo_juridiction.main()
        cls.c = app.test_client()
        r = cls.c.post("/login", data={"identifiant": "responsable", "mdp": "demo1234"}, follow_redirects=True)
        assert r.status_code == 200

    def test_page_et_corrections(self):
        r = self.c.get("/juridiction/tableau-effectifs")
        self.assertEqual(r.status_code, 200)
        t = html_mod.unescape(r.data.decode())
        for mot in ("Les effectifs", "Écoles maternelles", "Écoles primaires", "Ensemble EM + EP", "ACDPCTD (AME)", "Total (public + privé)", "Zone pédagogique"):
            self.assertIn(mot, t)
        self.assertIn('data-id="e.pub.CI.g"', t)
        r = self.c.post("/juridiction/tableau-effectifs/enregistrer", json={"cle": "tot", "annee": "", "corr": {"e.pub.CI.g": 77, "x": 5}})
        self.assertTrue(r.get_json()["ok"])
        self.assertEqual(r.get_json()["n"], 1)
        t2 = html_mod.unescape(self.c.get("/juridiction/tableau-effectifs").data.decode())
        i = t2.index('data-id="e.pub.CI.g"')
        self.assertIn(">77<", t2[i:i + 200])
        self.assertIn("te-corrige", t2[i - 80:i + 20])
        r = self.c.post("/juridiction/tableau-effectifs/enregistrer", json={"cle": "tot", "annee": "", "corr": {}})
        self.assertEqual(r.get_json()["n"], 0)

    def test_excel(self):
        r = self.c.get("/juridiction/tableau-effectifs?export=xlsx")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data[:2], b"PK")


if __name__ == "__main__":
    unittest.main()
