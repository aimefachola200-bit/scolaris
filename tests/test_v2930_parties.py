import unittest
import m_preparation as P
import epreuves_apc as AP


class T(unittest.TestCase):
    def test_parties(self):
        for e in AP.EPREUVES:
            g = P.apc_parties(e["items"])
            self.assertEqual(sum(len(q) for _t, q in g), len(e["items"]))
            self.assertTrue(len(g) >= 1)
        g = P.apc_parties(AP.EPREUVES[0]["items"])
        self.assertTrue(g[0][0].startswith("Partie 1"))
        self.assertEqual(g[1][1][0][0], "2.1")


if __name__ == "__main__":
    unittest.main()
