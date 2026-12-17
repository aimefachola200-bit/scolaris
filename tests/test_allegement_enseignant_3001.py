# -*- coding: utf-8 -*-
"""v3.0.1 : application Enseignant du primaire allegee ; liste du secondaire paginee."""
import os, re, unittest
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lire = lambda f: open(os.path.join(R, f), encoding="utf-8").read()


class T(unittest.TestCase):
    def test_apk_enseignant_allege(self):
        self.assertIn('else "prim"', lire("packaging/android_autonome/preparer.py"))
        self.assertNotIn('edition == "enseignant"', lire("packaging/android_autonome/preparer.py"))

    def test_paquet_maj_enseignant_primaire(self):
        s = lire("maj_auto.py")
        self.assertNotIn('config.EDITION == "enseignant":\n        return ""', s)

    def test_pagination(self):
        self.assertIn("lignes[(pg - 1) * 100:pg * 100]", lire("m_ressources_sec.py"))
        self.assertEqual(lire("templates/ress_sec.html").count("{{ pager }}"), 2)

    def test_exclusion_banque_primaire(self):
        import sys
        sys.path.insert(0, os.path.join(R, "packaging"))
        import fabriquer_maj as FM
        self.assertTrue(FM.exclu("prim", "banque_secondaire_7.json.gz", {}))
        self.assertFalse(FM.exclu("sec", "banque_secondaire_7.json.gz", {}))


if __name__ == "__main__":
    unittest.main()
