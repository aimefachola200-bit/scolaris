import unittest
import m_bibliotheque as B


class T(unittest.TestCase):
    def test_groupes(self):
        g = B.rubriques(lambda ep: True)
        self.assertTrue(all(lst for _g, lst in g))
        self.assertEqual([x for x, _ in g][0], "Préparer la classe")
        self.assertEqual(B.rubriques(lambda ep: False), [])


if __name__ == "__main__":
    unittest.main()
