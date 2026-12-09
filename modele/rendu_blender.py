#!/usr/bin/env python3
"""Rendu photoréaliste de l'appartement avec Blender (moteur Cycles).

Lit sorties/scene.json (écrit par generer.py), reconstruit la scène dans Blender avec des matériaux
physiques, la lumière du jour par la fenêtre et les lampes, puis calcule les vues.

Installation : pip install bpy pillow numpy
Usage : python3 modele/rendu_blender.py [--variante v2] [--essai] [--export | --cuisson] [nom_de_vue ...]
Avec --variante NOM, la scène lue et les fichiers écrits sont ceux de sorties/NOM/.
Avec --option CLE (par exemple entree_long_court), le rangement CLE remplace celui proposé par défaut dans sa famille ;
les fichiers écrits portent alors son suffixe (visite_court/, rendus/…_court.png, appartement_court.blend).
Dans les passages où la porte est au choix, c'est le type retenu par la variante qui est posé ; --portes battante|pliante|sans
en pose un autre et --portes-ouvertes ouvre ces portes en grand. Ces deux réglages ne servent qu'aux images
(…_pliante.png, …_ouvertes.png) : les fichiers 3D gardent les portes retenues, fermées.
"""
import json
import math
import random
import sys
import time
from pathlib import Path

import bpy  # doit être importé avant bmesh et mathutils, qu'il fournit
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from PIL import Image, ImageDraw

RACINE = Path(__file__).parent.parent
VARIANTE = sys.argv[sys.argv.index("--variante") + 1] if "--variante" in sys.argv else None
BASE = RACINE / "sorties" / VARIANTE if VARIANTE else RACINE / "sorties"
ZONE = sys.argv[sys.argv.index("--zone") + 1] if "--zone" in sys.argv else None   # zone isolée, écrite par zones.py
if ZONE:
    BASE = BASE / "zones" / ZONE
SORTIES = BASE / "rendus"
TEX = RACINE / "sorties" / "rendus" / "textures"
D = json.loads((BASE / "scene.json").read_text())
# Zone à options de chauffage (zone lavabo) : --chauffage B pose l'option B à la place de celle de la scène, pour les images
CHAUFFAGE = sys.argv[sys.argv.index("--chauffage") + 1] if "--chauffage" in sys.argv else None
if CHAUFFAGE:
    D["solides"] = [o for o in D["solides"] if not o.get("chauffage")] + D["zone"]["chauffage"][CHAUFFAGE]["solides"]
H = D["H"]
ESSAI = "--essai" in sys.argv
EXPORT_SEUL = "--export" in sys.argv   # ne refait que les fichiers 3D (.blend et .glb), sans calculer d'image
CUISSON = "--cuisson" in sys.argv       # calcule l'éclairage une fois pour toutes, pour la visite à pied de la page
OCCLUSION = "--occlusion" in sys.argv   # calcule l'occlusion (coins, dessous et arrière des meubles assombris), un jeu par configuration du mobilier
OPTION = sys.argv[sys.argv.index("--option") + 1] if "--option" in sys.argv else None
PORTES_OUVERTES = "--portes-ouvertes" in sys.argv   # portes au choix ouvertes, pour les images (les fichiers 3D gardent les portes fermées)
PORTES = sys.argv[sys.argv.index("--portes") + 1] if "--portes" in sys.argv else None   # battante, pliante ou sans : remplace le type retenu, pour les images
CHOIX = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] not in ("--variante", "--option", "--portes", "--zone", "--choix", "--chauffage")]
_UNITES = D.get("agencement") or []
_OPT = next((u for u in _UNITES if u["cle"] == OPTION), None)
if OPTION and not _OPT:
    sys.exit(f"Option inconnue : {OPTION}")
SUF = "_" + _OPT["suffixe"] if _OPT else ""
# Zone à options (D["zone"]["options"], par exemple la robinetterie de la douche) : --choix CLE pose cette option-là, et les fichiers
# écrits portent son suffixe ; sans --choix, c'est l'option par défaut, sans suffixe.
_OPTS_ZONE = (D.get("zone") or {}).get("options") or D.get("options")   # maquette complète : options des zones reportées
# Plusieurs groupes d'options : --choix B,M (une clé par groupe à changer, séparées par des virgules) ; les autres groupes gardent leur défaut.
_DEMANDE = sys.argv[sys.argv.index("--choix") + 1].split(",") if "--choix" in sys.argv else []
CHOIX_ZONE = {next((c for c in _DEMANDE if any(x["cle"] == c for x in g["choix"])), g["defaut"]) for g in _OPTS_ZONE or []}
if _DEMANDE:
    SUF = "_" + "_".join(_DEMANDE)
NOM_3D = ZONE or "appartement"   # nom des fichiers .blend et .glb
# Occlusion : ce que la page dessine ou anime elle-même n'est pas cuit — options encore ouvertes, portes, meubles à mécanisme,
# volumes remplacés par un objet 3D (lampes, réfrigérateur). Le volume du réfrigérateur reste comme écran.
_MECA = {u["cle"] for u in _UNITES if u.get("mecanisme")}
_OBJETS = {}
if OCCLUSION and VARIANTE:
    import re
    import yaml
    _OBJETS = yaml.safe_load((Path(__file__).parent / "variantes" / f"{VARIANTE}.yaml").read_text()).get("objets") or {}


def hors_occlusion(o):
    """None : cuit comme le reste ; "sans" : pas construit ; "ecran" : construit seulement pour faire de l'ombre."""
    for ob in _OBJETS.values():
        if ob.get("remplace") and re.search(ob["remplace"], o["nom"]):
            return "ecran" if ob.get("niche") and re.search(ob["niche"], o["nom"]) else "sans"
    if o.get("option") or o.get("volet") or o["cat"] == "porte" or (o["cat"] == "agencement" and o.get("groupe") in _MECA):
        return "sans"
    return None


# rangements construits : ceux proposés par défaut, sauf dans la famille de l'option demandée
RANGEMENTS = {u["cle"] for u in _UNITES if (u["cle"] == OPTION if _OPT and u.get("famille") == _OPT.get("famille") else u.get("defaut") is not False)}


def lin(hexa):
    """Couleur hexadécimale sRGB → RVB linéaire (ce qu'attend Blender)."""
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)


# ---------------------------------------------------------------- textures dessinées
def textures():
    TEX.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(4)
    n = 512

    def taches(im, nb, couleurs, r0, r1, alpha):
        calque = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        d = ImageDraw.Draw(calque)
        for _ in range(nb):
            x, y, r = rnd.random() * n, rnd.random() * n, r0 + rnd.random() * (r1 - r0)
            c = rnd.choice(couleurs) + (int(alpha[0] + rnd.random() * (alpha[1] - alpha[0])),)
            for dx in (-n, 0, n):          # dessiné aussi sur les bords opposés : la texture se répète sans raccord
                for dy in (-n, 0, n):
                    d.ellipse((x + dx - r, y + dy - r * 0.7, x + dx + r, y + dy + r * 0.7), fill=c)
        return Image.alpha_composite(im, calque)

    lino = Image.new("RGBA", (n, n), (181, 170, 147, 255))
    lino = taches(lino, 500, [(255, 250, 235), (95, 80, 55)], 5, 26, (5, 14))
    lino = taches(lino, 9000, [(255, 255, 250), (70, 60, 45)], 0.5, 1.4, (12, 34))
    lino.convert("RGB").save(TEX / "lino.png")
    granit = Image.new("RGBA", (n, n), (150, 149, 145, 255))
    granit = taches(granit, 5200, [(40, 40, 44), (240, 240, 236), (112, 104, 96), (188, 186, 180)], 0.7, 2.6, (150, 230))
    granit.convert("RGB").save(TEX / "granite.png")
    car = Image.new("RGB", (256, 256), (243, 243, 240))
    ImageDraw.Draw(car).rectangle((0, 0, 255, 255), outline=(176, 176, 170), width=4)
    car.save(TEX / "carrelage.png")


# ---------------------------------------------------------------- matériaux
MATS = {}


def principe(nom, couleur, rugosite=0.5, metal=0.0, vernis=0.0):
    if nom in MATS:
        return MATS[nom]
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(couleur) if isinstance(couleur, str) else couleur
    b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal
    if vernis and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = vernis
        b.inputs["Coat Roughness"].default_value = 0.05
    MATS[nom] = m
    return m


