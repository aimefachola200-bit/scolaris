# -*- coding: utf-8 -*-
"""3120 : centres de composition du CEP 2027 (liste officielle de la CS de Pobe) et responsables de centre."""
import os
import subprocess
import sys
import tempfile
import unittest

CODE = r'''
import m_juridiction as J, referentiel_ecoles as RE
from app import app
from db import q, ex
import pobe_rentree as P, pobe_officiel as O, pobe_zone2 as Z, pobe_centres as C
A = "2026-2027"
with app.app_context():
    J.configurer("cs", "Plateau", "POBE", responsable_titre="CCS", responsable_nom="X", ville="Pobè", telephone="0197000000")
    c = J.cs_courante()
    for e in RE.ecoles_de_cs(c["nom"], c["departement"], a_confirmer=True):
        J.enregistrer_ecole({"code": RE.code(e), "nom": e["nom"], "type": e["type"], "secteur": "public", "commune": e["commune"],
                             "arrondissement": e["arrondissement"], "annee_creation": e["annee"], "directeur_titre": "Directeur"}, c["id"], None)
    P.appliquer(force=True); O.appliquer(force=True); Z.appliquer(force=True)
    b = C.appliquer(force=True)
    assert b["centres"] == 8 and b["affectees"] == 106 and not b["non_trouvees"], b
    n = {r["centre"]: r["n"] for r in q("SELECT centre, COUNT(*) n FROM jur_cep_provenance WHERE annee=? GROUP BY centre", (A,))}
    assert n == {"POBE-NORD": 10, "POBE/C": 8, "OKE-OLA": 19, "ONIGBOLO": 20, "TOWE": 16, "ZONE RESIDENTIELLE": 13, "POBE-CENTRE": 9, "OKE-ATA": 11}, n
    assert q("SELECT resp_tel FROM jur_cep_centre_resp WHERE annee=? AND centre='TOWE'", (A,), un=True)["resp_tel"] == "0195525947"
    ib = q("SELECT p.centre FROM jur_cep_provenance p JOIN jur_ecoles e ON e.id=p.ecole_id WHERE p.annee=? AND e.nom LIKE '%IBATE%'", (A,))
    assert [x["centre"] for x in ib] == ["TOWE"], [dict(x) for x in ib]
    os_ = q("SELECT p.centre FROM jur_cep_provenance p JOIN jur_ecoles e ON e.id=p.ecole_id WHERE p.annee=? AND e.nom='EPP OSSOMOU'", (A,), un=True)
    assert os_ and os_["centre"] == "ZONE RESIDENTIELLE", os_ and dict(os_)
    # affectation faite a la main : conservee
    eid = q("SELECT p.ecole_id FROM jur_cep_provenance p WHERE p.annee=? AND p.centre='TOWE' LIMIT 1", (A,), un=True)["ecole_id"]
    ex("UPDATE jur_cep_provenance SET centre='OKE-ATA', maj='2027-01-01' WHERE annee=? AND ecole_id=?", (A, eid))
    b2 = C.charger(c["id"])
    assert b2["affectees"] == 0 and q("SELECT centre FROM jur_cep_provenance WHERE annee=? AND ecole_id=?", (A, eid), un=True)["centre"] == "OKE-ATA", b2
    ex("UPDATE jur_cep_provenance SET centre='TOWE', maj=NULL WHERE annee=? AND ecole_id=?", (A, eid))
    C.appliquer(); assert C.appliquer() is None
    ex("UPDATE utilisateurs SET doit_changer_mdp=0")
    app.config["TESTING"] = True
    cl = app.test_client()
    assert cl.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
    h = cl.get("/juridiction/cep/centres?annee=2026-2027&onglet=TOWE").get_data(as_text=True)
    assert "AHLONSOU" in h and "0195525947" in h, h[:300]
    h = cl.get("/juridiction/cep/centres?annee=2026-2027&onglet=centres").get_data(as_text=True)
    assert "LAWANI" in h
    r = cl.post("/juridiction/cep/centres/centres", data={"action": "resp", "annee": A, "centre": "TOWE", "resp_nom": "NOUVEAU NOM", "resp_tel": "0100000000"})
    assert r.status_code == 302
    assert "NOUVEAU NOM" in cl.get("/juridiction/cep/centres?annee=2026-2027&onglet=TOWE").get_data(as_text=True)
    print("OK")
'''


class T(unittest.TestCase):
    def test_centres(self):
        d = tempfile.mkdtemp()
        env = dict(os.environ, GESCOL_EDITION="cs", SCOLARIS_EDITION="cs", GESCOL_DATA=d, SCOLARIS_DATA=d,
                   PYTHONPATH=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        r = subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True,
                           cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.assertIn("OK", r.stdout, r.stdout[-800:] + r.stderr[-1500:])


if __name__ == "__main__":
    unittest.main()
