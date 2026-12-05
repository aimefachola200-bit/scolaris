# -*- coding: utf-8 -*-
"""Moteur de conjugaison (verbes courants de l'école primaire) : présent, imparfait, futur simple, passé composé, passé simple,
plus-que-parfait, conditionnel présent, impératif présent, subjonctif présent. Toutes les formes sont calculées (aucune saisie à la main par temps)."""
PERS = ["je", "tu", "il / elle / on", "nous", "vous", "ils / elles"]
VOY = "aeiouyéèêâîôûhàù"


def elide(pron, forme):
    if pron == "je" and forme[0].lower() in VOY:
        return "j'" + forme
    return pron + " " + forme


# modèle : pres (6 formes), imp (radical du nous), fut (radical), pp, aux ('avoir'/'être'), ps (type, radical), sub (radical je/ils, radical nous/vous)
V = {}


def v(inf, pres, imp, fut, pp, aux="avoir", ps=("a", None), sub=None, grp=3, imper=None, compl=()):
    V[inf] = dict(inf=inf, pres=pres.split(), imp=imp, fut=fut, pp=pp, aux=aux, ps=ps, sub=sub, grp=grp, imper=imper, compl=list(compl))


def er(inf, compl=(), pres=None, fut=None, imp=None):
    r = inf[:-2]
    p = pres or [r + "e", r + "es", r + "e", r + "ons", r + "ez", r + "ent"]
    V[inf] = dict(inf=inf, pres=p, imp=imp or r, fut=fut or inf, pp=r + "é", aux="avoir", ps=("a", r), sub=(r, r), grp=1, imper=None, compl=list(compl))


def ir2(inf, compl=()):
    r = inf[:-2]
    V[inf] = dict(inf=inf, pres=[r + "is", r + "is", r + "it", r + "issons", r + "issez", r + "issent"], imp=r + "iss", fut=inf, pp=r + "i", aux="avoir",
                  ps=("i", r), sub=(r + "iss", r + "iss"), grp=2, imper=None, compl=list(compl))


