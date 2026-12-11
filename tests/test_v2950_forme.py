# -*- coding: utf-8 -*-
"""v2.9.50 : mise en forme APC des epreuves de la banque, support/tache, nouvelles figures, mathematiques completes."""
import json, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import xml.dom.minidom as MD
import banque_nettoyage as BN
import epreuve_forme as EF
import epreuves_apc as AP
import epreuves_maths_periodes as MP
import figures as F

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestForme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(RACINE, "static", "banque_secondaire.json"), encoding="utf-8") as f:
            cls.net = BN.nettoyer_banque(json.load(f)["epreuves"])

    def test_chaque_epreuve_a_des_blocs(self):
        for e in self.net:
            bl = EF.blocs_epreuve(e)
            self.assertTrue(bl, e["id"])
            self.assertTrue(any(b["k"] in ("item", "sub", "texte", "comp", "probleme", "puce") for b in bl), e["id"])

    def test_situation_avant_consignes_et_ordre(self):
        txt = "A\nB\nD\n(C )\nC\nO\nF Figure n°1\n\n2 – a) Nomme les angles.\nb) Que représente [EF] ?\n3 – Justifie.\n\nSITUATION D’EVALUATION\nContexte : Gâteau.\n Baké fête son anniversaire.\nProblème 1 1 – Définis :\na- Angle au centre.\nb- Corde."
        bl = EF.structurer(txt)
        k = [b["k"] for b in bl]
        self.assertLess(k.index("situation"), k.index("item"))
        nums = [b["n"] for b in bl if b["k"] == "item"]
        self.assertEqual(nums, [1, 2, 3])
        self.assertEqual(k.count("figure"), 1)

    def test_un_item_par_ligne(self):
        bl = EF.structurer("Consignes\nC1- Compréhension 1- Dis le thème. 2- Donne l’âge. 3- Vrai ou faux ?")
        self.assertEqual([b["n"] for b in bl if b["k"] == "item"], [1, 2, 3])

    def test_idempotent_et_sans_perte(self):
        txt = "1 – Calcule 3 + 4.\na) Justifie.\nb) Conclus."
        self.assertEqual(EF.structurer(txt), EF.structurer(txt))
        joint = " ".join(b["t"] for b in EF.structurer(txt))
        for mot in ("Calcule", "Justifie", "Conclus"):
            self.assertIn(mot, joint)


class TestFigures(unittest.TestCase):
    CAS = {"triangle_rectangle": dict(ab="AB = 3 cm", ac="AC = 4 cm"), "thales": dict(ab="AB = 9 cm"), "repere": {}, "droite_graduee": {}, "pave": dict(L="8 dm"),
           "cylindre": dict(r="3 cm"), "cone": dict(r="4 cm"), "histogramme": {}, "courbe_affine": dict(a=2, b=1), "rectangle_cote": dict(L="24 m", l="15 m"),
           "cycle_eau": {}, "chaine_alimentaire": {}, "thermometre": dict(t=38), "balance": dict(gauche="500 g"), "polygone_regulier": dict(n=6)}

    def test_svg_et_png(self):
        for nom, p in self.CAS.items():
            MD.parseString(F.svg(nom, **p))
            self.assertEqual(F.png(nom, **p)[:4], b"\x89PNG")

    def test_regles_de_detection(self):
        self.assertTrue(any(n == "thales" for n, _p, _l in F.pour_lecon("théorème de Thalès")))
        self.assertTrue(any(n == "cycle_eau" for n, _p, _l in F.pour_lecon("le cycle de l'eau")))


class TestMathsComplets(unittest.TestCase):
    def test_support_tache_figures(self):
        L = [e for e in AP.EPREUVES if e.get("periode") and e["matiere"] == "Mathématiques"]
        # 2969 : plusieurs epreuves par periode possibles ; on exige 18 periodes couvertes
        self.assertEqual(len({(e["niveau"], e["periode"]) for e in L}), 18)
        for e in L:
            self.assertTrue(e["support"].strip(), (e["niveau"], e["periode"]))
            self.assertTrue(e["tache"].strip())
            for nom, p, leg in e.get("figures") or []:
                MD.parseString(F.svg(nom, **p))
        for cle in {(e["niveau"], e["periode"]) for e in L}:
            self.assertTrue(any(e.get("figures") for e in L if (e["niveau"], e["periode"]) == cle), cle)

    def test_toutes_les_epreuves_ont_tache_et_situation(self):
        for e in AP.EPREUVES:
            self.assertTrue(e["tache"].strip() and e["situation"].strip())


if __name__ == "__main__":
    unittest.main()
