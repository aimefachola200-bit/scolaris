# -*- coding: utf-8 -*-
"""v2.9.42 : sujets d'expression écrite (vie courante, thèmes étudiés, longueur) et épreuves d'éveil plus développées."""
import unittest

PROG = {"es": {"refs": "", "sas": [(3, "Le respect du code de la route"), (4, "La propreté du quartier")], "fiches": {}},
        "est": {"refs": "", "sas": [(5, "L'eau potable"), (6, "Le paludisme")], "fiches": {}}, "francais": {"refs": "x"}, "maths": {"refs": "m"}}


class T(unittest.TestCase):
    def _gen(self, cours, per, code):
        import banque_epreuves as B
        e = [x for x in B.organigramme(cours) if x["code"] == code][0]
        return B.generer(cours, per, e, PROG)

    def test_expression_longue_et_themes(self):
        for cours in ("CE2", "CM1", "CM2"):
            for per in ("T1", "T2", "FA"):
                d = self._gen(cours, per, "expr")
                self.assertGreaterEqual(len(d["contexte"].split()), 60, (cours, per))
                self.assertIn("Le respect du code de la route", d["contexte"])
                q = " ".join(x["q"] for x in d["consignes"][0]["questions"])
                self.assertIn("notions", q)

    def test_eveil_support_et_questions(self):
        for cours in ("CE2", "CM1", "CM2"):
            for code in ("es", "est"):
                d = self._gen(cours, "T2", code)
                self.assertGreaterEqual(len(d["support"].split()), 60)
                self.assertEqual([len(i["questions"]) for i in d["consignes"][:3]], [4, 4, 4])
                self.assertAlmostEqual(sum((q["pts"] or 0) for i in d["consignes"] for q in i["questions"]), 20, 1)

    def test_petites_classes_inchangees(self):
        d = self._gen("CP", "T2", "es")
        self.assertEqual(d.get("support", ""), "")


if __name__ == "__main__":
    unittest.main()
