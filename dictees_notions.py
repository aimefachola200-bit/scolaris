# -*- coding: utf-8 -*-
"""Banque de notions d'orthographe pour les dictées : règle, exemples et phrases à compléter (phrase avec ..... | réponse). Contenu original."""

# id : (titre, type, règle, [(phrase, réponse)…])
N = {
 "a_a": ("a ou à", "grammaticale", "« a » est le verbe avoir (on peut dire « avait »). « à » est une préposition (on ne peut pas dire « avait »). Exemple : Awa a un cahier. Elle va à l'école.", [
  ("Koffi ..... un grand frère.|a"), ("Nous allons ..... Pobè demain.|à"), ("Le maître ..... écrit la date ..... la craie.|a / à"), ("Ma sœur ..... mal ..... la tête.|a / à"),
  ("Il ..... plu toute la nuit.|a"), ("Je pense ..... mon village.|à"), ("Ce puits ..... beaucoup d'eau.|a"), ("Elle donne un fruit ..... son voisin.|à")]),
 "et_est": ("et ou est", "grammaticale", "« est » est le verbe être (on peut dire « était »). « et » relie deux mots ou deux phrases (on peut dire « et puis »). Exemple : Le ciel est bleu et le soleil brille.", [
  ("Le marché ..... grand ..... animé.|est / et"), ("Koffi ..... Awa jouent dans la cour.|et"), ("Mon père ..... au champ.|est"), ("La soupe ..... chaude ..... bonne.|est / et"),
  ("Le chat ..... noir ..... blanc.|est / et"), ("Ma tante ..... partie à Cotonou.|est"), ("Il mange du riz ..... du poisson.|et"), ("Cette route ..... longue ..... poussiéreuse.|est / et")]),
 "on_ont": ("on ou ont", "grammaticale", "« ont » est le verbe avoir (on peut dire « avaient »). « on » est un pronom sujet (on peut dire « il »). Exemple : Les enfants ont faim. On mange à midi.", [
  ("Les élèves ..... fini leurs devoirs.|ont"), ("..... joue au ballon après la classe.|On"), ("Ils ..... un beau jardin.|ont"), ("Quand ..... est en retard, ..... court.|on / on"),
  ("Mes cousins ..... voyagé en car.|ont"), ("..... dit que la pluie arrive.|On"), ("Les poules ..... pondu des œufs.|ont"), ("À Pobè, ..... aime la fête du village.|on")]),
 "son_sont": ("son ou sont", "grammaticale", "« sont » est le verbe être (on peut dire « étaient »). « son » est un déterminant possessif (on peut dire « mon »). Exemple : Ils sont heureux. Il prend son sac.", [
  ("Les enfants ..... dans la cour.|sont"), ("Koffi range ..... cahier.|son"), ("Les mangues ..... mûres.|sont"), ("Awa a perdu ..... stylo.|son"),
  ("Ses frères ..... partis avec ..... père.|sont / son"), ("Les rues ..... pleines de monde.|sont"), ("Le chien suit ..... maître.|son"), ("Ils ..... fiers de ..... travail.|sont / son")]),
 "ou_ou": ("ou ou où", "grammaticale", "« où » (avec accent) indique le lieu ou le temps. « ou » (sans accent) exprime un choix (on peut dire « ou bien »). Exemple : Où vas-tu ? À l'école ou au marché ?", [
  ("..... habites-tu ?|Où"), ("Veux-tu du riz ..... du maïs ?|ou"), ("Le village ..... je suis né est petit.|où"), ("Tu viens à pied ..... en moto ?|ou"),
  ("Dis-moi ..... tu as rangé ton cahier.|où"), ("Le jour ..... il pleut, je reste à la maison.|où"), ("Prends un crayon ..... un stylo.|ou"), ("..... est le puits ?|Où")]),
 "ce_se": ("ce ou se", "grammaticale", "« se » accompagne un verbe pronominal (on peut dire « me » : je me lave). « ce » est un déterminant ou un pronom démonstratif (on peut dire « cet », « ceci »). Exemple : Ce garçon se lave.", [
  ("..... matin, Koffi ..... lève tôt.|Ce / se"), ("Le soleil ..... couche à l'ouest.|se"), ("Regarde ..... bel oiseau.|ce"), ("Les enfants ..... reposent après le repas.|se"),
  ("..... marché est le plus grand du village.|Ce"), ("Awa ..... peigne devant le miroir.|se"), ("..... que tu dis est vrai.|Ce"), ("Le fleuve ..... jette dans la mer.|se")]),
 "ces_ses": ("ces ou ses", "grammaticale", "« ses » est le pluriel de « son » ou « sa » (on peut dire « mes »). « ces » est le pluriel de « ce », « cet » ou « cette » (on peut dire « ces-là »). Exemple : Koffi range ses livres. Ces livres sont neufs.", [
  ("Awa montre ..... dessins à sa mère.|ses"), ("..... fleurs sentent bon.|Ces"), ("Le maître corrige ..... cahiers.|ses"), ("J'aime ..... mangues bien mûres.|ces"),
  ("Koffi aide ..... parents au champ.|ses"), ("..... enfants chantent très bien.|Ces"), ("Le cultivateur vend ..... ignames.|ses"), ("Regarde ..... nuages noirs !|ces")]),
 "cest_sest": ("c'est ou s'est", "grammaticale", "« s'est » est formé de « se » + « est » (on peut dire « m'est » : il m'est tombé). « c'est » se remplace par « cela est ». Exemple : C'est Koffi qui s'est blessé.", [
  ("..... un beau jour de fête.|C'est"), ("Le petit garçon ..... endormi sous le manguier.|s'est"), ("Awa ..... trompée de chemin.|s'est"), ("..... lui qui a gagné la course.|C'est"),
  ("La porte ..... ouverte toute seule.|s'est"), ("..... la saison des pluies.|C'est"), ("Mon frère ..... levé avant le jour.|s'est"), ("..... ici que l'on ..... réuni hier.|c'est / s'est")]),
 "la_la": ("la, là ou l'a", "grammaticale", "« la » est un article ou un pronom (devant un nom). « là » (avec accent) indique le lieu. « l'a » est formé de « l' » + « a » (on peut dire « l'avait »). Exemple : Elle l'a vu là.", [
  ("Mets ton sac ..... , sur la chaise.|là"), ("Koffi ..... appelé pour dîner.|l'a"), ("..... maîtresse écrit ..... date.|La / la"), ("Le chat ..... attrapé et l'a mangé.|l'a"),
  ("Va ..... -bas, tu verras la rivière.|là"), ("Je ..... reconnue tout de suite.|l'a"), ("Ce livre, ma sœur ..... perdu.|l'a"), ("Je suis né ..... , dans ce village.|là")]),
 "er_e": ("-er ou -é (infinitif et participe passé)", "conjugaison", "Si l'on peut remplacer le verbe par « vendre » ou « prendre », on écrit -er (infinitif). Si l'on peut le remplacer par « vendu » ou « pris », on écrit -é (participe passé). Exemple : Il va chanter. Il a chanté.", [
  ("Les enfants vont jou.....  dans la cour.|er"), ("Awa a lav..... le linge.|é"), ("Il faut march..... jusqu'au village.|er"), ("Koffi a march..... toute la matinée.|é"),
  ("Papa aime cuisin..... le poisson.|er"), ("Le maître a command..... le silence.|é"), ("Je viens de ferm..... la porte.|er"), ("Elle a termin..... sa leçon.|é")]),
 "quand_quant": ("quand ou quant", "grammaticale", "« quand » indique le temps (on peut dire « lorsque »). « quant à » signifie « en ce qui concerne ». Exemple : Quand il pleut, je reste. Quant à moi, je reste.", [
  ("..... le soleil se lève, les coqs chantent.|Quand"), ("..... à Awa, elle préfère lire.|Quant"), ("Dis-moi ..... tu arriveras.|quand"), ("..... à moi, je n'ai rien vu.|Quant"),
  ("Il sourit ..... il voit ses amis.|quand"), ("..... à mes cousins, ils sont en voyage.|Quant"), ("Appelle-moi ..... tu seras là.|quand"), ("..... à toi, tu as bien travaillé.|Quant")]),
 "leur_leurs": ("leur ou leurs", "grammaticale", "« leur » reste invariable devant un nom singulier ou devant un verbe (je leur parle). « leurs » prend un s devant un nom pluriel. Exemple : Ils lavent leurs mains. Je leur donne de l'eau.", [
  ("Les élèves rangent ..... cahiers.|leurs"), ("Je ..... prête mon livre.|leur"), ("Les paysans labourent ..... champs.|leurs"), ("Le maître ..... explique la leçon.|leur"),
  ("Les enfants aiment ..... école.|leur"), ("Elles montrent ..... robes neuves.|leurs"), ("Nous ..... avons écrit une lettre.|leur"), ("Les pêcheurs réparent ..... filets.|leurs")]),
 "quel_quelle": ("quel, quelle, qu'elle", "grammaticale", "« quel » (quelle, quels, quelles) accompagne un nom et s'accorde avec lui. « qu'elle » est formé de « que » + « elle » (on peut dire « qu'il »). Exemple : Quelle belle journée ! Je crois qu'elle viendra.", [
  ("..... beau pagne tu portes !|Quel"), ("Je pense ..... arrivera demain.|qu'elle"), ("..... heure est-il ?|Quelle"), ("Awa dit ..... est fatiguée.|qu'elle"),
  ("..... sont tes fruits préférés ?|Quels"), ("Papa espère ..... réussira.|qu'elle"), ("..... histoires drôles !|Quelles"), ("..... route prends-tu ?|Quelle")]),
 "si_sy": ("si ou s'y", "grammaticale", "« s'y » est formé de « se » + « y » (on peut dire « m'y » : je m'y rends). « si » exprime une condition. Exemple : Si tu veux, allons-y. Il s'y rend à pied.", [
  ("..... tu viens, je t'attends.|Si"), ("Le garçon ..... cache derrière l'arbre.|s'y"), ("Koffi ..... rend chaque jour.|s'y"), ("..... la pluie tombe, nous rentrerons.|Si"),
  ("Elle ..... habitue vite.|s'y"), ("..... j'avais le temps, je viendrais.|Si"), ("Il ..... prend bien pour réparer la bicyclette.|s'y"), ("Nous irons ..... le car passe.|si")]),
 "sans_sen": ("sans ou s'en", "grammaticale", "« sans » indique l'absence. « s'en » est formé de « se » + « en » (on peut dire « m'en » : je m'en vais). Exemple : Il part sans bruit. Il s'en va.", [
  ("Il est parti ..... dire au revoir.|sans"), ("Le voleur ..... est allé en courant.|s'en"), ("Awa ..... occupe très bien.|s'en"), ("On ne peut pas vivre ..... eau.|sans"),
  ("Elle ..... souvient encore.|s'en"), ("Il travaille ..... se plaindre.|sans"), ("Le chien ..... va dans la brousse.|s'en"), ("Un repas ..... sel n'a pas de goût.|sans")]),
 "dans_den": ("dans ou d'en", "grammaticale", "« dans » indique le lieu ou le temps. « d'en » est formé de « de » + « en » (devant un verbe ou « bas, haut »). Exemple : Il est dans la cour. Il vient d'en haut.", [
  ("Les poissons nagent ..... la rivière.|dans"), ("Le bruit vient d'..... bas.|en"), ("Koffi range ses affaires ..... son sac.|dans"), ("Le soleil tombe, c'est la fin d'..... jour.|en"),
  ("Il part d'..... face.|en"), ("Il revient ..... trois jours.|dans"), ("Le cri vient d'..... haut.|en"), ("Tu as mis le riz ..... la marmite.|dans")]),
 "plutot": ("plutôt ou plus tôt", "grammaticale", "« plus tôt » s'oppose à « plus tard ». « plutôt » signifie « de préférence » ou « assez ». Exemple : Lève-toi plus tôt. Je préfère le riz plutôt que le maïs.", [
  ("Je préfère lire ..... que jouer.|plutôt"), ("Il faut te lever ..... demain.|plus tôt"), ("Cette route est ..... longue.|plutôt"), ("Si tu étais venu ....., tu l'aurais vu.|plus tôt"),
  ("Il fait ..... chaud aujourd'hui.|plutôt"), ("Rentrons ..... que d'habitude.|plus tôt"), ("Prends ..... ce chemin.|plutôt"), ("Le coq chante ..... que le soleil.|plus tôt")]),
 "tout_tous": ("tout, toute, tous, toutes", "grammaticale", "« tout » s'accorde avec le nom : tout le village, toute la nuit, tous les élèves, toutes les femmes. Au masculin pluriel, le pronom « tous » se prononce [tus].", [
  ("..... le village est en fête.|Tout"), ("..... les enfants chantent.|Tous"), ("Il a plu ..... la nuit.|toute"), ("..... les mangues sont mûres.|Toutes"),
  ("Awa a lu ..... le livre.|tout"), ("Nous sommes ..... venus.|tous"), ("Elles sont ..... contentes.|toutes"), ("Il a travaillé ..... la journée.|toute")]),
 "ent_e": ("-e ou -ent (verbe au présent)", "conjugaison", "À la 3e personne du singulier, le verbe en -er se termine par -e ; à la 3e personne du pluriel, par -ent. Exemple : L'enfant chante. Les enfants chantent.", [
  ("Le coq chant..... au lever du jour.|e"), ("Les oiseaux chant..... dans l'arbre.|ent"), ("Awa lav..... le linge.|e"), ("Les femmes pil..... le mil.|ent"),
  ("Le maître regard..... les cahiers.|e"), ("Les élèves écout..... en silence.|ent"), ("Mon père cultiv..... le maïs.|e"), ("Les pêcheurs jett..... leurs filets.|ent")]),
 "adj_accord": ("accord de l'adjectif qualificatif", "grammaticale", "L'adjectif s'accorde en genre et en nombre avec le nom qu'il qualifie. Exemple : une petite fille, des mangues mûres, des chemins boueux.", [
  ("une belle fleur jaun.....|e"), ("des fruits mûr.....|s"), ("une route poussiéreu.....|se"), ("des champs vert.....|s"),
  ("un garçon courageu.....|x"), ("des cases rond.....|es"), ("une eau fraîch.....|e"), ("des nuits calm.....|es")]),
 "pluriel_x": ("pluriel en -s ou en -x", "grammaticale", "Les noms en -eau, -eu, -au prennent un x au pluriel (des bateaux, des jeux), sauf landau, bleu, pneu. Sept noms en -ou prennent aussi x : bijou, caillou, chou, genou, hibou, joujou, pou.", [
  ("un bateau → des .....|bateaux"), ("un cheveu → des .....|cheveux"), ("un genou → des .....|genoux"), ("un clou → des .....|clous"),
  ("un bijou → des .....|bijoux"), ("un pneu → des .....|pneus"), ("un chou → des .....|choux"), ("un couteau → des .....|couteaux")]),
 "ais_ait": ("-ais, -ait, -aient (imparfait)", "conjugaison", "À l'imparfait, on écrit -ais avec je et tu, -ait avec il, elle, on, -aient avec ils et elles. Exemple : je chantais, il chantait, elles chantaient.", [
  ("Autrefois, je march..... pieds nus.|ais"), ("Le vieillard racont..... des contes.|ait"), ("Les enfants jou..... sous le manguier.|aient"), ("Tu all..... au puits chaque matin.|ais"),
  ("Awa lav..... le linge à la rivière.|ait"), ("Les pêcheurs part..... avant l'aube.|aient"), ("Nous march..... vers le marché.|ions"), ("On pil..... le mil à la main.|ait")]),
 "pp_etre": ("accord du participe passé avec être", "conjugaison", "Avec l'auxiliaire être, le participe passé s'accorde avec le sujet. Exemple : Awa est partie. Les enfants sont arrivés. Les filles sont venues.", [
  ("Awa est arriv..... hier.|ée"), ("Les garçons sont all..... au champ.|és"), ("Mes sœurs sont part..... tôt.|ies"), ("Le car est arriv..... en retard.|é"),
  ("Les femmes sont ven..... au marché.|ues"), ("Koffi est descend..... du manguier.|u"), ("La pluie est tomb..... toute la nuit.|ée"), ("Ils sont sorti..... de la classe.|s")]),
 "pp_avoir": ("participe passé avec avoir", "conjugaison", "Avec avoir, le participe passé ne s'accorde pas avec le sujet. Il s'accorde avec le complément d'objet direct placé avant le verbe. Exemple : Les mangues que j'ai cueillies sont mûres.", [
  ("Les cahiers que le maître a corrig..... sont rendus.|és"), ("Elle a mang..... trois mangues.|é"), ("La lettre que j'ai écrit..... est partie.|e"), ("Les fleurs, Awa les a cueilli.....|es"),
  ("Koffi a fin..... ses devoirs.|i"), ("Les poissons que papa a pêch..... sont grands.|és"), ("Les enfants ont gagn..... la course.|é"), ("La chanson qu'il a chant..... est belle.|ée")]),
 "eur_eure": ("noms en -eur ou -eure", "d'usage", "Les noms féminins qui finissent par le son [œr] s'écrivent presque toujours -eur : la chaleur, la peur, la couleur. Exceptions à connaître : une heure, une demeure.", [
  ("la chal.....|eur"), ("une h.....|eure"), ("la coul.....|eur"), ("la p.....|eur"),
  ("la sav.....|eur"), ("une dem.....|eure"), ("la douc.....|eur"), ("la fra.....|îcheur")]),
 "y_lettre": ("la lettre y", "d'usage", "Entre deux voyelles, la lettre y se prononce comme deux i : pa-ïs → pays, roy-al. Elle alterne avec i dans les verbes : il paie / nous payons ; il emploie / nous employons.", [
  ("un pa..... lointain|y"), ("un cra..... on|y"), ("Ils ess..... ent de grimper.|ay"), ("Nous nett..... ons la cour.|oy"),
  ("le mo..... en|y"), ("un bo..... au|y"), ("Elle emplo..... e son temps à lire.|i"), ("un ro..... aume|y")]),
 "s_ss": ("s ou ss (entre deux voyelles)", "d'usage", "Entre deux voyelles, la lettre s se prononce [z] (rose). Pour faire [s], il faut écrire ss (poisson). Exemple : une maison, un poisson.", [
  ("un poi.....on|ss"), ("une mai.....on|s"), ("un ro.....ier|s"), ("un pa.....age|ss"),
  ("une ca.....e|ss"), ("une pha.....e|s"), ("une ro.....e|s"), ("le dé.....ert|s")]),
 "c_cedille": ("c, ç (c cédille)", "d'usage", "Le c se prononce [s] devant e, i, y ; il se prononce [k] devant a, o, u. Pour faire [s] devant a, o, u, on écrit ç (c cédille) : garçon, français, reçu.", [
  ("un gar.....on|ç"), ("le fran.....ais|ç"), ("une le.....on|ç"), ("un re.....u|ç"),
  ("un fa.....on|ç"), ("Nous commen.....ons.|ç"), ("un ma.....on|ç"), ("une fa.....ade|ç")]),
 "g_ge_gu": ("g, ge, gu", "d'usage", "Le g se prononce [g] devant a, o, u ; il se prononce [ʒ] devant e, i, y. Pour garder le son [ʒ] devant a ou o, on écrit ge (mangeons, nageoire). Pour garder le son [g] devant e ou i, on écrit gu (guérir, guitare).", [
  ("nous man.....ons|ge"), ("une .....itare|gu"), ("un plon.....eur|ge"), ("la lon.....eur|gu"),
  ("la .....erre|gu"), ("le plon.....eon|ge"), ("une .....irlande|gu"), ("nous voya.....ons|ge")]),
 "quelque_quelques": ("quelque ou quelques", "grammaticale", "« quelques » (au pluriel) indique un petit nombre. « quelque » reste invariable devant un nombre (quelque vingt élèves) ou signifie « un certain » (quelque temps). Exemple : J'ai quelques amis.", [
  ("Il reste ..... mangues dans le panier.|quelques"), ("Il y a ..... temps, il pleuvait.|quelque"), ("Nous avons ..... idées.|quelques"), ("Koffi est parti pour ..... jours.|quelques"),
  ("Il y avait ..... trente personnes.|quelque"), ("Prends ..... pas de plus.|quelques"), ("Il habite ..... part dans le Plateau.|quelque"), ("J'ai lu ..... livres.|quelques")]),
 "nn": ("n ou nn", "d'usage", "Les mots commençant par « en- » ou « on- » s'écrivent avec un seul n devant une consonne ; on double le n dans « ennemi », « ennui », « année », « donner », « sonner », « bonne ».", [
  ("un e.....emi|nn"), ("une a.....ée|nn"), ("une bo.....e idée|nn"), ("Il so.....e la cloche.|nn"),
  ("Il do.....e à manger.|nn"), ("un e.....ui|nn"), ("un e.....clos|n"), ("le ton.....erre|n")]),
 "muettes": ("lettres finales muettes", "d'usage", "Beaucoup de mots se terminent par une lettre qu'on n'entend pas : grand (grande), petit (petite), long (longue), un lit, un pied, un champ. Pour la trouver, pense au féminin ou à un mot de la même famille.", [
  ("un gran..... arbre (grande)|d"), ("un peti..... enfant (petite)|t"), ("un cham.....  (champêtre)|p"), ("un blan..... (blanche)|c"),
  ("le ri..... (on le mange)|z"), ("un lon..... chemin (longue)|g"), ("un pie.....  (pied de la table)|d"), ("un bon..... en avant (bondir)|d")]),
}


def phrases(nid):
    """liste de (phrase, réponse) analysée depuis le format « phrase|réponse »."""
    out = []
    for e in N[nid][3]:
        if isinstance(e, tuple):
            e = e[0]
        q, a = e.rsplit("|", 1)
        out.append((q.strip(), a.strip()))
    return out
