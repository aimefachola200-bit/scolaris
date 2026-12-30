# -*- coding: utf-8 -*-
"""3103 — Cahier de conseils de l'enseignant : l'avis du directeur (texte, date, signature).

Le directeur (ou la directrice) y consigne, pour chaque enseignant, ses constats, son avis et ses conseils : après une visite de
classe, à la suite du conseil des maîtres, ou après lecture du cahier de classe / des fiches de préparation.
L'enseignant lit ses propres avis (jamais ceux des collègues) ; la page s'imprime en PDF avec la signature du directeur, le cachet
(masquable par le bouton « Cachets ») et une case « Vu et pris connaissance » pour l'enseignant. Liste également exportable en Excel.
"""
from datetime import date

from flask import g, redirect, url_for

import registres as R

ORIGINES = ["Visite de classe", "Conseil des maîtres", "Cahier de classe / cahier journal", "Fiches de préparation", "Cahier de notes",
            "Entretien individuel", "Autre"]
COURS = ["Maternelle", "CI", "CP", "CE1", "CE2", "CM1", "CM2", "6e", "5e", "4e", "3e", "2nde", "1ère", "Tle"]
APPRECIATIONS = ["Très satisfaisant", "Satisfaisant", "Passable", "À améliorer", "Insuffisant"]


def enregistrer(app, H):
    H.DROITS["cahier_conseils"] = {"admin", "fondateur", "directeur", "secretaire", "responsable", "chef_service", "cp", "agent", "enseignant"}
    R.types_documents({"reg_conseils_avis": "Cahier de conseils de l'enseignant"})
    G = R.Groupe(app, H, "conseils", "Cahier de conseils", "cahier_conseils", ico="patrimoine",
                 ecriture_roles={"admin", "fondateur", "directeur", "secretaire", "responsable", "chef_service", "cp"},
                 sous_titre="Avis, constats et conseils du directeur pour chaque enseignant (visite, conseil des maîtres, cahier de classe)",
                 listes={"origines_cc": ORIGINES, "cours_cc": COURS, "appreciations_cc": APPRECIATIONS})

    def en_application_enseignant():
        return H.config.EDITION == "enseignant"

    def ecriture():
        """Direction : toujours. GESCOL Enseignant : l'enseignant note lui-meme l'avis recu (le directeur signe la page imprimee)."""
        u = g.get("user")
        if not u:
            return False
        return en_application_enseignant() or (u["role"] if "role" in u.keys() else "") in G.ecriture_roles

    def limite():
        """Un enseignant ne voit que ses propres avis (sauf dans GESCOL Enseignant, application personnelle)."""
        if en_application_enseignant():
            return None
        u = g.get("user")
        if u and (u["role"] if "role" in u.keys() else "") == "enseignant":
            return "enseignant", u["nom"]
        return None

    def ent():
        return {"niveau": "ECOLE", "entite": R.entite_courante()[1]}

    G.registre("avis", "Avis du directeur", [
        ("date", "Date", "date"), ("enseignant", "Enseignant(e)", "texte"), ("classe", "Classe / cours", "choix:cours_cc"),
        ("origine", "À la suite de", "choix:origines_cc"), ("appreciation", "Appréciation", "choix:appreciations_cc"),
        ("constats", "Constats", "long"), ("avis", "Avis du directeur", "long"), ("conseils", "Conseils et recommandations", "long"),
        ("delai", "À revoir pour le (date ou période)", "texte")],
        unite="avis", oblig="enseignant", ordre="date DESC, id DESC", portee="ecole", feuille="Cahier de conseils", entite=True, niveaux=["ECOLE"],
        filtres=("origine", "appreciation", "classe"), colonnes=("date", "enseignant", "classe", "origine", "appreciation", "avis", "conseils"),
        defauts=lambda: dict(ent(), date=date.today().isoformat()), limite=limite, ecriture=ecriture,
        signataires=lambda _l: [R.signature_vide("L'enseignant(e) — vu et pris connaissance"), R.signature_autorite("Le Directeur / La Directrice")],
        doc="Cahier de conseils de l'enseignant",
        aide="Une ligne par avis. L'enseignant ne voit que ses propres avis ; le PDF porte la signature du directeur et la case « vu et pris connaissance ». "
             "Écrivez le nom de l'enseignant comme dans son compte.")

    @app.route("/cahier-conseils")
    @H.connexion_requise("cahier_conseils")
    def conseils_accueil():
        return redirect(url_for("reg_page", gcle="conseils", rcle="avis"))
