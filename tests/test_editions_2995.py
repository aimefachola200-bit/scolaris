# -*- coding: utf-8 -*-
"""v2.9.86 : editions separees (primaire / secondaire / enseignant du secondaire), paquets de mise a jour par groupe, cache de la banque."""
import os
import subprocess
import sys
import tempfile
import unittest

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RACINE)
sys.path.insert(0, os.path.join(RACINE, "packaging"))


def lancer(code, **env):
    e = dict(os.environ)
    e.update(env)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=300, cwd=RACINE, env=e)
    return r.stdout.strip().splitlines(), r.stderr


class TestEditions(unittest.TestCase):
    def test_exclusions_par_groupe(self):
        import fabriquer_maj as FM
        import m_docs_peda as M
        cyc = FM.cycles_fichiers()
        d = "documents_pedagogiques/"
        self.assertEqual({k[len(d):]: v for k, v in cyc.items() if k.startswith(d)}, {x[0]: x[2] for x in M.DOCS})
        sec = [k for k, c in cyc.items() if k.startswith(d) and c == "secondaire"]
        prim = [k for k, c in cyc.items() if k.startswith(d) and c == "primaire"]
        tous = [k for k, c in cyc.items() if k.startswith(d) and c == "tous"]
        self.assertTrue(sec and prim and tous)
        self.assertTrue(FM.exclu("prim", "banque_secondaire_3.json.gz", cyc))
        self.assertTrue(FM.exclu("prim", sec[0], cyc))
        self.assertFalse(FM.exclu("prim", prim[0], cyc))
        self.assertTrue(FM.exclu("sec", prim[0], cyc))
        self.assertFalse(FM.exclu("sec", sec[0], cyc))
        self.assertFalse(FM.exclu("sec", "banque_secondaire_3.json.gz", cyc))
        self.assertFalse(FM.exclu("", sec[0], cyc))
        self.assertFalse(FM.exclu("", prim[0], cyc))
        self.assertTrue(FM.exclu("sec", "cahiers_officiels/maths_cp.pdf", cyc))
        self.assertTrue(FM.exclu("sec", "textes_officiels/arrete_075_2018.pdf", cyc))
        self.assertFalse(FM.exclu("sec", "textes_officiels/arrete_bepc_2024.pdf", cyc))
        self.assertFalse(FM.exclu("prim", "cahiers_officiels/maths_cp.pdf", cyc))
        for g in ("prim", "sec"):
            self.assertFalse(FM.exclu(g, tous[0], cyc))
            self.assertFalse(FM.exclu(g, "icons/icon-192.png", cyc))

    def test_nom_de_paquet_sur(self):
        import maj_auto as MA
        self.assertEqual(MA._nom_sur("MAJ-CODE-sec.zip", "x"), "MAJ-CODE-sec.zip")
        self.assertEqual(MA._nom_sur("../MAJ-CODE.zip", "x"), "x")
        self.assertEqual(MA._nom_sur("MAJ-CODE/../a", "x"), "x")
        self.assertEqual(MA._nom_sur(None, "MAJ-CODE.zip"), "MAJ-CODE.zip")

    def test_suffixe_par_edition(self):
        for ed, att in (("sec_enseignant", "-sec"), ("sec_privee", "-sec"), ("privee", "-prim"), ("publique", "-prim"), ("enseignant", "-prim")):
            sortie, err = lancer("import maj_auto; print('S' + maj_auto._suffixe())", SCOLARIS_EDITION=ed, SCOLARIS_DATA=tempfile.mkdtemp())
            self.assertEqual(sortie[-1] if sortie else None, "S" + att, ed + " " + err[-300:])

    def test_edition_enseignant_secondaire(self):
        sortie, err = lancer("import config, insignes; print(config.EDITION, config.SECONDAIRE, config.enseignant(), config.NOMS_APPLI[config.EDITION], config.PORTS[config.EDITION], insignes.cle_courante())",
                             SCOLARIS_EDITION="sec_enseignant", SCOLARIS_DATA=tempfile.mkdtemp())
        self.assertEqual(sortie[-1], "enseignant True True SCOLARIS Enseignant Secondaire 5109 sec_enseignant", err[-300:])
        import ens_mode  # noqa: F401  (le perimetre professeur est actif dans toutes les editions du secondaire)

    def test_cache_banque(self):
        d = tempfile.mkdtemp()
        code = "import m_ressources_sec as M, json; b = M.banque(); print(len(b)); print(M._chemin_cache()); print(json.dumps(b[10], sort_keys=True)[:200])"
        s1, e1 = lancer(code, SCOLARIS_DATA=d)
        self.assertGreater(int(s1[0]), 2000, e1[-300:])
        self.assertTrue(os.path.isfile(s1[1]))
        s2, e2 = lancer(code, SCOLARIS_DATA=d)
        self.assertEqual(s1, s2, e2[-300:])


if __name__ == "__main__":
    unittest.main()
