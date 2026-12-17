# -*- coding: utf-8 -*-
"""v2.9.100 : recueils d'epreuves : couverture avec armoiries, epreuves de la banque mises en forme, figures d'aide."""
import os, sys, unittest
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RACINE)


class TestRecueilsForme(unittest.TestCase):
    def test_pdf_mis_en_forme(self):
        import epreuves_apc as AP
        import m_ressources_sec as M
        import recueils as RC
        self.assertTrue(hasattr(RC, "_epreuve_flowables"))
        pdf = RC.construire_pdf("Mathématiques", "4e", AP.EPREUVES, M.banque(), ecole="CEG EXEMPLE")
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertGreater(len(pdf), 20000)


if __name__ == "__main__":
    unittest.main()
