#!/usr/bin/env python3
"""Kitchenette : simulations propres à la zone, ajoutées après zones.py.

Ajoute à sorties/v2/zones/kitchenette/scene.json des « rangements du projet » (cat agencement) qu'on affiche ou masque
dans la page, puis réécrit index.html et page.html. Les cotes de chaque simulation sont en tête, avec leur origine.

Ordre :
  python3 modele/zones.py --variante v2 kitchenette
  python3 modele/zone_kitchenette.py
"""
import json
from pathlib import Path

import zones

DOSSIER = zones.RACINE / "sorties" / "v2" / "zones" / "kitchenette"

# ------------------------------------------------------------------ cotes (cm) et origine
# Mini-four Moulinex OX484100 (Optimo 39 L) : fiches Auchan et Boulanger, porte abattante.
FOUR = dict(l=56.4, h=36.4, p=40.4)                          # fiche revendeur
DEGAGE = dict(dessus=11, arriere=12, cote=5)                 # proxy : ancienne notice Optimo (11 / 12), côtés supposés ; notice du modèle à lire
PORTE_FOUR_SAILLIE = 30                                     # proxy : porte abattante ouverte, devant l'appareil
EP = 1.8                                                    # proxy : panneau de caisson standard
# Mur du placard vu de la pièce : x = 375 (face), de y = 78 (bord de la porte de la pièce) à y = 165.5 (bord de la niche).
X_MUR = 375.0
Y_NICHE = 165.5                                             # deduit de mesures (284 − 118,5)
Y_PORTE = 78.0                                              # deduit de deux proxys : porte de 73 et 5 cm à l'angle
PLAN = 89.5                                                 # mesure : dessus du plan de travail
HAUT_MEUBLE = 211.5                                         # mesure : dessus du meuble haut (89,5 + 60,5 + 1 + 60,5)
H = 260                                                     # mesure

LARG = FOUR["l"] + 2 * DEGAGE["cote"] + 2 * EP              # 70 : largeur hors tout de la colonne
PROF = round(FOUR["p"] + DEGAGE["arriere"] + 0.6, 1)        # 53 : du mur à la façade
Y1, Y0 = Y_NICHE, Y_NICHE - LARG                            # colonne à fleur du bord de la niche
NICHE_H = EP + FOUR["h"] + DEGAGE["dessus"] + EP            # 51 : tablette, four, air, tablette

fr = lambda v: f"{v:g}".replace(".", ",")
BLANC, FOUR_C, NOIR, POIGNEE = "#ece8df", "#d9dcdf", "#2b2f33", "#8a8f94"


