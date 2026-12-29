# -*- coding: utf-8 -*-
"""3094 : préremplissage de la circonscription de Pobè (rapports de rentrée, personnel, effectifs) dans l'édition CS."""
import os
import subprocess
import sys
import tempfile
import unittest

CODE = r'''
import os
import config, m_juridiction as J, referentiel_ecoles as RE
from app import app
from db import q
import pobe_rentree as P
with app.app_context():
    J.configurer("cs", "Plateau", "POBE", responsable_titre="CCS", responsable_nom="X", ville="Pobè", telephone="0197000000")
    c = J.cs_courante()
    for e in RE.ecoles_de_cs(c["nom"], c["departement"], a_confirmer=True):
        J.enregistrer_ecole({"code": RE.code(e), "nom": e["nom"], "type": e["type"], "secteur": "public", "commune": e["commune"],
                             "arrondissement": e["arrondissement"], "annee_creation": e["annee"], "directeur_titre": "Directeur"}, c["id"], None)
    a = P.appliquer(force=True)
    assert a["ecoles"] >= 150, a
    assert a["rapports"] >= 150 and a["personnel"] >= 150, a
    b = P.appliquer(force=True)
    assert b["rapports"] == 0 and b["personnel"] == 0 and b["creees"] == 0, b
    import a_fiches as AF
    secs = AF.sections_brutes("2026-2027")
    e = q("SELECT * FROM jur_ecoles WHERE nom='EPP AHOYEYE'", un=True)
    v, _ = AF.fiche_de(secs[e["id"]], "rentree-ep")
    assert AF.etat("rentree-ep", v, "EP")[0] == "recue", AF.etat("rentree-ep", v, "EP")
    assert v["directeur_nom"].startswith("ODARE")
    print("OK")
'''


class PobeRentree(unittest.TestCase):
    def test_prefill(self):
        d = tempfile.mkdtemp()
        env = dict(os.environ, GESCOL_EDITION="cs", SCOLARIS_EDITION="cs", GESCOL_DATA=d, SCOLARIS_DATA=d,
                   PYTHONPATH=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        r = subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True)
        self.assertIn("OK", r.stdout, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
