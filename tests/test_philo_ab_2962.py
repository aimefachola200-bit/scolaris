# -*- coding: utf-8 -*-
"""v2.9.50 : philosophie BAC A-B : 14 dissertations et 6 commentaires, 20 points, supports distincts."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import epreuves_apc as AP
import philosophie_ab as PA


class TestPhiloAB(unittest.TestCase):
    def test_volume_et_notes(self):
        es = [e for e in AP.EPREUVES if e["matiere"] == "Philosophie" and "séries A et B" in e["competence"]]
        self.assertEqual(len(es), len(PA.DISS) + len(PA.COMM))
        for e in es:
            self.assertEqual(e["total"], 20)
            self.assertEqual(e["duree"], "3 h")
        sup = [e["support"] for e in AP.EPREUVES if e["matiere"] == "Philosophie"]
        self.assertEqual(len(sup), len(set(sup)))


if __name__ == "__main__":
    unittest.main()
