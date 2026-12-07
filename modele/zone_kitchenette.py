#!/usr/bin/env python3
"""Kitchenette : simulations propres à la zone, ajoutées après zones.py.

Ajoute à sorties/v2/zones/kitchenette/scene.json des « rangements du projet » (cat agencement) qu'on affiche ou masque
dans la page, puis réécrit index.html et page.html. Les cotes de chaque simulation sont en tête, avec leur origine.

Usage : python3 modele/zone_kitchenette.py   (relance d'abord zones.py --variante v2 kitchenette, pour repartir de la zone brute)
"""
import json
import subprocess
import sys
from pathlib import Path

import zones

DOSSIER = zones.RACINE / "sorties" / "v2" / "zones" / "kitchenette"

# ------------------------------------------------------------------ cotes (cm) et origine
# Mini-four Moulinex OX484100 (Optimo 39 L) : fiches Auchan et Boulanger, porte abattante.
FOUR = dict(l=56.4, h=36.4, p=40.4)                          # fiche revendeur
DEGAGE = dict(dessus=11, arriere=12, cote=5)                 # proxy : ancienne notice Optimo (11 / 12), côtés supposés ; notice du modèle à lire
PORTE_FOUR_SAILLIE = 30                                     # proxy : porte abattante ouverte, devant l'appareil
EP_CL = 7.0                                                 # proxy : épaisseur de la cloison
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


# ------------------------------------------------------------------ placard derrière le mur (repris de la maquette complète)
# Intérieur x 382 → 435 (53, déduit de la longueur 67 mesurée hors tout), y 96 → 158,5 (62,5, déduit : profondeur jamais mesurée).
# Portes côté entrée (supposé). Cloisons de 7 (proxy).
PL_X0, PL_X1, PL_Y0, PL_Y1 = 382.0, 435.0, 96.0, 158.5
MUR_C = "#f3f0e9"


def placard():
    s = []
    mur = lambda nom, poly, z0, z1: s.append(dict(nom=nom, poly=poly, z0=z0, z1=z1, couleur=MUR_C, cat="mur"))
    mur("Cloison fond kitchenette (côté placard)", rect(435, 89, 442, 158.5), 0, H)
    mur("Façade placard", rect(382, 89, 384, 96), 0, H)
    mur("Façade placard", rect(384, 89, 433, 96), 215, H)
    mur("Façade placard", rect(433, 89, 435, 96), 0, H)
    s.append(dict(nom="Portes du placard (côté entrée, supposé)", poly=rect(384, 90.5, 433, 94.5), z0=0, z1=215, couleur="#efe6d2", cat="porte",
                  tex=None, trous=[], cuve=None, forme=None))
    s.append(dict(nom="Placard (intérieur 53 × 62,5, non mesuré)", poly=rect(PL_X0, PL_Y0, PL_X1, PL_Y1), z0=0, z1=0.5, couleur="#b3a78f",
                  cat="sol", tex="lino"))
    return s


