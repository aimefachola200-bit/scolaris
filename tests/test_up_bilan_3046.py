# -*- coding: utf-8 -*-
"""Bilan et perspectives de l'UP : tests dans un sous-processus a l'environnement propre (voir test_up_rup_3030)."""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestBilanSousProcessus(unittest.TestCase):
    def test_bilan(self):
        env = dict(os.environ)
        for k in ("SCOLARIS_EDITION", "SCOLARIS_DATA", "GESCOL_EDITION", "GESCOL_DATA"):
            env.pop(k, None)
        r = subprocess.run([sys.executable, "-m", "unittest", "tests.bilan_corps_3046"], cwd=RACINE, env=env,
                           capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, (r.stdout[-2000:] + r.stderr[-4000:]))
        self.assertIn("OK", r.stderr)


if __name__ == "__main__":
    unittest.main()
