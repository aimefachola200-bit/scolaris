# -*- coding: utf-8 -*-
"""v2.9.47 — Supports de compréhension de l'écrit PLUS LONGS (rédaction originale SCOLARIS).

Les supports des évaluations mensuelles, des révisions, des évaluations de rentrée et des examens blancs ne comptaient qu'un
paragraphe de 20 à 70 mots. Chacun est prolongé de deux paragraphes (CE2 à CM2) ou d'un paragraphe (CE1) : le texte d'origine reste
le premier paragraphe, donc toutes les questions d'origine restent valables ; une ou deux questions de compréhension sur la suite
sont ajoutées à l'item 1. Les supports des évaluations trimestrielles (reformulations INFRE) sont déjà longs et ne changent pas.

SUITES[(cours, période)] = ([paragraphes ajoutés], [(question, réponse attendue), …])
Conception : Maître Aimé FACHOLA"""

SUITES = {}


def _s(cours, per, paragraphes, questions):
    SUITES[(cours, per)] = (list(paragraphes), list(questions))


def installer(X):
    """Prolonge les textes de banque_textes (X.T) ; sans effet si un texte est déjà prolongé ou absent."""
    for cle, (paras, qs) in SUITES.items():
        e = X.T.get(cle)
        if not e or e.get("_long"):
            continue
        e["texte"] = e["texte"].rstrip() + "\n\n" + "\n\n".join(paras)
        if e.get("items"):
            e["items"][0] = list(e["items"][0]) + [tuple(q) for q in qs]
        e["_long"] = True


# =========================================================================================================== CM1
_s("CM1", "M1", [
    "Au centre de santé du quartier, la file d'attente s'allonge dès le matin. Les malades reçoivent une solution pour se réhydrater, un mélange d'eau, de sel et de sucre que les infirmiers leur font boire à petites gorgées. Les cas les plus graves sont couchés sous une tente installée dans la cour.",
    "Le soir, le chef de quartier réunit les familles sous l'arbre à palabres. Il rappelle qu'il faut se laver les mains avec du savon avant de manger et après être allé aux latrines. Quinze jours plus tard, plus personne ne tombe malade et les habitants continuent d'appliquer ces règles d'hygiène."],
   [("Comment les infirmiers soignent-ils les malades ?", "Ils leur font boire une solution d'eau, de sel et de sucre pour les réhydrater."),
    ("Quel conseil le chef de quartier rappelle-t-il aux familles ?", "Se laver les mains avec du savon avant de manger et après les latrines.")])
_s("CM1", "M2", [
    "Chaque matin, Dossou emmène son petit-fils Kokou dans la pirogue pour lui montrer l'étendue du mal. Près des berges, l'eau est noire et couverte d'une pellicule grasse. Des bouteilles flottent entre les roseaux et les poissons, devenus rares, s'éloignent vers le large.",
    "Kokou décide d'agir. Avec ses camarades du club de l'environnement, il organise une journée de nettoyage. Pendant tout un samedi, les enfants ramassent les sachets, trient les déchets et les déposent dans des bacs que la mairie a fournis. Le soir, grand-père Dossou sourit : « Si chacun fait sa part, la lagune guérira. »"],
   [("Que décide Kokou avec ses camarades ?", "Organiser une journée de nettoyage de la lagune."),
    ("Que pense grand-père Dossou à la fin du texte ?", "Que si chacun fait sa part, la lagune guérira.")])
_s("CM1", "M3", [
    "Dès l'installation, le directeur confie la surveillance des panneaux à un groupe d'élèves volontaires. Chaque vendredi, ils essuient la poussière qui recouvre les plaques et vérifient que les lampes fonctionnent. Ils notent leurs observations dans un cahier.",
    "Le soir, des mamans viennent aussi à l'école pour suivre des cours d'alphabétisation. Grâce à la lumière, elles apprennent à lire et à écrire sans fatiguer leurs yeux. Au bout de quelques mois, tout le village est fier de son école éclairée par le soleil."],
   [("Que font les élèves volontaires chaque vendredi ?", "Ils essuient la poussière des panneaux et vérifient que les lampes fonctionnent."),
    ("Qui vient suivre des cours le soir à l'école ?", "Des mamans, pour apprendre à lire et à écrire.")])
_s("CM1", "M4", [
    "Dès le lendemain, la maîtresse reçoit l'oncle de Sika en présence du chef d'arrondissement. Elle lui rappelle que la loi interdit de marier une fille trop jeune et que l'école est un droit pour tous les enfants. L'oncle baisse la tête, un peu honteux.",
    "Sika reprend sa place en classe. Elle travaille avec courage et rêve de devenir sage-femme. Plus tard, elle racontera son histoire aux élèves du village pour qu'aucune autre fille ne subisse le même sort."],
   [("Que rappelle la maîtresse à l'oncle de Sika ?", "Que la loi interdit de marier une fille trop jeune et que l'école est un droit pour tous les enfants."),
    ("Que rêve de devenir Sika ?", "Sage-femme.")])
