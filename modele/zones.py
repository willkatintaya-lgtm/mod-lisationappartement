#!/usr/bin/env python3
"""Zones isolées : un morceau de l'appartement, seul dans un espace vide, pour travailler dessus sans le reste.

Lit sorties/[VARIANTE/]scene.json (écrit par generer.py), ne garde que ce qui se trouve dans la zone — les murs, la dalle
et le sol sont coupés net au bord de la zone, les équipements sont gardés entiers ou pas du tout — et écrit dans
sorties/[VARIANTE/]zones/CLE/ :
  scene.json   la zone, au même format que la scène complète (lue par rendu_blender.py --zone CLE)
  index.html   la page de la zone, autonome (bibliothèques incluses) : elle s'ouvre d'un double-clic, sans connexion
  page.html    la même, bibliothèques chargées depuis internet (pour une publication en ligne)
  cotes.md     les cotes de la zone, avec leur origine (mesuré, déduit, proxy)
  fiches/      les fiches de détail qui concernent la zone
Les coordonnées restent celles de l'appartement (cm, x depuis le mur de la fenêtre, y depuis le mur du radiateur).

Usage :
  python3 modele/zones.py --variante v2                 # les trois zones
  python3 modele/zones.py --variante v2 kitchenette     # une seule
  python3 modele/zones.py --variante v2 --zip           # assemble aussi les archives CLE.zip (après rendu_blender.py --zone)
"""
import importlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union

ICI = Path(__file__).parent
RACINE = ICI.parent
VARIANTE = sys.argv[sys.argv.index("--variante") + 1] if "--variante" in sys.argv else None
BASE = RACINE / "sorties" / VARIANTE if VARIANTE else RACINE / "sorties"
LIBS = ("three.min.js", "OrbitControls.js", "GLTFLoader.js")


