# -*- coding: utf-8 -*-
"""v2.9.51 : exposé COMPLET du secondaire selon les normes d'un exposé éducatif.
Structure : page de garde (modifiable) · sommaire · introduction (accroche, présentation, problématique, annonce du plan)
· développement (I, II, III… avec sous-parties A, B et transitions) · conclusion (bilan, ouverture) · bibliographie / webographie · annexes.
Le texte est rédigé à partir du thème, des axes et de la méthode de la discipline ; les faits précis (dates, citations, chiffres)
sont signalés par [à compléter] pour que le groupe les ajoute après ses recherches."""
import re
import exposes_canevas as CV

SECTIONS = [("plan", "Plan de l'exposé"), ("introduction", "Introduction"), ("developpement", "Développement"),
            ("conclusion", "Conclusion"), ("sources", "Bibliographie et webographie"), ("annexes", "Annexes")]

GARDE_CHAMPS = [("republique", "République"), ("ministere", "Ministère"), ("ecole", "Établissement"), ("annee", "Année scolaire"),
                ("type", "Type de document"), ("matiere", "Matière"), ("theme", "Thème"), ("membres", "Présenté par (un nom par ligne)"),
                ("classe", "Classe"), ("prof", "Professeur"), ("date", "Date de remise"), ("mention", "Mention libre (facultatif)")]

_A = ["Définition et cadre", "Analyse et illustration"]


def _bas(t):
    return t[:1].lower() + t[1:] if t else t


def _sous(a):
    """Découpe un axe en deux sous-parties A/B (sur « et », « puis », « ; », « : »), sinon modèle de la discipline."""
    p = re.split(r"\s+(?:et|puis)\s+|\s*:\s*", a, maxsplit=1)
    if len(p) == 2 and len(p[0]) > 3 and len(p[1]) > 3:
        return [(CV._maj(p[0]), p[0]), (CV._maj(p[1]), p[1])]
    return [(f"{CV._maj(a)} : définition et cadre", a), (f"{CV._maj(a)} : analyse et exemples", a)]


_PAR = {
    "Français": ("Dans l'œuvre étudiée, le point {a} occupe une place importante. Il convient de rappeler la situation, puis de s'appuyer sur des passages précis, cités entre guillemets avec la page [à compléter : deux citations].",
                 "Ces passages révèlent la manière dont l'auteur construit ses personnages et son point de vue, par le choix du narrateur, du ton et des procédés d'écriture. On peut en tirer que le point {a} est bien au cœur du message de l'œuvre."),
    "Histoire-Géographie": ("Pour comprendre le point {a}, il faut d'abord le situer dans le temps et dans l'espace : on précisera les dates, les lieux et les acteurs concernés [à compléter : dates et lieux exacts].",
                            "Les causes et les conséquences du point {a} apparaissent ensuite : elles sont politiques, économiques et sociales, et elles se lisent encore aujourd'hui au Bénin et en Afrique de l'Ouest. Un document (carte, frise, témoignage) vient l'illustrer."),
    "SVT": ("Les termes scientifiques liés au point {a} doivent d'abord être définis avec précision. Le phénomène est ensuite décrit à partir d'observations et d'un schéma légendé [à compléter : schéma].",
            "Le mécanisme explique les conséquences pour l'être vivant ou pour le milieu. Un exemple pris dans notre environnement montre l'intérêt de bien connaître le point {a}, notamment pour la prévention et l'hygiène."),
    "Physique-Chimie": ("Les grandeurs et les lois relatives au point {a} sont énoncées avec leurs unités [à compléter : définition, formule, unité]. Une expérience simple, décrite par son matériel et son protocole, permet de les vérifier.",
                        "Une application numérique complète l'étude et fait apparaître l'ordre de grandeur des résultats. On en déduit les règles de sécurité et les usages pratiques du point {a}."),
    "Mathématiques": ("La propriété relative au point {a} est énoncée avec ses hypothèses, puis justifiée étape par étape [à compléter : énoncé et démonstration].",
                      "Un exemple numérique traité en entier montre comment utiliser le point {a} ; une application concrète (mesure, construction, partage) en souligne l'utilité dans la vie courante."),
    "Philosophie": ("La question du point {a} est d'abord posée et les notions sont définies, dans leur sens courant puis dans leur sens philosophique [à compléter : définitions].",
                    "Une thèse est ensuite exposée avec l'auteur qui la défend, un argument et un exemple ; une objection est discutée avant de conclure sur le point {a}."),
}
_DEF = ("L'étude du point {a} suppose de commencer par des repères clairs : on précisera les mots-clés, le contexte et ce que le programme de la classe demande de retenir [à compléter : définitions].",
        "L'analyse du point {a} s'appuie sur des faits précis et au moins un exemple local ou un document (texte, carte, schéma, tableau) [à compléter : exemple et source].")


