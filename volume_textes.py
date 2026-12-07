# -*- coding: utf-8 -*-
"""v2.9.38 — Volume des textes : supports de lecture et dictées PLUS LONGS (CM1, CM2), situations de mathématiques plus riches (CM),
épreuves de français et de mathématiques de la 6e à la Tle avec supports développés. Textes originaux SCOLARIS.
Appliqué par banque_textes (lectures, dictées du CEP), banque_dictees (dictées), epreuves_maths (CM) et epreuves_apc (secondaire)."""

# ------------------------------------------------------------------------------------------------ LECTURES CM1 / CM2 (150 à 250 mots)
LECTURES = {
    ("CM1", "T1"): ("Le carnet de vaccination de Bilal",
        "Une visite au centre de santé apprend à protéger sa santé.",
        "Ce matin-là, Bilal se réveille de bonne heure. Sa mère lui a promis de l'emmener au centre de santé de Kétou pour sa piqûre de rappel contre la rougeole. "
        "Le garçon n'est pas très rassuré : il se rappelle la douleur de l'an dernier. Dans la salle d'attente, une infirmière en blouse blanche appelle les enfants "
        "l'un après l'autre. Sur un grand mur, une affiche montre un enfant souriant et un calendrier de vaccins. Bilal l'examine longuement pendant que sa mère "
        "sort le carnet de santé de son sac. « Tu vois, lui explique-t-elle, chaque vaccin est noté ici avec la date. Grâce à eux, tu ne tomberas pas malade comme "
        "ton cousin l'année dernière. » Quand vient son tour, l'infirmière lui parle doucement, désinfecte son bras et lui fait la piqûre en quelques secondes. "
        "Bilal serre les dents, mais il n'a presque pas mal. Elle tamponne le carnet, y inscrit la date du prochain rendez-vous puis le félicite pour son courage. "
        "En sortant, Bilal est fier. Il décide de raconter à ses camarades que la peur est souvent pire que la piqûre.",
        [("Où Bilal doit-il aller ce matin ? Pour quelle raison ?", "Au centre de santé de Kétou, pour sa piqûre de rappel contre la rougeole."),
         ("Que montre l'affiche accrochée au mur de la salle d'attente ?", "Un enfant souriant et un calendrier de vaccins."),
         ("À quoi sert le carnet de santé, selon la mère de Bilal ?", "À noter chaque vaccin avec sa date."),
         ("Que fait l'infirmière avant et après la piqûre ?", "Elle désinfecte le bras ; elle tamponne le carnet, note la date du prochain rendez-vous et félicite l'enfant.")],
        [("Relève dans le texte un verbe du premier groupe et un verbe du troisième groupe.", "Ex. : appelle (1er groupe) ; sort, vient, serre (3e groupe)."),
         ("Écris au pluriel : « L'enfant souriant regarde l'affiche. »", "Les enfants souriants regardent l'affiche."),
         ("Donne un synonyme de « félicite » et un contraire de « rassuré ».", "complimente ; inquiet (effrayé).")],
        [("Que penses-tu de l'attitude de Bilal à la fin du texte ? Justifie.", "RP : il a surmonté sa peur ; il veut rassurer les autres."),
         ("Pourquoi faut-il conserver soigneusement le carnet de santé ?", "Pour suivre les vaccins faits et à faire.")],
        [("Raconte en cinq lignes une visite que tu as faite au centre de santé ou chez le médecin.", "RP : récit cohérent, temps du passé, 5 lignes.")]),
    ("CM1", "T2"): ("La fête des récoltes à Dassa",
        "Chaque année, les villages célèbrent la fin des récoltes.",
        "À Dassa-Zoumè, la fin de la saison des pluies annonce la fête des récoltes. Depuis plusieurs jours, les familles préparent les festivités : on pile l'igname, on "
        "brasse le sorgho, on coud de nouveaux pagnes. Le matin de la fête, les tambours résonnent avant même que le soleil ne soit levé. Les cultivateurs défilent en "
        "portant sur la tête des paniers remplis de maïs, d'ignames et d'arachides. Les enfants les suivent en chantant des airs que leurs grands-parents ont appris "
        "dans leur jeunesse. Devant la maison du chef, le doyen du village prend la parole : « Remercions la terre qui nous a nourris, et promettons de la respecter. » "
        "Puis chacun partage ce qu'il a apporté, et personne ne repart sans avoir mangé. Dans l'après-midi, les jeunes organisent des danses et des jeux. "
        "Koku, onze ans, gagne la course des sacs et reçoit un régime de bananes. Le soir, fatigué mais heureux, il s'endort en repensant à cette journée où tout le monde "
        "s'est senti uni.",
        [("Quand la fête des récoltes a-t-elle lieu à Dassa-Zoumè ?", "À la fin de la saison des pluies."),
         ("Que font les familles pour préparer la fête ?", "Elles pilent l'igname, brassent le sorgho et cousent de nouveaux pagnes."),
         ("Que dit le doyen du village ?", "Il invite à remercier la terre et à promettre de la respecter."),
         ("Que gagne Koku ? Pour quelle épreuve ?", "Un régime de bananes, à la course des sacs.")],
        [("Relève deux verbes de la phrase « Les enfants les suivent en chantant… » et donne leur infinitif.", "suivent (suivre) ; ont appris (apprendre)."),
         ("Mets au futur : « Chacun partage ce qu'il a apporté. »", "Chacun partagera ce qu'il aura apporté."),
         ("Donne le nom correspondant au verbe « récolter » et un mot de la famille de « terre ».", "la récolte ; terrain, enterrer, terrestre.")],
        [("Pourquoi cette fête est-elle importante pour le village ?", "Elle remercie la terre et rassemble tout le monde."),
         ("Aimerais-tu y participer ? Pourquoi ?", "RP : avis justifié.")],
        [("Décris en cinq lignes une fête traditionnelle de ton village ou de ton quartier.", "RP : description organisée (préparatifs, déroulement, ambiance).")]),
    ("CM1", "T3"): ("Le champ de Madame Gnonlonfoun",
        "Cultiver la terre demande de la patience et de l'organisation.",
        "Madame Gnonlonfoun cultive un champ de deux hectares à la sortie de Sakété. Chaque année, avant la première pluie, elle nettoie son terrain, brûle les herbes "
        "sèches et prépare des buttes pour les ignames. Elle se lève à cinq heures, prend sa daba et travaille jusqu'à ce que la chaleur devienne trop forte. Ses deux "
        "enfants, Rachida et Tobi, l'aident après la classe : ils arrosent les jeunes plants de tomates, arrachent les mauvaises herbes et chassent les oiseaux qui picorent "
        "le maïs. Cette année, la saison a été difficile. La pluie est arrivée tard et une partie des semis a séché. Au lieu de se décourager, Madame Gnonlonfoun a "
        "replanté sur la parcelle la plus humide, près du ruisseau. Les voisins ont admiré son courage. À la récolte, elle a pu remplir quarante sacs de maïs et "
        "vendre ses tomates au marché. Avec l'argent gagné, elle a payé les fournitures scolaires de ses enfants et acheté une brouette neuve pour la saison suivante.",
        [("Où se trouve le champ de Madame Gnonlonfoun ? Quelle est sa superficie ?", "À la sortie de Sakété ; deux hectares."),
         ("Que fait-elle avant la première pluie ?", "Elle nettoie le terrain, brûle les herbes sèches et prépare des buttes."),
         ("Comment ses enfants l'aident-ils ?", "Ils arrosent les plants, arrachent les mauvaises herbes et chassent les oiseaux."),
         ("Pourquoi la saison a-t-elle été difficile ? Que fait-elle alors ?", "La pluie est arrivée tard et des semis ont séché ; elle replante près du ruisseau.")],
        [("Relève un verbe conjugué au passé composé et un verbe à l'imparfait.", "Passé composé : a été, est arrivée, a replanté, ont admiré ; imparfait : aucun dans le texte, accepter un verbe correctement conjugué : « Elle cultivait »."),
         ("Donne la nature de « jeunes » dans « jeunes plants » et celle de « tard ».", "adjectif qualificatif ; adverbe."),
         ("Écris la phrase au futur : « Elle se lève à cinq heures. »", "Elle se lèvera à cinq heures.")],
        [("Que penses-tu du comportement de Madame Gnonlonfoun ? Justifie.", "RP : courageuse, persévérante."),
         ("À quoi lui sert l'argent gagné ?", "Aux fournitures scolaires et à une brouette neuve.")],
        [("Écris cinq lignes pour dire comment tu aides ta famille à la maison ou aux champs.", "RP : texte cohérent à la première personne.")]),
    ("CM1", "FA"): ("Le voyage de Bio vers Cotonou",
        "Un voyage est l'occasion de découvrir des paysages et des métiers.",
        "Pour la première fois, Bio quitte son village de Kandi et monte dans un car pour Cotonou. Son oncle l'accompagne et tient solidement son sac. Pendant des heures, "
        "le garçon colle son front à la vitre. Il voit passer des champs de coton, des troupeaux de bœufs conduits par des bergers peuls, puis des forêts de teck et "
        "de grands marchés au bord de la route. À Bohicon, le car s'arrête quelques minutes : des vendeuses se précipitent avec des galettes, de l'eau fraîche et des "
        "arachides grillées. Bio goûte une galette de maïs, délicieuse et encore chaude. Plus loin, il traverse le pont de Dantokpa et reste bouche bée devant la lagune "
        "et la foule des pirogues. Le bruit des klaxons l'étourdit. Son oncle lui montre le port, les camions, les grues et lui explique que beaucoup de produits "
        "voyagent d'ici vers d'autres pays. Le soir, dans la chambre de son cousin, Bio n'arrive pas à dormir : il imagine déjà tout ce qu'il racontera à son retour.",
        [("D'où part Bio ? Où va-t-il ?", "De Kandi vers Cotonou."),
         ("Qui l'accompagne ?", "Son oncle."),
         ("Cite trois choses que Bio voit pendant le voyage.", "Champs de coton, troupeaux de bœufs, forêts de teck, marchés, la lagune, le port…"),
         ("Que fait le car à Bohicon ?", "Il s'arrête quelques minutes ; des vendeuses proposent galettes, eau et arachides.")],
        [("Relève deux verbes pronominaux ou deux compléments de lieu du texte.", "se précipitent ; à Bohicon, dans la chambre… (réponse correcte au choix)."),
         ("Mets au pluriel : « Le garçon colle son front à la vitre. »", "Les garçons collent leur front à la vitre (leurs fronts)."),
         ("Donne un mot de la famille de « voyage » et le contraire de « solidement ».", "voyageur, voyager ; faiblement, mollement.")],
        [("As-tu déjà voyagé ? Que voudrais-tu découvrir ?", "RP : expérience ou souhait justifié."),
         ("Pourquoi Bio ne peut-il pas dormir ?", "Il pense à tout ce qu'il racontera.")],
        [("Raconte en cinq lignes un voyage (réel ou imaginé).", "RP : récit organisé, temps du passé.")]),

    ("CM2", "T1"): ("Le forage de Gbéroubouè",
        "Avoir de l'eau potable change la vie d'un village.",
        "Pendant longtemps, les femmes de Gbéroubouè se réveillaient avant le chant du coq pour marcher six kilomètres jusqu'au marigot. Elles revenaient épuisées, "
        "un bassin d'eau trouble sur la tête, quand le soleil était déjà haut. Beaucoup d'enfants souffraient de vers intestinaux et de diarrhées, et plusieurs filles "
        "arrivaient en retard à l'école, voire n'y allaient pas du tout. L'an dernier, grâce à un projet financé par la commune et des partenaires, un forage équipé "
        "d'une pompe solaire a été construit au centre du village. Les habitants ont élu un comité de gestion composé de cinq personnes, dont trois femmes. Chaque famille "
        "verse une petite cotisation mensuelle pour entretenir la pompe et réparer les pannes éventuelles. Les résultats ne se sont pas fait attendre : en quelques mois, "
        "les filles sont devenues ponctuelles, le centre de santé reçoit moins de malades et les femmes ont pu lancer un petit commerce de beignets. « L'eau claire, "
        "répète la présidente du comité, est notre première richesse. Il nous revient de la protéger. »",
        [("Quelle distance les femmes parcouraient-elles pour chercher l'eau ?", "Six kilomètres."),
         ("Quels maux touchaient les enfants avant le forage ?", "Des vers intestinaux et des diarrhées."),
         ("Qui gère le forage ? Comment est-il entretenu ?", "Un comité de cinq personnes ; par une cotisation mensuelle des familles."),
         ("Cite trois changements depuis la construction du forage.", "Filles ponctuelles, moins de malades, petit commerce de beignets.")],
        [("Donne la nature et la fonction de « élu » dans « Les habitants ont élu un comité ».", "« élu » est ici le participe passé du verbe élire, formant le passé composé (verbe)."),
         ("Fais l'analyse logique de la dernière phrase de la présidente.", "Proposition principale « Il nous revient » + infinitive « de la protéger »."),
         ("Mets au plus-que-parfait : « Les femmes revenaient épuisées. »", "Les femmes étaient revenues épuisées.")],
        [("Pourquoi la présidente dit-elle que l'eau claire est « la première richesse » ?", "Elle conditionne la santé, l'école et le travail."),
         ("Propose deux règles pour bien utiliser le forage.", "RP : propreté, respect des horaires, cotisation, pas de gaspillage.")],
        [("Rédige un court texte (8 lignes) pour sensibiliser ton village à la protection de l'eau.", "RP : texte argumentatif simple, au moins deux arguments.")]),
    ("CM2", "T2"): ("Le marché de Dantokpa",
        "Les grands marchés font vivre de nombreuses familles.",
        "Chaque matin, bien avant l'ouverture officielle, le marché de Dantokpa est déjà en effervescence. Les camions venus du Nord déchargent des sacs d'ignames, "
        "des régimes de bananes plantains et des caisses de tomates. Sur les étals, les vendeuses disposent avec soin leurs marchandises : pagnes éclatants, marmites en "
        "aluminium, savons parfumés, épices et poissons séchés. Les porteurs fendent la foule en criant « Attention ! » et déplacent des charges impressionnantes sur "
        "leurs têtes ou dans des brouettes. On y rencontre des clients de tout le pays et même de l'étranger, car Dantokpa est l'un des plus grands marchés d'Afrique de "
        "l'Ouest. Pourtant, cette vitalité cache des difficultés : l'espace manque, les déchets s'accumulent après les pluies et les risques d'incendie inquiètent les "
        "commerçants. Plusieurs associations ont donc proposé d'installer des poubelles, d'élargir les allées et de former les vendeurs aux gestes de sécurité. "
        "« Un marché propre attire plus de clients », rappelle madame Sènami, vendeuse de tissus depuis trente ans.",
        [("Où se trouve le marché de Dantokpa ? Pourquoi est-il célèbre ?", "À Cotonou ; c'est l'un des plus grands marchés d'Afrique de l'Ouest."),
         ("Cite quatre marchandises vendues sur les étals.", "Pagnes, marmites, savons, épices, poissons séchés…"),
         ("Quels problèmes rencontre le marché ?", "Manque d'espace, déchets, risques d'incendie."),
         ("Quelles solutions les associations proposent-elles ?", "Poubelles, allées plus larges, formation à la sécurité.")],
        [("Relève la proposition introduite par « car » et dis ce qu'elle exprime.", "« car Dantokpa est l'un des plus grands marchés d'Afrique de l'Ouest » : la cause."),
         ("Remplace « effervescence » par un synonyme et donne le contraire de « propre ».", "agitation ; sale."),
         ("Écris à la voix passive : « Les porteurs déplacent des charges. »", "Des charges sont déplacées par les porteurs.")],
        [("Que penses-tu de l'idée des associations ? Justifie.", "RP : approbation argumentée."),
         ("Que signifie la phrase de madame Sènami ?", "La propreté est bonne pour les affaires.")],
        [("Imagine un dialogue de dix lignes entre une cliente et une vendeuse de Dantokpa.", "RP : dialogue correctement ponctué, politesse, marchandage.")]),
    ("CM2", "T3"): ("L'éléphant de la Pendjari",
        "Les parcs nationaux protègent les animaux et font vivre les villageois.",
        "Au petit matin, dans le parc national de la Pendjari, le guide Théodore arrête le véhicule près d'une mare. Une famille d'éléphants s'y baigne : la mère, "
        "énorme, asperge son petit avec sa trompe pendant que les autres broutent des branches de karité. Les touristes retiennent leur souffle. « Ne descendez surtout pas, "
        "chuchote le guide. Les éléphants sont paisibles tant qu'on respecte leur espace. » Il raconte alors qu'il y a trente ans, le braconnage avait presque fait "
        "disparaître ces géants. Grâce aux patrouilles des écogardes et à la sensibilisation des villages voisins, leur nombre augmente de nouveau. Les habitants "
        "participent à la protection du parc : certains travaillent comme guides, d'autres vendent de l'artisanat ou de la nourriture aux visiteurs. Le tourisme leur "
        "procure ainsi un revenu régulier, ce qui les encourage à préserver la faune plutôt qu'à la chasser. Avant de repartir, Théodore rappelle une règle d'or : "
        "ne rien jeter, ne rien emporter, ne rien déranger.",
        [("Où se passe la scène ? À quel moment de la journée ?", "Dans le parc national de la Pendjari, au petit matin."),
         ("Que font les éléphants près de la mare ?", "Ils se baignent ; la mère asperge son petit, les autres broutent."),
         ("Pourquoi les éléphants avaient-ils presque disparu ?", "À cause du braconnage."),
         ("Comment les villageois participent-ils à la protection du parc ?", "Ils sont guides ou vendent de l'artisanat et de la nourriture.")],
        [("Donne la nature et la fonction de « paisibles » dans « Les éléphants sont paisibles ».", "adjectif qualificatif ; attribut du sujet « éléphants »."),
         ("Mets au futur simple : « Les touristes retiennent leur souffle. »", "Les touristes retiendront leur souffle."),
         ("Relève une proposition subordonnée de temps et la conjonction qui l'introduit.", "« tant qu'on respecte leur espace » (tant que) ; « pendant que les autres broutent » (pendant que).")],
        [("Quelle est la « règle d'or » du guide ? Pourquoi est-elle importante ?", "Ne rien jeter, emporter ni déranger : protéger la faune et le milieu."),
         ("Que penses-tu du rôle des écogardes ?", "RP : avis argumenté.")],
        [("Rédige un petit texte (8 lignes) pour convaincre des touristes de respecter la nature.", "RP : texte argumentatif, au moins deux arguments.")]),
    ("CM2", "FA"): ("Le jugement du crocodile",
        "Les contes enseignent la sagesse par l'imagination.",
        "Au bord du fleuve Ouémé, un crocodile affamé aperçoit un petit garçon qui puise de l'eau. « Si tu me donnes ta cruche, je te laisse partir », propose-t-il. "
        "L'enfant, malin, répond : « Je veux bien, mais je ne la donne qu'à celui qui prouve sa parole. » Le crocodile s'énerve : « Quelle preuve veux-tu ? » Le garçon "
        "réfléchit puis lance : « Les animaux disent que tu es trop gros pour entrer dans la cruche. » Vexé, le crocodile se fait tout petit et glisse dans la poterie "
        "pour montrer qu'il peut y entrer. Aussitôt, l'enfant bouche l'ouverture avec une grosse feuille et court vers le village. Les anciens, réunis sous l'arbre à palabres, "
        "écoutent l'histoire puis délibèrent longuement. Finalement, le plus vieux prononce la sentence : « Celui qui menace par la force doit apprendre que "
        "l'intelligence vaut parfois mieux que les griffes. » On relâche le crocodile loin du village, sous la promesse de ne plus effrayer personne.",
        [("Que propose le crocodile à l'enfant ?", "Il le laissera partir contre sa cruche."),
         ("Quelle ruse l'enfant emploie-t-il ?", "Il dit que le crocodile est trop gros pour entrer dans la cruche."),
         ("Que font les anciens ? Où ?", "Ils écoutent l'histoire et délibèrent sous l'arbre à palabres."),
         ("Quelle est la sentence prononcée ?", "L'intelligence vaut parfois mieux que la force ; on relâche le crocodile loin du village.")],
        [("Relève deux verbes au présent de l'indicatif et donne leur groupe.", "Ex. : réfléchit (2e groupe), lance (1er), glisse (1er)…"),
         ("Donne la fonction de « dans la poterie » dans « glisse dans la poterie ».", "complément circonstanciel de lieu."),
         ("Écris au passé simple : « L'enfant bouche l'ouverture. »", "L'enfant boucha l'ouverture.")],
        [("Que penses-tu de la ruse de l'enfant ? Est-elle juste ?", "RP : avis justifié."),
         ("Quelle morale retiens-tu de ce conte ?", "L'intelligence est plus forte que la force.")],
        [("Invente en dix lignes la suite du conte : que fait le crocodile après sa libération ?", "RP : suite cohérente, temps du passé.")]),
}

