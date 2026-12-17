# -*- coding: utf-8 -*-
"""v2.9.99 : armoiries dans l'en-tete des epreuves du secondaire (1re page seulement) et mise en page a l'impression."""
import os, unittest
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _lire(p):
    with open(os.path.join(RACINE, p), encoding="utf-8") as f:
        return f.read()


class TestEnteteArmoiries(unittest.TestCase):
    def test_armoiries_une_seule_fois(self):
        self.assertTrue(os.path.exists(os.path.join(RACINE, "static", "docs_enseignant_armoiries.png")))
        for t in ("templates/ress_sec_epreuve.html", "templates/ress_sec_apc.html"):
            h = _lire(t)
            self.assertEqual(h.count("apc-arm"), 1, t)      # en-tete unique : la suite de l'epreuve n'en repete pas
            self.assertEqual(h.count("apc-entete"), 1, t)

    def test_matiere_pas_en_haut(self):
        for t in ("templates/ress_sec_epreuve.html", "templates/ress_sec_apc.html"):
            h = _lire(t)
            self.assertNotIn("<h1>{{ e.matiere }}", h, t)      # la matiere figure dans le cadre d'identification, pas en titre de page
            self.assertIn("entete noprint", h, t)

    def test_css_impression(self):
        c = _lire("static/style.css")
        self.assertIn("@page{size:A4", c)
        self.assertIn("break-inside:avoid", c)


if __name__ == "__main__":
    unittest.main()
