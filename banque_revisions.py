# -*- coding: utf-8 -*-
"""v2.9.19 — Séries supplémentaires de la banque d'épreuves : évaluation diagnostique de rentrée (D0), révisions générales
(R1 à R3), examens de passage blancs (EP1, EP2 du CI au CM1) et examens blancs du CEP n° 4 à 6 (CM2).
Chaque épreuve = compréhension de l'écrit (texte + items), expression écrite (tâche + grille), dictée ; les autres disciplines
(mathématique, EST, ES, EA, EPS) sont produites par le générateur d'après la progression de la planification annuelle.
Textes originaux, à valider par le conseiller pédagogique."""

DONNEES = []


def R(cours, per, titre, ctx, texte, blocs, expr, dic):
    DONNEES.append((cours, per, titre, ctx, texte, blocs, expr, dic))


# ============================================================ CI
R("CI", "D0", "Le cartable de Fifa", "Au début de l'année, on prépare son cartable.", "Fifa a un cartable bleu. Dans le cartable, il y a un cahier et un stylo.",
  [[("Quelle est la couleur du cartable ?", "bleu"), ("Qu'y a-t-il dans le cartable ?", "un cahier et un stylo")],
   [("Entoure le mot « cahier » dans la phrase.", "Le mot cahier est entouré."), ("Combien de phrases y a-t-il dans le texte ?", "2 phrases")],
   [("Et toi, qu'y a-t-il dans ton cartable ?", "RP : un ou deux objets scolaires nommés correctement.")]],
  ("copie", "Le maître veut voir comment les élèves écrivent à la rentrée.", "Tu es invité à écrire proprement pour montrer ce que tu sais faire.",
   ["Trace une ligne de boucles puis une ligne de ponts.", "Recopie deux fois le mot « école ».", "Recopie la phrase : « Fifa a un cahier. »", "Écris ton prénom en bas de la page."]),
  ("Mon cahier", "le cahier / le stylo / la règle / mon ami", []))
R("CI", "R1", "Le marché du samedi", "Le samedi, la famille va au marché.", "Maman va au marché. Elle achète du riz et des tomates. Papa porte le panier.",
  [[("Où va maman ?", "au marché"), ("Qui porte le panier ?", "papa")],
   [("Entoure le mot « riz ».", "Le mot riz est entouré."), ("Écris le mot « tomates » au singulier : une …", "une tomate")],
   [("Qu'achètes-tu au marché avec ta maman ?", "RP : un aliment cité correctement.")]],
  ("phrases", "Tu as vu ta maman au marché.", "Tu es invité à écrire des phrases sur le marché.", ["Écris le nom d'un aliment vendu au marché.", "Écris une phrase avec « maman ».", "Recopie : « Papa porte le panier. »"]),
  ("Au marché", "le riz / la tomate / le panier / maman achète", []))
R("CI", "R2", "La pluie", "Pendant la saison des pluies, les enfants se protègent.", "Il pleut fort. Tobi met son imperméable. Il prend son parapluie rouge.",
  [[("Quel temps fait-il ?", "il pleut"), ("De quelle couleur est le parapluie ?", "rouge")],
   [("Combien de mots compte « Il pleut fort » ?", "3 mots"), ("Écris « imperméable » en syllabes : im-per-…", "im-per-mé-a-ble")],
   [("Que mets-tu quand il pleut ?", "RP : un vêtement ou objet de pluie cité.")]],
  ("copie", "Le maître veut afficher les plus beaux cahiers.", "Tu es invité à écrire avec soin.", ["Trace une ligne de vagues.", "Recopie : « Il pleut fort. »", "Recopie deux fois « pluie ».", "Écris ton prénom."]),
  ("Il pleut", "la pluie / le parapluie / il pleut / Tobi", []))
R("CI", "R3", "Les vacances", "Bientôt, c'est la fin de l'année.", "L'année est finie. Ali va chez sa grand-mère. Il joue avec ses cousins.",
  [[("Chez qui Ali va-t-il ?", "chez sa grand-mère"), ("Avec qui joue-t-il ?", "avec ses cousins")],
   [("Entoure « joue » dans la dernière phrase.", "Le mot joue est entouré."), ("Combien de phrases y a-t-il ?", "3 phrases")],
   [("Que fais-tu pendant les vacances ?", "RP : une activité simple citée.")]],
  ("phrases", "Les vacances arrivent.", "Tu es invité à écrire sur tes vacances.", ["Écris le prénom d'un ami.", "Écris une phrase avec « vacances ».", "Recopie : « Ali joue avec ses cousins. »"]),
  ("Les vacances", "les vacances / la grand-mère / jouer / mes cousins", []))
R("CI", "EP1", "Le puits du village", "Au village, on puise l'eau au puits.", "Le puits est près de l'arbre. Ama puise de l'eau. Elle remplit son seau.",
  [[("Où est le puits ?", "près de l'arbre"), ("Que remplit Ama ?", "son seau")],
   [("Entoure « Ama » dans la phrase 2.", "Le mot Ama est entouré."), ("Écris « seau » avec les lettres dans l'ordre : u – s – e – a", "seau")],
   [("À quoi sert l'eau ?", "RP : boire, se laver, cuisiner…")]],
  ("phrases", "Tu aides ta maman à chercher l'eau.", "Tu es invité à écrire des phrases sur l'eau.", ["Écris le nom d'un objet pour porter l'eau.", "Écris une phrase avec « eau ».", "Recopie : « Ama remplit son seau. »"]),
  ("L'eau", "le puits / le seau / l'eau / elle puise", []))
R("CI", "EP2", "Passage au CP", "À la fin de l'année, tu passes au CP.", "Je suis grand. Je sais lire et écrire. Je passe au CP avec mes amis.",
  [[("Que sait faire l'enfant ?", "lire et écrire"), ("Dans quelle classe passe-t-il ?", "au CP")],
   [("Combien y a-t-il de phrases ?", "3 phrases"), ("Entoure le mot « amis ».", "Le mot amis est entouré.")],
   [("Que veux-tu apprendre au CP ?", "RP : une idée simple.")]],
  ("lettre", "Ton maître te demande de dire au revoir à ton ami.", "Tu es invité à écrire un petit mot à un ami.", ["Écris : « Cher ami, »", "Écris une phrase pour dire que tu passes au CP.", "Écris ton prénom à la fin."]),
  ("Je passe au CP", "je sais lire / je sais écrire / le CP / mes amis", []))
# ============================================================ CP
R("CP", "D0", "La rentrée", "C'est le jour de la rentrée des classes.", "Ce matin, Lola met son uniforme neuf. Elle prend son sac et court à l'école. Elle retrouve ses amis dans la cour.",
  [[("Que met Lola ce matin ?", "son uniforme neuf"), ("Où retrouve-t-elle ses amis ?", "dans la cour")],
   [("Découpe en syllabes : uniforme.", "u-ni-for-me"), ("Écris « ami » au pluriel : des …", "des amis")],
   [("Pourquoi Lola court-elle à l'école ?", "RP : elle est contente, elle ne veut pas être en retard.")]],
  ("phrases", "C'est la rentrée.", "Tu es invité à écrire des phrases sur ta rentrée.", ["Écris ton prénom et ta classe.", "Écris une phrase sur ton école.", "Écris le nom d'un ami."]),
  ("La rentrée", "Lola met son uniforme. Elle court à l'école. Elle retrouve ses amis dans la cour.", []))
