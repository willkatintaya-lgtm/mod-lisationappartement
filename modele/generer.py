#!/usr/bin/env python3
"""Génère le plan 2D, la maquette IFC et la vue 3D web à partir de parametres.yaml.

Usage : python3 modele/generer.py [--variante v2]
Une variante (modele/variantes/NOM.yaml) reprend l'appartement avec ses propres choix ; ses fichiers vont dans sorties/NOM/.
Repère : x vers la droite (mur de la fenêtre en x=0), y vers le haut du croquis, z vertical. Unité : cm.
"""
import json
import math
import re
import sys
from pathlib import Path

import yaml

ICI = Path(__file__).parent
VARIANTE = sys.argv[sys.argv.index("--variante") + 1] if "--variante" in sys.argv else None
SORTIES = ICI.parent / "sorties" / VARIANTE if VARIANTE else ICI.parent / "sorties"


# ---------------------------------------------------------------- paramètres
def charger():
    brut = yaml.safe_load((ICI / "parametres.yaml").read_text())
    var = yaml.safe_load((ICI / "variantes" / f"{VARIANTE}.yaml").read_text()) if VARIANTE else {}
    if var.get("agencement"):
        brut["agencement"] = var.pop("agencement")
    vals, table = {"variante": var}, []
    for section, items in brut.items():
        vals[section] = {}
        for nom, (v, origine, note) in items.items():
            vals[section][nom] = v
            table.append({"section": section, "nom": nom, "valeur": v, "origine": origine, "note": note})
    return vals, table


# ---------------------------------------------------------------- mobilier acté (conversation « Lit-canapé hybride »)
MOBILIER = {  # groupe de la page source → libellé et couleur sur le plan
    "armoire": ("Armoire-lit", "#c9b48f"), "canape": ("Canapé", "#a7b6a2"), "table": ("Table Levante", "#b08a5e"),
    "rangement": ("Rangement mural", "#a3b296"), "bureau": ("Bureau rabattable", "#a3b296"), "bureau2": ("Table de cuisine rabattable", "#a3b296"),
}


def charger_mobilier():
    """Boîtes d'encombrement des meubles actés, converties dans le repère de l'appartement (cm).

    La page source a son propre repère : x le long du mur de l'armoire (wallR = coin fenêtre), y depuis ce mur.
    Ici : x = wallR − x_source (0 au mur de la fenêtre), y = 284 − y_source (0 au mur du radiateur)."""
    f = ICI / "mobilier_boites.json"
    if not f.exists():
        return None
    src = json.loads(f.read_text())
    wR, rD = src["repere"]["wallR"], src["repere"]["roomD"]

    def conv(liste):
        out = []
        for b in liste:
            x0, x1, y0, y1 = wR - b["hi"][0], wR - b["lo"][0], rD - b["hi"][1], rD - b["lo"][1]
            g = b["groupe"]
            g = "armoire" if g in ("meuble", "lit", "meca", "mur") else g.replace("_vis", "")
            out.append({"nom": b["nom"], "groupe": g, "poly": rect(x0, y0, x1, y1), "z0": b["lo"][2], "z1": b["hi"][2]})
        return out
    return {"modes": {m: conv(l) for m, l in src["modes"].items()}, "fixes": {k: conv(l) for k, l in src["fixes"].items()}}


def emprises(boites):
    """Emprise au sol de chaque meuble (union des boîtes d'un même groupe ; colonnes du rangement à part)."""
    res = {}
    for b in boites:
        if b["nom"].startswith("rail") or b["nom"].startswith("butee"):
            continue
        cle = b["nom"] if b["groupe"] == "rangement" and b["nom"] != "rangement_bandeau" else b["groupe"]
        if b["nom"] == "rangement_bandeau":
            continue
        xs, ys = [p_[0] for p_ in b["poly"]], [p_[1] for p_ in b["poly"]]
        r = res.setdefault(cle, {"groupe": b["groupe"], "x0": 1e9, "y0": 1e9, "x1": -1e9, "y1": -1e9, "z1": 0})
        r["x0"], r["y0"], r["x1"], r["y1"] = min(r["x0"], *xs), min(r["y0"], *ys), max(r["x1"], *xs), max(r["y1"], *ys)
        r["z1"] = max(r["z1"], b["z1"])
    return res


# ---------------------------------------------------------------- géométrie
def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def aire(poly):
    s = 0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        s += x0 * y1 - x1 * y0
    return abs(s) / 2 / 1e4  # m²


