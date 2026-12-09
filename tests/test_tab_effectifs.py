# -*- coding: utf-8 -*-
"""Test du tableau « Les effectifs » (a_tab_effectifs) : page, corrections enregistrées, Excel, catégorie unique, sans colonne NR.
Lancer : python3 -m unittest tests.test_tab_effectifs   (les éditions cs et ddemp sont rejouées en sous-processus)"""
import html as html_mod
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
_m = re.search(r'environ\.get\("([A-Z0-9]+)_EDITION"\)', open(os.path.join(RACINE, "config.py"), encoding="utf-8").read())
PRE = _m.group(1) if _m else "SCOLARIS"          # SCOLARIS ou GESCOL : préfixe des variables d'environnement
EDITION = os.environ.get(PRE + "_EDITION_TEST")
EN_PLACE = EDITION is not None
if EN_PLACE:
    os.environ[PRE + "_EDITION"] = EDITION
    os.environ[PRE + "_DATA"] = tempfile.mkdtemp(prefix=f"tabeff_{EDITION}_")

from app import app  # noqa: E402
import config  # noqa: E402
import demo_juridiction  # noqa: E402

EN_PLACE = EN_PLACE and config.EDITION == EDITION


class TestTabEffectifs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not EN_PLACE:
            raise unittest.SkipTest("suite rejouée en sous-processus (éditions cs et ddemp)")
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
        self.assertNotIn("<td>AME</td>", t)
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

    def test_excel_sans_nr(self):
        r = self.c.get("/juridiction/tableau-effectifs?export=xlsx")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data[:2], b"PK")
        z = zipfile.ZipFile(io.BytesIO(r.data))
        txt = " ".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist() if n.endswith(".xml"))
        self.assertNotIn("NR", re.sub(r"<[^>]+>", " ", txt))


class TestRejeu(unittest.TestCase):
    """Rejoue TestTabEffectifs dans les éditions cs et ddemp (config.EDITION est fixé à l'import)."""

    def _rejouer(self, edition):
        if EN_PLACE:
            raise unittest.SkipTest("processus secondaire")
        env = dict(os.environ, **{PRE + "_EDITION_TEST": edition})
        env.pop(PRE + "_EDITION", None)
        env.pop(PRE + "_DATA", None)
        r = subprocess.run([sys.executable, "-m", "unittest", "tests.test_tab_effectifs.TestTabEffectifs"], cwd=RACINE,
                           env=env, capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, r.stderr[-3000:])

    def test_cs(self):
        self._rejouer("cs")

    def test_ddemp(self):
        self._rejouer("ddemp")


if __name__ == "__main__":
    unittest.main()