R("CP", "R1", "Le marché de Pobè", "Le marché est très animé le samedi.", "Le samedi, Kofi accompagne sa maman au marché. Il porte un panier plein de mangues. Une vendeuse lui offre une banane.",
  [[("Qui accompagne Kofi ?", "sa maman"), ("Que contient le panier ?", "des mangues")],
   [("Écris « mangue » au pluriel : des …", "des mangues"), ("Trouve un mot qui rime avec « panier ».", "RP : cahier, papier…")],
   [("Pourquoi faut-il remercier la vendeuse ?", "RP : elle est gentille / politesse.")]],
  ("lettre", "Ta cousine veut savoir ce que tu fais le samedi.", "Tu es invité à lui écrire un petit mot.", ["Écris « Chère cousine, ».", "Écris deux phrases sur ton samedi.", "Signe ton mot."]),
  ("Le samedi", "Kofi va au marché avec maman. Il porte un panier de mangues.", []))
R("CP", "R2", "La harmattan", "En décembre, le vent est sec et frais.", "En décembre, le vent du nord souffle. Il fait froid le matin. Les enfants mettent un gilet et boivent du lait chaud.",
  [[("Quel vent souffle en décembre ?", "le vent du nord"), ("Que mettent les enfants ?", "un gilet")],
   [("Découpe en syllabes : décembre.", "dé-cem-bre"), ("Écris « enfant » au pluriel : des …", "des enfants")],
   [("Que fais-tu quand il fait froid ?", "RP : je mets un vêtement chaud.")]],
  ("description", "Il fait froid ce matin.", "Tu es invité à écrire sur le temps qu'il fait.", ["Dis quel temps il fait.", "Dis ce que tu mets.", "Écris deux phrases."]),
  ("Il fait froid", "Le matin, il fait froid. Je mets un gilet.", []))
R("CP", "R3", "Les grandes vacances", "L'école ferme ses portes pour les vacances.", "Les classes sont finies. Tobi va au village chez son oncle. Il aide à nourrir les poules et il joue au ballon.",
  [[("Où va Tobi ?", "au village chez son oncle"), ("Qui nourrit-il ?", "les poules")],
   [("Écris « poule » au pluriel : des …", "des poules"), ("Combien de phrases y a-t-il ?", "3 phrases")],
   [("Que feras-tu pendant les vacances ?", "RP : une activité citée.")]],
  ("lettre", "Tu écris à ton maître avant les vacances.", "Tu es invité à écrire un petit mot.", ["Écris « Cher maître, ».", "Dis que tu pars en vacances.", "Signe ton mot."]),
  ("Les vacances", "Tobi va au village. Il nourrit les poules. Il joue au ballon.", []))
R("CP", "EP1", "Le champ de maïs", "Au village, la famille cultive son champ.", "Papa a un grand champ de maïs. Chaque matin, Ama va sarcler avec lui. Quand le maïs est mûr, toute la famille le récolte.",
  [[("Que cultive papa ?", "du maïs"), ("Quand Ama va-t-elle au champ ?", "chaque matin")],
   [("Écris « champ » au pluriel : des …", "des champs"), ("Découpe en syllabes : récolte.", "ré-col-te")],
   [("Pourquoi faut-il cultiver la terre ?", "RP : pour manger / vendre.")]],
  ("description", "Ton papa te montre le champ.", "Tu es invité à décrire un champ.", ["Dis ce qu'il y a dans le champ.", "Dis ce que fait ta famille.", "Écris trois phrases."]),
  ("Le champ", "Papa a un champ de maïs. Ama aide papa. Toute la famille récolte.", []))
R("CP", "EP2", "Bientôt le CE1", "L'année se termine : tu as bien travaillé.", "Cette année, j'ai appris à lire et à compter. Mon maître est content de moi. L'an prochain, je serai au CE1.",
  [[("Qu'a appris l'enfant ?", "à lire et à compter"), ("Où sera-t-il l'an prochain ?", "au CE1")],
   [("Écris « content » au féminin : elle est …", "contente"), ("Découpe en syllabes : prochain.", "pro-chain")],
   [("Qu'as-tu aimé cette année ?", "RP : une activité ou une matière.")]],
  ("lettre", "Tu remercies ton maître.", "Tu es invité à lui écrire un mot.", ["Écris « Cher maître, ».", "Dis merci pour cette année.", "Signe ton mot."]),
  ("Fin d'année", "J'ai appris à lire. Mon maître est content. Je passe au CE1.", []))

# ============================================================ CE1
R("CE1", "D0", "Le premier jour", "À la rentrée, chacun retrouve sa classe.", "Lundi, les élèves du CE1 arrivent à l'école. Le maître les accueille avec un grand sourire. Chacun s'assoit à sa place et sort son cahier. Ensuite, la classe chante l'hymne national.",
  [[("Qui accueille les élèves ?", "le maître"), ("Que sort chaque élève ?", "son cahier")],
   [("Relève le verbe de la phrase : « Le maître les accueille. »", "accueille"), ("Écris au pluriel : un élève → des …", "des élèves")],
   [("Pourquoi chante-t-on l'hymne national ?", "RP : par respect pour le pays, au début de la journée.")]],
  ("lettre", "Ton ami est dans une autre école.", "Tu es invité à lui écrire pour raconter ta rentrée.", ["Écris la date et « Cher ami, ».", "Raconte en trois phrases ton premier jour.", "Termine ta lettre et signe."]),
  ("La rentrée", "Les élèves arrivent à l'école. Le maître les accueille. Chacun sort son cahier et s'assoit à sa place.", []))
R("CE1", "R1", "Le pagne de Maman", "Pour les fêtes, la famille prépare de beaux habits.", "Avant la fête, Maman emmène Ama chez la couturière. Elle a choisi un joli pagne jaune. La couturière prend les mesures et promet l'habit pour vendredi. Ama est impatiente de le porter.",
  [[("Chez qui Maman emmène-t-elle Ama ?", "chez la couturière"), ("De quelle couleur est le pagne ?", "jaune")],
   [("Que fait la couturière ?", "elle prend les mesures"), ("Quand sera prêt l'habit ?", "vendredi")],
   [("Relève le verbe de « Ama est impatiente » et donne son infinitif.", "est — être"), ("Écris au féminin : un petit garçon → une petite …", "fille"), ("Pourquoi Ama est-elle impatiente ?", "RP : elle veut porter son nouvel habit.")]],
  ("invitation", "Tu organises un petit goûter pour tes amis.", "Tu es invité à écrire une invitation.", ["Dis quel jour et à quelle heure.", "Dis où a lieu le goûter.", "Écris trois phrases et signe."]),
  ("Les habits de fête", "Maman emmène Ama chez la couturière. Elle choisit un pagne jaune. L'habit sera prêt vendredi.", []))
