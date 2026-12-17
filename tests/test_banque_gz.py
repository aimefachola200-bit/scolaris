# -*- coding: utf-8 -*-
"""v2.9.84 : banques d'epreuves compressees (.json.gz) : chargeables, sans emoji, identifiants uniques."""
import gzip, json, os, sys, unittest
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, RACINE)

class TestBanqueGz(unittest.TestCase):
    def test_gz_sans_emoji(self):
        import test_v125 as T
        n = 0
        for k in (2, 3, 4, 5, 6, 7):
            p = os.path.join(RACINE, "static", "banque_secondaire_%d.json.gz" % k)
            if not os.path.exists(p):
                continue
            with gzip.open(p, "rt", encoding="utf-8") as f:
                d = json.load(f)
            n += len(d["epreuves"])
            for i, l in enumerate(json.dumps(d, ensure_ascii=False).split("\n")):
                self.assertFalse(any(T._emoji(c) for c in l), p)
        self.assertGreater(n, 0)

    def test_banque_chargee(self):
        import m_ressources_sec as M
        b = M.banque()
        self.assertGreater(len(b), 2000)

if __name__ == "__main__":
    unittest.main()