_s("CM1", "M5", [
    "Le jour de la fête, dès le lever du soleil, la place du village se remplit de spectateurs. Les tambours donnent le rythme et les danseurs, vêtus de pagnes brillants, entrent en cercle. Les masques représentent des oiseaux, des visages de femmes ou des animaux de la brousse.",
    "Le chef du village explique aux enfants que cette cérémonie transmet la mémoire des ancêtres et enseigne le respect des mères. Les élèves de l'école de Kétou ont préparé un exposé et un petit spectacle pour les visiteurs. À la fin de la journée, tous applaudissent longuement les artistes."],
   [("Que représentent les masques ?", "Des oiseaux, des visages de femmes ou des animaux de la brousse."),
    ("Que transmet cette cérémonie, selon le chef du village ?", "La mémoire des ancêtres et le respect des mères.")])
_s("CM1", "M6", [
    "Dès sa première réunion, le conseil dresse la liste des problèmes de l'école : les latrines sont sales, le portail est cassé et plusieurs élèves jettent leurs papiers dans la cour. Chaque délégué reçoit une mission. Awa s'occupe de la propreté, Marcel du matériel et Fatou de la bibliothèque.",
    "Au bout de deux mois, la cour est propre, les bancs sont réparés et de nombreux livres circulent dans les classes. Le directeur félicite le conseil devant toute l'école. Les élèves comprennent que, lorsqu'on s'organise ensemble, on peut améliorer la vie de tous."],
   [("Quels problèmes le conseil relève-t-il dans l'école ?", "Les latrines sales, le portail cassé et les papiers jetés dans la cour."),
    ("De quoi Awa s'occupe-t-elle ?", "De la propreté.")])
_s("CM1", "D0", [
    "Pendant le premier trimestre, Koffi tient sa promesse. Chaque soir, il lit dix minutes à la lueur de la lampe, puis il raconte à sa petite sœur ce qu'il a compris. Il a déjà terminé deux livres de la bibliothèque de l'école.",
    "Aïcha, elle, s'applique à bien former ses lettres. Elle copie une phrase tous les jours et se relit pour corriger ses erreurs. À la fin du trimestre, la maîtresse remarque ses progrès et les affiche au tableau d'honneur."],
   [("Que fait Koffi chaque soir ?", "Il lit dix minutes, puis raconte à sa petite sœur ce qu'il a compris."),
    ("Où la maîtresse affiche-t-elle les progrès d'Aïcha ?", "Au tableau d'honneur.")])
_s("CM1", "EP1", [
    "Un samedi matin, Rachidi accompagne son père, qui fait partie des volontaires. Les hommes portent des seaux de sable sur la tête pendant que les femmes préparent de l'eau fraîche et des beignets pour les ouvriers. Le maçon explique aux enfants comment on aligne les briques avec un fil à plomb.",
    "Quelques mois plus tard, le toit est posé et les murs sont peints en jaune. Le jour de l'inauguration, le maire coupe le ruban devant les parents réunis. Les élèves entrent en rang dans leurs nouvelles salles, claires et spacieuses, et remercient tous ceux qui ont aidé."],
   [("Que font les femmes pendant le chantier ?", "Elles préparent de l'eau fraîche et des beignets pour les ouvriers."),
    ("Qui coupe le ruban le jour de l'inauguration ?", "Le maire.")])
_s("CM1", "EP2", [
    "Plusieurs élèves prennent la parole. Judith est fière d'avoir appris une poésie par cœur et de l'avoir récitée devant le jury. Mathias a enfin compris la multiplication et aide maintenant ses camarades. Quant à Fadila, elle reconnaît qu'elle doit moins bavarder et écouter davantage.",
    "Pour terminer, la maîtresse distribue à chacun un petit carnet où figurent ses progrès et ses objectifs pour les grandes vacances. Elle les encourage à lire un peu chaque jour. Les enfants quittent la classe un peu tristes, mais impatients de retrouver leurs camarades en CM2."],
   [("De quoi Judith est-elle fière ?", "D'avoir appris une poésie par cœur et de l'avoir récitée devant le jury."),
    ("Que reconnaît Fadila ?", "Qu'elle doit moins bavarder et écouter davantage.")])
_s("CM1", "R1", [
    "Un mercredi, Mariama vient avec son petit frère Samuel, âgé de huit mois. L'infirmière le pose sur la balance, note son poids sur la courbe de croissance et le trouve en bonne santé. Elle conseille à Mariama de continuer l'allaitement et d'ajouter des légumes écrasés à ses repas.",
    "Pendant que les bébés dorment, les femmes préparent ensemble la bouillie sous les arbres de la cour. Chacune goûte, puis note la recette dans son cahier. En rentrant, Mariama promet de refaire la bouillie à la maison pour toute la famille."],
   [("Quel conseil l'infirmière donne-t-elle à Mariama ?", "Continuer l'allaitement et ajouter des légumes écrasés aux repas."),
    ("Que font les femmes de la recette de la bouillie ?", "Elles la notent dans leur cahier.")])
