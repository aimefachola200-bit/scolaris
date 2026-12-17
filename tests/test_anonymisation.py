# -*- coding: utf-8 -*-
"""v2.9.98 : plus de coordonnees ni de noms d'etablissements dans les epreuves du secondaire."""
import os, re, sys, unittest
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RACINE)


class TestAnonymisation(unittest.TestCase):
    def test_lignes_et_noms(self):
        import banque_toilettage as T
        t = "Cell. : (00229) 91 63 24 73 - E-mail: cs_exemple@yahoo.fr\nLes eleves du CEG ZONGO visitent un centre.\n1) Calcule A."
        r = T.anonymiser(t)
        self.assertNotIn("@", r)
        self.assertNotIn("00229", r)
        self.assertNotIn("ZONGO", r)
        self.assertIn("du CEG visitent", r)
        self.assertIn("Calcule A", r)
        self.assertEqual(T.anonymiser("un collège de la localité"), "un collège de la localité")

    def test_corrige_ecarte(self):
        import banque_toilettage as T
        self.assertTrue(T.est_corrige("CLE DE CORRECTION DE L'EPREUVE DE PCT 3e"))
        self.assertFalse(T.est_corrige("Situation d'évaluation : un champ."))

    def test_banque_propre(self):
        import m_ressources_sec as M
        b = M.banque()
        self.assertEqual(len([x for x in b if re.search(r"\b[\w.-]+@[\w-]+\.\w{2,}\b", x["texte"])]), 0)
        self.assertEqual(len([x for x in b if re.search(r"\b(CEG|CEC|CEM)\s+[A-Z]{3}", x["texte"])]), 0)


if __name__ == "__main__":
    unittest.main()
