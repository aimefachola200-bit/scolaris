# -*- coding: utf-8 -*-
"""v2.9.22 : cahier de calcul CM1 / CM2 (exercices et corrigés calculés, PDF, page)."""
import os, sys, unittest
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
import cahiers_calcul as CC


class T(unittest.TestCase):
    def test_contenu(self):
        for nv in CC.NIVEAUX:
            ch = CC.donnees(nv)
            self.assertGreaterEqual(len(ch), 10)
            for titre, regle, items in ch:
                self.assertTrue(titre and regle and len(items) >= 3, titre)
                for q, a in items:
                    self.assertTrue(q.strip() and a.strip() and a != "—", (nv, q))
        self.assertEqual(CC.donnees("CM2"), CC.donnees("CM2"))

    def test_corriges(self):
        d = {t: its for t, _, its in CC.donnees("CM2")}
        for q, a in d["La règle de trois"][:1]:
            import re
            m = re.match(r"(\d+) .* coûtent ([\d ]+) F\. Combien coûtent (\d+)", q)
            self.assertTrue(m, q)
            a1, p, b = int(m.group(1)), int(m.group(2).replace(" ", "")), int(m.group(3))
            self.assertEqual(a.replace(" ", ""), str(p // a1 * b) + "F")

    def test_pdf_et_page(self):
        for nv in CC.NIVEAUX:
            for ens in (False, True):
                self.assertTrue(CC.pdf(nv, ens).startswith(b"%PDF"))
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
r = c.get("/cahiers-calcul"); t = r.get_data(as_text=True)
assert r.status_code == 200 and "Cahiers de calcul" in t and "CM2" in t, r.status_code
r = c.get("/cahiers-calcul/CM2/enseignant.pdf"); assert r.status_code == 200 and r.data.startswith(b"%PDF")
assert c.get("/cahiers-calcul/CE3/eleve.pdf").status_code == 404
print("OK-CALCUL")
'''
        r = subprocess.run([sys.executable, "-c", script], cwd=RACINE, capture_output=True, text=True, env=dict(os.environ, PREFIXE_SCRIPT=prefixe), timeout=300)
        self.assertIn("OK-CALCUL", r.stdout, r.stdout[-2000:] + r.stderr[-4000:])


if __name__ == "__main__":
    unittest.main()
