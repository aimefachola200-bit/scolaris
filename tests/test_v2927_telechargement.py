# -*- coding: utf-8 -*-
"""v2.9.27 : telechargement PDF et Word des cahiers (dictees, conjugaison, calcul mental, calcul) et tableaux de reference de conjugaison."""
import io, os, subprocess, sys, unittest, zipfile
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
import export_cahiers as X
import livret_conjugaison as LC


class T(unittest.TestCase):
    def test_word(self):
        for g, nv in (("dictees", "CE2"), ("conjugaison", "CM1"), ("mental", "CM2"), ("calcul", "CE1")):
            for ens in (False, True):
                b = X.word(g, nv, ens)
                z = zipfile.ZipFile(io.BytesIO(b))
                self.assertIsNone(z.testzip())
                self.assertIn("word/document.xml", z.namelist())

    def test_references(self):
        for nv in LC.NIVEAUX:
            tab = LC.references(nv)
            self.assertGreaterEqual(len(tab), 5)
            self.assertEqual(LC.part_present("finir"), "finissant")
            self.assertEqual(LC.part_present("être"), "étant")
            for t in tab:
                for r in t["lignes"]:
                    self.assertEqual(len(r), len(t["entetes"]))

    def test_routes(self):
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
for u, mag in (("/cahiers-dictees", b"cahiers-telecharger/dictees"), ("/livret-conjugaison", b"cahiers-telecharger/conjugaison"), ("/calcul-mental", b"cahiers-telecharger/mental"), ("/cahiers-calcul", b"cahiers-telecharger/calcul")):
    r = c.get(u); assert r.status_code == 200 and mag in r.data, u
for u, deb in (("/cahiers-telecharger/dictees/CM2/enseignant.docx", b"PK"), ("/cahiers-telecharger/dictees/CM2/eleve.pdf", b"%PDF"), ("/cahiers-telecharger/conjugaison/CE1/eleve.docx", b"PK"),
               ("/cahiers-telecharger/mental/CM1/maitre.pdf", b"%PDF"), ("/cahiers-telecharger/calcul/CM2/enseignant.docx", b"PK")):
    r = c.get(u); assert r.status_code == 200 and r.data.startswith(deb) and "attachment" in r.headers["Content-Disposition"], u
assert c.get("/cahiers-telecharger/dictees/CP/eleve.pdf").status_code == 404
assert c.get("/cahiers-telecharger/xx/CM2/eleve.pdf").status_code == 404
assert c.get("/cahiers-telecharger/dictees/CM2/eleve.exe").status_code == 404
print("OK-TELECH")
'''
        r = subprocess.run([sys.executable, "-c", script], cwd=RACINE, capture_output=True, text=True, env=dict(os.environ, PREFIXE_SCRIPT=prefixe), timeout=300)
        self.assertIn("OK-TELECH", r.stdout, r.stdout[-2000:] + r.stderr[-4000:])


if __name__ == "__main__":
    unittest.main()