def construire(p):
    g, pp, k, pl, en, sb = (p[s] for s in ("general", "piece_principale", "kitchenette", "placard", "entree", "salle_de_bain"))
    H, HP, C, E = g["hauteur_plafond"], g["hauteur_portes"], g["ep_cloison"], g["ep_mur_exterieur"]
    L, W = pp["longueur"], pp["largeur"]

    # Lignes de référence
    x_fond_niche = L + k["niche_profondeur"]            # fond de la kitchenette
    x_k = x_fond_niche + C                              # face côté SDB / entrée
    y_niche = W - k["niche_largeur"]                    # bas de la niche
    sdb_prof = sb["douche_profondeur"] + sb["muret_epaisseur"] + sb["zone_wc"]
    y_sdb = W - sdb_prof                                # mur SDB côté entrée (face SDB)
    y_ent = y_sdb - C                                   # même mur, face entrée
    diag = sb["pan_coupe"] / math.sqrt(2)
    x_douche = x_k + sb["douche_largeur"]
    x_muret = x_douche + diag                           # face gauche du muret côté lavabo
    x_lav = x_muret + sb["muret_epaisseur"]
    x_sdb = x_lav + sb["mur_lavabo"]                    # mur droit de la SDB
    x_ent_bas0 = L + C
    x_ent_bas1 = x_ent_bas0 + en["longueur_bas"]
    x_porte_sdb0 = x_k + en["mur_sdb_avant_porte"]
    x_porte_sdb1 = x_porte_sdb0 + sb["porte_largeur"]
    x_ent_haut1 = x_porte_sdb1 + en["mur_sdb_apres_porte"]
    y_plac = y_ent - pl["mur_avant_placard"]            # façade du placard
    y_douche = W - sb["douche_profondeur"]

    murs = []
    deposees = p.get("variante", {}).get("sans_vantail", [])
    au_choix = p.get("variante", {}).get("portes") or {}   # portes proposées à la place, au choix dans la page

    def mur(nom, p1, p2, ep, ouvertures=(), h=H):
        """Mur dont le corps est à GAUCHE du sens p1 → p2."""
        for o in ouvertures:
            if o["nom"] in deposees:   # porte déposée : il reste le passage
                o["origine"], o["type"], o["nom"] = o["nom"], "passage", "Passage (" + o["nom"].lower() + " déposée)"
                o["choix"] = au_choix.get(o["origine"])
        murs.append({"nom": nom, "p1": p1, "p2": p2, "ep": ep, "h": h, "ouv": list(ouvertures)})

    lg_entree = math.hypot(x_ent_haut1 - x_ent_bas1, y_ent)
    mur("Mur fenêtre", (0, -E), (0, W + E), E, [dict(
        type="fenetre", nom="Fenêtre", pos=E + pp["fenetre_dist_angle"], larg=pp["fenetre_largeur"],
        allege=pp["fenetre_allege"], h=pp["fenetre_hauteur"], cadre=pp["fenetre_cadre"],
        vitres=[pp["fenetre_vitre_1"], pp["fenetre_vitre_2"]], montant=pp["fenetre_montant"])])
    mur("Mur long (radiateur)", (x_ent_bas1 + E, 0), (0, 0), E)
    mur("Mur long (kitchenette, SDB)", (0, W), (x_sdb + E, W), E)
    mur("Mur droit SDB", (x_sdb, W + E), (x_sdb, y_ent), E)
    # Le retour commence à la face côté entrée de la cloison : plus haut, il doublait la cloison et le mur droit (faces confondues)
    mur("Retour palier", (x_sdb + E, y_ent), (x_ent_haut1, y_ent), E - C)
    mur("Mur porte d'entrée", (x_ent_haut1, y_ent), (x_ent_bas1, 0), E, [dict(
        type="porte", nom="Porte d'entrée", pos=max(0, lg_entree - en["porte_entree_largeur"]),
        larg=min(en["porte_entree_largeur"], lg_entree), allege=0, h=HP, charniere="fin", sens=-1)])
    mur("Cloison pièce / entrée", (L, y_niche - C), (L, 0), C, [dict(
        type="porte", nom="Porte pièce principale",
        pos=y_niche - C - pp["porte_dist_angle"] - pp["porte_largeur"], larg=pp["porte_largeur"],
        allege=0, h=HP, charniere="fin", sens=1)])
    # elle s'arrête à la cloison du fond : plus loin, elle la doublait (faces confondues, bande noire dans les rendus, côté WC)
    mur("Cloison kitchenette / placard", (x_fond_niche, y_niche), (L, y_niche), C)
    mur("Cloison fond kitchenette", (x_fond_niche, W), (x_fond_niche, y_plac), C)
    mur("Cloison SDB / entrée", (x_sdb, y_sdb), (x_k, y_sdb), C, [dict(
        type="porte", nom="Porte SDB", pos=x_sdb - x_porte_sdb1, larg=sb["porte_largeur"],
        allege=0, h=HP, charniere="debut", sens=-1)])
    mur("Façade placard", (x_ent_bas0, y_plac), (x_fond_niche, y_plac), C, [dict(
        type="placard", nom="Portes du placard", pos=2, larg=x_fond_niche - x_ent_bas0 - 4, allege=0, h=HP)])
    mur("Muret douche (bas)", (x_k + sb["muret_bas_longueur"], y_douche), (x_k, y_douche), sb["muret_epaisseur"])
    mur("Muret douche (côté)", (x_muret, W), (x_muret, W - sb["muret_cote_longueur"]), sb["muret_epaisseur"])

    pieces = [
        {"nom": "Pièce principale", "poly": [(0, 0), (L, 0), (L, y_niche), (x_fond_niche, y_niche), (x_fond_niche, W), (0, W)],
         "couleur": "#b3a78f", "tex": "lino", "label": (L * 0.42, W * 0.5)},
        {"nom": "Entrée", "poly": [(x_ent_bas0, 0), (x_ent_bas1, 0), (x_ent_haut1, y_ent), (x_k, y_ent), (x_k, y_plac), (x_ent_bas0, y_plac)],
         "couleur": "#b3a78f", "tex": "lino", "label": ((x_k + x_ent_haut1) / 2, y_ent * 0.45)},
        {"nom": "Salle de bain", "poly": [(x_k, y_sdb), (x_sdb, y_sdb), (x_sdb, W), (x_douche + diag, W), (x_douche, W), (x_k, W)],
         "couleur": "#9a9893", "tex": "granite", "label": ((x_k + x_sdb) / 2 + 15, y_sdb + 55)},
        {"nom": "Placard", "poly": rect(x_ent_bas0, y_plac + C, x_fond_niche, y_niche - C),
         "couleur": "#b3a78f", "tex": "lino", "label": ((x_ent_bas0 + x_fond_niche) / 2, (y_plac + y_niche) / 2)},
    ]
    for pc in pieces:
        pc["aire"] = round(aire(pc["poly"]), 2)

    objets = []

    def objet(nom, poly, z0, z1, couleur, cat="mobilier", tex=None, trous=None, cuve=None):
        objets.append({"nom": nom, "poly": poly, "z0": z0, "z1": z1, "couleur": couleur, "cat": cat, "tex": tex,
                       "trous": trous or [], "cuve": cuve, "forme": None})

    def forme(nom, genre, c, r, couleur, axe=(0, 0, 1), l=0.0, r2=None):
        """Cylindre, cône ou sphère orienté librement (bouche d'aération, lampes…). c = centre, axe = direction, l = longueur."""
        enc = max(r, r2 or 0, l / 2)
        objets.append({"nom": nom, "poly": rect(c[0] - enc, c[1] - enc, c[0] + enc, c[1] + enc), "z0": c[2] - enc, "z1": c[2] + enc,
                       "couleur": couleur, "cat": "mobilier", "tex": None, "trous": [], "cuve": None,
                       "forme": {"type": genre, "c": list(c), "axe": list(axe), "r": r, "r2": r if r2 is None else r2, "l": l}})

    def disque(cx_, cy_, r, n=20):
        return [(cx_ + r * math.cos(2 * math.pi * i / n), cy_ + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

    dalle = [(-E, -E), (x_ent_bas1 + E, -E), (x_ent_haut1 + E, y_sdb - E), (x_sdb + E, y_sdb - E), (x_sdb + E, W + E), (-E, W + E)]
    objet("Dalle", dalle, -20, 0, "#8d8a84", "dalle")
    objet("Pan coupé douche", [(x_douche, W), (x_muret, W), (x_muret, W - diag)], 0, H, "#8b7868", "mur")

    # Kitchenette
    z_plan = k["plan_hauteur"]
    z_sous = z_plan - k["plan_epaisseur"]
    x_plan0 = x_fond_niche - k["plan_profondeur"]
    ym_cuis = (y_niche + W) / 2
    objet("Réfrigérateur (sous la plaque)", rect(x_plan0 + 2, y_niche, x_fond_niche, ym_cuis - 0.3), 0, z_sous, "#f2f0ea")
    xc = (x_plan0 + x_fond_niche) / 2
    y_ev = W - k["evier_dist_mur"] - k["evier_longueur"]
    ex0, ex1, ey0, ey1 = xc - k["evier_largeur"] / 2, xc + k["evier_largeur"] / 2, y_ev, y_ev + k["evier_longueur"]
    # Évier inox à encastrer (photos) : table de 47 × 43,5, cuve aux angles arrondis, rebord arrière de ~9 cm pour le mitigeur
    def arrondi(xa, ya, xb, yb, r, n=6):
        pts = []
        for cxx, cyy, a0 in ((xb - r, yb - r, 0), (xa + r, yb - r, 90), (xa + r, ya + r, 180), (xb - r, ya + r, 270)):
            pts += [(cxx + r * math.cos(math.radians(a0 + 90 * i / n)), cyy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
        return pts
    cuve_ev = arrondi(ex0 + 2.5, ey0 + 3.5, ex1 - 9.5, ey1 - 3.5, 6)
    decoupe = arrondi(ex0 + 1.9, ey0 + 2.9, ex1 - 8.9, ey1 - 2.9, 6.6)
    z_bac = k["evier_fond"]  # sol → fond de la cuve
    objet("Meuble sous évier", rect(x_plan0 + 2, ym_cuis + 0.3, x_fond_niche, W), 0, z_bac - 1, "#f2f0ea")
    objet("Meuble sous évier (partie haute)", rect(x_plan0 + 2, ym_cuis + 0.3, x_fond_niche, W), z_bac - 1, z_sous, "#f2f0ea", trous=[decoupe])
    objet("Joint entre réfrigérateur et meuble", rect(x_plan0 + 2.4, ym_cuis - 0.3, x_fond_niche, ym_cuis + 0.3), 0, z_sous, "#b9b6ae")
    objet("Plan de travail", rect(x_plan0, y_niche, x_fond_niche, W), z_sous, z_plan, "#ecebe6", trous=[decoupe])
    inox, ep = "#aeb5bb", 0.6
    objet("Évier (table inox 47 × 43,5)", rect(ex0, ey0, ex1, ey1), z_plan, z_plan + 0.35, inox, trous=[cuve_ev])
    objet("Évier (parois de cuve)", decoupe, z_bac, z_plan, inox, trous=[cuve_ev])
    objet("Évier (fond de cuve)", decoupe, z_bac - ep, z_bac, "#9aa1a7")
    objet("Évier (trop-plein)", rect(ex1 - 9.56, (ey0 + ey1) / 2 - 2.2, ex1 - 9.5, (ey0 + ey1) / 2 + 2.2), z_plan - 6.5, z_plan - 3.5, "#3c4044")
    objet("Bonde évier (anneau)", disque((ex0 + ex1 - 7) / 2, (ey0 + ey1) / 2, 4.2, 24), z_bac, z_bac + 0.3, "#b9bfc4")
    objet("Bonde évier (bouchon)", disque((ex0 + ex1 - 7) / 2, (ey0 + ey1) / 2, 2.6, 20), z_bac + 0.3, z_bac + 0.8, "#1c1c1e")
    objet("Siphon évier (23 cm)", disque((ex0 + ex1 - 7) / 2, (ey0 + ey1) / 2, 4), z_bac - ep - k["evier_siphon"], z_bac - ep, "#8f9499")
    y_pq = y_niche + k["plaque_dist_cloison"] + k["plaque_largeur"]
    px0, px1 = xc - k["plaque_profondeur"] / 2, xc + k["plaque_profondeur"] / 2    # px0 = bord avant, côté pièce
    py0, py1 = y_pq - k["plaque_largeur"], y_pq
    pyc = (py0 + py1) / 2
    objet("Plaque de cuisson (table inox 51 × 28,8)", rect(px0, py0, px1, py1), z_plan, z_plan + 0.5, "#c9cdd0")
    objet("Plaque de cuisson (cuvette)", rect(px0 + 10.5, py0 + 1.6, px1 - 1.6, py1 - 1.6), z_plan + 0.5, z_plan + 0.7, "#b4b9bd")
    objet("Plaque de cuisson (bandeau de commande)", rect(px0 + 1.2, py0 + 1.6, px0 + 9.3, py1 - 1.6), z_plan + 0.5, z_plan + 0.7, "#b4b9bd")
    objet("Foyer arrière en fonte (Ø 18)", disque(px1 - 13.5, pyc, 9, 36), z_plan + 0.7, z_plan + 2.0, "#2b2b2e")
    objet("Foyer avant en fonte (Ø 14,5)", disque(px1 - 31.5, pyc, 7.25, 36), z_plan + 0.7, z_plan + 2.0, "#2b2b2e")
    objet("Pastille rouge du foyer avant", disque(px1 - 31.5, pyc, 1.6, 16), z_plan + 2.0, z_plan + 2.06, "#c0392b")
    for nom_, dy_ in (("gauche", 8.2), ("droite", -8.2)):
        objet(f"Manette {nom_}", disque(px0 + 5, pyc + dy_, 2.1, 20), z_plan + 0.7, z_plan + 2.4, "#1c1c1e")
        objet(f"Voyant {nom_}", disque(px0 + 7.2, pyc + dy_ * 0.42, 0.7, 12), z_plan + 0.7, z_plan + 0.9, "#d23b2a")
    z_fa = z_plan + k["faience_hauteur"]
    objet("Faïence (fond)", rect(x_fond_niche - 0.9, y_niche, x_fond_niche, W), z_plan, z_fa, "#f4f4f1", tex="carrelage")
    objet("Faïence (retour côté placard, 61)", rect(x_fond_niche - k["faience_retour_droit"], y_niche, x_fond_niche, y_niche + 0.9), z_plan, z_fa, "#f4f4f1", tex="carrelage")
    objet("Faïence (retour côté mur, 59,5)", rect(x_fond_niche - k["faience_retour_gauche"], W - 0.9, x_fond_niche, W), z_plan, z_fa, "#f4f4f1", tex="carrelage")
    # Mitigeur de l'évier (photos) : posé sur le rebord arrière, côté plaque ; bec court qui remonte vers la gauche, levier sur le dessus
    rx, ry = ex1 - 4.6, ey0 + 15
    forme("Robinet évier (embase)", "cylindre", (rx, ry, z_plan + 0.9), 2.9, "#d5d8da", l=1.2)
    forme("Robinet évier (corps)", "cylindre", (rx, ry, z_plan + 5.3), 2.3, "#d5d8da", l=10)
    forme("Robinet évier (tête)", "cylindre", (rx, ry, z_plan + 10.9), 2.5, "#d5d8da", l=1.4, r2=1.9)
    bec = (-0.28, 0.88, 0.38)
    forme("Robinet évier (bec)", "cylindre", (rx + bec[0] * 8.5, ry + bec[1] * 8.5, z_plan + 3.2 + bec[2] * 8.5), 1.3, "#d5d8da", axe=bec, l=15, r2=1.1)
    forme("Robinet évier (mousseur)", "cylindre", (rx + bec[0] * 15.6, ry + bec[1] * 15.6, z_plan + 3.2 + bec[2] * 15.6 - 0.9), 1.45, "#d5d8da", l=2.8)
    lev = (-0.26, 0.84, 0.48)
    forme("Robinet évier (levier)", "cylindre", (rx + lev[0] * 4.2, ry + lev[1] * 4.2, z_plan + 11.8 + lev[2] * 4.2), 1.0, "#d5d8da", axe=lev, l=8.5, r2=0.7)
    z_et = z_plan + k["faience_hauteur"] + k["etagere_vide"]
    objet("Étagère haute", rect(x_fond_niche - k["etagere_profondeur"], y_niche, x_fond_niche, W), z_et, z_et + k["etagere_hauteur"], "#f2f0ea")
    x_et0 = x_fond_niche - k["etagere_profondeur"]
    objet("Meuble haut (jonction des deux portes)", rect(x_et0 - 0.3, ym_cuis - 0.3, x_et0, ym_cuis + 0.3), z_et + 1, z_et + k["etagere_hauteur"] - 1, "#9c9a94")
    for nom_, y_, z_, x_, coul_ in (("meuble haut, porte gauche", ym_cuis + 5, z_et + 6, x_et0, "#1c1c1e"), ("meuble haut, porte droite", ym_cuis - 5, z_et + 6, x_et0, "#1c1c1e"),
                                    ("meuble sous évier", ym_cuis + 7, 62, x_plan0 + 2, "#3b2a20")):
        if p.get("variante", {}).get("poignees") == "barres":   # barres verticales, comme les rangements du projet
            objet(f"Poignée barre ({nom_})", rect(x_ - 1.6, y_ - 0.6, x_, y_ + 0.6), z_ - 2, z_ + 10, POIGNEE)
        else:
            forme(f"Bouton rond ({nom_})", "cylindre", (x_ - 1.1, y_, z_), 2.0, coul_, axe=(1, 0, 0), l=2.2, r2=1.5)
    if p.get("variante", {}).get("poignees") == "barres":
        objet("Poignée barre (réfrigérateur)", rect(x_plan0 + 0.4, ym_cuis - 7.6, x_plan0 + 2, ym_cuis - 6.4), 60, 72, POIGNEE)
    z_haut = z_et + k["etagere_hauteur"]
    objet("Panneau orange (fond)", rect(x_fond_niche - 0.8, y_niche, x_fond_niche, W), z_haut, H, "#de7f0e")
    objet("Panneau orange (côté placard)", rect(L, y_niche, x_fond_niche, y_niche + 0.8), z_haut, H, "#de7f0e")
    objet("Panneau orange (côté mur)", rect(L, W - 0.8, x_fond_niche, W), z_haut, H, "#de7f0e")
    # Bouche d'aération ronde, sur le panneau orange, décalée côté évier (d'après ta capture)
    bx, by, bz = x_fond_niche - 2.3, ym_cuis + 22, z_haut + 27
    forme("Bouche d'aération (Ø 13 environ)", "cylindre", (bx, by, bz), 6.5, "#eceae4", axe=(1, 0, 0), l=3)
    forme("Bouche d'aération (centre)", "cylindre", (bx - 1.2, by, bz), 3.6, "#cfccc4", axe=(1, 0, 0), l=1.2)

    # Salle de bain
    objet("Receveur de douche", [(x_k, y_douche), (x_douche, y_douche), (x_douche, W), (x_k, W)], 0, 2, "#9a9893", tex="granite")
    # Habillage taupe de la cabine de douche (vu sur la vidéo)
    objet("Douche (paroi du fond)", rect(x_k, W - 1, x_douche, W), 2, H, "#8b7868")
    objet("Douche (paroi côté kitchenette)", rect(x_k, y_douche, x_k + 1, W), 2, H, "#8b7868")
    objet("Douche (paroi côté WC)", rect(x_k, y_douche, x_k + sb["muret_bas_longueur"], y_douche + 1), 2, H, "#8b7868")
    objet("Douche (paroi côté lavabo)", rect(x_muret - 1, W - sb["muret_cote_longueur"], x_muret, W - diag), 2, H, "#8b7868")
    y_wc = y_sdb + sb["zone_wc"] / 2
    # WC à poser à réservoir attenant, forme d'un pack courant (par exemple Castorama « Urmia » : 36,9 × 62,6 × 76). Les cotes d'ensemble
    # restent celles du modèle (wc_longueur, wc_largeur, proxys) ; le détail (pied, cuvette, abattant, réservoir) est une forme type, pas un relevé.
    lw, bw, blanc, joint = sb["wc_longueur"], sb["wc_largeur"], "#f7f7f5", "#e4e4e0"
    def ovale(x0, x1, demi, n=28, plat=0.0):   # contour en U : droit côté mur (sur « plat » de la longueur), arrondi à l'avant
        xa = x0 + (x1 - x0) * plat
        avant = [(xa + (x1 - xa) * math.cos(a), y_wc + demi * math.sin(a)) for a in (-math.pi / 2 + math.pi * i / n for i in range(n + 1))]
        return [(x0, y_wc - demi)] + avant + [(x0, y_wc + demi)]
    def arrondi(x0, y0, x1, y1, r, n=5):
        pts = []
        for cx_, cy_, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
            pts += [(cx_ + r * math.cos(math.radians(a0 + 90 * i / n)), cy_ + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
        return pts
    xr0, xr1, hr = x_k + 1.5, x_k + 18.5, 77                         # réservoir : 17 de profondeur, 38 de large, dessus à 77
    xb0, xb1 = x_k + 4, x_k + lw                                     # cuvette : du mur jusqu'à wc_longueur
    objet("WC (pied)", ovale(xb0 + 6, xb1 - 14, bw / 2 - 7, plat=0.55), 0, 22, blanc)
    objet("WC (pied, évasement)", ovale(xb0 + 3, xb1 - 7, bw / 2 - 3.5, plat=0.5), 22, 33, blanc)
    bord = ovale(xb0, xb1, bw / 2, plat=0.42)
    cuv = dict(cx=xb0 + (xb1 - xb0) * 0.60, cy=y_wc, ra=(xb1 - xb0) * 0.33, rb=bw / 2 - 4.2)
    trou = [(cuv["cx"] + cuv["ra"] * math.cos(2 * math.pi * i / 40), cuv["cy"] + cuv["rb"] * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    objet("WC (cuvette)", bord, 33, 39.5, blanc, trous=[trou])
    objet("WC (intérieur de la cuvette)", trou, 22, 39.5, "#f1f1ee", cat="cuve", cuve=cuv)
    objet("WC (eau)", [(cuv["cx"] - 4 + 7 * math.cos(2 * math.pi * i / 24), y_wc + 5 * math.sin(2 * math.pi * i / 24)) for i in range(24)], 24.5, 24.8, "#c9dde2")
    objet("WC (abattant)", ovale(xb0 + 9, xb1 + 0.6, bw / 2 + 0.4, plat=0.38), 39.5, 41.6, "#fbfbfa")
    objet("WC (charnières de l'abattant)", rect(xb0 + 7, y_wc - 9, xb0 + 10, y_wc + 9), 39.5, 42.2, joint)
    objet("WC (réservoir)", arrondi(xr0, y_wc - 19, xr1, y_wc + 19, 3), 36, hr - 2, blanc)
    objet("WC (couvercle du réservoir)", arrondi(xr0 - 0.4, y_wc - 19.4, xr1 + 0.6, y_wc + 19.4, 3), hr - 2, hr, "#fbfbfa")
    forme("WC (bouton de chasse)", "cylindre", ((xr0 + xr1) / 2, y_wc, hr + 0.25), 2.6, "#c9cdd0", l=0.5)
    objet("WC (arrivée d'eau)", rect(xr0 + 1, y_wc + 19, xr0 + 4, y_wc + 21), 40, 48, "#c9cdd0")
    y_meu = W - sb["meuble_profondeur"]
    objet("Panneau bois sous le lavabo", rect(x_lav, W - 3, x_sdb, W), 0, sb["meuble_dessous"], "#5a3b28")
    objet("Miroir", rect(x_lav + 22, W - 1, x_lav + 78, W), 98, 185, "#c4d3da")
    # Réglette à tube au-dessus du miroir (modèle indiqué par toi)
    objet("Réglette (boîtier)", rect(x_lav + 22, W - 3.5, x_lav + 78, W), 191.5, 200.5, "#e9dfc6")
    forme("Réglette (tube)", "cylindre", (x_lav + 50, W - 5.2, 196), 3.2, "#fffbe8", axe=(1, 0, 0), l=44)
    for x_ in (x_lav + 25.5, x_lav + 74.5):
        forme("Réglette (embout)", "cylindre", (x_, W - 5.2, 196), 3.7, "#e9dfc6", axe=(1, 0, 0), l=5)
    objet("Placards hauts SDB", rect(x_lav, W - 35, x_sdb, W), 215, H, "#efe6d2")
    cx = x_lav + sb["vasque_marge_muret"] + sb["vasque_longueur"] / 2
    cy = W - sb["meuble_profondeur"] / 2
    ra_v, rb_v, bord = sb["vasque_longueur"] / 2, sb["vasque_largeur"] / 2, 3.5
    ellipse = lambda ra_, rb_: [(cx + ra_ * math.cos(a), cy + rb_ * math.sin(a)) for a in (2 * math.pi * i / 48 for i in range(48))]
    ell, ouverture = ellipse(ra_v, rb_v), ellipse(ra_v - bord, rb_v - bord)
    z_meu, z_fond = sb["meuble_dessus"], sb["evacuation_base"]
    objet("Meuble lavabo", rect(x_lav, y_meu, x_sdb, W), sb["meuble_dessous"], z_meu, "#f4f2ec", trous=[ouverture])
    objet("Vasque (rebord, 56 × 44,4)", ell, z_meu, z_meu + 1, "#fbfbf9", trous=[ouverture])
    objet("Vasque (cuve)", ouverture, z_fond, z_meu + 1, "#f6f6f2", cat="cuve",
          cuve={"cx": cx, "cy": cy, "ra": ra_v - bord, "rb": rb_v - bord})
    r_b = sb["bonde_diametre"] / 2
    objet("Bonde (Ø 6,3)", disque(cx, cy, r_b), z_fond, z_fond + 0.7, "#9aa0a6")
    objet("Bonde (trou Ø 3,8)", disque(cx, cy, 1.9), z_fond + 0.7, z_fond + 0.8, "#3a3d40")
    # Mitigeur du lavabo : corps court, bec incliné vers la bonde, levier sur le dessus (d'après ta capture)
    ty = cy + rb_v - 2.6
    forme("Robinet lavabo (corps)", "cylindre", (cx, ty, z_meu + 5.5), 2.3, "#d5d8da", l=9)
    forme("Robinet lavabo (bec)", "cylindre", (cx, ty - 5.6, z_meu + 6.6), 1.25, "#d5d8da", axe=(0, -1, -0.18), l=11)
    forme("Robinet lavabo (levier)", "cylindre", (cx, ty - 2.6, z_meu + 12.4), 0.7, "#d5d8da", axe=(0, -0.85, 0.5), l=10)
    forme("Robinet lavabo (tête)", "sphere", (cx, ty, z_meu + 10.2), 2.3, "#d5d8da")
    objet("Siphon lavabo (20 cm)", disque(cx, cy, 4), z_fond - sb["evacuation_hauteur"], z_fond, "#8f9499")
    objet("Radiateur SDB", rect(x_sdb - sb["radiateur_largeur"], y_sdb, x_sdb, y_sdb + sb["radiateur_epaisseur"]),
          sb["radiateur_bas"], sb["radiateur_bas"] + sb["radiateur_hauteur"], "#f1f0ec")
    # Pièce principale
    yf0_, zf1_ = pp["fenetre_dist_angle"], pp["fenetre_allege"] + pp["fenetre_hauteur"]
    yc_f = yf0_ + pp["fenetre_largeur"] / 2
    objet("Tablette de fenêtre", rect(0, yc_f - pp["tablette_longueur"] / 2, pp["tablette_profondeur"], yc_f + pp["tablette_longueur"] / 2),
          pp["fenetre_allege"] - pp["tablette_epaisseur"], pp["fenetre_allege"], "#f7f5f0")
    objet("Coffre de volet roulant", rect(0, yf0_ - 6, 14, yf0_ + pp["fenetre_largeur"] + 6), zf1_, min(H - 4, zf1_ + 24), "#f4f4f2")
    r0 = pp["radiateur_dist_angle"]
    # Convecteur Tresco : corps lisse en bas, grille à lames en haut (d'après ta photo)
    rl, rh, re_, rb0 = pp["radiateur_largeur"], pp["radiateur_hauteur"], pp["radiateur_epaisseur"], pp["radiateur_bas"]
    objet("Radiateur (convecteur Tresco)", rect(r0, 1, r0 + rl, 1 + re_), rb0, rb0 + rh, "#f1f0ec")
    objet("Radiateur (fond de grille)", rect(r0 + 1.5, 1 + re_, r0 + rl - 1.5, 1.15 + re_), rb0 + rh - 17, rb0 + rh - 1.5, "#bdb5aa")
    for i_ in range(8):
        zl = rb0 + rh - 16.6 + i_ * 1.9
        objet(f"Radiateur (lame {i_ + 1})", rect(r0 + 1.5, 1 + re_, r0 + rl - 1.5, 1.7 + re_), zl, zl + 1.2, "#f1f0ec")
    objet("Radiateur (dessus)", rect(r0 - 0.6, 0.4, r0 + rl + 0.6, 2 + re_), rb0 + rh - 0.9, rb0 + rh + 0.6, "#f1f0ec")
    objet("Prise électrique (près du radiateur)", rect(r0 - 12, 0, r0 - 4, 1.2), 24, 32, "#f1efe9")
    objet("Boîtier de raccordement du radiateur", rect(r0 + rl + 2, 0, r0 + rl + 12, 2.5), 22, 30, "#f1efe9")
    # Plafonnier du salon : embase laiton et trois spots (d'après ta capture)
    lx, ly = 190, W / 2
    forme("Plafonnier (embase)", "cylindre", (lx, ly, H - 1.5), 8, "#b08d4a", l=3)
    forme("Plafonnier (tige)", "cylindre", (lx, ly, H - 5), 1.6, "#b08d4a", l=5)
    for i_ in range(3):
        ang = math.radians(90 + 120 * i_)
        d_ = (math.cos(ang) * 0.78, math.sin(ang) * 0.78, -0.62)
        forme(f"Plafonnier (bras {i_ + 1})", "cylindre", (lx + d_[0] * 6, ly + d_[1] * 6, H - 7 + d_[2] * 6), 0.9, "#b08d4a", axe=d_, l=12)
        forme(f"Plafonnier (douille {i_ + 1})", "cone", (lx + d_[0] * 12.5, ly + d_[1] * 12.5, H - 7 + d_[2] * 12.5), 2.6, "#b08d4a", axe=d_, l=4, r2=1.6)
        forme(f"Plafonnier (ampoule {i_ + 1})", "sphere", (lx + d_[0] * 17, ly + d_[1] * 17, H - 7 + d_[2] * 17), 3, "#fff8e6")
    # Suspension de l'entrée : tige et abat-jour (image non reçue, d'après la vidéo)
    sx, sy = (x_k + x_ent_haut1) / 2, y_ent * 0.45
    forme("Suspension (tige)", "cylindre", (sx, sy, H - 20), 0.5, "#d8d4cc", l=40)
    forme("Suspension (abat-jour)", "cone", (sx, sy, H - 47), 9.5, "#f4f1ea", l=14, r2=4.5)
    forme("Suspension (ampoule)", "sphere", (sx, sy, H - 51), 3, "#fff8e6")

    cotes = [  # (p1, p2, texte, décalage perpendiculaire ; positif = à gauche du sens p1 → p2)
        ((0, 0), (L, 0), f"{L:g}", -45),
        ((0, 0), (0, W), f"{W:g}", 50),
        ((L, y_niche), (L, W), f"{k['niche_largeur']:g}", 16),
        ((L, W), (x_fond_niche, W), f"{k['niche_profondeur']:g}", 45),
        ((x_ent_bas0, 0), (x_ent_bas1, 0), f"{en['longueur_bas']:g}", -45),
        ((x_k, y_ent), (x_porte_sdb0, y_ent), f"{en['mur_sdb_avant_porte']:g}", -14),
        ((x_porte_sdb0, y_ent), (x_porte_sdb1, y_ent), f"{sb['porte_largeur']:g}", -14),
        ((x_porte_sdb1, y_ent), (x_ent_haut1, y_ent), f"{en['mur_sdb_apres_porte']:g}", -14),
        ((x_k, y_plac), (x_k, y_ent), f"{pl['mur_avant_placard']:g}", -24),
        ((x_k, W), (x_douche, W), f"{sb['douche_largeur']:g}", 45),
        ((x_lav, W), (x_sdb, W), f"{sb['mur_lavabo']:g}", 45),
        ((x_sdb, y_sdb), (x_sdb, W), f"{sdb_prof:g}", -45),
        ((x_ent_bas1, 0), (x_ent_haut1, y_ent), f"{lg_entree:.0f}", -42),
    ]
    controles = [
        {"quoi": "Mur de la porte d'entrée", "modele": round(lg_entree, 1), "mesure": en["porte_entree_largeur"] + en["porte_entree_retour"]},
        {"quoi": "Mur droit de la SDB", "modele": sdb_prof, "mesure": sb["mur_droit"]},
        {"quoi": "Espace libre entre la porte de la SDB et le radiateur", "modele": round(x_sdb - sb["radiateur_largeur"] - x_porte_sdb1, 1), "mesure": None},
        {"quoi": "Biais du mur de la porte d'entrée (haut − bas)", "modele": round(x_ent_haut1 - x_ent_bas1, 1), "mesure": None},
    ]
    # Toutes les mesures relevées (croquis + dictée), placées là où elles ont été prises.
    # Les valeurs affichées sont celles de mesures/mesures.yaml, même quand le modèle a dû s'en écarter.
    cotes3d = []

    def cote(a, b, texte, origine="mesure"):
        cotes3d.append({"a": a, "b": b, "t": texte, "o": origine})

    def hz(x1, y1, x2, y2, z, texte, origine="mesure"):
        cote((x1, y1, z), (x2, y2, z), texte, origine)

    def vt(x, y, z1, z2, texte, origine="mesure"):
        cote((x, y, z1), (x, y, z2), texte, origine)

    S = 6  # hauteur des cotes au sol
    # Pièce principale
    hz(0, 70, L, 70, S, "375")
    hz(35, 0, 35, W, S, "283")
    hz(L - 30, 0, L - 30, W, S, "284")
    vt(4, 4, 0, H, "260")
    # Fenêtre
    yf0, za, hf, cf = pp["fenetre_dist_angle"], pp["fenetre_allege"], pp["fenetre_hauteur"], pp["fenetre_cadre"]
    yf1 = yf0 + pp["fenetre_largeur"]
    hz(1, yf0, 1, yf1, za - 6, "128,5")
    y_ = yf0
    for ep in ("2", "7", "7"):
        hz(1, y_, 1, y_ + float(ep), za + hf + 4, ep)
        y_ += float(ep)
    y_mt = yf0 + cf + pp["fenetre_vitre_1"]
    hz(1, yf0 + cf, 1, y_mt, za + 55, "61,2")
    hz(1, y_mt, 1, y_mt + pp["fenetre_montant"], za + 75, "12,5")
    hz(1, y_mt + pp["fenetre_montant"], 1, yf1 - cf, za + 55, "22,8", "deduit")
    vt(1, yf0 + cf + 30, za, za + hf, "128")
    vt(1, yf1 - cf - 11, za, za + hf, "129")
    hz(1, yf0 + cf - 8.3, 1, yf0 + cf, za + hf + 12, "volet 8,3")
    hz(1, yf1 - cf, 1, yf1 - cf + 8, za + hf + 12, "volet 8")
    # Kitchenette
    ym = (y_niche + W) / 2
    hz(L - 4, y_niche, L - 4, W, S, "118,5")
    hz(L, W - 5, x_fond_niche, W - 5, z_plan + 1, "60")
    hz(x_plan0, ym, x_fond_niche, ym, z_plan + 1, "59")
    vt(x_plan0 - 1, y_niche + 4, 0, z_plan, "89,5")
    vt(x_plan0 - 1, W - 4, z_sous, z_plan, "2,9")
    vt(x_fond_niche - 2, ym, z_plan, z_fa, "60,5")
    hz(x_fond_niche - k["faience_retour_droit"], y_niche + 2, x_fond_niche, y_niche + 2, z_plan + 30, "61")
    hz(x_fond_niche - k["faience_retour_gauche"], W - 2, x_fond_niche, W - 2, z_plan + 30, "59,5")
    x_et = x_fond_niche - k["etagere_profondeur"]
    vt(x_et - 1, ym + 20, z_fa, z_et, "1")
    vt(x_et - 1, ym, z_et, z_et + k["etagere_hauteur"], "60,5")
    hz(x_et - 1, y_niche, x_et - 1, W, z_et + k["etagere_hauteur"] + 3, "120,3")
    vt(x_et - 1, ym - 20, z_et + k["etagere_hauteur"], H, f"56 dicté (modèle {H - z_et - k['etagere_hauteur']:g})".replace(".", ","))
    hz(xc, y_ev, xc, y_ev + k["evier_longueur"], z_plan + 2, "47")
    hz(xc - k["evier_largeur"] / 2, y_ev + 6, xc + k["evier_largeur"] / 2, y_ev + 6, z_plan + 2, "43,5")
    hz(xc, y_pq - k["plaque_largeur"], xc, y_pq, z_plan + 2, "28,8")
    hz(xc - k["plaque_profondeur"] / 2, y_pq - 6, xc + k["plaque_profondeur"] / 2, y_pq - 6, z_plan + 2, "51")
    vt(xc + 6, y_ev + k["evier_longueur"] / 2, 0, z_bac, "76")
    vt(xc - 6, y_ev + k["evier_longueur"] / 2, z_bac - k["evier_siphon"], z_bac, "23")
    vt(xc + 14, y_ev + k["evier_longueur"] / 2, z_bac, z_plan, f"{z_plan - z_bac:g}".replace(".", ","), "deduit")
    # Placard et entrée
    hz(L, y_plac - 4, x_k, y_plac - 4, S, "67")
    hz(x_k + 3, y_plac, x_k + 3, y_ent, S, "31")
    hz(x_ent_bas0, 5, x_ent_bas1, 5, S, "250")
    hz(x_k, y_ent - 4, x_porte_sdb0, y_ent - 4, S, "86")
    hz(x_porte_sdb0, y_ent - 4, x_porte_sdb1, y_ent - 4, S, "70")
    hz(x_porte_sdb1, y_ent - 4, x_ent_haut1, y_ent - 4, S, "40")
    ux, uy = (x_ent_bas1 - x_ent_haut1) / lg_entree, -y_ent / lg_entree
    retour = en["porte_entree_retour"]
    hz(x_ent_haut1 - 4, y_ent, x_ent_haut1 - 4 + ux * retour, y_ent + uy * retour, S, "21,5")
    hz(x_ent_haut1 - 4 + ux * retour, y_ent + uy * retour, x_ent_bas1 - 4, 0, S, "100")
    vt(x_porte_sdb0 + 2, y_ent - 1, 0, HP, "215")
    # Salle de bain
    hz(x_k, W - 4, x_douche, W - 4, S, "89")
    hz(x_k + 4, y_douche, x_k + 4, W, S, "80")
    hz(x_k, y_douche - 11, x_k + sb["muret_bas_longueur"], y_douche - 11, S, "36")
    hz(x_k + sb["muret_bas_longueur"] + 2, y_douche - sb["muret_epaisseur"], x_k + sb["muret_bas_longueur"] + 2, y_douche, S, "7")
    hz(x_k + 4, y_sdb, x_k + 4, y_douche - sb["muret_epaisseur"], S, "70")
    hz(x_douche - 2, W - 3, x_muret - 2, W - diag - 3, S, "30")
    hz(x_muret - 3, W, x_muret - 3, W - sb["muret_cote_longueur"], S, "40")
    hz(x_lav, y_meu - 7, x_sdb, y_meu - 7, S, "98")
    hz(x_sdb - 4, y_sdb, x_sdb - 4, W, S, f"153 (modèle {sdb_prof:g})")
    hz(x_k, y_sdb + 4, x_porte_sdb0, y_sdb + 4, S, "85/90")
    hz(x_sdb - sb["radiateur_largeur"], y_sdb + 10, x_sdb, y_sdb + 10, S, "50")
    ouv = math.hypot(x_muret + 3.5 - x_k - sb["muret_bas_longueur"], W - sb["muret_cote_longueur"] - y_douche + 3.5)
    hz(x_k + sb["muret_bas_longueur"], y_douche - 3.5, x_muret + 3.5, W - sb["muret_cote_longueur"], S + 4, f"50 dicté (modèle {ouv:.0f})")
    # Meuble lavabo et vasque
    zt = z_meu + 2
    hz(x_lav, W - 2, x_sdb, W - 2, zt, "101")
    hz(x_lav, y_meu + 1, x_sdb, y_meu + 1, zt, "99")
    hz(x_sdb - 3, y_meu, x_sdb - 3, W, zt, "55")
    vt(x_lav + 3, y_meu - 1, 0, sb["meuble_dessous"], "56")
    vt(x_lav + 14, y_meu - 1, 0, z_meu, "79,5")
    vt(x_sdb - 3, y_meu - 1, sb["meuble_dessous"], z_meu, "23")
    vt(cx, cy, 0, sb["evacuation_base"], "64,3")
    vt(cx - 9, cy, sb["evacuation_base"], z_meu, f"{z_meu - sb['evacuation_base']:g}".replace(".", ","), "deduit")
    vt(cx + 7, cy, sb["evacuation_base"] - sb["evacuation_hauteur"], sb["evacuation_base"], "20")
    ra, rb = sb["vasque_longueur"] / 2, sb["vasque_largeur"] / 2
    hz(cx - ra, cy + 2, cx + ra, cy + 2, zt, "56")
    hz(cx + 2, cy - rb, cx + 2, cy + rb, zt, "44,4")
    hz(x_lav, cy - 4, cx - ra, cy - 4, zt, "13")
    hz(cx + ra, cy - 4, x_sdb, cy - 4, zt, "32")
    hz(cx - r_b, cy - 1, cx + r_b, cy - 1, zt + 1, "Ø 6,3")
    hz(cx - 1.9, cy + 5, cx + 1.9, cy + 5, zt + 1, "trou 3,8")
    for dx, lettres, val in ((-19.4, "A-B", "32,5"), (-10, "C-D", "41,9"), (10, "E-F", "41"), (19.4, "G-H", "31")):
        demi = rb * math.sqrt(1 - (dx / ra) ** 2)
        hz(cx + dx, cy - demi, cx + dx, cy + demi, zt, f"{lettres} {val}")
    profil = {1: "26,5", 2: "25,7", 3: "25", 4: "24", 5: "24,3", 6: "25,3", 7: "26", 8: "27", 9: "28", 10: "29", 12: "28,7", 13: "28,3"}
    for i, val in profil.items():  # repères 1 à 13, sur le bord avant de la vasque ; position angulaire approximative
        ang = math.radians(195 + (i - 1) * 15)
        hz(cx + ra * math.cos(ang), cy + rb * math.sin(ang), cx + r_b * math.cos(ang), cy + r_b * math.sin(ang), zt + 0.5, f"{i}: {val}")

    geo = {"H": H, "cotes3d": cotes3d, "murs": murs, "pieces": pieces, "objets": objets, "cotes": cotes, "controles": controles,
           "emprise": (-E, -E, x_sdb + E, W + E)}
    if "agencement" in p:
        a = p["agencement"]
        y_pp0 = pp["porte_dist_angle"]
        retenues = p.get("variante", {}).get("options_retenues", {})
        geo["agencement"] = agencer(a, {
            "long": ((x_ent_bas0 + a["entree_long_retrait"], 0), x_ent_bas1 - en["porte_entree_largeur"] - a["entree_long_marge_porte"]),
            "long_court": ((x_k - a["entree_long_avance"], 0), x_ent_bas1 - en["porte_entree_largeur"] - a["entree_long_marge_porte"]),
            # coin entre l'ouverture de la salle de bain et le mur de la porte d'entrée, hors du débattement de celle-ci
            "cles": ((x_porte_sdb1 + a["entree_cles_retrait"], y_ent), x_ent_bas1 + (x_ent_haut1 - x_ent_bas1) * (y_ent - 18) / y_ent - 0.5),
            "sdb": ((x_k, y_ent), x_porte_sdb0 - a["entree_sdb_retrait"]),
            "tele_min": pp["radiateur_dist_angle"] + pp["radiateur_largeur"] + 2, "tele_max": L - pp["porte_largeur"],
            "palette": p.get("variante", {}).get("palette")})
        for u in geo["agencement"]:   # dans une famille d'options, une seule est retenue : celle de la variante, sinon celle par défaut
            if u.get("famille"):
                u["retenu"] = u["cle"] == retenues[u["famille"]] if u["famille"] in retenues else u["defaut"]
        geo["reperes"] = {"porte_pp": [y_pp0, y_pp0 + pp["porte_largeur"]], "y_placard": y_plac, "y_entree": y_ent,
                          "marge_porte": a["entree_long_marge_porte"], "x_cloison": x_ent_bas0, "x_placard": [x_ent_bas0, x_fond_niche],
                          "porte_entree": {"charniere": [x_ent_bas1, 0], "largeur": en["porte_entree_largeur"]}}
        r1 = next(u for u in geo["agencement"] if u.get("famille") == "entree_long" and u["retenu"])
        r2 = next(u for u in geo["agencement"] if u["cle"] == "entree_sdb")
        r3 = next(u for u in geo["agencement"] if u["cle"] == "entree_cles")
        biais = math.hypot(r1["o"][0] - x_ent_bas0, y_pp0 + pp["porte_largeur"] - r1["prof"])   # du montant de la porte au coin du rangement
        controles += [
            {"quoi": f"Passage à l'entrée de la pièce principale (rangement du mur long : {r1['option'].lower()}, à {r1['o'][0] - x_ent_bas0:g} cm de la porte)",
             "modele": round(min(pp["porte_largeur"], biais) if r1["prof"] > y_pp0 else pp["porte_largeur"], 1), "mesure": None},
            {"quoi": "Couloir devant le placard" + (f", là où le rangement du mur long lui fait face ({x_fond_niche - r1['o'][0]:g} cm)" if r1["o"][0] < x_fond_niche else ""),
             "modele": y_plac - (r1["prof"] if r1["o"][0] < x_fond_niche else 0), "mesure": None},
            {"quoi": "Rangement à clés → porte d'entrée qui tourne (elle fait 100)",
             "modele": round(y_ent - r3["prof"] - en["porte_entree_largeur"], 1), "mesure": None},
            {"quoi": "Couloir entre les deux rangements de l'entrée", "modele": y_ent - r1["prof"] - r2["prof"], "mesure": None},
            {"quoi": "Coin du rangement du mur long → charnière de la porte d'entrée (la porte fait 100)",
             "modele": round(math.hypot(x_ent_bas1 - r1["o"][0] - r1["lg"], r1["prof"]), 1), "mesure": None},
        ]
    return geo


# ---------------------------------------------------------------- agencement d'une variante : meuble télé, rangements d'entrée
SAUGE, TERRA, POIGNEE, SOCLE = "#a3b296", "#d38c6b", "#4c5746", "#7d8a72"   # palette « sauge & terracotta » du rangement mural d'origine


def meuble_fixe(cle, nom, info, o, u, n, lg, prof, h):
    """Meuble adossé à un mur. Repère local : s le long du mur depuis o (direction u), d = distance au mur (direction n)."""
    m = {"cle": cle, "nom": nom, "info": info, "o": o, "u": u, "n": n, "lg": lg, "prof": prof, "h": h, "solides": [], "boites": []}

    def poly(s0, s1, d0, d1):
        q = [(o[0] + u[0] * s + n[0] * d, o[1] + u[1] * s + n[1] * d) for s, d in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))]
        return q if sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4)) > 0 else q[::-1]

    def boite(nom_, s0, s1, d0, d1, z0, z1, couleur):
        m["solides"].append({"nom": nom_, "poly": poly(s0, s1, d0, d1), "z0": z0, "z1": z1, "couleur": couleur, "cat": "agencement",
                             "groupe": cle, "tex": None, "trous": [], "cuve": None, "forme": None})

    def encombrement(s0, s1, d0, d1, z0, z1):
        m["boites"].append({"poly": poly(s0, s1, d0, d1), "z0": z0, "z1": z1})
    return m, boite, encombrement


def facades(boite, s, w, prof, cells, T=1.8):
    """Une colonne de rangement : pour chaque case (z0, z1, genre, nom, côté de la poignée), le caisson, sa façade et sa poignée.

    Genres : porte, double (deux vantaux), tiroir, niche (case ouverte, intérieur terracotta)."""
    for z0, z1, genre, nom, cote in cells:
        if genre == "niche":
            boite(f"{nom} (fond)", s + T, s + w - T, 0, 0.8, z0 + T, z1 - T, TERRA)
            for a, b in ((s, s + T), (s + w - T, s + w)):
                boite(f"{nom} (joue)", a, b, 0, prof, z0, z1, SAUGE)
            for a, b in ((z0, z0 + T), (z1 - T, z1)):
                boite(f"{nom} (tablette)", s + T, s + w - T, 0, prof, a, b, SAUGE)
            for a, b in ((s + T, s + T + 0.15), (s + w - T - 0.15, s + w - T)):       # habillage intérieur
                boite(f"{nom} (intérieur)", a, b, 0.8, prof - 0.3, z0 + T, z1 - T, TERRA)
            for a, b in ((z0 + T, z0 + T + 0.15), (z1 - T - 0.15, z1 - T)):
                boite(f"{nom} (intérieur)", s + T + 0.15, s + w - T - 0.15, 0.8, prof - 0.3, a, b, TERRA)
            continue
        boite(f"{nom} (caisson)", s, s + w, 0, prof - T, z0, z1, SAUGE)
        vantaux = [(s, s + w / 2, "d"), (s + w / 2, s + w, "g")] if genre == "double" else [(s, s + w, cote)]
        for a, b, c in vantaux:
            boite(nom, a + 0.2, b - 0.2, prof - T, prof, z0 + 0.2, z1 - 0.2, SAUGE)
            if genre == "tiroir":
                boite(f"{nom} (poignée)", (a + b) / 2 - 7, (a + b) / 2 + 7, prof, prof + 1.4, z1 - 5.2, z1 - 4, POIGNEE)
                continue
            sp = b - 4.2 if c == "d" else a + 3                                       # barre verticale, côté ouverture
            zp = (99, 113) if z0 < 99 and z1 > 113 else (z0 + 4, z0 + 16) if z0 >= 113 else (z1 - 16, z1 - 4)
            boite(f"{nom} (poignée)", sp, sp + 1.2, prof, prof + 1.4, zp[0], zp[1], POIGNEE)


def habiller(solides, regles, palette):
    """Couleurs du projet : chaque règle [nom (expression régulière), couleur ou nom de la palette] recolore les solides dont le nom
    correspond ; « retirer » enlève des solides. Rend la liste habillée."""
    import re
    retirer = [re.compile(r) for r in regles.get("retirer", [])]
    couleurs = [(re.compile(r), palette.get(c, c)) for r, c in regles.get("couleurs", [])]
    out = []
    for o in solides:
        if any(r.search(o["nom"]) for r in retirer):
            continue
        for r, c in couleurs:
            if r.search(o["nom"]):
                o = dict(o, couleur=c, tex=None if isinstance(o.get("tex"), str) and o["cat"] != "sol" else o.get("tex"))
                break
        out.append(o)
    return out


def agencer(a, lieux):
    """Meuble télé et rangements d'entrée de la variante. lieux : pour chaque rangement d'entrée, (origine sur le mur, x de fin)."""
    T, zs, zh = 1.8, a["socle"], a["hauteur"]
    out = []
    global SAUGE, TERRA, POIGNEE, SOCLE
    pal = lieux.get("palette") or {}   # couleurs du projet : façades, intérieur des niches, poignées, socles
    SAUGE, TERRA, POIGNEE, SOCLE = pal.get("bois", SAUGE), pal.get("niche", TERRA), pal.get("poignee", POIGNEE), pal.get("socle", SOCLE)

    # --- Meuble télé : la partie basse des colonnes C et D de l'ancien rangement mural, la télé 55″ ; rien autour (les enceintes ont été retirées)
    lg, pr, ht = a["tele_longueur"], a["tele_profondeur"], a["tele_hauteur"]
    m, b, enc = meuble_fixe("tele", "Meuble télé", "Meuble bas (deux portes, deux tiroirs), télé 55 pouces sur ses pieds. Rien au-dessus ni sur les côtés.",
                            (a["tele_debut"], 0), (1, 0), (0, 1), lg, pr, ht)
    # Dans la page, il glisse le long de son mur : entre le radiateur (2 cm de jeu) et la porte de la pièce ouverte à plat contre le mur
    m["glisse"] = [round(lieux["tele_min"] - a["tele_debut"], 1), round(lieux["tele_max"] - a["tele_debut"] - lg, 1)]
    zf = ht - 2.5                                                    # sous le plateau de 2,5
    b("Socle", 0, lg, 0, pr - 3, 0, zs, SOCLE)
    facades(b, 0, 90, pr, [(zs, zf, "double", "Placard bas", "d")], T)
    facades(b, 90, 75, pr, [(zs, 32, "tiroir", "Tiroir", ""), (32, zf, "tiroir", "Grand tiroir", "")], T)
    b("Plateau", 0, lg, 0, pr, zf, ht, SAUGE)
    cx, noir = lg / 2, "#17181a"
    tw, th, td, lift, pieds, pf = 123.4, 71.9, 8.3, 6.8, 107.9, 26.9  # Panasonic 55″ : cotes de la page « Lit-canapé hybride »
    d0 = 17.5 - td / 2 + 1
    for sx in (-1, 1):
        fx = cx + sx * pieds / 2
        b("Télé (pied)", fx - 3.5, fx + 3.5, 17.5 - pf / 2, 17.5 + pf / 2, ht, ht + 0.9, noir)
        b("Télé (pied)", fx - 1.2, fx + 1.2, d0 + 1.5, d0 + 4, ht + 0.9, ht + lift + 4, noir)
    b("Télé 55 pouces (123,4 × 71,9 × 8,3)", cx - tw / 2, cx + tw / 2, d0, d0 + td, ht + lift, ht + lift + th, noir)
    b("Télé (écran)", cx - tw / 2 + 0.8, cx + tw / 2 - 0.8, d0 + td, d0 + td + 0.1, ht + lift + 1.2, ht + lift + th - 0.8, "#08090b")
    enc(0, lg, 0, pr, 0, ht)
    enc(cx - tw / 2, cx + tw / 2, d0, d0 + td, ht, ht + lift + th)
    out.append(m)

    # --- Rangement du mur long de l'entrée, en deux options au choix dans la page :
    #     toute la longueur, de la cloison de la pièce principale jusqu'avant le débattement de la porte d'entrée ;
    #     raccourci : seulement face au rangement du mur de la salle de bain, le passage vers la pièce et le placard restent dégagés
    pr = a["entree_long_profondeur"]
    for cle, lieu, option, texte, extra in (
            ("entree_long", "long", "Toute la longueur", "Trois colonnes du sol au plafond, peu profondes : chaussures, sacs, courrier ; une niche vide-poche près de la porte d'entrée.",
             dict(defaut=True, devant_passage=True, face_placard=True)),
            ("entree_long_court", "long_court", "Raccourci", "Trois colonnes du sol au plafond. Il s'arrête à 40 cm de la porte de la pièce principale : on passe en biais, sans rien perdre.",
             dict(defaut=False, devant_passage=False, face_placard=False, suffixe="court", visite="visite_court"))):
        o, fin = lieux[lieu]
        lg = fin - o[0]
        m, b, enc = meuble_fixe(cle, "Rangement d'entrée, mur long", texte, o, (1, 0), (0, 1), lg, pr, zh)
        n = 3 if lg > 100 else 2
        w = lg / n
        b("Socle", 0, lg, 0, pr - 3, 0, zs, SOCLE)
        for i in range(n - 1):
            facades(b, i * w, w, pr, [(zs, 216, "porte", "Porte", "g" if i % 2 else "d"), (216, zh, "porte", "Coffre haut", "g" if i % 2 else "d")], T)
        if a.get("entree_long_niche", 1):
            facades(b, (n - 1) * w, w, pr, [(zs, 88, "porte", "Porte basse", "g"), (88, 128, "niche", "Niche vide-poche", ""),
                                            (128, 216, "porte", "Porte", "g"), (216, zh, "porte", "Coffre haut", "g")], T)
        else:   # plus de niche : une colonne comme les autres
            facades(b, (n - 1) * w, w, pr, [(zs, 216, "porte", "Porte", "g"), (216, zh, "porte", "Coffre haut", "g")], T)
        enc(0, lg, 0, pr, 0, zh)
        out.append(dict(m, reglable=True, pmin=10, pmax=40, famille="entree_long", option=option, **extra))

    # --- Rangement du mur de la salle de bain : entre le retour du placard et l'ouverture de la salle de bain
    (o, fin), pr = lieux["sdb"], a["entree_sdb_profondeur"]
    lg = fin - o[0]
    m, b, enc = meuble_fixe("entree_sdb", "Rangement d'entrée, mur de la salle de bain",
                            "Deux colonnes du sol au plafond : manteaux sur tringle de face, coffres en haut.",
                            o, (1, 0), (0, -1), lg, pr, zh)
    w = lg / 2
    b("Socle", 0, lg, 0, pr - 3, 0, zs, SOCLE)
    facades(b, 0, w, pr, [(zs, 216, "porte", "Porte", "d"), (216, zh, "porte", "Coffre haut", "d")], T)
    facades(b, w, w, pr, [(zs, 216, "porte", "Porte", "g"), (216, zh, "porte", "Coffre haut", "g")], T)
    enc(0, lg, 0, pr, 0, zh)
    out.append(dict(m, reglable=True, pmin=10, pmax=40))

    # --- Rangement à clés : le coin entre l'ouverture de la salle de bain et le mur de la porte d'entrée, que la porte d'entrée ne balaie pas
    (o, fin), pr = lieux["cles"], a["entree_cles_profondeur"]
    lg = fin - o[0]
    m, b, enc = meuble_fixe("entree_cles", "Rangement à clés, près de la porte d'entrée",
                            "Une colonne très peu profonde, à portée de main en entrant : clés, courrier, petites boîtes ; une niche vide-poche à mi-hauteur.",
                            o, (1, 0), (0, -1), lg, pr, zh)
    b("Socle", 0, lg, 0, pr - 3, 0, zs, SOCLE)
    facades(b, 0, lg, pr, [(zs, 88, "porte", "Porte basse", "d"), (88, 128, "niche", "Niche vide-poche", ""),
                           (128, 216, "porte", "Porte", "d"), (216, zh, "porte", "Coffre haut", "d")], T)
    enc(0, lg, 0, pr, 0, zh)
    out.append(dict(m, reglable=True, pmin=6, pmax=18))
    return out


# ---------------------------------------------------------------- murs → volumes
def repere_mur(m):
    (x1, y1), (x2, y2) = m["p1"], m["p2"]
    lg = math.hypot(x2 - x1, y2 - y1)
    d = ((x2 - x1) / lg, (y2 - y1) / lg)
    n = (-d[1], d[0])
    return lg, d, n


def quad(m, a, b, e0=0, e1=None):
    lg, d, n = repere_mur(m)
    e1 = m["ep"] if e1 is None else e1
    x1, y1 = m["p1"]
    pt = lambda s, e: (x1 + d[0] * s + n[0] * e, y1 + d[1] * s + n[1] * e)
    return [pt(a, e0), pt(b, e0), pt(b, e1), pt(a, e1)]


def volumes_mur(m):
    """Découpe un mur en volumes pleins autour de ses ouvertures."""
    lg, _, _ = repere_mur(m)
    vols, s = [], 0
    for o in sorted(m["ouv"], key=lambda o: o["pos"]):
        a, b = o["pos"], o["pos"] + o["larg"]
        if a > s:
            vols.append((quad(m, s, a), 0, m["h"]))
        if o["allege"] > 0:
            vols.append((quad(m, a, b), 0, o["allege"]))
        if o["allege"] + o["h"] < m["h"]:
            vols.append((quad(m, a, b), o["allege"] + o["h"], m["h"]))
        s = b
    if s < lg:
        vols.append((quad(m, s, lg), 0, m["h"]))
    return vols


def battante(o):
    """L'ouverture telle qu'une porte battante l'équipe : celle du mur ; ou, pour un passage, la battante proposée au choix."""
    if o["type"] == "porte":
        return o
    ch = o.get("choix") if o["type"] == "passage" else None
    if ch and ch.get("battante"):
        return {**o, "type": "porte", "nom": "Porte battante de " + ch["lieu"], "charniere": ch["battante"]["charniere"], "sens": ch["battante"]["sens"], "cle": ch["cle"]}
    return None


def menuiseries(m):
    """Vantaux de porte, châssis de fenêtre : volumes fins dans l'épaisseur du mur."""
    out = []
    mid = m["ep"] / 2
    for o in m["ouv"]:
        a, b = o["pos"], o["pos"] + o["larg"]
        if o["type"] == "fenetre":
            z0, z1, c = o["allege"], o["allege"] + o["h"], o["cadre"]
            v1, v2 = o["vitres"]
            x_v1, x_mt, x_v2 = a + c, a + c + v1, a + c + v1 + o["montant"]
            for nom, (qa, qb) in {"grande vitre": (x_v1, x_mt), "petite vitre": (x_v2, x_v2 + v2)}.items():
                out.append({"nom": f"{o['nom']} ({nom}, {qb - qa:g} × {o['h'] - 2 * c:g})".replace(".", ","), "poly": quad(m, qa, qb, mid - 1, mid + 1),
                            "z0": z0 + c, "z1": z1 - c, "couleur": "#9cc7dc", "cat": "vitre"})
            for nom, (qa, qb, za, zb) in {
                "bas": (a, b, z0, z0 + c), "haut": (a, b, z1 - c, z1), "côté 1": (a, x_v1, z0 + c, z1 - c),
                "côté 2": (x_v2 + v2, b, z0 + c, z1 - c), "montant central": (x_mt, x_v2, z0 + c, z1 - c)}.items():
                out.append({"nom": f"{o['nom']} (menuiserie, {nom})", "poly": quad(m, qa, qb, mid - 3.5, mid + 3.5), "z0": za, "z1": zb, "couleur": "#f4f4f2", "cat": "menuiserie"})
        elif o["type"] != "passage":
            couleur = "#de7f0e" if o["nom"] == "Porte pièce principale" else "#efe6d2"
            out.append({"nom": o["nom"], "poly": quad(m, a, b, mid - 2, mid + 2), "z0": 0, "z1": o["h"], "couleur": couleur, "cat": "porte",
                        "charniere": o.get("charniere"), "type": o["type"]})
        elif battante(o):   # passage : la porte battante proposée au choix
            ob = battante(o)
            out.append({"nom": ob["nom"], "poly": quad(m, a, b, mid - 2, mid + 2), "z0": 0, "z1": o["h"], "couleur": "#f2f2ed", "cat": "porte",
                        "charniere": ob["charniere"], "type": "porte", "choix": ob["cle"]})
    return out


def debattements(m):
    """Secteur balayé par chaque porte, au sol."""
    out = []
    lg, d, n = repere_mur(m)
    for o in m["ouv"]:
        o = battante(o)
        if not o:
            continue
        s = o["pos"] if o["charniere"] == "debut" else o["pos"] + o["larg"]
        e = m["ep"] if o["sens"] > 0 else 0
        hx, hy = m["p1"][0] + d[0] * s + n[0] * e, m["p1"][1] + d[1] * s + n[1] * e
        a0 = math.atan2(d[1], d[0]) + (0 if o["charniere"] == "debut" else math.pi)
        a1 = math.atan2(n[1] * o["sens"], n[0] * o["sens"])
        delta = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        pts = [(hx, hy)] + [(hx + o["larg"] * math.cos(a0 + delta * i / 12), hy + o["larg"] * math.sin(a0 + delta * i / 12)) for i in range(13)]
        out.append({"nom": f"Débattement — {o['nom']}", "poly": pts, "z0": 0.5, "z1": 0.8, "couleur": "#a8402c", "cat": "debattement",
                    **({"choix": o["cle"]} if o.get("cle") else {})})
    return out


def portes_pliantes(geo):
    """Portes pliantes-pivotantes de la variante (modele/porte_rst.py) : une par ouverture déposée citée dans portes_pliantes."""
    choix = {k: dict(c["pliante"], cle=c["cle"], nom="Porte pliante de " + c["lieu"]) for k, c in (geo["variante"].get("portes") or {}).items() if c.get("pliante")}
    if not choix:
        return []
    import porte_rst
    out = []
    for m in geo["murs"]:
        _, d, n = repere_mur(m)
        for o in m["ouv"]:
            ch = choix.get(o.get("origine"))
            if not ch:
                continue
            s, e = o["pos"] + o["larg"] / 2, m["ep"] if ch["sens"] > 0 else 0
            centre = (m["p1"][0] + d[0] * s + n[0] * e, m["p1"][1] + d[1] * s + n[1] * e)   # milieu de l'ouverture, face où part le grand vantail
            k = 1 if ch["pivot"] == "fin" else -1
            pl = porte_rst.poser(ch["cle"], ch["nom"], centre, (d[0] * k, d[1] * k), (-n[0] * ch["sens"], -n[1] * ch["sens"]),
                                 o["larg"], o["h"], m["ep"], SORTIES / "portes")
            pl["remplace"], pl["vers"], pl["retenue"] = o["origine"], ch.get("cotes", ["le couloir", "la pièce"]), o["choix"]["retenue"]
            out.append(pl)
    return out


# ---------------------------------------------------------------- plan 2D
def plan_2d(geo, table):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Polygon

    x0, y0, x1, y1 = geo["emprise"]
    fig, ax = plt.subplots(figsize=(15, 8.2))
    for pc in geo["pieces"]:
        ax.add_patch(Polygon(pc["poly"], closed=True, fc=pc["couleur"], ec="none", alpha=0.35, zorder=1))
        lx, ly = pc["label"]
        petit = pc["nom"] == "Placard"
        ax.text(lx, ly, f"{pc['nom']}\n{pc['aire']:.2f} m²".replace(".", ","), ha="center", va="center",
                fontsize=7 if petit else 11, weight="bold", color="#2b2b2b", zorder=6)
    for o in geo["objets"]:
        if o["cat"] == "dalle" or o.get("forme"):
            continue
        plein = o["cat"] == "mur"
        ax.add_patch(Polygon(o["poly"], closed=True, fc="#3a3a3a" if plein else "#ffffff", ec="#3a3a3a" if plein else "#666666",
                             lw=0.8, alpha=1 if plein else 0.85, zorder=3))
    for m in geo["murs"]:
        lg, d, n = repere_mur(m)
        for poly, z0, z1 in volumes_mur(m):
            if z0 == 0 and z1 == m["h"]:
                ax.add_patch(Polygon(poly, closed=True, fc="#3a3a3a", ec="#3a3a3a", lw=0.5, zorder=4))
        for o in m["ouv"]:
            a, b = o["pos"], o["pos"] + o["larg"]
            if o["type"] == "fenetre":
                ax.add_patch(Polygon(quad(m, a, b), closed=True, fc="#ffffff", ec="#3a3a3a", lw=0.8, zorder=4))
                q = quad(m, a, b, m["ep"] / 2, m["ep"] / 2)
                ax.plot([q[0][0], q[1][0]], [q[0][1], q[1][1]], color="#2a7fa8", lw=1.6, zorder=5)
            elif o["type"] == "porte" or (battante(o) and o["choix"]["retenue"] == "battante"):
                o = battante(o)
                ax.add_patch(Polygon(quad(m, a, b), closed=True, fc="#ffffff", ec="#888888", lw=0.5, zorder=4))
                s = a if o["charniere"] == "debut" else b
                sens = o["sens"]  # +1 : s'ouvre du côté du corps du mur, -1 : de l'autre côté
                e = m["ep"] if sens > 0 else 0
                hx, hy = m["p1"][0] + d[0] * s + n[0] * e, m["p1"][1] + d[1] * s + n[1] * e
                ang_mur = math.degrees(math.atan2(d[1], d[0])) + (0 if o["charniere"] == "debut" else 180)
                ang_ouv = math.degrees(math.atan2(n[1] * sens, n[0] * sens))
                t1, t2 = sorted([ang_mur % 360, ang_ouv % 360])
                if t2 - t1 > 180:
                    t1, t2 = t2, t1 + 360
                ax.add_patch(Arc((hx, hy), 2 * o["larg"], 2 * o["larg"], theta1=t1, theta2=t2, color="#555555", lw=0.8, zorder=5))
                ax.plot([hx, hx + o["larg"] * math.cos(math.radians(ang_ouv))], [hy, hy + o["larg"] * math.sin(math.radians(ang_ouv))],
                        color="#555555", lw=1.2, zorder=5)
            elif o["type"] == "passage":
                ax.add_patch(Polygon(quad(m, a, b), closed=True, fc="#ffffff", ec="none", zorder=4))
            else:
                q = quad(m, a, b, m["ep"] / 2, m["ep"] / 2)
                ax.plot([q[0][0], q[1][0]], [q[0][1], q[1][1]], color="#555555", lw=1.2, ls="--", zorder=5)
    for pl in geo.get("pliantes", []):   # porte pliante : fermée en trait fin, repliée en trait fort, et son débattement
        if pl["retenue"] != "pliante":
            continue
        ax.add_patch(Polygon(pl["debattement"], closed=True, fc="none", ec="#a8402c", lw=0.5, ls=":", zorder=5))
        ax.add_patch(Polygon(pl["ferme"], closed=True, fc="#ffffff", ec="#555555", lw=0.6, zorder=5))
        ax.add_patch(Polygon(pl["ouvert"], closed=True, fc="#de7f0e", ec="#555555", lw=0.6, zorder=6))
    for u in geo.get("agencement", []):
        if u.get("retenu") is False:
            continue
        for bt in u["boites"][:1]:
            xs, ys = [q[0] for q in bt["poly"]], [q[1] for q in bt["poly"]]
            ax.add_patch(Polygon(bt["poly"], closed=True, fc=SAUGE, ec="#4a4a4a", lw=0.8, alpha=0.8, zorder=5))
            cxm, cym = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            dehors = u["n"][1] * (u["prof"] / 2 + 9)
            if u.get("zone"):   # meuble d'une zone reportée : nom court, posé dans la pièce, à l'écart du meuble
                ax.text(cxm + u["n"][0] * (u["prof"] / 2 + 6), cym, f"{u.get('etiquette', u['nom'])}\n{u['lg']:.1f} × {u['prof']:g}".replace(".", ","),
                        ha="right" if u["n"][0] < 0 else "left", va="center", fontsize=6.5, color="#2b2b2b", zorder=8)
                continue
            ax.text(cxm, cym if u["cle"] == "tele" else cym + dehors, f"{u['nom']} {u['lg']:g} × {u['prof']:g}".replace(".", ","),
                    ha="center", va="center", fontsize=6.5, color="#2b2b2b", zorder=8)
    mob = geo.get("mobilier")
    if mob:
        vus = set()
        for cle, r in emprises(mob["modes"]["salon"] + mob["fixes"]["fermes"]).items():
            nom, coul = MOBILIER.get(r["groupe"], (r["groupe"], "#cccccc"))
            ax.add_patch(Polygon(rect(r["x0"], r["y0"], r["x1"], r["y1"]), closed=True, fc=coul, ec="#4a4a4a", lw=0.8, alpha=0.55, zorder=5))
            if r["groupe"] in vus:
                continue
            vus.add(r["groupe"])
            if r["groupe"] == "rangement":
                tous = [v for v in emprises(mob["fixes"]["fermes"]).values() if v["groupe"] == "rangement"]
                gx0, gx1 = min(v["x0"] for v in tous), max(v["x1"] for v in tous)
                ax.text((gx0 + gx1) / 2, 17, f"Rangement mural {gx1 - gx0:.0f} × 35".replace(".", ","), ha="center", va="center", fontsize=7.5, color="#2b2b2b", zorder=8)
                continue
            lx, ly = (r["x0"] + r["x1"]) / 2, (r["y0"] + r["y1"]) / 2
            texte = f"{nom}\n{r['x1'] - r['x0']:.0f} × {r['y1'] - r['y0']:.0f}"
            if r["groupe"] in ("bureau", "bureau2"):
                texte = nom.replace(" rabattable", "\nrabattable")
                lx += 22 if r["groupe"] == "bureau" else -26
            ax.text(lx, ly, texte, ha="center", va="center", fontsize=7, color="#2b2b2b", zorder=8,
                    rotation=90 if r["groupe"] in ("bureau", "bureau2") else 0)
        # bureaux ouverts : plan rabattu, en pointillés
        for b in mob["fixes"]["ouverts"]:
            if b["nom"].endswith("_abattant"):
                ax.add_patch(Polygon(b["poly"], closed=True, fc="none", ec="#4a4a4a", lw=0.8, ls="--", zorder=5))
    for (ax1, ay1), (ax2, ay2), txt, dec in geo["cotes"]:
        lg = math.hypot(ax2 - ax1, ay2 - ay1)
        nx, ny = -(ay2 - ay1) / lg, (ax2 - ax1) / lg
        px1, py1, px2, py2 = ax1 + nx * dec, ay1 + ny * dec, ax2 + nx * dec, ay2 + ny * dec
        ax.annotate("", (px1, py1), (px2, py2), arrowprops=dict(arrowstyle="<->", color="#a23b2a", lw=0.7), zorder=7)
        vertical = abs(ax2 - ax1) < abs(ay2 - ay1)
        ax.text((px1 + px2) / 2 + nx * 7, (py1 + py2) / 2 + ny * 7, txt.replace(".", ","), color="#a23b2a", fontsize=7.5,
                ha="center", va="center", rotation=90 if vertical else 0, zorder=7)
    ax.set_xlim(x0 - 70, x1 + 70)
    ax.set_ylim(y0 - 70, y1 + 70)
    ax.set_aspect("equal")
    ax.axis("off")
    total = sum(pc["aire"] for pc in geo["pieces"])
    ax.set_title(("Plan coté avec le mobilier retenu (mode salon), en cm." if mob else "Plan coté, en cm.") + f" Surface au sol ≈ {str(round(total, 1)).replace('.', ',')} m², hauteur sous plafond {geo['H']:g} cm.",
                 fontsize=11, loc="left")
    fig.tight_layout()
    for ext in ("png", "pdf", "svg"):
        fig.savefig(SORTIES / f"plan_2d.{ext}", dpi=170)
    plt.close(fig)


# ---------------------------------------------------------------- IFC
def ifc(geo):
    import ifcopenshell
    import ifcopenshell.api.aggregate
    import ifcopenshell.api.context
    import ifcopenshell.api.geometry
    import ifcopenshell.api.project
    import ifcopenshell.api.root
    import ifcopenshell.api.spatial
    import ifcopenshell.api.style
    import ifcopenshell.api.unit
    import numpy as np

    f = ifcopenshell.api.project.create_file(version="IFC4")
    projet = ifcopenshell.api.root.create_entity(f, ifc_class="IfcProject", name="Appartement")
    ifcopenshell.api.unit.assign_unit(f, length={"is_metric": True, "raw": "METERS"})
    ctx = ifcopenshell.api.context.add_context(f, context_type="Model")
    corps = ifcopenshell.api.context.add_context(f, context_type="Model", context_identifier="Body", target_view="MODEL_VIEW", parent=ctx)
    site = ifcopenshell.api.root.create_entity(f, ifc_class="IfcSite", name="Site")
    bat = ifcopenshell.api.root.create_entity(f, ifc_class="IfcBuilding", name="Immeuble")
    etage = ifcopenshell.api.root.create_entity(f, ifc_class="IfcBuildingStorey", name="Appartement")
    ifcopenshell.api.aggregate.assign_object(f, relating_object=projet, products=[site])
    ifcopenshell.api.aggregate.assign_object(f, relating_object=site, products=[bat])
    ifcopenshell.api.aggregate.assign_object(f, relating_object=bat, products=[etage])

    styles = {}

    def style(couleur, transp=0.0):
        cle = (couleur, transp)
        if cle not in styles:
            r, v, b = (int(couleur[i:i + 2], 16) / 255 for i in (1, 3, 5))
            st = ifcopenshell.api.style.add_style(f, name=couleur)
            ifcopenshell.api.style.add_surface_style(f, style=st, ifc_class="IfcSurfaceStyleShading", attributes={
                "SurfaceColour": {"Name": None, "Red": r, "Green": v, "Blue": b}, "Transparency": transp})
            styles[cle] = st
        return styles[cle]

    def prisme(poly, z0, z1):
        pts = [f.createIfcCartesianPoint([x / 100, y / 100]) for x, y in poly]
        profil = f.createIfcArbitraryClosedProfileDef("AREA", None, f.createIfcPolyline(pts + [pts[0]]))
        pos = f.createIfcAxis2Placement3D(f.createIfcCartesianPoint([0.0, 0.0, z0 / 100]))
        return f.createIfcExtrudedAreaSolid(profil, pos, f.createIfcDirection([0.0, 0.0, 1.0]), (z1 - z0) / 100)

    def element(classe, nom, solides, couleur, transp=0.0):
        el = ifcopenshell.api.root.create_entity(f, ifc_class=classe, name=nom)
        rep = f.createIfcShapeRepresentation(corps, "Body", "SweptSolid", solides)
        ifcopenshell.api.geometry.assign_representation(f, product=el, representation=rep)
        ifcopenshell.api.geometry.edit_object_placement(f, product=el, matrix=np.eye(4))
        ifcopenshell.api.style.assign_representation_styles(f, shape_representation=rep, styles=[style(couleur, transp)])
        ifcopenshell.api.spatial.assign_container(f, relating_structure=etage, products=[el])
        return el

    retenues = {c["cle"]: c["retenue"] for c in geo.get("portes_choix", [])}
    for m in geo["murs"]:
        element("IfcWall", m["nom"], [prisme(q, z0, z1) for q, z0, z1 in volumes_mur(m)], "#f3f0e9")
        for o in menuiseries(m):
            if o.get("choix") and retenues[o["choix"]] != "battante":
                continue
            classe = {"vitre": "IfcWindow", "menuiserie": "IfcMember", "porte": "IfcDoor"}[o["cat"]]
            element(classe, o["nom"], [prisme(o["poly"], o["z0"], o["z1"])], o["couleur"], 0.6 if o["cat"] == "vitre" else 0.0)
    classes = {"dalle": "IfcSlab", "mur": "IfcWall"}
    sanitaires = ("WC", "Vasque", "Receveur", "Évier")
    for o in geo["objets"]:
        if o["cat"] == "cuve" or o.get("forme"):
            continue
        classe = classes.get(o["cat"]) or ("IfcSanitaryTerminal" if o["nom"].startswith(sanitaires) else "IfcFurniture")
        element(classe, o["nom"], [prisme(o["poly"], o["z0"], o["z1"])], o["couleur"])
    if geo.get("mobilier"):
        for cle, r in emprises(geo["mobilier"]["modes"]["salon"] + geo["mobilier"]["fixes"]["fermes"]).items():
            nom = MOBILIER.get(r["groupe"], (r["groupe"],))[0] + ("" if r["groupe"] != "rangement" else f" ({cle.replace('rangement_', '')})")
            element("IfcFurniture", nom + " (encombrement)", [prisme(rect(r["x0"], r["y0"], r["x1"], r["y1"]), 0, r["z1"])],
                    MOBILIER.get(r["groupe"], ("", "#cccccc"))[1])
    for u in geo.get("agencement", []):
        if u.get("retenu") is False:
            continue
        element("IfcFurniture", f"{u['nom']} ({u['lg']:g} × {u['prof']:g} × {u['h']:g})", [prisme(o["poly"], o["z0"], o["z1"]) for o in u["solides"]], SAUGE)
    for pl in geo.get("pliantes", []):
        if pl["retenue"] != "pliante":
            continue
        c = pl["cotes"]
        element("IfcDoor", f"{pl['nom']} (pliante-pivotante 1/3 – 2/3, vantaux {c['vantail13']:g} + {c['vantail23']:g} × {c['hauteur_vantail']:g}, fermée)",
                [prisme(q, pl["z0"], pl["z1"]) for q in pl["vantaux"]], "#f2f2ed")
    for pc in geo["pieces"]:
        element("IfcCovering", f"Sol — {pc['nom']} ({pc['aire']} m²)", [prisme(pc["poly"], 0, 0.5)], pc["couleur"])
    f.write(str(SORTIES / "appartement.ifc"))


# ---------------------------------------------------------------- vue 3D web
def scene_3d(geo, table):
    """La scène complète (solides, cotes, pièces…) telle que la page et Blender la lisent."""
    solides = []
    for m in geo["murs"]:
        for q, z0, z1 in volumes_mur(m):
            solides.append({"nom": m["nom"], "poly": q, "z0": z0, "z1": z1, "couleur": "#f3f0e9", "cat": "mur"})
        solides += menuiseries(m) + debattements(m)
    solides += geo["objets"]
    for u in geo.get("agencement", []):
        solides += u["solides"]
    for pl in geo.get("pliantes", []):
        solides.append({"nom": f"Débattement — {pl['nom']}", "poly": pl["debattement"], "z0": 0.5, "z1": 0.8, "couleur": "#a8402c", "cat": "debattement", "pliante": pl["cle"]})
    for pc in geo["pieces"]:
        solides.append({"nom": pc["nom"], "poly": pc["poly"], "z0": 0, "z1": 0.5, "couleur": pc["couleur"], "cat": "sol", "tex": pc.get("tex")})
    data = {"H": geo["H"], "cotes3d": geo["cotes3d"], "emprise": geo["emprise"], "solides": solides, "parametres": table, "controles": geo["controles"],
            "pieces": [{"nom": pc["nom"], "aire": pc["aire"], "label": pc["label"], "poly": pc["poly"]} for pc in geo["pieces"]],
            "mobilier": geo.get("mobilier")}
    if VARIANTE:
        data.update(variante=VARIANTE, titre=geo["variante"].get("titre"), mobilier_sans=geo["variante"].get("mobilier_sans", []), page=geo["variante"].get("page"),
                    palette=geo["variante"].get("palette"),
                    reperes=geo.get("reperes"), portes_pliantes=geo.get("pliantes", []), portes_choix=geo.get("portes_choix", []),
                    passages=[quad(m, o["pos"], o["pos"] + o["larg"]) for m in geo["murs"] for o in m["ouv"] if o["type"] == "passage"], agencement=[{k: v for k, v in u.items() if k != "solides"} for u in geo.get("agencement", [])])
    return data


def moteur_mobilier():
    """Le calcul des mécanismes de la page « Lit-canapé hybride », extrait tel quel du source pour être embarqué dans la maquette :
    paramètres et cinématique (du bloc DEFAULTS jusqu'aux modes), enchaînement des étapes (step), canapé libre (freeTransform).
    Rend le code d'un objet MOT ; les pièces elles-mêmes viennent de modele/moteur_mobilier.js."""
    lignes = (ICI.parent / "mobilier" / "source" / "lit-canape-hybride.html").read_text().split("\n")
    debut = next(i for i, l in enumerate(lignes) if l.startswith("const DEFAULTS"))
    fin = next(i for i, l in enumerate(lignes) if l.startswith("const $ = id"))

    def fonction(nom):   # une fonction du source, de son en-tête à l'accolade qui la ferme
        i = next(i for i, l in enumerate(lignes) if l.startswith(f"function {nom}("))
        texte, niveau = [], 0
        for l in lignes[i:]:
            texte.append(l)
            niveau += l.count("{") - l.count("}")
            if niveau == 0:
                return "\n".join(texte)
        raise SystemExit(f"Moteur du mobilier : fonction {nom} mal délimitée dans le source")
    meta = json.loads((ICI / "moteur_mobilier.json").read_text())
    code = "\n".join([
        "const MOT = (() => {", "\n".join(lignes[debut:fin]),
        f"const p = {{...DEFAULTS, ...{json.dumps(meta['p'], ensure_ascii=False)}}}, reduce = false;",
        "let st = {...MODES(derive(p)).salon}, tg = {...st}, free = {dx: 0, dy: 0, rot: 0}, freeT = {dx: 0, dy: 0, rot: 0}, freeEff = {dx: 0, rot: 0};",
        fonction("bedPhase"), fonction("step"), fonction("freeTransform"),
        "return { p, derive, parts, MODES, bounds, step, freeTransform, LV, levKin, get st() { return st; }, set st(v) { st = v; }, get tg() { return tg; }, set tg(v) { tg = v; },",
        "  get free() { return free; }, set free(v) { free = v; }, get freeT() { return freeT; }, set freeT(v) { freeT = v; }, get freeEff() { return freeEff; } };",
        "})();"]).replace("</script", "<\\/script")
    return code, {k: meta[k] for k in ("tailles", "groupes", "variables", "repere", "rail", "table", "lvp")}


def var_objets():
    return yaml.safe_load((ICI / "variantes" / f"{VARIANTE}.yaml").read_text()).get("objets") or {}


def vue_3d(data):
    (SORTIES / "scene.json").write_text(json.dumps(data, ensure_ascii=False))  # lu par rendu_blender.py
    modele = (ICI / "vue3d_modele.html").read_text()
    if VARIANTE and data.get("titre"):
        modele = modele.replace("Maquette de l'appartement</title>", data["titre"] + "</title>").replace("<h1>Maquette de l'appartement</h1>", f"<h1>{data['titre']}</h1>")
    moteur = "const MOT = null;"
    if data.get("page") and "mobilier_anime" in (data["page"].get("avec") or []) and (ICI / "moteur_mobilier.json").exists():
        moteur, data["moteur"] = moteur_mobilier()
    if data.get("page") and "capot_anime" in (data["page"].get("avec") or []) and (SORTIES / "mecanismes" / "capot_pistes.json").exists():
        data["mecanismes"] = {"capot": {"gltf": "mecanismes/capot.json", "pistes": "mecanismes/capot_pistes.json"}}   # modele/mecanisme_capot.js
    if VARIANTE and var_objets():   # objets 3D fournis (objets/) : la page les pose à la place des volumes du modèle
        import objets
        data["objets"] = {}
        for cle, o in var_objets().items():
            objets.embarquer(o["source"], SORTIES / "objets" / (cle + ".json"), sans=tuple(o.get("sans") or ()), sans_textures=bool(o.get("sans_textures")))
            d = data["objets"][cle] = dict({k: v for k, v in o.items() if k != "source"}, fichier=f"objets/{cle}.json")
            if o.get("remplace"):   # une pose par objet remplacé (« Plafonnier », « Suspension ») : à l'aplomb de sa première pièce
                poses = {}
                for x in data["solides"]:
                    if re.search(o["remplace"], x["nom"]) and x.get("forme"):
                        poses.setdefault(x["nom"].split(" (")[0], [round(v, 1) for v in x["forme"]["c"][:2]])
                d["poses"] = list(poses.values())
            if o.get("niche"):   # l'emplacement à remplir : celui du volume nommé ; la hauteur libre s'arrête sous ce qui est encastré au-dessus (la plaque)
                v = next(x for x in data["solides"] if x.get("poly") and re.search(o["niche"], x["nom"]))
                bb = lambda x: [min(q[0] for q in x["poly"]), min(q[1] for q in x["poly"]), max(q[0] for q in x["poly"]), max(q[1] for q in x["poly"])]
                n = bb(v)
                dessus = [x["z0"] for x in data["solides"] if x is not v and x.get("poly") and not x.get("forme") and x.get("cat") == "mobilier" and 40 < x["z0"] < v["z1"]
                          and bb(x)[0] < n[2] - 1 and bb(x)[2] > n[0] + 1 and bb(x)[1] < n[3] - 1 and bb(x)[3] > n[1] + 1 and not re.search(o.get("remplace") or "^$", x["nom"])]
                d["niche"] = [round(t, 1) for t in n] + [v["z0"], v["z1"]]
                d["hauteur"] = round(min(dessus + [v["z1"]]), 1)
    if data.get("page") and data["page"].get("rendu") == "realiste" and (SORTIES / "occlusion" / "jeux.json").exists():
        data["page"]["occlusion"] = dict(json.loads((SORTIES / "occlusion" / "jeux.json").read_text()), dossier="occlusion")   # modele/rendu_blender.py --occlusion
    fiches = ICI / "variantes" / f"{VARIANTE}_informations.yaml"
    if VARIANTE and data.get("page") and fiches.exists():   # fiches d'information : leurs volumes fixes sont retrouvés par leur nom
        data["page"]["informations"] = []
        for f in yaml.safe_load(fiches.read_text()):
            noms = {o["nom"] for o in data["solides"] if f.get("noms") and re.search(f["noms"], o["nom"]) and not o.get("option") and ("zone" not in f or (o.get("zone") or "") == f["zone"])}
            noms |= {o["nom"] for o in data["solides"] if o["cat"] == "sol" and o["nom"] in (f.get("sols") or [])}
            data["page"]["informations"].append({"cle": f["cle"], "titre": f["titre"], "texte": f["texte"], "cibles": f.get("cibles") or [], "noms": sorted(noms),
                                                 "agencement": f.get("agencement") or [], "sols": f.get("sols") or [], "viser": f.get("viser", True)})
    modele = modele.replace("/*__MOTEUR__*/", moteur)
    (SORTIES / "vue3d.html").write_text(modele.replace("/*__DONNEES__*/null", json.dumps(data, ensure_ascii=False)))


def main():
    SORTIES.mkdir(parents=True, exist_ok=True)
    p, table = charger()
    geo = construire(p)
    geo["variante"] = p["variante"]
    geo["mobilier"] = charger_mobilier()
    retires = p["variante"].get("mobilier_sans", [])
    if geo["mobilier"] and retires:
        for groupe in ("modes", "fixes"):
            geo["mobilier"][groupe] = {k: [b for b in l if b["groupe"] not in retires] for k, l in geo["mobilier"][groupe].items()}
    geo["pliantes"] = portes_pliantes(geo)
    geo["portes_choix"] = [   # pour chaque ouverture déposée : les portes proposées et celle qui est retenue
        {"cle": o["choix"]["cle"], "lieu": o["choix"]["lieu"], "retenue": o["choix"]["retenue"], "largeur": o["larg"],
         "types": [t for t in ("battante", "pliante") if o["choix"].get(t)] + ["sans"],
         "battante": {"nom": battante(o)["nom"], "texte": o["choix"]["battante"]["texte"], "passage": o["larg"] - 4} if o["choix"].get("battante") else None}
        for m in geo["murs"] for o in m["ouv"] if o.get("choix")]
    for pl in geo["pliantes"]:
        c = pl["cotes"]
        geo["controles"] += [
            {"quoi": f"{pl['nom']} : passage entre les montants (ouverture de {c['baie'][0]:g})", "modele": c["entre_montants"], "mesure": None},
            {"quoi": f"{pl['nom']} : passage libre, porte repliée", "modele": c["passage_ouvert"], "mesure": None},
            {"quoi": f"{pl['nom']} : dépassement de la porte repliée, côté du grand vantail", "modele": c["saillie_couloir"], "mesure": None},
            {"quoi": f"{pl['nom']} : dépassement de la porte repliée, de l'autre côté", "modele": c["saillie_piece"], "mesure": None}]
    if p["variante"].get("radiateur_piece") == "lara":   # même radiateur à inertie que l'option B de la salle de bain, à la place du convecteur
        import zone_lavabo
        anciens = [o for o in geo["objets"] if o["nom"].startswith("Radiateur (")]
        x0 = min(q[0] for o in anciens for q in o["poly"]); x1 = max(q[0] for o in anciens for q in o["poly"])
        geo["objets"] = [o for o in geo["objets"] if o not in anciens] + zone_lavabo.lara((x0 + x1) / 2 - zone_lavabo.LARA["L"] / 2, 0)
    data = scene_3d(geo, table)
    declarees = p["variante"].get("zones")
    if declarees:   # zones isolées travaillées à part : leurs choix sont reportés dans la maquette (modele/integrer_zones.py)
        import integrer_zones
        (SORTIES / "scene_base.json").write_text(json.dumps(data, ensure_ascii=False))   # la maquette avant report : c'est d'elle que zones.py découpe les zones
        data, murs_corriges = integrer_zones.integrer(data, declarees)
        if p["variante"].get("habillage"):
            data["solides"] = habiller(data["solides"], p["variante"]["habillage"], p["variante"].get("palette") or {})
        # le plan et l'IFC suivent : équipements des zones (options par défaut), rangements de projet, murs corrigés
        hors_murs = ("mur", "dalle", "sol", "debattement", "porte", "agencement", "menuiserie", "vitre")
        geo["objets"] = [o for o in geo["objets"] if o["cat"] in ("mur", "dalle")] + [
            o for o in integrer_zones.par_defaut(data["solides"], data["options"]) if o["cat"] not in hors_murs]
        for u in data["agencement"]:
            if u.get("zone"):
                o_, u_, n_ = u["o"], u["u"], u["n"]   # sur le plan : l'emprise du meuble, pas sa première planche
                emprise = [[o_[0] + u_[0] * a + n_[0] * b, o_[1] + u_[1] * a + n_[1] * b] for a, b in ((0, 0), (u["lg"], 0), (u["lg"], u["prof"]), (0, u["prof"]))]
                geo["agencement"].append(dict(u, boites=[{"poly": emprise, "z0": 0, "z1": u["h"]}] + u["boites"],
                                              solides=[o for o in data["solides"] if o["cat"] == "agencement" and o.get("groupe") == u["cle"]]))
        for m in geo["murs"]:
            if m["nom"] in murs_corriges:   # même mur, à sa longueur corrigée (le long de son axe)
                lg, d, _ = repere_mur(m)
                fin = max((q[0] - m["p1"][0]) * d[0] + (q[1] - m["p1"][1]) * d[1] for q in murs_corriges[m["nom"]])
                m["p2"] = (m["p1"][0] + d[0] * fin, m["p1"][1] + d[1] * fin)
    if p["variante"].get("sols") == "calepinage":   # sols finis : parquet et carrelage posés d'après le calepinage du propriétaire
        import sols
        fini = sols.generer(data, SORTIES / "sols")
        for o in data["solides"]:
            if o["cat"] == "sol" and o["nom"] != "Placard":
                o["tex"] = {"image": fini["image"], "relief": fini.get("relief"), "lx": fini["lx"], "ly": fini["ly"]}
        data["sols"] = fini
    plan_2d(geo, table)
    if not VARIANTE:   # les fiches de détail ne changent pas d'une variante à l'autre
        import fiches
        fiches.generer(p)
    ifc(geo)
    if (ICI / "vue3d_modele.html").exists():
        vue_3d(data)
    print("Surfaces :", ", ".join(f"{pc['nom']} {pc['aire']} m²" for pc in geo["pieces"]))
    for c in geo["controles"]:
        print("Contrôle :", c)


if __name__ == "__main__":
    main()
