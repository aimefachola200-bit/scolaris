# -*- coding: utf-8 -*-
"""Tests 2.9.19 : nouvelles séries d'épreuves (diagnostic de rentrée, révisions générales, examens de passage blancs,
examens blancs du CEP n° 4 à 6) : sujet + corrigé pour chaque cours, pages et PDF.
Lancer : python3 -m unittest tests.test_v2919"""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIXE = "GESCOL" if os.path.exists(os.path.join(RACINE, "GESCOL_PUBLIC.md")) else "SCOLARIS"

SCRIPT = r'''
import io, os, sys, tempfile
P = os.environ["PREFIXE_SCRIPT"]
os.environ[P + "_DATA"] = tempfile.mkdtemp(); os.environ[P + "_SANS_PRECHARGEMENT"] = "1"
sys.path.insert(0, os.getcwd())
from app import app, ex
from werkzeug.security import generate_password_hash
import banque_epreuves as B
app.config["TESTING"] = True
with app.app_context():
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
c = app.test_client()
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
NOUV = ["D0", "R1", "R2", "R3", "EP1", "EP2", "C4", "C5", "C6"]
# 1. chaque cours a ses périodes
for cours in B.COURS:
    codes = [p[0] for p in B.periodes_du_cours(cours)]
    attendu = ["D0", "R1", "R2", "R3"] + (["C4", "C5", "C6"] if cours == "CM2" else ["EP1", "EP2"])
    for a in attendu:
        assert a in codes, (cours, a)
    for a in ("EP1", "EP2") if cours == "CM2" else ("C4", "C5", "C6"):
        assert a not in codes, (cours, a)
# 2. chaque épreuve nouvelle : page, sujet PDF et corrigé PDF
n = 0
for cours in B.COURS:
    for p in B.periodes_du_cours(cours):
        if p[0] not in NOUV:
            continue
        for e in B.organigramme(cours, p[2]):
            cle = f"{cours}-{p[0]}-{e['code']}"
            r = c.get(f"/preparation/evaluations/e/{cle}")
            assert r.status_code == 200, (cle, r.status_code)
            if e["code"] in ("comp", "dictee"):
                r = c.get(f"/preparation/evaluations/e/{cle}.pdf?partie=corrige")
                assert r.status_code == 200 and r.data.startswith(b"%PDF"), (cle, r.status_code)
            n += 1
# 3. jeu complet d'une période (PDF)
for cours, per in (("CI", "D0"), ("CE2", "R2"), ("CM1", "EP1"), ("CM2", "C5")):
    r = c.get(f"/preparation/evaluations/jeu.pdf?cours={cours}&periode={per}")
    assert r.status_code == 200 and r.data.startswith(b"%PDF"), (cours, per, r.status_code)
# 4. liste filtrée par type
for typ in ("diagnostique", "revision", "passage_blanc"):
    r = c.get(f"/preparation/evaluations?cours=CE2&type={typ}")
    assert r.status_code == 200
print("OK", n)
'''


class TestNouvellesEpreuves(unittest.TestCase):
    def test_series(self):
        env = dict(os.environ, PREFIXE_SCRIPT=PREFIXE)
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, env=env, capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-2500:])
        self.assertIn("OK", r.stdout)


SCRIPT_APC = r'''
import os, sys, tempfile
P = os.environ["PREFIXE_SCRIPT"]
os.environ[P + "_DATA"] = tempfile.mkdtemp(); os.environ[P + "_SANS_PRECHARGEMENT"] = "1"; os.environ[P + "_EDITION"] = "sec_publique"
sys.path.insert(0, os.getcwd())
from app import app, ex
from werkzeug.security import generate_password_hash
import epreuves_apc as AP
app.config["TESTING"] = True
with app.app_context():
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
c = app.test_client()
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
for i in range(len(AP.EPREUVES)):
    h = c.get("/ressources-secondaire/apc/%d" % i).get_data(as_text=True)
    for m in ("Situation d'évaluation", "Support", "A- Tâche", "B- Consignes", "Bonne chance"):
        assert m in h, (i, m)
    k = c.get("/ressources-secondaire/apc/%d?corrige=1" % i).get_data(as_text=True)
    assert "MODÈLE DE NOTATION" in k and "Total" in k, i
print("OK")
'''


class TestFormatAPC(unittest.TestCase):
    def test_format(self):
        env = dict(os.environ, PREFIXE_SCRIPT=PREFIXE)
        r = subprocess.run([sys.executable, "-c", SCRIPT_APC], cwd=RACINE, env=env, capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-2500:])
        self.assertIn("OK", r.stdout)


class TestResultatsAttendus(unittest.TestCase):
    """Les réponses attendues des apprenants vont dans « Résultats attendus », jamais dans « Consignes »."""

    def test_reponses_hors_consignes(self):
        os.environ.setdefault(PREFIXE + "_SANS_PRECHARGEMENT", "1")
        sys.path.insert(0, RACINE)
        import m_preparation as M
        a, b, c = M.repartir_ligne(["**RETOUR ET PROJECTION**", "**Objectivation**\n\u25aa Dis ce que tu as appris A dit\n\u25aa Dis comment tu l\u2019as appris A dit les strat\u00e9gies", ""])
        self.assertNotIn("A dit", b)
        self.assertIn("Dis ce que tu as appris", b)
        self.assertIn("L'apprenant(e)", c)
        a, b, c = M.repartir_ligne(["Savoir construit", "L'appareil digestif comprend le tube digestif.", ""])
        self.assertIn("L'appareil digestif", c)
        self.assertNotIn("L'appareil digestif", b)
        a, b, c = M.repartir_ligne(["Introduction", "Dis ce que tu sais.", ""])
        self.assertTrue(c.strip())
        for f in M.corpus()["fiches"]:
            for l in f.get("deroulement") or []:
                self.assertTrue(M.repartir_ligne(l)[2].strip() or not str(l[1]).strip() or str(f.get("id")).startswith("cp22-"), f.get("id"))


if __name__ == "__main__":
    unittest.main()