# ---------------------------------------------------------------- définition des zones
def boite(D, nom, cat="mur"):
    """Encombrement en plan (x0, y0, x1, y1) des solides de ce nom."""
    pts = [p for o in D["solides"] if o["cat"] == cat and o["nom"].startswith(nom) for p in o["poly"]]
    if not pts:
        sys.exit(f"Zone : élément introuvable dans la scène : {nom}")
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def zones(D):
    """Les zones, calculées d'après les murs de la scène : si une cote change, la découpe suit.
    garde : rectangles où tout est gardé (murs coupés au bord) ; sol : rectangles où seuls le sol et la dalle sont gardés (le recul)."""
    fond = boite(D, "Cloison fond kitchenette")          # entre la kitchenette et la salle de bain
    sep = boite(D, "Cloison kitchenette / placard")
    long_ = boite(D, "Mur long (kitchenette, SDB)")
    # le mur du placard, vu de la pièce principale : le pan plein qui va de la porte de la pièce à la kitchenette
    pans = [o["poly"] for o in D["solides"] if o["cat"] == "mur" and o["nom"] == "Cloison pièce / entrée" and o["z0"] == 0 and o["z1"] == D["H"]]
    q = max(pans, key=lambda q: max(p[1] for p in q))
    cpe = (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q))
    muret = boite(D, "Muret douche (côté)")              # entre la douche et le lavabo
    bas = boite(D, "Muret douche (bas)")
    droit = boite(D, "Mur droit SDB")
    cse = boite(D, "Cloison SDB / entrée")
    porte = boite(D, "Porte battante de la salle de bain", "porte") if any(
        o["cat"] == "porte" and o["nom"].startswith("Porte battante de la salle de bain") for o in D["solides"]) else boite(D, "Porte SDB", "porte")
    H = D["H"]
    return {
        "kitchenette": {
            "titre": "Kitchenette, isolée",
            "resume": "La niche de la kitchenette avec ses trois murs sur toute la hauteur (fond, bout du mur long à gauche, cloison du placard à droite), "
                      "le tronçon de mur du placard qui la prolonge à droite, et 90 cm de sol devant.",
            "garde": [(sep[0], sep[1], fond[2], long_[3]), (cpe[0], cpe[1], cpe[2], sep[1])],
            "sol": [(cpe[0] - 90, cpe[1], cpe[0], long_[1])],
            "sections": ["general", "kitchenette", "placard"],
            "controles": ["kitchenette", "évier", "plaque", "faïence", "plan de travail"],
            "fiches": ["kitchenette"],
            "camera": ((205, 238, 205), (412, 222, 118)),
            "visite": (300, 225, 440, 225),
            "pose": (335, 190),
            "lampes": [((345, 225, 235), 24), ((290, 225, 140), 20)],
            "vues": {"face": ((262, 224, 150), (435, 224, 122)), "biais_evier": ((292, 150, 172), (430, 250, 105)),
                     "biais_plaque": ((300, 300, 172), (425, 195, 105))},
            "catalogue": [["Meuble bas 60 × 58", 60, 58, 87, "#d9d4c8"], ["Meuble haut 60 × 35", 60, 35, 60, "#d9d4c8"],
                          ["Réfrigérateur table top", 55, 57, 85, "#cfd4d8"], ["Colonne 60 × 58", 60, 58, 200, "#d9d4c8"]],
        },
        "lavabo": {
            "titre": "Salle de bain, côté lavabo, isolé",
            "resume": "Toute la partie de la salle de bain à droite du muret qui sépare la douche du lavabo (le muret compris, prolongé par une "
                      "ligne droite jusqu'au mur de l'entrée) : lavabo et son meuble, miroir, réglette, placards hauts, mur de droite, radiateur, "
                      "et le mur de l'entrée avec la porte entière.",
            "garde": [(muret[0], cse[1], droit[2], long_[3]), (porte[0] - 10, cse[1], muret[0], cse[3])],
            "sol": [],
            "sections": ["general", "salle_de_bain"],
            "controles": ["sdb", "salle de bain", "lavabo", "vasque", "radiateur"],
            "fiches": ["lavabo"],
            "camera": ((420, 195, 215), (612, 236, 100)),
            "visite": (585, 190, 606, 270),
            "pose": (600, 175),
            # Repère optionnel de la page : trait vertical rouge sur le mur de droite, du sol à 182 cm, à faire glisser le long du mur
            "ligne": {"x": droit[0], "y": 200, "y0": cse[3], "y1": long_[1], "h": 182},
            "lampes": [((605, 195, 240), 14), ((572, 172, 150), 10)],
            "vues": {"face": ((596, 150, 150), (606, 284, 105)), "biais": ((560, 142, 165), (640, 270, 95)),
                     "mur_droit": ((566, 205, 160), (657, 215, 110)), "chauffage": ((585, 262, 150), (640, 127, 85)),
                     "chauffage_pres": ((596, 192, 125), (636, 127, 72))},
            "catalogue": [["Meuble vasque 80 × 46", 80, 46, 55, "#d9d4c8"], ["Colonne 30 × 30", 30, 30, 170, "#d9d4c8"],
                          ["Armoire de toilette 80 × 15", 80, 15, 70, "#d9d4c8"], ["Lave-linge", 60, 60, 85, "#cfd4d8"]],
        },
        "douche": {
            "titre": "Douche, isolée",
            "resume": "La douche avec ses murs sur toute la hauteur (cloison du fond côté kitchenette, mur long, muret du lavabo, pan coupé, "
                      "muret bas), sans receveur (le sol de la salle de bain y continue), la porte de douche pliante retenue, deux options de robinetterie au choix (barre haute ou colonne), deux tablettes à coller (sur le pan coupé, ou en variante sur le muret bas), et le recul devant elle jusqu'au mur de l'entrée, "
                      "avec les WC qui s'y trouvent.",
            "sans": ["Receveur de douche"],          # il n'y en a pas en réalité (propriétaire) : les parois descendent au sol
            "au_sol": "Douche (paroi",
            "ajouts": "zone_douche.ajouts",          # porte de douche retenue et robinetterie au choix : modele/zone_douche.py
            "pointages": {"Receveur de douche": {
                "bouton": "Où était le receveur",
                "texte": "Receveur : le bac posé au sol d'une douche, qui recueille l'eau et la mène à la bonde. Dans la maquette, c'était une dalle de "
                         "{l:g} × {p:g} cm, haute de {h:g} cm (hauteur supposée, jamais mesurée) : la zone bleue. Retirée : le sol de la salle de bain continue."}},
            "garde": [(fond[0], cse[3], muret[2], long_[3])],
            "sol": [],
            "sections": ["general", "salle_de_bain"],
            "controles": ["douche", "muret", "pan coupé", "wc"],
            "fiches": [],
            "camera": ((575, 60, 235), (492, 244, 95)),
            "visite": (515, 165, 490, 250),
            "pose": (520, 170),
            "lampes": [((492, 244, 238), 14), ((510, 165, 238), 14), ((528, 160, 140), 10)],
            "vues": {"entree": ((528, 150, 160), (488, 262, 110)), "interieur": ((505, 222, 160), (452, 280, 120)),
                     "robinetterie": ((556, 210, 135), (447, 249, 168)), "tablettes": ((462, 222, 158), (545, 271, 132)), "muret": ((522, 264, 162), (458, 209, 128)),
                     "haut": ((545, 150, 240), (492, 246, 60))},
            "catalogue": [["Paroi de douche fixe 80", 80, 1, 200, "#bcd9ea"], ["Porte de douche coulissante 90", 90, 3, 200, "#bcd9ea"],
                          ["Receveur 90 × 80", 90, 80, 4, "#f1f1ee"], ["Colonne de douche", 12, 8, 110, "#c4c6c8"]],
        },
    }


