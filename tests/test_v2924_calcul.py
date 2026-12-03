# -*- coding: utf-8 -*-
"""v2.9.24 : cahier de calcul enrichi (plus d'exercices par leçon, évaluation sur 20)."""
import os, sys, unittest
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
import cahiers_calcul as CC


class T(unittest.TestCase):
    def test_enrichi(self):
        for nv in CC.NIVEAUX:
            ch = CC.donnees(nv)
            self.assertGreaterEqual(sum(len(i) for _, _, i in ch), 90, nv)
            for titre, regle, items in ch:
                self.assertGreaterEqual(len(items), 6, titre)
                for q, a in items:
                    self.assertTrue(q.strip() and a.strip() and a not in ("—", "à compléter", "à calculer", "voir calcul"), (nv, q))
            ev = CC.evaluation(nv)
            self.assertEqual(len(ev), 4)
            for q, a, bareme in ev:
                self.assertTrue(q and a and bareme)

    def test_pdf_evaluation(self):
        for nv in CC.NIVEAUX:
            for ens in (False, True):
                p = CC.pdf(nv, ens)
                self.assertTrue(p.startswith(b"%PDF") and len(p) > 5000)


if __name__ == "__main__":
    unittest.main()
