# -*- coding: utf-8 -*-
"""Édition « CS POBÈ autonome » : l'application de la Circonscription scolaire de Pobè (Plateau) prête à l'emploi.

Activée par GESCOL_CS_POBE=1 (lancer_cs_pobe.bat / .sh) ou par un fichier cs_pobe.txt à côté du programme, avec l'édition « cs ».
Au premier démarrage, sans aucune saisie : structure de la CS (CCS, trois zones pédagogiques), écoles de la liste officielle,
directeurs et agents du Plateau (annuaire_plateau), rapports de rentrée 2026-2027, personnel et effectifs des 159 écoles (pobe_rentree).
Les données saisies ou transmises ensuite par les écoles gardent toujours la priorité.
"""
import os

import config

_FAIT = False


def actif():
    if config.EDITION != "cs":
        return False
    if os.environ.get("GESCOL_CS_POBE", "").strip() not in ("", "0", "non"):
        return True
    import sys
    for d in (config.BASE_DIR, os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else config.BASE_DIR):
        if os.path.exists(os.path.join(d, "cs_pobe.txt")):       # installateur Windows « CS Pobe »
            return True
    for nom in ("gescol_edition", "scolaris_edition"):           # APK « CS Pobe » (ecrit par preparer.py --pobe)
        try:
            if getattr(__import__(nom), "CS_POBE", False):
                return True
        except Exception:  # noqa: BLE001
            pass
    return False


def au_demarrage():
    global _FAIT
    if _FAIT:
        return
    _FAIT = True
    try:
        if not actif():
            return
        import annuaire_plateau as AP
        import m_juridiction as J
        import referentiel_ecoles as RE
        from db import q
        if q("SELECT 1 FROM jur_structure WHERE id=1", un=True):
            return
        ccs = next((a for a in AP._donnees_brutes().get("agents", {}).get("POBE", []) if a.get("r") == "ccs"), None)
        J.configurer("cs", "Plateau", "POBE", responsable_titre="Le Chef de la Circonscription Scolaire",
                     responsable_nom=((ccs["n"] + " " + ccs["p"]).strip() if ccs else ""), ville="Pobè",
                     telephone=(ccs or {}).get("t", "") or "")
        c = J.cs_courante()
        if c:
            for e in RE.ecoles_de_cs(c["nom"], c["departement"], a_confirmer=True):
                J.enregistrer_ecole({"code": RE.code(e), "nom": e["nom"], "type": e["type"], "secteur": "public",
                                     "commune": e["commune"], "arrondissement": e["arrondissement"], "annee_creation": e["annee"],
                                     "directeur_titre": "Directeur"}, c["id"], None)
    except Exception:  # noqa: BLE001 - ne jamais bloquer l'application
        pass