# ---------------------------------------------------------------- découpe
def polys(geom):
    """Les polygones simples d'un résultat de découpe, contour extérieur seulement, sans les éclats."""
    if geom.is_empty:
        return []
    parts = geom.geoms if isinstance(geom, MultiPolygon) or geom.geom_type == "GeometryCollection" else [geom]
    return [[[round(x, 3), round(y, 3)] for x, y in p.exterior.coords[:-1]] for p in parts if p.geom_type == "Polygon" and p.area > 0.5]


def centre(o):
    if o.get("forme"):
        return o["forme"]["c"][:2]
    if o.get("cuve"):
        return o["cuve"]["cx"], o["cuve"]["cy"]
    xs, ys = [p[0] for p in o["poly"]], [p[1] for p in o["poly"]]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def dedans(pt, rects, marge=0.0):
    return any(x0 - marge <= pt[0] <= x1 + marge and y0 - marge <= pt[1] <= y1 + marge for x0, y0, x1, y1 in rects)


def pointages(D, z):
    """Emplacements à montrer dans la page par un bouton (contour, points, cotes) : des éléments de la maquette complète retirés de la zone."""
    liste = []
    for nom, pt in (z.get("pointages") or {}).items():
        o = next(o for o in D["solides"] if o["nom"] == nom)
        x0, y0, x1, y1 = boite(D, nom, o["cat"])
        liste.append({"nom": nom, "bouton": pt["bouton"], "poly": o["poly"], "z0": o["z0"], "z1": o["z1"],
                      "texte": pt["texte"].format(l=x1 - x0, p=y1 - y0, h=o["z1"] - o["z0"])})
    return liste