# ------------------------------------------------------------------------------------------------ DICTÉES LONGUES (90 à 130 mots)
DICTEES_LONGUES = {
    ("CM1", "T1"): ("La rentrée des classes",
        "C'est la rentrée des classes. Dès six heures, la cour de l'école de Pobè est pleine d'élèves bavards. Les petits serrent la main de leur mère, les grands "
        "retrouvent leurs camarades avec de grands éclats de rire. Le directeur, debout sous le manguier, souhaite la bienvenue aux nouveaux venus. Il rappelle les règles "
        "de la vie commune : arriver à l'heure, saluer le maître, respecter le matériel et rester propre. Ensuite, chaque classe se range en silence et monte en rang vers "
        "sa salle. Sur les tableaux, les maîtres ont écrit la date et une phrase de bienvenue. Les enfants s'installent, sortent leurs cahiers neufs et commencent une année "
        "pleine de promesses.",
        [("Que signifie « la vie commune » ?", "la vie ensemble, avec les autres"), ("Relève deux verbes du premier groupe.", "serrent, retrouvent, rappelle…"),
         ("Écris au singulier : « Les élèves sortent leurs cahiers. »", "L'élève sort son cahier.")]),
    ("CM1", "T2"): ("Le jardin de l'école",
        "Devant l'école de Sakété, les élèves de CM1 ont aménagé un jardin. Chaque matin, ils arrosent les plants de tomates, de piment et de laitue. Hier, ils ont "
        "remarqué que des fourmis rongeaient les jeunes feuilles. Le maître leur a conseillé de mélanger de la cendre à la terre pour éloigner ces insectes. Les enfants "
        "ont suivi son conseil avec attention. Quelques semaines plus tard, les premières tomates rouges ont mûri. La classe les a vendues aux parents pour acheter des "
        "livres de lecture. Tous les élèves sont fiers de leur travail et ils ont promis de continuer l'an prochain.",
        [("Donne un mot de la famille de « jardin ».", "jardinier, jardiner, jardinage"), ("Relève un verbe au passé composé avec l'auxiliaire avoir et son sujet.", "ont aménagé — les élèves"),
         ("Écris à l'imparfait : « Les fourmis rongent les feuilles. »", "Les fourmis rongeaient les feuilles.")]),
    ("CM1", "T3"): ("La pluie de mai",
        "Depuis plusieurs jours, le ciel de Dassa était gris. Un après-midi, un grand vent s'est levé et les premières gouttes ont frappé les tôles. En quelques minutes, "
        "la pluie est devenue un véritable déluge. Les enfants, assis près de la fenêtre, regardaient l'eau ruisseler dans la cour. Les mamans ont rentré le linge, "
        "les paysans se sont réjouis : la terre assoiffée allait enfin boire. Quand l'orage s'est calmé, une odeur de terre mouillée est montée du sol. "
        "Les élèves ont sauté dans les flaques avant de rentrer, trempés mais heureux.",
        [("Que signifie « déluge » ?", "pluie très forte et abondante"), ("Relève un verbe à l'imparfait.", "était, regardaient, allait"),
         ("Écris au pluriel : « La terre assoiffée boit l'eau. »", "Les terres assoiffées boivent l'eau.")]),
    ("CM1", "FA"): ("Une fin d'année joyeuse",
        "L'année scolaire touche à sa fin. Dans la cour, les élèves de CM1 préparent un petit spectacle pour leurs parents. Certains répètent une chanson, d'autres "
        "apprennent un poème sur l'amitié. Le maître distribue les rôles et encourage les plus timides. Le jour de la fête, les familles s'installent sous les "
        "arbres. Quand le rideau s'ouvre, le silence se fait. Les enfants chantent, récitent et saluent sous les applaudissements. À la fin, la directrice remet à chacun "
        "son bulletin et l'invite à bien profiter des vacances.",
        [("Donne le contraire de « timides ».", "audacieux, hardis, sûrs d'eux"), ("Relève un verbe pronominal.", "s'installent, s'ouvre, se fait"),
         ("Écris au futur : « Le maître distribue les rôles. »", "Le maître distribuera les rôles.")]),
    ("CM2", "T1"): ("L'harmattan",
        "Chaque année, de décembre à février, l'harmattan souffle sur le nord du Bénin. Ce vent sec venu du Sahara charrie une fine poussière qui voile le ciel et "
        "ternit le soleil. Les lèvres se gercent, la peau se dessèche, et les gens se protègent avec des foulards et du beurre de karité. Les paysans profitent "
        "de cette saison pour réparer leurs greniers et préparer les champs. Malgré les désagréments, les enfants apprécient les matins frais : ils s'enveloppent "
        "dans de larges pagnes en attendant les premiers rayons du soleil. Les anciens affirment que l'harmattan nettoie l'air et prépare la terre à la saison des pluies.",
        [("Que signifie « charrie » dans ce texte ?", "transporte, entraîne"), ("Donne la nature et la fonction de « sec » dans « Ce vent sec ».", "adjectif qualificatif épithète du nom « vent »"),
         ("Mets au passé composé : « Les paysans réparent leurs greniers. »", "Les paysans ont réparé leurs greniers.")]),
    ("CM2", "T2"): ("La pirogue des pêcheurs",
        "Avant l'aube, les pêcheurs de Grand-Popo poussent leur pirogue vers l'océan. Les vagues, fortes et grondantes, éclaboussent leurs vêtements, mais ils "
        "ramient sans se plaindre. Après plusieurs heures en mer, ils remontent leurs filets lourds de sardines argentées. Sur la plage, les femmes attendent "
        "impatiemment le retour des barques. Elles trient les poissons, les lavent et les fument pour les conserver. Ce métier est dur et dangereux, car la mer "
        "peut devenir mauvaise en un instant. C'est pourquoi les pêcheurs respectent scrupuleusement les consignes de sécurité et portent leurs gilets de sauvetage.",
        [("Donne un synonyme de « scrupuleusement ».", "rigoureusement, soigneusement"), ("Relève un adverbe de manière.", "impatiemment, scrupuleusement"),
         ("Écris au passé simple : « Ils ramient sans se plaindre. »", "Ils ramèrent sans se plaindre.")]),
    ("CM2", "T3"): ("Le choix du délégué",
        "Dans la classe de CM2 de Kétou, c'est le jour de l'élection du délégué. Le maître explique qu'il faut choisir un élève sérieux, juste et respectueux de "
        "tous. Trois candidats se présentent. Chacun expose son programme : l'une promet de mieux ranger la bibliothèque, l'autre d'organiser des séances de révision, "
        "le troisième de signaler les problèmes au directeur. Après un débat animé, les élèves votent à bulletin secret. Le dépouillement donne vingt-deux voix à Mariam, "
        "quinze à Issa et neuf à Tobi. Le maître félicite les candidats et rappelle que la démocratie exige que chacun accepte le résultat avec dignité.",
        [("Que signifie « dépouillement » ici ?", "comptage des votes"), ("Relève deux noms féminins singuliers.", "classe, élection, bibliothèque, démocratie, dignité…"),
         ("Écris au futur : « Les élèves votent à bulletin secret. »", "Les élèves voteront à bulletin secret.")]),
    ("CM2", "FA"): ("Le grand départ",
        "Le dernier jour de classe est arrivé. Les élèves de CM2 rangent leurs cahiers, nettoient leur table et saluent leur maître avec émotion. Pendant six années, ils "
        "ont appris à lire, à écrire et à compter dans cette même cour. Demain, une partie d'entre eux quitteront l'école pour le collège. Le directeur leur "
        "adresse un dernier conseil : « Soyez curieux, travaillez avec courage et n'oubliez jamais ceux qui vous ont aidés. » Les enfants applaudissent, quelques-uns "
        "essuient une larme. Puis, la main dans la main, ils franchissent le portail de l'école pour la dernière fois.",
        [("Donne un mot de la famille de « curieux ».", "curiosité, curieusement"), ("Relève un verbe conjugué au passé composé.", "ont appris"),
         ("Écris au singulier (2e personne) : « Soyez curieux, travaillez avec courage et n'oubliez jamais ceux qui vous ont aidés ».", "Soyez, travaillez, n'oubliez sont à l'impératif présent ; transformation attendue : au singulier « Sois, travaille, n'oublie jamais ».")]),
}

