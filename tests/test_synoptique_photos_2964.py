# -*- coding: utf-8 -*-
"""v2.9.51 : photo (caméra/fichier) des agents du synoptique et des membres des comités."""
import base64
import html as html_mod
import os
import re
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
_m = re.search(r'environ\.get\("([A-Z0-9]+)_EDITION"\)', open(os.path.join(RACINE, "config.py"), encoding="utf-8").read())
PRE = _m.group(1) if _m else "SCOLARIS"
os.environ[PRE + "_EDITION"] = "publique"
os.environ[PRE + "_DATA"] = tempfile.mkdtemp(prefix="synophoto_")

from app import app  # noqa: E402

PNG = ("data:image/png;base64," + base64.b64encode(base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")).decode())


class TestPhotos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.c = app.test_client()
        from werkzeug.security import generate_password_hash
        with app.app_context():
            from app import ex
            ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
        r = cls.c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}, follow_redirects=True)
        assert r.status_code == 200

    def test_formulaires_avec_camera(self):
        t = html_mod.unescape(self.c.get("/synoptique/comites/sante/membre/0").data.decode())
        self.assertIn("photo-capture", t)
        t = html_mod.unescape(self.c.get("/synoptique/personnel/0").data.decode())
        self.assertIn("photo-capture", t)

    def test_membre_photo(self):
        r = self.c.post("/synoptique/comites/sante/membre/0", data={"nom_prenoms": "ADJOVI Paul", "qualite": "Président", "photo_data": PNG})
        self.assertIn(r.status_code, (302, 200))
        t = html_mod.unescape(self.c.get("/synoptique/comites/sante").data.decode())
        m = re.search(r"/synoptique/photo/membre/(\d+)\.jpg", t)
        self.assertTrue(m, "miniature absente de la liste")
        img = self.c.get(m.group(0))
        self.assertEqual(img.status_code, 200)
        self.assertEqual(img.mimetype, "image/jpeg")
        self.assertTrue(img.data.startswith(b"\x89PNG"))
        self.assertEqual(self.c.get("/synoptique/photo/membre/99999.jpg").status_code, 404)
        self.assertEqual(self.c.get("/synoptique/photo/autre/1.jpg").status_code, 404)

    def test_photo_refusee_si_pas_image(self):
        self.c.post("/synoptique/comites/direction/membre/0", data={"nom_prenoms": "SANS PHOTO", "photo_data": "javascript:alert(1)"})
        t = html_mod.unescape(self.c.get("/synoptique/comites/direction").data.decode())
        self.assertIn("SANS PHOTO", t)
        self.assertNotIn("/synoptique/photo/membre/", t)


if __name__ == "__main__":
    unittest.main()
