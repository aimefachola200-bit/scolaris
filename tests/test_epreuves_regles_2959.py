# -*- coding: utf-8 -*-
"""v2.9.46 — épreuves : images seulement dans les épreuves scientifiques (secondaire) et de maths / éveil (CM1-CM2) ;
le verso (pages suivantes) d'une épreuve du primaire ne répète pas l'en-tête du recto. Lancer : python3 -m unittest tests.test_epreuves_regles_2959"""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
PREFIXE = "GESCOL" if os.path.exists(os.path.join(RACINE, "GESCOL_PUBLIC.md")) else "SCOLARIS"

SCRIPT = r'''
import html, io, os, sys, tempfile
P = os.environ["PREFIXE_SCRIPT"]
os.environ[P + "_EDITION"] = "publique"; os.environ[P + "_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.getcwd())
import config
from app import app, ex
from werkzeug.security import generate_password_hash
app.config["TESTING"] = True
app.config["WTF_CSRF_ENABLED"] = False
with app.app_context():
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
c = app.test_client()
c.post("/login", data={"identifiant": "admin", "mdp": "admin123"})
def pages(r):
    import pdfplumber
    assert r.mimetype == "application/pdf", (r.request.path, r.status_code)
    with pdfplumber.open(io.BytesIO(r.data)) as d:
        return [p.extract_text() or "" for p in d.pages]
import banque_epreuves as B
# --- verso : pas d'en-tête sur les pages suivantes (épreuve longue forcée en portrait, une par page)
trouve = 0
for cle in ("CM2-T1-comp", "CM2-T1-expr", "CM1-T1-comp"):
    pg = pages(c.get(f"/preparation/evaluations/e/{cle}.pdf?par_page=1"))
    assert pg[0].startswith("ÉCOLE"), pg[0][:200]
    for suite in pg[1:]:
        assert not suite.startswith("ÉCOLE") and "DDEMP" not in suite, suite[:200]
        trouve += 1
print("pages suite sans en-tête :", trouve)
# --- images : primaire CM2 français sans figure, maths avec (la figure du jeu complet doit rester possible en maths)
import figures_regles as R
assert R.primaire_permis("CM2", "math") and R.primaire_permis("CM1", "est") and R.primaire_permis("CM2", "es")
assert not R.primaire_permis("CM2", "comp") and not R.primaire_permis("CM1", "dictee") and not R.primaire_permis("CM2", "ea")
assert R.primaire_permis("CE1", "comp") and R.primaire_permis("CI", "comp")
assert R.sec_litteraire("Français Situation") and R.sec_litteraire("Histoire-Géographie x") and R.sec_litteraire("Philosophie")
assert not R.sec_litteraire("Mathématiques Triangle") and not R.sec_litteraire("SVT ...") and not R.sec_litteraire("Physique-Chimie-Technologie")
print("OK")
'''

ENTETE_SCRIPT = SCRIPT.split("import banque_epreuves as B")[0]

SCRIPT_SEC = ENTETE_SCRIPT.replace('"publique"', '"sec_publique"', 1) + r'''
# --- pages du secondaire
import m_ressources_sec as RS
with app.app_context():
    ep = RS.banque()
def page(e):
    r = c.get(f"/ressources-secondaire/epreuve/{e['id']}")
    assert r.status_code == 200, (e["id"], r.status_code)
    return html.unescape(r.data.decode())
lit = [e for e in ep if e["matiere"] in ("Français", "Histoire-Géographie", "Philosophie", "Anglais")]
sci = [e for e in ep if e["matiere"] in ("Mathématiques", "SVT", "Physique-Chimie-Technologie")]
assert lit and sci
for e in lit[:60]:
    assert 'class="fig-ped"' not in page(e) and "fig-ligne\"><figure" not in page(e), (e["id"], e["matiere"])
avec = sum(1 for e in sci[:80] if "fig-ped" in page(e).split("</style>", 2)[-1])
print("épreuves scientifiques avec figures :", avec)
print("OK")
'''


class TestReglesEpreuves(unittest.TestCase):
    def _lancer(self, script):
        env = dict(os.environ, PREFIXE_SCRIPT=PREFIXE)
        r = subprocess.run([sys.executable, "-c", script], cwd=RACINE, env=env, capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-3000:])
        self.assertIn("OK", r.stdout)

    def test_primaire(self):
        self._lancer(SCRIPT)

    def test_secondaire(self):
        self._lancer(SCRIPT_SEC)


if __name__ == "__main__":
    unittest.main()
