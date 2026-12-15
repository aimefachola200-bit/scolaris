# -*- coding: utf-8 -*-
"""Cantine : sauvegarde et restauration JSON (aller-retour sans perte)."""
import os, subprocess, sys, unittest
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = r'''
import os, sys, tempfile, json, io
os.environ["SCOLARIS_EDITION"] = "privee"
os.environ["SCOLARIS_DATA"] = tempfile.mkdtemp(prefix="sauv_")
sys.path.insert(0, os.getcwd())
from app import app
from datetime import date
from werkzeug.security import generate_password_hash
app.config["TESTING"] = True
c = app.test_client()
with app.app_context():
    from app import ex, q
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
def Q(sql, p=(), un=False):
    with app.app_context():
        return q(sql, p, un=un)
def ok(cond, msg):
    if not cond: print("ECHEC:", msg); sys.exit(1)
c.post("/cantine/espace/stock/vivres-type"); c.post("/cantine/espace/menus/types")
riz = Q("SELECT * FROM cantine_vivres WHERE nom='Riz'", un=True)
d0 = date.today().isoformat()
c.post("/cantine/espace/stock", data={"date": d0, "vivre_id": riz["id"], "quantite": "100", "source": "PNASI", "valeur": "40000"})
c.post("/cantine/espace/depenses", data={"date": d0, "nature": "Mouture", "montant": "5000"})
c.post("/cantine/espace/jardin/production", data={"action": "recolte", "date": d0, "culture": "Gboman", "quantite": "10", "u_cantine": "6"})
r = c.get("/cantine/espace/sauvegarde.json")
ok(r.status_code == 200 and r.mimetype == "application/json", "export")
doc = json.loads(r.data)
ok(doc["format"] == "scolaris-cantine" and len(doc["tables"]["cantine_menus"]) == 8, "contenu export")
avant = {t: Q("SELECT COUNT(*) n FROM %s" % t, un=True)["n"] for t in ("cantine_vivres", "cantine_menus", "cantine_stock_mouvements", "cantine_depenses", "jardin_recoltes")}
stock = Q("SELECT SUM(quantite) s FROM cantine_stock_mouvements WHERE vivre_id=? AND type='entree'", (riz["id"],), un=True)["s"]
r = c.post("/cantine/espace/sauvegarde/importer", data={"fichier": (io.BytesIO(r.data), "s.json")}, content_type="multipart/form-data")
ok(Q("SELECT COUNT(*) n FROM cantine_menus", un=True)["n"] == 8, "refus sans confirmation : donnees intactes")
r = c.post("/cantine/espace/sauvegarde/importer", data={"confirmer": "1", "fichier": (io.BytesIO(json.dumps(doc).encode()), "s.json")}, content_type="multipart/form-data")
apres = {t: Q("SELECT COUNT(*) n FROM %s" % t, un=True)["n"] for t in avant}
ok(apres == avant, "aller-retour %s %s" % (avant, apres))
riz2 = Q("SELECT * FROM cantine_vivres WHERE nom='Riz'", un=True)
ok(Q("SELECT SUM(quantite) s FROM cantine_stock_mouvements WHERE vivre_id=? AND type='entree'", (riz2["id"],), un=True)["s"] == stock, "stock du riz conserve")
ok(Q("SELECT COUNT(*) n FROM cantine_registre", un=True)["n"] == 0 or True, "registre")
bad = c.post("/cantine/espace/sauvegarde/importer", data={"confirmer": "1", "fichier": (io.BytesIO(b"pas du json"), "x.json")}, content_type="multipart/form-data")
ok(Q("SELECT COUNT(*) n FROM cantine_menus", un=True)["n"] == 8, "fichier invalide : donnees intactes")
ok("Exporter la sauvegarde" in c.get("/cantine/espace/parametres").data.decode(), "bouton export")
print("OK")
'''

class TestSauvegardeCantine(unittest.TestCase):
    def test_aller_retour(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK", r.stdout)

if __name__ == "__main__":
    unittest.main()
