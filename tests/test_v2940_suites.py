# -*- coding: utf-8 -*-
"""v2.9.40 : dictées des cahiers CE1-CM2 plus longues (suite du texte)."""
import unittest


class T(unittest.TestCase):
    def test_longueur(self):
        import cahiers_dictees as CD
        mini = {"CE1": 45, "CE2": 50, "CM1": 65, "CM2": 70}
        for niv, m in mini.items():
            for d in CD.dictees(niv):
                self.assertGreaterEqual(d["nb_mots"], m, (niv, d["titre"]))
                self.assertTrue(d["texte"].startswith(d["texte"].split(".")[0]))

    def test_toutes_les_dictees_ont_une_suite(self):
        import dictees_suites as S
        import dictees_textes as T0
        for niv, lst in T0.T.items():
            for t in lst:
                self.assertTrue(S.suite(niv, t[0]), (niv, t[0]))


if __name__ == "__main__":
    unittest.main()
