# -*- coding: utf-8 -*-
"""v2.9.52 : renfort des matieres faibles du secondaire (au moins 15 epreuves par matiere et par classe).
Chaque lot est un module renfort_*.py ; un lot absent est simplement ignore (les lots sont livres l'un apres l'autre)."""
import importlib

LOTS = ["renfort_esp0", "renfort_all0", "renfort_hg0", "renfort_frtle", "renfort_esp1", "renfort_esp2", "renfort_esp3", "renfort_esp4", "renfort_all1", "renfort_all2", "renfort_all3", "renfort_all4", "renfort_frtle_import", "renfort_fr1", "renfort_fr2", "renfort_fr3", "renfort_fr4", "renfort_svt1", "renfort_svt2", "renfort_svt3", "renfort_svt4", "renfort_svt5", "renfort_svt6", "renfort_hg1", "renfort_hg2", "renfort_hg3", "renfort_hg4", "renfort_hg5", "renfort_hg6"]


def epreuves(E):
    out = []
    for nom in LOTS:
        try:
            m = importlib.import_module(nom)
        except ImportError:
            continue
        out.extend(m.epreuves(E))
    return out