R("CE1", "R2", "Le feu de brousse", "En saison sèche, les feux de brousse sont dangereux.", "Un feu de brousse a brûlé le champ de Monsieur Soglo. Heureusement, les voisins sont venus avec des seaux d'eau. Ils ont arrêté les flammes avant le village. Le chef a rappelé qu'il ne faut jamais allumer de feu dans l'herbe sèche.",
  [[("Quel champ a brûlé ?", "celui de Monsieur Soglo"), ("Avec quoi les voisins ont-ils lutté ?", "avec des seaux d'eau")],
   [("Que faut-il ne jamais faire ?", "allumer du feu dans l'herbe sèche"), ("Qui a donné ce conseil ?", "le chef")],
   [("Mets au présent : « Les voisins sont venus. »", "Les voisins viennent."), ("Écris au singulier : les flammes → la …", "flamme"), ("Que ferais-tu si tu voyais un feu ?", "RP : prévenir les adultes.")]],
  ("affiche", "Le village veut éviter les feux de brousse.", "Tu es invité à écrire une affiche de prévention.", ["Trouve un titre court.", "Écris deux conseils.", "Ajoute un dessin."]),
  ("Le feu", "Un feu a brûlé le champ. Les voisins ont arrêté les flammes. Il ne faut pas allumer de feu.", []))
R("CE1", "R3", "Bonnes vacances", "Les vacances sont l'occasion d'aider à la maison.", "Pendant les vacances, Tobi aide son père à l'atelier de menuiserie. Il ponce les planches et range les outils. Le soir, il lit un livre prêté par l'école. Il veut devenir un grand lecteur.",
  [[("Où Tobi aide-t-il son père ?", "à l'atelier de menuiserie"), ("Que fait-il le soir ?", "il lit un livre")],
   [("Relève deux verbes d'action.", "ponce, range, lit"), ("Quel métier fait le père ?", "menuisier")],
   [("Écris au pluriel : une planche → des …", "des planches"), ("Mets à l'imparfait : « Il aide son père. »", "Il aidait son père."), ("Que lis-tu pendant les vacances ?", "RP : un titre ou un thème.")]],
  ("lettre", "Tu écris à ton maître pendant les vacances.", "Tu es invité à lui donner de tes nouvelles.", ["Dis où tu es et ce que tu fais.", "Dis ce que tu lis.", "Écris au moins quatre phrases."]),
  ("En vacances", "Tobi aide son père. Il range les outils. Le soir, il lit un livre.", []))
R("CE1", "EP1", "L'école du quartier", "Les élèves du CE1 préparent le passage au CE2.", "L'école du quartier est propre et bien tenue. Chaque matin, les élèves balaient leur classe. Les plus grands arrosent les fleurs. Le directeur affirme que l'école est la maison de tous.",
  [[("Que font les élèves chaque matin ?", "ils balaient leur classe"), ("Qui arrose les fleurs ?", "les plus grands")],
   [("Qui dit que l'école est la maison de tous ?", "le directeur"), ("Que penses-tu de cette phrase ?", "RP : respect de l'école.")],
   [("Souligne le verbe : « Les élèves balaient leur classe. »", "balaient"), ("Écris au singulier : les fleurs → la …", "fleur"), ("Trouve le contraire de « propre ».", "sale")]],
  ("recit", "Tu as aidé à nettoyer ton école.", "Tu es invité à raconter ce que tu as fait.", ["Dis quand et avec qui.", "Raconte ce que vous avez fait.", "Dis ce que tu as ressenti."]),
  ("L'école", "Les élèves balaient la classe. Les grands arrosent les fleurs. L'école est propre.", []))
R("CE1", "EP2", "Le dernier jour", "L'année scolaire s'achève.", "Aujourd'hui, c'est la proclamation des résultats. Les élèves sont rangés dans la cour. Madame Hounkpatin appelle les noms des admis. Kofi entend le sien et saute de joie. Il courra montrer son bulletin à sa mère.",
  [[("Qui appelle les noms ?", "Madame Hounkpatin"), ("Que fait Kofi quand il entend son nom ?", "il saute de joie")],
   [("Où sont rangés les élèves ?", "dans la cour"), ("Que montrera Kofi à sa mère ?", "son bulletin")],
   [("Mets au futur : « Il court chez lui. »", "Il courra chez lui."), ("Relève le sujet de « saute ».", "Kofi (il)"), ("Pourquoi Kofi est-il heureux ?", "RP : il est admis.")]],
  ("lettre", "Tu remercies ton maître en fin d'année.", "Tu es invité à lui écrire une lettre.", ["Écris la date et « Cher maître, ».", "Dis ce que tu as appris.", "Remercie ton maître."]),
  ("Fin d'année", "Les élèves sont dans la cour. Le directeur proclame les résultats. Kofi est admis.", []))
# ============================================================ CE2
R("CE2", "D0", "Un cartable bien rangé", "À la rentrée, on s'organise pour bien travailler.", "À la rentrée, la maîtresse demande à chaque élève de ranger son cartable avec soin. Les livres vont au fond et les cahiers sont protégés par une couverture. Les stylos se glissent dans la trousse. Pour finir, chacun écrit son nom sur chaque objet afin d'éviter les pertes.",
  [[("Que demande la maîtresse ?", "de ranger le cartable avec soin"), ("Où vont les livres ?", "au fond du cartable"), ("Pourquoi écrit-on son nom sur les objets ?", "pour éviter les pertes")],
   [("Relève deux verbes du texte et donne leur infinitif.", "demande — demander ; glissent — glisser"), ("Écris au singulier : « les cahiers sont protégés ».", "le cahier est protégé"), ("Trouve un mot de la famille de « ranger ».", "rangement, déranger…")],
   [("Quels objets mets-tu dans ton cartable ?", "RP : trois objets au moins.")],
   [("Pourquoi faut-il avoir un cartable bien rangé ?", "RP : gagner du temps, ne rien perdre.")]],
  ("lettre", "Ton cousin entre au CE2 dans une autre ville.", "Tu es invité à lui expliquer comment bien préparer sa rentrée.", ["Écris la date et la formule d'appel.", "Donne trois conseils.", "Termine par une formule d'amitié."]),
  ("Préparer sa rentrée", "À la rentrée, chaque élève range son cartable avec soin. Les livres vont au fond et les stylos dans la trousse.",
   [("Que veut dire « avec soin » ?", "avec attention, proprement"), ("Relève le sujet de « range ».", "chaque élève"), ("Écris « les stylos » au singulier.", "le stylo")]))
