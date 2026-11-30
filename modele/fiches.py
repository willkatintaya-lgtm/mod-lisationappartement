#!/usr/bin/env python3
"""Fiches de détail cotées : lavabo, kitchenette, fenêtre.

Chaque fiche reprend TOUTES les mesures relevées pour l'élément (dictée + photos repérées).
Rouge = mesuré, vert = déduit par calcul, ocre = estimé ou non mesuré.
Usage : python3 modele/fiches.py  (appelé aussi par generer.py)
"""
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle

SORTIES = Path(__file__).parent.parent / "sorties" / "fiches"
MES, DED, EST, TRAIT, GRIS = "#a8402c", "#2f6f55", "#9a6a12", "#2b2f33", "#8a9097"


def fr(v):
    return f"{v:g}".replace(".", ",")


def cote(ax, p1, p2, txt, dec=0.0, coul=MES, fs=8.5, cote_txt=1):
    """Ligne de cote entre p1 et p2, décalée de `dec` perpendiculairement, avec ses lignes de rappel."""
    (x1, y1), (x2, y2) = p1, p2
    lg = math.hypot(x2 - x1, y2 - y1)
    nx, ny = -(y2 - y1) / lg, (x2 - x1) / lg
    a, b = (x1 + nx * dec, y1 + ny * dec), (x2 + nx * dec, y2 + ny * dec)
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color=coul, lw=0.8, shrinkA=0, shrinkB=0, mutation_scale=7), zorder=6)
    if dec:
        for (px, py), (qx, qy) in ((p1, a), (p2, b)):
            ax.plot([px, qx], [py, qy], color=coul, lw=0.35, zorder=5)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    if ang > 90 or ang <= -90:
        ang += 180
        cote_txt = -cote_txt
    e = 0.022 * (ax.get_ylim()[1] - ax.get_ylim()[0]) * cote_txt
    ax.text((a[0] + b[0]) / 2 + nx * e, (a[1] + b[1]) / 2 + ny * e, txt, color=coul, fontsize=fs, ha="center", va="center",
            rotation=ang, rotation_mode="anchor", zorder=7,
            bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="none", alpha=0.85))


def cadre(ax, titre, xlim, ylim):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titre, fontsize=11, loc="left", color=TRAIT)


def legende(fig):
    fig.text(0.01, 0.012, "■ mesuré", color=MES, fontsize=9)
    fig.text(0.085, 0.012, "■ déduit par calcul", color=DED, fontsize=9)
    fig.text(0.215, 0.012, "■ estimé ou non mesuré", color=EST, fontsize=9)
    fig.text(0.40, 0.012, "Cotes en cm.", color=GRIS, fontsize=9)


