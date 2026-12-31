# -*- coding: utf-8 -*-
"""3119 : prive a part, directeurs retraites conserves, naissances corrigees (ONIOSSOU), personnel par cours."""
import os
import subprocess
import sys
import tempfile
import unittest

CODE = r'''
import m_juridiction as J, referentiel_ecoles as RE
from app import app
from db import q, ex
import pobe_rentree as P, pobe_officiel as O, pobe_zone2 as Z, pobe_prive as V
AR, SA = '<B>ARONI</B> BABADJID', '<B>SOUMANOU</B> ABOUDOU SALAHOU'
with app.app_context():
    J.configurer("cs", "Plateau", "POBE", responsable_titre="CCS", responsable_nom="X", ville="Pobè", telephone="0197000000")
    c = J.cs_courante()
    for e in RE.ecoles_de_cs(c["nom"], c["departement"], a_confirmer=True):
        J.enregistrer_ecole({"code": RE.code(e), "nom": e["nom"], "type": e["type"], "secteur": "public", "commune": e["commune"],
                             "arrondissement": e["arrondissement"], "annee_creation": e["annee"], "directeur_titre": "Directeur"}, c["id"], None)
    P.appliquer(force=True); O.appliquer(force=True); Z.appliquer(force=True)
    an = J.annee()
    # les ecoles du seed sont creees « privees » quand le seed le dit : on simule la 3117 deja passee (retraites retires)
    for e in q("SELECT * FROM jur_ecoles WHERE nom IN ('EPP EBENEZER','EPV LA LICORNE')"):
        pers = J.section(e["id"], "personnel", an) or []
        J.ecrire_section(e["id"], "personnel", [p for p in pers if not Z.est_retraite(p)], an, source="test")
    r = q("SELECT * FROM jur_ecoles WHERE nom='EPP LA RIVIERE DE POBE'", un=True) or q("SELECT * FROM jur_ecoles WHERE nom LIKE '%RIVIERE%' LIMIT 1", un=True)
    b = V.appliquer(force=True)
    noms = " ".join(n for _, n in b["restaures"]).upper()
    assert "ARONI" in noms and "SOUMANOU" in noms, b
    assert b["corriges"] >= 150 and b["naissances"] >= 5, b
    pe = [p for p in J.section(r["id"], "personnel", an) if p["nom"] == "ONIOSSOU"][0]
    assert pe["date_naissance"] == "1974-06-30" and pe["matricule"] == "40686", pe
    b2 = V.appliquer(force=True)
    assert b2["restaures"] == [], b2
    import a_personnel as A
    ex("UPDATE utilisateurs SET doit_changer_mdp=0")
    app.config["TESTING"] = True
    cl = app.test_client()
    assert cl.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
    t = cl.get("/juridiction/personnel?onglet=prive").get_data(as_text=True)
    assert AR in t.upper() and SA in t.upper(), "retraites absents de l'onglet prive"
    t = cl.get("/juridiction/personnel?onglet=enseignants").get_data(as_text=True)
    assert SA not in t.upper() and AR not in t.upper()
    t = cl.get("/juridiction/personnel/retraite?horizon=10").get_data(as_text=True)
    assert AR not in t.upper() and SA not in t.upper()
    pro = A.jur_retraites_proches(an, c["id"], 2)
    assert all(f.get("secteur") != "prive" for f in pro) and not any(f["nom"] == "ONIOSSOU" for f in pro)
    r1 = cl.get("/juridiction/personnel/cours")
    t = r1.get_data(as_text=True)
    assert r1.status_code == 200 and "Maternelle" in t and "CM2" in t and "Ensemble des agents" in t, r1.status_code
    t = cl.get("/juridiction/personnel/cours?secteur=prive").get_data(as_text=True)
    assert "ARONI BABADJID" in t.upper()
    x = cl.get("/juridiction/personnel/cours?export=xlsx")
    assert x.status_code == 200 and x.data[:2] == b"PK"
    # les enseignants du public restent comptes dans le besoin ; le directeur retraite sans classe n'est pas compte comme tenant une classe
print("OK")
'''


class PobePrive(unittest.TestCase):
    def test_prive(self):
        d = tempfile.mkdtemp()
        env = dict(os.environ, GESCOL_EDITION="cs", SCOLARIS_EDITION="cs", GESCOL_DATA=d, SCOLARIS_DATA=d,
                   PYTHONPATH=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        r = subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True)
        self.assertIn("OK", r.stdout, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
