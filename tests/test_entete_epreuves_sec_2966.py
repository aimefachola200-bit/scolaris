# -*- coding: utf-8 -*-
"""v2.9.54 : chaque épreuve du secondaire (banque et APC) porte l'en-tête officiel (ministère, république, direction, année, classe, durée, nom).
Exécuté dans un sous-processus (édition sec_publique) pour ne pas dépendre de l'ordre des tests. # 2970"""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = r'''
import html, os, re, sys, tempfile
RACINE = os.getcwd(); sys.path.insert(0, RACINE)
_m = re.search(r'environ\.get\("([A-Z0-9]+)_EDITION"\)', open(os.path.join(RACINE, "config.py"), encoding="utf-8").read())
PRE = _m.group(1) if _m else "SCOLARIS"
os.environ[PRE + "_EDITION"] = "sec_publique"; os.environ[PRE + "_DATA"] = tempfile.mkdtemp(prefix="entsec_")
from app import app, ex
from werkzeug.security import generate_password_hash
MARQUES = ("MINISTÈRE DES ENSEIGNEMENTS SECONDAIRE", "RÉPUBLIQUE DU BÉNIN", "DIRECTION DÉPARTEMENTALE", "ANNÉE SCOLAIRE", "CLASSE", "DURÉE", "Nom et prénoms")
app.config["TESTING"] = True
with app.app_context():
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
c = app.test_client()
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}, follow_redirects=True).status_code == 200
def verifier(url):
    r = c.get(url)
    assert r.status_code == 200, (url, r.status_code)
    t = html.unescape(r.data.decode())
    for m in MARQUES:
        assert m in t, (url, m)
import m_ressources_sec as RS
import epreuves_apc as AP
with app.app_context():
    ban = RS.banque()
for e in (ban[0], ban[len(ban) // 2], ban[-1]):
    verifier("/ressources-secondaire/epreuve/%s" % e["id"])
for i in (0, len(AP.EPREUVES) // 2, len(AP.EPREUVES) - 1):
    verifier("/ressources-secondaire/apc/%d" % i)
print("OK")
'''


class TestEntete(unittest.TestCase):
    def test_banque_et_apc(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-1500:])
        self.assertIn("OK", r.stdout)


if __name__ == "__main__":
    unittest.main()