DICTEES_CEP = {
    "C1": ("Le marché de Dantokpa",
        "Le marché de Dantokpa s'étend au bord de la lagune de Cotonou. Dès l'aube, les camions déchargent des sacs de maïs, des régimes de bananes et des caisses de "
        "tomates. Les vendeuses installent leurs étalages sous des parasols multicolores. On y entend toutes les langues du pays. Malgré la foule et le bruit, chacun "
        "trouve ce qu'il cherche : un pagne, une marmite ou un remède. Les porteurs, courbés sous leurs charges, se frayent un passage en criant. Vers midi, la chaleur "
        "devient écrasante et les clients se réfugient à l'ombre des auvents, où ils marchandent avec patience jusqu'à ce que l'affaire soit conclue.",
        [("Que veut dire « dès l'aube » ?", "très tôt le matin, au lever du jour"), ("Relève le sujet du verbe « déchargent ».", "les camions"),
         ("Écris « Les vendeuses installent leurs étalages » au passé composé.", "Les vendeuses ont installé leurs étalages.")]),
    "C2": ("Les champs en saison sèche",
        "Les champs s'étendent à perte de vue autour du village. Les paysans, qui attendaient ce moment depuis des semaines, retournent la terre avec leurs dabas. "
        "Les enfants les suivent et déposent les graines dans les sillons. Il faut ensuite recouvrir doucement chaque graine afin que les oiseaux ne la volent pas. "
        "Quand la pluie arrive enfin, tout le village se réjouit, car la récolte sera bonne si l'eau tombe régulièrement. Les anciens espèrent que cette année "
        "apportera l'abondance et que personne ne manquera de nourriture.",
        [("Donne un mot de la famille de « champs ».", "champêtre"), ("Relève une proposition subordonnée relative.", "qui attendaient ce moment depuis des semaines"),
         ("Écris « Les enfants déposent les graines » à l'imparfait.", "Les enfants déposaient les graines.")]),
    "C3": ("La journée de salubrité",
        "Samedi matin, tous les habitants du quartier se sont réunis pour la journée de salubrité. Armés de balais, de râteaux et de brouettes, ils ont commencé "
        "par curer les caniveaux bouchés par les ordures. Les jeunes ont ramassé les sachets plastiques dans la rue pendant que les femmes préparaient une boisson "
        "fraîche. Le chef de quartier a remercié chacun pour son courage et a rappelé qu'un cadre de vie propre protège contre les maladies. À midi, l'avenue était "
        "méconnaissable et tout le monde avait le sentiment du devoir accompli.",
        [("Que veut dire « curer les caniveaux » ?", "nettoyer les caniveaux en enlevant ce qui les bouche"), ("Relève le complément d'objet direct du verbe « a remercié ».", "chacun"),
         ("Conjugue « ramasser » au futur à la 3e personne du pluriel.", "ils ramasseront")]),
}


