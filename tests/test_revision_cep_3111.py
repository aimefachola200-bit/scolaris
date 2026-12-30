# -*- coding: utf-8 -*-
"""3111 : révision du CEP — épreuves de CM2 avec corrigés (enseignant, PDF, accès élève protégé)."""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = r'''
import io, json, os, sys, tempfile
sys.path.insert(0, os.getcwd())
os.environ["GESCOL_EDITION"] = os.environ["SCOLARIS_EDITION"] = "publique"
os.environ["GESCOL_DATA"] = tempfile.mkdtemp(); os.environ["SCOLARIS_DATA"] = tempfile.mkdtemp()
from app import app, q, ex
app.config["TESTING"] = True
from werkzeug.security import generate_password_hash
with app.app_context():
    if not q("SELECT 1 FROM utilisateurs WHERE identifiant='ens1'", un=True):
        ex("INSERT INTO utilisateurs (identifiant, nom, role, mdp_hash) VALUES (?,?,?,?)", ("ens1", "ADJOVI Paul", "enseignant", generate_password_hash("demo1234")))
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='ens1'", (generate_password_hash("demo1234"),))
c = app.test_client()
assert c.post("/login", data={"identifiant": "ens1", "mdp": "demo1234"}).status_code == 302
t = c.get("/revision-cep").get_data(as_text=True)
assert "Mathématiques" in t and "Épreuve 13" in t, t[:300]
t = c.get("/revision-cep/maths/1").get_data(as_text=True)
assert "Adissa" in t and "506 250" not in t
t = c.get("/revision-cep/maths/1?corrige=1").get_data(as_text=True)
assert "506 250" in t
for cors in ("", "?corrige=1"):
    r = c.get("/revision-cep/es/3.pdf" + cors)
    assert r.status_code == 200 and r.data.startswith(b"%PDF"), r.status_code
assert c.get("/revision-cep/xx/1").status_code == 404
assert app.test_client().get("/eleve/revision-cep").status_code == 302
d = json.load(open("static/revision_cep.json", encoding="utf-8"))
assert [len(d[k]) for k in ("maths", "es", "est", "expression", "questions", "cartes", "dictees")] == [13, 17, 8, 12, 5, 12, 44]
t = c.get("/revision-cep/dictees/1?corrige=1").get_data(as_text=True)
assert "camionnette" in t
t = c.get("/revision-cep/cartes/1").get_data(as_text=True)
assert "static/revision_cep/" in t
assert c.get("/static/revision_cep/image11.png").status_code == 200
for u in ("/revision-cep/cartes/3.pdf", "/revision-cep/questions/5.pdf?corrige=1", "/revision-cep/dictees/7.pdf?corrige=1"):
    r = c.get(u)
    assert r.status_code == 200 and r.data.startswith(b"%PDF"), u
assert "décentralisation" in c.get("/revision-cep/questions/1?corrige=1").get_data(as_text=True)
print("RV-OK")
'''


class T(unittest.TestCase):
    def test_parcours(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=600)
        self.assertIn("RV-OK", r.stdout, r.stdout[-1500:] + r.stderr[-3000:])


if __name__ == "__main__":
    unittest.main()
