# -*- coding: utf-8 -*-
"""v2.4.9 : fabrique MAJ-CODE.zip + MAJ-CODE.json (mise à jour automatique des applications installées).
v2.9.86 : un paquet par GROUPE d'éditions, pour ne plus envoyer à chacun ce dont il ne se sert pas :
  - MAJ-CODE.*          : tout (application de l'enseignant du primaire ; anciennes versions de l'application) ;
  - MAJ-CODE-prim.*     : écoles, circonscriptions, DDEMP (sans la banque d'épreuves ni les documents du secondaire) ;
  - MAJ-CODE-sec.*      : applications du secondaire (sans les documents du primaire).
Contenu : code/ (modules .py + modeles/) et web/ (templates + static). Lancé par GitHub Actions avant la publication ;
les fichiers sont joints à la version « latest » : les applications installées les téléchargent seules.
Ce module n'utilise que la bibliothèque standard (la fabrication des paquets n'installe aucune dépendance)."""
import glob
import hashlib
import json
import os
import re
import sys
import zipfile

RACINE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
EXCLUS = {"gescol_serveur.py", "scolaris_serveur.py", "wsgi.py", "demo.py", "amorcage.py"}
GROUPES = ("", "prim", "sec")


def version():
    m = re.search(r'^VERSION = "([^"]+)"', open(os.path.join(RACINE, "config.py"), encoding="utf-8").read(), re.M)
    return m.group(1)


def _lire_cycles(fichier, motif, prefixe, out):
    p = os.path.join(RACINE, fichier)
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            for ligne in f:
                m = re.match(motif, ligne)
                if m:
                    out[prefixe + m.group(1)] = m.group(2)
    return out


def cycles_fichiers():
    """{chemin relatif a static/ : cycle (primaire, secondaire, tous)} lu dans m_docs_peda.py et m_textes.py sans les importer."""
    out = {}
    _lire_cycles("m_docs_peda.py", r'\s*\("([^"]+\.pdf)",\s*".*?",\s*"(primaire|secondaire|tous)"', "documents_pedagogiques/", out)
    _lire_cycles("m_textes.py", r'\s*\{"fichier":\s*"([^"]+\.pdf)".*?"cycle":\s*"(primaire|secondaire|tous)"', "textes_officiels/", out)
    return out


def exclu(groupe, rel, cycles=None):
    """rel : chemin relatif a static/ (avec /). Vrai si le groupe ne l'emporte pas."""
    if groupe == "prim":
        if rel.startswith("figures_epreuves/"):
            return True
        if re.match(r"banque_secondaire(_\d+)?\.json(\.gz)?$", rel):
            return True
        cycles = cycles_fichiers() if cycles is None else cycles
        return rel.startswith("documents_pedagogiques/") and cycles.get(rel) == "secondaire"
    if groupe == "sec":
        if rel.startswith("cahiers_officiels/"):
            return True
        cycles = cycles_fichiers() if cycles is None else cycles
        return rel.startswith(("documents_pedagogiques/", "textes_officiels/")) and cycles.get(rel) == "primaire"
    return False


def ajouter_dossier(z, src, dest, groupe="", static=False, cycles=None):
    for dossier, _, fichiers in os.walk(src):
        if "__pycache__" in dossier:
            continue
        for f in fichiers:
            if f.endswith((".pyc", ".orig", ".avant")):
                continue
            p = os.path.join(dossier, f)
            if static and exclu(groupe, os.path.relpath(p, src).replace(os.sep, "/"), cycles):
                continue
            z.write(p, os.path.join(dest, os.path.relpath(p, src)).replace(os.sep, "/"))


def fabriquer(sortie, groupe=""):
    suf = ("-" + groupe) if groupe else ""
    zp = os.path.join(sortie, "MAJ-CODE" + suf + ".zip")
    cycles = cycles_fichiers()
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(glob.glob(os.path.join(RACINE, "*.py"))):
            if os.path.basename(f) not in EXCLUS:
                z.write(f, "code/" + os.path.basename(f))
        ajouter_dossier(z, os.path.join(RACINE, "modeles"), "code/modeles")
        ajouter_dossier(z, os.path.join(RACINE, "templates"), "web/templates")
        ajouter_dossier(z, os.path.join(RACINE, "static"), "web/static", groupe, True, cycles)
    h = hashlib.sha256(open(zp, "rb").read()).hexdigest()
    # v2.9.2 : liste des fichiers (empreinte + taille) : l'application ne télécharge que ceux qui ont changé
    fichiers = {}
    with zipfile.ZipFile(zp) as z:
        for i in z.infolist():
            if not i.is_dir():
                fichiers[i.filename] = [hashlib.sha256(z.read(i)).hexdigest(), i.file_size]
    man = json.dumps({"version": version(), "fichiers": fichiers}, sort_keys=True, separators=(",", ":")).encode("utf-8")
    open(os.path.join(sortie, "MAJ-MANIFESTE" + suf + ".json"), "wb").write(man)
    info = {"version": version(), "sha256": h, "taille": os.path.getsize(zp), "manifeste": hashlib.sha256(man).hexdigest()}
    if groupe:
        info["groupe"] = groupe
        info["zip_nom"] = "MAJ-CODE" + suf + ".zip"
        info["manifeste_nom"] = "MAJ-MANIFESTE" + suf + ".json"
    json.dump(info, open(os.path.join(sortie, "MAJ-CODE" + suf + ".json"), "w"), indent=1)
    return info


def main():
    sortie = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RACINE, "sortie_maj")
    os.makedirs(sortie, exist_ok=True)
    for g in GROUPES:
        print(g or "complet", fabriquer(sortie, g))


if __name__ == "__main__":
    main()
