# -*- coding: utf-8 -*-
"""v2.9.27 : epreuves du primaire conformes aux normes APC (situation, tache, 3 items de 3 questions minimum, une par ligne), grands nombres, monnaie."""
import os, sys, unittest
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
import banque_epreuves as B
import calcul_cep as CEP
import epreuves_maths as EM


class T(unittest.TestCase):
    def test_normes_primaire(self):
        n = 0
        for cours in B.COURS:
            for p in B.periodes_du_cours(cours):
                for d in B.jeu_complet(cours, p[0], {}):
                    if d["code"] not in ("comp", "math", "es", "est"):
                        continue
                    its = [i for i in d["consignes"] if i["titre"] != "Présentation"]
                    self.assertGreaterEqual(len(its), 3, d["cle"])
                    for it in its[:3]:
                        self.assertGreaterEqual(len(it["questions"]), 3, (d["cle"], it["titre"]))
                    self.assertTrue(d["tache"].startswith("Tu es invité"), d["cle"])
                    self.assertTrue(d.get("contexte") and (d["code"] != "comp" or d["support"]), d["cle"])
                    self.assertAlmostEqual(B.total_bareme(d), 20, 2, d["cle"])
                    n += 1
        self.assertGreater(n, 300)

    def test_maths_trois_domaines(self):
        for cours in B.COURS:
            ctx, tache, its = EM.maths(cours, "T1", 3)
            self.assertEqual([i["titre"].split(" — ")[1] for i in its[:3]], ["Numération et calcul", "Mesures", "Géométrie"])
            self.assertEqual(its[3]["titre"], "Présentation")
        for v in range(3):
            ctx, tache, its = EM.maths("CM2", "C1", 5, variante=v)
            self.assertTrue(all(len(i["questions"]) == 3 for i in its[:3]))

    def test_grands_nombres_et_monnaie(self):
        ch = {t: (rg, its) for t, rg, its in CEP.chapitres("CM2")}
        gn = [v for k, v in ch.items() if k.startswith("Les grands nombres")][0]
        self.assertIn("milliards", gn[0])
        self.assertGreaterEqual(len(gn[1]), 12)
        mo = [v for k, v in ch.items() if k.startswith("Monnaie")][0]
        self.assertIn("dollar", mo[0])
        self.assertTrue(any("$" in q for q, a in mo[1]) and any("€" in q for q, a in mo[1]))
        self.assertEqual(EM.francs(5_000_000_000), "cinq milliards de francs")
        self.assertEqual(EM.francs(5_479_000_000), "cinq milliards quatre cent soixante-dix-neuf millions de francs")
        self.assertEqual(sum(1 for k in ch if k.startswith("Sujet d'entraînement")), 6)
        self.assertEqual(CEP.chapitres("CM2"), CEP.chapitres("CM2"))
        self.assertEqual(CEP.chapitres("CE1"), [])
        for nv in ("CM1", "CM2"):
            for t, rg, its in CEP.chapitres(nv):
                for q, a in its:
                    self.assertTrue(q.strip() and a.strip(), (nv, t, q))


if __name__ == "__main__":
    unittest.main()
