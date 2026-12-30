# -*- coding: utf-8 -*-
"""3103 : cahier de conseils — le directeur écrit un avis, l'enseignant ne voit que les siens, PDF signé."""
import io
import os
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.environ["GESCOL_EDITION"] = os.environ["SCOLARIS_EDITION"] = "publique"
os.environ["GESCOL_DATA"] = tempfile.mkdtemp(prefix="cc_")
os.environ["SCOLARIS_DATA"] = tempfile.mkdtemp(prefix="cc_")

from app import app, q, ex  # noqa: E402


class T(unittest.TestCase):
    def connecte(self, ident):
        c = app.test_client()
        r = c.post("/login", data={"identifiant": ident, "mdp": "demo1234"})
        self.assertEqual(r.status_code, 302)
        return c

    def test_avis(self):
        app.config["TESTING"] = True
        from werkzeug.security import generate_password_hash
        with app.app_context():
            for ident, nom, role in (("directeur", "Direction", "directeur"), ("ens1", "ADJOVI Paul", "enseignant"), ("ens2", "HOUNSA Marie", "enseignant")):
                if not q("SELECT 1 FROM utilisateurs WHERE identifiant=?", (ident,), un=True):
                    ex("INSERT INTO utilisateurs (identifiant, nom, role, mdp_hash) VALUES (?,?,?,?)", (ident, nom, role, generate_password_hash("demo1234")))
            ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant IN ('directeur','ens1','ens2')", (generate_password_hash("demo1234"),))
        d = self.connecte("directeur")
        for nom, avis in (("ADJOVI Paul", "Bonne tenue de classe"), ("HOUNSA Marie", "Revoir les fiches de maths")):
            r = d.post("/reg/conseils/avis/0", data={"date": "2026-11-10", "enseignant": nom, "origine": "Visite de classe", "avis": avis})
            self.assertEqual(r.status_code, 302)
        t = d.get("/reg/conseils/avis").get_data(as_text=True)
        self.assertIn("Bonne tenue de classe", t)
        self.assertIn("Revoir les fiches de maths", t)
        e = self.connecte("ens1")
        t = e.get("/reg/conseils/avis").get_data(as_text=True)
        self.assertIn("Bonne tenue de classe", t)
        self.assertNotIn("Revoir les fiches de maths", t)
        with app.app_context():
            rid = q("SELECT id FROM reg_conseils_avis WHERE enseignant='HOUNSA Marie'", un=True)["id"]
        self.assertEqual(e.get(f"/reg/conseils/avis/{rid}.pdf").status_code, 404)
        r = e.get("/reg/conseils/avis.pdf")
        self.assertEqual(r.status_code, 200)
        import pypdf
        tp = "".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(r.data)).pages)
        self.assertIn("ADJOVI", tp)
        self.assertNotIn("HOUNSA", tp)
        self.assertIn(e.post("/reg/conseils/avis/0", data={"enseignant": "X"}).status_code, (302, 403))
        with app.app_context():
            self.assertEqual(q("SELECT COUNT(*) n FROM reg_conseils_avis", un=True)["n"], 2)


if __name__ == "__main__":
    unittest.main()