def decouper(D, cle, z):
    garde = unary_union([box(*r) for r in z["garde"]])
    plancher = unary_union([box(*r) for r in z["garde"] + z["sol"]])
    solides, portes_gardees = [], set()
    for o in D["solides"]:
        cat = o["cat"]
        if cat in ("agencement", "debattement"):
            continue
        if cat in ("mur", "dalle", "sol"):
            if o.get("trous"):
                continue
            for q in polys(Polygon(o["poly"]).intersection(garde if cat == "mur" else plancher)):
                solides.append({**o, "poly": q})
            continue
        if not dedans(centre(o), z["garde"]):
            continue
        if o["nom"] in z.get("sans", ()):
            continue
        o = dict(o)
        if z.get("au_sol") and o["nom"].startswith(z["au_sol"]):
            o["z0"] = 0
        if o.get("choix"):   # porte au choix : dans une zone, c'est la porte retenue, sans menu
            if next((c["retenue"] for c in D.get("portes_choix") or [] if c["cle"] == o["choix"]), "battante") != "battante":
                continue
            portes_gardees.add(o.pop("choix"))
        solides.append(o)
    for o in D["solides"]:   # débattement des portes gardées, limité au sol de la zone
        if o["cat"] == "debattement" and o.get("choix") in portes_gardees:
            for q in polys(Polygon(o["poly"]).intersection(plancher)):
                solides.append({k: v for k, v in {**o, "poly": q}.items() if k != "choix"})
    pieces = []
    for pc in D["pieces"]:
        morceaux = polys(Polygon(pc["poly"]).intersection(plancher))
        if not morceaux:
            continue
        q = max(morceaux, key=lambda q: Polygon(q).area)
        pt = Polygon(q).representative_point()
        pieces.append({"nom": pc["nom"], "aire": round(Polygon(q).area / 1e4, 2), "label": [round(pt.x, 1), round(pt.y, 1)], "poly": q})
    ajouts = {}
    if z.get("ajouts"):   # solides, cotes et porte animée propres à la zone, calculés par un module à part
        module, fonction = z["ajouts"].split(".")
        ajouts = getattr(importlib.import_module(module), fonction)(D)
        solides += ajouts.get("solides", [])
    x0, y0, x1, y1 = plancher.bounds
    murs = [o for o in solides if o["cat"] == "mur"]
    equip = [o["nom"] for o in solides if o["cat"] not in ("mur", "dalle", "sol", "debattement") and not o.get("option")]
    lim = z["garde"] + z["sol"]
    mots = [m.lower() for m in z["controles"]]
    return {
        "H": D["H"], "emprise": [x0, y0, x1, y1], "solides": solides, "pieces": pieces,
        "cotes3d": [c for c in D["cotes3d"] if dedans(c["a"], lim, 12) and dedans(c["b"], lim, 12)],
        "parametres": [p for p in D["parametres"] if p["section"] in z["sections"]] + ajouts.get("parametres", []),
        "controles": [c for c in D["controles"] if any(m in c["quoi"].lower() for m in mots) and "pliante" not in c["quoi"].lower()],
        "mobilier": None, "variante": D.get("variante"), "titre": z["titre"], "mobilier_sans": [], "reperes": D.get("reperes"),
        "portes_pliantes": [], "portes_choix": [], "passages": [], "agencement": [],
        "zone": {
            "cle": cle, "titre": z["titre"], "resume": z["resume"], "garde": z["garde"], "sol": z["sol"],
            "plafond": polys(garde), "fiches": z["fiches"], "camera": z["camera"], "visite": z["visite"], "pose": z["pose"],
            "lampes": z["lampes"], "vues": z["vues"], "catalogue": z["catalogue"], "ligne": z.get("ligne"),
            "pointages": pointages(D, z), "porte": ajouts.get("porte"), "options": ajouts.get("options"),
            "chiffres": [f"{x1 - x0:g} × {y1 - y0:g} cm au sol, murs compris", f"{D['H']:g} cm sous plafond",
                         f"{len(murs)} pans de mur, {len(equip)} éléments d'équipement"],
        },
    }


