# -*- coding: utf-8 -*-
"""v2.9.42 — Sujets d'expression écrite et épreuves d'éveil (ES, EST) plus développés : situations de la vie courante, thèmes étudiés
pendant la période réinvestis dans la tâche, consignes de longueur. Textes originaux SCOLARIS."""
import hashlib
import random

LIEUX = ["Pobè", "Kétou", "Dassa-Zoumè", "Parakou", "Lokossa", "Abomey", "Natitingou", "Savalou", "Kandi", "Ouidah"]
NOMS = ["Koffi", "Awa", "Sika", "Bio", "Rachida", "Tobi", "Akim", "Nafissa", "Codjo", "Ayaba"]

# --------------------------------------------------------------------------- situations de la vie courante par genre
VIE = {   # cadres de la vie courante, valables pour tout thème du sujet : ils s'ajoutent à la situation de l'épreuve
    "lettre": [
        "Tu habites {lieu}. Ce problème, tu le constates chaque jour sur le chemin de l'école, au marché ou devant ta maison, et plusieurs familles de ton quartier en souffrent. "
        "Les habitants en ont déjà parlé lors d'une réunion, mais rien n'a changé. Ta lettre sera lue par une personne qui ne connaît pas la situation : sois précis(e), poli(e) et convaincant(e).",
        "{nom}, ton camarade de {lieu}, t'a raconté ce qui se passe près de chez lui, et toi-même tu l'as vu de tes yeux. Les parents d'élèves comptent sur vous pour alerter les responsables. "
        "Ton texte doit donner des faits, des exemples vécus et des solutions réalistes.",
    ],
    "recit": [
        "Les faits que tu racontes peuvent être tirés de la vie de tous les jours à {lieu} : au marché, sur le chemin de l'école, à la maison ou dans la cour de récréation. "
        "Tu peux t'inspirer d'un fait que tu as vécu, vu ou entendu raconter par tes parents. Respecte l'ordre : début, événement principal, fin ; fais parler les personnages et dis ce qu'ils ressentent.",
    ],
    "conte": [
        "Dans les villages de ta région, les anciens racontent le soir, sous les étoiles, des histoires où les animaux parlent et où les plus malins s'en sortent grâce à leur intelligence. "
        "Une leçon de sagesse conclut toujours le conte.",
    ],
    "article": [
        "Le journal de ton école paraît chaque trimestre et il est lu par les élèves, les maîtres et les parents de {lieu}. Le directeur compte sur ton article pour informer "
        "avec exactitude : réponds aux questions Qui ? Quoi ? Où ? Quand ? Pourquoi ? et choisis un titre accrocheur.",
    ],
    "affiche": [
        "L'affiche sera collée à l'entrée de l'école et au centre de santé de {lieu}, là où les familles passent chaque jour. Elle doit être comprise par tous, même par ceux qui lisent peu : "
        "peu de mots, un slogan, un dessin ou un schéma, des informations pratiques (lieu, date, heure).",
    ],
    "description": [
        "Tu vis à {lieu} et tu connais bien cet endroit : tu y vas tous les jours ou presque. Décris-le de manière à ce que quelqu'un qui ne l'a jamais vu puisse l'imaginer : "
        "ce qu'on voit, ce qu'on entend, ce qu'on sent, ce qu'on fait là.",
    ],
    "invitation": [
        "Les familles de {lieu} sont occupées par les travaux de la journée : ton invitation doit donner envie de venir et dire clairement qui invite, qui est invité, "
        "à quelle occasion, où, quand et à quelle heure.",
    ],
    "dialogue": [
        "La scène a lieu dans la vie de tous les jours, à {lieu}, entre deux personnes que tu connais bien. Chacune a sa manière de parler. "
        "Écris les paroles à la ligne avec les tirets, ajoute quelques indications (ton, gestes) entre parenthèses et fais vivre la conversation.",
    ],
    "compte_rendu": [
        "Ton compte rendu sera lu par le directeur et affiché dans la classe de {lieu}. Il doit rapporter les faits dans l'ordre, sans rien inventer, avec des phrases courtes, "
        "et dire ce que tu as appris ou retenu.",
    ],
    "discours": [
        "Tu prends la parole à {lieu} devant des parents, des maîtres et des responsables du village. Salue l'assemblée, présente ton idée avec des arguments tirés de la vie "
        "de tous les jours, et termine par un appel à agir.",
    ],
    "plaidoyer": [
        "Dans ta localité de {lieu}, certaines familles hésitent encore. Utilise des arguments tirés de la vie de tous les jours, des exemples de réussite connus de tous et "
        "termine par un engagement ou une demande précise.",
    ],
    "phrases": [
        "Tu es à {lieu}. Les phrases que tu écris parlent de ce que tu vois ou fais chaque jour : à la maison avec ta famille, à l'école avec tes camarades ou au marché.",
    ],
}
LIGNES = {"CE2": "cinq à six lignes", "CM1": "huit à dix lignes", "CM2": "douze à quinze lignes"}
GENRES_LIGNES = {"lettre", "recit", "conte", "article", "affiche", "description", "invitation", "dialogue", "compte_rendu", "discours", "plaidoyer"}


