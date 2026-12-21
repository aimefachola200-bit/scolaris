# -*- coding: utf-8 -*-
"""Statistiques du CEP de l'ecole (tests). Lancer : python3 -m unittest tests.cepstats_corps_3055"""
import html as html_mod
import subprocess
import os
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.environ.setdefault("GESCOL_EDITION", "publique")
os.environ.setdefault("SCOLARIS_EDITION", "publique")
_D = tempfile.mkdtemp(prefix="gescol_cepstats_")
os.environ.setdefault("GESCOL_DATA", _D)
os.environ.setdefault("SCOLARIS_DATA", _D)

import m_cep_stats as S  # noqa: E402


def txt(r):
    return html_mod.unescape(r.data.decode())


class TestCalculs(unittest.TestCase):
    def test_totaux_et_controles(self):
        d = {"off_g": 10, "off_f": 12, "lib_g": 2, "lib_f": 1, "ins_hg": 1, "ins_hf": 0, "comp_g": 11, "comp_f": 12, "adm_g": 8, "adm_f": 9}
        t = S.totaux(d)
        self.assertEqual((t["ins_g"], t["ins_f"], t["ins_t"], t["ins_h"]), (12, 13, 25, 1))
        self.assertEqual((t["comp_t"], t["adm_t"]), (23, 17))
        self.assertEqual(S.controler(d), [])
        self.assertTrue(S.controler(dict(d, comp_g=13)))        # plus de presents que d'inscrits
        self.assertTrue(S.controler(dict(d, adm_f=13)))         # plus d'admis que de presents
        self.assertTrue(S.controler(dict(d, ins_hg=20)))        # plus de handicapes que d'inscrits
        self.assertEqual(S.session_de("2026-2027"), "2027")
        self.assertEqual(S.entier(" 7 "), 7)
        self.assertIsNone(S.entier("x"))
        sp = S.spec_historique([("2027 (2026-2027)", d)])
        self.assertEqual(sp["rows"][0][6], 25)
        self.assertEqual(sp["rows"][0][12], 73.9)      # 17 / 23
        self.assertEqual(sp["rows"][0][3], "+2,3")


SCRIPT = r'''
import html, os, sys, tempfile, subprocess
ED = os.environ["CEPSTATS_ED"]
os.environ["SCOLARIS_EDITION"] = ED; os.environ["GESCOL_EDITION"] = ED
os.environ["SCOLARIS_DATA"] = os.environ["GESCOL_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.getcwd())
subprocess.run([sys.executable, "demo.py"], check=True, env=dict(os.environ), stdout=subprocess.DEVNULL)
from app import app, q, ex
import config
app.config["TESTING"] = True
def ok(r, code=200):
    assert r.status_code == code, (r.request.path, r.status_code, r.data[-800:]); return r
def txt(r): return html.unescape(r.data.decode())
with app.app_context():
    ex("UPDATE utilisateurs SET doit_changer_mdp=0")
c = app.test_client(); ok(c.post("/login", data={"identifiant": "directeur", "mdp": "demo1234"}), 302)
a = config.ANNEE_ACTIVE
t = txt(ok(c.get("/cep/statistiques?annee=" + a)))
assert "Statistiques du CEP de l'école" in t and "Taux de présence" in t and "Historique des sessions" in t, t[-2000:]
assert "Statistiques du CEP" in txt(ok(c.get("/cep")))          # lien du menu (groupe Examens CEP)
f = {"off_g": "10", "off_f": "12", "lib_g": "2", "lib_f": "1", "ins_hg": "1", "ins_hf": "0", "comp_g": "11", "comp_f": "12", "comp_hg": "1", "comp_hf": "0", "adm_g": "8", "adm_f": "9", "adm_hg": "0", "adm_hf": "0", "annee": a}
ok(c.post("/cep/statistiques/enregistrer", data=f), 302)
t = txt(ok(c.get("/cep/statistiques?annee=" + a)))
assert "25" in t and "73,9 %" in t, t[-3000:]                    # 17 admis / 23 presents
# incoherence : refusee, rien d'enregistre
r = ok(c.post("/cep/statistiques/enregistrer", data=dict(f, comp_g="99")), 302)
t = txt(ok(c.get("/cep/statistiques?annee=" + a)))
assert "73,9 %" in t
# les admis rejoignent la transmission
with app.app_context():
    import json
    eco = q("SELECT id FROM ecoles ORDER BY id", un=True)["id"]
    row = q("SELECT donnees FROM documents_modules WHERE cle=?", (f"e{eco}:transmission:cep:{a}",), un=True)
    tr = json.loads(row["donnees"]) if row else None
    assert tr and tr["admis_g"] == 8 and tr["admis_f"] == 9, tr
r = ok(c.get("/cep/statistiques.pdf?annee=" + a)); assert r.data.startswith(b"%PDF")
r = ok(c.get("/cep/statistiques.docx?annee=" + a)); assert r.data.startswith(b"PK")
r = c.get("/cep/statistiques.xlsx?annee=" + a); assert r.status_code in (200, 501) and (r.status_code == 501 or r.data.startswith(b"PK"))
assert c.get("/cep/statistiques?annee=abc").status_code == 200
print("CEPSTATS-OK")
'''


class TestParcoursEcole(unittest.TestCase):
    def _lancer(self, ed):
        env = dict(os.environ)
        for k in ("SCOLARIS_EDITION", "SCOLARIS_DATA", "GESCOL_EDITION", "GESCOL_DATA"):
            env.pop(k, None)
        env["CEPSTATS_ED"] = ed
        return subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, env=env, capture_output=True, text=True, timeout=600)

    def test_publique(self):
        r = self._lancer("publique")
        self.assertIn("CEPSTATS-OK", r.stdout, r.stdout[-3000:] + r.stderr[-6000:])

    def test_privee(self):
        r = self._lancer("privee")
        self.assertIn("CEPSTATS-OK", r.stdout, r.stdout[-3000:] + r.stderr[-6000:])


if __name__ == "__main__":
    unittest.main()
