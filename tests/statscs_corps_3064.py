# -*- coding: utf-8 -*-
"""Statistiques de la CS (edition Circonscription) : parcours complet. Lancer : python3 -m unittest tests.statscs_corps_3064"""
import html
import io
import os
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.environ["GESCOL_EDITION"] = "cs"
os.environ["SCOLARIS_EDITION"] = "cs"
_D = tempfile.mkdtemp(prefix="gescol_statscs_")
os.environ["GESCOL_DATA"] = _D
os.environ["SCOLARIS_DATA"] = _D

import a_stats_cs as S  # noqa: E402
import config  # noqa: E402
import demo_juridiction  # noqa: E402
from app import app, ex, q  # noqa: E402


def txt(r):
    return html.unescape(r.data.decode())


class TestCalculs(unittest.TestCase):
    def test_classes_et_sections_separees(self):
        ep = {"k": "a", "niv": "EP", "sect": "pub", "ins": {"CP": [10, 12]}, "cl": {"ouv": 2}}
        em = {"k": "b", "niv": "EM", "sect": "pub", "ins": {"gra": [5, 6]}, "cl": {"ouv": 1}}
        pr = {"k": "c", "niv": "EP", "sect": "pri", "ins": {"CP": [3, 3], "CE1": [4, 4]}}
        T = S.totaux([ep, em, pr])
        self.assertEqual((T["cla"], T["sec"], T["est"]), (4, 1, 2))
        self.assertEqual((T["G"], T["F"], T["T"]), (22, 25, 47))
        self.assertEqual(S.cl_sec(T), "4 classes + 1 section")
        self.assertEqual(S.entier("12,6"), 13)
        self.assertEqual(S.num_zone("Zone 3", 1), 3)
        self.assertEqual(S.num_zone("Zone II", 1), 2)

    def test_cep_prevision(self):
        e = {"k": "x", "nom": "EPP X", "niv": "EP", "sect": "pri", "zone": 2, "ins": {"CM1": [10, 20], "CM2": [5, 6]}}
        par = {"defaut": [90, 90], "pri": [70, 70], "tz": {}, "cep": {}}
        L = S.lignes_cep([e], par)
        self.assertEqual((L[0]["pg"], L[0]["pf"], L[0]["cg"], L[0]["cf"]), (7, 14, 5, 6))
        par["tz"]["2"] = {"d": None, "p": [50, 50]}
        self.assertEqual(S.lignes_cep([e], par)[0]["pg"], 5)
        par["cep"]["x"] = {"cg": 9, "cf": 8}
        self.assertEqual(S.lignes_cep([e], par)[0]["cg"], 9)


