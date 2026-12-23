# -*- coding: utf-8 -*-
"""Epreuves des UP vers les ecoles. Lancer : python3 -m unittest tests.epup_corps_3065"""
import html
import io
import os
import subprocess
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = r'''
import html, io, os, sys, tempfile, subprocess, json, gzip
ED = os.environ["EPUP_ED"]
os.environ["SCOLARIS_EDITION"] = ED; os.environ["GESCOL_EDITION"] = ED
os.environ["SCOLARIS_DATA"] = os.environ["GESCOL_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.getcwd())
import a_up_epreuves_envoi as EV
def txt(r): return html.unescape(r.data.decode())
if ED == "cs":
    import demo_juridiction
    from app import app, q, ex
    app.config["TESTING"] = True
    demo_juridiction.main()
    with app.app_context(): ex("UPDATE utilisateurs SET doit_changer_mdp=0")
    c = app.test_client(); assert c.post("/login", data={"identifiant": "responsable", "mdp": "demo1234"}).status_code == 302
    with app.app_context():
        up = q("SELECT id FROM jur_up ORDER BY id", un=True)["id"]
    a = "2026-2027"
    assert "Épreuves retenues par les UP" in txt(c.get(f"/juridiction/up/epreuves-envoi?annee={a}"))
    assert c.get(f"/juridiction/up/{up}/epreuves-envoi.epup?annee={a}").status_code == 404      # rien de retenu
    cles = ["CM2-M1-comp", "CM2-M1-math"]
    import banque_epreuves as B
    per = B.periodes_du_cours("CM2")[0][0]
    cles = [f"CM2-{per}-{e['code']}" for e in B.organigramme("CM2", B.PER[per][2])][:2]
    ok = c.post(f"/juridiction/up/{up}/epreuves/statuts", data={"annee": a, "cle": cles, "statut": ["retenue", "ecartee"], "date": ["2027-01-15", ""], "remarque": ["salle 2", ""]})
    assert ok.status_code in (302, 200), ok.status_code
    r = c.get(f"/juridiction/up/{up}/epreuves-envoi.epup?annee={a}")
    assert r.status_code == 200 and len(r.data) > 500, r.status_code
    open(os.environ["EPUP_FICHIER"], "wb").write(r.data)
    c2 = EV.depaqueter(r.data)
    assert len(c2["epreuves"]) == 1 and c2["epreuves"][0]["date_prevue"] == "2027-01-15", c2["epreuves"]
    # alteration detectee
    brut = json.loads(gzip.decompress(r.data)); brut["epreuves"][0]["discipline"] = "x"
    try:
        EV.depaqueter(gzip.compress(json.dumps(brut).encode())); assert False
    except ValueError: pass
    try:
        EV.depaqueter(b"pas un fichier"); assert False
    except ValueError: pass
    print("EPUP-CS-OK")
else:
    subprocess.run([sys.executable, "demo.py"], check=True, env=dict(os.environ), stdout=subprocess.DEVNULL)
    from app import app, q, ex
    app.config["TESTING"] = True
    with app.app_context(): ex("UPDATE utilisateurs SET doit_changer_mdp=0")
    c = app.test_client(); assert c.post("/login", data={"identifiant": "directeur", "mdp": "demo1234"}).status_code == 302
    a = "2026-2027"
    assert "Aucune épreuve reçue" in txt(c.get(f"/epreuves-up?annee={a}"))
    assert "Épreuves de mon UP" in txt(c.get("/epreuves-up"))
    data = open(os.environ["EPUP_FICHIER"], "rb").read()
    r = c.post("/epreuves-up/importer", data={"fichier": (io.BytesIO(b"xxx"), "a.epup")}, content_type="multipart/form-data"); assert r.status_code == 302
    r = c.post("/epreuves-up/importer", data={"fichier": (io.BytesIO(data), "a.epup")}, content_type="multipart/form-data"); assert r.status_code == 302
    t = txt(c.get(f"/epreuves-up?annee={a}")); assert "2027-01-15" in t and "salle 2" in t, t[-1500:]
    c.post("/epreuves-up/importer", data={"fichier": (io.BytesIO(data), "a.epup")}, content_type="multipart/form-data")
    with app.app_context():
        rows = q("SELECT id FROM ecole_up_epreuves"); assert len(rows) == 1, len(rows); eid = rows[0]["id"]
    for ext, deb in (("pdf", b"%PDF"), ("docx", b"PK")):
        for p in ("sujet", "corrige", "grille"):
            r = c.get(f"/epreuves-up/{eid}.{ext}?partie={p}"); assert r.status_code == 200 and r.data.startswith(deb), (ext, p, r.status_code)
    assert c.get("/epreuves-up/9999.pdf").status_code == 404
    c.post(f"/epreuves-up/{eid}/supprimer")
    assert "Aucune épreuve reçue" in txt(c.get(f"/epreuves-up?annee={a}"))
    print("EPUP-ECOLE-OK")
'''


class TestEpUp(unittest.TestCase):
    def test_parcours(self):
        fich = os.path.join(tempfile.mkdtemp(), "x.epup")
        for ed, marque in (("cs", "EPUP-CS-OK"), ("publique", "EPUP-ECOLE-OK")):
            env = dict(os.environ)
            for k in ("SCOLARIS_EDITION", "SCOLARIS_DATA", "GESCOL_EDITION", "GESCOL_DATA"):
                env.pop(k, None)
            env["EPUP_ED"], env["EPUP_FICHIER"] = ed, fich
            r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, env=env, capture_output=True, text=True, timeout=900)
            self.assertIn(marque, r.stdout, r.stdout[-2500:] + r.stderr[-5000:])


if __name__ == "__main__":
    unittest.main()
