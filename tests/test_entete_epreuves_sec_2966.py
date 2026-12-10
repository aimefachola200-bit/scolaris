# -*- coding: utf-8 -*-
"""v2.9.54 : chaque épreuve du secondaire (banque et APC) porte l'en-tête officiel (ministère, république, direction, année, classe, durée, nom)."""
import html
import os
import re
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
_m = re.search(r'environ\.get\("([A-Z0-9]+)_EDITION"\)', open(os.path.join(RACINE, "config.py"), encoding="utf-8").read())
PRE = _m.group(1) if _m else "SCOLARIS"
os.environ[PRE + "_EDITION"] = "sec_publique"
os.environ[PRE + "_DATA"] = tempfile.mkdtemp(prefix="entsec_")

from app import app  # noqa: E402

MARQUES = ("MINISTÈRE DES ENSEIGNEMENTS SECONDAIRE", "RÉPUBLIQUE DU BÉNIN", "DIRECTION DÉPARTEMENTALE", "ANNÉE SCOLAIRE", "CLASSE", "DURÉE", "Nom et prénoms")


class TestEntete(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.c = app.test_client()
        from werkzeug.security import generate_password_hash
        with app.app_context():
            from app import ex
            ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
        assert cls.c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}, follow_redirects=True).status_code == 200

    def _verifier(self, url):
        r = self.c.get(url)
        self.assertEqual(r.status_code, 200, url)
        t = html.unescape(r.data.decode())
        for m in MARQUES:
            self.assertIn(m, t, (url, m))

    def test_banque_et_apc(self):
        import m_ressources_sec as RS
        import epreuves_apc as AP
        with app.app_context():
            ban = RS.banque()
        for e in (ban[0], ban[len(ban) // 2], ban[-1]):
            self._verifier(f"/ressources-secondaire/epreuve/{e['id']}")
        for i in (0, len(AP.EPREUVES) // 2, len(AP.EPREUVES) - 1):
            self._verifier(f"/ressources-secondaire/apc/{i}")


if __name__ == "__main__":
    unittest.main()
