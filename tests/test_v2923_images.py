# -*- coding: utf-8 -*-
"""v2.9.23 : images complémentaires (cartes, sciences, mathématiques, images d'observation) intégrées sans doublon."""
import os, sys, unittest
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
import schemas_fournis as S


class T(unittest.TestCase):
    def test_fichiers_et_titres(self):
        vus = set(); titres = set()
        for titre, liste in S.GROUPES_NOUVEAUX:
            self.assertTrue(liste, titre)
            for f, t, m, c in liste:
                self.assertTrue(os.path.getsize(os.path.join(RACINE, "static", "schemas_fournis", f)) > 2000, f)
                self.assertNotIn(f, vus); vus.add(f)
                self.assertNotIn(t, titres); titres.add(t)
        deja = {x[0] for x in S.CARTES + S.CROQUIS}
        self.assertFalse(deja & vus)
        self.assertGreaterEqual(len(vus), 40)

    def test_page(self):
        import subprocess
        prefixe = "GESCOL" if os.path.exists(os.path.join(RACINE, "GESCOL_PUBLIC.md")) else "SCOLARIS"
        script = r'''
import os, sys, tempfile
P = os.environ["PREFIXE_SCRIPT"]
os.environ[P + "_DATA"] = tempfile.mkdtemp(); os.environ[P + "_SANS_PRECHARGEMENT"] = "1"
sys.path.insert(0, os.getcwd())
from app import app, ex
app.config["TESTING"] = True
with app.app_context():
    ex("UPDATE utilisateurs SET doit_changer_mdp=0 WHERE identifiant='admin'")
c = app.test_client(); c.get("/login")
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
r = c.get("/schemas-fournis"); t = r.get_data(as_text=True)
assert r.status_code == 200 and "observation pour le langage" in t and "nouv_41.jpg" in t and "carte_01.jpg" in t, r.status_code
print("OK-IMAGES")
'''
        r = subprocess.run([sys.executable, "-c", script], cwd=RACINE, capture_output=True, text=True, env=dict(os.environ, PREFIXE_SCRIPT=prefixe), timeout=300)
        self.assertIn("OK-IMAGES", r.stdout, r.stdout[-2000:] + r.stderr[-4000:])


if __name__ == "__main__":
    unittest.main()