def appliquer_lectures(T):
    for (cours, per), (titre, ctx, texte, i1, i2, i3, i4) in LECTURES.items():
        T[(cours, per)] = {"titre": titre, "contexte": ctx, "texte": texte, "items": [list(i1), list(i2), list(i3), list(i4)], "infre": (T.get((cours, per)) or {}).get("infre")}   # la référence INFRE du support d'origine est conservée
    # les compétitions de CEP blanc (CM2) reprennent les lectures longues les plus proches
    for c, src in (("C1", "T1"), ("C2", "T2"), ("C3", "T3")):
        if ("CM2", c) in T and ("CM2", src) in LECTURES:
            pass


def appliquer_dictees_cep(DICTEES):
    for per, (titre, texte, _q) in DICTEES_CEP.items():
        DICTEES[per] = (titre, texte)


def appliquer_dictees(D, QUESTIONS_CEP):
    for (cours, per), (titre, texte, qs) in DICTEES_LONGUES.items():
        D[cours][per] = (titre, texte, [tuple(q) for q in qs])
    for per, (_t, _x, qs) in DICTEES_CEP.items():
        QUESTIONS_CEP[per] = [tuple(q) for q in qs]


# ------------------------------------------------------------------------------------------------ MATHÉMATIQUES CM : situation plus riche
def _nb(n):
    if isinstance(n, float) and not n.is_integer():
        return f"{n:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{int(n):,}".replace(",", " ")


