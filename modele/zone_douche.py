#!/usr/bin/env python3
"""Ajouts propres à la zone douche : la porte de douche retenue par le propriétaire.

Porte pliante à 2 volets, repliée dans la douche, posée en biais d'un bout de muret à l'autre. Elle vient de sa fiche
« porte-douche-pliante » (copie des sources dans portes/porte-douche-pliante/, variante « p2i »). Les hypothèses de cette fiche
sont reprises telles quelles (origine « projet ») ; la ligne de pose est déduite des murets de la maquette.
Attention : l'ouverture elle-même n'est pas confirmée (cote dictée de 50, à re-mesurer avant toute commande).
"""
import math

PROFIL = 2.5        # largeur d'un profilé mural, le long de la ligne
EP_PROFIL = 3.0
HAUT = 200.0        # dessus des volets
JOUR = 0.8          # jour sous les volets
VERRE = 0.8
RAIL = (200.0, 203.0, 4.0)   # bas, haut, épaisseur
JEU = 1.0           # jeu total entre les volets et les profilés
ANGLE_MAX = 88.0    # pli maximal de chaque volet
ALU, VITRE, CALE = "#c4c6c8", "#bcd9ea", "#e8e6e0"


def _boite(D, nom):
    o = next(o for o in D["solides"] if o["nom"] == nom)
    xs, ys = [p[0] for p in o["poly"]], [p[1] for p in o["poly"]]
    return min(xs), min(ys), max(xs), max(ys)


def porte(D):
    """La porte fermée en solides, sa description pour l'animation de la page, et ses cotes."""
    bas, cote = _boite(D, "Muret douche (bas)"), _boite(D, "Muret douche (côté)")
    P, Q = (bas[2], bas[3]), (cote[0], cote[1])          # angles intérieurs des deux bouts de muret
    L = math.hypot(Q[0] - P[0], Q[1] - P[1])
    u = ((Q[0] - P[0]) / L, (Q[1] - P[1]) / L)
    n = (u[1], -u[0])                                     # vers la pièce (côté WC)
    pt = lambda s, d=0.0: [round(P[0] + u[0] * s + n[0] * d, 3), round(P[1] + u[1] * s + n[1] * d, 3)]
    bande = lambda s0, s1, ep: [pt(s0, -ep / 2), pt(s1, -ep / 2), pt(s1, ep / 2), pt(s0, ep / 2)]
    W = L - 2 * PROFIL
    w = (W - JEU) / 2
    passage = W - 2 * w * math.cos(math.radians(ANGLE_MAX))
    biais = math.degrees(math.atan2(u[1], u[0]))

    def solide(nom, poly, z0, z1, couleur, cat="mobilier", **plus):
        return {"nom": nom, "poly": poly, "z0": z0, "z1": z1, "couleur": couleur, "cat": cat, "tex": None, "trous": [], "cuve": None, "forme": None, **plus}

    k = 4.12   # cales biaises : elles redressent la tranche des murets face à la ligne de pose
    solides = [
        solide("Porte de douche (profilé côté muret bas)", bande(0, PROFIL, EP_PROFIL), JOUR, HAUT, ALU),
        solide("Porte de douche (profilé côté lavabo)", bande(L - PROFIL, L, EP_PROFIL), JOUR, HAUT, ALU),
        solide("Porte de douche (rail haut)", bande(0, L, RAIL[2]), RAIL[0], RAIL[1], ALU),
        solide("Porte de douche (cale biaise, muret bas)", [[P[0], P[1]], [P[0], bas[1]], [P[0] + k, bas[1]]], JOUR, HAUT, CALE),
        solide("Porte de douche (cale biaise, muret côté)", [[Q[0], Q[1]], [Q[0], Q[1] + 7], [Q[0] - k, Q[1] + 7]], JOUR, HAUT, CALE),
        solide("Porte de douche (volet 1, fermé)", bande(PROFIL, PROFIL + w, VERRE), JOUR, HAUT, VITRE, "vitre", volet=True),
        solide("Porte de douche (volet 2, fermé)", bande(PROFIL + w, PROFIL + 2 * w, VERRE), JOUR, HAUT, VITRE, "vitre", volet=True),
    ]
    anim = {"nom": "Porte de douche pliante", "charniere": pt(PROFIL), "u": list(u), "n": list(n), "w": round(w, 3), "ep": VERRE, "z0": JOUR, "z1": HAUT,
            "max": ANGLE_MAX, "sens": -1, "couleur": VITRE, "passage": round(passage, 1), "ouverture": round(L, 1)}
    c = lambda nom, v, origine, note: {"section": "porte_douche", "nom": nom, "valeur": round(v, 1), "origine": origine, "note": note}
    parametres = [
        c("ouverture_coin_a_coin", L, "deduit", "Entre les angles intérieurs des deux bouts de muret, d'après la maquette. Non confirmé : cote dictée de 50, à re-mesurer"),
        c("biais_de_la_ligne", biais, "deduit", "Angle de la ligne de pose par rapport au muret bas, en degrés"),
        c("profile_mural", PROFIL, "projet", "Hypothèse de la fiche de la porte"),
        c("volet_largeur", w, "deduit", "2 volets égaux : (ouverture − 2 profilés − 1 cm de jeu) / 2"),
        c("hauteur", HAUT, "projet", "Hypothèse de la fiche ; rail haut de 3 cm au-dessus"),
        c("verre_epaisseur", VERRE, "projet", "Verre de 8 mm"),
        c("jour_bas", JOUR, "projet", "8 mm sous les volets, rien de fixé au sol"),
        c("passage_ouvert", passage, "deduit", "Volets pliés à 88°, rangés dans la douche contre le muret bas. Les fabricants annoncent souvent 5 à 10 cm de moins"),
    ]
    return {"solides": solides, "porte": anim, "parametres": parametres}