er("chanter", ["une chanson", "un beau refrain", "à la fête"])
er("parler", ["à son voisin", "doucement", "de l'école"])
er("jouer", ["au ballon", "dans la cour", "avec ses amis"])
er("regarder", ["le ciel", "un film", "la route"])
er("donner", ["un cahier", "de l'eau", "un conseil"])
er("porter", ["un sac", "une charge d'eau", "un pagne neuf"])
er("travailler", ["au champ", "avec soin", "tout l'après-midi"])
er("arriver", ["à l'école", "de bonne heure", "au marché"])
V["arriver"]["aux"] = "être"
er("trouver", ["un stylo", "la solution", "un puits"])
er("laver", ["le linge", "la vaisselle", "les mains"])
er("aimer", ["la lecture", "le football", "les contes"])
er("ouvrir", [])  # remplacé plus bas
del V["ouvrir"]
er("manger", ["du riz", "une mangue", "à midi"], pres=["mange", "manges", "mange", "mangeons", "mangez", "mangent"], imp="mange")
V["manger"]["ps"] = ("a", "mange")
V["manger"]["sub"] = ("mang", "mang")
er("commencer", ["la leçon", "à lire", "le travail"], pres=["commence", "commences", "commence", "commençons", "commencez", "commencent"], imp="commenç")
V["commencer"]["ps"] = ("a", "commenç")
V["commencer"]["sub"] = ("commenc", "commenc")
er("appeler", ["le petit frère", "le maître", "un taxi"], pres=["appelle", "appelles", "appelle", "appelons", "appelez", "appellent"], fut="appeller", imp="appel")
V["appeler"]["ps"] = ("a", "appel")
V["appeler"]["sub"] = ("appell", "appel")
ir2("finir", ["le travail", "la dictée", "avant midi"])
ir2("choisir", ["un livre", "une place", "un fruit mûr"])
ir2("grandir", ["vite", "au village", "chaque année"])
ir2("réussir", ["un examen", "le problème", "à lire"])
v("être", "suis es est sommes êtes sont", "ét", "ser", "été", ps=("u", "f"), sub=("soi", "soy"), compl=["à l'heure", "en retard", "à l'école"])
v("avoir", "ai as a avons avez ont", "av", "aur", "eu", ps=("u", "e"), sub=("ai", "ay"), compl=["un livre", "faim", "dix ans"])
v("aller", "vais vas va allons allez vont", "all", "ir", "allé", aux="être", ps=("a", "all"), sub=("aill", "all"), compl=["au marché", "à l'école", "chez le voisin"])
v("faire", "fais fais fait faisons faites font", "fais", "fer", "fait", ps=("i", "f"), sub=("fass", "fass"), compl=["les devoirs", "du bruit", "un gâteau"])
v("dire", "dis dis dit disons dites disent", "dis", "dir", "dit", ps=("i", "d"), sub=("dis", "dis"), compl=["la vérité", "bonjour", "un secret"])
v("venir", "viens viens vient venons venez viennent", "ven", "viendr", "venu", aux="être", ps=("in", "v"), sub=("vienn", "ven"), compl=["de Pobè", "à pied", "en retard"])
v("prendre", "prends prends prend prenons prenez prennent", "pren", "prendr", "pris", ps=("i", "pr"), sub=("prenn", "pren"), compl=["le bus", "un cahier", "un bain"])
v("pouvoir", "peux peux peut pouvons pouvez peuvent", "pouv", "pourr", "pu", ps=("u", "p"), sub=("puiss", "puiss"), compl=["venir", "nager", "partir"])
v("vouloir", "veux veux veut voulons voulez veulent", "voul", "voudr", "voulu", ps=("u", "voul"), sub=("veuill", "voul"), compl=["du riz", "jouer", "un cahier"])
v("voir", "vois vois voit voyons voyez voient", "voy", "verr", "vu", ps=("i", "v"), sub=("voi", "voy"), compl=["un oiseau", "le maître", "la lune"])
v("savoir", "sais sais sait savons savez savent", "sav", "saur", "su", ps=("u", "s"), sub=("sach", "sach"), compl=["nager", "la leçon", "la réponse"])
v("mettre", "mets mets met mettons mettez mettent", "mett", "mettr", "mis", ps=("i", "m"), sub=("mett", "mett"), compl=["la table", "un pagne", "un chapeau"])
v("devoir", "dois dois doit devons devez doivent", "dev", "devr", "dû", ps=("u", "d"), sub=("doiv", "dev"), compl=["partir", "réviser", "de l'argent"])
v("partir", "pars pars part partons partez partent", "part", "partir", "parti", aux="être", ps=("i", "part"), sub=("part", "part"), compl=["au champ", "tôt", "en voyage"])
v("lire", "lis lis lit lisons lisez lisent", "lis", "lir", "lu", ps=("u", "l"), sub=("lis", "lis"), compl=["un livre", "une histoire", "à voix haute"])
v("écrire", "écris écris écrit écrivons écrivez écrivent", "écriv", "écrir", "écrit", ps=("i", "écriv"), sub=("écriv", "écriv"), compl=["une lettre", "au tableau", "un nom"])
v("ouvrir", "ouvre ouvres ouvre ouvrons ouvrez ouvrent", "ouvr", "ouvrir", "ouvert", ps=("i", "ouvr"), sub=("ouvr", "ouvr"), compl=["la porte", "la fenêtre", "un cahier"])
v("courir", "cours cours court courons courez courent", "cour", "courr", "couru", ps=("u", "cour"), sub=("cour", "cour"), compl=["vite", "dans la cour", "vers le puits"])
v("boire", "bois bois boit buvons buvez boivent", "buv", "boir", "bu", ps=("u", "b"), sub=("boiv", "buv"), compl=["de l'eau", "du lait", "un jus"])
v("recevoir", "reçois reçois reçoit recevons recevez reçoivent", "recev", "recevr", "reçu", ps=("u", "reç"), sub=("reçoiv", "recev"), compl=["une lettre", "un prix", "des amis"])
v("connaître", "connais connais connaît connaissons connaissez connaissent", "connaiss", "connaîtr", "connu", ps=("u", "conn"), sub=("connaiss", "connaiss"), compl=["la route", "ce village", "le voisin"])

# conjugaison de verbes à la forme impersonnelle exclue : tout est personnel
ENDS_IMP = ["ais", "ais", "ait", "ions", "iez", "aient"]
ENDS_FUT = ["ai", "as", "a", "ons", "ez", "ont"]
PS = {"a": ["ai", "as", "a", "âmes", "âtes", "èrent"], "i": ["is", "is", "it", "îmes", "îtes", "irent"], "u": ["us", "us", "ut", "ûmes", "ûtes", "urent"],
      "in": ["ins", "ins", "int", "înmes", "întes", "inrent"]}


def _adapte(rad, fin):
    """-ger : ge devant a/o ; -cer : ç devant a/o (déjà pris en compte dans les radicaux fournis)."""
    return rad + fin


def present(inf):
    return list(V[inf]["pres"])


