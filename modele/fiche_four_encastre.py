#!/usr/bin/env python3
"""Fiche cotée de l'encastrement du mini-four dans la cloison (kitchenette, version « au-dessus de la table »).

Trois vues : le mur vu de la pièce, la coupe en plan à hauteur du four, la coupe de côté par le milieu du four.
Couleur de chaque cote = son origine. Appelé par zone_kitchenette.py ; écrit sorties/v2/zones/kitchenette/fiches/four_encastre.png.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from fiches import DED, EST, GRIS, MES, TRAIT, cadre, cote, fr

PROD, PROJ = "#2b5c8a", "#6b4c9a"     # fiche produit, choix du projet
MUR, FOURC, CAIS, TABLE, VIDE = "#dcd8d0", "#c9cdd1", "#f3efe6", "#c9d3c0", "#ffffff"


def r(ax, x0, y0, x1, y1, fc, ec=TRAIT, lw=0.8, hatch=None, z=2, ls="-"):
    ax.add_patch(Rectangle((min(x0, x1), min(y0, y1)), abs(x1 - x0), abs(y1 - y0), fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=z, ls=ls))


def t(ax, x, y, s, c=GRIS, fs=7.5, **k):
    ax.text(x, y, s, fontsize=fs, color=c, ha="center", va="center", zorder=8, **k)


def dessiner(chemin, K):
    """K : les cotes, calculées par zone_kitchenette.py (mêmes valeurs que la maquette 3D)."""
    f = K["four"]; z = K["z"]; ep = K["ep"]; cl = K["ep_cl"]
    y_niche, y0, y1, y_porte = K["y_niche"], K["pl_y0"], K["pl_y1"], K["y_porte"]
    x_mur, pl_x1 = K["x_mur"], K["pl_x1"]
    zn1 = z + K["niche_h"]
    fx0 = x_mur + 0.5; fx1 = fx0 + f["p"]; cx1 = fx1 + K["arriere"]       # four, fond du caisson
    yc = (y0 + y1) / 2; fy0, fy1 = yc - f["l"] / 2, yc + f["l"] / 2
    fz0 = z + ep; fz1 = fz0 + f["h"]
    tab = K["table"]

    fig = plt.figure(figsize=(20, 11.5), dpi=120)
    fig.suptitle("Mini-four Moulinex OX484100 encastré dans la cloison du placard : version « au-dessus de la table »",
                 x=0.01, ha="left", fontsize=13, color=TRAIT)
    fig.text(0.40, 0.955, "NON CONFORME : l'OX484100 est un four posable, pas encastrable. Fiche gardée pour mémoire, à refaire avec un four encastrable.",
             fontsize=11.5, color="#c0392b", weight="bold")

    # ---------------- 1. le mur vu de la pièce ; abscisse : distance depuis le bord de la niche (0) vers la porte
    ax = fig.add_axes([0.01, 0.06, 0.36, 0.86])
    d = lambda y: y_niche - y
    cadre(ax, "1. Le mur vu de la pièce (kitchenette à gauche, porte de la pièce à droite)", (-30, 120), (-12, 268))
    ax.plot([-30, 120], [0, 0], color=TRAIT, lw=1.2); ax.plot([-30, 120], [260, 260], color=TRAIT, lw=1.2)
    r(ax, -30, 0, 0, 260, "#f6f4ef", ec=GRIS, lw=0.5); t(ax, -15, 60, "niche\nkitchenette", fs=7)
    r(ax, -30, 86.6, 0, 89.5, "#e4e2dc", ec=GRIS, lw=0.5)
    r(ax, d(y_porte), 0, d(y_porte) + 30, 215, "#efe2c8", ec=GRIS, lw=0.5); t(ax, d(y_porte) + 15, 110, "porte\nde la\npièce", fs=7)
    r(ax, 0, 0, d(y_porte), 260, MUR, lw=0.6)
    # découpe, encadrement, caisson vu par la découpe, four
    r(ax, d(y1) - 3, z - 3, d(y0) + 3, zn1 + 3, "#f7f5f0", lw=0.6, z=3)
    r(ax, d(y1), z, d(y0), zn1, CAIS, lw=0.8, z=4)
    r(ax, d(fy1), fz0, d(fy0), fz1, FOURC, lw=0.9, z=5)
    r(ax, d(fy1) + 4, fz0 + 6, d(fy0) - 14, fz1 - 6, "#3a3f44", lw=0, z=6)
    t(ax, d(yc), fz1 - 3.5, "OX484100", c=TRAIT, fs=7)
    # table rabattable fermée
    r(ax, d(tab["y1"]), tab["z0"], d(tab["y0"]), tab["z1"], TABLE, lw=0.7, z=4); t(ax, d((tab["y0"] + tab["y1"]) / 2), (tab["z0"] + tab["z1"]) / 2, "table rabattable\n(fermée)", c=TRAIT, fs=7)
    cote(ax, (0, -6), (d(y_porte), -6), f"{fr(d(y_porte))} mur jusqu'à la porte", coul=EST, fs=7.5)
    cote(ax, (0, 250), (d(y1), 250), fr(d(y1)), coul=EST, fs=7.5)
    cote(ax, (d(y1), 250), (d(y0), 250), f"{fr(y1 - y0)} découpe = profondeur du placard", coul=DED, fs=7.5)
    cote(ax, (d(y0), 250), (d(y_porte), 250), fr(y0 - y_porte), coul=EST, fs=7.5)
    cote(ax, (d(fy1), fz1 + 8), (d(fy0), fz1 + 8), fr(f["l"]), coul=PROD, fs=7.5)
    cote(ax, (d(y1), fz0 + 18), (d(fy1), fz0 + 18), fr(fy0 - y0), coul=DED, fs=7)
    cote(ax, (d(fy0), fz0 + 18), (d(y0), fz0 + 18), fr(fy0 - y0), coul=DED, fs=7)
    cote(ax, (d(y0) + 12, 0), (d(y0) + 12, z), f"{fr(z)} dessous de la découpe", coul=PROJ, fs=7.5)
    cote(ax, (d(y0) + 12, z), (d(y0) + 12, zn1), fr(K["niche_h"]), coul=DED, fs=7.5)
    cote(ax, (d(y0) + 22, 0), (d(y0) + 22, fz0), f"{fr(fz0)} sole du four", coul=DED, fs=7)
    cote(ax, (d(fy1) - 5, fz0), (d(fy1) - 5, fz1), fr(f["h"]), coul=PROD, fs=7)
    cote(ax, (d(fy1) - 5, fz1), (d(fy1) - 5, zn1 - ep), fr(K["dessus"]), coul=EST, fs=7)
    cote(ax, (-22, 0), (-22, 89.5), "89,5 plan", coul=MES, fs=7)
    cote(ax, (d(tab["y1"]) - 4, tab["z0"]), (d(tab["y1"]) - 4, tab["z1"]), fr(tab["z1"] - tab["z0"]), coul=PROJ, fs=7)

    # ---------------- 2. coupe en plan à mi-hauteur du four (vue de dessus ; en haut le mur du fond de la kitchenette)
    ax = fig.add_axes([0.385, 0.40, 0.33, 0.52])
    cadre(ax, f"2. Coupe en plan à {fr(round((fz0 + fz1) / 2))} cm du sol", (330, 452), (74, 178))
    # repère : x vers la droite (pièce à gauche, placard à droite), y vers le haut
    r(ax, x_mur, y_porte, x_mur + cl, y0, MUR, hatch="////", lw=0.6)
    r(ax, x_mur, y1, x_mur + cl, y1 + 7, MUR, hatch="////", lw=0.6)
    r(ax, x_mur, y1, 442, y1 + 7, MUR, hatch="////", lw=0.6)
    r(ax, 435, 89, 442, y1, MUR, hatch="////", lw=0.6)
    r(ax, 382, 89, 384, 96, MUR, hatch="////", lw=0.6); r(ax, 433, 89, 435, 96, MUR, hatch="////", lw=0.6)
    r(ax, 384, 90.5, 433, 94.5, "#efe6d2", lw=0.6); t(ax, 408.5, 85, "portes du placard (côté entrée, supposé)", fs=7)
    r(ax, x_mur + cl, y0, pl_x1, y1, VIDE, lw=0.4, ls=":")
    r(ax, x_mur, y0, cx1 + ep, y1, CAIS, lw=0.6, z=3)
    r(ax, fx0, fy0, fx1, fy1, FOURC, lw=0.9, z=4); t(ax, (fx0 + fx1) / 2, yc, "four\n56,4 × 40,4", c=TRAIT, fs=7.5)
    r(ax, cx1, y0, cx1 + ep, y1, "#e6e0d3", lw=0.6, z=4)
    t(ax, (cx1 + ep + pl_x1) / 2, yc, "reste\n" + fr(round(pl_x1 - cx1 - ep, 1)), c=EST, fs=7)
    r(ax, tab["x0"], tab["y0"], x_mur, tab["y1"], "none", ec=GRIS, lw=0.7, ls="--"); t(ax, 352, (tab["y0"] + tab["y1"]) / 2, "table fermée,\nplus bas\n(en pointillé)", fs=6.5)
    t(ax, 345, 168, "pièce", fs=8); t(ax, 408, 176.5, "kitchenette (niche)", fs=8); t(ax, 446, 92, "placard", fs=8, rotation=90)
    cote(ax, (x_mur, 100), (x_mur + cl, 100), fr(cl), dec=0, coul=EST, fs=7)
    cote(ax, (fx0, fy0 - 2), (fx1, fy0 - 2), fr(f["p"]), coul=PROD, fs=7)
    cote(ax, (fx1, fy0 - 2), (cx1, fy0 - 2), fr(K["arriere"]), coul=EST, fs=7)
    cote(ax, (x_mur + cl, y1 + 11), (pl_x1, y1 + 11), f"{fr(pl_x1 - x_mur - cl)} intérieur du placard", coul=DED, fs=7, dec=0)
    cote(ax, (443, y0), (443, y1), fr(y1 - y0), coul=DED, fs=7)
    cote(ax, (fx0 + 6, y1), (fx0 + 6, fy1), fr(y1 - fy1), coul=DED, fs=6.5)
    cote(ax, (fx0 + 6, fy0), (fx0 + 6, y0), fr(fy0 - y0), coul=DED, fs=6.5)

    # ---------------- 3. coupe de côté par le milieu du four (pièce à gauche, placard à droite)
    ax = fig.add_axes([0.73, 0.06, 0.26, 0.86])
    cadre(ax, "3. Coupe de côté par le milieu du four", (318, 450), (-12, 268))
    ax.plot([318, 450], [0, 0], color=TRAIT, lw=1.2); ax.plot([318, 450], [260, 260], color=TRAIT, lw=1.2)
    r(ax, x_mur, 0, x_mur + cl, z, MUR, hatch="////", lw=0.6); r(ax, x_mur, zn1, x_mur + cl, 260, MUR, hatch="////", lw=0.6)
    r(ax, 435, 0, 442, 260, MUR, hatch="////", lw=0.6)
    r(ax, x_mur, z, cx1 + ep, z + ep, CAIS, lw=0.6, z=3); r(ax, x_mur, zn1 - ep, cx1 + ep, zn1, CAIS, lw=0.6, z=3)
    r(ax, cx1, z, cx1 + ep, zn1, "#e6e0d3", lw=0.6, z=3)
    r(ax, fx0, fz0, fx1, fz1, FOURC, lw=0.9, z=4); t(ax, (fx0 + fx1) / 2, (fz0 + fz1) / 2, "four", c=TRAIT, fs=8)
    r(ax, fx0 - 30 * 0.98, fz0, fx0, fz0 + 1.5, "none", ec=GRIS, lw=0.6, ls="--", z=4); t(ax, fx0 - 15, fz0 - 4, "porte ouverte ≈ 30", c=EST, fs=6.5)
    r(ax, tab["x0"], tab["z0"], x_mur, tab["z1"], TABLE, lw=0.6); t(ax, 368, 115, "table", fs=6.5)
    ax.plot([tab["x0"] - 44, tab["x0"]], [tab["z0"] + 1, tab["z0"] + 1], color=GRIS, lw=1, ls="--"); t(ax, tab["x0"] - 22, tab["z0"] - 5, "table ouverte", fs=6.5)
    t(ax, 340, 240, "pièce", fs=8); t(ax, 410, 240, "placard", fs=8)
    for zz, txt in ((z, "étagère du placard perdue"),):
        t(ax, 410, zn1 + 8, "au-dessus : placard libre", fs=6.5); t(ax, 410, z - 8, "en dessous : placard libre", fs=6.5)
    cote(ax, (fx0, fz1 + 4), (fx1, fz1 + 4), fr(f["p"]), coul=PROD, fs=7)
    cote(ax, (fx1, fz1 + 4), (cx1, fz1 + 4), fr(K["arriere"]), coul=EST, fs=7)
    cote(ax, (cx1 + ep + 2, z), (cx1 + ep + 2, zn1), fr(K["niche_h"]), coul=DED, fs=7)
    cote(ax, (fx0 + 6, fz1), (fx0 + 6, zn1 - ep), fr(K["dessus"]), coul=EST, fs=6.5)
    cote(ax, (326, 0), (326, fz0), f"{fr(fz0)} sole", coul=DED, fs=7)
    cote(ax, (x_mur + 2, -6), (cx1 + ep, -6), f"{fr(round(cx1 + ep - x_mur, 1))} caisson", coul=DED, fs=7)

    fig.text(0.385, 0.35, "\n".join([
        "À vérifier sur place avant de découper :",
        f"• La découpe prend toute la profondeur du placard ({fr(y1 - y0)}, déduite,",
        f"  jamais mesurée) : il reste {fr(round(fy0 - y0, 2))} cm d'air de chaque côté du four.",
        f"• Le caisson entre de {fr(round(cx1 + ep - x_mur - cl, 1))} cm dans le placard (sur {fr(pl_x1 - x_mur - cl)}) :",
        f"  une bande de {fr(K['niche_h'])} cm de haut y est perdue.",
        "• Air : 11 au-dessus et 12 derrière d'après une ancienne notice",
        "  de la gamme ; la notice du OX484100 reste à lire.",
        f"• Sole du four à {fr(fz0)} cm : plats sortis à hauteur d'épaules ;",
        "  rien ne dépasse du mur, donc rien pour se cogner.",
        "• Cloison non porteuse (dit par toi) : son épaisseur (7, supposée)",
        "  et sa nature (creuse ou pleine) décident du linteau au-dessus",
        "  de la découpe et du passage de la prise du four.",
    ]), fontsize=9.5, color=TRAIT, va="top", linespacing=1.6)
    for i, (c, s) in enumerate(((MES, "mesuré"), (DED, "déduit par calcul"), (EST, "estimé ou non mesuré"), (PROD, "fiche du produit"), (PROJ, "choix du projet"))):
        fig.text(0.01 + i * 0.11, 0.012, "■ " + s, color=c, fontsize=10)
    fig.text(0.58, 0.012, "Cotes en cm.", color=GRIS, fontsize=10)
    chemin.parent.mkdir(exist_ok=True)
    fig.savefig(chemin, facecolor="white")
    plt.close(fig)
