# -*- coding: utf-8 -*-
"""3117 : EPP IHORO et EPP OSSOMOU inserees (modifiables) ; directeurs retraites des ecoles privees retires des listes."""
import os
import subprocess
import sys
import tempfile
import unittest

CODE = r'''
import m_juridiction as J, referentiel_ecoles as RE
from app import app
from db import q
import pobe_rentree as P, pobe_officiel as O, pobe_zone2 as Z
import a_tableau as T
with app.app_context():
    J.configurer("cs", "Plateau", "POBE", responsable_titre="CCS", responsable_nom="X", ville="Pobè", telephone="0197000000")
    c = J.cs_courante()
    for e in RE.ecoles_de_cs(c["nom"], c["departement"], a_confirmer=True):
        J.enregistrer_ecole({"code": RE.code(e), "nom": e["nom"], "type": e["type"], "secteur": "public", "commune": e["commune"],
                             "arrondissement": e["arrondissement"], "annee_creation": e["annee"], "directeur_titre": "Directeur"}, c["id"], None)
    P.appliquer(force=True)
    O.appliquer(force=True)
    an = J.annee()
    a = Z.appliquer(force=True)
    assert a["ecoles"] == 2, a
    noms = " ".join(n for _, n in a["retires"]).upper()
    assert "ARONI" in noms and "SOUMANOU" in noms, a["retires"]
    for nom, nb, aut in (("EPP IHORO", 2, 2), ("EPP OSSOMOU", 6, 6)):
        e = q("SELECT * FROM jur_ecoles WHERE nom=?", (nom,), un=True)
        assert e is not None, nom
        assert len(J.section(e["id"], "personnel", an)) == nb, nom
        assert J.section(e["id"], "effectifs", an)["classes"], nom
        v = J.section(e["id"], "rapports", an)["rentree-ep"]["valeurs"]
        assert v["classes_autorisees"] == str(aut) and v["classes_ouvertes"] == str(aut), v
        assert e["directeur_nom"] and e["directeur_tel"], dict(e)
        assert e["zone_id"], nom
    # idempotent : pas de doublon, rien d'ecrase
    e = q("SELECT * FROM jur_ecoles WHERE nom='EPP OSSOMOU'", un=True)
    J.ecrire_section(e["id"], "personnel", [{"nom": "TEST", "prenoms": "X", "role": "enseignant"}], an, source="saisie")
    b = Z.appliquer(force=True)
    assert b["creees"] == 0 and len(q("SELECT 1 FROM jur_ecoles WHERE nom='EPP OSSOMOU'")) == 1, b
    assert len(J.section(e["id"], "personnel", an)) == 1
    # retraites : plus dans les listes de personnel des ecoles privees
    for r in q("SELECT * FROM jur_ecoles WHERE secteur='prive'"):
        for p in (J.section(r["id"], "personnel", an) or []):
            assert not Z.est_retraite(p), (r["nom"], p)
    tot = T.agreger(T.donnees(an, cs_id=c["id"]))["ens"]
    assert tot["aut"] >= 410, tot
print("OK")
'''


class PobeZone2(unittest.TestCase):
    def test_zone2(self):
        d = tempfile.mkdtemp()
        env = dict(os.environ, GESCOL_EDITION="cs", SCOLARIS_EDITION="cs", GESCOL_DATA=d, SCOLARIS_DATA=d,
                   PYTHONPATH=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        r = subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True)
        self.assertIn("OK", r.stdout, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