class TestParcours(unittest.TestCase):
    def test_parcours(self):
        app.config["TESTING"] = True
        demo_juridiction.main()
        with app.app_context():
            ex("UPDATE utilisateurs SET doit_changer_mdp=0")
            for i, z in enumerate(q("SELECT id FROM jur_zones ORDER BY ordre, nom")):
                ex("UPDATE jur_zones SET nom=? WHERE id=?", (f"Zone {i + 1}", z["id"]))
            zones = [dict(z) for z in q("SELECT id, nom FROM jur_zones ORDER BY ordre, nom")]
            cp1 = q("SELECT id FROM utilisateurs WHERE identifiant='cp1'", un=True)["id"]
            ex("INSERT OR REPLACE INTO jur_stats_cp (user_id, zone_id) VALUES (?,?)", (cp1, zones[1]["id"]))
        self.assertGreaterEqual(len(zones), 3)
        c = app.test_client()
        self.assertEqual(c.post("/login", data={"identifiant": "responsable", "mdp": "demo1234"}).status_code, 302)
        a = "2026-2027"
        r = c.get(f"/juridiction/statistiques-cs?annee={a}")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Aucune donnée", txt(r))
        self.assertIn("Statistiques de la CS", txt(c.get("/juridiction/zones")))          # menu
        self.assertEqual(c.post("/juridiction/statistiques-cs/charger", data={"annee": a}).status_code, 302)
        t = txt(c.get(f"/juridiction/statistiques-cs?annee={a}"))
        self.assertIn("Bilan de la circonscription", t)
        self.assertIn("TOTAL", t)
        with app.app_context():
            n = q("SELECT COUNT(*) n FROM jur_stats_ecoles", un=True)["n"]
            par_zone = {r["zone_id"]: r["n"] for r in q("SELECT zone_id, COUNT(*) n FROM jur_stats_ecoles GROUP BY zone_id")}
        self.assertEqual(n, 161)
        self.assertEqual(len(par_zone), 3)
        # public et prive separes
        tp, tv = txt(c.get(f"/juridiction/statistiques-cs?annee={a}&onglet=pub")), txt(c.get(f"/juridiction/statistiques-cs?annee={a}&onglet=pri"))
        self.assertIn("Public – synthèse", tp)
        self.assertIn("Privé – synthèse", tv)
        for o in ("zones", "ecoles", "classes", "cep27", "cep28", "io"):
            self.assertEqual(c.get(f"/juridiction/statistiques-cs?annee={a}&onglet={o}").status_code, 200, o)
        # taux du prive propres : la prevision change
        t28 = txt(c.get(f"/juridiction/statistiques-cs?annee={a}&onglet=cep28"))
        self.assertEqual(c.post("/juridiction/statistiques-cs/taux", data={"annee": a, "tg": "90", "tf": "90", "vg": "50", "vf": "50"}).status_code, 302)
        t28b = txt(c.get(f"/juridiction/statistiques-cs?annee={a}&onglet=cep28"))
        self.assertNotEqual(t28, t28b)
        # exports
        for fmt, debut in (("pdf", b"%PDF"), ("docx", b"PK"), ("xlsx", b"PK")):
            for o in ("circ", "pri", "cep28"):
                r = c.get(f"/juridiction/statistiques-cs/export.{fmt}?annee={a}&onglet={o}")
                self.assertEqual(r.status_code, 200, (fmt, o))
                self.assertTrue(r.data.startswith(debut), (fmt, o))
        # Excel « Par ecole » : aller-retour (import)
        rx = c.get(f"/juridiction/statistiques-cs/export.xlsx?annee={a}&onglet=ecoles")
        self.assertEqual(rx.status_code, 200)
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(rx.data))
        ws = wb.active
        lignes = list(ws.iter_rows(values_only=True))
        i_ent = next(i for i, l in enumerate(lignes) if l and "École" in [str(x) for x in l])
        self.assertEqual(len(lignes) - i_ent - 1, 161)
        r = c.post("/juridiction/statistiques-cs/import", data={"annee": a, "fichier": (io.BytesIO(rx.data), "x.xlsx")},
                   content_type="multipart/form-data")
        self.assertEqual(r.status_code, 302)
        with app.app_context():
            self.assertEqual(q("SELECT COUNT(*) n FROM jur_stats_ecoles", un=True)["n"], 161)
        # le CP1 (zone 2) ne voit que sa zone
        c2 = app.test_client()
        self.assertEqual(c2.post("/login", data={"identifiant": "cp1", "mdp": "demo1234"}).status_code, 302)
        tc = txt(c2.get(f"/juridiction/statistiques-cs?annee={a}&zone={zones[0]['id']}"))     # tente une autre zone : ignoree
        self.assertIn("uniquement votre zone", tc)
        self.assertIn(zones[1]["nom"], tc)
        self.assertNotIn("Charger les données de la CS", txt(c2.get(f"/juridiction/statistiques-cs?annee={a}&onglet=io")))
        self.assertEqual(c2.post("/juridiction/statistiques-cs/charger", data={"annee": a}).status_code, 403)
        # import d'un CP : seules les ecoles de sa zone sont prises
        with app.app_context():
            ex("UPDATE jur_stats_ecoles SET donnees=REPLACE(donnees, '\"ins\"', '\"ins\"') WHERE 0")
            avant = {r["cle"]: r["donnees"] for r in q("SELECT cle, donnees FROM jur_stats_ecoles")}
        r = c2.post("/juridiction/statistiques-cs/import", data={"annee": a, "fichier": (io.BytesIO(rx.data), "x.xlsx")},
                    content_type="multipart/form-data")
        self.assertEqual(r.status_code, 302)
        ex_ = c2.get(f"/juridiction/statistiques-cs/export.xlsx?annee={a}&onglet=ecoles")
        lg = list(load_workbook(io.BytesIO(ex_.data)).active.iter_rows(values_only=True))
        zs = {str(l[4]) for l in lg if l and l[4] and str(l[4]).startswith("Zone ")}
        self.assertEqual(zs, {zones[1]["nom"]}, zs)
        # un CP sans zone connue n'a aucun acces en ecriture hors de son perimetre : taux enregistres pour SA zone seulement
        c2.post("/juridiction/statistiques-cs/taux", data={"annee": a, "tg": "60", "tf": "60", "vg": "40", "vf": "40", "zone": zones[0]["id"]})
        with app.app_context():
            import json
            p = json.loads(q("SELECT donnees FROM jur_stats_params WHERE annee=?", (a,), un=True)["donnees"])
        self.assertEqual(list(p["tz"].keys()), ["2"])
        self.assertEqual(p["defaut"], [90, 90])


if __name__ == "__main__":
    unittest.main()
