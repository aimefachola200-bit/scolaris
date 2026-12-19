# -*- coding: utf-8 -*-
"""v2.9.99 : figures des epreuves de mathematiques du primaire (sujet : donnees ; corrige type : construction)."""
import unittest

import banque_epreuves as B
import epreuves_figures as EF
import epreuves_maths as EM
import figures as F


class T(unittest.TestCase):
    def test_figures_rendues(self):
        for n in ("formes_ci", "symetrie", "rectangle_axes", "rectangle_diagonales", "carre_trace", "cercle_diametre", "angles", "segment_trace"):
            self.assertEqual(F.png(n)[:4], b"\x89PNG")
            self.assertTrue(F.svg(n).startswith("<svg"))

    def test_questions_annotees(self):
        trouve = {}
        for cours in B.COURS:
            for per in [p[0] for p in B.periodes_du_cours(cours)]:
                ctx, _t, cons = EM.maths(cours, per, B.BR.RANG.get(per, 0))
                EF.annoter(ctx, cons)
                for it in cons:
                    for x in it["questions"]:
                        for k in ("fig", "figr"):
                            if x.get(k):
                                trouve.setdefault(cours, set()).add(x[k][0])
                                self.assertEqual(F.png(x[k][0], **x[k][1])[:4], b"\x89PNG")
        self.assertIn("symetrie", trouve["CM2"] | trouve.get("CM1", set()))
        for cours in ("CI", "CP", "CE1", "CE2", "CM1", "CM2"):
            self.assertTrue(trouve.get(cours), cours)

    def test_pas_de_reponse_sur_la_figure_du_sujet(self):
        ctx, _t, cons = EM.maths("CM2", "T1", 0)
        EF.annoter(ctx, cons)
        for it in cons:
            for x in it["questions"]:
                if x.get("fig") and x["fig"][0] == "symetrie":
                    self.assertFalse(x["fig"][1].get("corrige"))


if __name__ == "__main__":
    unittest.main()
