import unittest
import m_preparation as P


class T(unittest.TestCase):
    def test_reponse_sous_question(self):
        r = P.repartir_ligne(["Phase", "Quel mot ?\nC’est le mot soleil.", "x"])
        self.assertEqual(r[1], "Quel mot ?")
        self.assertIn("C’est le mot soleil.", r[2])

    def test_consigne_non_deplacee(self):
        r = P.repartir_ligne(["Phase", "Que vois-tu ?\nObserve l'image.", "x"])
        self.assertIn("Observe l'image.", r[1])


if __name__ == "__main__":
    unittest.main()
