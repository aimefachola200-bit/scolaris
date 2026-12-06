# -*- coding: utf-8 -*-
"""v2.9.38 : volume des textes (lecture, dictée, mathématiques CM, épreuves 6e-Tle)."""
import unittest


class TestVolume(unittest.TestCase):
    def test_lectures_cm_longues(self):
        import banque_textes as BX
        for c in ("CM1", "CM2"):
            for p in ("T1", "T2", "T3", "FA"):
                t = BX.T[(c, p)]
                self.assertGreaterEqual(len(t["texte"].split()), 140, (c, p))
                self.assertGreaterEqual(len(t["items"][0]), 3)
                self.assertGreaterEqual(len(t["items"][1]), 3)

    def test_dictees_longues(self):
        import banque_dictees as BD
        for c in ("CM1", "CM2"):
            for p in ("T1", "T2", "T3", "FA"):
                self.assertGreaterEqual(len(BD.dictee(c, p)[1].split()), 80, (c, p))
        for p in ("C1", "C2", "C3"):
            self.assertGreaterEqual(len(BD.dictee("CM2", p)[1].split()), 85)
            self.assertEqual(len(BD.dictee("CM2", p)[2]), 3)

    def test_maths_cm(self):
        import epreuves_maths as M
        for c in ("CM1", "CM2"):
            for v in (0, 1, 2):
                ctx, _t, items = M.maths(c, "T2", 3, v)
                self.assertGreaterEqual(len(ctx.split()), 120)
                self.assertEqual([len(i["questions"]) for i in items[:3]], [4, 4, 4])
                self.assertAlmostEqual(sum(q["pts"] for i in items for q in i["questions"]), 20, 1)

    def test_secondaire(self):
        import epreuves_apc as AP
        import volume_textes as VT
        mes = VT.epreuves_sec(AP.E)          # les 13 épreuves ajoutées (indépendant de l'ordre de la liste globale)
        self.assertEqual(len(mes), 13)
        for e in mes:
            self.assertEqual(e["total"], 20, (e["matiere"], e["niveau"]))
            self.assertGreaterEqual(len(e["items"]), 6)
        fr = [e for e in mes if e["matiere"] == "Français"]
        self.assertEqual(len(fr), 6)
        for e in fr:
            self.assertGreaterEqual(len(e["support"].split()), 150)


if __name__ == "__main__":
    unittest.main()