R("CE2", "R1", "Le marché de Dantokpa", "Le grand marché de Cotonou accueille des milliers de clients.", "Chaque matin, des milliers de personnes se rendent au marché de Dantokpa. Les vendeuses installent leurs étalages de légumes, de tissus et de poissons. Les clients discutent les prix en souriant. À midi, la foule est si dense qu'il faut marcher lentement. Le soir, les commerçantes rangent leurs marchandises et comptent leurs gains.",
  [[("Où se rendent les personnes ?", "au marché de Dantokpa"), ("Que vendent les vendeuses ?", "légumes, tissus, poissons"), ("Pourquoi marche-t-on lentement à midi ?", "parce que la foule est dense")],
   [("Relève le verbe de « Les clients discutent les prix » et donne son infinitif.", "discutent — discuter"), ("Mets au passé composé : « Les vendeuses installent leurs étalages. »", "Les vendeuses ont installé leurs étalages."), ("Écris le contraire de « lentement ».", "rapidement")],
   [("Que font les commerçantes le soir ?", "elles rangent leurs marchandises et comptent leurs gains")],
   [("Aimes-tu aller au marché ? Dis pourquoi.", "RP : réponse justifiée.")]],
  ("description", "Tu as visité le marché avec ta famille.", "Tu es invité à décrire le marché.", ["Dis où se trouve le marché et quand tu y es allé.", "Décris ce que tu as vu et entendu.", "Dis ce que tu as aimé."]),
  ("Au marché", "Chaque matin, les vendeuses installent leurs étalages. Les clients discutent les prix. Le soir, elles comptent leurs gains.",
   [("Que veut dire « étalage » ?", "table où l'on expose les marchandises"), ("Relève le verbe de « discutent les prix ».", "discutent"), ("Écris « leurs gains » au singulier.", "leur gain")]))
R("CE2", "R2", "La fête de l'indépendance", "Chaque année, le Bénin célèbre sa fête nationale.", "Le premier août, le Bénin célèbre son indépendance, obtenue en 1960. Dans toutes les communes, les élèves défilent avec le drapeau vert, jaune et rouge. Les autorités déposent des gerbes de fleurs devant le monument. Les enfants chantent l'hymne national, « L'Aube nouvelle ». Chacun se rappelle que la liberté demande des efforts de tous.",
  [[("Quelle fête célèbre-t-on le premier août ?", "l'indépendance du Bénin"), ("En quelle année a-t-elle été obtenue ?", "1960"), ("Quelles sont les couleurs du drapeau ?", "vert, jaune, rouge")],
   [("Relève le verbe de « Les élèves défilent » et donne son infinitif.", "défilent — défiler"), ("Mets au futur : « Les enfants chantent l'hymne. »", "Les enfants chanteront l'hymne."), ("Écris le contraire de « liberté ».", "esclavage, contrainte")],
   [("Quel est le titre de l'hymne national ?", "L'Aube nouvelle")],
   [("Que fais-tu pour aimer ton pays ?", "RP : gestes civiques cités.")]],
  ("compte_rendu", "Ton école a participé au défilé du 1er août.", "Tu es invité à faire le compte rendu de la cérémonie.", ["Dis où et quand elle a eu lieu.", "Dis ce qui s'est passé.", "Dis ce que tu retiens."]),
  ("Le drapeau", "Le premier août, les élèves défilent avec le drapeau. Les autorités déposent des fleurs. Les enfants chantent l'hymne.",
   [("Que célèbre-t-on le premier août ?", "l'indépendance"), ("Relève le sujet de « défilent ».", "les élèves"), ("Écris « les fleurs » au singulier.", "la fleur")]))
R("CE2", "R3", "Les vacances utiles", "Les vacances peuvent être utiles et agréables.", "Pendant les grandes vacances, Awa aide sa tante couturière. Elle apprend à enfiler une aiguille et à plier les tissus. Le dimanche, elle lit des contes dans la bibliothèque du quartier. Elle prépare ainsi sa rentrée au CM1 sans oublier de s'amuser avec ses amies.",
  [[("Qui Awa aide-t-elle ?", "sa tante couturière"), ("Qu'apprend-elle ?", "enfiler une aiguille et plier les tissus"), ("Où lit-elle le dimanche ?", "à la bibliothèque du quartier")],
   [("Relève deux verbes à l'infinitif.", "enfiler, plier, lire, s'amuser"), ("Écris au passé composé : « Elle lit un conte. »", "Elle a lu un conte."), ("Trouve un mot de la famille de « couturière ».", "couture, coudre")],
   [("En quelle classe Awa passera-t-elle ?", "au CM1")],
   [("Comment utilises-tu tes vacances ?", "RP : activités utiles.")]],
  ("recit", "Tu racontes tes vacances à ta classe.", "Tu es invité à écrire un récit.", ["Dis où tu étais et avec qui.", "Raconte deux activités.", "Dis ce que tu as préféré."]),
  ("Les vacances", "Pendant les vacances, Awa aide sa tante. Elle apprend à coudre. Le dimanche, elle lit des contes.",
   [("Que fait Awa pendant les vacances ?", "elle aide sa tante"), ("Relève le verbe de « apprend à coudre ».", "apprend"), ("Écris « des contes » au singulier.", "un conte")]))
R("CE2", "EP1", "Le puits communautaire", "Le village a réalisé un puits grâce à l'effort de tous.", "Autrefois, les femmes de Gbédji marchaient longtemps pour trouver de l'eau. Grâce à une collecte, les habitants ont creusé un puits au centre du village. Un comité veille à son entretien. Depuis, les enfants arrivent à l'heure à l'école et tombent moins souvent malades.",
  [[("Que faisaient autrefois les femmes ?", "elles marchaient longtemps pour trouver de l'eau"), ("Comment le puits a-t-il été creusé ?", "grâce à une collecte"), ("Qui veille à l'entretien ?", "un comité")],
   [("Relève deux verbes à l'imparfait.", "marchaient"), ("Mets au présent : « ils ont creusé un puits ».", "ils creusent un puits"), ("Donne un mot de la famille de « eau ».", "aquatique, arroser…")],
   [("Quels changements depuis le puits ?", "enfants à l'heure, moins malades")],
   [("Pourquoi faut-il entretenir un puits ?", "RP : eau propre, durée de vie.")]],
  ("article", "Le journal de l'école prépare un numéro sur l'eau.", "Tu es invité à écrire un court article.", ["Trouve un titre.", "Explique l'importance de l'eau propre.", "Écris au moins six phrases."]),
  ("L'eau du village", "Autrefois, les femmes marchaient longtemps pour trouver de l'eau. Les habitants ont creusé un puits au centre du village.",
   [("Que veut dire « autrefois » ?", "dans le passé"), ("Relève le sujet de « ont creusé ».", "les habitants"), ("Écris « un puits » au pluriel.", "des puits")]))
R("CE2", "EP2", "Félicitations", "Fin d'année : on se prépare à changer de classe.", "À la fin de l'année, le conseil des maîtres se réunit pour décider des passages. Chaque élève est évalué sur ses résultats et sur son comportement. Les parents reçoivent le bulletin et rencontrent le maître. Ceux qui n'ont pas la moyenne pourront se préparer pendant les vacances pour réussir l'an prochain.",
  [[("Qui décide des passages ?", "le conseil des maîtres"), ("Sur quoi évalue-t-on les élèves ?", "résultats et comportement"), ("Qui reçoit le bulletin ?", "les parents")],
   [("Relève le verbe de « Les parents reçoivent le bulletin ».", "reçoivent"), ("Mets au futur : « Les parents rencontrent le maître. »", "Les parents rencontreront le maître."), ("Écris le contraire de « réussir ».", "échouer")],
   [("Que peuvent faire ceux qui n'ont pas la moyenne ?", "se préparer pendant les vacances")],
   [("Comment te prépares-tu à passer au CM1 ?", "RP : efforts cités.")]],
  ("lettre", "Tu écris à tes parents pour t'engager à travailler pendant les vacances.", "Tu es invité à écrire une lettre.", ["Écris la date et la formule d'appel.", "Prends deux engagements.", "Termine ta lettre."]),
  ("Le bulletin", "Les parents reçoivent le bulletin. Ils rencontrent le maître. Les élèves travailleront pendant les vacances.",
   [("Que reçoivent les parents ?", "le bulletin"), ("Relève le sujet de « reçoivent ».", "les parents"), ("Écris « le maître » au féminin.", "la maîtresse")]))
