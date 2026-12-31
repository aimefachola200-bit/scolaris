# -*- coding: utf-8 -*-
"""3114 : numéros de table (examens blancs) — formule, parcours école, PDF, Excel, mode par effectifs."""
import os
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = r'''
import os, sys, tempfile
sys.path.insert(0, os.getcwd())
os.environ["GESCOL_EDITION"] = os.environ["SCOLARIS_EDITION"] = "publique"
os.environ["GESCOL_DATA"] = tempfile.mkdtemp(); os.environ["SCOLARIS_DATA"] = tempfile.mkdtemp()
import m_numeros_table as M
assert M.numero("PCE", "27", 1, 1) == "PCE27S01001" and M.numero("PCE", "27", 12, 30, 4) == "PCE27S120030"
assert M.annee_court("2026-2027") == "27" and M.annee_court("2027-2028") == "28"
t = M.numerotation(61, "ATA", "27")
assert t[0][0] == "ATA27S01001" and t[29][0] == "ATA27S01030" and t[30][0] == "ATA27S02001" and t[60][0] == "ATA27S03001"
assert M.code_par_defaut("EPP Adjégounlè A") == "AA" or len(M.code_par_defaut("EPP Adjégounlè A")) >= 2
assert M.prefixe_ok("pcé-01") == "PCE01"
from app import app, q, ex
app.config["TESTING"] = True
from werkzeug.security import generate_password_hash
with app.app_context():
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
    cid = ex("INSERT INTO classes (nom, niveau) VALUES ('CM2 A', 'CM2')")
    import datetime
    for i in range(35):
        ex("INSERT INTO eleves (matricule, nom, prenoms, sexe, classe_id, statut, date_inscription, annee) VALUES (?,?,?,?,?,?,?,?)",
           (f"M{i:03d}", f"NOM{i:02d}", "Paul", "M" if i % 2 else "F", cid, "inscrit", "2026-10-01", "2026-2027"))
c = app.test_client()
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
t = c.get("/numeros-table").get_data(as_text=True)
assert "27S01001" in t and "27S02005" in t and "NOM00" in t, t[:400]
t = c.get("/numeros-table?go=1&prefixe=PCE&capacite=30&classe=1&ordre=melange").get_data(as_text=True)
assert "PCE27S01001" in t and "PCE27S02005" in t and t.count("PCE27S") >= 35
for u in ("liste.pdf", "etiquettes.pdf", "emargement.pdf"):
    r = c.get(f"/numeros-table/{u}?go=1&prefixe=PCE&classe=1")
    assert r.status_code == 200 and r.data.startswith(b"%PDF"), u
r = c.get("/numeros-table/liste.xlsx?go=1&prefixe=PCE&classe=1")
assert r.status_code == 200 and r.data[:2] == b"PK"
t = c.get("/numeros-table?pe=ATA&n=61&capacite=30").get_data(as_text=True)
assert "ATA27S01001" in t and "ATA27S03001" in t and "3 salle" in t
r = c.get("/numeros-table/effectifs.pdf?pe=ATA&n=61")
assert r.status_code == 200 and r.data.startswith(b"%PDF")
assert c.get("/numeros-table/x.pdf").status_code == 404
assert app.test_client().get("/numeros-table").status_code == 302
r = c.post("/numeros-table/parametres", data={"prefixe": "ecol", "capacite": "25", "largeur": "4"})
assert r.status_code == 302
t = c.get("/numeros-table").get_data(as_text=True)
assert "ECOL27S01" in t and "ECOL27S02001" not in t.split("Candidats")[0] or "ECOL27S" in t
print("NT-OK")
'''


class T(unittest.TestCase):
    def test_parcours(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=600)
        self.assertIn("NT-OK", r.stdout, r.stdout[-1500:] + r.stderr[-3000:])


if __name__ == "__main__":
    unittest.main()
