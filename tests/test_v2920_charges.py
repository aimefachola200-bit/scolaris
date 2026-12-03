# -*- coding: utf-8 -*-
"""v2.9.20 : cahiers des charges du réseau d'animation pédagogique (enseignant, directeur, RUP, CP, C/CS)."""
import os
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.environ.setdefault("SCOLARIS_EDITION", "ecole")
os.environ.setdefault("SCOLARIS_DATA", tempfile.mkdtemp(prefix="scolaris_v2920_"))

import cahiers_charges as CC  # noqa: E402


class TestDonnees(unittest.TestCase):
    def test_structure(self):
        self.assertEqual([n["cle"] for n in CC.NIVEAUX], ["enseignant", "directeur", "rup", "cp", "ccs"])
        nb = {n["cle"]: sum(len(d["criteres"]) for d in n["domaines"]) for n in CC.NIVEAUX}
        self.assertEqual(nb, {"enseignant": 11, "directeur": 21, "rup": 8, "cp": 16, "ccs": 23})
        for n in CC.NIVEAUX:
            for d in n["domaines"]:
                nums = [i["n"] for i in d["criteres"]]
                self.assertEqual(nums, list(range(1, len(nums) + 1)), (n["cle"], d["nom"]))
                for i in d["criteres"]:
                    self.assertTrue(i["critere"] and i["indicateurs"], (n["cle"], d["nom"], i["n"]))
        self.assertEqual(len(CC.MORALE), 6)

    def test_page(self):
        import subprocess
        prefixe = "GESCOL" if os.path.exists(os.path.join(RACINE, "GESCOL_PUBLIC.md")) else "SCOLARIS"
        script = r'''
import os, sys, tempfile
P = os.environ["PREFIXE_SCRIPT"]
os.environ[P + "_DATA"] = tempfile.mkdtemp(); os.environ[P + "_SANS_PRECHARGEMENT"] = "1"
sys.path.insert(0, os.getcwd())
from app import app, ex
import config
app.config["TESTING"] = True
with app.app_context():
    ex("UPDATE utilisateurs SET doit_changer_mdp=0 WHERE identifiant='admin'")
c = app.test_client(); c.get("/login")
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
r = c.get("/cahiers-des-charges")
if config.secondaire():
    assert r.status_code == 302, r.status_code
else:
    t = r.get_data(as_text=True)
    assert r.status_code == 200, r.status_code
    for mot in ("Responsable d\u2019unit\u00e9 p\u00e9dagogique", "Chef de circonscription scolaire", "Morale professionnelle", "Le directeur tient", "date-\u00e9cole-classe-enseignant"):
        assert mot in t, mot
    assert "cahiers_des_charges" not in t
r = c.get("/textes-officiels")
assert r.status_code == 200 and "/cahiers-des-charges" in r.get_data(as_text=True) or config.secondaire()
print("OK-CDC")
'''
        r = subprocess.run([sys.executable, "-c", script], cwd=RACINE, capture_output=True, text=True,
                           env=dict(os.environ, PREFIXE_SCRIPT=prefixe), timeout=300)
        self.assertIn("OK-CDC", r.stdout, r.stdout[-2000:] + r.stderr[-4000:])


if __name__ == "__main__":
    unittest.main()