# ============================================================ CM1
R("CM1", "D0", "Les bonnes résolutions", "À la rentrée, chacun prend de bonnes résolutions.", "Le jour de la rentrée, Mademoiselle Dossou demande à ses élèves de noter leurs résolutions pour l'année. Koffi promet de lire dix minutes chaque soir. Aïcha veut améliorer son écriture et ne plus arriver en retard. Chacun colle sa feuille au fond du cahier afin de la relire à chaque trimestre et de mesurer ses progrès.",
  [[("Que demande Mademoiselle Dossou ?", "de noter les résolutions pour l'année"), ("Que promet Koffi ?", "lire dix minutes chaque soir"), ("Pourquoi colle-t-on la feuille au fond du cahier ?", "pour la relire à chaque trimestre et mesurer ses progrès")],
   [("Relève le verbe conjugué dans « Aïcha veut améliorer son écriture » et donne son infinitif.", "veut — vouloir"), ("Mets au futur : « Koffi promet de lire. »", "Koffi promettra de lire."), ("Donne la nature de « chaque » dans « chaque soir ».", "déterminant (adjectif indéfini)")],
   [("Quelle est la fonction du groupe « à ses élèves » ?", "complément d'objet second (COS)")],
   [("Quelles résolutions prends-tu pour cette année ? Justifie.", "RP : deux résolutions justifiées.")]],
  ("lettre", "Ton correspondant veut savoir comment tu prépares l'année.", "Tu es invité à lui écrire pour présenter tes résolutions.", ["Présente-toi en deux phrases.", "Écris trois résolutions et explique-les.", "Termine par une formule de politesse."]),
  ("Les bonnes résolutions", "Le jour de la rentrée, chaque élève prend de bonnes résolutions. Koffi promet de lire dix minutes chaque soir, et Aïcha veut soigner son écriture. Ils relisent leur feuille à chaque trimestre.",
   [("Donne un synonyme de « résolution ».", "décision, engagement"), ("Relève le sujet de « promet ».", "Koffi"), ("Mets « il relit » au futur.", "il relira")]))
R("CM1", "R1", "Le centre de santé", "Les agents de santé veillent sur la population du village.", "Chaque mercredi, une infirmière reçoit les mamans et leurs bébés au centre de santé. Elle pèse les nourrissons, vérifie leur carnet de vaccination et explique l'importance d'une alimentation variée. Les femmes apprennent aussi à préparer la bouillie enrichie avec du soja, du maïs et des arachides. Grâce à ces séances, les cas de malnutrition ont beaucoup diminué dans la commune.",
  [[("Quel jour l'infirmière reçoit-elle les mamans ?", "chaque mercredi"), ("Que vérifie-t-elle ?", "le carnet de vaccination"), ("Quel est le résultat de ces séances ?", "les cas de malnutrition ont beaucoup diminué")],
   [("Donne la nature et la fonction de « les nourrissons » dans « Elle pèse les nourrissons ».", "groupe nominal, COD"), ("Mets au passé composé : « Les femmes apprennent à préparer la bouillie. »", "Les femmes ont appris à préparer la bouillie."), ("Trouve un mot de la famille de « nourrir ».", "nourriture, nourrisson, nourrissant")],
   [("Relève les trois ingrédients de la bouillie.", "soja, maïs, arachides")],
   [("Pourquoi est-il important de vacciner les bébés ? Réponds en deux phrases.", "RP : protéger contre les maladies.")]],
  ("compte_rendu", "Ta classe a visité le centre de santé.", "Tu es invité à rédiger le compte rendu de la visite.", ["Dis où, quand et avec qui.", "Résume ce que vous avez appris.", "Donne ton avis en une phrase."]),
  ("Au centre de santé", "Chaque mercredi, l'infirmière reçoit les mamans et leurs bébés. Elle pèse les nourrissons et vérifie les carnets de vaccination. Les femmes apprennent à préparer une bouillie enrichie.",
   [("Que veut dire « nourrissons » ?", "bébés qui boivent du lait"), ("Relève le sujet de « pèse ».", "elle (l'infirmière)"), ("Mets « elle vérifie » au pluriel.", "elles vérifient")]))
R("CM1", "R2", "La pêche au lac Nokoué", "Le lac Nokoué nourrit des milliers de familles.", "À l'aube, les pêcheurs de Ganvié quittent leurs maisons sur pilotis dans de longues pirogues. Ils jettent leurs filets dans les acadjas, des enclos de branchages où les poissons viennent se reproduire. Au retour, les femmes fument le poisson ou le vendent frais sur le marché. Pour protéger la ressource, la commune interdit les filets à mailles trop fines.",
  [[("À quel moment les pêcheurs partent-ils ?", "à l'aube"), ("Qu'est-ce qu'un acadja ?", "un enclos de branchages où les poissons se reproduisent"), ("Pourquoi la commune interdit-elle les filets à mailles fines ?", "pour protéger la ressource (les poissons)")],
   [("Relève le sujet et le verbe de « Les femmes fument le poisson ».", "sujet : les femmes ; verbe : fument"), ("Écris au pluriel : « Le pêcheur jette son filet. »", "Les pêcheurs jettent leurs filets."), ("Donne le contraire de « interdit ».", "autorise, permet")],
   [("Que font les femmes du poisson ?", "elles le fument ou le vendent frais")],
   [("Pourquoi faut-il protéger les poissons ? Donne deux raisons.", "RP : ressource, alimentation, revenus.")]],
  ("description", "Tu as visité un village de pêcheurs.", "Tu es invité à décrire une scène de pêche.", ["Situe le lieu et le moment.", "Décris les personnes et leur travail.", "Exprime ce que tu as ressenti."]),
  ("La pêche", "À l'aube, les pêcheurs quittent leurs maisons sur pilotis. Ils jettent leurs filets dans le lac. Les femmes fument le poisson et le vendent au marché.",
   [("Que veut dire « sur pilotis » ?", "sur des poteaux plantés dans l'eau"), ("Relève le sujet de « jettent ».", "ils (les pêcheurs)"), ("Écris « le poisson » au pluriel.", "les poissons")]))
