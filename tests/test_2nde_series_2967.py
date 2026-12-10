# -*- coding: utf-8 -*-
"""v2.9.55 : épreuves de 2nde par série (générales, commerciales, industrielles, agricoles) : 20 points, corrigés, supports distincts."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import epreuves_apc as AP
import epreuves_2nde_series as S2


class Test2nde(unittest.TestCase):
    def test_couverture(self):
        es = [e for e in AP.EPREUVES if e["niveau"] == "2nde" and e.get("serie")]
        self.assertEqual(len(es), len(S2.S))
        self.assertEqual({e["serie"] for e in es}, {S2.GEN, S2.COM, S2.IND, S2.AGR})
        for e in es:
            self.assertEqual(e["total"], 20, (e["matiere"], e["periode"]))
            self.assertEqual(sum(i["points"] for i in e["items"]), 18)
            self.assertIn(e["periode"], ("1er semestre", "2e semestre"))
            for it in e["items"]:
                self.assertTrue(it["correction"].strip())
        for serie in (S2.GEN, S2.COM, S2.IND, S2.AGR):
            self.assertEqual(sorted({e["periode"] for e in es if e["serie"] == serie}), ["1er semestre", "2e semestre"], serie)
        sup = [e["support"] for e in AP.EPREUVES if e["support"].strip()]
        self.assertEqual(len(sup), len(set(sup)), "supports en double")

    def test_calculs_cles(self):
        txt = " ".join(i["correction"] for e in AP.EPREUVES if e.get("serie") == S2.COM for i in e["items"])
        for v in ("15 500", "18 290", "16 461", "476 406", "3 100 000", "1 500 000"):
            self.assertIn(v, txt)
        self.assertEqual(round(12500 * 1.24 * 1.18), 18290)
        self.assertEqual(round(18290 * 0.9), 16461)
        self.assertEqual(round(400000 * 1.06 ** 3), 476406)
        self.assertEqual(150000 + 850000 + 1200000 + 600000 + 300000, 3100000)
        self.assertAlmostEqual(3.14 * 0.1 * 1500 / 60, 7.85, 2)
        self.assertAlmostEqual(1500 / (2 * 3.14 * 1500 / 60), 9.55, 2)


if __name__ == "__main__":
    unittest.main()
