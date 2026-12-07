# -*- coding: utf-8 -*-
"""v2.9.25 : cahiers de calcul CE1-CM2 et calcul mental CE2-CM2 (progression, corrigés calculés, PDF, pages)."""
import os, re, sys, unittest
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
import cahiers_calcul as CC
import calcul_mental as CM


def valeur(s):
    s = s.replace(" ", "").replace(" ", "").replace(",", ".")
    return float(re.sub(r"[^0-9.\-]", "", s))


class T(unittest.TestCase):
    def test_niveaux_calcul(self):
        self.assertEqual(CC.NIVEAUX, ["CE1", "CE2", "CM1", "CM2"])
        for nv in CC.NIVEAUX:
            ch = CC.donnees(nv)
            self.assertGreaterEqual(len(ch), 11)
            self.assertGreaterEqual(sum(len(i) for _, _, i in ch), 90, nv)
            for titre, regle, items in ch:
                for q, a in items:
                    self.assertTrue(q.strip() and a.strip() and a not in ("—", "à calculer", "voir"), (nv, q))
            self.assertEqual(len(CC.evaluation(nv)), 4)

    def test_mental_structure(self):
        for nv in CM.NIVEAUX:
            fs = CM.fiches(nv)
            self.assertGreaterEqual(len(fs), 18, nv)
            self.assertEqual({f["periode"] for f in fs}, {1, 2, 3})
            for f in fs:
                self.assertEqual(len({q for q, _ in f["brule"]}), 6, (nv, f["titre"]))
                self.assertEqual(len(f["cadran"]), 3)
                self.assertEqual(len(f["problemes"]), 2)
                for q, a in f["brule"] + f["cadran"] + f["problemes"]:
                    self.assertTrue(q and a and "voir" not in a[:5], (nv, q))

    def test_mental_corriges_calcules(self):
        n = 0
        for nv in CM.NIVEAUX:
            for f in CM.fiches(nv):
                for q, a in f["brule"] + f["cadran"]:
                    e = q.replace("×", "*").replace("÷", "/").replace("−", "-").replace(" ", "")
                    e = re.sub(r"(\d),(\d)", r"\1.\2", e)
                    if re.fullmatch(r"[\d.+\-*/()]+", e):
                        n += 1
                        self.assertAlmostEqual(eval(e), valeur(a), places=6, msg=(nv, q, a))
        self.assertGreater(n, 300)

    def test_pdf_et_pages(self):
        for nv in CM.NIVEAUX:
            for ens in (False, True):
                self.assertTrue(CM.pdf(nv, ens).startswith(b"%PDF"))
        for nv in CC.NIVEAUX:
            self.assertTrue(CC.pdf(nv, True).startswith(b"%PDF"))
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
assert r.status_code == 200 and "CE1" in t and "CM2" in t and "Calcul mental" in t, r.status_code
r = c.get("/calcul-mental"); t = r.get_data(as_text=True)
assert r.status_code == 200 and "CE2" in t and "CM2" in t and "Période 1" in t, r.status_code
for u in ("/calcul-mental/CM1/maitre.pdf", "/calcul-mental/CE2/eleve.pdf", "/cahiers-calcul/CE1/enseignant.pdf"):
    r = c.get(u); assert r.status_code == 200 and r.data.startswith(b"%PDF"), u
assert c.get("/calcul-mental/CE1/eleve.pdf").status_code == 404
assert c.get("/calcul-mental/CM1/x.pdf").status_code == 404
print("OK-MENTAL")
'''
        r = subprocess.run([sys.executable, "-c", script], cwd=RACINE, capture_output=True, text=True, env=dict(os.environ, PREFIXE_SCRIPT=prefixe), timeout=300)
        self.assertIn("OK-MENTAL", r.stdout, r.stdout[-2000:] + r.stderr[-4000:])


if __name__ == "__main__":
    unittest.main()
