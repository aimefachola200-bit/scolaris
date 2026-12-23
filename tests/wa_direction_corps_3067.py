# -*- coding: utf-8 -*-
"""Groupe WhatsApp « Directeurs et adjoints » + lien direct automatique. Lancer : python3 -m unittest tests.wa_direction_corps_3067"""
import html
import os
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
ED = os.environ.get("WA_TEST_EDITION", "cs")
os.environ["GESCOL_EDITION"] = ED
os.environ["SCOLARIS_EDITION"] = ED
_D = tempfile.mkdtemp(prefix="gescol_wa_")
os.environ["GESCOL_DATA"] = _D
os.environ["SCOLARIS_DATA"] = _D

import subprocess  # noqa: E402
if ED != "cs":
    subprocess.run([sys.executable, "demo.py"], cwd=RACINE, check=True, env=dict(os.environ), stdout=subprocess.DEVNULL)
import config  # noqa: E402
from app import app, ex, q  # noqa: E402


def txt(r):
    return html.unescape(r.data.decode())


class TestDirection(unittest.TestCase):
    def test_parcours(self):
        app.config["TESTING"] = True
        if ED == "cs":
            import demo_juridiction
            demo_juridiction.main()
            login = ("responsable", "demo1234")
        else:
            login = ("directeur", "demo1234")
        with app.app_context():
            ex("UPDATE utilisateurs SET doit_changer_mdp=0")
            if ED == "cs":
                e = q("SELECT id FROM jur_ecoles ORDER BY id", un=True)
                ex("UPDATE jur_ecoles SET directeur_nom='Jean ADJO', directeur_tel='97000001' WHERE id=?", (e["id"],))
            else:
                p = q("SELECT id FROM personnel WHERE actif=1 ORDER BY id", un=True)
                ex("UPDATE personnel SET fonction='Directeur adjoint', telephone='97000002' WHERE id=?", (p["id"],))
        c = app.test_client()
        self.assertEqual(c.post("/login", data={"identifiant": login[0], "mdp": login[1]}).status_code, 302)
        r = c.get("/groupes-whatsapp?groupe=direction")
        self.assertEqual(r.status_code, 200)
        t = txt(r)
        self.assertIn("Directeurs et adjoints" if ED == "cs" else "Directeur et adjoints", t)
        self.assertIn("https://wa.me/2290197000001" if ED == "cs" else "https://wa.me/2290197000002", t)
        self.assertIn("Bonjour%20", t)
        self.assertIn("ici%20", t)
        self.assertEqual(c.get("/groupes-whatsapp/contacts.vcf?groupe=direction").status_code, 200)
        self.assertEqual(c.get("/groupes-whatsapp?groupe=enseignants").status_code, 200)


if __name__ == "__main__":
    unittest.main()