_s("CM1", "R2", [
    "Sur le lac, Codjo, douze ans, aide son père à relever les filets. Il apprend à repérer les bancs de poissons, à manier la perche pour avancer sans bruit et à trier les prises : les tilapias d'un côté, les crevettes de l'autre. Le soleil monte et la chaleur devient forte.",
    "Vers midi, la pirogue rejoint le village flottant. Sur le ponton, les acheteurs se pressent et discutent les prix. Codjo remet fièrement la caisse à sa mère, qui la pèse. L'enfant se promet d'obéir aux règles de la commune pour que le lac reste riche en poissons."],
   [("Que fait Codjo pour aider son père ?", "Il relève les filets, repère les bancs de poissons et trie les prises."),
    ("Que se promet Codjo à la fin du texte ?", "D'obéir aux règles de la commune pour que le lac reste riche en poissons.")])
_s("CM1", "R3", [
    "Au cours de rattrapage, l'étudiant qui accompagne Brice utilise des jeux de cartes pour apprendre les tables de multiplication. Brice se trompe parfois, mais il recommence sans se décourager. Peu à peu, il lit plus vite et résout seul ses problèmes.",
    "Le dimanche, il aide son père à arroser les planches de légumes. Ensemble, ils calculent la surface du jardin et le nombre de plants nécessaires. Brice découvre que les mathématiques servent aussi aux agriculteurs et se sent plus sûr de lui pour la rentrée."],
   [("Comment l'étudiant fait-il apprendre les tables de multiplication ?", "Avec des jeux de cartes."),
    ("Que calculent Brice et son père dans le jardin ?", "La surface du jardin et le nombre de plants nécessaires.")])

# =========================================================================================================== CM2
_s("CM2", "C1", [
    "Le jour de l'inauguration, le préfet remet symboliquement les clés de la pompe au comité de gestion. Une femme est chargée de tenir le cahier de recettes et un jeune technicien de vérifier l'état de la pompe chaque semaine. Les habitants apprennent aussi à nettoyer les abords du forage pour que l'eau reste pure.",
    "Quelques mois plus tard, le village a changé. Les puits à ciel ouvert sont comblés, les cas de diarrhée sont devenus rares et les femmes, qui gagnent du temps, ont pu lancer un petit jardin maraîcher. Les habitants des villages voisins viennent s'inspirer de cet exemple."],
   [("Que fait le comité de gestion pour entretenir le forage ?", "Une femme tient le cahier de recettes et un technicien vérifie la pompe chaque semaine."),
    ("Que font les femmes du temps gagné ?", "Elles ont lancé un petit jardin maraîcher.")])
_s("CM2", "C2", [
    "La veille, les élèves avaient fabriqué des affiches avec du carton récupéré : « Non aux sachets plastiques ! », « Ma ville propre, ma fierté ». Certains avaient composé un slogan chanté que les commerçants reprenaient en riant. Une marchande de légumes a même décidé d'emballer ses tomates dans des feuilles de bananier.",
    "À la fin de la matinée, les élèves ont ramassé plusieurs sacs de déchets autour des étals. Leur maître leur a expliqué qu'un geste isolé ne suffit pas, mais que la répétition des gestes de chacun peut changer la vie d'un quartier. De retour en classe, ils ont rédigé le compte rendu de leur action."],
   [("Comment la marchande de légumes a-t-elle réagi ?", "Elle a décidé d'emballer ses tomates dans des feuilles de bananier."),
    ("Que font les élèves de retour en classe ?", "Ils rédigent le compte rendu de leur action.")])
_s("CM2", "C3", [
    "Son chemin n'a pourtant pas été facile. À l'école, certains camarades se moquaient d'elle parce qu'elle sentait la fumée du feu de bois, mais Rachida gardait les yeux sur ses cahiers. Sa maîtresse, qui admirait son courage, lui prêtait des livres et l'encourageait à poser ses questions.",
    "Aujourd'hui, chaque jeudi, le docteur Rachida reçoit gratuitement les mamans du village. Aux écolières qui l'entourent, elle répète que l'instruction ouvre toutes les portes et qu'il ne faut jamais renoncer à ses rêves."],
   [("Pourquoi certains camarades se moquaient-ils de Rachida ?", "Parce qu'elle sentait la fumée du feu de bois."),
    ("Que répète-t-elle aux écolières ?", "Que l'instruction ouvre toutes les portes et qu'il ne faut jamais renoncer à ses rêves.")])
_s("CM2", "C4", [
    "Adjoua avait choisi avec soin le contenu du colis : un pagne tissé, des gâteaux de maïs et une lettre où elle donnait des nouvelles de la famille. Pour éviter les dégâts, elle avait emballé les gâteaux dans du papier épais, puis enveloppé le tout dans un grand sac solide. L'employé lui a remis un reçu portant un numéro de suivi.",
    "Grâce à ce numéro, Adjoua a pu suivre la progression du colis sur le téléphone de sa mère. Elle a vu qu'il était arrivé à Cotonou, puis à Parakou. Quand son frère lui a téléphoné pour la remercier, elle a compris combien un simple colis peut rapprocher des personnes éloignées."],
   [("Qu'y avait-il dans le colis ?", "Un pagne tissé, des gâteaux de maïs et une lettre."),
    ("À quoi sert le numéro de suivi ?", "À suivre la progression du colis.")])
