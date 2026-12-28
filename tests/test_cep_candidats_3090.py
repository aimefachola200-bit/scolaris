# -*- coding: utf-8 -*-
"""Candidats au CEP (3090) : candidats de l'ecole = CEP + entree en 6e et vie active ; candidats libres a part ; critere d'age. Sous-processus."""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = r'''
import html, os, sys, tempfile, subprocess
ED = os.environ["CEPC_ED"]
os.environ["SCOLARIS_EDITION"] = ED; os.environ["GESCOL_EDITION"] = ED
os.environ["SCOLARIS_DATA"] = os.environ["GESCOL_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.getcwd())
subprocess.run([sys.executable, "demo.py"], check=True, env=dict(os.environ), stdout=subprocess.DEVNULL)
from app import app, q, ex
import config
app.config["TESTING"] = True
def txt(r): return html.unescape(r.data.decode())
with app.app_context():
    ex("UPDATE utilisateurs SET doit_changer_mdp=0")
    cm2 = list(q("SELECT e.id, e.sexe FROM eleves e JOIN classes c ON c.id=e.classe_id WHERE c.niveau='CM2' AND e.statut='inscrit' ORDER BY e.id"))
    assert len(cm2) >= 3, len(cm2)
    an = int(config.ANNEE_ACTIVE[:4]) + 1
    # 1er eleve : vie active mais trop jeune ; 2e : « CEP + 6e » avec l'age de la vie active ; 3e : vie active en regle
    for i, (opt, age) in enumerate([("Vie active", 12), ("CEP + entrée en 6è", 18), ("Vie active", 19)]):
        ex("UPDATE eleves SET date_naissance=? WHERE id=?", (f"{an - age}-03-01", cm2[i]["id"]))
        ex("INSERT INTO cep_fiches (eleve_id, session, option, maj) VALUES (?,?,?,?) ON CONFLICT(eleve_id) DO UPDATE SET option=excluded.option", (cm2[i]["id"], str(an), opt, "x"))
c = app.test_client(); r = c.post("/login", data={"identifiant": "directeur", "mdp": "demo1234"}); assert r.status_code == 302
a = config.ANNEE_ACTIVE
t = txt(c.get("/cep/statistiques?annee=" + a)); assert c is not None
assert "Candidats de l'école" in t and "Taux de présentation" in t and "Candidats libres" in t, t[-2500:]
assert "sous l'âge requis" in t and "a l'âge de la vie active" in t, t[-2500:]
assert "Dont vie active" in t
f = {"off_g": "10", "off_f": "12", "va_g": "2", "va_f": "1", "lib_g": "2", "lib_f": "1", "comp_g": "11", "comp_f": "12", "adm_g": "8", "adm_f": "9"}
assert c.post("/cep/statistiques/enregistrer", data=f).status_code == 302
r = c.post("/cep/statistiques/enregistrer", data=dict(f, va_g="50")); assert r.status_code == 302
t = txt(c.get("/cep/statistiques?annee=" + a)); assert "Vie active" in t
for ext in ("pdf", "docx"):
    r = c.get(f"/cep/statistiques.{ext}?annee=" + a); assert r.status_code == 200 and len(r.data) > 800, ext
print("CEPC-OK")
'''


class TestCandidats(unittest.TestCase):
    def _lancer(self, ed):
        env = dict(os.environ)
        for k in ("SCOLARIS_EDITION", "SCOLARIS_DATA", "GESCOL_EDITION", "GESCOL_DATA"):
            env.pop(k, None)
        env["CEPC_ED"] = ed
        return subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, env=env, capture_output=True, text=True, timeout=600)

    def test_publique(self):
        r = self._lancer("publique")
        self.assertIn("CEPC-OK", r.stdout, r.stdout[-3000:] + r.stderr[-6000:])

    def test_privee(self):
        r = self._lancer("privee")
        self.assertIn("CEPC-OK", r.stdout, r.stdout[-3000:] + r.stderr[-6000:])


if __name__ == "__main__":
    unittest.main()
