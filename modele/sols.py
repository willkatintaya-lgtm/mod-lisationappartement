#!/usr/bin/env python3
"""Sols finis d'après le calepinage du propriétaire (sols/source/calepinage_studio.json) : parquet Barlinek XL dans la pièce principale
et l'entrée, carrelage Tiber 60,4 dans la salle de bain.

Chaque lame et chaque carreau du calepinage est dessiné à sa place, avec ses coupes, dans une seule image qui couvre l'appartement :
sorties/[VARIANTE/]sols/sols.jpg (4 px par cm). La page et Blender la plaquent sur les sols d'après les coordonnées réelles.
Le bois et la pierre sont dessinés par le programme (teinte par lame, fil, nœuds, veinage) : c'est une évocation, pas une photo du produit.
Repère du calepinage : mm, origine à l'angle de la pièce principale côté fenêtre et mur de la kitchenette, Y vers le mur du radiateur ;
donc x = X / 10 et y = largeur − Y / 10 dans le repère de l'appartement.

Usage : python3 modele/sols.py [--variante v2]   (appelé par generer.py quand la variante déclare « sols »)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RACINE = Path(__file__).parent.parent
SOURCE = RACINE / "sols" / "source" / "calepinage_studio.json"
PX = 4   # pixels par cm


def bois(rng, l, h, teinte):
    """Une lame de chêne vue de dessus : teinte de fond, fil dans la longueur, quelques nœuds."""
    base = np.array(teinte, dtype=np.float32)
    fil = rng.normal(0, 1, (h, max(2, l // 40))).astype(np.float32)                      # variations lentes dans la longueur
    fil = np.asarray(Image.fromarray(fil).resize((l, h), Image.BICUBIC))
    fin = rng.normal(0, 1, (h, max(2, l // 6))).astype(np.float32)
    fin = np.asarray(Image.fromarray(fin).resize((l, h), Image.BILINEAR))
    veine = np.sin(np.linspace(0, rng.uniform(5, 11), h)[:, None] * 3.1 + fil * 1.6)       # cernes : bandes dans la largeur, ondulées par le fil
    v = fil * 7 + fin * 3.5 + veine * 5
    img = np.clip(base[None, None, :] + v[:, :, None] * np.array([1.0, 0.86, 0.62]), 0, 255)
    im = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(int(rng.integers(0, 4) == 0)):                                             # un nœud sur une lame sur quatre (qualité « campagne »)
        cx, cy, r = rng.integers(8, max(9, l - 8)), rng.integers(6, max(7, h - 6)), rng.uniform(3, 8)
        for k in range(4, 0, -1):
            d.ellipse([cx - r * k / 2.2, cy - r * k / 3.4, cx + r * k / 2.2, cy + r * k / 3.4], fill=(84, 58, 32, 14 + 12 * (4 - k)))
    return im


def pierre(rng, l, h):
    """Un carreau de travertin : fond beige nuageux, quelques veines fines dans un même sens, petits pores."""
    base = np.array([216, 205, 186], dtype=np.float32)
    nuage = lambda pas: np.asarray(Image.fromarray(rng.normal(0, 1, (max(2, h // pas), max(2, l // pas))).astype(np.float32)).resize((l, h), Image.BICUBIC))
    v = nuage(60) * 5 + nuage(22) * 3 + nuage(7) * 1.6
    img = np.clip(base[None, None, :] + v[:, :, None] * np.array([1.0, 0.96, 0.88]), 0, 255)
    im = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(int(rng.integers(2, 5))):                                               # veines : traits fins, à peine ondulés
        y0 = rng.uniform(0, h); pts = [(x, y0 + 6 * np.sin(x / 70 + rng.uniform(0, 6)) + rng.normal(0, 0.6)) for x in range(0, l + 20, 20)]
        d.line(pts, fill=(176, 158, 132, 60), width=1)
    for _ in range(int(rng.integers(10, 22))):                                             # pores du travertin
        cx, cy = rng.integers(0, l), rng.integers(0, h)
        d.ellipse([cx - rng.uniform(1, 4), cy - 0.8, cx + rng.uniform(1, 4), cy + 0.9], fill=(150, 132, 108, 80))
    return im


def dessiner(D, fonds):
    """fonds : [(polygone en cm dans le repère de l'appartement, couleur)] dessinés d'abord (sols laissés tels quels, sous-couche des joints)."""
    cal = json.loads(SOURCE.read_text())
    x1 = max(p[0] for q, _ in fonds for p in q)
    W = max(p[1] for q, _ in fonds for p in q)
    lx, ly = int(round(x1 * PX)), int(round(W * PX))
    im = Image.new("RGB", (lx, ly), (120, 116, 108))
    d = ImageDraw.Draw(im)
    vers = lambda x, y: (x * PX, (W - y) * PX)                    # appartement (cm) → image
    mm = lambda X, Y: (X / 10 * PX, Y / 10 * PX)                  # calepinage (mm) → image : même origine, Y vers le bas
    for poly, couleur in fonds:
        d.polygon([vers(*p) for p in poly], fill=couleur)
    rng = np.random.default_rng(72452296)
    palette = [(198, 160, 112), (190, 150, 102), (204, 168, 122), (182, 142, 96), (196, 156, 106), (208, 174, 130), (186, 148, 104)]

    def poser(piece, motif):
        pts = [mm(*p) for p in piece["polygone"]]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0, x1_, y1 = int(min(xs)), int(min(ys)), int(np.ceil(max(xs))), int(np.ceil(max(ys)))
        if x1_ <= x0 or y1 <= y0:
            return
        masque = Image.new("L", (x1_ - x0, y1 - y0), 0)
        ImageDraw.Draw(masque).polygon([(x - x0, y - y0) for x, y in pts], fill=255)
        im.paste(motif(x1_ - x0, y1 - y0), (x0, y0), masque)
        d.line([*pts, pts[0]], fill=(96, 72, 46) if piece.get("zone") else (168, 160, 148), width=1)   # chanfrein en V, ou joint

    lames = {}   # une teinte par lame d'origine : les morceaux d'une même lame se ressemblent
    for pc in cal["parquet"]["pieces"]:
        teinte = lames.setdefault(pc["lame_source"], palette[int(rng.integers(0, len(palette)))])
        ecart = rng.integers(-6, 7)
        poser(pc, lambda l, h, t=teinte, e=ecart: bois(rng, l, h, [c + e for c in t]))
    for pc in cal["carrelage"]["pieces"]:
        poser(pc, lambda l, h: pierre(rng, l, h))
    return im.filter(ImageFilter.GaussianBlur(0.35)), cal


def generer(D, dossier):
    """Écrit l'image des sols et rend ce que la scène doit savoir : fichier, taille couverte (cm), produits et quantités."""
    teintes = {"lino": (181, 170, 147), "granite": (150, 149, 145)}
    fonds = [(o["poly"], teintes.get(o.get("tex"), (160, 155, 145))) for o in D["solides"] if o["cat"] == "sol"]
    im, cal = dessiner(D, fonds)
    dossier.mkdir(parents=True, exist_ok=True)
    im.save(dossier / "sols.jpg", quality=88)
    # Relief : le fil du bois, les joints des lames et des carreaux, tirés de l'image elle-même (plus sombre = plus creux).
    # La page s'en sert pour accrocher la lumière sur le sol (rendu réaliste) ; demi-taille, en gris.
    from PIL import ImageOps
    relief = ImageOps.autocontrast(im.convert("L").filter(ImageFilter.GaussianBlur(0.8)), cutoff=1).resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
    relief.save(dossier / "sols_relief.jpg", quality=85)
    q = cal["quantites"]
    return {"image": "sols/sols.jpg", "relief": "sols/sols_relief.jpg", "lx": im.size[0] / PX, "ly": im.size[1] / PX,
            "titre": cal["meta"]["titre"], "parquet": cal["produits"]["parquet"], "carrelage": cal["produits"]["carrelage"],
            "quantites": {"parquet_m2": q["parquet"]["surface_posee_m2"], "lames": q["parquet"]["lames_consommees"], "bottes": q["bottes"],
                          "carrelage_m2": q["carrelage"]["surface_posee_m2"], "carreaux": q["carrelage"]["carreaux_consommes"], "cartons": q["cartons"]}}


if __name__ == "__main__":
    variante = sys.argv[sys.argv.index("--variante") + 1] if "--variante" in sys.argv else None
    base = RACINE / "sorties" / variante if variante else RACINE / "sorties"
    f = base / ("scene_base.json" if (base / "scene_base.json").exists() else "scene.json")
    print(generer(json.loads(f.read_text()), base / "sols"))