_s("CM2", "C5", [
    "La présidente de la coopérative, madame Koukpaki, tient un registre où chaque kilo de farine vendu est noté avec soin. Une commerçante de Cotonou vient chaque semaine acheter la production et la revend aux boulangeries. Les femmes ont aussi appris à emballer la farine dans des sachets propres portant leur nom.",
    "Grâce aux bénéfices, plusieurs membres ont pu payer la scolarité de leurs enfants et réparer leur toit. Mais le plus grand changement est sans doute celui-ci : ces femmes osent désormais prendre la parole en public et défendre leurs idées. Elles rêvent à présent d'ouvrir une boutique au centre de la commune."],
   [("Que note la présidente dans son registre ?", "Chaque kilo de farine vendu."),
    ("Quel est, selon le texte, le plus grand changement pour ces femmes ?", "Elles osent prendre la parole en public et défendre leurs idées.")])
_s("CM2", "C6", [
    "Avant la cérémonie, chaque élève avait écrit un petit mot à la maîtresse, madame Zannou. Elle les a lus à voix haute, parfois avec un sourire, parfois la gorge serrée. Un garçon a rappelé le jour où elle l'avait consolé après un échec. Les parents, assis sous le préau, applaudissaient à chaque lecture.",
    "Ensuite, les élèves ont partagé un goûter préparé par les mamans : des beignets, du jus de bissap et des fruits. Dans la cour, on prenait des photos et on échangeait des adresses. Avant de partir, la directrice a rappelé qu'on ne quitte jamais tout à fait son école : on en garde les souvenirs et les amitiés."],
   [("Que fait la maîtresse des petits mots écrits par les élèves ?", "Elle les lit à voix haute."),
    ("Que rappelle la directrice avant le départ ?", "Qu'on ne quitte jamais tout à fait son école : on en garde les souvenirs et les amitiés.")])
_s("CM2", "D0", [
    "Monsieur Agbo montre ensuite comment organiser une semaine de révision. Le lundi, on relit la leçon de grammaire ; le mardi, on résout deux problèmes ; le mercredi, on s'entraîne à rédiger un petit texte. Il conseille de dormir suffisamment, de manger équilibré et de ne pas attendre la veille de l'examen pour réviser.",
    "Après la réunion, Fatou, qui était inquiète, s'approche du maître. Il la rassure : « Personne ne réussit seul. Travaillez en groupe, aidez-vous et venez me voir dès que vous rencontrez une difficulté. » La jeune fille repart plus sereine et décide de former un groupe de travail avec trois camarades."],
   [("Que fait-on le mardi dans le programme de révision ?", "On résout deux problèmes."),
    ("Que décide Fatou après la réunion ?", "Former un groupe de travail avec trois camarades.")])
_s("CM2", "M1", [
    "Mathieu quitte la mairie un peu inquiet, mais il se souvient des conseils du médecin. Il apprend que l'hépatite B se transmet par le sang ou par des objets souillés, et non par une poignée de main ou le partage d'un repas. Il décide donc de ne plus utiliser de rasoir ou de brosse à dents qui ne lui appartiennent pas.",
    "Le dimanche suivant, il explique la situation à sa famille. Ses frères et sœurs se rendent au centre de santé pour se faire vacciner gratuitement. Mathieu consulte régulièrement son médecin et suit son traitement. Il comprend que se faire dépister tôt est utile et il encourage ses amis à en faire autant."],
   [("Comment l'hépatite B se transmet-elle ?", "Par le sang ou par des objets souillés."),
    ("Que font les frères et sœurs de Mathieu ?", "Ils vont se faire vacciner gratuitement au centre de santé.")])
_s("CM2", "M2", [
    "Un matin, Gilles, un guide de vingt-cinq ans, emmène un groupe de visiteurs sur un sentier ombragé. Il leur montre les empreintes d'un singe, les fruits dont les animaux se nourrissent et de grands arbres qui ont plus de deux cents ans. Il leur demande de marcher en silence et de ne rien laisser derrière eux.",
    "À la fin de la visite, les touristes achètent du miel et des objets en bois fabriqués par les villageois. Grâce à ces revenus, l'école du village possède maintenant une bibliothèque. Gilles explique que protéger la forêt, c'est aussi protéger l'avenir des enfants de la région."],
   [("Que demande le guide aux visiteurs ?", "De marcher en silence et de ne rien laisser derrière eux."),
    ("Que permet l'argent dépensé par les touristes ?", "Il permet notamment à l'école du village d'avoir une bibliothèque.")])