R("CM1", "R3", "Les vacances studieuses", "Les vacances sont un temps de repos et d'apprentissage.", "Pendant les grandes vacances, Brice suit un cours de rattrapage organisé par la mairie. Chaque matin, il révise la grammaire et la numération avec un étudiant bénévole. L'après-midi, il se détend en jouant au football ou en aidant son père au jardin. Il rêve de réussir au CM2 et, plus tard, de devenir ingénieur agronome.",
  [[("Qui organise le cours de rattrapage ?", "la mairie"), ("Que révise Brice le matin ?", "la grammaire et la numération"), ("Que rêve-t-il de devenir ?", "ingénieur agronome")],
   [("Donne la nature et la fonction de « la grammaire » dans « il révise la grammaire ».", "groupe nominal, COD"), ("Mets à l'imparfait : « Il se détend en jouant. »", "Il se détendait en jouant."), ("Trouve un mot de la famille de « réviser ».", "révision, réviseur")],
   [("Relève deux activités de l'après-midi.", "jouer au football ; aider son père au jardin")],
   [("Comment utilises-tu tes vacances pour progresser ?", "RP : activités variées.")]],
  ("lettre", "Ton maître te demande comment tu prépares la rentrée.", "Tu es invité à lui écrire une lettre.", ["Donne de tes nouvelles.", "Raconte comment tu utilises tes vacances.", "Dis ce que tu espères pour l'an prochain."]),
  ("Bonnes vacances", "Pendant les vacances, Brice révise la grammaire avec un étudiant bénévole. L'après-midi, il joue au football ou aide son père au jardin.",
   [("Que veut dire « bénévole » ?", "qui travaille sans être payé"), ("Relève le sujet de « révise ».", "Brice"), ("Écris « il joue » au futur.", "il jouera")]))
R("CM1", "EP1", "Le chantier de l'école", "La commune construit de nouvelles classes.", "Depuis septembre, un chantier occupe la cour de l'école. Des maçons montent les murs de trois nouvelles salles de classe, financées par la commune et les parents. Chaque samedi, des volontaires viennent transporter le sable et les briques. Le directeur espère que les élèves entreront dans leurs nouvelles classes avant la fin de l'année scolaire.",
  [[("Depuis quand le chantier occupe-t-il la cour ?", "depuis septembre"), ("Qui finance les nouvelles classes ?", "la commune et les parents"), ("Que font les volontaires le samedi ?", "ils transportent le sable et les briques")],
   [("Relève le sujet de « occupe ».", "un chantier"), ("Mets au passé composé : « Des maçons montent les murs. »", "Des maçons ont monté les murs."), ("Donne un mot de la famille de « construire ».", "construction, constructeur")],
   [("Qu'espère le directeur ?", "que les élèves entrent dans les nouvelles classes avant la fin de l'année")],
   [("Pourquoi est-il utile d'avoir de nouvelles salles de classe ?", "RP : moins d'élèves par classe.")]],
  ("article", "Le journal de l'école annonce les travaux.", "Tu es invité à écrire un article.", ["Trouve un titre.", "Présente les travaux et ceux qui les réalisent.", "Dis ce que les élèves en pensent."]),
  ("Le chantier", "Depuis septembre, des maçons construisent trois salles de classe. Chaque samedi, des volontaires transportent le sable et les briques.",
   [("Que veut dire « volontaires » ?", "personnes qui aident librement"), ("Relève le sujet de « construisent ».", "des maçons"), ("Écris « les briques » au singulier.", "la brique")]))
R("CM1", "EP2", "Le bilan de l'année", "À la fin de l'année, on fait le bilan.", "À la fin de l'année, la classe de CM1 de Madame Gbaguidi dresse son bilan. Les élèves ont lu douze livres, planté un petit jardin et participé au concours de poésie de la circonscription. Chacun présente à l'oral ce qu'il a le mieux réussi et ce qu'il doit encore améliorer. La maîtresse félicite tout le monde et rappelle que l'effort compte autant que la note.",
  [[("Combien de livres la classe a-t-elle lus ?", "douze"), ("À quel concours a-t-elle participé ?", "le concours de poésie de la circonscription"), ("Que présente chaque élève ?", "ce qu'il a le mieux réussi et ce qu'il doit améliorer")],
   [("Relève le sujet de « dresse ».", "la classe de CM1"), ("Mets au futur : « Les élèves ont planté un jardin. »", "Les élèves planteront un jardin."), ("Donne un synonyme de « féliciter ».", "complimenter")],
   [("Que rappelle la maîtresse ?", "que l'effort compte autant que la note")],
   [("Quel est ton plus beau souvenir de cette année ? Explique.", "RP : souvenir justifié.")]],
  ("discours", "Tu es délégué de classe pour la fête de fin d'année.", "Tu es invité à écrire un petit discours.", ["Salue l'assistance.", "Remercie et fais le bilan de l'année.", "Exprime un vœu pour la suite."]),
  ("Le bilan", "À la fin de l'année, les élèves dressent leur bilan. Ils ont lu des livres et planté un jardin. La maîtresse les félicite.",
   [("Que veut dire « dresser un bilan » ?", "faire le point"), ("Relève le sujet de « félicite ».", "la maîtresse"), ("Écris « ils ont lu » au présent.", "ils lisent")]))
# ============================================================ CM2
R("CM2", "D0", "Cap sur le CEP", "À la rentrée, les élèves de CM2 visent le certificat d'études primaires.", "Dès la rentrée, Monsieur Agbo réunit les élèves de CM2 pour leur présenter le calendrier de l'année. Il rappelle que le CEP comprend des épreuves écrites, pratiques et orales, et que la réussite demande un travail régulier. Chacun reçoit un carnet de révision. Les parents sont invités à surveiller les devoirs et à encourager leur enfant, sans jamais le comparer aux autres.",
  [[("Qui réunit les élèves de CM2 ?", "Monsieur Agbo"), ("Que reçoit chaque élève ?", "un carnet de révision"), ("Que demande la réussite au CEP ?", "un travail régulier")],
   [("Relève le sujet et le verbe de « Il rappelle que le CEP comprend des épreuves ».", "il rappelle ; (le CEP) comprend"), ("Mets au passé composé : « Chacun reçoit un carnet. »", "Chacun a reçu un carnet."), ("Donne la fonction du groupe « aux élèves » dans « présenter le calendrier aux élèves ».", "COS")],
   [("Donne un mot de la famille de « réussir ».", "réussite")],
   [("Que doivent faire les parents ? Qu'en penses-tu ?", "RP : surveiller les devoirs, encourager sans comparer.")]],
  ("lettre", "Tu t'adresses à un ami qui entre en CM2 dans une autre école.", "Tu es invité à lui écrire une lettre pour lui donner des conseils.", ["Écris la date, le lieu et la formule d'appel.", "Donne trois conseils pour préparer le CEP.", "Termine par une formule de politesse."]),
  ("Le CEP", "Dès la rentrée, le maître rappelle que le certificat d'études demande un travail régulier. Chaque élève reçoit un carnet de révision, et les parents surveillent les devoirs sans comparer leur enfant aux autres.",
   [("Que veut dire « régulier » ?", "qui se fait sans interruption, à intervalles réguliers"), ("Relève le sujet de « surveillent ».", "les parents"), ("Écris « il reçoit » au futur.", "il recevra")]))