def maths_long(cours, r, lieu, noms):
    """(paragraphe complémentaire, [(q, rép) numération, (q, rép) mesures, (q, rép) géométrie]) : une question de plus par item (CM1, CM2)."""
    n1, n2 = noms
    if cours == "CM1":
        a, b, p = r.randint(40, 90), r.randint(5, 25), r.choice([500, 750, 1000, 1250])
        lc, wc = r.choice([60, 80, 90, 120]), r.choice([40, 50, 60])
        h, m, d = r.randint(6, 8), r.choice([0, 15, 30, 45]), r.choice([45, 90, 135])
        fin = h * 60 + m + d
        para = (f" Le jour du marché de {lieu}, {n1} installe son étal à {h} h {m:02d} min. Elle y expose {a} régimes de bananes à {_nb(p)} F le régime. À midi, il lui en reste {b}. "
                f"La vente dure {d} minutes de plus que prévu. Pour le transport, elle utilise une caisse rectangulaire de {lc} cm de long sur {wc} cm de large ; sa voisine {n2} l'aide à la porter.")
        return para, [(f"Combien de régimes {n1} a-t-elle vendus ? Quelle somme a-t-elle gagnée ?", f"{a} − {b} = {a - b} régimes ; {a - b} × {_nb(p)} = {_nb((a - b) * p)} F"),
                      (f"La vente prévue se terminait à l'heure de l'installation + 3 h : à quelle heure s'est-elle réellement terminée ?", f"{h} h {m:02d} min + 3 h + {d} min = {(h * 60 + m + 180 + d) // 60} h {(h * 60 + m + 180 + d) % 60:02d} min"),
                      (f"Calcule le périmètre de la caisse en cm puis en m.", f"2 × ({lc} + {wc}) = {2 * (lc + wc)} cm = {_nb((lc + wc) * 2 / 100)} m")]
    s, pc = r.choice([1200, 1500, 2400, 3600]), r.choice([20, 25, 40, 60])
    pk, dist, hh = r.choice([350, 450, 600]), r.choice([90, 135, 180, 240]), r.choice([2, 3, 4])
    bg, bp, ht = r.choice([12, 16, 20]), r.choice([8, 10, 12]), r.choice([6, 7, 9])
    vendu = s * pc // 100
    para = (f" Le même jour, un grossiste de {lieu} possède un stock de {_nb(s)} kg d'arachides. Il en vend {pc} % à {_nb(pk)} F le kilogramme. Pour livrer le reste, son camion parcourt {dist} km en {hh} h "
            f"sans s'arrêter. Il fait construire un séchoir de forme trapézoïdale dont la grande base mesure {bg} m, la petite base {bp} m et la hauteur {ht} m.")
    return para, [(f"Calcule la masse vendue et la recette de cette vente.", f"{_nb(s)} × {pc} ÷ 100 = {_nb(vendu)} kg ; {_nb(vendu)} × {_nb(pk)} = {_nb(vendu * pk)} F"),
                  (f"Calcule la vitesse moyenne du camion et la distance qu'il parcourrait en 5 h à cette vitesse.", f"{dist} ÷ {hh} = {_nb(dist / hh)} km/h ; {_nb(dist / hh)} × 5 = {_nb(dist / hh * 5)} km"),
                  (f"Calcule l'aire du séchoir : (B + b) × h ÷ 2.", f"({bg} + {bp}) × {ht} ÷ 2 = {_nb((bg + bp) * ht / 2)} m²")]


# ------------------------------------------------------------------------------------------------ SECONDAIRE : supports développés
_F6 = ("Le soir tombait sur le village de Toffo. Après une longue journée aux champs, Adjovi rentrait en portant un fagot de bois sur la tête. Sur le chemin, "
       "elle entendit un gémissement derrière un buisson. Elle posa son fardeau et écarta les branches : un chiot, la patte prise dans un fil de fer, la regardait avec "
       "des yeux pleins de détresse. Adjovi hésita. Sa mère lui avait toujours dit de ne pas toucher aux animaux inconnus, mais la pauvre bête tremblait. Avec "
       "précaution, elle coupa le fil à l'aide d'une pierre tranchante, déchira un morceau de son pagne et pansa la patte blessée. Le chiot lui lécha la main. "
       "Quand elle arriva à la maison, sa mère l'attendait, inquiète. Adjovi raconta tout, la tête baissée. Contre toute attente, la femme sourit : « Tu as désobéi, "
       "mais tu as écouté ton cœur. Demain, nous irons voir le vétérinaire. » Le lendemain, le chiot, soigné et nourri, gambadait dans la cour. On l'appela Espoir, "
       "et il ne quitta plus jamais sa nouvelle maîtresse.")
_F5 = ("Notre village se réveille avec le chant des coqs. Dès six heures, les cases s'ouvrent l'une après l'autre et laissent échapper la fumée des premiers feux. "
       "Au centre de la place, un immense fromager étend ses branches comme un toit ; c'est là que les anciens se retrouvent pour discuter à l'ombre. Autour, "
       "les maisons aux murs d'argile ocre s'alignent le long d'une piste sablonneuse. Plus loin, on aperçoit le marigot où les femmes lavent le linge en riant et "
       "où les enfants s'éclaboussent. Les champs de maïs et de manioc s'étirent jusqu'à la lisière de la forêt, dont les arbres sombres dessinent une ligne "
       "dentelée sur le ciel. À midi, quand le soleil écrase tout, le village s'endort : seul le bourdonnement des insectes trouble le silence. Puis, vers "
       "quinze heures, la vie reprend. Le soir, une odeur de pâte de maïs et de sauce d'arachide flotte dans l'air, et les contes commencent sous les étoiles.")
_F4 = ("Madame Kpadonou est une femme d'une cinquantaine d'années, de taille moyenne, au dos un peu voûté par des décennies de travail au marché. Son visage rond, "
       "creusé de rides profondes autour des yeux, s'éclaire dès qu'elle sourit. Elle porte toujours un pagne aux motifs éclatants et un foulard noué avec soin. "
       "Ses mains, larges et rugueuses, racontent son histoire : celles d'une femme qui a vendu du tissu, pilé du mil et élevé six enfants sans jamais se plaindre. "
       "Sa voix grave impose le respect, mais elle sait aussi se faire douce lorsqu'elle conte une légende aux petits du quartier. Chacun la connaît pour sa "
       "générosité : jamais un voisin n'est reparti de chez elle sans un plat ou un conseil. Pourtant, derrière cette bonté, se cache une volonté de fer. Lorsqu'un "
       "client essaie de la tromper sur le prix d'une étoffe, son regard devient perçant et la discussion tourne court. Dans le quartier, on dit d'elle qu'elle est "
       "« la sagesse qui marche ».")