_s("CM2", "M3", [
    "Au cybercafé, le gérant l'a aidée à créer un compte et à envoyer les pièces demandées : la photocopie de sa carte d'identité et les renseignements sur la naissance de l'enfant. Mme Houngbo a payé les frais par téléphone, sans se déplacer. Elle a reçu un numéro de suivi pour vérifier où en était son dossier.",
    "Quelques jours plus tard, à la mairie, l'agent a simplement lu le message de confirmation et lui a remis l'acte de naissance en dix minutes. Mme Houngbo a ensuite expliqué la démarche à ses voisines, car beaucoup de familles hésitent encore à utiliser ces services. Elle leur a aussi rappelé de ne jamais communiquer leur mot de passe."],
   [("Comment Mme Houngbo a-t-elle payé les frais ?", "Par téléphone, sans se déplacer."),
    ("Quel conseil de prudence donne-t-elle à ses voisines ?", "Ne jamais communiquer son mot de passe.")])
_s("CM2", "M4", [
    "Les voisins, qui voyaient chaque matin Bénédicte porter son lourd bidon, avaient fini par s'inquiéter. L'un d'eux a téléphoné à une association de protection de l'enfance. Une assistante sociale est venue rencontrer la commerçante et lui a expliqué que la loi interdit d'employer un enfant de cet âge et le prive du droit à l'éducation.",
    "Aujourd'hui, Bénédicte vit avec ses parents. Chaque matin, elle porte un cartable au lieu d'un bidon. Elle rattrape son retard avec l'aide d'un maître bénévole et rêve de devenir infirmière. Elle répète à ses camarades que tous les enfants ont les mêmes droits et que personne n'a le droit de les leur retirer."],
   [("Que fait l'un des voisins de Bénédicte ?", "Il téléphone à une association de protection de l'enfance."),
    ("Que rêve de devenir Bénédicte ?", "Infirmière.")])
_s("CM2", "M5", [
    "Au cours de la visite, le guide s'arrête devant l'Arbre de l'Oubli. Selon la tradition, les captifs devaient en faire le tour pour oublier leur pays, leur nom et leur famille. Un peu plus loin, les visiteurs découvrent le monument de la Porte du Non-Retour, une grande arche décorée de bas-reliefs.",
    "Les élèves d'une école voisine viennent chaque année y déposer des fleurs. Leur maître leur explique que se souvenir de cette histoire permet de mieux défendre la liberté et la dignité de chacun. Au retour, les enfants rédigent un petit texte pour dire ce qu'ils ont ressenti face à l'océan."],
   [("Que devaient faire les captifs autour de l'Arbre de l'Oubli ?", "En faire le tour pour oublier leur pays, leur nom et leur famille."),
    ("Pourquoi les élèves viennent-ils chaque année à la Porte du Non-Retour ?", "Pour déposer des fleurs et se souvenir de cette histoire.")])
_s("CM2", "M6", [
    "Pour mieux comprendre le fonctionnement des institutions, les élèves de CM2 d'une école de Porto-Novo ont visité le palais où siège le Parlement. Une guide leur a expliqué que, dans une démocratie, les pouvoirs sont séparés : le président gouverne, les parlementaires votent les lois et les juges les font respecter.",
    "De retour en classe, le maître a demandé à chaque groupe de rédiger trois questions à poser à un sénateur ou à un député. Les enfants ont écrit, par exemple : « Comment devient-on parlementaire ? » et « Comment les citoyens peuvent-ils se faire entendre ? ». Ils ont compris que les institutions existent pour servir les citoyens."],
   [("Comment les pouvoirs sont-ils répartis dans une démocratie, selon la guide ?", "Le président gouverne, les parlementaires votent les lois et les juges les font respecter."),
    ("Que demande le maître à chaque groupe ?", "Rédiger trois questions à poser à un sénateur ou à un député.")])
_s("CM2", "R1", [
    "Pour Adjovi, couturière, l'arrivée de l'électricité a tout changé. Elle a acheté une machine à coudre électrique, qui lui permet de terminer deux fois plus de vêtements. Elle accueille aussi deux apprenties, ce qui crée de nouveaux emplois dans le village. Mais, en fin de mois, la facture la préoccupe.",
    "Lors d'une séance d'information, un technicien explique comment réduire la consommation : éteindre les lampes inutiles, débrancher les appareils qui ne servent pas et utiliser des ampoules économes. Adjovi applique ces conseils et constate que sa facture baisse nettement. Elle les répète à ses voisines pour que tout le village profite de l'électricité sans se ruiner."],
   [("Qu'a acheté Adjovi grâce à l'électricité ?", "Une machine à coudre électrique."),
    ("Quels conseils le technicien donne-t-il pour réduire la consommation ?", "Éteindre les lampes inutiles, débrancher les appareils inutilisés et utiliser des ampoules économes.")])