def texture(nom, fichier, taille_m, rugosite, axes="xy"):
    """Matériau à texture image, plaquée selon les coordonnées réelles (en mètres) : pas de dépliage UV à faire."""
    if nom in MATS:
        return MATS[nom]
    m = principe(nom, "#ffffff", rugosite)
    nt = m.node_tree
    if CUISSON:
        img = nt.nodes.new("ShaderNodeTexImage")
        img.image = bpy.data.images.load(str(TEX / fichier))
        nt.links.new(img.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
        return m
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(TEX / fichier))
    nt.links.new(coord.outputs["Object"], sep.inputs[0])
    for i, axe in enumerate(axes):
        mult = nt.nodes.new("ShaderNodeMath")
        mult.operation = "MULTIPLY"
        mult.inputs[1].default_value = 1 / (taille_m[i] if isinstance(taille_m, tuple) else taille_m)   # taille de l'image, par axe si elle n'est pas carrée
        nt.links.new(sep.outputs["xyz".index(axe)], mult.inputs[0])
        nt.links.new(mult.outputs[0], comb.inputs[i])
    nt.links.new(comb.outputs[0], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def verre():
    """Vitrage : du verre pour la caméra, transparent pour les ombres, sinon la lumière du jour n'entre pas."""
    if "verre" in MATS:
        return MATS["verre"]
    m = bpy.data.materials.new("verre")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    sortie = nt.nodes.new("ShaderNodeOutputMaterial")
    melange = nt.nodes.new("ShaderNodeMixShader")
    v = nt.nodes.new("ShaderNodeBsdfGlass")
    v.inputs["Roughness"].default_value = 0.0
    v.inputs["IOR"].default_value = 1.05
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    chemin = nt.nodes.new("ShaderNodeLightPath")
    nt.links.new(chemin.outputs["Is Shadow Ray"], melange.inputs[0])
    nt.links.new(v.outputs[0], melange.inputs[1])
    nt.links.new(t.outputs[0], melange.inputs[2])
    nt.links.new(melange.outputs[0], sortie.inputs["Surface"])
    MATS["verre"] = m
    return m


def lumineux(nom, couleur, force):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    sortie = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = lin(couleur)
    e.inputs["Strength"].default_value = force
    nt.links.new(e.outputs[0], sortie.inputs["Surface"])
    return m


def materiau(o):
    n, cat, tex = o["nom"], o["cat"], o.get("tex")
    if cat == "vitre":
        return verre()
    if n.startswith("Robinetterie"):
        c = o["couleur"]
        return principe("chrome", "#e3e5e6", 0.07, 1.0) if c == "#dfe2e4" else principe("robinetterie " + c, c, 0.32, 1.0 if c == "#c9cdd0" else 0.0)
    if (n.startswith("Porte de douche (") and "cale" not in n) or n.startswith("Tablette à coller"):
        return principe("aluminium", "#c4c6c8", 0.35, 1.0)
    if isinstance(tex, dict):   # sols finis d'après le calepinage : une image qui couvre l'appartement (modele/sols.py)
        return texture("sols calepinés", BASE / tex["image"], (tex["lx"] / 100, tex["ly"] / 100), 0.36)
    if tex == "granite":
        return texture("sol gris moucheté", "granite.png", 0.5, 0.42)
    if tex == "lino":
        return texture("lino beige", "lino.png", 1.0, 0.38)
    if tex == "carrelage":
        return texture("faïence fond", "carrelage.png", 0.15, 0.12, "yz") if "fond" in n else texture("faïence côté", "carrelage.png", 0.15, 0.12, "xz")
    if n.startswith("Miroir"):
        return principe("miroir", "#f2f4f4", 0.02, 1.0)
    if n in ("Réglette (tube)", "Suspension (ampoule)") or n.endswith("(diffuseur LED)"):
        return MATS.setdefault("lampe allumée", lumineux("lampe allumée", "#ffe9bf", 9))
    if "ampoule" in n:
        return principe("ampoule éteinte", "#f4f1e6", 0.15)
    if n.startswith("Plafonnier"):
        return principe("laiton", "#b08d4a", 0.3, 1.0)
    if n.startswith(("Voyant", "Pastille")):
        return principe("rouge", "#b3261c", 0.4)
    if n.startswith("Manette"):
        return principe("noir", "#161618", 0.35)
    if n.startswith("Foyer"):
        return principe("fonte", "#242426", 0.65)
    if n.startswith("Vitrocéramique"):
        return principe("vitrocéramique noire", "#0e0f11", 0.06, 0.0, 0.5)
    if n.startswith("Plaque de cuisson"):
        return principe("inox brossé", "#c4c8cb", 0.36, 1.0)
    if n.startswith("Bouton rond"):
        return principe("bouton " + o["couleur"], o["couleur"], 0.3)
    if "trop-plein" in n or "bouchon" in n:
        return principe("noir", "#161618", 0.35)
    if "trou" in n or n.startswith("Bouton"):
        return principe("noir", "#161618", 0.35)
    if n.startswith("Robinet"):
        return principe("chrome", "#e3e5e6", 0.07, 1.0)
    if n.startswith(("Évier", "Robinet", "Bonde", "Siphon")):
        return principe("inox", "#c9cdd0", 0.28, 1.0)
    if n.startswith(("Vasque", "WC")):
        return principe("céramique", "#fafaf7", 0.06, 0.0, 0.6)
    if n.startswith(("Meuble lavabo", "Plan de travail")):
        return principe("stratifié blanc", "#f3f2ed", 0.28)
    if n == "Télé (écran)":
        return principe("écran", "#050608", 0.08, 0.0, 0.5)
    if cat == "agencement":
        return principe("laque " + o["couleur"], o["couleur"], 0.3 if "poignée" in n or n.startswith(("Télé", "Enceinte")) else 0.45)
    if cat == "mur":
        return principe("peinture " + o["couleur"], o["couleur"], 0.85)
    if cat == "porte":
        return principe("porte " + o["couleur"], o["couleur"], 0.38)
    if cat == "menuiserie" or n.startswith(("Coffre", "Radiateur")):
        return principe("laqué blanc", "#f5f5f2", 0.3)
    return principe("mat " + o["couleur"], o["couleur"], 0.5)


# ---------------------------------------------------------------- géométrie
def objet(nom, bm, mat, lisse=False, biseau=0.0, cat="mobilier"):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    if lisse:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(nom, me)
    ob["cat"] = cat
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if biseau:
        b = ob.modifiers.new("Arêtes adoucies", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = biseau, 2, "ANGLE", math.radians(40)
    return ob


def prisme(nom, poly, z0, z1, mat, trous=(), biseau=0.0, cat="mobilier"):
    """Polygone (en cm, avec trous éventuels) extrudé entre z0 et z1."""
    boucles = [poly] + list(trous)
    bm = bmesh.new()
    bas = [[bm.verts.new((x / 100, y / 100, z0 / 100)) for x, y in b] for b in boucles]
    haut = [[bm.verts.new((x / 100, y / 100, z1 / 100)) for x, y in b] for b in boucles]
    pb, ph = [v for b in bas for v in b], [v for b in haut for v in b]
    for a, b, c in tessellate_polygon([[Vector((x, y, 0)) for x, y in bo] for bo in boucles]):
        for liste in (pb, ph):
            try:
                bm.faces.new((liste[a], liste[b], liste[c]))
            except ValueError:
                pass
    for lb, lh in zip(bas, haut):
        k = len(lb)
        for i in range(k):
            try:
                bm.faces.new((lb[i], lb[(i + 1) % k], lh[(i + 1) % k], lh[i]))
            except ValueError:
                pass
    bmesh.ops.dissolve_limit(bm, angle_limit=0.002, verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet(nom, bm, mat, biseau=biseau, cat=cat)


def coque(o, mat):
    """Cuve de la vasque : demi-coque elliptique."""
    c, prof = o["cuve"], (o["z1"] - o["z0"]) / 100
    bm = bmesh.new()
    anneaux = []
    for j in range(13):
        phi = math.pi / 2 * j / 13
        anneaux.append([bm.verts.new(((c["cx"] + c["ra"] * math.cos(phi) * math.cos(t)) / 100,
                                      (c["cy"] + c["rb"] * math.cos(phi) * math.sin(t)) / 100,
                                      o["z1"] / 100 - prof * math.sin(phi))) for t in (2 * math.pi * i / 48 for i in range(48))])
    fond = bm.verts.new((c["cx"] / 100, c["cy"] / 100, o["z0"] / 100))
    for a, b in zip(anneaux, anneaux[1:]):
        for i in range(48):
            bm.faces.new((a[i], a[(i + 1) % 48], b[(i + 1) % 48], b[i]))
    for i in range(48):
        bm.faces.new((anneaux[-1][i], anneaux[-1][(i + 1) % 48], fond))
    return objet(o["nom"], bm, mat, lisse=True)


def solide(o, mat):
    """Cylindre, cône ou sphère orienté selon son axe."""
    f = o["forme"]
    bm = bmesh.new()
    if f["type"] == "sphere":
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=f["r"] / 100)
    else:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=36, radius1=f["r"] / 100, radius2=f["r2"] / 100, depth=f["l"] / 100)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Vector((0, 0, 1)).rotation_difference(Vector(f["axe"]).normalized()).to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(f["c"]) / 100)
    return objet(o["nom"], bm, mat, lisse=f["type"] == "sphere")