# ---------------------------------------------------------------- fichiers
def page(Z, autonome):
    modele = (ICI / "vue3d_modele.html").read_text()
    titre = Z["titre"]
    modele = modele.replace("Maquette de l'appartement</title>", titre + "</title>").replace("<h1>Maquette de l'appartement</h1>", f"<h1>{titre}</h1>")
    if autonome:   # bibliothèques dans la page : elle s'ouvre sans connexion (les polices retombent sur celles de l'ordinateur)
        import re
        for lib in LIBS:
            code = (ICI / "lib" / lib).read_text().replace("</script", "<\\/script")
            modele, n = re.subn(r'<script src="https://[^"]*/' + re.escape(lib) + r'"></script>', lambda m: "<script>" + code + "</script>", modele)
            if n != 1:
                sys.exit(f"Page autonome : balise de {lib} introuvable dans le modèle de page")
    if Z["zone"]["cle"] == "lavabo":   # panneau des options du lavabo : modele/zone_lavabo.py
        import zone_lavabo
        modele = zone_lavabo.injecter(modele)
    modele = modele.replace("/*__MOTEUR__*/", "const MOT = null;")   # pas de mobilier animé dans une zone
    return modele.replace("/*__DONNEES__*/null", json.dumps(Z, ensure_ascii=False).replace("</", "<\\/"))


def cotes_md(Z):
    lignes = [f"# {Z['titre']} : cotes du modèle", "", Z["zone"]["resume"], "",
              "Unité : cm. Origine : **mesure** = relevé sur place ; **deduit** = calculé d'après des mesures ; "
              "**proxy** = valeur vraisemblable faute de mesure, à vérifier avant de s'en servir.", "",
              "| Section | Cote | cm | Origine | Commentaire |", "|---|---|---|---|---|"]
    for p in Z["parametres"]:
        lignes.append(f"| {p['section']} | {p['nom']} | {p['valeur']:g} | {p['origine']} | {p['note']} |")
    if Z["controles"]:
        lignes += ["", "## Là où le modèle s'écarte des mesures", "", "| Élément | Modèle | Mesuré |", "|---|---|---|"]
        lignes += [f"| {c['quoi']} | {c['modele']:g} | {'non mesuré' if c['mesure'] is None else format(c['mesure'], 'g')} |" for c in Z["controles"]]
    lignes += ["", "## Éléments de la zone", "", "Emprise en plan et hauteurs, dans le repère de l'appartement.", "",
               "| Élément | Nature | x | y | z |", "|---|---|---|---|---|"]
    for o in Z["solides"]:
        if o["cat"] in ("sol", "dalle", "debattement"):
            continue
        xs, ys = [p[0] for p in o["poly"]], [p[1] for p in o["poly"]]
        lignes.append(f"| {o['nom']} | {o['cat']} | {min(xs):g} → {max(xs):g} | {min(ys):g} → {max(ys):g} | {o['z0']:g} → {o['z1']:g} |")
    return "\n".join(lignes) + "\n"


LISEZ_MOI = """{titre}
{trait}

{resume}

Contenu de l'archive
  index.html     la maquette de la zone. Double-clic : elle s'ouvre dans le navigateur, sans connexion.
                 Vue 3D, vue de dessus, visite à pied, outil de mesure, hauteur de coupe des murs, ajout de volumes
                 (meubles) qu'on déplace et redimensionne. Les aménagements sont gardés dans le navigateur.
  {cle}.blend    la scène Blender (4.2 ou plus récent), matières et lumières comprises.
  {cle}.glb      le même modèle en glTF, pour une autre visionneuse ou un autre logiciel 3D.
  rendus/        images calculées par Blender.
  cotes.md       toutes les cotes de la zone et leur origine : mesuré, déduit ou proxy (valeur supposée, à vérifier).
  fiches/        fiches de détail cotées, quand il y en a pour la zone.
  scene.json     la description de la zone dont tout le reste est tiré.

Repère : celui de l'appartement entier, en cm. x part du mur de la fenêtre, y du mur du radiateur, z du sol.
La zone est découpée dans la maquette complète : murs, sol et dalle sont coupés net à son bord, le reste est vide.
"""


