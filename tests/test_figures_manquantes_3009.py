# -*- coding: utf-8 -*-
"""v2.9.97 : figures de geometrie deduites des enonces (solides, losange, milieux) ; jamais de reponse sur la figure."""
import os
import unittest
import figures as F
import figures_banque as FB


class T(unittest.TestCase):
    def test_nouvelles_figures_rendues(self):
        for n in ("cube", "pyramide", "tetraedre", "bipyramide", "pave_pyramide", "cube_pyramide", "carre_inscrit", "quadrilatere_milieux", "losange"):
            self.assertIn(n, F.FIGURES)
            self.assertTrue(F.svg(n).startswith("<svg"))
            self.assertEqual(F.png(n, 1)[:4], b"\x89PNG")

    def test_reconnaissance(self):
        e = {"matiere": "Mathématiques", "niveau": "6e", "texte": "La figure ci-dessous est un losange ABDC et représente la parcelle. On donne AB= 5 dam"}
        self.assertEqual(FB.figures_pour(e)[0][0], "losange")
        e["niveau"] = "5e"
        self.assertEqual([f for f in FB.figures_pour(e) if f[0] == "losange"], [])

    def test_pas_de_reponse_sur_la_figure(self):
        import figures_manquantes as FM
        for niv, frag, figs in FM.REGLES:
            for n, p, leg in figs:
                s = F.svg(n, **p)
                self.assertNotRegex(s, r">\d+([.,]\d+)?\s*(cm|m|dam)?<")


    def test_figures_copiees(self):
        import figures_manquantes as FM
        self.assertTrue(FM.IMAGES)
        for niv, frag, fichiers in FM.IMAGES:
            for x in fichiers:
                self.assertTrue(os.path.exists(FM._chemin(x)), x)
        self.assertEqual(F.png("image", src=FM.IMAGES[0][2][0])[:4], b"\x89PNG")
        self.assertTrue(F.svg("image", src=FM.IMAGES[0][2][0]).startswith("<svg"))


if __name__ == "__main__":
    unittest.main()