def _rng(*cle):
    return random.Random(int(hashlib.sha1("|".join(map(str, cle)).encode()).hexdigest()[:12], 16))


def themes_etudies(prog, maxi=3):
    """titres des SA étudiées pendant la période (ES, EST, puis français) : thèmes à réinvestir."""
    out = []
    for m in ("es", "est", "ea"):
        for _n, t in (prog.get(m, {}).get("sas") or [])[-2:]:
            t = str(t).strip()
            if t and t not in out:
                out.append(t)
    return out[:maxi]


def enrichir_expression(cours, per, t, prog):
    """(contexte, tache, consignes[]) enrichis pour un sujet d'expression écrite : situation de vie courante + thèmes étudiés + longueur."""
    r = _rng("expr42", cours, per)
    genre = t["genre"]
    pool = VIE.get(genre) or []
    base = t["contexte"]
    if cours in ("CI", "CP") or not pool:
        return base, t["tache"], list(t["consignes"])
    lieu, nom = r.choice(LIEUX), r.choice(NOMS)
    vie = r.choice(pool).format(lieu=lieu, nom=nom)
    th = themes_etudies(prog)
    ctx = base + " " + vie
    if th:
        ctx += " Ce sujet te rappelle ce que ta classe a étudié pendant la période : " + " ; ".join("« " + x + " »" for x in th) + "."
    cons = list(t["consignes"])
    if th:
        cons.append("Réinvestis dans ton texte au moins deux notions ou mots étudiés en classe (thèmes : " + ", ".join(th) + ").")
    if genre in GENRES_LIGNES and cours in LIGNES:
        cons.append(f"Écris ton texte en {LIGNES[cours]}, en soignant l'écriture et la ponctuation.")
    return ctx, t["tache"], cons


# --------------------------------------------------------------------------- éveil : situation de la vie courante (support)
SUPPORT_ES = [
    "Au village de {lieu}, les habitants se réunissent sous l'arbre à palabres pour parler de la vie commune. {nom}, élève de {cours}, y accompagne son grand-père. "
    "On y discute de la propreté du quartier, du respect des règles de circulation devant l'école et de la manière de se comporter les uns envers les autres. Plusieurs enfants jettent "
    "des déchets dans la rue, un conducteur ne s'arrête pas au passage des piétons et deux voisins se disputent pour une histoire de clôture. Le chef demande aux enfants ce qu'ils ont appris "
    "à l'école pour aider le village à mieux vivre ensemble.",
    "Pendant la semaine du civisme à {lieu}, l'école de {nom} accueille les parents et les autorités locales. Les élèves de {cours} présentent des saynètes sur la vie en société : "
    "respect du bien commun, entraide dans la famille, règles de sécurité sur la route et droits de l'enfant. À la fin, le directeur invite les enfants à expliquer ce qu'ils ont appris "
    "et à dire comment ils mettent ces leçons en pratique dans leur famille et dans leur quartier.",
]
SUPPORT_EST = [
    "Le club scientifique de l'école de {lieu} prépare une exposition pour les parents. {nom}, élève de {cours}, observe avec ses camarades ce qui se passe autour d'eux : l'eau du puits "
    "est parfois trouble, les moustiques se multiplient dans les flaques, les plantes du jardin de l'école poussent mieux près du compost et la lampe de la classe ne s'allume plus quand "
    "la pile est usée. Le maître leur demande d'expliquer chaque phénomène avec ce qu'ils ont appris en éducation scientifique et technologique et de proposer des actions simples.",
    "Après la récolte à {lieu}, {nom} et sa classe de {cours} visitent le champ-école et le centre de santé. Ils constatent que certaines plantes manquent d'eau, que des déchets attirent "
    "les mouches près de la cuisine et que l'infirmier conseille de se laver les mains avant de manger. Chaque équipe doit relier ses observations aux notions étudiées en classe, expliquer "
    "ce qu'elle a compris et dire ce qu'elle ferait pour améliorer la situation.",
]


def support_eveil(mat, cours, per, themes):
    r = _rng("eveil42", mat, cours, per)
    lieu, nom = r.choice(LIEUX), r.choice(NOMS)
    pool = SUPPORT_ES if mat == "es" else SUPPORT_EST
    s = r.choice(pool).format(lieu=lieu, nom=nom, cours=cours)
    if themes:
        s += " Ce mois-ci, la classe a étudié : " + " ; ".join("« " + x + " »" for x in themes) + "."
    return s


def question_vie(mat, sujet):
    """4e question de chaque item : application à la situation du support."""
    if mat == "es":
        return (f"Dans la situation du texte, comment la leçon « {sujet} » aiderait-elle les habitants ? Donne un conseil précis.", "RP : conseil précis et cohérent avec la leçon.")
    return (f"À partir de la situation du texte, explique en une phrase comment les notions de « {sujet} » permettent d'agir.", "RP : explication cohérente avec la leçon.")
