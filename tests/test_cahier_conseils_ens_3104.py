# -*- coding: utf-8 -*-
"""3104 : cahier de conseils dans GESCOL Enseignant — l'enseignant note lui-même l'avis reçu et l'imprime pour signature."""
import os
import subprocess
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = r'''
import io, os, sys, tempfile
sys.path.insert(0, os.getcwd())
os.environ["GESCOL_EDITION"] = os.environ["SCOLARIS_EDITION"] = "enseignant"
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
c = app.test_client()
d = dict(nom="Houngbo", prenoms="Afiavi Rosine", sexe="F", nip="1234567890", matricule="MAT-77", grade="B1-5",
         categorie="ACDPE", statut="Titulaire", date_naissance="1990-04-02", lieu_naissance="Pobè", telephone="0197000000", email="",
         date_prise_service="2015-10-01", date_service_ecole="2022-10-01", diplome_academique="BAC D", diplome_academique_annee="2010",
         diplome_pro="CEAP et CAP", diplome_pro_annee="2018", ecole_nom="EPP Issaba Centre", secteur="publique", cs="Pobè",
         departement="Plateau", commune="Pobè", directeur_nom="ADJAHO Paul", directeur_tel="0196000000", ecole_telephone="",
         ccs_nom="KOTO Marc", identifiant="afiavi", mdp="motdepasse1", confirmation="motdepasse1",
         classe_nom_1="CM2 A", classe_niveau_1="CM2")
_eq(c.post("/enseignant/premier-lancement", data=d).status_code, 302)
r = c.post("/reg/conseils/avis/0", data={"date": "2026-11-10", "enseignant": "Houngbo Afiavi", "origine": "Visite de classe",
                                          "avis": "Bonne gestion du temps", "conseils": "Varier les activités"})
_eq(r.status_code, 302)
t = c.get("/reg/conseils/avis").get_data(as_text=True)
_in("Bonne gestion du temps", t)
_in("Cahier de conseils", c.get("/enseignant/tableau").get_data(as_text=True))
r = c.get("/reg/conseils/avis.pdf")
_eq(r.status_code, 200)
assert (r.data.startswith(b"%PDF"))

print("CC-OK")
'''


class T(unittest.TestCase):
    def test_parcours(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=600)
        self.assertIn("CC-OK", r.stdout, r.stdout[-2000:] + r.stderr[-4000:])


if __name__ == "__main__":
    unittest.main()
