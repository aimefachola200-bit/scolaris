# -*- coding: utf-8 -*-
"""v2.9.26 : cahiers de dictées CE1-CM2 et livrets de conjugaison CE1-CM2."""
import os, re, subprocess, sys, unittest
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
import cahiers_dictees as CD
import conjugaison as CJ
import dictees_notions as DN
import dictees_textes as DT
import livret_conjugaison as LC


class T(unittest.TestCase):
    def test_dictees(self):
        self.assertEqual({nv: len(DT.T[nv]) for nv in CD.NIVEAUX}, {"CE1": 12, "CE2": 14, "CM1": 17, "CM2": 18})
        for nv in CD.NIVEAUX:
            for d in CD.dictees(nv):
                self.assertEqual(len(d["exercices"]), 5, (nv, d["titre"]))
                self.assertGreaterEqual(len(d["mots"]), 5)
                for x in d["exercices"]:
                    self.assertTrue(x["items"])
                    for q, a in x["items"]:
                        self.assertTrue(q.strip() and a.strip(), (nv, d["titre"], q))
        for nv, L in DT.T.items():
            for titre, notions, texte, cibles, mots in L:
                pos = 0
                for c in cibles:
                    self.assertIn(c, texte, (nv, titre, c))
        self.assertIn("champion", CD.dictees("CM2")[-1]["titre"])
        for k, (t, ty, r, ph) in DN.N.items():
            self.assertEqual(len(DN.phrases(k)), 8, k)

    def test_conjugaison(self):
        cas = [("manger", "imparfait", 3, "mangions"), ("commencer", "passé simple", 5, "commencèrent"), ("venir", "passé simple", 5, "vinrent"), ("aller", "passé composé", 5, "sont allés"),
               ("finir", "subjonctif présent", 3, "finissions"), ("pouvoir", "futur simple", 0, "pourrai"), ("être", "futur simple", 5, "seront"), ("voir", "imparfait", 3, "voyions")]
        for inf, tps, i, att in cas:
            self.assertEqual(CJ.forme(inf, tps, i), att)
        for nv in LC.NIVEAUX:
            ls = LC.lecons(nv)
            self.assertGreaterEqual(len(ls), 8)
            for l in ls:
                self.assertEqual(len(l["exercices"]), 5, (nv, l["titre"]))
                for x in l["exercices"]:
                    for q, a in x["items"]:
                        self.assertTrue(q.strip() and a.strip())
                        m = re.search(r"\((.+?) / (.+?)\)", q)
                        if m:
                            self.assertNotEqual(m.group(1), m.group(2), q)
                            self.assertIn(a, (m.group(1), m.group(2)), q)
            self.assertEqual(len(LC.evaluation(nv)), 4)

    def test_pdf_et_pages(self):
        for nv in CD.NIVEAUX:
            for ens in (False, True):
                self.assertTrue(CD.pdf(nv, ens).startswith(b"%PDF"))
                self.assertTrue(LC.pdf(nv, ens).startswith(b"%PDF"))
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
r = c.get("/cahiers-dictees"); t = r.get_data(as_text=True)
assert r.status_code == 200 and "CE1" in t and "CM2" in t and "champion" in t, r.status_code
r = c.get("/livret-conjugaison"); t = r.get_data(as_text=True)
assert r.status_code == 200 and "CE2" in t and "subjonctif" in t, r.status_code
for u in ("/cahiers-dictees/CM2/enseignant.pdf", "/cahiers-dictees/CE1/eleve.pdf", "/livret-conjugaison/CM1/enseignant.pdf", "/livret-conjugaison/CE2/eleve.pdf"):
    r = c.get(u); assert r.status_code == 200 and r.data.startswith(b"%PDF"), u
assert c.get("/cahiers-dictees/CP/eleve.pdf").status_code == 404
assert c.get("/livret-conjugaison/CM1/x.pdf").status_code == 404
print("OK-DICTEES")
'''
        r = subprocess.run([sys.executable, "-c", script], cwd=RACINE, capture_output=True, text=True, env=dict(os.environ, PREFIXE_SCRIPT=prefixe), timeout=300)
        self.assertIn("OK-DICTEES", r.stdout, r.stdout[-2000:] + r.stderr[-4000:])


if __name__ == "__main__":
    unittest.main()
