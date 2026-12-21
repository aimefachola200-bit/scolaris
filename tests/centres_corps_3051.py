# -*- coding: utf-8 -*-
"""CEP : centres de composition, ecoles de provenance, tableaux et exports. Lancer : python3 -m unittest tests.centres_corps_3051"""
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile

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


def ligne(**k):
    l = CC.total_vide()
    l.update(k)
    return CC.completer(l)


class TestCalculs(unittest.TestCase):
    def test_totaux_et_tableaux(self):
        a = ligne(off_g=10, off_f=12, off_hg=1, off_hf=0, lib_g=2, lib_f=1, lib_hg=0, lib_hf=1, comp_g=11, comp_f=12, comp_hg=1, comp_hf=1,
                  adm_g=9, adm_f=6, adm_hg=1, adm_hf=0)
        self.assertEqual((a["off_t"], a["lib_t"], a["ins_g"], a["ins_f"], a["ins_t"], a["ins_hg"], a["ins_hf"], a["ins_h"]), (22, 3, 12, 13, 25, 1, 1, 2))
        self.assertEqual((a["comp_t"], a["comp_h"], a["adm_t"], a["adm_h"]), (23, 2, 15, 1))
        b = ligne(off_g=1, off_f=1)
        t = CC.ajouter(CC.total_vide(), a)
        CC.ajouter(t, b)
        CC.completer(t)
        lg = [("Ecole A", a), ("Ecole B", b), ("Total", t)]
        s1, s2 = CC.spec_inscrits("t", "École", lg), CC.spec_resultats("t", "École", lg)
        self.assertEqual(len(s1["rows"]), 2)
        self.assertEqual(len(s1["rows"][0]), 16)       # libelle + 15 colonnes
        self.assertEqual(len(s2["rows"][0]), 14)       # libelle + 13 colonnes
        self.assertEqual(s1["total"][14], t["ins_hg"])
        s3 = CC.spec_synthese("t", t)
        self.assertEqual([r[0] for r in s3["rows"]][:3], ["Candidats inscrits", "Ont composé", "Admis"])
        self.assertEqual(s3["rows"][3][3], CC.pct(t["comp_t"], t["ins_t"]))          # taux de presence
        self.assertEqual(s3["rows"][4][1], CC.pct(t["adm_g"], t["comp_g"]))          # taux de reussite garcons
        self.assertEqual(len(CC.entetes_plats(s1)), 16)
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
        d = {"annee": a}
        for e, centre, g in ((eco[0], "POBE-CENTRE", "11"), (eco[1], "TOWE", "12")):
            d[f"g_{e['id']}"], d[f"f_{e['id']}"], d[f"c_{e['id']}"], d[f"m_{e['id']}"] = g, "10", centre, "un transfert" if g == "11" else ""
        self.assertEqual(c.post("/juridiction/cep/centres/ecoles", data=d).status_code, 302)
        # la synthese de la circonscription ne contient AUCUN nom d'ecole ; l'onglet du centre, si
        syn = c.get(f"/juridiction/cep/centres?annee={a}&onglet=recap").get_data(as_text=True)
        self.assertIn("POBE-CENTRE", syn)
        self.assertNotIn(eco[0]["nom"], syn)
        self.assertNotIn(eco[1]["nom"], syn)
        ct = c.get(f"/juridiction/cep/centres?annee={a}&onglet=POBE-CENTRE").get_data(as_text=True)
        self.assertIn(eco[0]["nom"], ct)
        self.assertEqual(ct.count("<table class=\"t compact\">") >= 3, True)
        i = eco[0]["id"]
        d = {"annee": a, "centre": "POBE-CENTRE", "action": ""}
        d.update({f"off_g_{i}": "11", f"off_f_{i}": "10", f"off_hg_{i}": "1", f"off_hf_{i}": "0", f"lib_g_{i}": "2", f"lib_f_{i}": "1", f"lib_hg_{i}": "0",
                  f"lib_hf_{i}": "1", f"comp_g_{i}": "12", f"comp_f_{i}": "10", f"comp_hg_{i}": "1", f"comp_hf_{i}": "1", f"adm_g_{i}": "9",
                  f"adm_f_{i}": "8", f"adm_hg_{i}": "1", f"adm_hf_{i}": "0"})
        self.assertEqual(c.post("/juridiction/cep/centres/centre", data=d).status_code, 302)
        with app.app_context():
            import m_juridiction as J
            r = CC.RECAP["f"](a, J.cs_courante())
        t = r["total"]
        self.assertEqual((t["ins_hg"], t["ins_hf"], t["lib_t"], t["adm_g"], t["comp_g"], t["comp_f"]), (1, 1, 3, 9, 12, 10))
        self.assertEqual(c.post("/juridiction/cep/centres/centre", data={"annee": a, "centre": "OKE-OLA", "action": "ajouter", "ecole": str(eco[1]["id"])}).status_code, 302)
        self.assertIn(eco[1]["nom"], c.get(f"/juridiction/cep/centres?annee={a}&onglet=OKE-OLA").get_data(as_text=True))
        c.post("/juridiction/cep/centres/centre", data={"annee": a, "centre": "OKE-OLA", "action": "retirer", "ecole": str(eco[1]["id"])})
        # exports : circonscription et centre, PDF / Word / Excel
        for ext in ("pdf", "docx", "xlsx"):
            for extra in ("", "&centre=POBE-CENTRE"):
                r = c.get(f"/juridiction/cep/centres.{ext}?annee={a}{extra}")
                self.assertEqual(r.status_code, 200, (ext, extra))
                if ext == "pdf":
                    self.assertTrue(r.data.startswith(b"%PDF"))
                else:
                    z = zipfile.ZipFile(io.BytesIO(r.data))
                    if ext == "docx":
                        x = z.read("word/document.xml").decode()
                        self.assertEqual(x.count("<w:tbl>"), 3 if extra else 2)
                        self.assertEqual(eco[0]["nom"] in x, bool(extra))
        self.assertEqual(c.get(f"/juridiction/cep/centres.pdf?annee={a}&centre=INCONNU").status_code, 404)
        c.post("/juridiction/cep/centres/centre", data={"annee": a, "centre": "POBE-CENTRE", "action": "reinit", "ecole": str(i)})
        c.post("/juridiction/cep/centres/centres", data={"annee": a, "action": "supprimer", "centre": "TOWE"})
        self.assertNotIn(">TOWE<", c.get(f"/juridiction/cep/centres?annee={a}&onglet=recap").get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
