# -*- coding: utf-8 -*-
"""Espace du RUP : les tests (tests/rup_corps_3030.py) tournent dans un sous-processus a l'environnement propre,
pour ne pas modifier GESCOL_EDITION / GESCOL_DATA des autres tests de la suite."""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestRupSousProcessus(unittest.TestCase):
    def test_rup(self):
        env = dict(os.environ)
        for k in ("SCOLARIS_EDITION", "SCOLARIS_DATA", "GESCOL_EDITION", "GESCOL_DATA"):
            env.pop(k, None)
        r = subprocess.run([sys.executable, "-m", "unittest", "tests.rup_corps_3030"], cwd=RACINE, env=env,
                           capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, (r.stdout[-2000:] + r.stderr[-4000:]))
        self.assertIn("OK", r.stderr)


if __name__ == "__main__":
    unittest.main()
