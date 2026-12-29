# -*- coding: utf-8 -*-
"""3095 : édition CS POBÈ autonome : structure, écoles et rapports de rentrée chargés sans aucune saisie."""
import os
import subprocess
import sys
import tempfile
import unittest

CODE = r'''
from app import app
from db import q
c = app.test_client()
assert c.get("/login").status_code == 200
with app.app_context():
    s = q("SELECT * FROM jur_structure WHERE id=1", un=True)
    assert s and s["cs"] == "POBE" and s["niveau"] == "cs", s
    assert q("SELECT COUNT(*) n FROM jur_ecoles", un=True)["n"] >= 159
    assert q("SELECT COUNT(*) n FROM jur_sections WHERE section='rapports'", un=True)["n"] >= 150
    assert q("SELECT COUNT(*) n FROM jur_zones", un=True)["n"] == 3
print("OK")
'''


class CsPobeAuto(unittest.TestCase):
    def _run(self, **extra):
        d = tempfile.mkdtemp()
        env = dict(os.environ, GESCOL_EDITION="cs", SCOLARIS_EDITION="cs", GESCOL_DATA=d, SCOLARIS_DATA=d,
                   PYTHONPATH=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        env.pop("GESCOL_CS_POBE", None)
        env.update(extra)
        return subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True)

    def test_autonome(self):
        r = self._run(GESCOL_CS_POBE="1")
        self.assertIn("OK", r.stdout, r.stdout + r.stderr)

    def test_sans_drapeau_rien_n_est_charge(self):
        r = self._run()
        self.assertNotIn("OK", r.stdout)


if __name__ == "__main__":
    unittest.main()
