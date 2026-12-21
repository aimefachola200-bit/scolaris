# -*- coding: utf-8 -*-
"""CEP : centres de composition, ecoles de provenance, recapitulatif. Lancer : python3 -m unittest tests.centres_corps_3050"""
import json
import os
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.environ.setdefault("GESCOL_EDITION", "cs")
os.environ.setdefault("SCOLARIS_EDITION", "cs")
_D = tempfile.mkdtemp(prefix="gescol_centres_")
os.environ.setdefault("GESCOL_DATA", _D)
os.environ.setdefault("SCOLARIS_DATA", _D)

from app import app, q, ex  # noqa: E402
import config  # noqa: E402
import a_cep_centres as CC  # noqa: E402
import demo_juridiction  # noqa: E402


class TestCalculs(unittest.TestCase):
    def test_totaux(self):
        l = CC.total_vide()
        l.update(off_g=10, off_f=12, off_h=1, lib_g=2, lib_f=1, lib_h=1, comp_g=11, comp_f=12, adm_g=9, adm_f=6)
        CC.completer(l)
        self.assertEqual((l["off_t"], l["lib_t"], l["tot_g"], l["tot_f"], l["tot_t"], l["tot_h"]), (22, 3, 12, 13, 25, 2))
        self.assertEqual((l["comp_t"], l["adm_t"], l["taux"]), (23, 15, 65.2))
        t = CC.ajouter(CC.total_vide(), l)
        self.assertEqual(t["off_g"], 10)
        self.assertEqual(len(CC.cellules(l)), 19)
        self.assertEqual(CC.entier("-1"), None)


class TestParcours(unittest.TestCase):
    def test_parcours(self):
        if config.EDITION != "cs":
            raise unittest.SkipTest("edition CS requise")
        app.config["TESTING"] = True
        demo_juridiction.main()
        c = app.test_client()
        self.assertEqual(c.post("/login", data={"identifiant": "responsable", "mdp": "demo1234"}).status_code, 302)
        a = config.ANNEE_ACTIVE
        with app.app_context():
            eco = [dict(r) for r in q("SELECT id, nom FROM jur_ecoles WHERE actif=1 AND type='EP' ORDER BY id LIMIT 2")]
            for e in eco:
                ex("DELETE FROM jur_sections WHERE ecole_id=? AND annee=? AND section IN ('effectifs','cep')", (e["id"], a))
                ex("DELETE FROM jur_cep_saisies WHERE ecole_id=? AND annee=?", (e["id"], a))
                ex("INSERT INTO jur_sections (ecole_id, annee, section, donnees, source, maj) VALUES (?,?,?,?,?,datetime('now'))",
                   (e["id"], a, "effectifs", json.dumps({"classes": [{"niveau": "CM2", "garcons": 12, "filles": 10}]}), "saisie"))
        self.assertEqual(c.get("/juridiction/cep/centres").status_code, 200)
        c.post("/juridiction/cep/centres/centres", data={"annee": a, "action": "pobe"})
        t = c.get(f"/juridiction/cep/centres?annee={a}&onglet=ecoles").get_data(as_text=True)
        self.assertIn(eco[0]["nom"], t)
        self.assertIn("POBE-CENTRE", t)
        # affectation : ecole 1 -> POBE-CENTRE (CM2 modifie), ecole 2 -> TOWE
        d = {"annee": a}
        for e, centre, g in ((eco[0], "POBE-CENTRE", "11"), (eco[1], "TOWE", "12")):
            d[f"g_{e['id']}"], d[f"f_{e['id']}"], d[f"c_{e['id']}"], d[f"m_{e['id']}"] = g, "10", centre, "un transfert" if g == "11" else ""
        self.assertEqual(c.post("/juridiction/cep/centres/ecoles", data=d).status_code, 302)
        t = c.get(f"/juridiction/cep/centres?annee={a}&onglet=recap").get_data(as_text=True)
        self.assertIn("POBE-CENTRE", t)
        self.assertIn("TOWE", t)
        with app.app_context():
            tot = CC_recap_total(a)
        self.assertEqual(tot["off_g"], 23)
        self.assertEqual(tot["off_f"], 20)
        # saisie du centre : libres, handicapes, composes, admis
        d = {"annee": a, "centre": "POBE-CENTRE", "action": ""}
        i = eco[0]["id"]
        d.update({f"off_g_{i}": "11", f"off_f_{i}": "10", f"off_h_{i}": "1", f"lib_g_{i}": "2", f"lib_f_{i}": "1", f"lib_h_{i}": "1",
                  f"comp_g_{i}": "12", f"comp_f_{i}": "10", f"adm_g_{i}": "9", f"adm_f_{i}": "8"})
        self.assertEqual(c.post("/juridiction/cep/centres/centre", data=d).status_code, 302)
        with app.app_context():
            tot = CC_recap_total(a)
        self.assertEqual((tot["tot_h"], tot["lib_t"], tot["adm_g"]), (2, 3, 9))
        self.assertEqual((tot["comp_g"], tot["comp_f"]), (12, 10))
        # ajout / retrait d'une ecole
        self.assertEqual(c.post("/juridiction/cep/centres/centre", data={"annee": a, "centre": "OKE-OLA", "action": "ajouter", "ecole": str(eco[1]["id"])}).status_code, 302)
        t = c.get(f"/juridiction/cep/centres?annee={a}&onglet=OKE-OLA").get_data(as_text=True)
        self.assertIn(eco[1]["nom"], t)
        c.post("/juridiction/cep/centres/centre", data={"annee": a, "centre": "OKE-OLA", "action": "retirer", "ecole": str(eco[1]["id"])})
        for u in ("centres.pdf", "centres.xlsx"):
            r = c.get(f"/juridiction/cep/{u}?annee={a}")
            self.assertEqual(r.status_code, 200, u)
        self.assertTrue(c.get(f"/juridiction/cep/centres.pdf?annee={a}").data.startswith(b"%PDF"))
        # reinitialisation d'une ecole + suppression d'un centre
        c.post("/juridiction/cep/centres/centre", data={"annee": a, "centre": "POBE-CENTRE", "action": "reinit", "ecole": str(i)})
        c.post("/juridiction/cep/centres/centres", data={"annee": a, "action": "supprimer", "centre": "TOWE"})
        t = c.get(f"/juridiction/cep/centres?annee={a}&onglet=recap").get_data(as_text=True)
        self.assertNotIn(">TOWE<", t)


def CC_recap_total(a):
    import m_juridiction as J
    return CC.RECAP["f"](a, J.cs_courante())["total"]


if __name__ == "__main__":
    unittest.main()
