import random
import unittest
import epreuves_apc as A
import epreuves_maths_periodes as M


class TestMathsPeriodes(unittest.TestCase):
    def setUp(self):
        self.L = M.epreuves(A.E)

    def test_couverture(self):
        cles = {(e["niveau"], e["periode"]) for e in self.L}
        for niv in M.NIVEAUX_1C + M.NIVEAUX_2C:
            for per in M.periodes(niv):
                self.assertIn((niv, per), cles)
        self.assertEqual(len(self.L), 4 * 3 + 3 * 2)

    def test_total_20_et_items(self):
        for e in self.L:
            self.assertEqual(e["total"], 20)
            self.assertGreaterEqual(len(e["items"]), 5)
            for it in e["items"]:
                self.assertTrue(it["consigne"] and it["correction"])

    def test_pas_de_doublon(self):
        for e in self.L:
            self.assertEqual(len({it["consigne"] for it in e["items"]}), len(e["items"]))

    def test_deterministe(self):
        self.assertEqual(self.L, M.epreuves(A.E))

    def test_thales_entier(self):
        for k in range(40):
            corr = M._G["thales"](random.Random(k))[1]
            self.assertNotIn("66666", corr)

    def test_dans_epreuves_apc(self):
        self.assertTrue(any(e.get("periode") == "2e semestre" and e["niveau"] == "Tle" and e["matiere"] == "Mathématiques" for e in A.EPREUVES))


if __name__ == "__main__":
    unittest.main()