def rect_oriente(p, u, n, lu, ln):
    """Rectangle centré en p, de longueur lu selon u et ln selon n."""
    return [(p[0] + u[0] * a + n[0] * b, p[1] + u[1] * a + n[1] * b) for a, b in ((-lu / 2, -ln / 2), (lu / 2, -ln / 2), (lu / 2, ln / 2), (-lu / 2, ln / 2))]


def poignees(o):
    q = o["poly"]
    a = ((q[0][0] + q[3][0]) / 2, (q[0][1] + q[3][1]) / 2)
    b = ((q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2)
    libre, charn = (b, a) if o["charniere"] == "debut" else (a, b)
    lg = math.hypot(charn[0] - libre[0], charn[1] - libre[1])
    u = ((charn[0] - libre[0]) / lg, (charn[1] - libre[1]) / lg)
    n = (-u[1], u[0])
    ep = math.hypot(q[3][0] - q[0][0], q[3][1] - q[0][1])
    alu = principe("aluminium", "#c4c6c8", 0.35, 1.0)
    for s in (-1, 1):
        base = (libre[0] + u[0] * 7, libre[1] + u[1] * 7)
        dec = lambda d: (base[0] + n[0] * s * d, base[1] + n[1] * s * d)
        prisme("Plaque de poignée", rect_oriente(dec(ep / 2 + 0.3), u, n, 4, 0.6), 96, 114, alu, cat="poignee")
        prisme("Tige de poignée", rect_oriente(dec(ep / 2 + 2.3), u, n, 1.8, 4), 104.1, 105.9, alu, cat="poignee")
        centre = (dec(ep / 2 + 4.6)[0] + u[0] * 5, dec(ep / 2 + 4.6)[1] + u[1] * 5)
        prisme("Béquille", rect_oriente(centre, u, n, 12, 1.8), 104.1, 105.9, alu, biseau=0.004, cat="poignee")


def plinthes(piece, portes):
    """Plinthe blanche le long des murs d'une pièce, interrompue devant les portes et les passages."""
    poly = piece["poly"]
    aire = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    blanc = principe("laqué blanc", "#f5f5f2", 0.3)
    axes = []
    for o in portes:
        q = o["poly"]
        axes.append((((q[0][0] + q[3][0]) / 2, (q[0][1] + q[3][1]) / 2), ((q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2)))

    def devant_porte(p):
        for a, b in axes:
            lg2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
            t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / lg2
            if -0.02 <= t <= 1.02 and math.hypot(p[0] - a[0] - t * (b[0] - a[0]), p[1] - a[1] - t * (b[1] - a[1])) < 14:
                return True
        return False

    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        lg = math.hypot(x1 - x0, y1 - y0)
        if lg < 3:
            continue
        u = ((x1 - x0) / lg, (y1 - y0) / lg)
        n = (-u[1], u[0]) if aire > 0 else (u[1], -u[0])     # vers l'intérieur de la pièce
        debut, s = None, 0.0
        while s <= lg + 2:
            libre = s <= lg and not devant_porte((x0 + u[0] * s, y0 + u[1] * s))
            if libre and debut is None:
                debut = s
            if not libre and debut is not None:
                fin = min(s - 2, lg)
                if fin - debut > 4:
                    m = (x0 + u[0] * (debut + fin) / 2 + n[0] * 0.6, y0 + u[1] * (debut + fin) / 2 + n[1] * 0.6)
                    prisme("Plinthe", rect_oriente(m, u, n, fin - debut, 1.2), 0, 7, blanc, cat="mur")
                debut = None
            s += 2


def type_porte(cle):
    """Type de porte posé dans un passage au choix : celui retenu par la variante, sauf demande contraire (--portes).
    L'éclairage de la visite est calculé passages ouverts : la page pose et anime elle-même la porte choisie."""
    if CUISSON:
        return "sans"
    return PORTES or next((c["retenue"] for c in D.get("portes_choix") or [] if c["cle"] == cle), "battante")


def porte_battante_ouverte(o):
    """La porte battante au choix, ouverte en grand : elle tourne autour de ses charnières, du côté de son débattement."""
    arc = next((d["poly"] for d in D["solides"] if d["cat"] == "debattement" and d.get("choix") == o["choix"]), None)
    if not arc:
        return o
    q = o["poly"]
    bout = (q[0], q[3]) if o["charniere"] == "debut" else (q[1], q[2])
    h = min(bout, key=lambda c: math.dist(c, arc[-1]))
    libre = q[1] if o["charniere"] == "debut" else q[0]
    def tourner(a):
        co, si = math.cos(a), math.sin(a)
        return lambda c: [h[0] + (c[0] - h[0]) * co - (c[1] - h[1]) * si, h[1] + (c[0] - h[0]) * si + (c[1] - h[1]) * co]
    t = min((tourner(a) for a in (math.radians(88), -math.radians(88))), key=lambda f: math.dist(f(libre), arc[-1]))
    return {**o, "poly": [t(c) for c in q]}


def importer_portes_pliantes():
    """Portes pliantes-pivotantes (modele/porte_rst.py) : un glTF par porte, déjà dans le repère de l'appartement, porte fermée.
    Quatre objets par porte : bâti, vantail 1/3, vantail 2/3 et coulisseau du rail."""
    import shutil
    import tempfile
    from mathutils import Matrix
    for pl in D.get("portes_pliantes") or []:
        if type_porte(pl["cle"]) != "pliante":
            continue
        tmp = Path(tempfile.mkdtemp()) / f"{pl['cle']}.gltf"
        shutil.copy(BASE / pl["fichier"], tmp)
        avant = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(tmp))
        nouveaux = [o for o in bpy.data.objects if o not in avant]
        bpy.ops.object.select_all(action="DESELECT")
        for o in nouveaux:
            o.select_set(True)
        bpy.context.view_layer.objects.active = nouveaux[0]
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
        for o in nouveaux:
            if o.type != "MESH":
                bpy.data.objects.remove(o)
        mailles = {o.name.replace(pl["cle"] + "_", ""): o for o in bpy.data.objects if o not in avant}
        bpy.ops.object.select_all(action="DESELECT")
        for o in mailles.values():
            o.select_set(True)
            o["cat"] = "porte_pliante"
        bpy.context.view_layer.objects.active = mailles["bati"]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if PORTES_OUVERTES:   # même mouvement que dans la page : le 1/3 tourne autour du pivot, le 2/3 autour des paumelles qui le suivent
            a = pl["sens"] * math.pi / 2
            co, si = math.cos(a), math.sin(a)
            P, H0, G0 = pl["pivot"], pl["pli"], pl["doigt"]
            Ht = (P[0] + (H0[0] - P[0]) * co + (H0[1] - P[1]) * si, P[1] - (H0[0] - P[0]) * si + (H0[1] - P[1]) * co)
            Gt = (Ht[0] + (G0[0] - H0[0]) * co - (G0[1] - H0[1]) * si, Ht[1] + (G0[0] - H0[0]) * si + (G0[1] - H0[1]) * co)
            pose = lambda c, ang, vers: (Matrix.Translation((vers[0] / 100, vers[1] / 100, 0)) @ Matrix.Rotation(ang, 4, "Z")
                                         @ Matrix.Translation((-c[0] / 100, -c[1] / 100, 0)))
            mailles["vantail13"].matrix_world = pose(P, -a, P)
            mailles["vantail23"].matrix_world = pose(H0, a, Ht)
            mailles["coulisseau"].matrix_world = pose(G0, 0, Gt)


def importer_mobilier():
    """Mobilier retenu (page « Lit-canapé hybride ») : glTF déjà dans le repère de l'appartement, mode salon, fermé."""
    import shutil
    import tempfile
    dossier = RACINE / "sorties" / "mobilier"
    for nom in ("meubles_fermes", "armoire_lit_salon"):
        src = dossier / f"{nom}.json"
        if not src.exists():
            continue
        tmp = Path(tempfile.mkdtemp()) / f"{nom}.gltf"
        shutil.copy(src, tmp)
        avant = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(tmp))
        nouveaux = [o for o in bpy.data.objects if o not in avant]
        if "rangement" in D.get("mobilier_sans", []):   # variante sans le rangement mural : on retire ses pièces
            def du_rangement(o):
                while o:
                    if o.name.startswith("rangement_mural"):
                        return True
                    o = o.parent
                return False
            for o in [o for o in nouveaux if du_rangement(o)]:
                nouveaux.remove(o)
                bpy.data.objects.remove(o)
        bpy.ops.object.select_all(action="DESELECT")
        for o in nouveaux:
            o.select_set(True)
        bpy.context.view_layer.objects.active = nouveaux[0]
        bpy.ops.object.make_single_user(object=True, obdata=True)
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
        for o in nouveaux:
            if o.type != "MESH":
                bpy.data.objects.remove(o)
        mailles = [o for o in bpy.data.objects if o not in avant]
        bpy.ops.object.select_all(action="DESELECT")
        for o in mailles:
            o.select_set(True)
            o["cat"] = "mobilier_retenu"
        bpy.context.view_layer.objects.active = mailles[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        # faces à sens unique (doublures des niches, vues de l'intérieur) : Cycles affiche les deux faces, on rend l'envers transparent
        for m in {s_.material for o in mailles for s_ in o.material_slots if s_.material}:
            if not m.use_backface_culling or not m.use_nodes or m.get("envers_transparent"):
                continue
            nt = m.node_tree
            sortie = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            lien = sortie.inputs["Surface"].links[0] if sortie.inputs["Surface"].links else None
            if not lien:
                continue
            geo, tr, mix = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
            nt.links.new(lien.from_socket, mix.inputs[1])
            nt.links.new(tr.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], sortie.inputs["Surface"])
            m["envers_transparent"] = True
        shutil.rmtree(tmp.parent, ignore_errors=True)


