# -*- coding: utf-8 -*-
"""Recueils d'epreuves par matiere et par classe (PDF)."""
import os, subprocess, sys, unittest
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = r'''
import os, re, sys, tempfile
sys.path.insert(0, os.getcwd())
_m = re.search(r'environ\.get\("([A-Z0-9]+)_EDITION"\)', open("config.py", encoding="utf-8").read())
PRE = _m.group(1) if _m else "SCOLARIS"
os.environ[PRE + "_EDITION"] = "sec_publique"
os.environ[PRE + "_DATA"] = tempfile.mkdtemp(prefix="rec_")
from app import app
from werkzeug.security import generate_password_hash
app.config["TESTING"] = True
c = app.test_client()
with app.app_context():
    from app import ex
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
def ok(cond, msg):
    if not cond: print("ECHEC:", msg); sys.exit(1)
r = c.get("/ressources-secondaire/recueils")
ok(r.status_code == 200 and "Recueils" in r.data.decode(), "page des recueils")
r = c.get("/ressources-secondaire/recueil.pdf", query_string={"matiere": "Allemand", "niveau": "4e"})
ok(r.status_code == 200 and r.data.startswith(b"%PDF") and len(r.data) > 5000, "pdf allemand 4e")
ok(c.get("/ressources-secondaire/recueil.pdf", query_string={"matiere": "Inconnue", "niveau": "4e"}).status_code == 404, "404")
print("OK")
'''

class TestRecueils(unittest.TestCase):
    def test_recueils(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK", r.stdout)

if __name__ == "__main__":
    unittest.main()
