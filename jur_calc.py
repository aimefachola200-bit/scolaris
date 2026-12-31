# -*- coding: utf-8 -*-
"""Calculs communs des applications CS / DDEMP (fonctions pures sur les sections des paquets).

Utilisés par a_tableau, a_cep, a_personnel… pour que tous les écrans donnent les mêmes chiffres.
"""
import math

ROLES_ENSEIGNANTS = ("directeur", "adjoint", "enseignant")


def entier(v):
    try:
        return int(float(v or 0))
    except (TypeError, ValueError):
        return 0


def taux(n, d, decimales=1):
    """Pourcentage n/d (None si d = 0)."""
    return round(100.0 * n / d, decimales) if d else None


def ecart_type(valeurs):
    """Écart-type (population) d'une liste de nombres ; 0 si moins de 2 valeurs."""
    v = [float(x) for x in valeurs if x is not None]
    if len(v) < 2:
        return 0.0
    m = sum(v) / len(v)
    return round(math.sqrt(sum((x - m) ** 2 for x in v) / len(v)), 2)


def moyenne(valeurs):
    v = [float(x) for x in valeurs if x is not None]
    return round(sum(v) / len(v), 2) if v else None


def effectifs(sec):
    """Section « effectifs » → {"g", "f", "t", "classes": n, "redoublants": n, "par_niveau": {niveau: [g, f]},
    "tailles": [effectif de chaque classe]}."""
    sec = sec or {}
    out = {"g": 0, "f": 0, "t": 0, "classes": 0, "redoublants": 0, "par_niveau": {}, "tailles": []}
    for c in sec.get("classes") or []:
        g, f = entier(c.get("garcons")), entier(c.get("filles"))
        out["g"] += g
        out["f"] += f
        out["redoublants"] += entier(c.get("redoublants_g")) + entier(c.get("redoublants_f"))
        n = out["par_niveau"].setdefault(c.get("niveau") or "?", [0, 0])
        n[0] += g
        n[1] += f
    out["t"] = out["g"] + out["f"]
    # v2.3.1 : classes OUVERTES — une classe jumelée ou multigrade (même groupe_id) compte pour une classe ;
    # effectif de chaque classe physique (élèves / classe, classes pléthoriques)
    import classes_org
    d, tailles = classes_org.compter_transmises(sec.get("classes") or [])
    out["classes"] = d["total"]
    out.update(classes_simples=d["simples"], classes_jumelees=d["jumelees"], classes_multigrades=d["multigrades"])
    out["tailles"] = tailles
    return out


def enseignants(pers):
    """Section « personnel » → enseignants en poste (directeurs, adjoints, enseignants actifs) :
    {"t", "h", "f", "liste": [...], "par_categorie": {cat: n}}."""
    out = {"t": 0, "h": 0, "f": 0, "liste": [], "par_categorie": {}}
    for p in pers or []:
        if p.get("role") not in ROLES_ENSEIGNANTS or p.get("actif") is False:
            continue
        out["liste"].append(p)
        out["t"] += 1
        out["f" if p.get("sexe") == "F" else "h"] += 1
        cat = p.get("categorie") or "AUTRE"
        out["par_categorie"][cat] = out["par_categorie"].get(cat, 0) + 1
    return out


def classes_officielles(rapport):
    """Rapport de rentrée (section « rapports ») → (autorisées, ouvertes) : classes (EP) ou sections (EM), None si absentes."""
    rapport = rapport or {}
    for cle, ka, kos in (("rentree-ep", "classes_autorisees", ("classes_ouvertes", "classes_existantes")),
                         ("rentree-em", "sections_autorisees", ("sections_ouvertes", "sections_existantes"))):
        val = ((rapport.get(cle) or {}).get("valeurs") or {}) if isinstance(rapport.get(cle), dict) else {}
        aut = entier(val.get(ka))
        ouv = next((entier(val.get(k)) for k in kos if entier(val.get(k))), 0)
        if aut or ouv:
            return (aut or None), (ouv or None)
    return None, None


def besoin_enseignants(sec_effectifs, pers, rapport=None):
    """3116 : les enseignants sont attribués selon les classes AUTORISÉES (comme DOSP / memp-cp : déficit = présents - autorisées).
    Deux angles : selon les classes autorisées (base du besoin ; à défaut de valeur officielle, les classes ouvertes) et selon les
    classes ouvertes (rapport de rentrée, sinon effectifs). Renvoie {"classes" (besoin retenu), "enseignants" (tenant une classe),
    "manque", "surplus" (selon le besoin retenu), "base" ("aut"|"ouv"), "aut", "ouv", "ecart" (ouvertes - autorisées),
    "manque_ouv", "surplus_ouv"}."""
    e = effectifs(sec_effectifs)
    ens = enseignants(pers)
    tenant = sum(1 for p in ens["liste"] if (p.get("classe") or p.get("role") == "enseignant"))
    aut, ouv_rap = classes_officielles(rapport)
    ouv = ouv_rap if ouv_rap else e["classes"]
    base = "aut" if aut else "ouv"
    besoin = aut if aut else ouv
    d, d_ouv = besoin - tenant, ouv - tenant
    return {"classes": besoin, "enseignants": tenant, "manque": max(0, d), "surplus": max(0, -d), "base": base,
            "aut": aut, "ouv": ouv, "ecart": (ouv - aut) if aut else None,
            "manque_ouv": max(0, d_ouv), "surplus_ouv": max(0, -d_ouv)}


def cep(sec):
    """Section « cep » → {"candidats_g", "candidats_f", "candidats", "admis_g", "admis_f", "admis" (None si
    résultats inconnus), "taux", "taux_g", "taux_f", "cm1", "cm2"}."""
    sec = sec or {}
    cg, cf = entier(sec.get("candidats_g")), entier(sec.get("candidats_f"))
    connu = sec.get("admis_g") is not None or sec.get("admis_f") is not None
    ag, af = (entier(sec.get("admis_g")), entier(sec.get("admis_f"))) if connu else (None, None)
    adm = (ag + af) if connu else None
    return {"candidats_g": cg, "candidats_f": cf, "candidats": cg + cf, "admis_g": ag, "admis_f": af, "admis": adm,
            "taux": taux(adm, cg + cf) if connu else None, "taux_g": taux(ag, cg) if connu else None,
            "taux_f": taux(af, cf) if connu else None,
            "cm1": entier(sec.get("cm1_g")) + entier(sec.get("cm1_f")), "cm1_g": entier(sec.get("cm1_g")),
            "cm1_f": entier(sec.get("cm1_f")), "cm2": entier(sec.get("cm2_g")) + entier(sec.get("cm2_f"))}


def cumul(dicts, cles):
    """Somme clé par clé (None ignorés ; None si toutes les valeurs sont None)."""
    out = {}
    for k in cles:
        vals = [d.get(k) for d in dicts if d.get(k) is not None]
        out[k] = sum(vals) if vals else None
    return out
