# -*- coding: utf-8 -*-
"""3116 : classes autorisees / ouvertes officielles, double calcul du manque d'enseignants, directeurs et contacts (edition CS Pobe)."""
import os
import subprocess
import sys
import tempfile
import unittest

CODE = r'''
import config, m_juridiction as J, referentiel_ecoles as RE
from app import app
from db import q
import pobe_rentree as P, pobe_officiel as O
import jur_calc as C
# calcul pur
r = C.besoin_enseignants({"classes": [{"nom": "CI", "niveau": "CI", "garcons": 5, "filles": 5}] * 6}, [],
                         {"rentree-ep": {"valeurs": {"classes_autorisees": "5", "classes_ouvertes": "6"}}})
assert (r["classes"], r["aut"], r["ouv"], r["ecart"], r["manque"], r["manque_ouv"], r["base"]) == (5, 5, 6, 1, 5, 6, "aut"), r
r = C.besoin_enseignants({"classes": [{"nom": "CI", "niveau": "CI", "garcons": 5, "filles": 5}] * 3}, [])
assert (r["classes"], r["aut"], r["ouv"], r["ecart"], r["manque"], r["base"]) == (3, None, 3, None, 3, "ouv"), r
with app.app_context():
    J.configurer("cs", "Plateau", "POBE", responsable_titre="CCS", responsable_nom="X", ville="Pobè", telephone="0197000000")
    c = J.cs_courante()
    for e in RE.ecoles_de_cs(c["nom"], c["departement"], a_confirmer=True):
        J.enregistrer_ecole({"code": RE.code(e), "nom": e["nom"], "type": e["type"], "secteur": "public", "commune": e["commune"],
                             "arrondissement": e["arrondissement"], "annee_creation": e["annee"], "directeur_titre": "Directeur"}, c["id"], None)
    P.appliquer(force=True)
    a = O.appliquer(force=True)
    assert a["ecoles"] >= 150 and a["classes"] >= 100 and a["directeurs"] >= 60 and a["agents"] >= 100, a
    b = O.appliquer(force=True)
    assert b["agents"] == 0, b
    e = q("SELECT * FROM jur_ecoles WHERE nom='EPP OKE-ODJA'", un=True)
    assert e is not None
    import a_tableau as T
    an = J.annee()
    lignes = T.donnees(an, cs_id=c["id"])
    tot = T.agreger(lignes)["ens"]
    assert tot["aut"] > 300 and tot["ecoles_aut"] > 80, tot
    assert tot["ecart"] == tot["ouv_aut"] - tot["aut"], tot
    assert tot["ecoles_hors_aut"] >= 1 and tot["classes_hors_aut"] >= tot["ecart"], tot
    ah = [l for l in lignes if l["nom"] == "EPP AHOYEYE"][0]
    assert (ah["besoin"]["aut"], ah["besoin"]["ouv"], ah["besoin"]["ecart"]) == (5, 6, 1), ah["besoin"]
    assert ah["directeur_nom"].startswith("ODARE") and "0197266906" in (q("SELECT directeur_tel t FROM jur_ecoles WHERE id=?", (ah["id"],), un=True)["t"] or ""), ah["directeur_nom"]
    # page et exports
    from db import ex
    ex("UPDATE utilisateurs SET doit_changer_mdp=0")
    app.config["TESTING"] = True
    cl = app.test_client()
    rl = cl.post("/login", data={"identifiant": "admin", "mdp": "admin123"})
    assert rl.status_code == 302, rl.status_code
    r = cl.get("/juridiction/statistiques/enseignants")
    t = r.get_data(as_text=True)
    assert r.status_code == 200 and "Selon les classes ouvertes" in t and "Manque selon les classes autorisées" in t, (r.status_code, t[:300])
    r = cl.get("/juridiction/statistiques/enseignants?export=xlsx")
    assert r.status_code == 200 and r.data[:2] == b"PK", r.status_code
    r = cl.get("/juridiction/statistiques/enseignants?export=pdf")
    assert r.status_code == 200 and r.data[:4] == b"%PDF", r.status_code
print("OK")
'''


class PobeOfficiel(unittest.TestCase):
    def test_officiel(self):
        d = tempfile.mkdtemp()
        env = dict(os.environ, GESCOL_EDITION="cs", SCOLARIS_EDITION="cs", GESCOL_DATA=d, SCOLARIS_DATA=d,
                   PYTHONPATH=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        r = subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True)
        self.assertIn("OK", r.stdout, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