def lampe(nom, pos, watts, couleur="#ffd9a8", rayon=0.04):
    la = bpy.data.lights.new(nom, "POINT")
    if CUISSON:   # une seule exposition pour tout l'appartement : les lampes sont ramenées au niveau du jour, et moins orangées
        watts, couleur = watts * 0.036, "#fff7ec"
    la.energy, la.color, la.shadow_soft_size = watts, lin(couleur)[:3], rayon
    ob = bpy.data.objects.new(nom, la)
    ob.location = (pos[0] / 100, pos[1] / 100, pos[2] / 100)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def construire():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    textures()
    portes = [o for o in D["solides"] if o["cat"] == "porte" and (not o.get("choix") or type_porte(o["choix"]) == "battante")]
    if PORTES_OUVERTES:
        portes = [porte_battante_ouverte(o) if o.get("choix") else o for o in portes]
    if OCCLUSION:
        portes = []
    for o in [o for o in D["solides"] if o["cat"] != "porte"] + portes:
        if o["cat"] == "debattement" or (o["cat"] == "agencement" and o["groupe"] not in RANGEMENTS):
            continue
        ecran = hors_occlusion(o) if OCCLUSION else None
        if ecran == "sans":
            continue
        if ecran == "ecran":
            prisme(o["nom"], o["poly"], o["z0"], o["z1"], materiau(o), cat="occulteur")
            continue
        if o.get("option") and o["option"] not in CHOIX_ZONE:   # zone à options : seule l'option choisie est posée
            continue
        if CUISSON and o.get("volet"):   # la porte de douche est animée par la page : lumière cuite porte ouverte
            continue
        mat = materiau(o)
        if o["cat"] == "cuve":
            coque(o, mat)["cat"] = "mobilier"
            continue
        if o.get("forme"):
            solide(o, mat)["cat"] = "mobilier"
            continue
        mince = min(o["z1"] - o["z0"], *(max(c) - min(c) for c in zip(*o["poly"]))) < 2.5
        biseau = 0.003 if o["cat"] in ("mobilier", "porte", "menuiserie", "agencement") and not mince and not o.get("tex") else 0.0
        prisme(o["nom"], o["poly"], o["z0"], o["z1"], mat, o.get("trous") or (), biseau,
               cat="porte_battante" if o["cat"] == "porte" and o.get("charniere") else o["cat"])
    for o in portes:
        if o.get("charniere"):
            poignees(o)
    if ZONE:
        return decor_zone()
    if not OCCLUSION:   # occlusion : le mobilier et les portes sont ceux de la page (modele/occulteurs.js), posés comme écrans
        importer_mobilier()
        importer_portes_pliantes()
    for p in D["pieces"]:
        if p["nom"] in ("Pièce principale", "Entrée"):
            plinthes(p, portes + [{"poly": q} for q in D.get("passages") or []])
    x0, y0, x1, y1 = D["emprise"]
    prisme("Plafond", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], H, H + 20, principe("plafond", "#f6f4ee", 0.9), cat="mur")
    # Dehors : un sol et une façade en face, pour que la fenêtre ne donne pas sur le vide
    prisme("Sol extérieur", [(-3000, -3000), (x0 - 1, -3000), (x0 - 1, 3000), (-3000, 3000)], -320, -300, principe("dehors sol", "#6f7a5c", 0.9), cat="decor")
    prisme("Façade d'en face", [(-1500, -1500), (-1460, -1500), (-1460, 1500), (-1500, 1500)], -300, 900, principe("dehors façade", "#d8d2c4", 0.8), cat="decor")

    # Lumière du jour : ciel clair et soleil bas entrant par la fenêtre (elle regarde vers les x négatifs)
    monde = bpy.data.worlds.new("Ciel")
    monde.use_nodes = True
    fond = monde.node_tree.nodes["Background"]
    fond.inputs["Color"].default_value = lin("#cfe0f5")
    fond.inputs["Strength"].default_value = 1.6
    bpy.context.scene.world = monde
    soleil = bpy.data.lights.new("Soleil", "SUN")
    soleil.energy, soleil.angle, soleil.color = 2.2, math.radians(3), lin("#fff1dc")[:3]
    os_ = bpy.data.objects.new("Soleil", soleil)
    os_.rotation_euler = Vector((0.80, 0.22, -0.56)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(os_)
    # Portail de lumière dans l'ouverture de la fenêtre : il guide le calcul de la lumière du ciel et réduit beaucoup le grain
    vitres = [o for o in D["solides"] if o["cat"] == "vitre"]
    if vitres and not ZONE:
        ys = [pt[1] for o in vitres for pt in o["poly"]]
        zs = [z for o in vitres for z in (o["z0"], o["z1"])]
        po = bpy.data.lights.new("Portail fenêtre", "AREA")
        po.shape, po.size, po.size_y = "RECTANGLE", (max(ys) - min(ys) + 30) / 100, (max(zs) - min(zs) + 30) / 100
        po.cycles.is_portal = True
        op = bpy.data.objects.new("Portail fenêtre", po)
        op.location = (-0.22, (min(ys) + max(ys)) / 200, (min(zs) + max(zs)) / 200)
        op.rotation_euler = Vector((1, 0, 0)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(op)
    # Lampes : le salon est éclairé par le jour (plafonnier éteint) ; l'entrée et la salle de bain, sans fenêtre, sont allumées
    for o in D["solides"]:
        if o["nom"] == "Suspension (ampoule)":
            c = o["forme"]["c"]
            lampe("Suspension entrée", (c[0], c[1], c[2] - 6), 16)
        elif o["nom"] == "Réglette (tube)":
            c = o["forme"]["c"]
            for dx in (-14, 0, 14):
                lampe("Réglette", (c[0] + dx, c[1] - 6, c[2]), 6, "#fff0d6", 0.05)
        elif o["nom"].endswith("(diffuseur LED)"):   # applique LED de la salle de bain (zone lavabo reportée) : seule lumière de la pièce
            xs, ys = [p[0] for p in o["poly"]], [p[1] for p in o["poly"]]
            for f in (0.2, 0.5, 0.8):
                ob = lampe("Applique LED", (min(xs) + f * (max(xs) - min(xs)), sum(ys) / len(ys), o["z0"] - 1.5), 7, "#fff6ea", 0.05)
                ob.visible_camera = ob.visible_glossy = False


def decor_zone():
    """Zone isolée : un plafond sur la zone seulement, le vide noir autour, et ses propres lampes."""
    for i, q in enumerate(D["zone"]["plafond"]):
        prisme("Plafond" if not i else f"Plafond {i + 1}", q, H, H + 20, principe("plafond", "#f6f4ee", 0.9), cat="mur")
    monde = bpy.data.worlds.new("Vide")
    monde.use_nodes = True
    fond = monde.node_tree.nodes["Background"]
    fond.inputs["Color"].default_value = (0, 0, 0, 1)
    fond.inputs["Strength"].default_value = 0
    bpy.context.scene.world = monde
    for i, (pos, watts) in enumerate(D["zone"]["lampes"]):
        lampe(f"Lampe de la zone {i + 1}", pos, watts, "#fff0d6", 0.06)
    for o in D["solides"]:
        if o["nom"] == "Réglette (tube)":
            c = o["forme"]["c"]
            for dx in (-14, 0, 14):
                lampe("Réglette", (c[0] + dx, c[1] - 6, c[2]), 6, "#fff0d6", 0.05)
        elif o["nom"].endswith("(diffuseur LED)"):   # applique LED à diffuseur plat (zone lavabo)
            xs, ys = [p[0] for p in o["poly"]], [p[1] for p in o["poly"]]
            for f in (0.2, 0.5, 0.8):
                ob = lampe("Applique LED", (min(xs) + f * (max(xs) - min(xs)), sum(ys) / len(ys), o["z0"] - 1.5), 5, "#fff6ea", 0.05)
                ob.visible_camera = ob.visible_glossy = False   # seul le diffuseur se voit, pas les points de lumière


# ---------------------------------------------------------------- vues et rendu
VUES = {  # nom : (position de l'œil, point regardé), en cm
    "kitchenette": ((62, 150, 165), (430, 172, 112)),
    "fenetre": ((335, 62, 165), (0, 190, 122)),
    "salle_de_bain": ((522, 148, 160), (606, 266, 96)),
    "plaque": ((322, 214, 168), (408, 196, 92)),
    "evier": ((338, 268, 150), (424, 247, 96)),
    "lavabo": ((588, 208, 128), (601, 262, 88)),
    "rangement": ((205, 215, 160), (195, 0, 118)),
    "armoire": ((175, 55, 160), (235, 284, 105)),
    "radiateur": ((118, 100, 88), (54, 4, 33)),
    "plafonnier": ((290, 50, 150), (192, 142, 250)),
    "entree": ((398, 38, 160), (560, 68, 185)),
    # variante v2 : meuble télé seul, rangements d'entrée
    "meuble_tele": ((215, 232, 150), (190, 0, 80)),
    "entree_rangements": ((387, 46, 160), (600, 62, 120)),      # dos à la porte de la pièce principale, vers la porte d'entrée
    "entree_depuis_porte": ((618, 62, 160), (380, 52, 118)),     # dos à la porte d'entrée, vers la pièce principale
    "entree_mur_sdb": ((505, 22, 160), (478, 120, 125)),         # dos au rangement du mur long, face à celui de la salle de bain
    "entree_mur_long": ((462, 85, 160), (452, 0, 120)),          # dos au rangement de la salle de bain, face à celui du mur long
    "wc": ((545, 150, 150), (470, 162, 40)),                     # les toilettes, depuis la porte de la salle de bain
    "sejour": ((330, 40, 165), (120, 200, 80)),                  # la pièce principale et son parquet, depuis la porte
    "douche": ((528, 150, 160), (488, 262, 110)),                # la douche et sa porte pliante, depuis la salle de bain
    "capot_four": ((185, 92, 150), (375, 126, 132)),             # le capot pliant du mini-four et la table, sur le mur du placard
    "chauffage_sdb": ((585, 262, 150), (640, 127, 85)),          # le petit mur du chauffage, dos au lavabo
    "entree_cles": ((530, 30, 160), (628, 118, 125)),            # le petit rangement à clés, entre la salle de bain et la porte d'entrée
    "porte_piece_entree": ((505, 52, 160), (382, 41, 112)),      # porte de la pièce principale, vue de l'entrée
    "porte_piece_salon": ((245, 62, 160), (382, 41, 112)),       # la même, vue de la pièce principale
    "porte_sdb_entree": ((556, 22, 160), (560, 120, 112)),       # porte de la salle de bain, vue de l'entrée
}


def camera(nom):
    oeil, cible = VUES[nom]
    cam = bpy.data.cameras.new(nom)
    cam.lens, cam.sensor_width, cam.clip_start = 17, 36, 0.03
    ob = bpy.data.objects.new("Caméra " + nom, cam)
    ob.location = Vector(oeil) / 100
    ob.rotation_euler = (Vector(cible) - Vector(oeil)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def rendre(nom, largeur, hauteur, echantillons, chemin):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = largeur, hauteur, 100
    sc.cycles.samples = echantillons
    sc.render.filepath = str(chemin)
    bpy.ops.render.render(write_still=True)


DECOR = ("Plafond", "Plafond 2", "Plafond 3", "Sol extérieur", "Façade d'en face")


def ranger_decor():
    """Plafond et décor extérieur dans une collection à part, masquée à l'écran mais présente dans les rendus."""
    col = bpy.data.collections.new("Décor des rendus (plafond, extérieur)")
    bpy.context.scene.collection.children.link(col)
    for ob in list(bpy.context.scene.collection.objects):
        if ob.name in DECOR:
            bpy.context.scene.collection.objects.unlink(ob)
            col.objects.link(ob)
    col.hide_viewport = False   # visible : le plafond et la vue par la fenêtre servent à la visite dans Blender


def preparer_ouverture():
    """À l'ouverture dans Blender : vue en couleurs, à l'intérieur, à hauteur d'yeux, sans les repères techniques."""
    sc = bpy.context.scene
    for moteur in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):   # mode « Rendu » de la fenêtre en temps réel
        try:
            sc.render.engine = moteur
            break
        except TypeError:
            pass
    for attr in ("use_raytracing", "use_shadows"):
        if hasattr(sc.eevee, attr):
            setattr(sc.eevee, attr, True)
    oeil, cible = Vector((0.55, 1.45, 1.6)), Vector((4.3, 1.65, 1.3))
    if ZONE:   # devant le côté ouvert de la zone
        oeil, cible = (Vector(v) / 100 for v in D["zone"]["camera"])
    direction = (cible - oeil).normalized()
    for ecran in bpy.data.screens:
        for zone in ecran.areas:
            if zone.type != "VIEW_3D":
                continue
            vue = zone.spaces.active
            vue.shading.type = "MATERIAL"          # couleurs et matières, rapide sur n'importe quel ordinateur
            vue.overlay.show_overlays = False      # pas de grille ni de contours orange
            vue.lens, vue.clip_start = 20, 0.01
            r = vue.region_3d
            r.view_perspective = "PERSP"
            r.view_rotation = direction.to_track_quat("-Z", "Y")
            r.view_distance = 0.3
            r.view_location = oeil + direction * 0.3
    for ob in sc.objects:
        ob.select_set(False)
    bpy.context.view_layer.objects.active = None


def exporter_glb():
    """Fichier .glb pour les visionneuses en ligne : l'appartement seul, ouvert par le dessus."""
    for m in bpy.data.materials:           # les textures plaquées sans dépliage ne s'exportent pas : on passe en couleur unie
        if m.use_nodes and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
            base = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
            for lien in list(base.links):
                m.node_tree.links.remove(lien)
            base.default_value = lin({"lino beige": "#b5aa93", "sol gris moucheté": "#969591", "sols calepinés": "#c2a06e"}.get(m.name, "#f1f1ee"))
    for m in bpy.data.materials:           # beaucoup de visionneuses n'ont pas d'environnement à refléter : métaux adoucis, vitrage simplifié
        if not m.use_nodes:
            continue
        if m.name == "verre":
            m.node_tree.nodes.clear()
            sortie = m.node_tree.nodes.new("ShaderNodeOutputMaterial")
            b = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
            b.inputs["Base Color"].default_value = lin("#bcd9ea")
            b.inputs["Alpha"].default_value = 0.35
            b.inputs["Roughness"].default_value = 0.1
            m.node_tree.links.new(b.outputs[0], sortie.inputs["Surface"])
            for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
                try:
                    setattr(m, attr, val)
                except (AttributeError, TypeError):
                    pass
        elif "Principled BSDF" in m.node_tree.nodes:
            b = m.node_tree.nodes["Principled BSDF"]
            if b.inputs["Metallic"].default_value > 0.3:
                b.inputs["Metallic"].default_value = 0.3
                b.inputs["Roughness"].default_value = max(0.35, b.inputs["Roughness"].default_value)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and ob.name not in DECOR:
            ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(BASE / f"{NOM_3D}{SUF}.glb"), export_format="GLB", use_selection=True, export_apply=True)


def lisser(px, masque, sigma):
    """Enlève le grain du calcul : flou gaussien appliqué îlot par îlot (chaque face cuite séparément, sans mélanger
    les faces voisines dans l'image), puis remplissage des vides par le texel cuit le plus proche (pas de liseré aux arêtes)."""
    from scipy import ndimage
    etiquettes, _ = ndimage.label(masque)
    sortie, r = px.copy(), int(sigma * 3) + 1
    for i, tranche in enumerate(ndimage.find_objects(etiquettes), 1):
        large = tuple(slice(max(0, t.start - r), t.stop + r) for t in tranche)
        m = (etiquettes[large] == i).astype(np.float32)
        num = ndimage.gaussian_filter(px[large] * m[..., None], sigma=(sigma, sigma, 0))
        den = ndimage.gaussian_filter(m, sigma)
        zone = sortie[large]
        zone[m > 0] = (num / np.maximum(den[..., None], 1e-4))[m > 0]
    _, proche = ndimage.distance_transform_edt(~masque, return_indices=True)
    return sortie[proche[0], proche[1]]


def glb_vers_json(glb, sortie):
    """Réécrit un .glb en glTF d'un seul fichier JSON (données en base64) : c'est la forme que la page publiée peut servir."""
    import base64
    import struct
    brut = Path(glb).read_bytes()
    lg_json = struct.unpack_from("<I", brut, 12)[0]
    doc = json.loads(brut[20:20 + lg_json])
    lg_bin = struct.unpack_from("<I", brut, 20 + lg_json)[0]
    binaire = brut[28 + lg_json:28 + lg_json + lg_bin]
    doc["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(binaire).decode()
    Path(sortie).write_text(json.dumps(doc, separators=(",", ":")))


def remplir(px, masque):
    """Remplit les texels non cuits par le texel cuit le plus proche (évite les liserés aux arêtes)."""
    from scipy import ndimage
    _, proche = ndimage.distance_transform_edt(~masque, return_indices=True)
    return px[proche[0], proche[1]]


def materiau_eclaire(nom, fichier):
    """Matériau « déjà éclairé » : exporté en glTF comme KHR_materials_unlit, affiché tel quel par les visionneuses."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    so = nt.nodes.new("ShaderNodeOutputMaterial")
    fond = nt.nodes.new("ShaderNodeBackground")
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(fichier))
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "lumiere"
    nt.links.new(uv.outputs["UV"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], fond.inputs["Color"])
    nt.links.new(fond.outputs[0], so.inputs["Surface"])
    m.use_backface_culling = True   # exporté « une seule face » : les doublures des niches restent ouvertes dans les visionneuses
    return m


def materiau_dessus():
    """Dessus des murs et des meubles coupés au plafond : gris foncé uni, comme les murs coupés sur un plan."""
    if "dessus des murs" in bpy.data.materials:
        return bpy.data.materials["dessus des murs"]
    m = bpy.data.materials.new("dessus des murs")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    fond = m.node_tree.nodes.new("ShaderNodeBackground")
    fond.inputs["Color"].default_value = lin("#4a5057")
    m.node_tree.links.new(fond.outputs[0], m.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    m.use_backface_culling = True
    return m


def cuire(tailles, echantillons):
    """Éclairage cuit : la lumière de Cycles est enregistrée dans des images plaquées sur les murs, les sols et les équipements.

    Sorties dans sorties/visite/ : visite.glb (géométrie, couleurs, deux jeux de coordonnées) et lm_*.jpg (lumière),
    et sorties/appartement_eclaire.glb : l'appartement avec la lumière de Blender intégrée, pour les visionneuses en ligne.
    """
    sc = bpy.context.scene
    sortie = BASE / f"visite{SUF}"
    sortie.mkdir(parents=True, exist_ok=True)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.sample_clamp_indirect = 8, 5, 4
    for m in bpy.data.materials:          # la lumière cuite est celle reçue par une surface mate : les métaux sont neutralisés
        if m.use_nodes and "Principled BSDF" in m.node_tree.nodes:
            m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0
    hors = ("decor", "porte_battante", "poignee", "vitre", "porte_pliante")
    for ob in sc.objects:   # les portes pliantes sont animées par la page : la lumière est cuite passages ouverts
        if ob.get("cat") == "porte_pliante":
            ob.hide_render = True
    cibles = [ob for ob in sc.objects if ob.type == "MESH" and ob.get("cat") not in hors and len(ob.data.polygons)
              and not (ob.active_material and ob.active_material.name == "lampe allumée")]
    regles = {"lino beige": ("xy", 1.0), "sol gris moucheté": ("xy", 0.5), "faïence fond": ("yz", 0.15), "faïence côté": ("xz", 0.15)}
    cal = next((o["tex"] for o in D["solides"] if isinstance(o.get("tex"), dict)), None)
    if cal:
        regles["sols calepinés"] = ("xy", (cal["lx"] / 100, cal["ly"] / 100))
    for ob in cibles:
        ob.modifiers.clear()
        uv = ob.data.uv_layers.new(name="albedo")
        regle = regles.get(ob.active_material.name)
        if regle:
            (a, b), t = regle
            ia, ib = "xyz".index(a), "xyz".index(b)
            for boucle in ob.data.loops:
                co = ob.data.vertices[boucle.vertex_index].co
                ta, tb = t if isinstance(t, tuple) else (t, t)
                uv.data[boucle.index].uv = (co[ia] / ta, co[ib] / tb)
    groupes = {"murs": [o for o in cibles if o["cat"] == "mur" and o.name != "Plafond"], "plafond": [o for o in cibles if o.name == "Plafond"],
               "sols": [o for o in cibles if o["cat"] in ("sol", "dalle")], "mobilier": [o for o in cibles if o.get("cat") == "mobilier_retenu"],
               "agencement": [o for o in cibles if o.get("cat") == "agencement"]}
    groupes["equipements"] = [o for o in cibles if not any(o in groupes[g] for g in ("murs", "plafond", "sols", "mobilier", "agencement"))]
    groupes = {k: v for k, v in groupes.items() if v}
    images, couleurs = {}, {}
    for nom, obs in groupes.items():
        bpy.ops.object.select_all(action="DESELECT")
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
        g = bpy.context.view_layer.objects.active
        g.name = "cuit_" + nom
        g.data.uv_layers["albedo"].active_render = True
        lm = g.data.uv_layers.new(name="lumiere")
        g.data.uv_layers.active = lm
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006)
        bpy.ops.object.mode_set(mode="OBJECT")
        taille = tailles.get(nom, 1024)
        sc.cycles.samples = echantillons.get(nom, 96)
        img = bpy.data.images.new("lm_" + nom, taille, taille, float_buffer=True, alpha=True)
        for emplacement in g.material_slots:
            nt = emplacement.material.node_tree
            noeud = nt.nodes.get("cuisson") or nt.nodes.new("ShaderNodeTexImage")
            noeud.name, noeud.image = "cuisson", img
            for n_ in nt.nodes:
                n_.select = False
            noeud.select = True
            nt.nodes.active = noeud
        t0 = time.time()
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=1, use_clear=True, uv_layer="lumiere")
        brut = np.array(img.pixels[:], dtype=np.float32).reshape(taille, taille, 4)[::-1]
        images[nom] = lisser(brut[..., :3], brut[..., 3] > 0.5, taille / 2048 * {"murs": 8.0, "plafond": 12.0, "sols": 12.0, "equipements": 8.0, "mobilier": 5.0, "agencement": 5.0}[nom])
        # Seconde passe, rapide : la couleur propre des surfaces (textures comprises), dans les mêmes coordonnées
        img_c = bpy.data.images.new("couleur_" + nom, taille, taille, float_buffer=True, alpha=True)
        for emplacement in g.material_slots:
            emplacement.material.node_tree.nodes["cuisson"].image = img_c
        sc.cycles.samples = 4
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=1, use_clear=True, uv_layer="lumiere")
        brut_c = np.array(img_c.pixels[:], dtype=np.float32).reshape(taille, taille, 4)[::-1]
        couleurs[nom] = remplir(brut_c[..., :3], brut_c[..., 3] > 0.5)
        print(f"cuisson {nom} : {len(obs)} objets, {time.time() - t0:.0f} s", flush=True)
    # Même exposition pour toutes les images, réglée sur les murs ; les hautes lumières sont comprimées en douceur
    lum = images["murs"].mean(axis=2)
    k = 1.3 / float(np.median(lum[lum > 1e-4]))
    for nom, px in images.items():
        v = 1 - np.exp(-px * k)
        v = np.where(v <= 0.0031308, v * 12.92, 1.055 * np.power(v, 1 / 2.4) - 0.055)
        Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).save(sortie / f"lm_{nom}.jpg", quality=90)
        c = (1 - np.exp(-px * k)) * couleurs[nom]          # lumière × couleur : l'image finale, déjà éclairée
        c = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 0), 1 / 2.4) - 0.055)
        Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(sortie / f"eclaire_{nom}.jpg", quality=90)
    # Mobilier : ses propres textures utilisent d'autres coordonnées que la lumière ; on passe directement à l'image
    # « déjà éclairée » (couleur × lumière), avec un seul jeu de coordonnées, pour la visite comme pour les visionneuses
    if "cuit_mobilier" in sc.objects:
        g = sc.objects["cuit_mobilier"]
        g.data.materials.clear()
        g.data.materials.append(materiau_eclaire("eclaire_mobilier", sortie / "eclaire_mobilier.jpg"))
        g.data.materials.append(materiau_dessus())   # dessus du rangement, à 2 cm du plafond : sans lumière, donc gris foncé
        g.data.polygons.foreach_set("material_index", [1 if p.normal.z > 0.9 and p.center.z > H / 100 - 0.035 else 0 for p in g.data.polygons])
        for uv in [u.name for u in g.data.uv_layers if u.name != "lumiere"]:
            g.data.uv_layers.remove(g.data.uv_layers[uv])
        g.data.uv_layers["lumiere"].active = g.data.uv_layers["lumiere"].active_render = True
    for g in [o for o in sc.objects if o.name in ("cuit_murs", "cuit_sols", "cuit_equipements", "cuit_plafond", "cuit_agencement")]:
        for uv in [u.name for u in g.data.uv_layers if u.name not in ("albedo", "lumiere")]:   # albedo puis lumiere, rien d'autre
            g.data.uv_layers.remove(g.data.uv_layers[uv])
    # Export : objets cuits, lampes allumées et vitrages
    m = bpy.data.materials.get("verre")
    if m:
        m.node_tree.nodes.clear()
        so = m.node_tree.nodes.new("ShaderNodeOutputMaterial")
        b = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        b.inputs["Base Color"].default_value = lin("#bcd9ea")
        b.inputs["Alpha"].default_value = 0.3
        m.node_tree.links.new(b.outputs[0], so.inputs["Surface"])
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
            except (AttributeError, TypeError):
                pass
    bpy.ops.object.select_all(action="DESELECT")
    for ob in sc.objects:
        if ob.type == "MESH" and (ob.name.startswith("cuit_") or ob.get("cat") == "vitre" or (ob.active_material and ob.active_material.name == "lampe allumée")):
            ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(sortie / "visite.glb"), export_format="GLB", use_selection=True, export_apply=True)
    glb_vers_json(sortie / "visite.glb", sortie / "visite.json")
    # Fichier pour les visionneuses en ligne : surfaces déjà éclairées, sans plafond pour voir l'intérieur d'en haut
    chape = materiau_dessus()
    for nom in ("murs", "sols", "equipements", "agencement"):   # le mobilier est déjà passé à l'image éclairée
        if "cuit_" + nom not in sc.objects:
            continue
        g = sc.objects["cuit_" + nom]
        g.data.materials.clear()
        g.data.materials.append(materiau_eclaire("eclaire_" + nom, sortie / f"eclaire_{nom}.jpg"))
        # Dessus des murs coupés au plafond : ils touchaient le plafond pendant le calcul (donc noirs) ; gris foncé, comme sur un plan
        g.data.materials.append(chape)
        dessus = [1 if p.normal.z > 0.9 and p.center.z > H / 100 - 0.006 else 0 for p in g.data.polygons]
        g.data.polygons.foreach_set("material_index", dessus)
        g.data.uv_layers.remove(g.data.uv_layers["albedo"])      # un seul jeu de coordonnées : lu par toutes les visionneuses
        g.data.uv_layers["lumiere"].active_render = True
    bpy.ops.object.select_all(action="DESELECT")
    for ob in sc.objects:
        if ob.type == "MESH" and (ob.name in ("cuit_murs", "cuit_sols", "cuit_equipements", "cuit_mobilier", "cuit_agencement") or ob.get("cat") in ("vitre", "porte_battante", "poignee")
                                  or (ob.active_material and ob.active_material.name == "lampe allumée")):
            ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(BASE / f"appartement_eclaire{SUF}.glb"), export_format="GLB", use_selection=True,
                              export_apply=True, export_image_format="JPEG")
    print("exposition k =", round(k, 3), flush=True)


def occlusion(tailles, echantillons):
    """Occlusion ambiante cuite : dans des images plaquées sur les murs, les sols, les équipements et les rangements, la part
    de lumière d'ambiance que chaque point reçoit (les coins, les dessous et l'arrière des meubles sont plus sombres).
    Elle ne dépend que des formes : un changement de couleur ne la périme pas. Un jeu d'images par configuration du mobilier
    (modele/occulteurs_<variante>.json : l'encombrement des meubles mobiles relevé dans la page), et un jeu « vide » sans eux.

    Sorties dans sorties/<variante>/occlusion/ : scene.json (géométrie, couleurs, deux jeux de coordonnées) et ao_<jeu>_<groupe>.jpg.
    """
    sc = bpy.context.scene
    sortie = BASE / "occlusion"
    sortie.mkdir(parents=True, exist_ok=True)
    ecrans = json.loads((Path(__file__).parent / f"occulteurs_{VARIANTE}.json").read_text())
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_adaptive_sampling = False
    sc.world.light_settings.distance = 0.9    # portée de l'occlusion : au-delà de 90 cm, un obstacle ne compte plus
    for ob in sc.objects:   # ni les vitrages ni les lampes ne font écran
        if ob.type == "MESH" and (ob.get("cat") == "vitre" or (ob.active_material and ob.active_material.name == "lampe allumée")):
            ob.hide_render = True
    hors = ("decor", "occulteur", "vitre")
    cibles = [ob for ob in sc.objects if ob.type == "MESH" and ob.get("cat") not in hors and len(ob.data.polygons)
              and not (ob.active_material and ob.active_material.name == "lampe allumée")]
    regles = {"lino beige": ("xy", 1.0), "sol gris moucheté": ("xy", 0.5), "faïence fond": ("yz", 0.15), "faïence côté": ("xz", 0.15)}
    cal = next((o["tex"] for o in D["solides"] if isinstance(o.get("tex"), dict)), None)
    if cal:
        regles["sols calepinés"] = ("xy", (cal["lx"] / 100, cal["ly"] / 100))
    for ob in cibles:
        ob.modifiers.clear()
        uv = ob.data.uv_layers.new(name="albedo")
        regle = regles.get(ob.active_material.name)
        if regle:
            (a, b), t = regle
            ia, ib = "xyz".index(a), "xyz".index(b)
            ta, tb = t if isinstance(t, tuple) else (t, t)
            for boucle in ob.data.loops:
                co = ob.data.vertices[boucle.vertex_index].co
                uv.data[boucle.index].uv = (co[ia] / ta, co[ib] / tb)
    groupes = {"murs": [o for o in cibles if o["cat"] == "mur" and o.name != "Plafond"], "plafond": [o for o in cibles if o.name == "Plafond"],
               "sols": [o for o in cibles if o["cat"] in ("sol", "dalle")], "agencement": [o for o in cibles if o.get("cat") == "agencement"]}
    groupes["equipements"] = [o for o in cibles if not any(o in g for g in groupes.values())]
    groupes = {k: v for k, v in groupes.items() if v}
    cuits = {}
    for nom, obs in groupes.items():
        bpy.ops.object.select_all(action="DESELECT")
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
        g = bpy.context.view_layer.objects.active
        g.name = "cuit_" + nom
        g.data.uv_layers["albedo"].active_render = True
        lm = g.data.uv_layers.new(name="lumiere")
        g.data.uv_layers.active = lm
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006)
        bpy.ops.object.mode_set(mode="OBJECT")
        cuits[nom] = g
    lissage = {"murs": 3.0, "plafond": 4.0, "sols": 4.0, "equipements": 2.5, "agencement": 2.5}

    def poser_ecrans(boites):
        for ob in [o for o in sc.objects if o.name.startswith("ecran_")]:
            bpy.data.objects.remove(ob, do_unlink=True)
        bm = bmesh.new()
        for x0, y0, z0, x1, y1, z1 in boites:
            if min(x1 - x0, y1 - y0, z1 - z0) < 0.05:
                continue
            res = bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100), verts=res["verts"])
            bmesh.ops.translate(bm, vec=((x0 + x1) / 200, (y0 + y1) / 200, (z0 + z1) / 200), verts=res["verts"])
        me = bpy.data.meshes.new("ecran_mobilier")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("ecran_mobilier", me)
        ob["cat"] = "occulteur"
        sc.collection.objects.link(ob)

    for jeu in ["vide"] + list(ecrans["jeux"]):
        poser_ecrans(ecrans["fixes"] + ecrans["jeux"].get(jeu, []))
        for nom, g in cuits.items():
            if jeu != "vide" and nom not in JEUX_PAR_CONFIG:
                continue   # loin des meubles mobiles, le jeu « vide » sert pour toutes les configurations
            taille = tailles.get(nom, 1024)
            sc.cycles.samples = echantillons.get(nom, 64)
            img = bpy.data.images.new(f"ao_{jeu}_{nom}", taille, taille, float_buffer=True, alpha=True)
            for emplacement in g.material_slots:
                nt = emplacement.material.node_tree
                noeud = nt.nodes.get("cuisson") or nt.nodes.new("ShaderNodeTexImage")
                noeud.name, noeud.image = "cuisson", img
                for n_ in nt.nodes:
                    n_.select = False
                noeud.select = True
                nt.nodes.active = noeud
            bpy.ops.object.select_all(action="DESELECT")
            g.select_set(True)
            bpy.context.view_layer.objects.active = g
            t0 = time.time()
            bpy.ops.object.bake(type="AO", margin=1, use_clear=True, uv_layer="lumiere")
            brut = np.array(img.pixels[:], dtype=np.float32).reshape(taille, taille, 4)[::-1]
            px = lisser(brut[..., :3], brut[..., 3] > 0.5, taille / 2048 * 2 * lissage[nom])
            Image.fromarray((np.clip(px[..., 0], 0, 1) * 255).astype(np.uint8), "L").save(sortie / f"ao_{jeu}_{nom}.jpg", quality=88)
            bpy.data.images.remove(img)
            print(f"occlusion {jeu} / {nom} : {time.time() - t0:.0f} s", flush=True)
    # Dessus des murs et des rangements qui touchent le plafond : gris foncé uni, comme les murs coupés d'un plan
    chape = materiau_dessus()
    for nom, seuil in (("murs", 0.006), ("agencement", 0.035)):
        if nom in cuits:
            g = cuits[nom]
            g.data.materials.append(chape)
            i = len(g.data.materials) - 1
            for pol in g.data.polygons:
                if pol.normal.z > 0.9 and pol.center.z > H / 100 - seuil:
                    pol.material_index = i
    for g in cuits.values():
        for uv in [u.name for u in g.data.uv_layers if u.name not in ("albedo", "lumiere")]:
            g.data.uv_layers.remove(g.data.uv_layers[uv])
        for emplacement in g.material_slots:   # le nœud de cuisson ne doit pas partir dans l'export
            n_ = emplacement.material.node_tree.nodes.get("cuisson") if emplacement.material.use_nodes else None
            if n_:
                emplacement.material.node_tree.nodes.remove(n_)
    m = bpy.data.materials.get("verre")
    if m:
        m.node_tree.nodes.clear()
        so = m.node_tree.nodes.new("ShaderNodeOutputMaterial")
        b = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        b.inputs["Base Color"].default_value = lin("#bcd9ea")
        b.inputs["Alpha"].default_value = 0.3
        m.node_tree.links.new(b.outputs[0], so.inputs["Surface"])
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
            except (AttributeError, TypeError):
                pass
    bpy.ops.object.select_all(action="DESELECT")
    for ob in sc.objects:
        if ob.type == "MESH" and (ob.name.startswith("cuit_") or ob.get("cat") == "vitre"):
            ob.hide_render = False
            ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(sortie / "scene.glb"), export_format="GLB", use_selection=True, export_apply=True, export_image_format="JPEG")
    glb_vers_json(sortie / "scene.glb", sortie / "scene.json")
    (sortie / "scene.glb").unlink()
    (sortie / "jeux.json").write_text(json.dumps({"jeux": ["vide"] + list(ecrans["jeux"]), "par_jeu": sorted(JEUX_PAR_CONFIG), "groupes": sorted(cuits)}))


JEUX_PAR_CONFIG = {"murs", "sols"}   # groupes recuits pour chaque configuration ; les autres gardent le jeu « vide »


def main():
    construire()
    if OCCLUSION:
        if ESSAI:
            occlusion(dict(murs=1024, sols=512, plafond=256, equipements=512, agencement=512), dict(murs=16, sols=16, plafond=8, equipements=16, agencement=16))
        else:
            occlusion(dict(murs=2048, sols=1024, plafond=512, equipements=1024, agencement=1024), dict(murs=96, sols=128, plafond=48, equipements=96, agencement=96))
        return
    if CUISSON:
        if ESSAI:
            cuire(dict(murs=1024, sols=512, equipements=512, mobilier=1024, agencement=512), dict(murs=48, sols=48, equipements=48, mobilier=48, agencement=48))
        else:
            cuire(dict(murs=2048, sols=1024, equipements=1024, mobilier=2048, agencement=1024), dict(murs=128, sols=192, equipements=160, mobilier=128, agencement=160))
        return
    ranger_decor()
    if EXPORT_SEUL:
        preparer_ouverture()
        bpy.ops.wm.save_as_mainfile(filepath=str(BASE / f"{NOM_3D}{SUF}.blend"))
        exporter_glb()
        return
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces = 8, 5, 4
    sc.cycles.sample_clamp_indirect = 8
    sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = True, 0.03
    sc.render.image_settings.file_format = "PNG"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    SORTIES.mkdir(parents=True, exist_ok=True)
    if ZONE:
        VUES.clear()
        VUES.update({nom: tuple(map(tuple, v)) for nom, v in D["zone"]["vues"].items()})
    for nom in CHOIX or (list(VUES) if ZONE else ["kitchenette", "fenetre", "salle_de_bain"]):
        sc.camera = camera(nom)
        # Exposition automatique : un petit rendu d'essai, puis on vise une image ni brûlée ni bouchée
        sc.view_settings.exposure = 0
        for _ in range(2):
            rendre(nom, 150, 200, 24, SORTIES / "_essai.png")
            moy = np.asarray(Image.open(SORTIES / "_essai.png").convert("L"), dtype=float).mean() / 255
            sc.view_settings.exposure += max(-3, min(3, math.log2(0.52 / max(moy, 0.02)) * 0.85))
        t = time.time()
        rendre(nom, *((540, 720, 48) if ESSAI else (720, 960, 110)), SORTIES / f"{nom}{SUF}{'_' + PORTES if PORTES else ''}{'_ouvertes' if PORTES_OUVERTES else ''}{'_option_' + CHAUFFAGE if CHAUFFAGE else ''}.png")
        print(f"{nom} : exposition {sc.view_settings.exposure:+.2f}, rendu en {time.time() - t:.0f} s", flush=True)
    (SORTIES / "_essai.png").unlink(missing_ok=True)
    if PORTES_OUVERTES or PORTES or CHAUFFAGE:
        return
    preparer_ouverture()
    bpy.ops.wm.save_as_mainfile(filepath=str(BASE / f"{NOM_3D}{SUF}.blend"))
    exporter_glb()


if __name__ == "__main__":
    main()
