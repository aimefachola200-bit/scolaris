# -*- coding: utf-8 -*-
"""v2.9.16 : les tableaux à la limite du débordement ne clignotent plus (1re colonne fixe décidée à l'état neutre)."""
import os
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestTableauxSansClignotement(unittest.TestCase):
    def test_mesure_a_l_etat_neutre(self):
        js = open(os.path.join(RACINE, "static", "scolaris.js"), encoding="utf-8").read()
        i = js.index("function fixerTableau")
        corps = js[i:i + 3000]
        self.assertIn("querySelectorAll('.col-fixe')", corps)
        self.assertLess(corps.index("querySelectorAll('.col-fixe')"), corps.index("cadre.scrollWidth > cadre.clientWidth"))


if __name__ == "__main__":
    unittest.main()
