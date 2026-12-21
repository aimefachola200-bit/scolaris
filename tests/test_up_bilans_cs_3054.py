# -*- coding: utf-8 -*-
"""Compilation des bilans des UP : tests dans un sous-processus a l'environnement propre (voir test_up_rup_3030)."""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestBilansCSSousProcessus(unittest.TestCase):
    def test_bilans_cs(self):
        env = dict(os.environ)
        for k in ("SCOLARIS_EDITION", "SCOLARIS_DATA", "GESCOL_EDITION", "GESCOL_DATA"):
            env.pop(k, None)
        r = subprocess.run([sys.executable, "-m", "unittest", "tests.bilans_cs_corps_3054"], cwd=RACINE, env=env,
                           capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, (r.stdout[-2000:] + r.stderr[-4000:]))
        self.assertIn("OK", r.stderr)


if __name__ == "__main__":
    unittest.main()
