# -*- coding: utf-8 -*-
"""v2.9.48 : banque d'epreuves du secondaire sans noms d'etablissements, scindee et rangee."""
import json, os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import banque_nettoyage as BN

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def brute():
    with open(os.path.join(RACINE, "static", "banque_secondaire.json"), encoding="utf-8") as f:
        return json.load(f)["epreuves"]


class TestBanque(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.brut = brute()
        cls.net = BN.nettoyer_banque(cls.brut)

    def test_sans_noms_etablissements(self):
        interdit = re.compile(r"(?i)hibiscus|\bCEG\s+[A-ZÉ]{3,}|\bCS\s+[A-ZÉ]{3,}|collège\s+catholique|ann[ée]e\s+scolaire\s*:|DDESTFP|B\.?P\s*:\s*\d")
        for e in self.net:
            m = interdit.search(e["texte"])
            self.assertIsNone(m, (e["id"], m and m.group(0)))

    def test_scinde_et_ranges(self):
        self.assertGreaterEqual(len(self.net), len(self.brut))
        ids = [e["id"] for e in self.net]
        self.assertEqual(ids, list(range(1, len(self.net) + 1)))
        ordre = [BN.CLASSES.index(e["niveau"]) for e in self.net]
        self.assertEqual(ordre, sorted(ordre))
        for e in self.net:
            self.assertTrue(e["items"])
            self.assertTrue(e["periode"])

    def test_document_allemand_multi_classes(self):
        brut = [b for b in self.brut if "FACH: Deutsch KLASSE: 4eme" in b["texte"]]
        self.assertTrue(brut)
        segs = BN.segmenter(brut[0]["texte"], "Allemand", "4e")
        self.assertGreaterEqual(len(segs), 4)

    def test_primaire_exclu(self):
        for e in self.net:
            self.assertFalse(BN.est_primaire(e["texte"]))

    def test_idempotent(self):
        deux = BN.nettoyer_banque(self.net)
        self.assertEqual(len(deux), len(self.net))


if __name__ == "__main__":
    unittest.main()
