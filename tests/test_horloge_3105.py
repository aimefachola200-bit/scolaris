# -*- coding: utf-8 -*-
"""3105 : l'horloge (date et heure) est chargee dans le gabarit de base."""
import os
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class T(unittest.TestCase):
    def test_horloge(self):
        base = open(os.path.join(RACINE, "templates", "base.html"), encoding="utf8").read()
        self.assertIn("horloge.js", base)
        js = open(os.path.join(RACINE, "static", "horloge.js"), encoding="utf8").read()
        self.assertIn("bh-horloge", js)
        self.assertIn("barre-haut", js)


if __name__ == "__main__":
    unittest.main()
