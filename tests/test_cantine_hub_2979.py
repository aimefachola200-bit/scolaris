# -*- coding: utf-8 -*-
"""Espace Cantine (m_cantine_hub) : règles de calcul, registre, stock, dépenses, trésorerie, jardin, scan.
Les tests qui ont besoin de l'application tournent dans un sous-processus (édition 'privee')."""
import os
import subprocess
import sys
import unittest
from datetime import date, timedelta

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)

SCRIPT = r'''
import os, sys, tempfile, html, base64, io, json
os.environ["SCOLARIS_EDITION"] = "privee"
os.environ["SCOLARIS_DATA"] = tempfile.mkdtemp(prefix="hub_")
sys.path.insert(0, os.getcwd())
from app import app
import config
from datetime import date, timedelta
from werkzeug.security import generate_password_hash
app.config["TESTING"] = True
c = app.test_client()
with app.app_context():
    from app import ex, q
    ex("UPDATE utilisateurs SET mdp_hash=?, doit_changer_mdp=0 WHERE identifiant='admin'", (generate_password_hash("admin123"),))
assert c.post("/login", data={"identifiant": "admin", "mdp": "admin123"}).status_code == 302
T = lambda r: html.unescape(r.data.decode())
def Q(sql, p=(), un=False):
    with app.app_context():
        return q(sql, p, un=un)
def ok(cond, msg):
    if not cond: print("ECHEC:", msg); sys.exit(1)
for u in ["/cantine/espace", "/cantine/espace/registre", "/cantine/espace/effectifs", "/cantine/espace/stock", "/cantine/espace/depenses",
          "/cantine/espace/tresorerie", "/cantine/espace/menus", "/cantine/espace/simulateur", "/cantine/espace/rapport", "/cantine/espace/jardin",
          "/cantine/espace/jardin/production", "/cantine/espace/jardin/conseiller?c=cultures", "/cantine/espace/jardin/conseiller?c=etapes",
          "/cantine/espace/jardin/rapport", "/cantine/espace/parametres", "/cantine/espace/scans", "/cantine/espace/scans/nouveau"]:
    r = c.get(u); ok(r.status_code == 200, f"{u} -> {r.status_code}")
ok("Compléter les effectifs" in T(c.get("/cantine/espace")), "bandeau effectifs")
ok(c.get("/cantine/espace/rapport.pdf").data.startswith(b"%PDF"), "pdf rapport")
ok(c.get("/cantine/espace/jardin/rapport.pdf").data.startswith(b"%PDF"), "pdf jardin")
ok("Aucune production enregistrée" in T(c.get("/cantine/espace/jardin/production")), "jardin vide")
ok(c.get("/cantine/espace/rapport.xlsx").status_code == 200, "xlsx rapport")
ok(c.get("/cantine/espace/scans.xlsx").status_code == 200, "xlsx scans")
ok("/cantine/espace" in T(c.get("/")), "lien de menu")
# T1 effectifs
c.post("/cantine/espace/effectifs", data={"classe": "CM1", "f": "40", "g": "60"})
ok("100" in T(c.get("/cantine/espace/effectifs")), "total effectifs 100")
# vivres + menus types
c.post("/cantine/espace/stock/vivres-type"); c.post("/cantine/espace/menus/types")
ok(Q("SELECT COUNT(*) n FROM cantine_menus", un=True)["n"] == 8, "8 menus")
riz = Q("SELECT * FROM cantine_vivres WHERE nom='Riz'", un=True)
# T2 dotation 100 kg maïs / riz
d0 = date.today().isoformat()
c.post("/cantine/espace/stock", data={"date": d0, "vivre_id": riz["id"], "quantite": "100", "source": "PNASI", "valeur": "40000"})
ok(Q("SELECT SUM(quantite) s FROM cantine_stock_mouvements WHERE vivre_id=?", (riz["id"],), un=True)["s"] == 100, "dotation 100")
ok(Q("SELECT prix_unitaire p FROM cantine_stock_mouvements WHERE vivre_id=?", (riz["id"],), un=True)["p"] == 400, "prix 400")
for nom, qt in (("Poisson", "50"), ("Huile", "10"), ("Sel", "5")):
    v = Q("SELECT * FROM cantine_vivres WHERE nom=?", (nom,), un=True)
    c.post("/cantine/espace/stock", data={"date": d0, "vivre_id": v["id"], "quantite": qt, "source": "Don"})
# T3 registre : 100 élèves, Riz gras + poisson
menu = Q("SELECT * FROM cantine_menus WHERE nom LIKE 'Riz gras%'", un=True)
ok(menu, "menu riz gras")
r = c.post("/cantine/espace/registre", data={"date": d0, "menu_id": menu["id"], "effectif_reel": "100", "action": "enregistrer"}, follow_redirects=True)
ok("riz" in T(r).lower() and "15" in T(r), "conso affichee")
ok(Q("SELECT COUNT(*) n FROM cantine_stock_mouvements WHERE type='sortie'", un=True)["n"] == 0, "pas de sortie avant validation")
c.post("/cantine/espace/registre", data={"date": d0, "menu_id": menu["id"], "effectif_reel": "100", "action": "valider"}, follow_redirects=True)
def sortie(nom):
    return Q("SELECT m.quantite FROM cantine_stock_mouvements m JOIN cantine_vivres v ON v.id=m.vivre_id WHERE m.type='sortie' AND v.nom=?", (nom,), un=True)["quantite"]
ok(abs(sortie("Riz") - 15) < 1e-9, "riz 15 kg")
ok(abs(sortie("Huile") - 1) < 1e-9, "huile 1 L")
ok(abs(sortie("Sel") - 0.3) < 1e-9, "sel 0,3 kg")
# revalidation : pas de doublon
c.post("/cantine/espace/registre", data={"date": d0, "menu_id": menu["id"], "effectif_reel": "100", "action": "valider"})
ok(Q("SELECT COUNT(*) n FROM cantine_stock_mouvements WHERE type='sortie' AND vivre_id=?", (riz["id"],), un=True)["n"] == 1, "une seule sortie")
# R9 congé
c.post("/cantine/espace/parametres", data={"action": "conge", "libelle": "Vacances", "debut": "2030-01-01", "fin": "2030-01-10"})
r = c.post("/cantine/espace/registre", data={"date": "2030-01-05", "menu_id": menu["id"], "effectif_reel": "10", "action": "enregistrer"}, follow_redirects=True)
ok("congé" in T(r) and Q("SELECT COUNT(*) n FROM cantine_registre WHERE date='2030-01-05'", un=True)["n"] == 0, "conge bloque")
# T5 dépense et solde
c.post("/cantine/espace/parametres", data={"action": "params", "prix_repas": "50", "solde_initial": "20000", "r_cereale": "150", "r_legumineuse": "60", "r_legumes": "175", "r_proteine": "60", "r_huile": "10", "r_sel": "3"})
c.post("/cantine/espace/depenses", data={"date": d0, "nature": "Achat tomates", "montant": "5000", "justificatif": "reçu 1"})
ok("15 000" in T(c.get("/cantine/espace/tresorerie")), "solde 15 000")
ok("20 000" in T(c.get("/cantine/espace/tresorerie")), "solde initial")
# T4 alerte : sel 5 - 0,3 > seuil 2 ; huile 10-1 > 3 ; riz 85 > 10 : puis grosse sortie
# simulateur
r = c.get(f"/cantine/espace/simulateur?effectif=100&jours=10&menu={menu['id']}")
ok("Riz" in T(r) and "150" in T(r), "simulateur riz 150 kg")
# T6/T7 jardin
amorce = c.get("/cantine/espace/jardin")
art = Q("SELECT * FROM jardin_articles WHERE nom='Arrosoir 12 L'", un=True)
c.post("/cantine/espace/jardin", data={"action": "article", "id": art["id"], "quantite": "2", "sens": "recu"})
c.post("/cantine/espace/jardin", data={"action": "article", "id": art["id"], "quantite": "1", "sens": "sorti"})
a2 = Q("SELECT * FROM jardin_articles WHERE id=?", (art["id"],), un=True); ok(a2["recu"] - a2["sorti"] == 1, "arrosoir en stock 1")
v = Q("SELECT * FROM cantine_vivres WHERE nom='Légumes feuilles'", un=True)
c.post("/cantine/espace/jardin", data={"action": "recolte", "date": d0, "culture": "Gboman", "quantite": "10", "u_cantine": "6"})
rec = Q("SELECT * FROM jardin_recoltes", un=True)
ok(rec["quantite"] - rec["u_cantine"] == 4, "restant 4")
ok(Q("SELECT SUM(quantite) s FROM cantine_stock_mouvements WHERE vivre_id=? AND type='entree'", (v["id"],), un=True)["s"] == 6, "stock legumes +6")
r = c.post("/cantine/espace/jardin", data={"action": "recolte", "date": d0, "culture": "Gboman", "quantite": "5", "u_cantine": "9"}, follow_redirects=True)
ok("dépasse" in T(r), "total utilise > recolte refuse")
# T8 conseiller
c.post("/cantine/espace/jardin/conseiller", data={"action": "culture", "culture": "Tomate", "date_semis": "2026-12-11"})
r = T(c.get("/cantine/espace/jardin/conseiller?c=cultures"))
ok("05/01/2027" in r and "11/03/2027" in r, "dates tomate")
# T13 scan
px = base64.b64encode(__import__("zlib").compress(b"x")).decode()
from PIL import Image
b = io.BytesIO(); Image.new("RGB", (60, 80), "white").save(b, "JPEG"); img = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
r = c.post("/cantine/espace/scans/enregistrer", json={"type": "Dotation", "date": d0, "item": "Riz", "quantite": "50", "unite": "kg", "pages": [img, img, img]})
ok(r.status_code == 200 and r.get_json()["ok"], "scan enregistre")
sid = r.get_json()["id"]
pdf = c.get(f"/cantine/espace/scans/{sid}/fichier").data
ok(pdf.startswith(b"%PDF") and pdf.count(b"/Type /Page") >= 3, "pdf 3 pages")
avant = Q("SELECT COUNT(*) n FROM cantine_stock_mouvements WHERE vivre_id=? AND type='entree'", (riz["id"],), un=True)["n"]
c.post(f"/cantine/espace/scans/{sid}/valider")
ok(Q("SELECT COUNT(*) n FROM cantine_stock_mouvements WHERE vivre_id=? AND type='entree'", (riz["id"],), un=True)["n"] == avant + 1, "stock +50 apres validation")
ok(c.get("/cantine/espace/scans.xlsx").status_code == 200, "excel scans")
# scan dépense : exclue tant que non validée
r = c.post("/cantine/espace/scans/enregistrer", json={"type": "Dépense", "date": d0, "item": "Tomates", "montant": "3000", "nature": "Achat tomates", "pages": [img]})
sid2 = r.get_json()["id"]
ok("15 000" in T(c.get("/cantine/espace/tresorerie")), "depense scannee non comptee avant validation")
c.post(f"/cantine/espace/scans/{sid2}/valider")
ok("12 000" in T(c.get("/cantine/espace/tresorerie")), "depense comptee apres validation")
ok(c.post("/cantine/espace/scans/enregistrer", json={"type": "Dotation", "pages": []}).status_code == 400, "0 page refuse")
# suppression de preuve : la saisie reste
c.post(f"/cantine/espace/scans/{sid2}/supprimer")
ok("12 000" in T(c.get("/cantine/espace/tresorerie")), "saisie gardee")
print("OK")
'''


