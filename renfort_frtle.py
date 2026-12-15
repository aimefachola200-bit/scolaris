# -*- coding: utf-8 -*-
"""v2.9.79 : renfort Francais, Terminale (16 epreuves APC a corpus de trois textes originaux, trois genres ; texte A d'environ 200 mots)."""
from fr_corpus import construire

NIV = "Tle"
MAT = "Français"
COMP = "Produire un texte argumenté, résumé ou commenté à partir d'un corpus de textes littéraires et non littéraires."
DUREE = "4 h"

THEMES = [{'comment_axes': '1) Un cadre solennel (le fromager, le rassemblement) ; 2) Une parole digne et ferme (phrase au discours direct, refus de vendre '
                  "sa voix) ; 3) Une écriture qui célèbre la sagesse (silence, personnification de l'arbre).",
  'comment_consigne': 'Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment la scène donne à la parole du vieillard une '
                      'valeur exemplaire.',
  'contexte': "Dans le cadre du cours d'éducation civique, ta classe de Terminale étudie ce que signifie être citoyen dans une démocratie.",
  'discussion': "« Voter ne suffit pas pour être un bon citoyen. » Qu'en pensez-vous ?",
  'discussion_c': "Argumenter en s'appuyant sur des exemples (participation aux élections, vie associative, information, éducation civique).",
  'dissert': "« Une liberté que l'on ne défend pas finit toujours par changer de maître. » Discutez cette affirmation.",
  'dissert_plan': 'I) La liberté est fragile (pouvoirs abusifs, indifférence) ; II) Les citoyens doivent la défendre (vote, presse libre, contrôle) '
                  "; III) Les institutions et l'éducation civique y contribuent aussi.",
  'lien': 'A analyse les exigences de la démocratie, B les incarne dans une scène villageoise et C les résume en une maxime sur la vigilance.',
  'resume': 'La démocratie ne se limite pas au vote : elle exige des citoyens informés, vigilants et capables de questionner les gouvernants. Les '
            "assemblées de quartier, le débat et l'écoute de l'adversaire en sont les apprentissages. L'indifférence profite aux ambitieux. L'État "
            'doit donc former des citoyens exigeants.',
  'textes': ["La démocratie ne se réduit pas au bulletin que l'on glisse dans l'urne tous les cinq ans. Elle suppose des citoyens informés, qui "
             "lisent, comparent et osent interroger ceux qui les gouvernent. Lorsque l'électeur se contente de subir*, de s'abstenir* ou de monnayer "
             "sa voix, il abandonne à d'autres le soin de décider pour lui. Or une nation ne vaut que par la vigilance de ses membres : les "
             'institutions les mieux écrites restent lettre morte si nul ne veille à leur application.\n'
             '\n'
             'Les exemples ne manquent pas. Dans tel pays, une élection a été annulée parce que des électeurs, mal informés, avaient cru aux rumeurs '
             "d'un candidat habile. Ailleurs, des assemblées de quartier se réunissent chaque mois pour examiner les dépenses de la commune : les "
             "élus savent qu'ils seront interrogés, et cette seule perspective les rend plus prudents. La démocratie vit donc de ces gestes "
             "modestes, de ces lectures attentives, de ces questions posées en public. Elle se nourrit aussi du débat : accepter d'être contredit, "
             "écouter l'adversaire, reconnaître la défaite sont autant d'apprentissages que l'école et la famille doivent encourager. À l'inverse, "
             "l'indifférence, qui paraît inoffensive, laisse le champ libre aux habiles et aux ambitieux.\n"
             '\n'
             "Former des citoyens exigeants est donc la première tâche d'un État qui se veut démocratique.",
             "Ce dimanche-là, le village entier s'était rassemblé sous le grand fromager. Le vieux Adjovi se leva, ajusta son pagne et dit d'une "
             'voix lente : « Ma voix ne pèse pas plus que la vôtre, mais je ne la vendrai à personne. » Un silence respectueux suivit ; on eût dit '
             "que l'arbre lui-même retenait son souffle.",
             "Le pouvoir appartient au peuple, mais c'est au peuple de le reprendre chaque jour : une liberté que l'on ne défend pas finit toujours "
             'par changer de maître.'],
  'theme': 'La démocratie et la citoyenneté',
  'vocab': "subir : supporter passivement ; s'abstenir : refuser de voter ; monnayer : vendre contre de l'argent."},
 {'comment_axes': "1) Un portrait réaliste (étal, aube, mains durcies) ; 2) Une comparaison valorisante (précision d'une horlogère) ; 3) Un cri qui "
                  'résume une philosophie (discours direct final).',
  'comment_consigne': 'Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment le portrait de la commerçante valorise le '
                      'travail manuel.',
  'contexte': "À l'occasion de la fête du travail, le lycée propose un corpus sur la valeur du travail dans la vie humaine.",
  'discussion': '« Le travail est la source de la dignité humaine. » Dites ce que vous en pensez.',
  'discussion_c': 'Argumenter avec des exemples (chômage des jeunes, métiers informels, réussite par le travail).',
  'dissert': "« Le travail éloigne de nous trois grands maux : l'ennui, le vice et le besoin. » Commentez et discutez.",
  'dissert_plan': 'I) Le travail protège (ennui, besoin matériel) ; II) Il structure la vie morale et sociale ; III) Mais certains travaux aliènent '
                  ': précarité, exploitation.',
  'lien': "A définit la valeur du travail, B l'illustre par une vendeuse du marché, C l'énumère en une sentence de moraliste.",
  'resume': "Le travail, parfois vécu comme un fardeau, procure indépendance et fierté, tandis que l'oisiveté détruit l'estime de soi. Sa dignité "
            'dépend toutefois des conditions : salaire juste, sécurité, reconnaissance, y compris pour les métiers manuels. Une société juste doit '
            'garantir un emploi décent à chacun.',
  'textes': ["On a longtemps vu dans le travail une punition, un fardeau* que l'homme porte pour survivre. Pourtant, il est aussi ce qui donne à "
             "l'existence son poids et sa fierté. Celui qui gagne son pain à la sueur de son front ne dépend de personne et peut regarder les autres "
             "dans les yeux. À l'inverse, l'oisiveté* subie ou choisie ronge peu à peu l'estime de soi.\n"
             '\n'
             "Le travail n'est pourtant pas égal pour tous. Le jeune diplômé qui cherche en vain un emploi, l'ouvrier payé au rabais, la commerçante "
             "qui s'épuise sans couverture sociale vivent le labeur comme une épreuve plus que comme une fierté. C'est pourquoi la dignité du "
             "travail dépend des conditions dans lesquelles il s'exerce : un salaire juste, un horaire raisonnable, la sécurité et la reconnaissance "
             'du travailleur. Les métiers manuels, longtemps méprisés, méritent la même considération que les emplois de bureau, car une société ne '
             "tient que par l'ensemble de ceux qui la servent. Enfin, apprendre aux enfants le goût de l'effort, dès l'école, leur donne la "
             "meilleure des armes contre l'abattement.\n"
             '\n'
             "Les sociétés qui l'ont compris offrent à chacun la possibilité d'un emploi décent, car un travail honnête est moins une source de "
             "revenus qu'une source de dignité.",
             "Au marché de Dantokpa, Mama Séna installe son étal avant l'aube. Ses mains, durcies par trente années de labeur, trient les piments "
             "avec la précision d'une horlogère. Quand les premiers clients arrivent, elle relève la tête, sourit et lance son cri de ralliement : « "
             'Ici, le travail ne trahit jamais ! »',
             "Le travail éloigne de nous trois grands maux : l'ennui, le vice et le besoin."],
  'theme': 'Le travail et la dignité',
  'vocab': 'fardeau : charge pénible ; oisiveté : fait de ne rien faire.'},
 {'comment_axes': '1) Une image de tendresse (éprouvette-enfant) ; 2) Un dilemme (guérir ou enrichir) ; 3) Une atmosphère de conscience tourmentée '
                  '(nuit blanche, laboratoire-tribunal).',
  'comment_consigne': 'Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment le dilemme du savant est mis en scène.',
  'contexte': 'En cours de philosophie et de lettres, la classe réfléchit aux responsabilités qui accompagnent les progrès scientifiques.',
  'discussion': '« Tout ce qui est scientifiquement possible est-il moralement permis ? » Discutez.',
  'discussion_c': 'Argumenter avec des exemples (médecine, énergie nucléaire, intelligence artificielle, clonage).',
  'dissert': "« Science sans conscience n'est que ruine de l'âme. » Cette formule de Rabelais vous paraît-elle toujours juste ?",
  'dissert_plan': 'I) La science sans morale est dangereuse (armes, manipulation) ; II) La conscience encadre le progrès (éthique, lois) ; III) La '
                  'science elle-même peut nourrir la réflexion morale.',
  'lien': "A pose le problème sous forme d'essai, B le fait vivre par un cas de conscience et C le résume en une maxime célèbre.",
  'resume': "La science soigne et rapproche, mais ses découvertes peuvent servir le pire, comme l'histoire le prouve. Le savant doit répondre de "
            "leurs usages, d'où les comités d'éthique et les lois. Avec l'intelligence artificielle et la génétique, la conscience morale devient "
            'indispensable au progrès.',
  'textes': ['La science a prolongé la vie, soigné des maladies jadis mortelles et rapproché les continents. Mais chacune de ses conquêtes ouvre '
             "aussi une porte inquiétante : la découverte de l'atome a donné la centrale comme la bombe, et la génétique ravive le rêve d'un homme "
             'fabriqué à sa guise. Le savant ne peut plus se retrancher* derrière la seule curiosité. Puisque ses trouvailles modifient la vie de '
             'tous, il doit répondre de leurs usages.\n'
             '\n'
             "L'histoire offre des leçons sévères. Des médicaments mis trop vite sur le marché ont provoqué des drames ; des usines mal contrôlées "
             "ont empoisonné des rivières ; des armes inventées pour défendre un pays ont servi à en détruire d'autres. Chaque fois, ce ne sont pas "
             "les connaissances qui étaient en cause, mais l'usage qu'on en a fait et l'absence de garde-fous. D'où la naissance de comités "
             "d'éthique, de lois sur la recherche et de débats publics où le savant doit expliquer, justifier, accepter d'être contredit. "
             "Aujourd'hui, avec l'intelligence artificielle et les manipulations génétiques, ces questions deviennent plus pressantes encore : on ne "
             'peut plus laisser le laboratoire décider seul de ce que sera le monde de demain.\n'
             '\n'
             'La conscience morale est donc le complément indispensable du savoir ; sans elle, le progrès risque de devenir une menace* pour '
             "l'humanité.",
             "Le docteur Houngbo regardait l'éprouvette comme on regarde un enfant qui dort. La molécule qu'il tenait pouvait guérir des milliers de "
             "malades, mais aussi enrichir quelques hommes sans scrupule. Cette nuit-là, il ne ferma pas l'œil : le laboratoire, d'ordinaire si "
             'familier, lui parut soudain un tribunal.',
             "Science sans conscience n'est que ruine de l'âme."],
  'theme': 'Science et conscience',
  'vocab': "se retrancher : se mettre à l'abri ; menace : danger."},
 {'comment_axes': '1) Un renversement de situation (silence des hommes) ; 2) Une affirmation tranquille (discours direct, ton calme) ; 3) Une '
                  'comparaison puissante (tambour de guerre).',
  'comment_consigne': "Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment l'entrée du personnage impose le respect.",
  'contexte': 'Pour la journée internationale des droits des femmes, la classe étudie un corpus sur la place de la femme dans la société.',
  'discussion': "« L'avenir de l'Afrique dépend de la place faite aux femmes. » Qu'en pensez-vous ?",
  'discussion_c': 'Argumenter avec des exemples (scolarisation des filles, femmes politiques, violences, mariages précoces).',
  'dissert': "« Éduquer une fille, c'est éduquer une nation. » Cette affirmation vous semble-t-elle justifiée ?",
  'dissert_plan': "I) La fille éduquée transmet le savoir à ses enfants ; II) Elle contribue à l'économie et à la santé ; III) Mais l'éducation de "
                  'tous reste nécessaire, garçons comme filles.',
  'lien': "A analyse l'évolution de la condition féminine, B montre une femme qui s'impose, C résume l'enjeu par une formule frappante.",
  'resume': "Reléguée au foyer, la femme a toujours soutenu la société, à la campagne comme en ville. Mais beaucoup de filles quittent l'école trop "
            "tôt, ce qui prive aussi la collectivité. Il faut donc combattre mariages précoces et inégalités pour garantir l'égalité.",
  'textes': ['Pendant des siècles, la femme a été reléguée* au foyer, chargée des enfants, des champs et de la cuisine, sans voix dans les décisions '
             'du village. Cette situation a pourtant toujours été démentie par les faits : les femmes nourrissent les familles, animent les marchés '
             "et transmettent les valeurs. Aujourd'hui, elles dirigent des entreprises, enseignent, soignent et siègent dans les assemblées. Leur "
             "réussite prouve qu'aucune différence de nature ne justifie l'inégalité.\n"
             '\n'
             "Les témoignages sont nombreux. Dans nos campagnes, ce sont souvent les femmes qui se lèvent avant l'aube pour puiser l'eau, préparer "
             'les repas, travailler aux champs, puis vendre les produits au marché, avant de veiller encore sur les enfants. Dans les villes, elles '
             "fondent des coopératives, dirigent des écoles, défendent des clients devant les tribunaux. Pourtant, bien des filles quittent l'école "
             "trop tôt, mariées avant l'âge ou retenues à la maison pour aider leur mère. Chaque année d'études perdue est une chance perdue pour "
             'elles, mais aussi pour toute la collectivité, car une femme instruite protège mieux la santé de ses enfants et participe davantage à '
             'la vie économique de son pays.\n'
             '\n'
             "Il reste à faire tomber les derniers obstacles : l'accès à l'instruction, la lutte contre les mariages précoces et le partage "
             'équitable* des responsabilités.',
             "Quand Aïcha entra dans la salle du conseil, les hommes cessèrent de parler. Elle posa son dossier sur la table, regarda l'assistance "
             "et dit calmement : « Messieurs, nous avons un budget à voter. » Personne ne sourit plus. La voix qui venait de s'élever avait la "
             "fermeté d'un tambour de guerre.",
             "Éduquer une fille, c'est éduquer une nation."],
  'theme': 'La femme dans la société africaine',
  'vocab': "reléguée : mise à l'écart ; équitable : juste."},
 {'comment_axes': "1) Un personnage tourné vers l'horizon (comparaison avec un juge) ; 2) Un projet précis mais fragile (papier plié) ; 3) Un "
                  'déchirement (voix de la mère / promesse de la mer).',
  'comment_consigne': "Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment le texte oppose l'attrait du départ et "
                      "l'attachement au pays.",
  'contexte': "Dans le cadre d'un débat scolaire, la classe examine les raisons et les risques de l'émigration des jeunes Africains.",
  'discussion': "« Partir ou rester : où se trouve l'avenir de la jeunesse africaine ? » Discutez.",
  'discussion_c': 'Argumenter avec des exemples (chômage, entrepreneuriat, diaspora, retour au pays).',
  'dissert': "« L'herbe n'est jamais plus verte ailleurs ; c'est la distance qui la peint. » Que pensez-vous de ce proverbe appliqué à la migration "
             '?',
  'dissert_plan': "I) L'ailleurs séduit (illusions, médias) ; II) La réalité déçoit (dangers, précarité) ; III) Construire chez soi est possible "
                  '(entrepreneuriat, politiques publiques).',
  'lien': "A expose les causes et les risques, B montre l'hésitation d'un candidat au départ, C met en doute l'illusion de l'ailleurs.",
  'resume': "Chômage et rêve d'abondance poussent les jeunes à émigrer malgré le désert, la mer et la précarité, qui ruinent parfois leurs familles. "
            "L'espoir de mieux vivre reste légitime. Retenir la jeunesse suppose de lui offrir chez elle emploi, formation et confiance.",
  'textes': ["Chaque année, des milliers de jeunes quittent leur pays, attirés par l'idée d'un ailleurs où tout serait possible. Le chômage, le "
             "manque de perspectives et les images d'abondance qui circulent sur les écrans nourrissent ce rêve. Mais la route est semée d'embûches* "
             ": désert, mer, exploitation par des passeurs sans scrupule. Beaucoup n'arrivent jamais, et ceux qui parviennent à destination "
             "découvrent parfois la précarité et l'indifférence.\n"
             '\n'
             'Les récits de ceux qui sont revenus sont éloquents. Certains racontent les nuits passées dans le désert sans eau, les rackets aux '
             "frontières, les embarcations surchargées qui chavirent au large. D'autres décrivent l'accueil glacial d'un pays où l'on n'a ni "
             "papiers, ni travail, ni famille, et où l'on accepte des emplois que personne ne veut plus faire. Les familles, qui ont parfois vendu "
             'un champ ou un troupeau pour payer le voyage, se retrouvent alors endettées et sans nouvelles. Ces drames ne doivent cependant pas '
             "faire oublier que la migration est aussi une espérance légitime : celle d'apprendre, de gagner dignement sa vie et d'aider les siens "
             'restés au pays.\n'
             '\n'
             "Retenir la jeunesse suppose donc de lui offrir chez elle des raisons d'espérer : un emploi, une formation et la confiance en l'avenir.",
             "Sur la plage de Lomé, Kodjo regardait l'horizon comme on interroge un juge. Dans sa poche, le papier plié où il avait noté l'adresse "
             "d'un cousin lointain. Derrière lui, la voix de sa mère l'appelait pour le repas ; devant lui, la mer promettait tout et ne "
             'garantissait rien.',
             "L'herbe n'est jamais plus verte ailleurs ; c'est la distance qui la peint."],
  'theme': 'La jeunesse et la migration',
  'vocab': 'embûches : difficultés, pièges.'},
 {'comment_axes': "1) Deux générations en contraste (kora / téléphone) ; 2) Le pouvoir de la musique (note qui s'élève) ; 3) La reconnaissance "
                  'finale (personnification de la musique).',
  'comment_consigne': 'Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment la scène réconcilie deux mondes.',
  'contexte': "Dans le cadre du cours de lettres, la classe s'interroge sur la place des traditions dans une société qui se modernise.",
  'discussion': '« Faut-il choisir entre tradition et modernité ? » Dites ce que vous en pensez.',
  'discussion_c': 'Argumenter avec des exemples (langues, vêtements, cérémonies, technologie).',
  'dissert': '« Un arbre sans racines ne porte pas de fruits, mais une racine sans feuilles ne voit pas le soleil. » Discutez.',
  'dissert_plan': "I) Les racines nourrissent l'identité ; II) Les feuilles ouvrent à l'avenir ; III) Entre les deux : un équilibre à construire.",
  'lien': 'A pose le dilemme, B le met en scène dans une cour familiale, C le résume dans une image végétale.',
  'resume': 'Entre coutumes ancestrales et modernité, une tradition figée meurt et une modernité sans racines déracine. Des artisans et des '
            "guérisseurs montrent qu'on peut innover sans trahir, mais certaines pratiques blessantes ne se défendent pas. Il faut trier l'héritage.",
  'textes': ["Les sociétés africaines vivent aujourd'hui entre deux rives : celle des coutumes héritées des ancêtres et celle d'une modernité qui "
             "s'impose par l'école, la ville et les écrans. Certains y voient une menace, d'autres une chance. En vérité, une tradition qui refuse "
             "de se renouveler meurt d'immobilisme*, mais une modernité qui rejette toute racine devient un déracinement*.\n"
             '\n'
             'Les exemples de réussite ne manquent pas. Des artisans modernisent la teinture et le tissage pour séduire une clientèle nouvelle sans '
             'trahir leurs motifs ancestraux ; des guérisseurs travaillent aux côtés des médecins pour mieux soigner ; des cérémonies anciennes se '
             "transmettent désormais sur les réseaux sociaux et touchent des jeunes qui les ignoraient. À l'inverse, certaines pratiques, comme "
             "l'excision ou les mariages forcés, blessent les personnes et ne peuvent être défendues au nom de la coutume. La tradition n'est donc "
             "pas un bloc : c'est un héritage que chaque génération trie, enrichit et transmet à son tour, en lui donnant un sens pour son temps.\n"
             '\n'
             "La sagesse consiste à choisir dans l'héritage ce qui élève l'homme, à abandonner ce qui l'avilit et à accueillir du neuf ce qui le "
             'libère.',
             'Dans la cour, le vieux griot accordait sa kora tandis que son petit-fils, casque aux oreilles, pianotait sur son téléphone. Quand la '
             "première note s'éleva, le garçon leva la tête. Il retira un écouteur, puis l'autre, et resta longtemps immobile, comme si la musique "
             'venait de le reconnaître.',
             'Un arbre sans racines ne porte pas de fruits, mais une racine sans feuilles ne voit pas le soleil.'],
  'theme': 'Tradition et modernité',
  'vocab': 'immobilisme : refus de changer ; déracinement : perte de ses origines.'},
 {'comment_axes': '1) Un décor de ruines (murs noircis, maison absente) ; 2) Une enfant au regard grave (poupée, silence) ; 3) Une écriture sobre '
                  'qui touche (absence de pathos).',
  'comment_consigne': "Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment le texte exprime la souffrance de l'enfance "
                      'par la sobriété.',
  'contexte': 'Dans le cadre de la journée de la paix, le lycée étudie un corpus sur les ravages de la guerre et le prix de la paix.',
  'discussion': "« La paix est l'affaire de tous. » Dites ce que vous en pensez.",
  'discussion_c': 'Argumenter avec des exemples (conflits récents, médiation, réconciliation, rôle des organisations).',
  'dissert': "« On ne gagne jamais une guerre : on perd seulement moins que l'adversaire. » Commentez et discutez.",
  'dissert_plan': "I) La guerre fait des pertes de part et d'autre ; II) Les victoires militaires ne règlent pas tout ; III) Seule la paix construit "
                  'un vrai gain.',
  'lien': "A définit la paix véritable, B en montre l'envers par une image d'enfance, C résume l'absurdité de la guerre.",
  'resume': 'La guerre fait des morts, des réfugiés et des enfants soldats, et ses blessures morales durent plus que les ruines. Commissions de '
            'vérité, tribunaux et médiations aident à surmonter la rancune. La paix durable suppose justice, dialogue et renoncement à la vengeance.',
  'textes': ["La guerre ne détruit pas seulement des villes ; elle fracture les familles, brise l'enfance et laisse derrière elle une mémoire "
             "blessée. Les armes se taisent un jour, mais la haine, elle, peut survivre des générations. C'est pourquoi la paix ne saurait se "
             "réduire à l'absence de combats : elle exige la justice, le dialogue et le respect de l'autre.\n"
             '\n'
             'Les chiffres, déjà, glacent : des centaines de milliers de morts, des millions de réfugiés, des écoles et des hôpitaux détruits. Mais '
             "les chiffres ne disent pas le plus important : les nuits sans sommeil, la peur au moindre bruit, les enfants soldats qui n'auront "
             "jamais connu l'enfance. Après le conflit, la reconstruction matérielle ne prend que quelques années ; celle des esprits peut en "
             'prendre des dizaines. Les commissions de vérité, les tribunaux, les rites de réconciliation, les médiations conduites par des anciens '
             "ou des églises montrent qu'il est possible de surmonter la rancune sans oublier les victimes. La paix durable naît de ces gestes "
             "patients, jamais d'un simple traité signé à la hâte.\n"
             '\n'
             'Construire la paix est un travail de longue haleine*, plus difficile que faire la guerre, car il demande à chacun de renoncer à la '
             'vengeance* pour préférer la réconciliation.',
             "Après les combats, le village n'était plus qu'une rangée de murs noircis. Assise sur un seuil sans maison, une petite fille serrait "
             'contre elle une poupée de chiffon. Elle ne pleurait pas : elle regardait le ciel avec cette gravité des enfants qui ont trop vite '
             'appris ce que les adultes préfèrent oublier.',
             "On ne gagne jamais une guerre : on perd seulement moins que l'adversaire."],
  'theme': 'La guerre et la paix',
  'vocab': 'de longue haleine : qui demande beaucoup de temps ; vengeance : fait de rendre le mal pour le mal.'},
 {'comment_axes': '1) Une scène de tentative (enveloppe, geste anodin) ; 2) Un refus ferme (discours direct, antithèse dossiers/consciences) ; 3) Un '
                  'retournement (rougeur du corrupteur).',
  'comment_consigne': "Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment la scène célèbre l'intégrité d'un agent.",
  'contexte': "Dans le cadre du cours d'éducation civique et morale, la classe étudie un corpus sur les dangers de la corruption.",
  'discussion': "« Chacun de nous a sa part de responsabilité dans la corruption. » Qu'en pensez-vous ?",
  'discussion_c': 'Argumenter avec des exemples (marchés publics, concours, justice, rôle de la presse).',
  'dissert': '« Le pouvoir corrompt ; le pouvoir absolu corrompt absolument. » Discutez cette affirmation de Lord Acton.',
  'dissert_plan': "I) Le pouvoir attire la tentation (impunité, enrichissement) ; II) Le pouvoir absolu n'est pas contrôlé ; III) Les "
                  "contre-pouvoirs et l'éthique limitent le mal.",
  'lien': 'A analyse les effets de la corruption, B montre une conscience qui résiste, C énonce la loi du pouvoir.',
  'resume': "La corruption sous toutes ses formes ruine l'économie, décourage les honnêtes gens et creuse les inégalités. Pour la réduire, il faut "
            "transparence, contrôle, sanctions réelles et protection des lanceurs d'alerte. Mais l'éducation à l'honnêteté dès l'enfance reste "
            'décisive.',
  'textes': ["La corruption est un cancer silencieux : elle ronge l'économie, décourage les honnêtes gens et détourne vers quelques poches l'argent "
             "destiné à tous. Quand l'école manque de livres parce qu'un marché a été surfacturé*, c'est l'avenir d'une génération qui est volé. Les "
             "corrupteurs ne sont pas seuls en cause : chaque citoyen qui « arrose » un agent pour obtenir un passe-droit* entretient le mal qu'il "
             'dénonce.\n'
             '\n'
             'Les formes de la corruption sont multiples : pots-de-vin pour obtenir un permis, notes vendues dans les concours, faux certificats '
             'médicaux, marchés publics attribués aux amis du pouvoir. Chacune semble minime vue de près, mais leur accumulation décourage les '
             'entrepreneurs honnêtes, éloigne les investisseurs et creuse les inégalités. Les pays qui ont réussi à la réduire ont généralement '
             "combiné plusieurs moyens : publication des budgets, contrôle des marchés, protection des lanceurs d'alerte, sanctions réelles contre "
             "les coupables, quel que soit leur rang. Mais rien ne remplace l'éducation : un enfant à qui l'on apprend à refuser la triche à l'école "
             'sera plus tard un citoyen difficile à acheter.\n'
             '\n'
             'Combattre ce fléau suppose des lois sévères, une justice indépendante, mais aussi un sursaut de conscience individuelle.',
             "Dans le couloir de l'administration, l'homme au costume trop neuf tendit une enveloppe d'un geste qui se voulait anodin. Le "
             'fonctionnaire la regarda longuement, puis la repoussa du bout des doigts : « Ici, monsieur, on ne vend ni les dossiers ni les '
             'consciences. » Le visiteur rougit comme un enfant surpris.',
             'Le pouvoir corrompt ; le pouvoir absolu corrompt absolument.'],
  'theme': 'Le pouvoir et la corruption',
  'vocab': 'surfacturé : facturé à un prix trop élevé ; passe-droit : faveur contraire aux règles.'},
 {'comment_axes': '1) Un décor symbolique (lampe, cercle de lumière) ; 2) Une menace diffuse (nuit qui épie) ; 3) Un courage affirmé (signature sans '
                  'trembler).',
  'comment_consigne': 'Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment le texte exprime le courage du journaliste.',
  'contexte': "En l'honneur de la journée de la liberté de la presse, la classe étudie le rôle de l'information dans une démocratie.",
  'discussion': '« Une démocratie sans presse libre est-elle encore une démocratie ? » Discutez.',
  'discussion_c': 'Argumenter avec des exemples (censure, réseaux sociaux, fake news, journalistes menacés).',
  'dissert': '« La vérité est une lumière que le pouvoir voudrait éteindre et que la presse doit rallumer chaque matin. » Commentez et discutez.',
  'dissert_plan': 'I) La presse éclaire (information, enquête) ; II) Le pouvoir cherche à la contrôler ; III) La presse doit être responsable '
                  '(déontologie).',
  'lien': "A définit le rôle de la presse, B illustre le courage d'un journaliste, C file la métaphore de la lumière.",
  'resume': 'La presse libre révèle les abus et informe les citoyens, ce qui expose journalistes et médias aux menaces. Les réseaux sociaux donnent '
            'à chacun le pouvoir de publier mais aussi de tromper. La presse doit donc vérifier les faits, et chacun doit apprendre à croiser les '
            'sources.',
  'textes': ["Une presse libre est l'œil des citoyens sur ceux qui gouvernent. Elle révèle les abus, donne la parole aux sans-voix et permet à "
             "chacun de se forger une opinion. C'est pourquoi les pouvoirs autoritaires cherchent à la museler* : en supprimant le journal, ils "
             'croient supprimer le problème. Mais la liberté de la presse impose aussi des devoirs : vérifier les faits, respecter les personnes, '
             'refuser la rumeur*.\n'
             '\n'
             "L'histoire récente en fournit la preuve. Des enquêtes de journalistes ont révélé des détournements de fonds, forcé des ministres à "
             'démissionner et mis fin à des abus que tout le monde murmurait sans oser les dire. Ces succès ont un prix : des reporters sont '
             "emprisonnés, menacés ou réduits au silence, des radios sont fermées, des sites bloqués en période d'élection. Dans le même temps, la "
             'multiplication des réseaux sociaux a donné à chacun le pouvoir de publier, mais aussi celui de tromper : une rumeur partagée mille '
             "fois devient, aux yeux de beaucoup, une vérité. L'éducation aux médias, qui apprend à croiser les sources et à douter avant de croire, "
             'est donc devenue une compétence civique.\n'
             '\n'
             "À l'heure des réseaux sociaux, où la fausse information circule plus vite que la vérité, le journaliste honnête est plus nécessaire "
             'que jamais.',
             'Dans la petite salle de rédaction, la lampe du bureau jetait un cercle de lumière sur la feuille. Ayité relut son article une dernière '
             'fois. Dehors, la nuit semblait épier les fenêtres. Il savait ce que ces lignes pouvaient lui coûter ; pourtant sa main, sans trembler, '
             'signa de son vrai nom.',
             'La vérité est une lumière que le pouvoir voudrait éteindre et que la presse doit rallumer chaque matin.'],
  'theme': 'La liberté de la presse',
  'vocab': 'museler : empêcher de parler ; rumeur : bruit non vérifié.'},
 {'comment_axes': "1) Une scène d'isolement (quatre écrans, silence) ; 2) L'arrivée de la grand-mère (plat fumant, geste simple) ; 3) Une remarque "
                  'finale paradoxale (là sans y être).',
  'comment_consigne': "Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment le texte dénonce l'isolement dans la présence.",
  'contexte': "Dans le cadre d'un débat sur le numérique, la classe réfléchit aux effets des écrans sur les relations entre les hommes.",
  'discussion': '« Les réseaux sociaux rapprochent-ils vraiment les hommes ? » Dites ce que vous en pensez.',
  'discussion_c': 'Argumenter avec des exemples (repas en famille, cyberharcèlement, travail à distance, solidarité en ligne).',
  'dissert': '« Le téléphone rapproche ceux qui sont loin, mais éloigne ceux qui sont près. » Discutez.',
  'dissert_plan': "I) Le numérique rapproche (distance, information) ; II) Il isole (présence virtuelle, dépendance) ; III) L'usage raisonné le met "
                  'au service des liens.',
  'lien': 'A analyse le paradoxe, B le montre par une scène familiale, C le condense en une antithèse.',
  'resume': 'Connectés plus que jamais, les hommes sont pourtant plus seuls : écrans, fatigue et cyberharcèlement abîment les relations. La '
            "technologie apporte aussi des bienfaits, car elle amplifie nos choix. Moments sans écran et éducation numérique permettent d'en régler "
            "l'usage.",
  'textes': ["Jamais les hommes n'ont été aussi connectés, et pourtant jamais ils n'ont paru aussi seuls. Les messageries abolissent les distances, "
             "mais elles risquent de remplacer le regard par l'écran et la conversation par le message. On compte ses amis en « abonnés* », on "
             "mesure sa valeur en « mentions j'aime ». Les familles réunies autour d'un repas consultent chacune son téléphone. La technologie n'est "
             'pas coupable : elle est un outil.\n'
             '\n'
             'Les effets de cet usage excessif sont désormais mesurés : fatigue, troubles du sommeil, baisse de la concentration chez les élèves, '
             "cyberharcèlement qui transforme parfois la cour de récréation en arène permanente. Pourtant, on aurait tort d'ignorer les bienfaits : "
             'un étudiant éloigné suit un cours à distance, une famille dispersée garde le lien par la vidéo, une collecte lancée en ligne sauve un '
             "malade. La technologie n'est ni bonne ni mauvaise en soi ; elle amplifie ce que nous en faisons. Instaurer des moments sans écran, "
             'aider les plus jeunes à comprendre les mécanismes qui les captivent, apprendre à écouter celui qui parle sont des remèdes simples, à '
             'la portée de chacun.\n'
             '\n'
             "Il appartient à chacun d'en régler l'usage* afin qu'elle serve la rencontre au lieu de la remplacer.",
             'Au salon, quatre têtes étaient penchées sur quatre écrans. Seul le ventilateur troublait le silence. Quand la grand-mère entra avec le '
             'plat de riz fumant, personne ne leva les yeux. Elle posa le plat, soupira et dit doucement : « Je vois que vous êtes tous là… sans y '
             'être. »',
             'Le téléphone rapproche ceux qui sont loin, mais éloigne ceux qui sont près.'],
  'theme': 'Technologie et relations humaines',
  'vocab': "abonnés : personnes qui suivent un compte ; usage : manière de s'en servir."},
 {'comment_axes': '1) Un cadre propice (chambre, bougie) ; 2) Un héritage sensible (cahiers, odeur du temps) ; 3) Une métaphore révélatrice (la '
                  'maison pleine).',
  'comment_consigne': "Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment la scène exprime la naissance d'une vocation.",
  'contexte': "Dans le cadre de l'étude des œuvres, la classe réfléchit à la mission de l'écrivain dans la sauvegarde de la mémoire collective.",
  'discussion': "« L'écrivain est-il le gardien de la mémoire d'un peuple ? » Discutez.",
  'discussion_c': 'Argumenter avec des exemples (littérature orale, romans historiques, témoignages, archives).',
  'dissert': "« Quand un vieillard meurt, c'est une bibliothèque qui brûle. » Commentez ce propos d'Amadou Hampâté Bâ et discutez-le.",
  'dissert_plan': "I) La mémoire orale est fragile ; II) L'écriture la conserve ; III) Elle doit être complétée par la transmission vivante.",
  'lien': "A définit le rôle de l'écrivain, B met en scène une vocation, C résume l'enjeu par une métaphore célèbre.",
  'resume': "Les peuples oublient ce qui n'est pas écrit. L'écrivain, héritier du griot, conserve ce qui a été et imagine ce qui pourrait être, en "
            "donnant la parole aux humbles. Il a besoin d'éditeurs, de bibliothèques et de lecteurs, sans quoi la mémoire se fragilise.",
  'textes': ["Les peuples oublient vite ce qu'ils n'ont pas écrit. Les griots, jadis, portaient dans leur voix les généalogies et les victoires ; "
             "quand ils meurent, c'est une bibliothèque qui brûle. L'écrivain prolonge cette mission : il fixe* sur le papier les joies et les "
             "blessures d'une société, afin que les générations futures y trouvent des repères. Il ne se contente pas de raconter ; il interroge, "
             'dénonce et ravive la mémoire.\n'
             '\n'
             "Les œuvres qui ont marqué l'Afrique le montrent : récits d'épopée, romans de la colonisation, témoignages des luttes pour "
             "l'indépendance, textes d'aujourd'hui qui dénoncent la corruption ou célèbrent la vie ordinaire. Chacune de ces œuvres conserve une "
             "manière de sentir, de parler et de résister qui serait perdue sans elle. L'écrivain a ainsi un rôle double : il rappelle ce qui a été "
             'et il imagine ce qui pourrait être. Cependant, il ne peut remplir cette mission seul : il lui faut des éditeurs, des bibliothèques, '
             'des écoles qui font lire, et un public prêt à se laisser interroger. Quand ces conditions manquent, la mémoire se fragilise et les '
             'peuples perdent le fil de leur propre histoire.\n'
             '\n'
             "Sans lui, l'histoire resterait celle des vainqueurs et les humbles disparaîtraient sans laisser de traces*.",
             'Dans la petite chambre éclairée par une bougie, le jeune écrivain relisait les cahiers de son grand-père. Chaque ligne exhalait '
             "l'odeur de la poussière et du temps. Il comprit alors que ces pages, que personne n'avait jamais lues, étaient une maison pleine, et "
             "que son devoir était d'en ouvrir les portes.",
             "Quand un vieillard meurt, c'est une bibliothèque qui brûle."],
  'theme': "L'écrivain et la mémoire",
  'vocab': 'fixe : conserve durablement ; traces : marques laissées.'},
 {'comment_axes': '1) Un malheur soudain (pluie, toit emporté) ; 2) Une entraide spontanée (énumération des gestes) ; 3) Une émotion finale (larmes, '
                  'silence des mots).',
  'comment_consigne': 'Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment la scène célèbre la solidarité spontanée.',
  'contexte': "Dans le cadre d'une campagne de solidarité, la classe étudie un corpus sur la valeur de l'entraide.",
  'discussion': '« La solidarité suffit-elle à résoudre la pauvreté ? » Dites ce que vous en pensez.',
  'discussion_c': 'Argumenter avec des exemples (tontines, catastrophes naturelles, ONG, impôts, aides publiques).',
  'dissert': '« Seul, on va plus vite ; ensemble, on va plus loin. » Discutez ce proverbe.',
  'dissert_plan': 'I) Seul : rapidité, autonomie ; II) Ensemble : durée, force, entraide ; III) Un équilibre entre initiative personnelle et action '
                  'collective.',
  'lien': 'A analyse les formes de la solidarité, B en donne un exemple villageois, C la résume dans un proverbe.',
  'resume': 'Tontines, entraide des voisins et soutien scolaire montrent que la solidarité renforce le lien social. Mais elle dépend de la '
            "générosité du moment et ne remplace ni la santé publique, ni l'école, ni les aides régulières. Elle doit unir geste immédiat et "
            'engagement durable.',
  'textes': ['La solidarité est la plus ancienne des assurances : bien avant les institutions, les hommes se sont entraidés pour bâtir une case, '
             "récolter un champ ou soigner un malade. Ce réflexe ne disparaît pas avec la modernité ; il prend d'autres formes, tontines*, "
             "associations, collectes en ligne. Pourtant, une société qui laisse à la charité le soin de réparer les injustices s'expose* à "
             "l'indifférence : donner un jour ne dispense pas de bâtir des politiques durables.\n"
             '\n'
             "Les occasions de la pratiquer sont partout. Dans les quartiers, des tontines permettent à chacun de financer un projet qu'il n'aurait "
             'jamais réalisé seul ; lors des inondations, des voisins hébergent les familles sinistrées ; dans les écoles, des élèves aident leurs '
             "camarades en difficulté à rattraper leurs retards. Ces gestes renforcent le lien social et montrent que la pauvreté n'est pas "
             "seulement un manque d'argent, mais aussi un manque de relations. Toutefois, la solidarité spontanée a ses limites : elle dépend de la "
             'générosité du moment, elle ne peut remplacer un système de santé accessible, des écoles publiques de qualité ni des aides régulières '
             'pour les plus fragiles.\n'
             '\n'
             "La véritable solidarité unit le geste immédiat et l'engagement à long terme.",
             "La pluie avait emporté le toit de la veuve Amavi. Dès l'aube, les voisins arrivèrent : l'un avec des tôles, l'autre avec des clous, "
             "les enfants avec des seaux. Personne n'avait été appelé ; personne ne demanda rien. Le soir, la maison était refaite et la veuve "
             'pleurait sans pouvoir dire merci.',
             'Seul, on va plus vite ; ensemble, on va plus loin.'],
  'theme': 'La solidarité',
  'vocab': "tontines : associations d'épargne mutuelle ; s'expose : prend le risque."},
 {'comment_axes': "1) Un paysage dévasté (cicatrice de souches) ; 2) Une parole de sagesse (reproche aux pères et aux fils) ; 3) Un signe d'espoir "
                  '(enfant plantant un arbre).',
  'comment_consigne': "Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment le texte unit la déploration et l'espoir.",
  'contexte': "À l'occasion de la journée mondiale de l'environnement, la classe étudie les enjeux du développement durable.",
  'discussion': "« Protéger l'environnement est-il un devoir ou un luxe pour les pays pauvres ? » Discutez.",
  'discussion_c': 'Argumenter avec des exemples (déforestation, déchets plastiques, reboisement, énergies solaires).',
  'dissert': "« La terre ne nous appartient pas : nous l'empruntons à nos enfants. » Commentez et discutez cette maxime.",
  'dissert_plan': 'I) La terre est un bien commun ; II) Nos actes la menacent ; III) Chacun peut agir (individus, États, écoles).',
  'lien': "A expose les principes du développement durable, B l'incarne dans un village, C le résume dans une maxime.",
  'resume': 'Déchets, pluies déréglées et forêts coupées montrent la dégradation de la terre léguée à nos enfants. Des initiatives locales '
            'encourageantes existent, mais États, entreprises et citoyens doivent chacun agir. Le développement durable exige énergies propres et '
            'consommation raisonnée.',
  'textes': ['Nous avons emprunté la terre à nos enfants, et nous la leur rendons dégradée*. Déforestation, plastiques, sécheresses : les signes '
             "d'un dérèglement se multiplient. Le développement durable propose de répondre aux besoins du présent sans compromettre ceux des "
             "générations futures. Il ne s'oppose pas au progrès : il l'oriente vers des énergies propres, une agriculture respectueuse des sols et "
             'une consommation raisonnée.\n'
             '\n'
             'Les conséquences se voient déjà : des pluies qui arrivent trop tôt ou trop tard dans les campagnes, des côtes qui reculent devant '
             "l'océan, des villes étouffées par les déchets plastiques, des rivières asséchées par la coupe des forêts. Face à cela, des initiatives "
             "encourageantes apparaissent : des jeunes qui plantent des milliers d'arbres, des villages qui équipent leurs maisons de panneaux "
             'solaires, des écoles qui trient leurs déchets et fabriquent du compost. Ces actions locales pèsent peu isolément ; réunies, elles '
             'changent des paysages. Il revient aux États de fixer des règles claires, aux entreprises de réduire leur empreinte et aux citoyens de '
             'modifier leurs habitudes : chacun détient une part de la solution.\n'
             '\n'
             "Mais il demande aussi un changement de mentalité : tant que chacun jettera son sachet par la fenêtre en attendant que l'État nettoie, "
             "la planète continuera de payer l'addition*.",
             "À l'orée du village, la forêt sacrée n'était plus qu'une cicatrice de souches. Le vieux chef posa la main sur l'une d'elles, comme on "
             "tâte le front d'un malade. « Nos pères ont planté pour nous, murmura-t-il, et nous avons coupé pour oublier. » Au loin, un enfant "
             'plantait déjà un jeune arbre.',
             "La terre ne nous appartient pas : nous l'empruntons à nos enfants."],
  'theme': 'Développement durable et environnement',
  'vocab': "dégradée : abîmée ; payer l'addition : supporter les conséquences."},
 {'comment_axes': '1) Une attente anxieuse (père qui lit, Sènami qui hésite) ; 2) Un aveu direct (discours direct bref) ; 3) Un silence éloquent '
                  '(journal replié, grillons).',
  'comment_consigne': "Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment la tension d'un aveu est rendue sensible.",
  'contexte': "Dans le cadre de l'étude des textes sur la famille, la classe réfléchit à la place du choix personnel dans le mariage.",
  'discussion': "« Faut-il épouser la personne qu'on aime ou celle que la famille choisit ? » Discutez.",
  'discussion_c': 'Argumenter avec des exemples (mariage forcé, dot, rôle des parents, divorce).',
  'dissert': "« Le mariage est une maison dont l'amour est le toit, mais dont le respect forme les murs. » Commentez et discutez.",
  'dissert_plan': "I) L'amour fonde l'union ; II) Le respect la rend durable ; III) La famille et la société en sont les garants.",
  'lien': "A étudie l'évolution des mentalités, B en donne une scène familiale, C résume les conditions d'une union durable.",
  'resume': "Longtemps imposé par les familles, le mariage devient un choix personnel qui crée des tensions. Unions arrangées et mariages d'amour "
            "ont chacun leurs réussites et leurs échecs. L'essentiel est un engagement réfléchi, fondé sur le libre accord des époux et l'appui des "
            'familles.',
  'textes': ["Dans bien des sociétés, le mariage fut longtemps une alliance entre deux familles plus qu'une union entre deux personnes. Les parents "
             "choisissaient, les époux obéissaient. Aujourd'hui, les jeunes revendiquent le droit de choisir leur compagnon ou leur compagne par "
             'amour. Ce changement ne va pas sans heurts* : les anciens redoutent une perte des repères, les jeunes un retour de la contrainte. '
             "Pourtant, l'amour sans la sagesse est un feu de paille, et la tradition sans le consentement une prison.\n"
             '\n'
             'Les témoignages divergent. Certains couples unis par leurs familles ont construit des foyers harmonieux, soutenus par la confiance des '
             "deux clans ; d'autres souffrent en silence d'une union qu'ils n'ont jamais voulue. À l'inverse, des mariages d'amour ont vite tourné "
             'court, faute de patience, de moyens ou de compréhension mutuelle. Les divorces augmentent dans les villes, tandis que, dans les '
             "villages, la pression des anciens demeure forte. Ce qui compte, au fond, c'est la qualité de l'engagement : se connaître avant de se "
             'promettre, se parler franchement, respecter les différences et traverser ensemble les épreuves. Les familles gagnent à accompagner ce '
             "choix plutôt qu'à l'imposer.\n"
             '\n'
             'Un mariage solide repose sur le libre accord des époux et sur le soutien des deux familles.',
             "Ce soir-là, sous la véranda, Sènami attendait que son père cesse de lire pour lui parler. Quand il leva enfin les yeux, elle dit d'une "
             "traite : « Papa, j'ai rencontré quelqu'un. » Le vieil homme replia lentement son journal. Dans le silence, on entendit les grillons "
             'compter les secondes.',
             "Le mariage est une maison dont l'amour est le toit, mais dont le respect forme les murs."],
  'theme': "L'amour et le mariage",
  'vocab': 'heurts : conflits, désaccords.'},
 {'comment_axes': '1) Un homme intimidé (mains, chapeau) ; 2) Une parole simple et digne (discours direct) ; 3) Un silence qui accuse (tombée du '
                  'silence sur les bancs).',
  'comment_consigne': "Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment le texte révèle l'inégalité devant la justice.",
  'contexte': "Dans le cadre du cours d'éducation civique, la classe étudie l'idée de justice et ses exigences concrètes.",
  'discussion': '« Tous les citoyens sont-ils égaux devant la justice ? » Dites ce que vous en pensez.',
  'discussion_c': "Argumenter avec des exemples (accès à l'avocat, lenteur des procès, indépendance des juges).",
  'dissert': '« Rendre à chacun ce qui lui est dû, voilà tout le secret de la justice. » Commentez et discutez.',
  'dissert_plan': "I) La justice, c'est l'égalité des droits ; II) Elle est limitée par les pouvoirs et les moyens ; III) Elle se construit par des "
                  "réformes et l'éducation civique.",
  'lien': 'A définit la justice, B montre un citoyen modeste face au tribunal, C la condense en une formule.',
  'resume': "La justice doit rendre à chacun son dû, mais elle souffre de lenteur, de frais élevés et de pressions. L'indépendance des juges et des "
            "tribunaux de proximité garantissent l'accès au droit. Sans confiance dans la justice, la vengeance privée s'impose.",
  'textes': ["La justice n'est pas seulement un tribunal ; c'est d'abord une idée : celle que chacun doit recevoir ce qui lui est dû, sans égard à "
             "sa fortune* ou à son nom. Dans la réalité, elle se heurte à la lenteur des procédures, à l'inégalité des moyens et parfois à la "
             "pression des puissants. Un pays où le riche achète son acquittement* et où le pauvre est condamné faute d'avocat cesse d'être un État "
             'de droit.\n'
             '\n'
             'Les exemples de dysfonctionnement sont nombreux : détentions préventives qui durent des années, dossiers perdus, audiences renvoyées '
             "sans fin, frais de procédure inabordables pour les plus pauvres. À l'inverse, certains pays ont mis en place des tribunaux de "
             "proximité, des juges itinérants et une aide juridictionnelle qui permettent à tous de faire valoir leurs droits. L'indépendance des "
             'magistrats est la condition de tout le reste : un juge qui craint pour sa carrière ou qui attend une récompense ne peut rendre un '
             'verdict impartial. La confiance des citoyens dans la justice est un bien précieux ; une fois perdue, elle ouvre la porte à la '
             'vengeance privée et à la violence.\n'
             '\n'
             'Rendre la justice accessible, indépendante et rapide est donc le premier devoir de ceux qui gouvernent.',
             "Dans la salle d'audience, le vieux paysan, les mains serrées sur son chapeau, écoutait des mots qu'il ne comprenait pas. Quand le juge "
             "lui demanda s'il avait quelque chose à ajouter, il murmura : « Monsieur, je voulais seulement que ma parole compte autant que la leur. "
             '» Un silence lourd tomba sur les bancs.',
             'Rendre à chacun ce qui lui est dû, voilà tout le secret de la justice.'],
  'theme': "La justice et l'égalité",
  'vocab': 'fortune : richesse ; acquittement : décision déclarant un accusé non coupable.'},
 {'comment_axes': '1) Un père calme (ne criait jamais) ; 2) Une image parlante (graine, arbre) ; 3) Un effet durable (souvenir de la phrase).',
  'comment_consigne': 'Faites un commentaire composé du Texte B. Vous montrerez, par exemple, comment le père éduque par la parole simple.',
  'contexte': "Dans le cadre de l'étude de l'éducation, la classe réfléchit au rôle des parents et de l'école dans la formation de l'enfant.",
  'discussion': "« À qui revient la première responsabilité de l'éducation d'un enfant : aux parents ou à l'école ? » Discutez.",
  'discussion_c': "Argumenter avec des exemples (autorité, dialogue, exemple parental, rôle de l'enseignant).",
  'dissert': "« On n'éduque pas par ce que l'on dit, mais par ce que l'on est. » Commentez et discutez.",
  'dissert_plan': "I) L'exemple compte plus que le discours ; II) Mais la parole explique et guide ; III) L'éducation réussie associe exemple, "
                  'parole et cadre.',
  'lien': "A définit les rôles des éducateurs, B donne un exemple de pédagogie par l'image, C résume le principe par une maxime.",
  'resume': "Éduquer, c'est allumer une flamme plutôt que remplir une tête. Parents et école se complètent, mais l'exemple quotidien compte plus que "
            'les discours. Entre sévérité et indulgence, il faut choisir la fermeté bienveillante.',
  'textes': ['Éduquer un enfant ne consiste pas à le remplir de savoirs comme on remplit une calebasse, mais à allumer en lui une flamme. Les '
             "parents donnent les premières valeurs : la politesse, l'honnêteté, le respect des aînés. L'école apporte les instruments pour "
             "comprendre le monde. Quand l'une démissionne*, l'autre ne peut tout porter. Trop de sévérité fabrique des révoltés ; trop "
             "d'indulgence* des enfants-rois.\n"
             '\n'
             "Chacun de nous se souvient d'un maître, d'un parent, d'un aîné dont une parole, un geste ou un exemple a changé sa manière de voir. Ce "
             "sont rarement les grandes leçons qui marquent, mais les attitudes quotidiennes : la patience devant l'erreur, l'honnêteté dans les "
             "petites choses, le respect de la parole donnée. Les enfants observent mieux qu'ils n'écoutent, et ils reproduisent ce qu'ils voient. "
             "Aussi les adultes ont-ils intérêt à s'interroger sur ce qu'ils transmettent sans le savoir. À l'école, l'enseignant qui arrive à "
             "l'heure, prépare ses cours et traite chacun avec équité donne un cours d'éducation civique plus efficace que mille discours.\n"
             '\n'
             "Entre ces deux écueils, l'éducateur avisé choisit la fermeté bienveillante et l'exemple, car l'enfant imite bien plus qu'il n'écoute.",
             "Le père de Komla ne criait jamais. Un matin, trouvant son fils en train de mentir, il s'assit à côté de lui et dit simplement : « Un "
             "mensonge est comme une graine : si on l'arrose, elle devient un arbre qu'on ne peut plus abattre. » Le garçon baissa les yeux ; il "
             "n'oublia jamais cette phrase.",
             "On n'éduque pas par ce que l'on dit, mais par ce que l'on est."],
  'theme': "L'éducation des enfants",
  'vocab': 'démissionne : abandonne sa responsabilité ; indulgence : trop grande tolérance.'}]


def epreuves(E):
    return construire(E, MAT, NIV, COMP, DUREE, THEMES)