def ecrire(cle, Z):
    dossier = BASE / "zones" / cle
    dossier.mkdir(parents=True, exist_ok=True)
    if cle == "lavabo":   # constats propres à la zone (étagère, cloison au ras du plan…) : modele/zone_lavabo.py
        import zone_lavabo
        Z = zone_lavabo.ajuster(Z)
    (dossier / "scene.json").write_text(json.dumps(Z, ensure_ascii=False))
    (dossier / "index.html").write_text(page(Z, True))
    (dossier / "page.html").write_text(page(Z, False))
    (dossier / "cotes.md").write_text(cotes_md(Z))
    lisez = LISEZ_MOI.format(titre=Z["titre"], trait="=" * len(Z["titre"]), resume=Z["zone"]["resume"], cle=cle)
    if Z["zone"].get("options"):   # zone à options : la page les montre toutes, Blender en pose une par fichier
        for op in Z["zone"]["options"]:
            lisez += f"\n{op['titre']} : {len(op['choix'])} options au choix. Dans index.html, un sélecteur passe de l'une à l'autre.\n" + "".join(
                f"  {c['nom']} : {'dans les fichiers sans suffixe' if c['cle'] == op['defaut'] else 'fichiers en _' + c['cle'] + ' quand ils existent'}\n" for c in op["choix"])
    (dossier / "LISEZ-MOI.txt").write_text(lisez)
    for f in Z["zone"]["fiches"]:
        src = RACINE / "sorties" / "fiches" / f"{f}.png"
        if src.exists():
            (dossier / "fiches").mkdir(exist_ok=True)
            shutil.copy(src, dossier / "fiches" / src.name)
    if cle == "lavabo":   # fiche annotée pour la zone (98 entre murs, étagère à 180,5, bonde décalée)
        shutil.copy(ICI / "zone_lavabo" / "fiche_lavabo.png", dossier / "fiches" / "lavabo.png")
    return dossier


def archiver(cle):
    dossier = BASE / "zones" / cle
    manquants = [n for n in (f"{cle}.blend", f"{cle}.glb") if not (dossier / n).exists()]
    if manquants:
        print(f"{cle} : archive sans {', '.join(manquants)} (lancer rendu_blender.py --zone {cle} --export)")
    cible = BASE / "zones" / f"{cle}.zip"
    with zipfile.ZipFile(cible, "w", zipfile.ZIP_DEFLATED) as a:
        for f in sorted(dossier.rglob("*")):
            if f.is_file() and f.name != "page.html" and not f.name.endswith(".blend1") and f.name != "_essai.png":
                a.write(f, f"{cle}/{f.relative_to(dossier)}")
    return cible


def scene_source():
    """La scène dont les zones sont découpées : la maquette telle que generer.py la construit, avant que les choix faits dans
    les zones n'y soient reportés (scene_base.json, écrit quand la variante intègre ses zones ; sinon scene.json)."""
    f = BASE / "scene_base.json"
    return json.loads((f if f.exists() else BASE / "scene.json").read_text())


def main():
    D = scene_source()
    defs = zones(D)
    choix = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] != "--variante"] or list(defs)
    for cle in choix:
        if cle not in defs:
            sys.exit(f"Zone inconnue : {cle} (zones : {', '.join(defs)})")
        Z = decouper(D, cle, defs[cle])
        dossier = ecrire(cle, Z)
        print(f"{cle} : {len(Z['solides'])} solides, emprise {Z['emprise']}, {len(Z['cotes3d'])} mesures, {len(Z['parametres'])} cotes → {dossier.relative_to(RACINE)}")
        if "--zip" in sys.argv:
            cible = archiver(cle)
            print(f"  archive {cible.relative_to(RACINE)} ({cible.stat().st_size / 1e6:.1f} Mo)")


if __name__ == "__main__":
    main()
