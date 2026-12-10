# -*- coding: utf-8 -*-
"""v2.9.48 : philosophie BAC C-D : 14 dissertations et 6 commentaires, 20 points, supports distincts."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import epreuves_apc as AP
import philosophie_cd as PC


class TestPhiloCD(unittest.TestCase):
    def test_volume_et_notes(self):
        es = [e for e in AP.EPREUVES if e["matiere"] == "Philosophie" and "séries C et D" in e["competence"]]
        self.assertEqual(len(es), len(PC.DISS) + len(PC.COMM))
        for e in es:
            self.assertEqual(e["total"], 20)
            self.assertGreaterEqual(len(e["items"]), 5)
            self.assertTrue(e["support"].strip())
        sup = [e["support"] for e in AP.EPREUVES if e["matiere"] == "Philosophie"]
        self.assertEqual(len(sup), len(set(sup)))

    def test_sujets_de_la_liste(self):
        sujets = [d[0] for d in PC.DISS]
        self.assertIn("L'État est-il un mal nécessaire ?", sujets)
        self.assertEqual(len(sujets), len(set(sujets)))


if __name__ == "__main__":
    unittest.main()
