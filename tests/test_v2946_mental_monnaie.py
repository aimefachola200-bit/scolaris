# -*- coding: utf-8 -*-
"""v2.9.46 : calcul mental CM1/CM2 : grands nombres, euro, dollar (réponses calculées)."""
import os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import calcul_mental as CM


def val(s):
    return int(re.sub(r"[^0-9]", "", s.split("$")[0].split("€")[0].split("F")[0]) or 0)


class T(unittest.TestCase):
    def test_themes(self):
        codes1 = [f["code"] for f in CM.fiches("CM1")]
        codes2 = [f["code"] for f in CM.fiches("CM2")]
        for c in ("gn_mil", "euro_p"):
            self.assertIn(c, codes1)
        for c in ("gn_mrd", "euro", "dollar"):
            self.assertIn(c, codes2)

    def test_conversions(self):
        for f in CM.fiches("CM2"):
            if f["code"] == "euro":
                for q, a in f["brule"]:
                    m = re.match(r"([\d ]+) € en francs", q)
                    if m:
                        self.assertEqual(val(a), int(m.group(1).replace(" ", "")) * 656)
            if f["code"] == "dollar":
                for q, a in f["brule"]:
                    t = int(re.search(r"1 \$ = (\d+) F", q).group(1))
                    m = re.match(r"([\d ]+) \$ en francs", q)
                    if m:
                        self.assertEqual(val(a), int(m.group(1).replace(" ", "")) * t)
                    m = re.match(r"([\d ]+) F en dollars", q)
                    if m:
                        self.assertEqual(val(a) * t, int(m.group(1).replace(" ", "")))


if __name__ == "__main__":
    unittest.main()