def encastre(z):
    """Four encastré dans la cloison : niche découpée de y 96 à 158,5 (toute la profondeur du placard), caisson dans le placard."""
    b = []
    add = lambda nom, poly, z0, z1, c=BLANC: b.append(dict(nom=nom, poly=poly, z0=round(z0, 2), z1=round(z1, 2), couleur=c))
    y0, y1 = PL_Y0, PL_Y1
    zn1 = z + NICHE_H
    fx0 = X_MUR + 0.5                                                        # façade du four presque à fleur du mur
    fx1 = fx0 + FOUR["p"] + DEGAGE["arriere"]                                # fond du caisson, dans le placard
    add("Tablette du four", rect(X_MUR, y0, fx1, y1), z, z + EP)
    add("Tablette au-dessus du four", rect(X_MUR, y0, fx1, y1), zn1 - EP, zn1)
    add("Fond du caisson (dans le placard)", rect(fx1, y0, fx1 + EP, y1), z, zn1)
    yc = (y0 + y1) / 2
    fz0 = z + EP
    add("Mini-four OX484100 (56,4 × 36,4 × 40,4)", rect(fx0, yc - FOUR["l"] / 2, fx0 + FOUR["p"], yc + FOUR["l"] / 2), fz0, fz0 + FOUR["h"], FOUR_C)
    add("Mini-four : vitre", rect(fx0 - 0.3, yc - FOUR["l"] / 2 + 4, fx0, yc + FOUR["l"] / 2 - 14), fz0 + 6, fz0 + FOUR["h"] - 6, NOIR)
    add("Mini-four : poignée", rect(fx0 - 3, yc - FOUR["l"] / 2 + 6, fx0 - 0.3, yc + FOUR["l"] / 2 - 16), fz0 + FOUR["h"] - 5, fz0 + FOUR["h"] - 3.5, POIGNEE)
    for nom, poly, z0, z1 in (("Encadrement (haut)", rect(X_MUR - 1, y0 - 3, X_MUR, y1 + 3), zn1, zn1 + 3),
                              ("Encadrement (bas)", rect(X_MUR - 1, y0 - 3, X_MUR, y1 + 3), z - 3, z),
                              ("Encadrement (côté porte)", rect(X_MUR - 1, y0 - 3, X_MUR, y0), z, zn1),
                              ("Encadrement (côté kitchenette)", rect(X_MUR - 1, y1, X_MUR, y1 + 3), z, zn1)):
        add(nom, poly, z0, z1)
    return b


# ------------------------------------------------------------------ rangement au-dessus du meuble haut (zone orange)
# Mur du fond x = 435 ; niche y 165,5 (cloison du placard, à droite face à la kitchenette) → 284 (mur long, à gauche).
BOUCHE_Y0 = 240.25                                          # proxy : bord droit de la bouche d'aération, position estimée sur photo
RECUL_BOUCHE = 15                                           # choix : air laissé entre le rangement et la bouche (pas de norme trouvée)
HAUT_Z0 = HAUT_MEUBLE                                       # dessus du meuble haut (mesuré)
HAUT_Z1 = H - 0.5
RH_Y1 = min(BOUCHE_Y0 - RECUL_BOUCHE, 225.05)               # aligné sur la jonction des deux portes du meuble haut (224,75)
RH_PROF = 35                                                # comme le meuble haut actuel (proxy : jamais mesuré)


def rangement_haut():
    x1, x0 = 435.0, 435.0 - RH_PROF
    y0, y1 = Y_NICHE, RH_Y1
    b = []
    add = lambda nom, poly, z0, z1, c=BLANC: b.append(dict(nom=nom, poly=poly, z0=round(z0, 2), z1=round(z1, 2), couleur=c))
    add("Fond", rect(x1 - 0.8, y0, x1, y1), HAUT_Z0, HAUT_Z1)
    add("Dessous", rect(x0 + 1.9, y0, x1 - 0.8, y1), HAUT_Z0, HAUT_Z0 + EP)
    add("Dessus", rect(x0 + 1.9, y0, x1 - 0.8, y1), HAUT_Z1 - EP, HAUT_Z1)
    add("Joue côté bouche", rect(x0 + 1.9, y1 - EP, x1 - 0.8, y1), HAUT_Z0, HAUT_Z1)
    add("Joue côté placard", rect(x0 + 1.9, y0, x1 - 0.8, y0 + EP), HAUT_Z0, HAUT_Z1)
    add("Porte (relevable)", rect(x0, y0, x0 + 1.9, y1), HAUT_Z0, HAUT_Z1)
    add("Porte (poignée)", rect(x0 - 1.6, y0 + 10, x0, y1 - 10), HAUT_Z0 + 2, HAUT_Z0 + 3.5, POIGNEE)
    return b


