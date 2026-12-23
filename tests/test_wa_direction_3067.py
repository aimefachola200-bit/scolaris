# -*- coding: utf-8 -*-
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestWaDirection(unittest.TestCase):
    def test_editions(self):
        for ed in ("cs", "ecole"):
            env = dict(os.environ)
            for k in ("SCOLARIS_EDITION", "SCOLARIS_DATA", "GESCOL_EDITION", "GESCOL_DATA"):
                env.pop(k, None)
            env["WA_TEST_EDITION"] = ed
            if ed == "ecole":
                env.pop("WA_TEST_EDITION")
                env["WA_TEST_EDITION"] = "ecole"
            r = subprocess.run([sys.executable, "-m", "unittest", "tests.wa_direction_corps_3067"], cwd=RACINE, env=env,
                               capture_output=True, text=True, timeout=900)
            self.assertEqual(r.returncode, 0, ed + (r.stdout[-1500:] + r.stderr[-3000:]))


if __name__ == "__main__":
    unittest.main()