def _paras(mat, a, k):
    modele = _PAR.get(mat, _DEF)
    return modele[k].format(a="« " + _bas(a) + " »")


def redige(e):
    """e = (matière, niveaux, thème, axes, consigne) -> dict(section -> texte) prêt à être édité par le groupe."""
    mat, niv, titre, axes_txt, consigne = e[:5]
    m = CV.METHODE.get(mat, CV.METHODE_DEFAUT)
    ax = CV._axes(axes_txt)[:5] or [titre]
    rom = CV.ORDINAUX
    plan = ["Introduction"]
    for i, a in enumerate(ax):
        plan.append(f"{rom[i]}. {CV._maj(a)}")
        s = _sous(a)
        plan += [f"    A. {s[0][0]}", f"    B. {s[1][0]}"]
    plan += ["Conclusion", "Bibliographie et webographie", "Annexes"]
    prob = f"Sur le thème « {titre} », que faut-il comprendre et retenir ? Pour y répondre, nous étudierons successivement : " + " ; ".join("« " + _bas(x) + " »" for x in ax) + "."
    intro = [f"Accroche — Commençons par {m['accroche']} [à compléter].",
             f"Présentation du sujet — Notre exposé de {mat} porte sur « {titre} »" + (f" (classes de {niv})" if niv else "") + f". Il convient de rappeler {m['contexte']}.",
             f"Problématique — {prob}",
             "Annonce du plan — Nous verrons d'abord " + _bas(ax[0]) + (", puis " + ", puis ".join(_bas(x) for x in ax[1:]) if len(ax) > 1 else "") + "."]
    dev = []
    for i, a in enumerate(ax):
        s = _sous(a)
        dev.append(f"{rom[i]}. {CV._maj(a)}")
        dev.append(f"A. {s[0][0]}")
        dev.append(_paras(mat, s[0][1], 0))
        dev.append(f"B. {s[1][0]}")
        dev.append(_paras(mat, s[1][1], 1))
        if i == 0 and consigne:
            dev.append(f"Remarque du professeur : {consigne}")
        dev.append(f"Transition — " + (f"Après avoir étudié {_bas(a)}, nous allons voir {_bas(ax[i + 1])}." if i + 1 < len(ax) else f"Ayant étudié {_bas(a)}, nous pouvons dresser le bilan de notre exposé."))
    concl = [f"Bilan — Au terme de cet exposé sur « {titre} », nous avons étudié successivement " + " ; ".join("« " + _bas(a) + " »" for a in ax) + ". Nous répondons ainsi à la problématique posée au départ [à compléter : réponse en 3 ou 4 phrases].",
             f"Ouverture — Piste pour prolonger la réflexion : {m['ouverture']}.",
             "Nous vous remercions de votre attention et restons disponibles pour vos questions."]
    src = ["Ouvrages (modèle) : NOM Prénom, Titre de l'ouvrage, Ville, Éditeur, année de publication, pages consultées. [à compléter]",
           "Manuel de la classe : " + m["sources"][0] + ". [à compléter : titre, collection, année]"]
    src += ["– " + s for s in m["sources"][1:]]
    src += ["Webographie (modèle) : Nom du site, « Titre de la page », adresse du site, consulté le JJ/MM/AAAA. [à compléter]"]
    annexes = ["Annexe 1 — Document, schéma, carte ou tableau cité dans l'exposé [à compléter].", "Annexe 2 — Extraits ou illustrations utiles (légendés et sourcés) [à compléter]."]
    return {"plan": "\n".join(plan), "introduction": "\n".join(intro), "developpement": "\n\n".join(dev),
            "conclusion": "\n".join(concl), "sources": "\n".join(src), "annexes": "\n".join(annexes)}


def garde_defaut(ident, x, cl, prof, mem):
    ident = ident or {}
    return {"republique": "RÉPUBLIQUE DU BÉNIN", "ministere": "Ministère des Enseignements Secondaire, Technique et de la Formation Professionnelle",
            "ecole": ident.get("ecole", "") or "", "annee": ident.get("annee", "") or "", "type": "EXPOSÉ", "matiere": x["matiere"], "theme": x["titre"],
            "membres": "\n".join(f"{m['nom'].upper()} {m['prenoms']}" for m in mem), "classe": cl["nom"], "prof": prof or "",
            "date": x["remise"] or "", "mention": ""}