# ---------------------------------------------------------------- lavabo
def fiche_lavabo(p):
    sb = p["salle_de_bain"]
    fig, (ax, az) = plt.subplots(1, 2, figsize=(16, 8.2), gridspec_kw={"width_ratios": [1.25, 1]})

    # --- vue de dessus : x = longueur (0 = cloison de douche), y = profondeur (0 = avant, 55 = mur)
    cadre(ax, "Lavabo, vue de dessus. À gauche la cloison de douche, en haut le mur du miroir.", (-14, 118), (-22, 70))
    lg, pf = 101, sb["meuble_profondeur"]
    ra, rb = sb["vasque_longueur"] / 2, sb["vasque_largeur"] / 2
    cx, cy = sb["vasque_marge_muret"] + ra, pf / 2
    ax.add_patch(Rectangle((0, 0), lg, pf, fc="#f6f5f1", ec=TRAIT, lw=1.2))
    ax.add_patch(Ellipse((cx, cy), 2 * ra, 2 * rb, fc="#ffffff", ec=TRAIT, lw=1.2))
    ax.add_patch(Ellipse((cx, cy), 2 * (ra - 3.5), 2 * (rb - 3.5), fc="#eef0f0", ec=GRIS, lw=0.6))
    ax.add_patch(Ellipse((cx, cy), sb["bonde_diametre"], sb["bonde_diametre"], fc="#c9ced2", ec=TRAIT, lw=0.8, zorder=4))
    ax.add_patch(Ellipse((cx, cy), 3.8, 3.8, fc="#4a4f54", ec="none", zorder=4))
    ax.add_patch(Rectangle((cx - 2.5, cy + rb - 4), 5, 6, fc="#b8bec4", ec=TRAIT, lw=0.6, zorder=4))
    ax.text(cx, cy + rb + 4.6, "robinet", fontsize=7, ha="center", color=GRIS)
    # repères 1 à 25 (photo « chiffres ») : 12 et 24 aux deux bouts du grand axe, 5 et 19 sur le petit axe
    profil = {1: 26.5, 2: 25.7, 3: 25, 4: 24, 5: 24.3, 6: 25.3, 7: 26, 8: 27, 9: 28, 10: 29, 12: 28.7, 13: 28.3}
    for i in range(1, 26):
        th = math.radians(180 + 15 * i if i <= 24 else 187.5)
        px, py = cx + (ra - 1.75) * math.cos(th), cy + (rb - 1.75) * math.sin(th)
        ax.text(px, py, str(i), fontsize=6.3, ha="center", va="center", color=TRAIT, zorder=8,
                bbox=dict(boxstyle="circle,pad=0.12", fc="#fff7d6", ec=GRIS, lw=0.4))
        if i in profil:
            bx, by = cx + 3.15 * math.cos(th), cy + 3.15 * math.sin(th)
            ix, iy = cx + (ra - 3.6) * math.cos(th), cy + (rb - 3.6) * math.sin(th)
            ax.plot([ix, bx], [iy, by], color=MES, lw=0.5, zorder=3)
            ang = math.degrees(math.atan2(iy - by, ix - bx))
            ang = ang + 180 if ang > 90 or ang <= -90 else ang
            ax.text(bx + (ix - bx) * 0.62, by + (iy - by) * 0.62, fr(profil[i]), fontsize=6.6, color=MES, ha="center", va="center",
                    rotation=ang, rotation_mode="anchor", zorder=7, bbox=dict(boxstyle="round,pad=0.05", fc="#eef0f0", ec="none", alpha=0.9))
    # cordes A-B … G-H (photo « lettres ») : largeur bord à bord à quatre positions
    for dx, (derriere, devant), val in ((-19.4, "GH", 31), (-10, "EF", 41), (10, "CD", 41.9), (19.4, "AB", 32.5)):
        demi = rb * math.sqrt(1 - (dx / ra) ** 2)
        ax.plot([cx + dx, cx + dx], [cy, cy + demi], color=MES, lw=0.7, ls=(0, (4, 2)), zorder=3)
        ax.text(cx + dx, cy + demi + 1.6, derriere, fontsize=7.5, ha="center", color=TRAIT, weight="bold", zorder=8)
        ax.text(cx + dx, cy - demi - 1.6, devant, fontsize=7.5, ha="center", va="top", color=TRAIT, weight="bold", zorder=8)
        ax.text(cx + dx + 1.3, cy + demi * 0.55, fr(val), fontsize=7, color=MES, rotation=90, va="center", zorder=7,
                bbox=dict(boxstyle="round,pad=0.05", fc="#eef0f0", ec="none", alpha=0.9))
    cote(ax, (0, 0), (cx - ra, 0), "13", -5)
    cote(ax, (cx - ra, 0), (cx + ra, 0), "56  (repères 12 → 24)", -5)
    cote(ax, (cx + ra, 0), (lg, 0), "32", -5)
    cote(ax, (0, 0), (lg, 0), "99 à l'avant", -12)
    cote(ax, (0, pf), (lg, pf), "101 au mur, jusqu'à la grande étagère", 5.5)
    cote(ax, (lg, 0), (lg, pf), "55 environ", -6)
    cote(ax, (cx + ra + 5, cy - rb), (cx + ra + 5, cy + rb), "44,4  (5 → 19)", 0)
    ax.annotate("bonde Ø 6,3\ntrou Ø 3,8", (cx + 2.2, cy + 1.5), (lg - 23, pf - 9), fontsize=7.5, color=MES,
                arrowprops=dict(arrowstyle="-", color=MES, lw=0.5), zorder=9)
    ax.text(-13, -20.5, "Chiffres 1 à 13 : distance du repère au bord de la bonde, en suivant le creux de la cuve.\n"
            "Lettres : largeur de la vasque, bord à bord. Repère 11 non mesuré. Position angulaire des repères approximative.",
            fontsize=7.6, color=GRIS, va="bottom")

    # --- coupe : x = longueur, z = hauteur
    cadre(az, "Lavabo, vu de face, en coupe", (-26, 122), (-12, 98))
    z0, z1, zf, hs = sb["meuble_dessous"], sb["meuble_dessus"], sb["evacuation_base"], sb["evacuation_hauteur"]
    az.plot([-22, 118], [0, 0], color=TRAIT, lw=1.4)
    az.text(118, -3.5, "sol", fontsize=7.5, color=GRIS, ha="right")
    az.add_patch(Rectangle((0, z0), lg, z1 - z0, fc="#f6f5f1", ec=TRAIT, lw=1.2))
    cuve = [(cx - (ra - 3.5) * math.cos(t), z1 - (z1 - zf) * math.sin(t)) for t in (math.pi * i / 40 for i in range(41))]
    az.add_patch(Polygon(cuve, closed=True, fc="#e3e7ea", ec=TRAIT, lw=0.9, ls="--"))
    az.add_patch(Rectangle((cx - 4, zf - hs), 8, hs, fc="#b3b8bd", ec=TRAIT, lw=0.8))
    az.add_patch(Rectangle((cx - ra, z1), 2 * ra, 1, fc="#ffffff", ec=TRAIT, lw=0.8))
    cote(az, (0, 0), (0, z0), "56", 8)
    cote(az, (0, 0), (0, z1), "79,5", 18)
    cote(az, (lg, z0), (lg, z1), "23", -7)
    cote(az, (cx + 15, 0), (cx + 15, zf), "64,3", 0)
    cote(az, (cx + 7, zf - hs), (cx + 7, zf), "20", 0)
    cote(az, (cx - 12, zf), (cx - 12, z1), f"{fr(z1 - zf)}", 0, DED)
    cote(az, (0, z1), (lg, z1), "101 / 99", 9)
    az.text(-24, -10.5, f"Profondeur de cuve {fr(z1 - zf)} : déduite de 79,5 − 64,3. Elle recoupe les distances 1 à 13\n"
            "(24 à 29 cm le long de la cuve pour 19 à 25 cm à plat).", fontsize=7.6, color=GRIS, va="bottom")
    legende(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(SORTIES / "lavabo.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- kitchenette
def fiche_kitchenette(p):
    k, g = p["kitchenette"], p["general"]
    fig, (ax, ap) = plt.subplots(1, 2, figsize=(16, 9.4), gridspec_kw={"width_ratios": [1, 1.05]})
    lg, H = k["niche_largeur"], g["hauteur_plafond"]
    zp, ep = k["plan_hauteur"], k["plan_epaisseur"]
    zs, zf = zp - ep, zp + k["faience_hauteur"]
    ze = zf + k["etagere_vide"]
    zh = ze + k["etagere_hauteur"]
    ev0, ev1 = k["evier_dist_mur"], k["evier_dist_mur"] + k["evier_longueur"]           # évier à gauche
    pq1 = lg - k["plaque_dist_cloison"]
    pq0 = pq1 - k["plaque_largeur"]                                                     # plaque à droite
    zb = k["evier_fond"]

    # --- élévation : x = largeur de la niche (0 = mur extérieur, à gauche), z = hauteur
    cadre(ax, "Kitchenette, vue de face. Évier à gauche, plaque à droite.", (-42, lg + 42), (-22, H + 14))
    ax.plot([-30, lg + 30], [0, 0], color=TRAIT, lw=1.4)
    ax.plot([-30, lg + 30], [H, H], color=TRAIT, lw=1.4)
    ax.text(lg + 30, H + 2.5, "plafond", fontsize=7.5, color=GRIS, ha="right")
    ax.add_patch(Rectangle((0, 0), lg, H, fc="none", ec=TRAIT, lw=1.2))
    ax.add_patch(Rectangle((0, 0), lg / 2, zs, fc="#f4f3ef", ec=TRAIT, lw=0.8))
    ax.add_patch(Rectangle((lg / 2, 0), lg / 2, zs, fc="#f4f3ef", ec=TRAIT, lw=0.8))
    ax.text(lg / 4, 30, "meuble\nsous évier", fontsize=7.5, ha="center", color=GRIS)
    ax.text(3 * lg / 4, 30, "réfrigérateur", fontsize=7.5, ha="center", color=GRIS)
    ax.add_patch(Rectangle((0, zs), lg, ep, fc="#d9d6cf", ec=TRAIT, lw=0.8))
    ax.add_patch(Rectangle((0, zp), lg, zf - zp, fc="#fbfbfa", ec=GRIS, lw=0.6, hatch="++", alpha=0.6))
    ax.add_patch(Rectangle((0, ze), lg, zh - ze, fc="#f4f3ef", ec=TRAIT, lw=0.8))
    ax.plot([lg / 2, lg / 2], [ze, zh], color=TRAIT, lw=0.6)
    ax.add_patch(Rectangle((0, zh), lg, H - zh, fc="#f0b869", ec=TRAIT, lw=0.8))
    ax.add_patch(Ellipse((lg / 2, zh + 22), 14, 14, fc="#f4f3ef", ec=TRAIT, lw=0.6))
    ax.add_patch(Rectangle((ev0, zb), ev1 - ev0, zp - zb, fc="#dfe4e8", ec=TRAIT, lw=0.9, ls="--"))
    ax.add_patch(Rectangle(((ev0 + ev1) / 2 - 4, zb - k["evier_siphon"]), 8, k["evier_siphon"], fc="#b3b8bd", ec=TRAIT, lw=0.8))
    ax.add_patch(Rectangle((pq0, zp), pq1 - pq0, 1.4, fc="#33343a", ec=TRAIT, lw=0.6))
    cote(ax, (0, 0), (lg, 0), "118,5  (à l'avant comme au fond)", -9)
    cote(ax, (0, 0), (0, zp), "89,5", 9)
    cote(ax, (0, zp), (0, zf), "60,5", 9)
    cote(ax, (0, ze), (0, zh), "60,5", 9)
    cote(ax, (0, zh), (0, H), f"{fr(H - zh)}  (dicté : 56)", 9, DED)
    cote(ax, (lg, zs), (lg, zp), "2,9", -8)
    cote(ax, (lg, zf), (lg, ze), "1", -8)
    cote(ax, (lg, 0), (lg, H), "260", -22)
    cote(ax, (0, zh), (lg, zh), "120,3  (meuble haut, au-dessus de la faïence)", 5)
    cote(ax, (ev0, zp), (ev1, zp), "47", 6)
    cote(ax, (pq0, zp), (pq1, zp), "28,8", 6)
    cote(ax, (0, zp), (ev0, zp), fr(ev0), 6, EST)
    cote(ax, (pq1, zp), (lg, zp), fr(lg - pq1), 6, EST)
    cote(ax, (ev1 + 5, 0), (ev1 + 5, zb), "76", 0)
    cote(ax, ((ev0 + ev1) / 2 + 9, zb - k["evier_siphon"]), ((ev0 + ev1) / 2 + 9, zb), "23", 0)
    cote(ax, (ev0 + 6, zb), (ev0 + 6, zp), fr(zp - zb), 0, DED)
    ax.text(-40, -20, "76 : du sol à la base sous le meuble, lue comme le fond de la cuve. 23 : hauteur du gros module d'évacuation.\n"
            "Profondeur de cuve 13,5 : déduite de 89,5 − 76. Position de l'évier et de la plaque le long du plan : non mesurée.",
            fontsize=7.6, color=GRIS, va="bottom")

    # --- vue de dessus : x = largeur, y = profondeur (0 = avant de la niche, 60 = mur du fond)
    pn, pf = k["niche_profondeur"], k["plan_profondeur"]
    cadre(ap, "Kitchenette, vue de dessus. En haut le mur du fond.", (-30, lg + 34), (-34, pn + 24))
    ap.add_patch(Rectangle((0, pn - pf), lg, pf, fc="#f1f0ec", ec=TRAIT, lw=1.2))
    ap.plot([0, 0, lg, lg], [pn - k["faience_retour_gauche"], pn, pn, pn - k["faience_retour_droit"]], color=TRAIT, lw=2.4)
    yc = pn - pf / 2
    ap.add_patch(Rectangle((ev0, yc - k["evier_largeur"] / 2), ev1 - ev0, k["evier_largeur"], fc="#dfe4e8", ec=TRAIT, lw=0.9))
    ap.add_patch(Ellipse(((ev0 + ev1) / 2, yc), 9, 9, fc="#aab0b5", ec=TRAIT, lw=0.5))
    ap.add_patch(Rectangle((pq0, yc - k["plaque_profondeur"] / 2), pq1 - pq0, k["plaque_profondeur"], fc="#3a3b40", ec=TRAIT, lw=0.9))
    for dy in (-12.5, 12.5):
        ap.add_patch(Ellipse(((pq0 + pq1) / 2, yc + dy), 17, 17, fc="#5a5b60", ec="#22232a", lw=0.5))
    ap.text((ev0 + ev1) / 2, yc + 14, "évier", fontsize=7.5, ha="center", color=TRAIT)
    cote(ap, (0, pn), (lg, pn), "118,5", 6)
    cote(ap, (lg, 0), (lg, pn), "60  (niche)", -18)
    cote(ap, (lg, pn - pf), (lg, pn), "59  (plan)", -8)
    cote(ap, (0, pn - k["faience_retour_gauche"]), (0, pn), "59,5  (faïence)", 8)
    cote(ap, (lg + 26, pn - k["faience_retour_droit"]), (lg + 26, pn), "61  (faïence)", 0)
    cote(ap, (ev0, yc - k["evier_largeur"] / 2), (ev1, yc - k["evier_largeur"] / 2), "47", -5)
    cote(ap, (ev1, yc - k["evier_largeur"] / 2), (ev1, yc + k["evier_largeur"] / 2), "43,5", -4)
    cote(ap, (pq0, yc - k["plaque_profondeur"] / 2), (pq1, yc - k["plaque_profondeur"] / 2), "28,8", -5)
    cote(ap, (pq0, yc - k["plaque_profondeur"] / 2), (pq0, yc + k["plaque_profondeur"] / 2), "51", 4)
    ap.text(-28, -32, "Découpes relevées : évier 47 × 43,5, plaque 51 × 28,8.\nÉpaisseur de la faïence déduite : ~0,9 de chaque côté (120,3 − 118,5).",
            fontsize=7.6, color=GRIS, va="bottom")
    legende(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(SORTIES / "kitchenette.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- fenêtre
def fiche_fenetre(p):
    pp, g = p["piece_principale"], p["general"]
    lf, hf, al, c = pp["fenetre_largeur"], pp["fenetre_hauteur"], pp["fenetre_allege"], pp["fenetre_cadre"]
    v1, mt, v2 = pp["fenetre_vitre_1"], pp["fenetre_montant"], pp["fenetre_vitre_2"]
    W, H, d0 = pp["largeur"], g["hauteur_plafond"], pp["fenetre_dist_angle"]
    fig, ax = plt.subplots(figsize=(13, 9.6))
    cadre(ax, "Fenêtre, vue de l'intérieur. À droite le mur de la kitchenette.", (-48, W + 48), (-30, H + 16))
    ax.add_patch(Rectangle((0, 0), W, H, fc="#f7f6f2", ec=TRAIT, lw=1.4))
    x0 = d0
    ax.add_patch(Rectangle((x0 - 6, al + hf), lf + 12, 24, fc="#ffffff", ec=TRAIT, lw=0.8))
    ax.text(x0 + lf / 2, al + hf + 12, "coffre de volet roulant", fontsize=7.5, ha="center", va="center", color=GRIS)
    ax.add_patch(Rectangle((x0, al), lf, hf, fc="#ffffff", ec=TRAIT, lw=1.2))
    ax.add_patch(Rectangle((x0 + 2, al + 2), lf - 4, hf - 4, fc="none", ec=GRIS, lw=0.5))
    ax.add_patch(Rectangle((x0 + 9, al + 9), lf - 18, hf - 18, fc="none", ec=GRIS, lw=0.5))
    for xa, larg in ((x0 + c, v1), (x0 + c + v1 + mt, v2)):
        ax.add_patch(Rectangle((xa, al + c), larg, hf - 2 * c, fc="#cfe3ee", ec=TRAIT, lw=0.9))
    cote(ax, (x0, al), (x0 + lf, al), "128,5", -9)
    cote(ax, (x0, al), (x0, al + hf), "128", 10)
    cote(ax, (x0 + lf, al), (x0 + lf, al + hf), "129", -10)
    yv = al + hf / 2
    cote(ax, (x0 + c, yv), (x0 + c + v1, yv), "61,2", 0)
    cote(ax, (x0 + c + v1, yv + 16), (x0 + c + v1 + mt, yv + 16), "12,5", 0)
    cote(ax, (x0 + c + v1 + mt, yv), (x0 + lf - c, yv), fr(v2), 0, DED)
    cote(ax, (x0 + c + 12, al + c), (x0 + c + 12, al + hf - c), fr(hf - 2 * c), 0, DED)
    yt = al + hf - c / 2
    for a, b, t in ((0, 2, "2"), (2, 9, "7"), (9, 16, "7")):
        cote(ax, (x0 + a, yt + 30), (x0 + b, yt + 30), t, 0, fs=7.5)
    ax.plot([x0, x0], [al + hf, yt + 30], color=MES, lw=0.3)
    ax.plot([x0 + c, x0 + c], [al + hf - c, yt + 30], color=MES, lw=0.3)
    cote(ax, (x0 + c - 8.3, al + 22), (x0 + c, al + 22), "volet 8,3", 0, fs=7)
    cote(ax, (x0 + lf - c, al + 22), (x0 + lf - c + 8, al + 22), "volet 8", 0, fs=7)
    cote(ax, (0, 0), (x0, 0), f"{fr(d0)}", -9, EST)
    cote(ax, (x0 + lf, 0), (W, 0), f"{fr(W - d0 - lf)}", -9, EST)
    cote(ax, (0, 0), (W, 0), "283", -20)
    cote(ax, (x0 + lf / 2, 0), (x0 + lf / 2, al), fr(al), 0, EST)
    cote(ax, (W, 0), (W, H), "260", -14)
    ax.text(-46, -28, "Largeur 128,5 et menuiserie 2 + 7 + 7 = 16 de chaque côté. Les « 128 » et « 129 » dictés sont lus comme les hauteurs des deux vantaux.\n"
            "Petite vitre 22,8 et hauteur de vitrage : déduites. Position de la fenêtre sur le mur et hauteur d'allège : estimées sur la vidéo, à ±10 cm.",
            fontsize=7.8, color=GRIS, va="bottom")
    legende(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(SORTIES / "fenetre.png", dpi=150)
    plt.close(fig)


def generer(p):
    SORTIES.mkdir(parents=True, exist_ok=True)
    fiche_lavabo(p)
    fiche_kitchenette(p)
    fiche_fenetre(p)


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path(__file__).parent))
    from generer import charger

    generer(charger()[0])
    print("Fiches écrites dans", SORTIES)