def rect(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def colonne(z_niche, z_bas=0):
    """Boîtes de la colonne : caisson de z_bas à 260, niche ouverte du four posée à z_niche."""
    xa, xf = X_MUR - PROF, X_MUR                             # façade, fond
    b = []
    add = lambda nom, poly, z0, z1, c=BLANC: b.append(dict(nom=nom, poly=poly, z0=round(z0, 2), z1=round(z1, 2), couleur=c))
    add("Joue côté porte", rect(xa, Y0, xf, Y0 + EP), z_bas, H)
    add("Joue côté kitchenette", rect(xa, Y1 - EP, xf, Y1), z_bas, H)
    zn1 = z_niche + NICHE_H
    add("Tablette du four", rect(xa, Y0 + EP, xf, Y1 - EP), z_niche, z_niche + EP)
    add("Tablette au-dessus du four", rect(xa, Y0 + EP, xf, Y1 - EP), zn1 - EP, zn1)
    add("Fond de la niche", rect(xf - 0.6, Y0 + EP, xf, Y1 - EP), z_niche + EP, zn1 - EP)
    # le four, centré en largeur, à 12 cm du fond
    yc = (Y0 + Y1) / 2
    fx1 = xf - 0.6 - DEGAGE["arriere"]
    fz0 = z_niche + EP
    add("Mini-four OX484100 (56,4 × 36,4 × 40,4)", rect(fx1 - FOUR["p"], yc - FOUR["l"] / 2, fx1, yc + FOUR["l"] / 2), fz0, fz0 + FOUR["h"], FOUR_C)
    add("Mini-four : vitre", rect(fx1 - FOUR["p"] - 0.3, yc - FOUR["l"] / 2 + 4, fx1 - FOUR["p"], yc + FOUR["l"] / 2 - 14), fz0 + 6, fz0 + FOUR["h"] - 6, NOIR)
    add("Mini-four : poignée", rect(fx1 - FOUR["p"] - 3, yc - FOUR["l"] / 2 + 6, fx1 - FOUR["p"] - 0.3, yc + FOUR["l"] / 2 - 16), fz0 + FOUR["h"] - 5, fz0 + FOUR["h"] - 3.5, POIGNEE)
    # façades : portes pleines au-dessus (et en dessous si la colonne part du sol)
    def facade(nom, z0, z1):
        add(nom, rect(xa - 1.9, Y0, xa, Y1), z0, z1)
        add(nom + " (poignée)", rect(xa - 3.5, Y0 + 4, xa - 1.9, Y0 + 5.5), z1 - 14 if z0 < z_niche else z0 + 4, z1 - 4 if z0 < z_niche else z0 + 14, POIGNEE)
    if z_bas < z_niche:
        facade("Porte du bas", z_bas + (10 if z_bas == 0 else 0), z_niche)
        if z_bas == 0:
            add("Socle", rect(xa + 4, Y0 + EP, xf, Y1 - EP), 0, 10, "#cfc9bd")
    if zn1 < HAUT_MEUBLE - 5:
        facade("Porte au-dessus du four", zn1, HAUT_MEUBLE)
        facade("Porte haute", HAUT_MEUBLE, H - 0.5)
    else:
        facade("Porte haute", zn1, H - 0.5)
    return b


def table_rabattable():
    """La table de cuisine rabattable prévue par la maquette complète (pièce bureau2), fermée."""
    return [dict(nom="Table rabattable (caisson)", poly=rect(363.5, 90, 375, 154), z0=87, z1=142, couleur="#a3b296"),
            dict(nom="Table rabattable (abattant)", poly=rect(361, 90, 363.5, 154), z0=87, z1=142, couleur="#a3b296")]


def unite(cle, nom, option, info, boites, retenu, z_bas):
    return dict(cle=cle, nom=nom, option=option, famille="colonne_four", info=info, o=[X_MUR, Y0], u=[0, 1], n=[-1, 0],
                lg=LARG, prof=PROF, h=round(H - z_bas, 1), boites=[dict(poly=b["poly"], z0=b["z0"], z1=b["z1"]) for b in boites],
                retenu=retenu), boites


def main():
    f = DOSSIER / "scene.json"
    Z = json.loads(f.read_text())
    Z["solides"] = [o for o in Z["solides"] if o["cat"] != "agencement"]

    # B (proposée) : colonne du sol au plafond, four posé à hauteur du plan de travail
    zb = PLAN
    ub, bb = unite("four_bas", "Colonne du mini-four", "Four à hauteur du plan",
                   f"Colonne {LARG:g} × {PROF:g} cm du sol au plafond, à fleur de la niche. Four posé à {fr(zb)} cm (comme le plan de travail), "
                   f"niche ouverte de {NICHE_H:g} cm de haut. Placard dessous, deux placards au-dessus. Plus de place pour la table rabattable.",
                   colonne(zb), True, 0)
    # A : la table rabattable reste, le four passe au-dessus dans un caisson suspendu
    za = 145
    ua, ba = unite("four_haut", "Colonne du mini-four", "Four au-dessus de la table",
                   f"Table rabattable prévue gardée dessous. Caisson suspendu de {PROF:g} cm de profondeur à partir de {za:g} cm du sol : "
                   f"le four est à hauteur d'épaules et le caisson est à hauteur de tête.",
                   colonne(za, z_bas=za) + table_rabattable(), False, 87)
    for u, boites in ((ub, bb), (ua, ba)):
        for b in boites:
            Z["solides"].append(dict(b, cat="agencement", groupe=u["cle"], tex=None, trous=[], cuve=None, forme=None))
    Z["agencement"] = [ub, ua]

    passage = round(Y0 - Y_PORTE, 1)
    Z["zone"]["ag_titre"] = "Mini-four Moulinex OX484100 : où le mettre"
    Z["zone"]["ag_texte"] = ("Sur le mur du placard, à droite de la kitchenette. Four : 56,4 × 36,4 × 40,4 cm (fiche revendeur). "
                             "Air laissé autour : 11 au-dessus, 12 derrière, 5 sur les côtés (à confirmer dans la notice).")
    Z["zone"]["ag_notes"] = [
        f"Colonne : <b>{LARG:g} cm</b> de large, <b>{PROF:g} cm</b> de profondeur (du mur à la façade). Porte du four ouverte : environ {PORTE_FOUR_SAILLIE} cm de plus devant.",
        f"Reste entre la colonne et la porte de la pièce : <b>{passage:g} cm</b> (le mur fait 87,5 cm dans le modèle, d'après deux cotes non mesurées : largeur de la porte et distance à l'angle).",
        "Four à hauteur du plan : la porte s'ouvre à 91 cm, comme un four de cuisine.",
        "Four au-dessus de la table : on sort les plats à 147 cm, et le dessous du caisson est à 145 cm, à hauteur de tête.",
    ]
    f.write_text(json.dumps(Z, ensure_ascii=False))
    (DOSSIER / "index.html").write_text(zones.page(Z, True))
    (DOSSIER / "page.html").write_text(zones.page(Z, False))
    print(f"Colonne {LARG:g} × {PROF:g}, y {Y0:g} → {Y1:g} ; niche {NICHE_H:g} ; reste vers la porte {passage:g}")


if __name__ == "__main__":
    main()