R("CM2", "R1", "L'électricité arrive au village", "Le courant électrique change la vie d'une commune.", "L'an dernier, le village de Kpédji a été raccordé au réseau électrique. Les artisans peuvent désormais travailler le soir à la lumière des ampoules, et les élèves étudient plus longtemps. Le centre de santé conserve les vaccins dans un réfrigérateur. En revanche, certaines familles s'inquiètent du prix de la facture, qui pèse sur leur budget. La commune organise donc des séances pour apprendre à économiser l'énergie.",
  [[("Quand le village a-t-il été raccordé au réseau électrique ?", "l'an dernier"), ("Que conserve le centre de santé dans un réfrigérateur ?", "les vaccins"), ("Pourquoi certaines familles s'inquiètent-elles ?", "à cause du prix de la facture")],
   [("Mets à la voix active : « Le village a été raccordé au réseau. »", "On a raccordé le village au réseau."), ("Donne la fonction de « désormais ».", "complément circonstanciel de temps (adverbe)"), ("Donne un mot de la famille de « électricité ».", "électrique, électricien, électrifier")],
   [("Que fait la commune pour aider les familles ?", "elle organise des séances pour économiser l'énergie")],
   [("Cite deux avantages et un inconvénient de l'électricité au village.", "RP : lumière, vaccins ; coût.")]],
  ("article", "Le journal de la circonscription prépare un dossier sur l'énergie.", "Tu es invité à rédiger un article.", ["Trouve un titre et un chapeau.", "Présente les avantages de l'électricité.", "Donne deux conseils pour économiser l'énergie."]),
  ("Le courant", "L'an dernier, le village a été raccordé au réseau électrique. Les artisans travaillent le soir et les élèves étudient plus longtemps. Le centre de santé conserve les vaccins au frais.",
   [("Que veut dire « raccordé » ?", "relié"), ("Relève le sujet de « conserve ».", "le centre de santé"), ("Écris « les artisans travaillent » au passé composé.", "les artisans ont travaillé")]))
R("CM2", "R2", "Le tri des déchets", "Un quartier lutte contre la saleté.", "Dans le quartier de Missessin, les déchets plastiques s'accumulaient dans les caniveaux et bouchaient l'écoulement des eaux. Un groupe de jeunes a lancé un projet de collecte : chaque famille trie ses déchets, et un tricycle passe deux fois par semaine. Les bouteilles sont revendues à une entreprise de recyclage, ce qui finance l'achat de poubelles. En trois mois, les caniveaux sont redevenus propres.",
  [[("Que faisaient les déchets plastiques ?", "ils bouchaient les caniveaux"), ("Qui a lancé le projet ?", "un groupe de jeunes"), ("Qu'est-ce que la revente des bouteilles finance ?", "l'achat de poubelles")],
   [("Mets à l'imparfait : « Les jeunes lancent un projet. »", "Les jeunes lançaient un projet."), ("Relève la proposition subordonnée dans « ce qui finance l'achat de poubelles ».", "ce qui finance l'achat de poubelles (relative)"), ("Donne un mot de la famille de « recyclage ».", "recycler, cycle")],
   [("Quels sont les résultats après trois mois ?", "les caniveaux sont redevenus propres")],
   [("Que peut faire un élève de ton âge pour garder sa rue propre ?", "RP : trier, ne pas jeter, sensibiliser.")]],
  ("affiche", "Ton école lance une campagne de propreté.", "Tu es invité à rédiger le texte d'une affiche.", ["Trouve un slogan.", "Écris trois consignes.", "Indique qui contacter."]),
  ("La propreté", "Dans le quartier, les déchets plastiques bouchaient les caniveaux. Un groupe de jeunes a lancé un projet de collecte. En trois mois, les caniveaux sont redevenus propres.",
   [("Que veut dire « caniveau » ?", "petit canal qui évacue les eaux"), ("Relève le sujet de « a lancé ».", "un groupe de jeunes"), ("Écris « bouchaient » au présent.", "bouchent")]))
R("CM2", "R3", "L'avenir commence aujourd'hui", "À la fin du cycle primaire, on regarde vers le collège.", "Bientôt, tu quitteras l'école primaire pour entrer au collège. Tu retrouveras de nouveaux professeurs, une matière différente chaque heure et davantage de travail personnel. Pour bien réussir cette transition, il faut garder les bonnes habitudes : lire chaque jour, soigner ses cahiers et poser des questions quand on ne comprend pas. Beaucoup d'anciens élèves affirment que l'école primaire leur a donné le goût d'apprendre.",
  [[("Où entreras-tu après l'école primaire ?", "au collège"), ("Que retrouveras-tu au collège ?", "de nouveaux professeurs, une matière différente chaque heure, plus de travail personnel"), ("Quelles habitudes faut-il garder ?", "lire chaque jour, soigner ses cahiers, poser des questions")],
   [("Relève le verbe au futur simple de la première phrase.", "quitteras"), ("Mets au passé composé : « Tu retrouveras de nouveaux professeurs. »", "Tu as retrouvé de nouveaux professeurs."), ("Donne le contraire de « différente ».", "pareille, identique")],
   [("Que disent beaucoup d'anciens élèves ?", "que l'école primaire leur a donné le goût d'apprendre")],
   [("Comment te prépares-tu à entrer en 6e ?", "RP : dispositions précises.")]],
  ("lettre", "Tu écris à ton maître avant de quitter l'école primaire.", "Tu es invité à lui adresser une lettre de remerciement.", ["Écris la date et la formule d'appel.", "Remercie et cite trois souvenirs.", "Dis ce que tu comptes faire au collège."]),
  ("Le collège", "Bientôt, tu quitteras l'école primaire pour entrer au collège. Pour réussir, il faut garder les bonnes habitudes : lire chaque jour, soigner ses cahiers et poser des questions.",
   [("Que veut dire « transition » ?", "passage d'un état à un autre"), ("Relève le sujet de « quitteras ».", "tu"), ("Écris « tu quitteras » à l'imparfait.", "tu quittais")]))
# ============================================================ CM2 : examens blancs du CEP n° 4 à 6 (texte, items, tâche, dictée)
R("CM2", "C4", "Le voyage d'un colis", "Un colis traverse le pays en quelques jours.", "Mardi matin, Adjoua dépose un colis à la poste de Pobè pour son frère étudiant à Parakou. L'employé pèse le paquet, colle l'étiquette et enregistre l'envoi. Le colis voyage d'abord en camionnette jusqu'à Cotonou, puis il est transporté par bus vers le nord. Deux jours plus tard, le facteur le remet à son destinataire, qui confirme la réception par un simple message. Adjoua apprécie la rapidité du service.",
  [[("Où Adjoua dépose-t-elle le colis ?", "à la poste de Pobè"), ("Comment le colis voyage-t-il d'abord ?", "en camionnette jusqu'à Cotonou"), ("Qui remet le colis au destinataire ?", "le facteur")],
   [("Mets au passé composé : « L'employé pèse le paquet. »", "L'employé a pesé le paquet."), ("Donne la fonction de « un colis » dans « Adjoua dépose un colis ».", "complément d'objet direct (COD)"), ("Donne un mot de la famille de « transporter ».", "transport, transporteur")],
   [("Combien de temps le colis a-t-il mis pour arriver ?", "deux jours")],
   [("Pourquoi Adjoua apprécie-t-elle ce service ? Donne ton avis.", "RP : rapidité, sécurité.")]],
  ("lettre", "Ton oncle a reçu un colis de ta part.", "Tu es invité à lui écrire pour annoncer l'envoi.", ["Écris la date, le lieu et la formule d'appel.", "Annonce le contenu du colis et la date d'envoi.", "Termine par une formule de politesse."]),
  ("La poste", "Mardi matin, Adjoua dépose un colis à la poste. L'employé pèse le paquet et enregistre l'envoi. Deux jours plus tard, le facteur remet le colis à son destinataire.",
   [("Que veut dire « destinataire » ?", "personne à qui l'on adresse un envoi"), ("Relève le sujet de « enregistre ».", "l'employé"), ("Écris « le paquet » au pluriel.", "les paquets")]))
