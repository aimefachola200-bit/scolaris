# -*- coding: utf-8 -*-
"""3097 : fiche de préparation Word : filigrane du titulaire (comme le PDF), sous-discipline et intitulé dans le document."""
import io
import os
import subprocess
import sys
import unittest
import zipfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIXE = "SCOLARIS" if os.path.exists(os.path.join(RACINE, "SCOLARIS.md")) or "scolaris" in RACINE.lower() else "GESCOL"

SCRIPT = r'''
import io, os, sys, tempfile, zipfile
P = os.environ["PREFIXE_SCRIPT"]
for pre in ("GESCOL", "SCOLARIS"):
    os.environ[pre + "_EDITION"] = "publique"; os.environ[pre + "_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.getcwd())
import config
from app import app, q, ex
from werkzeug.security import generate_password_hash
app.config["TESTING"] = True
with app.app_context():
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
    ce2 = ex("INSERT INTO classes (nom, niveau, frais_scolarite, ecole_id, titulaire_nom) VALUES ('CE2 P','CE2',0,1,'DOSSOU Jean')") if "titulaire_nom" in {r[1] for r in q("PRAGMA table_info(classes)")} else ex("INSERT INTO classes (nom, niveau, frais_scolarite, ecole_id) VALUES ('CE2 P','CE2',0,1)")
import m_preparation as MP
C = MP.corpus()
f = next(x for x in C["fiches"] if x["cours"] == "CE2" and x["matiere"] == "francais" and x.get("sous_matiere"))
c = app.test_client()
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
r = c.get(f"/preparation/fiches/{f['id']}.docx?classe={ce2}")
assert r.status_code == 200, r.status_code
z = zipfile.ZipFile(io.BytesIO(r.data))
assert "word/header1.xml" in z.namelist(), z.namelist()
ent = z.read("word/header1.xml").decode("utf-8")
assert "DOSSOU" in ent or "CE2 P" in ent, ent[-400:]
doc = z.read("word/document.xml").decode("utf-8")
assert f["sous_matiere"].split()[0] in doc, f["sous_matiere"]
assert "Sous-matière" in doc
print("OK")
'''


class FicheWord(unittest.TestCase):
    def test_filigrane_et_sous_discipline(self):
        env = dict(os.environ, PREFIXE_SCRIPT=PREFIXE)
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, env=env, capture_output=True, text=True, timeout=900)
        self.assertIn("OK", r.stdout, r.stdout[-800:] + r.stderr[-1500:])


if __name__ == "__main__":
    unittest.main()
