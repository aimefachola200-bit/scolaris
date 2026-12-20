# -*- coding: utf-8 -*-
"""v3.0.0 : Espace du RUP (ecoles de l'UP, membres automatiques, emargement signe, absents, participation, PDF).
Lancer : python3 -m unittest tests.rup_corps_3030"""
import base64
import html as html_mod
import json
import os
import re
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.environ.setdefault("GESCOL_EDITION", "cs")
os.environ.setdefault("SCOLARIS_EDITION", "cs")
_D = tempfile.mkdtemp(prefix="gescol_rup_")
os.environ.setdefault("GESCOL_DATA", _D)
os.environ.setdefault("SCOLARIS_DATA", _D)

from app import app  # noqa: E402
import config  # noqa: E402
import a_up_rup as R  # noqa: E402
import demo_juridiction  # noqa: E402

PNG = "data:image/png;base64," + base64.b64encode(base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")).decode()


def txt(r):
    return html_mod.unescape(r.data.decode())


class TestRup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if config.EDITION != "cs":
            raise unittest.SkipTest("edition CS requise")
        app.config["TESTING"] = True
        demo_juridiction.main()
        cls.c = app.test_client()
        r = cls.c.post("/login", data={"identifiant": "responsable", "mdp": "demo1234"})
        assert r.status_code == 302
        from app import q, ex
        with app.app_context():
            cls.cs = q("SELECT id FROM jur_cs ORDER BY numero, nom", un=True)["id"]
            cls.ecoles = [r["id"] for r in q("SELECT id FROM jur_ecoles WHERE actif=1 ORDER BY id LIMIT 2")]
            cls.annee = config.ANNEE_ACTIVE
            pers = [{"nom": "AHOUANSOU", "prenoms": "Prosper", "role": "directeur", "fonction": "Directeur", "nip": "N1"},
                    {"nom": "BIAOU", "prenoms": "Clarisse", "role": "enseignant", "nip": "N2"},
                    {"nom": "CAKPO", "prenoms": "Dieu", "role": "soutien", "nip": "N3"},
                    {"nom": "DOSSOU", "prenoms": "Eric", "role": "enseignant", "nip": "N4", "actif": False}]
            ex("DELETE FROM jur_sections WHERE section='personnel'")
            ex("INSERT INTO jur_sections (ecole_id, annee, section, donnees, source, maj) VALUES (?,?,?,?,?,datetime('now'))",
               (cls.ecoles[0], cls.annee, "personnel", json.dumps(pers), "test"))
            cls.zone = q("SELECT id FROM jur_zones WHERE cs_id=? ORDER BY ordre", (cls.cs,), un=True)["id"]

    def post(self, url, data, code=302):
        r = self.c.post(url, data=data)
        self.assertEqual(r.status_code, code, f"{url} {r.status_code} {txt(r)[-900:]}")
        return r

    def test_calculs_purs(self):
        c = R.calcul_participation([("a", "present"), ("a", "absent_motive"), ("a", "present"), ("b", "absent_sans")])
        self.assertEqual(c["a"]["pct"], 66.7)
        self.assertEqual(c["b"]["pct"], 0.0)
        self.assertEqual(R.signature_valide("javascript:alert(1)"), "")
        self.assertEqual(R.signature_valide(PNG), PNG)

    def test_parcours_complet(self):
        r = self.post("/juridiction/up/nouvelle", {"nom": "UP RUP TEST", "zone_id": str(self.zone), "rup_nom": "BIAOU Clarisse"})
        uid = int(r.headers["Location"].rstrip("/").split("/")[-1])
        self.assertEqual(self.c.get(f"/juridiction/up/{uid}/ecoles").status_code, 200)
        self.post(f"/juridiction/up/{uid}/ecoles", {"ecole": [str(e) for e in self.ecoles]})
        t = txt(self.c.get(f"/juridiction/up/{uid}"))
        self.assertIn("Espace du RUP", t)
        f = txt(self.c.get(f"/juridiction/up/{uid}/seances/nouvelle"))
        # membres automatiques : directeur + enseignant actif ; ni soutien ni inactif
        self.assertIn("AHOUANSOU Prosper", f)
        self.assertIn("BIAOU Clarisse", f)
        self.assertIn("RUP - Enseignant", f)
        self.assertNotIn("CAKPO", f)
        self.assertNotIn("DOSSOU", f)
        a0 = int(self.annee[:4])
        base = {"date": f"{a0}-11-14", "theme": "Lecture suivie", "type": "Animation pédagogique", "lieu": "EPP Siege",
                "obs_rup": "Bonne participation.", "sig_rup": PNG}
        liste = {"nom": ["AHOUANSOU Prosper", "BIAOU Clarisse", "ZINSOU Marie"], "cle": ["c1", "c2", "x|zinsou"],
                 "fonction": ["Directeur", "RUP - Enseignant", "Enseignant"], "ecole": ["E1", "E1", "E2"],
                 "statut": ["present", "absent_motive", "absent_sans"], "motif": ["", "", ""], "sig": [PNG, "", ""]}
        # motif manquant -> refus
        self.post(f"/juridiction/up/{uid}/seances/nouvelle", {**base, **liste}, 400)
        liste["motif"] = ["", "Maladie", ""]
        r = self.post(f"/juridiction/up/{uid}/seances/nouvelle", {**base, **liste})
        sid = int(r.headers["Location"].rstrip("/").split("/")[-1])
        from app import q
        with app.app_context():
            pres = q("SELECT * FROM jur_up_presences WHERE seance_id=? ORDER BY rang", (sid,))
            self.assertEqual([p["statut"] for p in pres], ["present", "absent_motive", "absent_sans"])
            self.assertEqual(pres[0]["signature"], PNG)
            act = q("SELECT * FROM jur_up_activites WHERE up_id=?", (uid,))
            self.assertEqual(len(act), 1)
            self.assertEqual((act[0]["participants"], act[0]["executee"], act[0]["taux_participation"]), (1, 1, 33.3))
        # modification : 2e seance puis recalcul de la participation
        liste2 = dict(liste, statut=["present", "present", "present"], sig=[PNG, PNG, PNG])
        self.post(f"/juridiction/up/seances/{sid}", {**base, **liste2})
        self.post(f"/juridiction/up/{uid}/seances/nouvelle", {**base, "date": f"{a0}-12-12", "theme": "Calcul", **liste})
        with app.app_context():
            self.assertEqual(len(q("SELECT 1 FROM jur_up_activites WHERE up_id=?", (uid,))), 2)
        p = txt(self.c.get(f"/juridiction/up/{uid}/participation?annee={self.annee}"))
        self.assertIn("AHOUANSOU Prosper", p)
        self.assertIn("100 %", p)
        self.assertIn("50 %", p)
        for url in (f"/juridiction/up/seances/{sid}.pdf", f"/juridiction/up/{uid}/participation.pdf?annee={self.annee}"):
            r = self.c.get(url)
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.data.startswith(b"%PDF"))
        self.assertEqual(self.c.get(f"/juridiction/up/{uid}/seances").status_code, 200)
        self.post(f"/juridiction/up/seances/{sid}/supprimer", {})
        with app.app_context():
            self.assertEqual(len(q("SELECT 1 FROM jur_up_activites WHERE up_id=?", (uid,))), 1)

    def test_epreuves_apc_de_l_up(self):
        uid = int(self.post("/juridiction/up/nouvelle", {"nom": "UP EP", "zone_id": str(self.zone)}).headers["Location"].rstrip("/").split("/")[-1])
        t = txt(self.c.get(f"/juridiction/up/{uid}/epreuves?cours=CM2"))
        self.assertIn("Examen blanc du CEP", t)
        self.assertIn("Évaluation mensuelle", t)
        cle = "CE2-T1-math"
        v = txt(self.c.get(f"/juridiction/up/{uid}/epreuves/{cle}"))
        self.assertIn("Corrigé type", v)
        self.assertIn("Grille de correction", v)
        for url in (f"/juridiction/up/{uid}/epreuves/{cle}.pdf", f"/juridiction/up/{uid}/epreuves/{cle}.pdf?partie=corrige",
                    f"/juridiction/up/{uid}/epreuves-jeu.pdf?cours=CE2&periode=T1"):
            r = self.c.get(url)
            self.assertEqual((r.status_code, r.data[:4]), (200, b"%PDF"), url)
        self.assertEqual(self.c.get(f"/juridiction/up/{uid}/epreuves/{cle}.docx").status_code, 200)
        self.assertEqual(self.c.get(f"/juridiction/up/{uid}/epreuves/INCONNUE").status_code, 404)
        # modification de l'UP puis retour a l'original
        f = txt(self.c.get(f"/juridiction/up/{uid}/epreuves/{cle}/modifier"))
        self.assertIn("Mise en contexte", f)
        self.post(f"/juridiction/up/{uid}/epreuves/{cle}/modifier", {"annee": self.annee, "contexte": "CONTEXTE UP MODIFIE", "duree": "45 min"})
        self.assertIn("CONTEXTE UP MODIFIE", txt(self.c.get(f"/juridiction/up/{uid}/epreuves/{cle}?annee={self.annee}")))
        self.assertNotIn("CONTEXTE UP MODIFIE", txt(self.c.get(f"/juridiction/up/{uid}/epreuves/{cle}?annee={self.annee}&original=1")))
        self.post(f"/juridiction/up/{uid}/epreuves/statuts", {"annee": self.annee, "cours": "CE2", "cle": [cle, "CE2-T1-comp"],
                  "statut": ["retenue", "ecartee"], "date": [f"{self.annee[:4]}-12-10", ""], "remarque": ["Commune a l'UP", ""]})
        r = self.c.get(f"/juridiction/up/{uid}/epreuves-calendrier.pdf?annee={self.annee}")
        self.assertEqual(r.data[:4], b"%PDF")
        self.post(f"/juridiction/up/{uid}/epreuves/{cle}/original", {"annee": self.annee})
        self.assertNotIn("CONTEXTE UP MODIFIE", txt(self.c.get(f"/juridiction/up/{uid}/epreuves/{cle}?annee={self.annee}")))

    def test_une_ecole_une_up(self):
        a = int(self.post("/juridiction/up/nouvelle", {"nom": "UP A", "zone_id": str(self.zone)}).headers["Location"].rstrip("/").split("/")[-1])
        b = int(self.post("/juridiction/up/nouvelle", {"nom": "UP B", "zone_id": str(self.zone)}).headers["Location"].rstrip("/").split("/")[-1])
        self.post(f"/juridiction/up/{a}/ecoles", {"ecole": [str(self.ecoles[0])]})
        self.post(f"/juridiction/up/{b}/ecoles", {"ecole": [str(self.ecoles[0])]})
        from app import q
        with app.app_context():
            self.assertEqual([r["up_id"] for r in q("SELECT up_id FROM jur_up_ecoles WHERE ecole_id=?", (self.ecoles[0],))], [b])


if __name__ == "__main__":
    unittest.main()