R("CM2", "C5", "La coopérative des femmes", "Des femmes s'unissent pour transformer le manioc.", "À Ouinhi, quarante femmes ont créé une coopérative de transformation du manioc. Elles épluchent, râpent et pressent les racines, puis elles font sécher la farine sur de grandes bâches. Grâce à un prêt de la commune, elles ont acheté une râpeuse mécanique qui divise le travail par trois. Chaque mois, une assemblée décide de l'usage des bénéfices : une partie est partagée, l'autre sert à l'entretien du matériel.",
  [[("Combien de femmes ont créé la coopérative ?", "quarante"), ("Qu'ont-elles acheté grâce au prêt ?", "une râpeuse mécanique"), ("Qui décide de l'usage des bénéfices ?", "l'assemblée")],
   [("Relève la proposition subordonnée relative de « une râpeuse qui divise le travail par trois ».", "qui divise le travail par trois"), ("Mets à l'imparfait : « Elles pressent les racines. »", "Elles pressaient les racines."), ("Donne un mot de la famille de « transformation ».", "transformer, forme")],
   [("Que devient la part des bénéfices qui n'est pas partagée ?", "elle sert à l'entretien du matériel")],
   [("Pourquoi est-il utile de travailler en coopérative ? Donne deux raisons.", "RP : entraide, outils, revenus.")]],
  ("compte_rendu", "Ta classe a rendu visite à la coopérative.", "Tu es invité à rédiger le compte rendu de la visite.", ["Dis où, quand et avec qui.", "Résume le travail des femmes.", "Donne ton avis."]),
  ("La coopérative", "À Ouinhi, quarante femmes ont créé une coopérative. Elles épluchent et râpent le manioc, puis elles font sécher la farine. Chaque mois, une assemblée décide de l'usage des bénéfices.",
   [("Que veut dire « coopérative » ?", "groupe de personnes qui travaillent ensemble"), ("Relève le sujet de « décide ».", "une assemblée"), ("Écris « elles épluchent » au futur.", "elles éplucheront")]))
R("CM2", "C6", "Le dernier jour de l'année", "Les élèves du CM2 vivent leur dernière journée d'école primaire.", "Le dernier jour de l'année, les élèves de CM2 de l'école de Zinvié ont organisé une petite cérémonie. Ils ont remercié leur maîtresse, offert des fleurs à la directrice et chanté l'hymne national devant les parents. Puis chacun a reçu une attestation de fin de cycle. Beaucoup avaient les larmes aux yeux : après six années passées ensemble, il fallait déjà se séparer. La directrice leur a souhaité bonne chance pour le collège.",
  [[("Quelle école est concernée ?", "l'école de Zinvié"), ("Qu'ont-ils offert à la directrice ?", "des fleurs"), ("Que reçoit chaque élève ?", "une attestation de fin de cycle")],
   [("Relève le verbe de « il fallait déjà se séparer » et donne son infinitif.", "fallait — falloir"), ("Mets au présent : « Ils ont remercié leur maîtresse. »", "Ils remercient leur maîtresse."), ("Donne un mot de la famille de « cérémonie ».", "cérémonial, cérémoniaire")],
   [("Pourquoi beaucoup d'élèves avaient-ils les larmes aux yeux ?", "ils devaient se séparer après six ans ensemble")],
   [("Comment peut-on garder le contact avec ses camarades après l'école primaire ?", "RP : lettres, visites, téléphone.")]],
  ("discours", "Tu prends la parole au nom de ta classe lors de la cérémonie de fin d'année.", "Tu es invité à écrire ton discours.", ["Salue les personnes présentes.", "Remercie les maîtres et les parents.", "Exprime un vœu pour l'avenir."]),
  ("Les adieux", "Le dernier jour de l'année, les élèves ont remercié leur maîtresse. Ils ont chanté l'hymne national devant les parents. Beaucoup avaient les larmes aux yeux.",
   [("Que veut dire « cérémonie » ?", "fête organisée pour un événement"), ("Relève le sujet de « ont remercié ».", "les élèves"), ("Écris « ils ont chanté » au présent.", "ils chantent")]))


# ------------------------------------------------------------------------------------------------ branchement sur la banque
PERIODES_NOUVELLES = [
    ("D0", "Évaluation diagnostique de rentrée", "diagnostique", 9),
    ("R1", "Révision générale n° 1 — avant les vacances de Noël", "revision", 12),
    ("R2", "Révision générale n° 2 — avant les vacances de Pâques", "revision", 3),
    ("R3", "Révision générale n° 3 — fin d'année", "revision", 6),
    ("EP1", "Examen de passage blanc n° 1", "passage_blanc", 5),
    ("EP2", "Examen de passage blanc n° 2", "passage_blanc", 6),
    ("C4", "Examen blanc du CEP n° 4", "cep_blanc", 3),
    ("C5", "Examen blanc du CEP n° 5", "cep_blanc", 5),
    ("C6", "Examen blanc du CEP n° 6", "cep_blanc", 6)]
TYPES_NOUVEAUX = {"diagnostique": "Évaluation diagnostique", "revision": "Révision générale", "passage_blanc": "Examen de passage blanc"}
TYPE_EVAL_NOUVEAUX = {"diagnostique": "diagnostique", "revision": "formative", "passage_blanc": "certificative"}
RANG = {"D0": 0, "R1": 3, "R2": 6, "R3": 8, "EP1": 8, "EP2": 9, "C4": 5, "C5": 6, "C6": 7}   # rang de la période (difficulté, variété)


def installer(BX, BT, BD):
    """Ajoute les textes, tâches et dictées des nouvelles périodes aux banques existantes (appelé une fois par banque_epreuves)."""
    for cours, per, titre, ctx, texte, blocs, expr, dic in DONNEES:
        BX.T[(cours, per)] = {"titre": titre, "contexte": ctx, "texte": texte, "items": [[list(q) for q in b] for b in blocs], "infre": None}
        genre, ectx, tache, consignes = expr
        BT.E[(cours, per)] = {"genre": genre, "contexte": ectx, "tache": tache, "consignes": consignes, "infre": None}
        dt, dx, qs = dic
        if per in ("C4", "C5", "C6"):
            BX.DICTEES[per] = (dt, dx)
            BD.QUESTIONS_CEP[per] = [tuple(q) for q in qs]
        else:
            BD.D[cours][per] = (dt, dx, [tuple(q) for q in qs])