class TestPurs(unittest.TestCase):
    def test_calculs(self):
        import m_cantine_hub as M
        r = {"cereale": 150, "huile": 10, "sel": 3}
        v = {1: {"id": 1, "unite": "kg"}, 2: {"id": 2, "unite": "litre"}, 3: {"id": 3, "unite": "kg"}}
        c = M.consommation({"cereale": 1, "huile": 2, "sel": 3}, {}, r, 100, v)
        self.assertEqual((c[1][0], c[2][0], c[3][0]), (15.0, 1.0, 0.3))
        c = M.consommation({"cereale": 1}, {"cereale": 200}, r, 100, v)          # ration du menu prioritaire
        self.assertEqual(c[1][0], 20.0)
        self.assertEqual(M.consommation({"cereale": 1}, {"cereale": 0}, r, 100, v), {})   # 0 = non servi
        self.assertEqual(M.dates_culture("Tomate", date(2026, 12, 11)), (date(2027, 1, 5), date(2027, 3, 11)))
        self.assertEqual(M.dates_culture("Gboman", date(2026, 12, 11))[0], None)
        self.assertEqual(M.saison(date(2026, 12, 11)), "Saison sèche (harmattan)")
        self.assertEqual(M.saison(date(2026, 7, 1)), "Saison des pluies")
        self.assertEqual(M.diviseur_unite("sac de 50 kg"), 50000.0)
        self.assertEqual(M.entier("5 000"), 5000)
        self.assertIsNone(M.entier("12,5"))


class TestEspace(unittest.TestCase):
    def test_espace_complet(self):
        r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-3000:])
        self.assertIn("OK", r.stdout)


if __name__ == "__main__":
    unittest.main()
