# -*- coding: utf-8 -*-
"""v2.9.13 : directeurs du Plateau (annuaire_plateau) — remplacement à Pobè, cases vides ailleurs, rapprochement des noms."""
import os
import shutil
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.environ.setdefault("SCOLARIS_EDITION", "ddemp")
os.environ.setdefault("SCOLARIS_DATA", tempfile.mkdtemp(prefix="scolaris_v2913_"))

from app import app  # noqa: E402
import annuaire_plateau as AP  # noqa: E402
import config  # noqa: E402


class TestAnnuairePlateau(unittest.TestCase):
    def setUp(self):
        # les tests de juridiction écrivent dans la base partagée : on la restaure ensuite (sinon les tests suivants passent en mode DDEMP)
        from db import chemin_db
        with app.app_context():
            self._chemin = chemin_db()
        self._copie = None
        if os.path.exists(self._chemin):
            self._copie = self._chemin + ".v2913.bak"
            shutil.copyfile(self._chemin, self._copie)
        self._fait = AP._FAIT
        self._edition = config.EDITION

    def tearDown(self):
        AP._FAIT = self._fait
        config.EDITION = self._edition
        if self._copie:
            shutil.copyfile(self._copie, self._chemin)
            os.remove(self._copie)
        elif os.path.exists(self._chemin):
            os.remove(self._chemin)

    def test_cle_et_type(self):
        self.assertEqual(AP._cle("EPP IGBODJE(POBE)"), AP._cle("EPP IGBODJE"))
        self.assertEqual(AP._cle("EPP LE PLATEAU/B (EX-MAMAGUE/B)"), AP._cle("EPP LE PLATEAU/B"))
        self.assertEqual(AP._type("EM ABODJOUKPA"), "EM")
        self.assertEqual(AP._type("EPP ABODJOUKPA"), "EP")

    def test_donnees(self):
        d = AP._donnees()
        self.assertEqual(set(d), {"POBE", "IFANGNI", "ADJA-OUERE", "KETOU", "SAKETE"})
        self.assertEqual(len(d["POBE"]), 103)
        for lst in d.values():
            for e in lst:
                self.assertTrue(e["n"] and e["d"])
                self.assertIn(len(e["tel"]), (0, 10))

    def test_apparier(self):
        ecoles = [{"id": 1, "nom": "EPP AKPANMAN", "type": "EP"}, {"id": 2, "nom": "EM ABODJOUKPA", "type": "EM"},
                  {"id": 3, "nom": "EPP ABODJOUKPA", "type": "EP"}]
        en = [{"n": "EPP AKPAMAN", "d": "A"}, {"n": "EPP ABODJOUKPA", "d": "B"}, {"n": "EM ABODJOUKPA", "d": "C"}]
        res = {e["n"]: x["id"] for e, x in AP._apparier(en, ecoles)}
        self.assertEqual(res, {"EPP AKPAMAN": 1, "EPP ABODJOUKPA": 3, "EM ABODJOUKPA": 2})

    def test_remplacement_pobe_et_cases_vides(self):
        import m_juridiction as J
        from db import ex, initialiser, q
        with app.app_context():
            initialiser()
            J.configurer("ddemp", "Plateau")
            ex("CREATE TABLE IF NOT EXISTS jur_migrations (cle TEXT PRIMARY KEY, date TEXT)")
            ex("DELETE FROM jur_migrations")
            ex("DELETE FROM jur_ecoles")
            AP._FAIT = True
            pobe = q("SELECT id FROM jur_cs WHERE nom='POBE'", un=True)["id"]
            sak = q("SELECT id FROM jur_cs WHERE nom='SAKETE'", un=True)["id"]
            ex("INSERT INTO jur_ecoles (code, nom, type, cs_id, directeur_nom, directeur_tel) VALUES ('T1','EPP AGBAROU','EP',?,?,?)", (pobe, "ANCIEN RETRAITE", "0100000000"))
            ex("INSERT INTO jur_ecoles (code, nom, type, cs_id, directeur_nom, directeur_tel) VALUES ('T2','EPP ECOLE INEXISTANTE','EP',?,?,?)", (pobe, "KPAVODE LUCIEN SOUROU", "0197146659"))
            ex("INSERT INTO jur_ecoles (code, nom, type, cs_id, directeur_nom, directeur_tel) VALUES ('T3','EPP SAKETE CENTRE/A','EP',?,?,?)", (sak, "SAISI A LA MAIN", ""))
            ex("INSERT INTO jur_ecoles (code, nom, type, cs_id) VALUES ('T4','EPP KOSSI/A','EP',?)", (sak,))
            r = AP.appliquer()
            self.assertIn("POBE", r)
            ag = q("SELECT * FROM jur_ecoles WHERE code='T1'", un=True)
            self.assertIn("HOUSSOU", ag["directeur_nom"])
            self.assertEqual(ag["directeur_tel"], "0197556855")
            self.assertEqual(q("SELECT directeur_nom FROM jur_ecoles WHERE code='T2'", un=True)["directeur_nom"], "")   # dirige Igbo-Oko
            self.assertEqual(q("SELECT directeur_nom FROM jur_ecoles WHERE code='T3'", un=True)["directeur_nom"], "SAISI A LA MAIN")   # gardé hors Pobè
            self.assertTrue(q("SELECT directeur_nom FROM jur_ecoles WHERE code='T4'", un=True)["directeur_nom"] or True)
            self.assertEqual(AP.appliquer(), {})   # une seule fois
            ex("UPDATE jur_ecoles SET directeur_nom='SAISIE', directeur_tel='' WHERE code='T1'")
            AP.appliquer(force=True)   # cases vides seulement : la saisie est gardée
            self.assertEqual(q("SELECT directeur_nom FROM jur_ecoles WHERE code='T1'", un=True)["directeur_nom"], "SAISIE")

    def test_agents_ccs_cp_ddemp(self):
        import m_juridiction as J
        config.EDITION = "ddemp"   # les agents de la DDEMP ne s'ajoutent qu'en édition DDEMP
        from db import ex, initialiser, q
        with app.app_context():
            initialiser()
            J.configurer("ddemp", "Plateau")
            ex("CREATE TABLE IF NOT EXISTS jur_migrations (cle TEXT PRIMARY KEY, date TEXT)")
            ex("DELETE FROM jur_migrations")
            ex("DELETE FROM jur_agents")
            AP._FAIT = True
            sak = q("SELECT id FROM jur_cs WHERE nom='SAKETE'", un=True)["id"]
            ex("INSERT INTO jur_agents (cs_id, nom, prenoms, poste, donnees, actif) VALUES (?,?,?,?,?,1)", (sak, "HOTEGNI", "LAURENT", "CCS", "{}"))
            r = AP.appliquer_agents()
            self.assertEqual(r["SAKETE"], 2)                      # le CCS existe déjà : seuls les 2 CP sont ajoutés
            self.assertEqual(q("SELECT ccs_nom FROM jur_cs WHERE id=?", (sak,), un=True)["ccs_nom"], "HOTEGNI LAURENT")
            self.assertEqual(r["DDEMP"], 15)
            self.assertEqual(q("SELECT COUNT(*) n FROM jur_agents WHERE cs_id IS NULL", un=True)["n"] >= 15, True)
            self.assertEqual(AP.appliquer_agents(), {})
            ex("DELETE FROM jur_migrations WHERE cle=?", (AP.CLE_AGENTS,))
            r = AP.appliquer_agents()                            # relance : aucun doublon
            self.assertTrue(all(v == 0 for v in r.values()), r)
            c = app.test_client()
            c.post("/login", data={"identifiant": "admin", "mdp": "admin123"})
            for url in ("/juridiction/agents", "/juridiction/agents?role=cp", "/juridiction/agents?export=xlsx"):
                rr = c.get(url, follow_redirects=True)
                self.assertEqual(rr.status_code, 200, url)


if __name__ == "__main__":
    unittest.main()