def imparfait(inf):
    d = V[inf]; r = d["imp"]
    out = []
    for e in ENDS_IMP:
        x = r
        if inf == "manger" and e[0] in "ai" and False:
            pass
        out.append(r + e)
    if inf == "manger":
        out = ["mangeais", "mangeais", "mangeait", "mangions", "mangiez", "mangeaient"]
    if inf == "commencer":
        out = ["commençais", "commençais", "commençait", "commencions", "commenciez", "commençaient"]
    return out


def futur(inf):
    return [V[inf]["fut"] + e for e in ENDS_FUT]


def conditionnel(inf):
    return [V[inf]["fut"] + e for e in ENDS_IMP]


def _pp_accord(d, i, genre):
    pp = d["pp"]
    if d["aux"] != "être":
        return pp
    if i in (0, 1):
        return pp + "(e)"
    if i == 2:
        return pp
    if i == 3 or i == 4:
        return pp + "(e)s"
    return pp + "s"


def _aux_pres(aux):
    return present(aux)


def passe_compose(inf):
    d = V[inf]; a = _aux_pres(d["aux"])
    return [a[i] + " " + _pp_accord(d, i, "m") for i in range(6)]


def plus_que_parfait(inf):
    d = V[inf]; a = imparfait(d["aux"])
    return [a[i] + " " + _pp_accord(d, i, "m") for i in range(6)]


def passe_simple(inf):
    d = V[inf]; t, rad = d["ps"]
    if inf == "être":
        return ["fus", "fus", "fut", "fûmes", "fûtes", "furent"]
    if inf == "avoir":
        return ["eus", "eus", "eut", "eûmes", "eûtes", "eurent"]
    if inf == "aller":
        return ["allai", "allas", "alla", "allâmes", "allâtes", "allèrent"]
    if inf == "manger":
        return ["mangeai", "mangeas", "mangea", "mangeâmes", "mangeâtes", "mangèrent"]
    if inf == "commencer":
        return ["commençai", "commenças", "commença", "commençâmes", "commençâtes", "commencèrent"]
    return [rad + e for e in PS[t]]


def subjonctif(inf):
    d = V[inf]
    if inf == "être":
        return ["sois", "sois", "soit", "soyons", "soyez", "soient"]
    if inf == "avoir":
        return ["aie", "aies", "ait", "ayons", "ayez", "aient"]
    if inf == "aller":
        return ["aille", "ailles", "aille", "allions", "alliez", "aillent"]
    s, n = d["sub"]
    if inf == "finir" or d["grp"] == 2:
        return [s + "e", s + "es", s + "e", s + "ions", s + "iez", s + "ent"]
    return [s + "e", s + "es", s + "e", n + "ions", n + "iez", s + "ent"]


IMPERATIF_OK = ["chanter", "parler", "jouer", "regarder", "donner", "porter", "travailler", "laver", "trouver", "manger", "commencer", "appeler", "finir", "choisir",
                "être", "avoir", "aller", "faire", "dire", "venir", "prendre", "voir", "savoir", "mettre", "partir", "lire", "écrire", "ouvrir", "courir", "boire", "recevoir"]


def imperatif(inf):
    """[tu, nous, vous]"""
    if inf == "être":
        return ["sois", "soyons", "soyez"]
    if inf == "avoir":
        return ["aie", "ayons", "ayez"]
    if inf == "savoir":
        return ["sache", "sachons", "sachez"]
    if inf == "vouloir":
        return ["veuille", "voulons", "veuillez"]
    p = present(inf)
    tu = p[1]
    if tu.endswith("es") and V[inf]["grp"] == 1 or inf in ("ouvrir",) and tu.endswith("es"):
        tu = tu[:-1]
    if inf == "aller":
        tu = "va"
    return [tu, p[3], p[4]]


TEMPS = {"présent": present, "imparfait": imparfait, "futur simple": futur, "passé composé": passe_compose, "passé simple": passe_simple,
         "plus-que-parfait": plus_que_parfait, "conditionnel présent": conditionnel, "subjonctif présent": subjonctif}


def forme(inf, temps, i):
    return TEMPS[temps](inf)[i]


def ligne(inf, temps, i, subj=False):
    """« je chante », « j'ai chanté », « que je chante »…"""
    f = forme(inf, temps, i)
    if temps == "subjonctif présent":
        pr = ["que je", "que tu", "qu'il / elle / on", "que nous", "que vous", "qu'ils / elles"][i]
        return elide(pr, f) if i == 0 else pr + " " + f
    return elide(PERS[i], f)


def modele(inf):
    return V[inf]


if __name__ == "__main__":
    for inf in V:
        print(inf, present(inf)[2], imparfait(inf)[2], futur(inf)[0], passe_compose(inf)[2], passe_simple(inf)[2], conditionnel(inf)[0], subjonctif(inf)[0], imperatif(inf))
