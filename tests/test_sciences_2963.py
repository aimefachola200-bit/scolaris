# -*- coding: utf-8 -*-
"""v2.9.51 : SVT et PCT en 2nde et 1ère : 8 épreuves, 20 points, consignes corrigées."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import epreuves_apc as AP


class TestSciences(unittest.TestCase):
    def test_couverture(self):
        for mat in ("SVT", "Physique-Chimie-Technologie"):
            for niv in ("2nde", "1ère"):
                es = [e for e in AP.EPREUVES if e["matiere"] == mat and e["niveau"] == niv and e.get("periode")]
                self.assertEqual(sorted(e["periode"] for e in es), ["1er semestre", "2e semestre"], (mat, niv))
                for e in es:
                    self.assertEqual(e["total"], 20)
                    self.assertEqual(len(e["items"]), 5)
                    for it in e["items"]:
                        self.assertTrue(it["correction"].strip())


if __name__ == "__main__":
    unittest.main()