_s("CM2", "R2", [
    "Au début, certaines familles hésitaient. Il fallait prévoir trois seaux : un pour le plastique, un pour les restes de cuisine et un pour les autres déchets. Les jeunes ont alors organisé des démonstrations devant les maisons et distribué des affiches illustrées. Peu à peu, les habitants ont compris que trier n'était pas plus difficile que balayer.",
    "Aujourd'hui, les restes de cuisine servent de compost pour les jardins et les bouteilles collectées financent des poubelles et des gants pour les ramasseurs. Le quartier est plus propre, l'eau de pluie s'écoule mieux et les moustiques sont moins nombreux. D'autres quartiers de la commune veulent maintenant imiter Missessin."],
   [("Combien de seaux chaque famille doit-elle prévoir ?", "Trois : un pour le plastique, un pour les restes de cuisine et un pour les autres déchets."),
    ("À quoi servent les restes de cuisine ?", "À faire du compost pour les jardins.")])
_s("CM2", "R3", [
    "Imagine ta première journée au collège. La sonnerie retentit, tu changes de salle et tu découvres un professeur de mathématiques, puis un professeur d'anglais. Chaque enseignant a ses habitudes et ses exigences. Il faut donc un cahier par matière, un emploi du temps bien rangé et un cartable préparé la veille.",
    "N'aie pas peur : tout le monde se sent un peu perdu au début. Cherche un camarade avec qui réviser, demande de l'aide à tes aînés et parle à un adulte quand quelque chose t'inquiète. Chaque jour, fais un petit effort : à la fin de l'année, tu seras surpris des progrès que tu auras faits."],
   [("De quoi a-t-on besoin au collège pour bien s'organiser ?", "D'un cahier par matière, d'un emploi du temps bien rangé et d'un cartable préparé la veille."),
    ("Quels conseils le texte donne-t-il pour ne pas se sentir perdu ?", "Réviser avec un camarade, demander de l'aide aux aînés et à un adulte, faire un petit effort chaque jour.")])

# =========================================================================================================== CE2 (un paragraphe ajouté)
_s("CE2", "D0", [
    "Ensuite, la maîtresse passe dans les rangs pour vérifier. Elle félicite Binta, dont le cartable est bien rangé, et aide Yves à retrouver sa règle. Elle explique qu'un cartable en désordre fait perdre du temps et abîme les affaires. Chaque vendredi, les élèves rangeront de nouveau leur cartable avant de rentrer à la maison."],
   [("Pourquoi un cartable en désordre est-il un problème, selon la maîtresse ?", "Il fait perdre du temps et abîme les affaires."),
    ("Quand les élèves rangeront-ils de nouveau leur cartable ?", "Chaque vendredi, avant de rentrer à la maison.")])
_s("CE2", "EP1", [
    "Le jour de l'inauguration, le chef du village a rempli le premier seau devant tout le monde et les enfants ont applaudi. Maintenant, on ne jette plus rien dans le puits et on le couvre chaque soir pour garder l'eau propre. Les femmes gagnent du temps et en profitent pour cultiver un petit jardin."],
   [("Pourquoi couvre-t-on le puits chaque soir ?", "Pour garder l'eau propre."),
    ("Que font les femmes du temps gagné ?", "Elles cultivent un petit jardin.")])
_s("CE2", "EP2", [
    "À la réunion, Madame Dossou lit les résultats de la classe. Ali, qui a beaucoup progressé en lecture, reçoit des félicitations. Binta devra travailler ses tables de multiplication pendant les vacances. La maîtresse conseille aux parents de lui faire lire un petit texte chaque jour. Tous les élèves repartent avec leur bulletin et le sourire."],
   [("Pourquoi Ali reçoit-il des félicitations ?", "Parce qu'il a beaucoup progressé en lecture."),
    ("Que doit travailler Binta pendant les vacances ?", "Ses tables de multiplication.")])
_s("CE2", "FA", [
    "Aujourd'hui encore, des charpentiers du lac Nokoué fabriquent des pirogues pour les pêcheurs. Ils choisissent un bon tronc, le creusent avec soin et le font sécher au soleil. Il leur faut parfois plus d'un mois de travail. Une belle pirogue peut durer vingt ans si l'on l'entretient bien."],
   [("Combien de temps faut-il parfois pour fabriquer une pirogue ?", "Plus d'un mois."),
    ("Combien de temps une belle pirogue bien entretenue peut-elle durer ?", "Vingt ans.")])
_s("CE2", "M1", [
    "Les élèves se sont mis en rang devant la table de l'infirmier. Il a mesuré Koffi, qui est le plus grand de la classe, et a regardé les dents de Fatou. Il a distribué des comprimés contre les vers à tous les enfants. Avant de partir, il a félicité le groupe pour sa bonne tenue."],
   [("Qui est le plus grand de la classe ?", "Koffi."),
    ("Que distribue l'infirmier à tous les enfants ?", "Des comprimés contre les vers.")])