_F3 = ("Chaque année, des milliers de jeunes quittent leur village pour tenter leur chance en ville. Ils rêvent d'un emploi, d'un logement confortable, d'une vie "
       "moderne. Or la réalité est souvent cruelle : le chômage est massif, les loyers sont chers et beaucoup finissent par vendre à la sauvette. Certes, la ville offre "
       "des écoles, des hôpitaux et des occasions de rencontres que le village ne peut pas toujours proposer. Mais ces avantages cachent un coût humain : "
       "les campagnes se vident, les terres restent en friche et les familles se séparent. Je pense au contraire que l'avenir du pays se joue aussi dans les champs. "
       "Si l'on aide les jeunes ruraux à acquérir des terres, du matériel et une formation, ils pourront y bâtir une vie digne. D'ailleurs, de nombreux exemples le "
       "prouvent : dans plusieurs communes du Bénin, de jeunes agriculteurs ont transformé l'ananas, le soja ou le karité et gagnent désormais mieux leur vie "
       "que bien des citadins. Il est donc urgent de rendre la campagne attractive plutôt que d'encourager l'exode.")
_F1 = ("La littérature est-elle un luxe ? Voilà une question que se posent souvent ceux qui estiment que seules les sciences et les techniques font avancer le "
       "monde. Pourtant, que serait une société qui ne saurait plus raconter, rêver ni s'indigner ? Le romancier béninois Olympe Bhêly-Quénum, en peignant la "
       "vie des villages et les bouleversements de son temps, offre à ses lecteurs un miroir de leur propre histoire. Le théâtre, de son côté, met en scène les "
       "conflits qui nous déchirent et permet de les regarder avec distance. Lire, c'est donc apprendre à comprendre l'autre, à nuancer son jugement et à "
       "développer sa liberté de penser. Bien sûr, un livre ne remplit pas l'estomac et ne guérit pas la maladie ; mais il nourrit l'imagination, sans laquelle "
       "aucune invention n'aurait jamais vu le jour. Dans un monde saturé d'images rapides, la lecture exige du temps et de la concentration : c'est précisément "
       "ce qui la rend précieuse. Loin d'être un luxe, elle est une nécessité pour qui veut rester un citoyen éclairé.")
_FT = ("« Un peuple qui oublie son histoire est condamné à la revivre. » Cette formule, que l'on attribue à de nombreux penseurs, résume l'enjeu de la mémoire "
       "collective. En Afrique, la tradition orale a longtemps été la bibliothèque des sociétés : griots, conteurs et anciens transmettaient de génération en "
       "génération les généalogies, les victoires et les leçons de sagesse. Avec l'école moderne, cette transmission a changé de forme sans perdre de son importance. "
       "Aujourd'hui, la numérisation des archives, la restauration des palais d'Abomey et l'enseignement de l'histoire nationale sont autant d'efforts pour sauvegarder "
       "un héritage fragile. Toutefois, la mémoire n'est pas une vénération aveugle : elle suppose un regard critique sur les zones d'ombre du passé — traite des "
       "esclaves, colonisation, conflits internes — afin d'en tirer des leçons. Se souvenir, ce n'est donc ni se complaire dans la nostalgie ni ressasser les "
       "rancœurs ; c'est comprendre d'où l'on vient pour mieux décider où l'on va. Une nation qui assume son histoire dans sa complexité se donne les moyens de bâtir "
       "un avenir apaisé.")


