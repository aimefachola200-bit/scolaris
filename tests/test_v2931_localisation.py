import unittest
import m_localisation as L


class T(unittest.TestCase):
    def test_arbre(self):
        a = L.arbre()
        self.assertEqual(len(a), 12)
        self.assertEqual(sum(len(v) for v in a.values()), 118)
        self.assertIn("SEME-PODJI 1", a["Ouémé"])
        self.assertIn("DJAKOTOMEY 2", a["Couffo"])
        self.assertIn("POBE", a["Plateau"])
        self.assertTrue(L.valide("Plateau", "POBE", "Pobè"))
        self.assertFalse(L.valide("Plateau", "ABOMEY", ""))
        self.assertFalse(L.valide("Inconnu", "POBE"))


if __name__ == "__main__":
    unittest.main()
