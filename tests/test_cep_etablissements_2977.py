# -*- coding: utf-8 -*-
"""v2.9.55 : établissements choisis communs à la classe (fiche CEP) -- exécuté en sous-processus (indépendant de l'ordre des tests)."""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = r"""
import html, os, re, sys, tempfile
sys.path.insert(0, os.getcwd())
m = re.search(r'environ\.get\("([A-Z0-9]+)_EDITION"\)', open("config.py", encoding="utf-8").read())
P = m.group(1) if m else "SCOLARIS"
os.environ[P + "_EDITION"] = "publique"; os.environ[P + "_DATA"] = tempfile.mkdtemp(); os.environ[P + "_SANS_PRECHARGEMENT"] = "1"
from app import app, ex, q
from werkzeug.security import generate_password_hash
app.config["TESTING"] = True
with app.app_context():
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
    ex("INSERT INTO classes (nom, niveau, frais_scolarite, ecole_id) VALUES ('CM2 A','CM2',0,(SELECT MIN(id) FROM ecoles))")
    cid = q("SELECT id FROM classes WHERE nom='CM2 A'", un=True)["id"]
    for i in range(3):
        ex("INSERT INTO eleves (nom, prenoms, sexe, classe_id, statut, matricule, date_inscription, annee) VALUES (?,?,?,?,?,?,?,?)",
           ("E%d" % i, "T", "M", cid, "inscrit", "M%d" % i, "2026-10-01", "2026-2027"))
    ids = [r["id"] for r in q("SELECT id FROM eleves WHERE classe_id=? ORDER BY id", (cid,))]
c = app.test_client()
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
def fiche(eid):
    r = c.get("/cep/fiche/%d" % eid); assert r.status_code == 200, r.status_code
    return html.unescape(r.data.decode())
# 1) un candidat a deja ses propres choix
r = c.post("/cep/fiche/%d" % ids[0], data={"session": "JUIN 2027", "centre": "X", "etab1": "CEG PERSONNEL", "etab2": "", "etab3": "", "residence_parents": "R", "option": "CEP + entrée en 6è"}); assert r.status_code in (200, 302)
# 2) choix communs enregistres SANS appliquer : les fiches vides les reprennent par defaut
com = {"session": "JUIN 2027", "centre": "C", "ddemp": "Plateau", "commune": "Pobè", "cs": "Pobè", "fait_a": "Pobè", "certifie_a": "Pobè", "option": "CEP + entrée en 6è",
       "etab1": "CEG 1 POBE", "etab2": "CEG 2 POBE", "etab3": "CEG KETOU", "appliquer_etab": ""}
assert c.post("/cep/classe/%d/parametres" % cid, data=com).status_code == 302
assert "CEG 1 POBE" in fiche(ids[1]) and "CEG PERSONNEL" in fiche(ids[0]) and "CEG 1 POBE" not in fiche(ids[0])
# 3) appliquer aux fiches sans choix : le candidat personnalise garde les siens
com["appliquer_etab"] = "vides"; assert c.post("/cep/classe/%d/parametres" % cid, data=com).status_code == 302
with app.app_context():
    e = {r["eleve_id"]: r["etab1"] for r in q("SELECT eleve_id, etab1 FROM cep_fiches")}
assert e[ids[0]] == "CEG PERSONNEL" and e[ids[1]] == "CEG 1 POBE" and e[ids[2]] == "CEG 1 POBE", e
# 4) appliquer a toutes : remplace aussi le choix personnel
com["appliquer_etab"] = "tous"; com["etab1"] = "CEG NOUVEAU"; assert c.post("/cep/classe/%d/parametres" % cid, data=com).status_code == 302
with app.app_context():
    e = {r["eleve_id"]: r["etab1"] for r in q("SELECT eleve_id, etab1 FROM cep_fiches")}
assert set(e.values()) == {"CEG NOUVEAU"}, e
# 5) la page de la classe affiche les trois champs communs
r = c.get("/cep?classe=%d" % cid); t = html.unescape(r.data.decode()); assert r.status_code == 200 and "Établissements choisis communs" in t and "CEG NOUVEAU" in t
print("OK")
"""


class TestCepEtablissements(unittest.TestCase):
    def test_choix_communs(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-1800:])
        self.assertIn("OK", r.stdout)


if __name__ == "__main__":
    unittest.main()