def epreuves_sec(E):
    """Épreuves de français (lecture, dictée-questions, rédaction) et de mathématiques (situations développées) de la 6e à la Tle."""
    L = []
    L.append(E("Français", "6e", "2 h", "Lire un récit, maîtriser la langue (dictée, grammaire, conjugaison) et produire un texte narratif.",
        "Le club de lecture de ton collège prépare un recueil de récits. On te demande de lire une histoire, de répondre à des questions puis d'écrire un récit.", _F6,
        "Tu es invité(e) à lire le texte puis à répondre aux consignes.",
        [("Où et quand l'histoire commence-t-elle ? Qui en est le personnage principal ?", 2, "Au village de Toffo, le soir ; Adjovi."),
         ("Que découvre Adjovi derrière le buisson ? Dans quel état est-il ?", 2, "Un chiot, la patte prise dans un fil de fer, tremblant."),
         ("Pourquoi Adjovi hésite-t-elle ? Que décide-t-elle ?", 2, "Sa mère lui interdit de toucher aux animaux inconnus ; elle le soigne."),
         ("Comment la mère réagit-elle ? Que révèle sa réponse sur son caractère ?", 2, "Elle sourit : elle est compréhensive et valorise le cœur de sa fille."),
         ("Relève trois verbes au passé simple et donne leur infinitif.", 2, "posa (poser), coupa (couper), lécha (lécher), arriva (arriver)…"),
         ("Écris au pluriel : « Le chiot, soigné et nourri, gambadait dans la cour. »", 2, "Les chiots, soignés et nourris, gambadaient dans la cour."),
         ("Dictée-questions : recopie sous dictée les trois dernières phrases du texte (par le professeur) puis souligne les verbes.", 2, "Orthographe, accords, ponctuation ; verbes : appela, quitta…"),
         ("Rédaction : raconte en quinze lignes une bonne action dont tu as été témoin ou acteur : situation initiale, événement, dénouement.", 4, "Récit organisé, temps du passé cohérents, 15 lignes, soin.")]))
    L.append(E("Français", "5e", "2 h", "Lire un texte descriptif, enrichir son vocabulaire et produire une description.",
        "Pour le concours de description de ton collège, on te propose d'étudier un texte puis de décrire à ton tour un lieu que tu connais bien.", _F5,
        "Tu es invité(e) à lire le texte puis à répondre aux consignes.",
        [("À quels moments de la journée le texte nous montre-t-il le village ?", 2, "Le matin, à midi, l'après-midi et le soir."),
         ("Quels éléments du décor sont décrits au centre et à l'extérieur du village ?", 2, "Fromager, maisons d'argile, piste sablonneuse, marigot, champs, forêt."),
         ("Relève deux comparaisons ou métaphores et explique l'une d'elles.", 2, "« étend ses branches comme un toit » : comparaison ; l'arbre protège comme un toit."),
         ("Relève des termes qui font appel à l'ouïe, à l'odorat et à la vue.", 2, "chant des coqs, bourdonnement ; odeur de pâte ; ligne dentelée."),
         ("Donne la nature et la fonction de « sablonneuse » et de « sombres ».", 2, "adjectifs qualificatifs épithètes."),
         ("Conjugue « s'endormir » à l'imparfait, 3e personne du pluriel.", 2, "ils s'endormaient."),
         ("Dictée-questions : écris sous dictée le passage « À midi… trouble le silence » puis relève trois accords du nom et de l'adjectif.", 2, "Dictée correcte ; accords : cases ouvertes, branches…"),
         ("Rédaction : décris en quinze lignes ton quartier ou ton village à deux moments de la journée, en utilisant au moins trois sens.", 4, "Plan descriptif, comparaisons, vocabulaire précis, 15 lignes.")]))
    L.append(E("Français", "4e", "2 h", "Lire un portrait, analyser les procédés et produire le portrait d'une personne.",
        "Pour la fête de l'école, la classe prépare un album de portraits de personnes marquantes du quartier. On te demande d'étudier un portrait puis d'en rédiger un.", _F4,
        "Tu es invité(e) à lire le texte puis à répondre aux consignes.",
        [("Qui est le personnage décrit ? Quel est son métier ?", 2, "Madame Kpadonou, commerçante au marché."),
         ("Distingue le portrait physique du portrait moral : relève deux éléments de chacun.", 3, "Physique : dos voûté, rides ; moral : générosité, volonté de fer."),
         ("Explique l'expression « la sagesse qui marche ».", 2, "Métaphore : elle incarne la sagesse."),
         ("Relève une opposition entre la douceur et la fermeté du personnage.", 2, "Voix douce pour les contes / regard perçant face aux tricheurs."),
         ("Analyse la proposition « qui a vendu du tissu, pilé du mil et élevé six enfants ».", 2, "Subordonnée relative, antécédent « femme », coordonnée."),
         ("Mets au passé simple : « Son regard devient perçant. »", 2, "Son regard devint perçant."),
         ("Dictée-questions : écris sous dictée les deux premières phrases puis justifie l'accord de « voûté » et « creusé ».", 2, "Accords avec « dos » et « visage »."),
         ("Rédaction : fais le portrait (physique et moral) d'une personne que tu admires, en vingt lignes.", 3, "Portrait organisé, vocabulaire varié, comparaisons, 20 lignes.")]))
    L.append(E("Français", "3e", "2 h", "Lire un texte argumentatif, en dégager la thèse et produire un texte argumentatif.",
        "À l'occasion d'un débat organisé au collège, on te demande de lire un texte sur l'exode rural puis de défendre une opinion dans un texte argumentatif.", _F3,
        "Tu es invité(e) à lire le texte puis à répondre aux consignes.",
        [("Quel est le thème du texte ? Quelle est la thèse de l'auteur ?", 2, "L'exode rural ; il faut rendre la campagne attractive."),
         ("Relève deux arguments et un exemple utilisés par l'auteur.", 3, "Campagnes vidées, terres en friche ; exemple : jeunes agriculteurs transformant l'ananas, le soja…"),
         ("Quel est le rôle de « Certes… Mais » dans le texte ?", 2, "Concéder un avantage avant de le réfuter."),
         ("Relève deux connecteurs logiques et donne leur valeur.", 2, "Or (opposition), donc (conséquence), d'ailleurs (ajout)."),
         ("Transforme en proposition subordonnée de condition : « Avec une aide, les jeunes pourront rester au village. »", 2, "Si on les aide, les jeunes pourront rester au village."),
         ("Écris au subjonctif présent : « Il faut que les jeunes (acquérir) des terres. »", 2, "acquièrent."),
         ("Dictée-questions : écris sous dictée le passage « Je pense au contraire… vie digne » puis explique l'accord de « ruraux ».", 2, "Dictée correcte ; pluriel en -aux."),
         ("Rédaction : « Faut-il quitter son village pour réussir ? » Défends ton point de vue en vingt-cinq lignes avec trois arguments et des exemples.", 3, "Thèse, arguments illustrés, concession, conclusion.")]))
    L.append(E("Français", "1ère", "3 h", "Lire un texte littéraire, mener un commentaire et produire une réflexion argumentée.",
        "Dans le cadre du cercle littéraire de ton lycée, on te propose d'étudier un texte sur la place de la littérature puis de rédiger une réflexion.", _F1,
        "Tu es invité(e) à lire le texte puis à traiter les consignes.",
        [("Dégage la thèse défendue et le plan du texte.", 3, "La littérature est une nécessité ; question, exemples, concession, conclusion."),
         ("Relève et analyse deux procédés d'argumentation.", 3, "Question rhétorique, concession « Bien sûr… mais », exemple de Bhêly-Quénum."),
         ("Explique la phrase : « la lecture exige du temps et de la concentration : c'est précisément ce qui la rend précieuse ».", 3, "Effort et valeur ; deux-points d'explication."),
         ("Étudie le champ lexical de l'imagination et de la pensée.", 3, "rêver, imagination, penser, liberté, citoyen éclairé."),
         ("Analyse la phrase : « Lire, c'est donc apprendre à comprendre l'autre. »", 3, "Infinitif sujet ; « c'est » reprise ; complément ; conséquence « donc »."),
         ("Commentaire : à partir du texte, rédige en une page un paragraphe montrant que la littérature forme le citoyen.", 3, "Argument, citation, analyse, transition."),
         ("Réflexion : « La littérature peut-elle changer le monde ? » (une page et demie).", 0, "Hors points : exercice d'entraînement.")][:6]))
    L.append(E("Français", "Tle", "4 h", "Réagir à un texte sur la mémoire et rédiger une dissertation ou un commentaire.",
        "Dans le cadre des journées du patrimoine, ton lycée organise un concours de dissertation. Le sujet porte sur le devoir de mémoire.", _FT,
        "Tu es invité(e) à lire le texte puis à traiter les consignes.",
        [("Résume le texte en une quarantaine de mots.", 3, "Idée : la mémoire collective préserve l'identité, doit être critique et permet d'avancer."),
         ("Quelle est la thèse ? Relève les trois étapes de la démonstration.", 3, "Se souvenir pour décider ; oral, école/archives, regard critique."),
         ("Explique la phrase « Se souvenir, ce n'est donc ni se complaire dans la nostalgie ni ressasser les rancœurs ».", 3, "Équilibre entre nostalgie et rancœur."),
         ("Étudie la valeur du connecteur « Toutefois » et du deux-points.", 3, "Opposition ; explication."),
         ("Commentaire : analyse l'efficacité de la citation d'ouverture dans le texte.", 3, "Autorité, accroche, formule frappante."),
         ("Dissertation : « Le devoir de mémoire est-il un frein ou un moteur pour une nation ? » (plan détaillé et introduction rédigée).", 3, "Problématique, plan en trois parties, exemples béninois et africains.")]))

    # ---------------- mathématiques : situations plus développées
    def M(niv, comp, sit, tache, items):
        L.append(E("Mathématiques", niv, "2 h" if niv not in ("1ère", "Tle") else "3 h", comp, sit, "", tache, items))
    M("6e", "Traiter une situation relevant de la numération, des opérations, des mesures et de la géométrie.",
      "La coopérative scolaire d'un collège de Kétou décide de réaliser un jardin pédagogique. Le terrain est un rectangle de 18,5 m de long et 12 m de large. Un grillage coûte 1 250 F le mètre. "
      "La coopérative a collecté 85 000 F de cotisations et reçoit un don de 42 500 F. Elle achète 6 sacs de semences à 3 750 F le sac et 4 arrosoirs à 2 250 F l'un. Les élèves travaillent de 15 h 30 min à 17 h 15 min "
      "chaque mercredi pendant 6 semaines. Une allée de 1,5 m de large traverse le jardin dans sa longueur.",
      "Tu es invité(e) à aider la coopérative à organiser ce projet en répondant aux consignes.",
      [("Calcule le périmètre du terrain puis le coût du grillage pour le clôturer entièrement.", 3, "P = 2 × (18,5 + 12) = 61 m ; 61 × 1 250 = 76 250 F."),
       ("Calcule les dépenses de semences et d'arrosoirs.", 3, "6 × 3 750 = 22 500 F ; 4 × 2 250 = 9 000 F ; total 31 500 F."),
       ("Les fonds suffisent-ils pour tout acheter ? Calcule ce qui reste ou ce qui manque.", 3, "Fonds : 127 500 F ; dépenses : 107 750 F ; reste 19 750 F."),
       ("Calcule la durée d'une séance puis la durée totale des 6 séances.", 3, "1 h 45 min ; 10 h 30 min."),
       ("Calcule l'aire du terrain puis l'aire de l'allée ; en déduis l'aire cultivable.", 3, "222 m² ; 1,5 × 18,5 = 27,75 m² ; 194,25 m²."),
       ("Sur un plan à l'échelle 1/500, quelles sont les dimensions du terrain ?", 3, "3,7 cm sur 2,4 cm.")])
    M("5e", "Traiter une situation relevant des nombres relatifs, de la proportionnalité, des angles et des statistiques.",
      "Un artisan de Parakou fabrique des chaises. Pour 5 chaises, il utilise 12,5 m de bois ; pour en vendre il applique un bénéfice. Ses résultats mensuels (en milliers de francs) sont : janvier +45 ; février −12 ; mars +30 ; avril −8 ; mai +25 ; juin +18. "
      "Il note aussi les ventes hebdomadaires de chaises : 6 ; 8 ; 7 ; 9 ; 6 ; 10 ; 6. Pour décorer l'atelier, il trace un triangle dont deux angles mesurent 55° et 72°.",
      "Tu es invité(e) à analyser l'activité de cet artisan en répondant aux consignes.",
      [("Calcule le résultat total du semestre.", 3, "45 − 12 + 30 − 8 + 25 + 18 = 98 000 F."),
       ("Quels mois sont déficitaires ? Range les résultats du plus petit au plus grand.", 3, "Février, avril ; −12 < −8 < 18 < 25 < 30 < 45."),
       ("Quelle longueur de bois pour 14 chaises ? (tableau de proportionnalité)", 3, "12,5 / 5 = 2,5 m par chaise ; 35 m."),
       ("Calcule la moyenne, la médiane et le mode des ventes hebdomadaires.", 3, "Moyenne 52/7 ≈ 7,4 ; médiane 7 ; mode 6."),
       ("Calcule le troisième angle du triangle et nomme sa nature.", 3, "180 − 127 = 53° ; triangle acutangle."),
       ("Calcule : (−12) + (+30) − (−8) et (−4) × (+7).", 3, "26 ; −28.")])
    M("4e", "Traiter une situation relevant du théorème de Pythagore, du calcul littéral et des pourcentages.",
      "Une mairie veut construire une rampe d'accès pour une salle de réunion. La rampe est un plan incliné dont la hauteur est 0,6 m et la longueur horizontale 7,2 m. Le projet coûte 1 850 000 F, dont 35 % sont financés par un partenaire. "
      "Le chef de chantier doit aussi calculer un nombre de briques : n briques coûtent 175 F l'une, plus 12 500 F de transport. Un ouvrier gagne 7 500 F par jour et dépense (x − 3) jours de congé payés.",
      "Tu es invité(e) à aider la mairie en répondant aux consignes.",
      [("Calcule la longueur de la rampe (arrondi au centimètre).", 3, "√(0,6² + 7,2²) = √52,2 ≈ 7,22 m."),
       ("Calcule la part du partenaire puis la part restant à la mairie.", 3, "647 500 F ; 1 202 500 F."),
       ("Exprime en fonction de n le coût de n briques avec transport puis calcule-le pour n = 800.", 3, "175n + 12 500 ; 152 500 F."),
       ("Résous : 175n + 12 500 = 100 000. Interprète.", 3, "n = 500 briques."),
       ("Développe et réduis : (2x − 3)(x + 4) − x².", 3, "x² + 5x − 12."),
       ("Un ouvrier travaille x jours : exprime son salaire, puis calcule-le pour x = 22.", 3, "7 500 x ; 165 000 F.")])
    M("3e", "Traiter une situation relevant de Thalès, de la trigonométrie, des fonctions et des statistiques.",
      "Pour mesurer la hauteur d'un fromager, un élève plante un bâton de 1,5 m à 4 m de son œil ; l'ombre du bâton mesure 2 m, celle de l'arbre 14 m. Il mesure aussi l'angle sous lequel il voit le sommet de l'arbre depuis un point situé à 20 m du pied : 35°. "
      "Un opérateur téléphonique propose deux forfaits : A : 1 500 F par mois plus 25 F par minute ; B : 4 000 F par mois plus 10 F par minute. Les notes d'une classe en maths sont : 06 ; 08 ; 10 ; 10 ; 12 ; 13 ; 14 ; 15 ; 15 ; 17.",
      "Tu es invité(e) à répondre aux consignes suivantes.",
      [("Calcule la hauteur de l'arbre avec Thalès.", 3, "1,5/2 = h/14 ; h = 10,5 m."),
       ("Calcule la hauteur de l'arbre avec la tangente de 35° (arrondi au dixième).", 3, "20 × tan 35° ≈ 14,0 m (comparer les deux méthodes)."),
       ("Exprime en fonction de x (minutes) les coûts f(x) et g(x) des forfaits A et B.", 3, "f(x) = 1 500 + 25x ; g(x) = 4 000 + 10x."),
       ("Résous f(x) = g(x) et conclus sur le forfait le plus avantageux.", 3, "x = 2 500/15 ≈ 166,7 min ; B avantageux au-delà."),
       ("Calcule la moyenne, la médiane et l'étendue des notes.", 3, "12 ; 12,5 ; 11."),
       ("Construis le tableau des effectifs par classes [0 ; 10[, [10 ; 15[, [15 ; 20].", 3, "2 ; 5 ; 3.")])
    M("2nde", "Traiter une situation relevant des fonctions, des vecteurs et des probabilités.",
      "Une entreprise de Cotonou fabrique des seaux. Le coût de production de x centaines de seaux est C(x) = 2x² − 12x + 40 (en milliers de francs) et la recette R(x) = 20x. "
      "Dans un repère, A(−1 ; 2), B(3 ; 4) et C(5 ; 0). Une urne contient 5 boules rouges, 3 vertes et 2 jaunes ; on tire successivement deux boules avec remise.",
      "Tu es invité(e) à répondre aux consignes suivantes.",
      [("Détermine le bénéfice B(x) = R(x) − C(x) puis le nombre de centaines qui le maximise.", 3, "B = −2x² + 32x − 40 ; x = 8."),
       ("Calcule le bénéfice maximal.", 3, "B(8) = −128 + 256 − 40 = 88 milliers de francs, soit 88 000 F."),
       ("Calcule les coordonnées du vecteur AB et du milieu I de [AC].", 3, "(4 ; 2) ; I(2 ; 1)."),
       ("Démontre que ABCD est un parallélogramme pour D(1 ; −2).", 3, "AB = DC = (4 ; 2)."),
       ("Calcule la probabilité de tirer deux boules rouges.", 3, "(1/2)² = 1/4."),
       ("Calcule la probabilité d'obtenir deux boules de couleurs différentes.", 3, "1 − (0,25 + 0,09 + 0,04) = 0,62.")])
    M("1ère", "Traiter une situation relevant des suites, des dérivées et de la trigonométrie.",
      "Un agriculteur de Savè place 500 000 F sur un compte à 4 % d'intérêts composés par an. Il étudie par ailleurs la fonction f(x) = x³ − 6x² + 9x + 1 sur [0 ; 5] qui modélise le rendement de sa parcelle, "
      "et il observe l'ombre d'un poteau à l'aide de l'angle α tel que cos α = 3/5 avec α dans [0 ; π/2].",
      "Tu es invité(e) à répondre aux consignes suivantes.",
      [("Exprime le capital Un après n années ; calcule U5 (arrondi au franc).", 3, "Un = 500 000 × 1,04ⁿ ; U5 ≈ 608 326 F."),
       ("Détermine la nature de la suite et sa raison.", 3, "Géométrique de raison 1,04."),
       ("Calcule f′(x) et étudie le signe de f′.", 3, "3x² − 12x + 9 = 3(x − 1)(x − 3) ; + sur [0;1], − sur [1;3], + sur [3;5]."),
       ("Dresse le tableau de variations de f et donne ses extrema.", 3, "f(1) = 5 maximum local ; f(3) = 1 minimum local."),
       ("Détermine sin α puis tan α.", 3, "4/5 ; 4/3."),
       ("Calcule la valeur exacte de cos 2α.", 3, "2 × 9/25 − 1 = −7/25.")])
    M("Tle", "Traiter une situation relevant des limites, de l'intégration et des probabilités (séries C et D).",
      "Un fermier de Natitingou modélise la production d'un champ par f(x) = (x + 2)e^(−x) (en tonnes, x en années, x ≥ 0). Il cherche l'aire sous la courbe entre 0 et 2. "
      "Un test de dépistage d'une maladie du bétail est positif pour 95 % des animaux malades et pour 4 % des animaux sains ; 8 % du troupeau est malade.",
      "Tu es invité(e) à répondre aux consignes suivantes.",
      [("Calcule la limite de f en +∞ et interprète.", 3, "0 ; la production tend vers 0."),
       ("Calcule f′(x) et dresse le tableau de variations.", 3, "f′ = −(x + 1)e^(−x) < 0 : f décroissante."),
       ("Calcule ∫₀² f(x)dx à l'aide d'une intégration par parties.", 3, "[−(x + 3)e^(−x)]₀² = 3 − 5e^(−2) ≈ 2,32."),
       ("Calcule la probabilité qu'un animal testé soit positif.", 3, "0,08 × 0,95 + 0,92 × 0,04 = 0,1128."),
       ("Sachant que le test est positif, calcule la probabilité que l'animal soit malade.", 3, "0,076 / 0,1128 ≈ 0,674."),
       ("On teste 10 animaux au hasard : probabilité d'au moins un positif (arrondi au centième).", 3, "1 − 0,8872¹⁰ ≈ 0,70.")])
    return L
