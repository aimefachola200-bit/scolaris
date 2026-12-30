# -*- coding: utf-8 -*-
"""3103 : cahier de conseils — le directeur écrit un avis, l'enseignant ne voit que les siens, PDF signé."""
import os
import subprocess
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = r'''
import io, os, sys, tempfile
sys.path.insert(0, os.getcwd())
os.environ["GESCOL_EDITION"] = os.environ["SCOLARIS_EDITION"] = "publique"
os.environ["GESCOL_DATA"] = tempfile.mkdtemp(); os.environ["SCOLARIS_DATA"] = tempfile.mkdtemp()
from app import app, q, ex
app.config["TESTING"] = True
def _eq(a, b): assert a == b, (a, b)
def _in(a, b): assert a in b, (a, str(b)[:300])
def _nin(a, b): assert a not in b, a
def connecte(ident):
    c = app.test_client()
    r = c.post("/login", data={"identifiant": ident, "mdp": "demo1234"})
    assert r.status_code == 302
    return c
from werkzeug.security import generate_password_hash
with app.app_context():
    for ident, nom, role in (("directeur", "Direction", "directeur"), ("ens1", "ADJOVI Paul", "enseignant"), ("ens2", "HOUNSA Marie", "enseignant")):
        if not q("SELECT 1 FROM utilisateurs WHERE identifiant=?", (ident,), un=True):
            ex("INSERT INTO utilisateurs (identifiant, nom, role, mdp_hash) VALUES (?,?,?,?)", (ident, nom, role, generate_password_hash("demo1234")))
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant IN ('directeur','ens1','ens2')", (generate_password_hash("demo1234"),))
d = connecte("directeur")
for nom, avis in (("ADJOVI Paul", "Bonne tenue de classe"), ("HOUNSA Marie", "Revoir les fiches de maths")):
    r = d.post("/reg/conseils/avis/0", data={"date": "2026-11-10", "enseignant": nom, "origine": "Visite de classe", "avis": avis})
    _eq(r.status_code, 302)
t = d.get("/reg/conseils/avis").get_data(as_text=True)
_in("Bonne tenue de classe", t)
_in("Revoir les fiches de maths", t)
e = connecte("ens1")
t = e.get("/reg/conseils/avis").get_data(as_text=True)
_in("Bonne tenue de classe", t)
_nin("Revoir les fiches de maths", t)
with app.app_context():
    rid = q("SELECT id FROM reg_conseils_avis WHERE enseignant='HOUNSA Marie'", un=True)["id"]
_eq(e.get(f"/reg/conseils/avis/{rid}.pdf").status_code, 404)
r = e.get("/reg/conseils/avis.pdf")
_eq(r.status_code, 200)
import pypdf
tp = "".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(r.data)).pages)
_in("ADJOVI", tp)
_nin("HOUNSA", tp)
_in(e.post("/reg/conseils/avis/0", data={"enseignant": "X"}).status_code, (302, 403))
with app.app_context():
    _eq(q("SELECT COUNT(*) n FROM reg_conseils_avis", un=True)["n"], 2)

print("CC-OK")
'''


class T(unittest.TestCase):
    def test_parcours(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=600)
        self.assertIn("CC-OK", r.stdout, r.stdout[-2000:] + r.stderr[-4000:])


if __name__ == "__main__":
    unittest.main()
