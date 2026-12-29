# -*- coding: utf-8 -*-
"""3096 : banque d'epreuves du secondaire : situation et supports avant les consignes, sans caracteres parasites ni pieds de page."""
import re
import unittest

import banque_ordre as BO

SUJET = """Consignes
1) Identifie le theme du texte.
2) Releve deux figures de style dans le texte.
SITUATION D'EVALUATION
Les eleves de ta classe preparent une exposition sur la paix dans le monde et te demandent de lire le texte suivant pour en extraire des arguments utiles a leur travail collectif de la semaine.
Texte :
La paix est un bien precieux que chacun doit proteger dans sa famille, dans son quartier et dans son pays, par le dialogue constant.
Consignes
3) Redige un paragraphe argumentatif sur la paix."""


class Ordre(unittest.TestCase):
    def test_situation_avant_consignes(self):
        r = BO.corriger(SUJET)
        self.assertLess(r.index("SITUATION D'EVALUATION"), r.index("1) Identifie"))
        self.assertLess(r.index("Texte :"), r.index("1) Identifie"))
        self.assertEqual(BO._mots(r), BO._mots(SUJET))

    def test_ordre_deja_bon_inchange(self):
        s = "SITUATION D'EVALUATION\n" + "mot " * 60 + "\nConsignes\n1) Question une.\n"
        self.assertEqual(BO.corriger(s), s.strip())

    def test_parasites_et_pieds(self):
        t = "Le texte parle de la coo\x02peration.\nCOMPOSITION DU DEUXIEME TRIMESTRE 2021-2022/ CCS DJOUGOU Page 7 sur 16\nSuite du texte."
        r = BO.corriger(t)
        self.assertIn("coo-peration", r)
        self.assertNotIn("Page 7", r)
        self.assertNotIn("\x02", r)


class Banque(unittest.TestCase):
    def test_banque_lycee(self):
        import m_ressources_sec as M
        b = M.banque()
        ly = [e for e in b if e["niveau"] in ("2nde", "1ère", "Tle")]
        self.assertGreater(len(ly), 1000)
        self.assertEqual(sum(1 for e in b if "\x02" in e["texte"]), 0)
        sup = re.compile(r"^\s*(Support|Texte|Document|Corpus|Situation)", re.I | re.M)
        cons = re.compile(r"^\s*(Consignes?|Questions?)\b", re.I | re.M)
        mal = sum(1 for e in ly if sup.search(e["texte"]) and cons.search(e["texte"]) and cons.search(e["texte"]).start() < sup.search(e["texte"]).start())
        self.assertLess(mal, 25, mal)


if __name__ == "__main__":
    unittest.main()
