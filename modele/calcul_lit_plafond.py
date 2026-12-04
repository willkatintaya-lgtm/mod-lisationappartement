#!/usr/bin/env python3
"""Lit 140 × 190 monté au plafond : touche-t-il le plafonnier du salon ?

Lit relevé à plat contre le plafond : toute surface du lit qui passe sous la lampe la touche, puisque la lampe
pend sous le plafond. La question se ramène donc à une distance en plan : la lampe est touchée si son emprise
(un disque autour de son centre) recoupe le rectangle du lit.

Repère du modèle, en cm : x = 0 au mur de la fenêtre, 375 à la cloison de l'entrée ; y = 0 au mur du radiateur,
284 au mur de l'armoire-lit. Usage : python3 modele/calcul_lit_plafond.py
"""
import math

L, W, H = 375, 284, 260            # pièce principale et hauteur sous plafond
LAMPE = (190, W / 2)               # centre du plafonnier : estimé sur la vidéo (pièce : centre en 187,5 ; 142)
R_EMBASE = 8                       # rayon de l'embase fixée au plafond
R_LAMPE = 0.78 * 17 + 3            # rayon de la lampe entière : bras à 13,3 cm de l'axe + ampoule de 3 cm → 16,3
BAS_LAMPE = H - 7 - 0.62 * 17 - 3  # point le plus bas des ampoules : 239,5, soit 20,5 cm sous le plafond


def placements(lg, la):
    """Lit calé dans chacun des 4 angles, dans les 2 sens. lg = longueur, la = largeur."""
    out = []
    for sens, (dx, dy) in (("long côté contre le mur de 375 (fenêtre ↔ entrée)", (lg, la)),
                           ("long côté contre le mur de 284 (radiateur ↔ armoire)", (la, lg))):
        for angle, (x0, y0) in (("fenêtre / radiateur", (0, 0)), ("fenêtre / armoire", (0, W - dy)),
                                ("entrée / radiateur", (L - dx, 0)), ("entrée / armoire", (L - dx, W - dy))):
            out.append((sens, angle, (x0, y0, x0 + dx, y0 + dy)))
    return out


def extremites(r):
    """Les 4 coins, les 4 milieux de côté et le centre du lit."""
    x0, y0, x1, y1 = r
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return {"coin 1": (x0, y0), "coin 2": (x1, y0), "coin 3": (x1, y1), "coin 4": (x0, y1),
            "milieu bas": (xm, y0), "milieu droit": (x1, ym), "milieu haut": (xm, y1), "milieu gauche": (x0, ym), "centre": (xm, ym)}


def plus_proche(r, p):
    """Point du lit le plus proche de p (0 si p est au-dessus du lit) et sa distance."""
    x0, y0, x1, y1 = r
    q = (min(max(p[0], x0), x1), min(max(p[1], y0), y1))
    return q, math.dist(q, p)


def verdict(d):
    if d < 1e-9:
        return "la lampe est au-dessus du lit : TOUCHE"
    if d < R_EMBASE:
        return "touche même l'embase seule"
    if d < R_LAMPE:
        return f"touche la lampe ({R_LAMPE:.1f} cm de rayon), pas son point d'accroche"
    return f"passe, marge {d - R_LAMPE:.1f} cm sur la lampe entière"


if __name__ == "__main__":
    print(f"Plafonnier : centre en x = {LAMPE[0]}, y = {LAMPE[1]:g} ; rayon {R_LAMPE:.1f} cm ; descend jusqu'à {BAS_LAMPE:.1f} cm du sol.\n")
    for (lg, la), titre in (((190, 140), "matelas 140 × 190"), ((196, 146), "avec un cadre de 3 cm autour (146 × 196)")):
        print(f"=== Lit {titre}")
        for sens, angle, r in placements(lg, la):
            q, d = plus_proche(r, LAMPE)
            ext = extremites(r)
            proches = sorted(((math.dist(p, LAMPE), n) for n, p in ext.items()))[:2]
            print(f"- {angle:22s} | {sens:52s} | lit x {r[0]:g}→{r[2]:g}, y {r[1]:g}→{r[3]:g} | point le plus proche à {d:5.1f} cm : {verdict(d)}"
                  f" | extrémités les plus proches : " + ", ".join(f"{n} {dd:.1f}" for dd, n in proches))
        print()
