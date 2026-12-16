# -*- coding: utf-8 -*-
"""v2.9.88 : toilettage des epreuves du secondaire (en-tetes, ordre support/consignes, matiere/langue, figures)."""
import os, re, sys, unittest
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, RACINE)


def _mots(t):
    return sorted(re.findall(r"\w+", t.lower()))


class TestToilettage(unittest.TestCase):
    def test_en_tetes_retires(self):
        import banque_toilettage as T
        t = "MINISTERE DES ENSEIGNEMENTS SECONDAIRE\nPage 2 sur 4\nCoef : 2 Duree : 2 h\nSituation d'evaluation\nContexte : un champ.\n1) Calcule l'aire.\n"
        r = T.retirer_entetes(t)
        self.assertNotIn("MINISTERE", r)
        self.assertNotIn("sur 4", r)
        self.assertIn("Calcule l'aire", r)

    def test_support_avant_consignes_sans_perte(self):
        import banque_toilettage as T
        t = ("Exercice 1\n1) Calcule A.\n2) Calcule B.\nSupport : un tableau de mesures.\n"
             "Tache : calculer A et B.\n")
        r = T.reordonner(t)
        self.assertEqual(_mots(r), _mots(t))
        self.assertLess(r.index("Support"), r.index("1) Calcule A"))

    def test_figure_triangle(self):
        import figures_banque as FB
        e = dict(matiere="Mathématiques", texte="Soit ABC un triangle ABC rectangle en A tel que AB = 3 cm et AC = 4 cm. Calcule BC.")
        f = FB.figures_pour(e)
        self.assertEqual(f[0][0], "triangle_rectangle")
        self.assertEqual(f[0][1]["ab"], "3 cm")
        self.assertEqual(f[0][1]["bc"], "")            # la reponse n'est jamais ecrite sur la figure
        import figures
        self.assertTrue(figures.svg(f[0][0], **f[0][1]).startswith("<svg"))
        self.assertEqual(FB.figures_pour(dict(matiere="Français", texte=e["texte"])), [])

    def test_banque_toilettee(self):
        import m_ressources_sec as M
        b = M.banque()
        self.assertGreater(len(b), 2000)
        self.assertEqual(len({x["id"] for x in b}), len(b))
        pages = [x for x in b if re.search(r"(?im)^\s*page\s+\d+\s+sur\s+\d+\s*$", x["texte"])]
        self.assertLess(len(pages), 10)


if __name__ == "__main__":
    unittest.main()
