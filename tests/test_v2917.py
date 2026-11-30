# -*- coding: utf-8 -*-
"""v2.9.17 : sur téléphone, la barre du haut garde les boutons Auto et Cachets."""
import os


def test_barre_telephone_garde_boutons():
    css = open(os.path.join(os.path.dirname(__file__), "..", "static", "style.css"), encoding="utf-8").read()
    assert ".bh-user{display:none}" not in css
    assert ".bh-user .btn-theme{font-size:11px" in css