_s("CE2", "M2", [
    "Dès le lendemain, les élèves ont décidé de protéger leur manguier. Ils ont ramassé les feuilles mortes, arrosé le pied de l'arbre et accroché une pancarte : « Cet arbre nous protège, protégeons-le ! » Au mois de mai, le manguier donnera des fruits que le directeur partagera entre toutes les classes."],
   [("Que font les élèves pour protéger le manguier ?", "Ils ramassent les feuilles mortes, arrosent le pied de l'arbre et accrochent une pancarte."),
    ("Que fera le directeur des fruits au mois de mai ?", "Il les partagera entre toutes les classes.")])
_s("CE2", "M3", [
    "Dimanche dernier, tonton m'a montré par le téléphone la photo de son nouveau magasin de pagnes. J'ai pu voir toutes les couleurs et dire quel tissu je préférais. Ensuite, il m'a demandé des nouvelles de l'école. J'étais fier de lui parler de mes bonnes notes. L'appel a duré un quart d'heure et j'aurais voulu qu'il dure plus longtemps."],
   [("Que vend tonton Rachad dans son magasin ?", "Des pagnes."),
    ("Combien de temps l'appel a-t-il duré ?", "Un quart d'heure.")])
_s("CE2", "M4", [
    "Le soir, Aïcha raconte à sa mère ce que le maître a dit. Sa mère sourit : elle regrette de ne pas avoir pu étudier quand elle était petite. Le week-end, Aïcha vendra quelques légumes au marché, mais le reste du temps elle fera ses devoirs. Plus tard, elle veut devenir institutrice pour aider d'autres filles à aller à l'école."],
   [("Que regrette la mère d'Aïcha ?", "De ne pas avoir pu étudier quand elle était petite."),
    ("Que veut devenir Aïcha plus tard ?", "Institutrice.")])
_s("CE2", "M5", [
    "Dans une grande salle, nous avons vu le trône du roi Guézo, qui date de plus de cent cinquante ans. Le guide nous a expliqué que chaque tenture raconte une victoire ou une légende. Nous avons ensuite dessiné quelques symboles : le lion, le requin et le buffle. Au retour, la maîtresse nous a demandé d'écrire ce que nous avons préféré."],
   [("Quels symboles les élèves ont-ils dessinés ?", "Le lion, le requin et le buffle."),
    ("Que demande la maîtresse au retour ?", "D'écrire ce que chacun a préféré.")])
_s("CE2", "M6", [
    "À la mairie, papa a attendu son tour dans une grande salle. L'agent lui a demandé le nom de maman, la date et l'heure de la naissance. Il a choisi avec papa le prénom de ma petite sœur : Gisèle. En sortant, papa m'a expliqué qu'un enfant sans acte de naissance ne peut pas s'inscrire à l'école."],
   [("Qu'a demandé l'agent à papa ?", "Le nom de maman, la date et l'heure de la naissance."),
    ("Pourquoi l'acte de naissance est-il important ?", "Sans lui, un enfant ne peut pas s'inscrire à l'école.")])
_s("CE2", "R1", [
    "Ce matin-là, Adjoa accompagne sa grand-mère au marché. Elles achètent des tomates, du piment et du poisson fumé. Adjoa porte le panier et reste près de sa grand-mère pour ne pas se perdre. Avant de partir, la vendeuse leur offre deux oranges en cadeau."],
   [("Qu'achètent Adjoa et sa grand-mère ?", "Des tomates, du piment et du poisson fumé."),
    ("Pourquoi Adjoa reste-t-elle près de sa grand-mère ?", "Pour ne pas se perdre.")])
_s("CE2", "R2", [
    "À l'école de Zogbodomey, les élèves ont répété le défilé pendant une semaine. Les plus grands portent le drapeau, les plus petits tiennent des fleurs. Le directeur explique que le premier août est un jour de fierté pour tous les Béninois. Après la cérémonie, on partage un goûter dans la cour."],
   [("Qui porte le drapeau ?", "Les plus grands."),
    ("Que fait-on après la cérémonie ?", "On partage un goûter dans la cour.")])
_s("CE2", "R3", [
    "Le soir, Awa raconte à ses parents ce qu'elle a appris. Sa tante lui a promis de lui apprendre à coudre un petit sac pour la rentrée. Awa a déjà terminé trois contes à la bibliothèque et en a recopié un dans son cahier. À la fin des vacances, elle se sent prête à retourner en classe."],
   [("Que lui a promis sa tante ?", "De lui apprendre à coudre un petit sac pour la rentrée."),
    ("Combien de contes Awa a-t-elle terminés ?", "Trois.")])
_s("CE2", "T1", [
    "Le troisième jour, la pluie a enfin cessé. Les familles sont restées sur la colline jusqu'à ce que l'eau baisse. Le chef du village a distribué du riz et des couvertures donnés par la commune. Plus tard, les habitants ont nettoyé les maisons et semé de nouveau dans les champs. Depuis, ils surveillent le niveau du fleuve à chaque saison des pluies."],
   [("Que distribue le chef du village ?", "Du riz et des couvertures."),
    ("Que font les habitants depuis cette inondation ?", "Ils surveillent le niveau du fleuve à chaque saison des pluies.")])
