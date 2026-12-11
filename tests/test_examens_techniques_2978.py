# -*- coding: utf-8 -*-
"""Examens techniques : la saisie et la supervision proposent aussi Bac technique, BEP, CAP, BT, DT, BTS."""
import os, sys, unittest
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)


class T(unittest.TestCase):
    def test_listes(self):
        src = open(os.path.join(RACINE, "m_sec_supervision.py"), encoding="utf-8").read()
        for x in ("BAC technique", "BEP", "CAP", "BT", "DT", "BTS"):
            self.assertIn('"%s"' % x, src.split("EXAMENS = (", 1)[1].split(")", 1)[0])
        src2 = open(os.path.join(RACINE, "m_secondaire.py"), encoding="utf-8").read()
        self.assertIn('"BEP"', src2.split("EXAMENS = [", 1)[1].split("]", 1)[0])


if __name__ == "__main__":
    unittest.main()
