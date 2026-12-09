# -*- coding: utf-8 -*-
"""v2.9.46 — Règles d'emploi des images dans les épreuves.
* Secondaire : pas d'image dans les épreuves littéraires (français, langues, histoire-géographie, philosophie) ; les figures restent
  dans les épreuves scientifiques (mathématiques, SVT, physique-chimie-technologie).
* Primaire : au CM1 et au CM2, seules les épreuves de mathématique et d'éveil (EST, ES) portent des figures ; le français, l'éducation
  artistique et l'EPS n'en portent pas. Du CI au CE2, rien ne change.
Conception : Maître Aimé FACHOLA"""
import unicodedata

LITTERAIRES = ("francais", "anglais", "allemand", "espagnol", "histoire-geographie", "histoire geographie", "philosophie", "lettres")
CM_AVEC_FIGURES = ("math", "est", "es")


def _na(t):
    return unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower().strip()


def sec_litteraire(texte):
    """Vrai si le texte (qui commence par le nom de la matière dans les épreuves du secondaire) est celui d'une épreuve littéraire."""
    debut = _na(texte)[:40]
    return any(debut == m or debut.startswith(m + " ") for m in LITTERAIRES)


def primaire_permis(cours, code):
    """Vrai si l'épreuve du primaire (cours CI…CM2, code comp/expr/dictee/math/est/es/ea/eps) peut porter des figures."""
    if str(cours or "").upper() in ("CM1", "CM2"):
        return str(code or "") in CM_AVEC_FIGURES
    return True


def bloc_html_filtre(texte):
    """Filtre « fig_texte » des pages d'épreuves : figures du texte, sauf pour une épreuve littéraire du secondaire."""
    if sec_litteraire(texte):
        return ""
    import figures
    return figures.bloc_html(texte, "Figures")
