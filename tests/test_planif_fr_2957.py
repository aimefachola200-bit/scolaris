# -*- coding: utf-8 -*-
"""v2.9.44 — planification mensuelle : unités de français dans l'ordre (2 semaines chacune), congés vides, pas de case vide en semaine
de classe, répartition des plages. Lancer : python3 -m unittest tests.test_planif_fr_2957"""
import os
import sys
import re
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
_m = re.search(r'environ\.get\("([A-Z0-9]+)_EDITION"\)', open(os.path.join(RACINE, "config.py"), encoding="utf-8").read())
os.environ.setdefault((_m.group(1) if _m else "SCOLARIS") + "_DATA", tempfile.mkdtemp(prefix="pmfr_"))   # SCOLARIS ou GESCOL
import m_synoptique as MS  # noqa: E402

SEM = [{"du": "2026-12-07", "au": "2026-12-11"}, {"du": "2026-12-14", "au": "2026-12-18"}, {"du": "2026-12-21", "au": "2026-12-25"},
       {"du": "2026-12-28", "au": "2026-12-31"}, {"du": "", "au": ""}]


class TestPlanifFr(unittest.TestCase):
    def test_unites_ordre(self):
        self.assertEqual(MS.unites_francais("U10 SA6 2ème séanceàU12 SA4"), ([10, 11, 12], 1))
        self.assertEqual(MS.unites_francais("Révision"), ([], 1))

    def test_ordre_sans_retour(self):
        act = [True, True, True, False, None]
        c = MS.contenu_francais("U5 SA6 3è à séance à U 6 SA7 1ère séance", act, "CM2")
        ref = [x[:2] for x in c["fr_1"][:3]]
        self.assertEqual(ref, ["U5", "U5", "U6"])
        self.assertEqual(c["fr_1"][3:], ["", ""])
        for code in ("fr_2", "fr_4"):
            self.assertTrue(all(c[code][:3]))

    def test_conges_vides(self):
        ligne = {"mois": "Décembre", "francais": "U5 à U6", "maths": "D2 SA1 séance11 à D2 SA1 séance 3", "est": "SA3 Séq3-5"}
        orig = MS.semaines_actives
        MS.semaines_actives = lambda s, a=None: [True, True, False, False, None]
        try:
            c = MS.contenu_pm_depuis_annuelle(ligne, SEM, "CM2")
        finally:
            MS.semaines_actives = orig
        for code, cases in c.items():
            self.assertEqual(cases[4], "")
            if code != "fr_1":
                self.assertEqual(cases[2:4], ["", ""])
        self.assertEqual(c["fr_1"][2:4], ["Congés", "Congés"])
        self.assertTrue(c["maths"][0] and c["maths"][1])
        self.assertTrue(c["est"][0] and c["est"][1])

    def test_plage_sans_case_vide(self):
        r = MS.repartir_texte("D3 SA1 à D3 SA2", [True, True, True, False, None])
        self.assertTrue(all(r[:3]))
        self.assertEqual(r[3:], ["", ""])


if __name__ == "__main__":
    unittest.main()
