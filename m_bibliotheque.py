# -*- coding: utf-8 -*-
"""v2.9.32 — Bibliothèque : une seule porte d'entrée, bien rangée, vers tous les documents et épreuves de l'application
(fiches de préparation, épreuves et évaluations, cahiers, livrets, schémas et cartes, sujets CEP, documents du secondaire).
Rangement par type puis par niveau ; recherche instantanée ; chaque rubrique ne s'affiche que si elle existe dans l'édition."""
import config
from flask import render_template, url_for

# (groupe, titre, endpoint, description, cycle : "p" primaire, "s" secondaire, "*" tous)
RUBRIQUES = [
    ("Préparer la classe", "Fiches de préparation (APC)", "prep_fiches", "Fiches par niveau et par matière, PDF et Word, avec réponses attendues et supports figurés.", "p"),
    ("Préparer la classe", "Résumés des leçons", "prep_resumes", "Résumés prêts à copier, avec figures.", "p"),
    ("Préparer la classe", "Programmes et guides", "prep_programmes", "Programmes officiels et guides d'accompagnement.", "p"),
    ("Préparer la classe", "Planification", "prep_planif", "Progressions et répartition annuelle.", "p"),
    ("Préparer la classe", "Mes cours et documents", "ens_sec", "Vos cours, fiches et documents du secondaire.", "s"),
    ("Épreuves et évaluations", "Évaluations (formatives et sommatives)", "prep_evaluations", "Épreuves par niveau selon les normes APC (situation, support, tâche, items).", "p"),
    ("Épreuves et évaluations", "Ressources du secondaire", "ress_sec", "Épreuves APC, fiches, travaux pratiques, exposés, révisions.", "s"),
    ("Épreuves et évaluations", "Comité d'évaluation, épreuves et grilles", "epreuves_accueil", "Épreuves de l'établissement, grilles de correction, comité.", "*"),
    ("Épreuves et évaluations", "Préparation au CEP", "cep_accueil", "Sujets, épreuves blanches et suivi des candidats.", "p"),
    ("Épreuves et évaluations", "Cahiers de révision Terminale (PDF)", "docs_peda", "Documents de révision pour les classes d'examen.", "s"),
    ("Cahiers et livrets", "Cahiers de dictées", "cahiers_dictees", "Dictées par niveau, PDF et Word.", "p"),
    ("Cahiers et livrets", "Cahiers d'écriture (CE1 à CM2)", "cahiers_ecriture", "Écriture sur lignes Seyes : lettres, mots, proverbes, textes, grille d'évaluation.", "p"),
    ("Cahiers et livrets", "Cahiers de calcul et de calcul mental", "cahiers_calcul", "Exercices, grands nombres, monnaie (FCFA, euro, dollar), préparation au CEP.", "p"),
    ("Cahiers et livrets", "Livret de conjugaison", "livret_conjugaison", "Tableaux des verbes, groupes, formes personnelles et impersonnelles.", "p"),
    ("Cahiers et livrets", "Cahiers de langues", "cahiers_langues", "Langues nationales et étrangères.", "p"),
    ("Schémas et cartes", "Schémas et cartes du Bénin", "schemas_accueil", "Cartes, figures, schémas de SVT et de PCT à projeter ou à imprimer.", "*"),
]
ORDRE = ["Préparer la classe", "Épreuves et évaluations", "Cahiers et livrets", "Schémas et cartes"]


def rubriques(existe):
    sec = config.secondaire()
    sortie = {g: [] for g in ORDRE}
    for g, titre, ep, desc, cycle in RUBRIQUES:
        if (cycle == "p" and sec) or (cycle == "s" and not sec) or not existe(ep):
            continue
        sortie[g].append({"titre": titre, "ep": ep, "desc": desc})
    return [(g, lst) for g, lst in sortie.items() if lst]


def enregistrer(app, H):
    def existe(ep):
        try:
            url_for(ep)
            return True
        except Exception:  # noqa: BLE001
            return False

    @app.route("/bibliotheque")
    @H.connexion_requise()
    def bibliotheque():
        return render_template("bibliotheque.html", groupes=rubriques(existe))