_s("CE2", "T2", [
    "Le soir, les parents ont grondé les trois garçons, mais ils ont surtout remercié le pêcheur. Rachidi a passé la nuit au centre de santé, où l'infirmier a vérifié qu'il respirait bien. Les garçons ont promis de ne plus jamais se baigner sans la permission d'un adulte. Tanko a retrouvé tous les moutons le lendemain."],
   [("Où Rachidi passe-t-il la nuit ?", "Au centre de santé."),
    ("Que promettent les garçons ?", "De ne plus se baigner sans la permission d'un adulte.")])
_s("CE2", "T3", [
    "Depuis ce jour, Baba Sèhou a construit une clôture autour de son jardin et Mama Kouléra attache sa chèvre chaque matin. Les deux voisins s'invitent souvent à partager un repas. Les gens du quartier disent que cette querelle leur a appris à se parler avant de se fâcher."],
   [("Qu'a construit Baba Sèhou ?", "Une clôture autour de son jardin."),
    ("Que disent les gens du quartier ?", "Que cette querelle leur a appris à se parler avant de se fâcher.")])

# ---------------- CE1 : un paragraphe court + une question ----------------
_s("CE1", "D0", ["À la récréation, Akim joue aux billes avec ses amis. Quand la cloche sonne, tout le monde se range sans bruit."],
   [("Que font les élèves quand la cloche sonne ?", "Ils se rangent sans bruit.")])
_s("CE1", "EP1", ["Le vendredi, les parents viennent aider. Ils repeignent les bancs et plantent de petits arbres dans la cour."],
   [("Qui vient aider le vendredi ?", "Les parents.")])
_s("CE1", "EP2", ["Sa mère est fière de lui. Elle prépare un bon repas pour fêter la réussite de Kofi."],
   [("Pourquoi sa mère prépare-t-elle un bon repas ?", "Pour fêter la réussite de Kofi.")])
_s("CE1", "FA", ["Un jour, un voisin dit à l'oncle que Bio doit aller à l'école. L'oncle réfléchit longtemps, puis il accepte."],
   [("Que dit le voisin à l'oncle ?", "Que Bio doit aller à l'école.")])
_s("CE1", "M1", ["Le soir, il range son cahier dans son cartable. Il veut le garder propre toute l'année."],
   [("Pourquoi Akim range-t-il son cahier ?", "Pour le garder propre toute l'année.")])
_s("CE1", "M2", ["Le matin, les enfants plient la moustiquaire. Ils sont en bonne santé et ne manquent pas l'école."],
   [("Que font les enfants le matin ?", "Ils plient la moustiquaire.")])
_s("CE1", "M3", ["Son père est fier d'elle. Il lui a acheté un cartable neuf et deux beaux cahiers."],
   [("Qu'a acheté le père de Fati ?", "Un cartable neuf et deux cahiers.")])
_s("CE1", "M4", ["Le maître félicite la classe. Les élèves promettent de ne plus jeter de papiers par terre."],
   [("Que promettent les élèves ?", "De ne plus jeter de papiers par terre.")])
_s("CE1", "M5", ["Le soir, tout le village danse autour du feu. Mon grand-père remercie les ancêtres pour la bonne récolte."],
   [("Qui remercie les ancêtres ?", "Mon grand-père.")])
_s("CE1", "M6", ["Les hommes vont creuser le puits dès demain. Les enfants auront bientôt de l'eau propre près du village."],
   [("Qui creusera le puits ?", "Les hommes du village.")])
_s("CE1", "R1", ["Vendredi, Maman va chercher l'habit. Il est si beau qu'Ama le montre à toutes ses amies."],
   [("Quel jour Maman va-t-elle chercher l'habit ?", "Vendredi.")])
_s("CE1", "R2", ["Le lendemain, Monsieur Soglo remercie ses voisins. Il leur offre des mangues de son jardin."],
   [("Qu'offre Monsieur Soglo à ses voisins ?", "Des mangues de son jardin.")])
_s("CE1", "R3", ["Le dimanche, il joue au ballon avec ses amis. À la rentrée, il racontera ses vacances à la classe."],
   [("Que fera Tobi à la rentrée ?", "Il racontera ses vacances à la classe.")])
_s("CE1", "T1", ["Le soir, maman me sourit et me dit qu'elle est fière de moi. Demain, j'apprendrai à cuisiner le riz avec elle."],
   [("Que fera la narratrice demain ?", "Elle apprendra à cuisiner le riz avec sa maman.")])
_s("CE1", "T2", ["Codjo rentre à la maison. Son cousin le soigne et lui dit de toujours rouler doucement près de la route."],
   [("Que conseille le cousin à Codjo ?", "De toujours rouler doucement près de la route.")])
_s("CE1", "T3", ["Tout le monde est invité. Il y aura des jeux, des chants et un goûter pour tous les enfants du village."],
   [("Qu'y aura-t-il à la kermesse ?", "Des jeux, des chants et un goûter.")])
