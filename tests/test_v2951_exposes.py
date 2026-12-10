# -*- coding: utf-8 -*-
"""v2.9.51 : exposé complet aux normes, page de garde modifiable, exports avec sommaire."""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIXE = "GESCOL" if os.path.exists(os.path.join(RACINE, "GESCOL_PUBLIC.md")) else "SCOLARIS"
SCRIPT = r'''
import os, sys, tempfile, json
P = os.environ["PREFIXE_SCRIPT"]
os.environ[P + "_DATA"] = tempfile.mkdtemp(); os.environ[P + "_SANS_PRECHARGEMENT"] = "1"; os.environ[P + "_EDITION"] = "sec_publique"
sys.path.insert(0, os.getcwd())
from app import app, ex, q
from werkzeug.security import generate_password_hash
app.config["TESTING"] = True
with app.app_context():
    ex("UPDATE utilisateurs SET doit_changer_mdp=0 WHERE identifiant='admin'")
    ex("INSERT INTO classes (nom, niveau) VALUES ('6e A','6ème')")
    ca = q("SELECT id FROM classes WHERE nom='6e A'")[0]["id"]
    ex("INSERT INTO utilisateurs (identifiant, nom, role, mdp_hash) VALUES ('prof1','KOUASSI Paul','enseignant',?)", (generate_password_hash("Prof#2026x"),))
    uid = q("SELECT id FROM utilisateurs WHERE identifiant='prof1'")[0]["id"]
    mm = q("SELECT id, nom FROM matieres WHERE cycle='secondaire' ORDER BY ordre LIMIT 1")[0]
    ex("INSERT INTO affectations (user_id, classe_id, matiere_id) VALUES (?,?,?)", (uid, ca, mm["id"]))
    e = ex("INSERT INTO eleves (matricule, nom, prenoms, sexe, date_inscription, annee, classe_id, statut, mdp_hash) VALUES ('M0','ADJOVI','Marie','F','2026-09-15','2026-2027',?,'inscrit',?)", (ca, generate_password_hash("Elev#2026x")))
    ex("INSERT INTO comptes_eleves (eleve_id, actif, doit_changer) VALUES (?,1,0)", (e,))
ctx = app.app_context(); ctx.push()
pr = app.test_client(); pr.get("/login"); pr.post("/login", data={"identifiant": "prof1", "mdp": "Prof#2026x"})
h = pr.get("/ressources-secondaire/expose/0").get_data(as_text=True)
assert "Exposé complet" in h and "Annonce du plan" in h and "Bibliographie et webographie" in h
assert pr.get("/ressources-secondaire/expose/0.pdf").data[:4] == b"%PDF"
assert pr.get("/ressources-secondaire/expose/0.docx").data[:2] == b"PK"
import ressources_secondaire as RR, exposes_complet as XC
for i in range(len(RR.EXPOSES)):
    d = XC.redige(RR.EXPOSES[i]); assert all(d[k].strip() for k, _ in XC.SECTIONS), i
    assert "Introduction" in d["plan"] and "I. " in d["developpement"]
pr.post(f"/ens-sec/expose/nouveau?cid={ca}&mid={mm['id']}&theme=0&source=theme:0", data={"titre": "La condition de la femme", "matiere": "Français", "axes": "a", "taille_max": "3"})
xid = q("SELECT id FROM exposes_sec")[0]["id"]
c = app.test_client(); c.post("/eleve/connexion", data={"identifiant": "M0", "mdp": "Elev#2026x"})
c.post(f"/eleve/exposes/{xid}", data={"membres": []})
gr = q("SELECT id, contenu FROM exposes_groupes")[0]; gid = gr["id"]
cont = json.loads(gr["contenu"])
assert "Annonce du plan" in cont["introduction"] and "Conclusion" in cont["plan"] and cont["annexes"], cont.keys()
g = c.get(f"/eleve/exposes/groupe/{gid}/garde").get_data(as_text=True)
assert "contenteditable" in g and "RÉPUBLIQUE DU BÉNIN" in g and "ADJOVI" in g and "Conception" not in g
r = c.post(f"/eleve/exposes/groupe/{gid}/garde", data={"republique": "RÉPUBLIQUE DU BÉNIN", "ministere": "MESTFP", "ecole": "CEG PERSO", "annee": "2026-2027", "type": "EXPOSÉ DE GROUPE",
          "matiere": "Français", "theme": "Mon thème libre", "membres": "ADJOVI Marie\nDOSSOU Jean", "classe": "3e A", "prof": "M. KOUASSI", "date": "10/12/2026", "mention": "Groupe 4"})
assert r.status_code == 302
g = c.get(f"/eleve/exposes/groupe/{gid}/garde").get_data(as_text=True)
assert "CEG PERSO" in g and "EXPOSÉ DE GROUPE" in g and "DOSSOU Jean" in g and "Groupe 4" in g
c.post(f"/eleve/exposes/groupe/{gid}/enregistrer", data={"action": "brouillon", "introduction": "Intro XYZ", "plan": "Introduction\nI. Un\n    A. a\n    B. b\nConclusion"})
assert "CEG PERSO" in c.get(f"/eleve/exposes/groupe/{gid}/garde").get_data(as_text=True)         # la garde survit à l'enregistrement
c.post(f"/eleve/exposes/groupe/{gid}/enregistrer", data={"action": "modele", "introduction": "Intro XYZ"})
cont = json.loads(q("SELECT contenu FROM exposes_groupes")[0]["contenu"])
assert cont["introduction"] == "Intro XYZ" and cont["conclusion"].strip() and "_garde" in cont
r = c.get(f"/eleve/exposes/groupe/{gid}.pdf"); assert r.data[:4] == b"%PDF"
import export_doc as E
import m_exposes_sec
print("OK")
'''


class T(unittest.TestCase):
    def test_exposes_normes(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, env=dict(os.environ, PREFIXE_SCRIPT=PREFIXE), capture_output=True, text=True)
        self.assertIn("OK", r.stdout, (r.stdout + r.stderr)[-2500:])


if __name__ == "__main__":
    unittest.main()
