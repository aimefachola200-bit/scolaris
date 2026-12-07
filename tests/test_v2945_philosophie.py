# -*- coding: utf-8 -*-
"""v2.9.45 : philosophie, terminales : épreuves, exposés et fiches sans doublon."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import philosophie_bac as PH
import ressources_secondaire as RS


class TestPhilosophie(unittest.TestCase):
    def test_epreuves(self):
        import epreuves_apc as AP
        es = PH.epreuves_philo(AP.E)
        self.assertEqual(len(es), 16)
        for e in es:
            self.assertEqual(e["matiere"], "Philosophie")
            self.assertEqual(e["niveau"], "Tle")
            self.assertEqual(e["total"], 20, e["support"][:40])
            self.assertGreaterEqual(len(e["items"]), 5)
            self.assertGreaterEqual(len(e["support"].split()), 25)
        phil = [e for e in AP.EPREUVES if e["matiere"] == "Philosophie"]
        self.assertGreaterEqual(len(phil), 21)
        supports = [e["support"] for e in phil]
        self.assertEqual(len(supports), len(set(supports)), "supports en double")

    def test_pas_de_doublon(self):
        titres = [e[2] for e in RS.EXPOSES if e[0] == "Philosophie"]
        self.assertEqual(len(titres), len(set(titres)))
        self.assertGreaterEqual(len(titres), 16)
        fiches = [f[2] for f in RS.REVISIONS if f[0] == "Philosophie"]
        self.assertEqual(len(fiches), len(set(fiches)))
        self.assertGreaterEqual(len(fiches), 9)
        for f in RS.REVISIONS:
            self.assertIn(len(f), (7, 8))


if __name__ == "__main__":
    unittest.main()
