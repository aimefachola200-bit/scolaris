import unittest
import cahiers_ecriture as C


class T(unittest.TestCase):
    def test_pdf(self):
        for n in C.NIVEAUX:
            self.assertGreaterEqual(len(C.sommaire(n)), 20)
            for ens in (False, True):
                self.assertEqual(C.pdf(n, ens)[:4], b"%PDF")


if __name__ == "__main__":
    unittest.main()
