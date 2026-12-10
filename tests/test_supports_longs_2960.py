# -*- coding: utf-8 -*-
"""v2.9.47 — supports de compréhension plus longs : texte d'origine conservé, paragraphes ajoutés, questions ajoutées."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import banque_epreuves  # noqa: F401  (installe les suites)
import banque_textes as T
import banque_textes_longs as L

MIN = {"CE1": 35, "CE2": 85, "CM1": 110, "CM2": 130}


class TestSupportsLongs(unittest.TestCase):
    def test_longueurs(self):
        for (cours, per), e in T.T.items():
            if cours in MIN and (cours, per) in L.SUITES:
                n = len(e["texte"].split())
                self.assertGreaterEqual(n, MIN[cours], (cours, per, n))

    def test_original_et_questions(self):
        for (cours, per), (paras, qs) in L.SUITES.items():
            e = T.T[(cours, per)]
            self.assertTrue(e.get("_long"))
            self.assertIn("\n\n", e["texte"])
            self.assertTrue(e["texte"].endswith(paras[-1]))
            for q in qs:
                self.assertIn(tuple(q), [tuple(x) for x in e["items"][0]])

    def test_idempotent(self):
        avant = {k: v["texte"] for k, v in T.T.items()}
        L.installer(T)
        self.assertEqual(avant, {k: v["texte"] for k, v in T.T.items()})

    def test_cm_trimestrielles_inchangees(self):
        for (cours, per) in T.T:
            if per in ("T1", "T2", "T3") and cours in ("CM1", "CM2"):
                self.assertNotIn((cours, per), L.SUITES)


if __name__ == "__main__":
    unittest.main()