def couper_cloison(Z, trous):
    """Découpe la cloison pièce / placard en bandes ; chaque bande d'un trou ne s'affiche que si l'option qui la découpe est masquée."""
    i = next(k for k, o in enumerate(Z["solides"]) if o["cat"] == "mur" and o["nom"] == "Cloison pièce / entrée" and o["z0"] == 0 and o["z1"] == H)
    base = Z["solides"].pop(i)
    ya, yb = min(p[1] for p in base["poly"]), max(p[1] for p in base["poly"])
    morceau = lambda y0, y1, z0, z1, masque=None: Z["solides"].append(dict(base, poly=rect(X_MUR, y0, X_MUR + EP_CL, y1), z0=z0, z1=z1,
                                                                           **({"masque_si": masque} if masque else {})))
    morceau(ya, PL_Y0, 0, H)
    morceau(PL_Y1, yb, 0, H)
    cuts = sorted({0, H, *[z for _, z0, z1 in trous for z in (z0, z1)]})
    for z0, z1 in zip(cuts, cuts[1:]):
        masque = [cle for cle, a, b in trous if a <= z0 and z1 <= b]
        morceau(PL_Y0, PL_Y1, z0, z1, masque)


def main():
    subprocess.run([sys.executable, str(zones.ICI / "zones.py"), "--variante", "v2", "kitchenette"], check=True, stdout=subprocess.DEVNULL)
    f = DOSSIER / "scene.json"
    Z = json.loads(f.read_text())
    Z["solides"] += placard()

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
    # C : encastré dans la cloison (pas porteuse), façade à fleur du mur
    zc1, zc2 = 145, PLAN
    uc1, bc1 = unite("encastre_haut", "Colonne du mini-four", "Encastré, au-dessus de la table",
                     f"NON CONFORME avec ce four : l'OX484100 est un four posable, pas encastrable (air libre tout autour exigé). Gardé pour mémoire. Niche découpée dans la cloison, caisson dans le placard : rien ne dépasse dans la pièce. Four posé à {zc1:g} cm, "
                     f"table rabattable prévue gardée dessous. Prend une bande de {NICHE_H:g} cm de haut dans le placard.",
                     encastre(zc1) + table_rabattable(), False, 87)
    uc2, bc2 = unite("encastre_bas", "Colonne du mini-four", "Encastré, à hauteur du plan",
                     f"NON CONFORME avec ce four : l'OX484100 est un four posable, pas encastrable. Gardé pour mémoire. Niche découpée dans la cloison, caisson dans le placard : rien ne dépasse dans la pièce. Four posé à {fr(zc2)} cm, "
                     f"comme le plan de travail. La table rabattable ne tient plus sur ce mur.",
                     encastre(zc2), False, zc2)
    for u in (uc1, uc2):
        u["o"], u["lg"], u["prof"] = [X_MUR, PL_Y0], PL_Y1 - PL_Y0, 1
    couper_cloison(Z, [("encastre_haut", zc1, zc1 + NICHE_H), ("encastre_bas", zc2, zc2 + NICHE_H)])
    for u, boites in ((ub, bb), (ua, ba), (uc1, bc1), (uc2, bc2)):
        for b in boites:
            Z["solides"].append(dict(b, cat="agencement", groupe=u["cle"], tex=None, trous=[], cuve=None, forme=None))
    rh = rangement_haut()
    urh = dict(cle="rangement_haut", nom="Rangement au-dessus du meuble haut, côté droit",
               info=f"Du dessus du meuble haut ({fr(HAUT_Z0)}) au plafond, de la cloison du placard jusqu'à {fr(round(RH_Y1 - Y_NICHE, 1))} cm, "
                    f"soit {fr(round(BOUCHE_Y0 - RH_Y1, 1))} cm avant la bouche d'aération. Porte relevable. Profondeur réglable : 35 = comme le meuble haut.",
               o=[435.0, Y_NICHE], u=[0, 1], n=[-1, 0], lg=round(RH_Y1 - Y_NICHE, 2), prof=RH_PROF, h=round(HAUT_Z1 - HAUT_Z0, 1),
               boites=[dict(poly=b["poly"], z0=b["z0"], z1=b["z1"]) for b in rh], reglable=True, pmin=20, pmax=59)
    for b in rh:
        Z["solides"].append(dict(b, cat="agencement", groupe="rangement_haut", tex=None, trous=[], cuve=None, forme=None))
    Z["agencement"] = [ub, ua, uc1, uc2, urh]

    passage = round(Y0 - Y_PORTE, 1)
    Z["zone"]["ag_titre"] = "Projets de la kitchenette"
    Z["zone"]["ag_texte"] = ("Mini-four Moulinex OX484100 (56,4 × 36,4 × 40,4 cm, fiche revendeur), sur le mur du placard ou encastré, air autour à confirmer dans la notice. "
                             "Rangement au-dessus du meuble haut, côté droit. Chaque élément s'affiche ou se masque.")
    Z["zone"]["ag_notes"] = [
        '<span class="etroit">Les versions « encastré » ne valent pas pour l\'OX484100 : c\'est un four posable, qui doit avoir de l\'air libre tout autour. '
        'Les colonnes à niche ouverte restent limites pour la même raison. À refaire avec un four encastrable, après vérification de la cloison, des câbles et de l\'électricité.</span>',
        f"Rangement du haut : {fr(round(RH_Y1 - Y_NICHE, 1))} × {fr(round(HAUT_Z1 - HAUT_Z0, 1))} cm de façade. La hauteur suit le modèle (48,5 sous plafond) ; ta dictée disait « 56 » : "
        f"<span class=\"etroit\">7 cm d'écart à relever</span>. Position de la bouche estimée sur photo.",
        f"Côté bouche (gauche) : il resterait {fr(round(284 - (BOUCHE_Y0 + 13) - RECUL_BOUCHE, 1))} cm entre la bouche (+{RECUL_BOUCHE} d'air) et le mur : trop étroit pour un placard, au mieux une étagère.",
        f"Colonne : <b>{LARG:g} cm</b> de large, <b>{PROF:g} cm</b> de profondeur (du mur à la façade). Porte du four ouverte : environ {PORTE_FOUR_SAILLIE} cm de plus devant.",
        f"Reste entre la colonne et la porte de la pièce : <b>{passage:g} cm</b> (le mur fait 87,5 cm dans le modèle, d'après deux cotes non mesurées : largeur de la porte et distance à l'angle).",
        "Four à hauteur du plan : la porte s'ouvre à 91 cm, comme un four de cuisine.",
        "Four au-dessus de la table : on sort les plats à 147 cm, et le dessous du caisson est à 145 cm, à hauteur de tête.",
        f"Encastré : la niche prend toute la profondeur du placard, {fr(PL_Y1 - PL_Y0)} cm (non mesurée). Il reste <b>{fr((PL_Y1 - PL_Y0 - FOUR['l']) / 2)} cm</b> "
        f"d'air de chaque côté du four, au lieu des 5 supposés : <span class=\"etroit\">trop juste si la notice demande plus</span>. "
        f"Le caisson va jusqu'à {fr(X_MUR + 0.5 + FOUR['p'] + DEGAGE['arriere'] + EP - PL_X0)} cm dans le placard, sur {fr(PL_X1 - PL_X0)} cm.",
    ]
    import fiche_four_encastre
    fiche_four_encastre.dessiner(DOSSIER / "fiches" / "four_encastre.png", dict(
        four=FOUR, z=zc1, ep=EP, ep_cl=EP_CL, y_niche=Y_NICHE, pl_y0=PL_Y0, pl_y1=PL_Y1, y_porte=Y_PORTE, x_mur=X_MUR, pl_x1=PL_X1,
        niche_h=NICHE_H, arriere=DEGAGE["arriere"], dessus=DEGAGE["dessus"], table=dict(x0=361, y0=90, y1=154, z0=87, z1=142)))
    Z["zone"]["ag_notes"].append('<a href="fiches/four_encastre.png" target="_blank" rel="noopener">Fiche cotée de l\'encastrement (vue du mur, coupe en plan, coupe de côté)</a>')
    f.write_text(json.dumps(Z, ensure_ascii=False))
    (DOSSIER / "index.html").write_text(zones.page(Z, True))
    (DOSSIER / "page.html").write_text(zones.page(Z, False))
    print(f"Colonne {LARG:g} × {PROF:g}, y {Y0:g} → {Y1:g} ; niche {NICHE_H:g} ; reste vers la porte {passage:g}")


if __name__ == "__main__":
    main()
