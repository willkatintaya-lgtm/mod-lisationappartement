#!/usr/bin/env python3
"""Ajouts propres à la zone douche : la porte de douche retenue par le propriétaire, les deux options de robinetterie et les tablettes à coller.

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


# ---------------------------------------------------------------- robinetterie : deux options au choix
# Reprise de la fiche « Barre haute ou colonne » du propriétaire (copie des sources dans robinetterie/douche-barre-ou-colonne/,
# valeurs de son params.js). Tout est « projet » ; la position du mitigeur sur la cloison est une supposition de la fiche, à mesurer.
R = dict(hauteurMitigeur=105, positionMitigeur=39,
         barreBas=120, longueurBarre=90, diametreDouchette=13, inclinaisonDouchette=40, longueurFlexibleA=160,
         longueurColonne=110, longueurBras=37, diametrePomme=25)
CHROME, NOIR = "#dfe2e4", "#3b3f42"


def robinetterie(D):
    paroi, fond = _boite(D, "Douche (paroi côté kitchenette)"), _boite(D, "Douche (paroi du fond)")
    X, yc = paroi[2], fond[1] - R["positionMitigeur"]        # face de l'habillage côté kitchenette ; axe du mitigeur
    Hm, xm = R["hauteurMitigeur"], X + 6.5
    solides = []

    def cyl(option, nom, a, b, r, couleur=CHROME, r2=None):
        """Cylindre de a à b, points (x, y, z)."""
        l = math.dist(a, b)
        c, axe = [(a[i] + b[i]) / 2 for i in range(3)], [(b[i] - a[i]) / l for i in range(3)]
        enc = max(r, l / 2)
        solides.append({"nom": f"Robinetterie {option} · {nom}" if option else f"Robinetterie · {nom}",
                        "poly": [[c[0] - enc, c[1] - enc], [c[0] + enc, c[1] - enc], [c[0] + enc, c[1] + enc], [c[0] - enc, c[1] + enc]],
                        "z0": c[2] - enc, "z1": c[2] + enc, "couleur": couleur, "cat": "mobilier", "tex": None, "trous": [], "cuve": None,
                        "forme": {"type": "cylindre", "c": [round(v, 3) for v in c], "axe": [round(v, 5) for v in axe], "r": r, "r2": r if r2 is None else r2, "l": round(l, 3)},
                        **({"option": option} if option else {})})

    P = lambda x, z, y=None: (x, yc if y is None else y, z)   # point du plan de coupe passant par l'axe du mitigeur

    def flexible(option, a, b, z_bas):
        """Flexible de a à b (points x, z du plan de coupe) qui pend jusqu'à z_bas : courbe lissée, en petits tronçons."""
        pts = [(a[0], yc, a[1]), (a[0] + 3, yc + 5, (a[1] + z_bas) / 2), ((a[0] + b[0]) / 2 + 3, yc + 7, z_bas), (b[0] + 2, yc + 4, (b[1] + z_bas) / 2), (b[0], yc, b[1])]
        ext = [pts[0]] + pts + [pts[-1]]
        courbe = []
        for i in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
            for k in range(6):
                t = k / 6
                courbe.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                           + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(3)))
        courbe.append(pts[-1])
        for i in range(len(courbe) - 1):
            p, q = courbe[i], courbe[i + 1]
            q = tuple(q[j] + (q[j] - p[j]) * 0.12 for j in range(3))   # léger recouvrement, pour un tuyau continu
            cyl(option, "flexible", p, q, 0.6, "#c9cdd0")

    def mitigeur(option, inverseur):
        cyl(option, "mitigeur (corps)", P(xm, Hm, yc - 14), P(xm, Hm, yc + 14), 2.6)
        cyl(option, "mitigeur (poignée)", P(xm, Hm, yc - 18), P(xm, Hm, yc - 14), 3.3, NOIR)
        cyl(option, "mitigeur (poignée)", P(xm, Hm, yc + 14), P(xm, Hm, yc + 18), 3.3, NOIR)
        for dy in (-7.5, 7.5):
            cyl(option, "arrivée d'eau", P(X, Hm, yc + dy), P(X + 4, Hm, yc + dy), 1.5)
        cyl(option, "sortie du flexible", P(xm, Hm - 2), P(xm, Hm - 5), 1.1)
        if inverseur:
            cyl(option, "inverseur", P(X + 9, Hm), P(X + 12, Hm), 1.8, NOIR)

    # --- A : set de douche, barre haute + grosse douchette (curseur en haut)
    Dd, th = R["diametreDouchette"], math.radians(R["inclinaisonDouchette"])
    bx, bb, bt = X + 4.5, R["barreBas"], R["barreBas"] + R["longueurBarre"]
    n = (math.cos(th), -math.sin(th))                 # direction du jet, dans le plan de coupe
    h = (-n[1], n[0])
    cur = (bx + 2.5, bt - 6)
    Hc = (cur[0] + h[0] * (4 + 0.45 * Dd) + n[0] * 1.5, cur[1] + h[1] * (4 + 0.45 * Dd) + n[1] * 1.5)
    haut = (Hc[0] - h[0] * 0.45 * Dd, Hc[1] - h[1] * 0.45 * Dd)
    bas = (haut[0] - h[0] * 18, haut[1] - h[1] * 18)
    z_bas = max(4, (Hm - 5 + bas[1] - 0.9 * R["longueurFlexibleA"]) / 2)
    mitigeur("A", False)
    cyl("A", "barre", P(bx, bb), P(bx, bt), 1.1)
    for z in (bb, bt):
        cyl("A", "support de barre", P(X, z), P(bx + 0.5, z), 1.6)
    cyl("A", "curseur", P(bx, cur[1] - 2.5), P(bx, cur[1] + 2.5), 2, NOIR)
    cyl("A", "manche de la douchette", P(*bas), P(*haut), 1.7)
    cyl("A", "douchette", P(Hc[0] - n[0] * 1.3, Hc[1] - n[1] * 1.3), P(Hc[0] + n[0] * 1.3, Hc[1] + n[1] * 1.3), Dd / 2)
    flexible("A", (xm, Hm - 5), bas, z_bas)
    haut_A, avance_A = max(bt + 2, Hc[1] + Dd / 2 * abs(n[0]) + 1), max(xm + 5, Hc[0] + Dd / 2 * abs(n[1]) + 2) - X
    eau_A = Hc[1]

    # --- B : colonne de douche, pomme de tête + douchette à main
    zt, Dp = Hm + R["longueurColonne"], R["diametrePomme"]
    Pc = (xm + R["longueurBras"], zt - 3.5)
    main = (xm + 6, Hm + 42)
    mitigeur("B", True)
    cyl("B", "colonne", P(xm, Hm + 4), P(xm, zt), 1.1)
    cyl("B", "coude", P(xm, zt - 1.2), P(xm, zt + 1.2), 1.5)
    cyl("B", "bras", P(xm, zt), P(Pc[0], zt), 1.1)
    cyl("B", "support haut", P(X, zt - 18), P(xm, zt - 18), 1.5)
    cyl("B", "raccord de la pomme", P(Pc[0], zt), P(*Pc), 0.8)
    cyl("B", "pomme de tête", P(Pc[0], Pc[1] + 0.7), P(Pc[0], Pc[1] - 0.7), Dp / 2)
    cyl("B", "curseur", P(xm, main[1] - 2.5), P(xm, main[1] + 2.5), 2, NOIR)
    cyl("B", "manche de la douchette", P(main[0] - 1, main[1] - 16), P(main[0] + 1, main[1] + 4), 1.6)
    cyl("B", "douchette à main", P(main[0] + 1.6 - 0.35 * 0.9, main[1] + 8 - 0.94 * 0.9), P(main[0] + 1.6 + 0.35 * 0.9, main[1] + 8 + 0.94 * 0.9), 5.5)
    flexible("B", (xm, Hm - 5), (main[0] - 1, main[1] - 16), 40)
    haut_B, avance_B = zt + 2, Pc[0] + Dp / 2 - X

    f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".").replace(".", ",")
    options = {"titre": "Robinetterie", "defaut": "A", "choix": [
        {"cle": "A", "nom": "A · Barre haute + douchette",
         "texte": f"Option A : mitigeur sans inverseur, barre de {f(R['longueurBarre'])} cm et douchette Ø {f(Dd)} cm en haut de barre, à {f(eau_A)} cm du sol. "
                  f"Avancée {f(avance_A)} cm, haut de l'ensemble à {f(haut_A)} cm. Le jet part du mur, de biais. Position du mitigeur supposée (à mesurer)."},
        {"cle": "B", "nom": "B · Colonne",
         "texte": f"Option B : mitigeur à inverseur, colonne, bras de {f(R['longueurBras'])} cm et pomme Ø {f(Dp)} cm à {f(Pc[1])} cm du sol, plus une douchette à main. "
                  f"Avancée {f(avance_B)} cm, haut de la colonne à {f(haut_B)} cm. La pluie tombe à la verticale. Position du mitigeur supposée (à mesurer)."}]}
    c = lambda nom, v, origine, note: {"section": "robinetterie", "nom": nom, "valeur": round(v, 1), "origine": origine, "note": note}
    parametres = [
        c("mitigeur_hauteur", Hm, "projet", "Axe des deux arrivées d'eau (entraxe 15 cm). Hypothèse de la fiche"),
        c("mitigeur_distance_mur_du_fond", R["positionMitigeur"], "proxy", "Sur la cloison côté kitchenette. Supposé par la fiche : à mesurer"),
        c("A_barre_longueur", R["longueurBarre"], "projet", f"Support bas à {f(bb)} cm du sol"),
        c("A_douchette_diametre", Dd, "projet", f"Inclinée de {f(R['inclinaisonDouchette'])}° sous l'horizontale"),
        c("A_point_d_eau", eau_A, "deduit", "Hauteur du centre de la douchette, curseur en haut"),
        c("A_haut_de_l_ensemble", haut_A, "deduit", ""),
        c("A_avancee", avance_A, "deduit", "Depuis la paroi côté kitchenette"),
        c("B_colonne_au_dessus_du_mitigeur", R["longueurColonne"], "projet", "Réglable d'environ 95 à 125 selon le modèle"),
        c("B_bras", R["longueurBras"], "projet", ""),
        c("B_pomme_diametre", Dp, "projet", ""),
        c("B_point_d_eau", Pc[1], "deduit", "Hauteur de la pomme de tête"),
        c("B_haut_de_la_colonne", haut_B, "deduit", ""),
        c("B_avancee", avance_B, "deduit", "Depuis la paroi côté kitchenette, à hauteur de la pomme"),
    ]
    return {"solides": solides, "options": options, "parametres": parametres}


# ---------------------------------------------------------------- rangement : tablettes à coller sur le pan coupé
# Choix du propriétaire : 1 ou 2 tablettes à coller (type tesa Aluxx), à hauteur d'épaule, dans le « petit angle » à droite en entrant,
# c'est-à-dire sur le pan coupé, à l'opposé de la robinetterie. Rien n'est percé.
TAB = dict(largeur=26.0, profondeur=16.0, rebord=3.0, hauteurs=(120.0, 150.0))


def tablettes(D):
    """Deux emplacements au choix : P = pan coupé (retenu au départ), M = face intérieure du muret bas, à gauche de la robinetterie."""
    solides = []

    def poser(option, origine, t, n, demi):
        """Deux tablettes centrées sur « origine », le long de t, qui avancent selon n."""
        pt = lambda s_, d: [round(origine[0] + t[0] * s_ + n[0] * d, 3), round(origine[1] + t[1] * s_ + n[1] * d, 3)]
        rect = lambda s0, s1, d0, d1: [pt(s0, d0), pt(s1, d0), pt(s1, d1), pt(s0, d1)]
        w, pr, rb = demi, TAB["profondeur"], TAB["rebord"]
        for i, z in enumerate(TAB["hauteurs"]):
            nom = f"Tablette à coller {'basse' if i == 0 else 'haute'}"
            for suffixe, poly, z0, z1 in ((" (plateau)", rect(-w, w, 0, pr), z - 0.8, z), (" (rebord avant)", rect(-w, w, pr - 0.5, pr), z, z + rb),
                                          (" (rebord)", rect(-w, -w + 0.5, 0, pr), z, z + rb), (" (rebord)", rect(w - 0.5, w, 0, pr), z, z + rb),
                                          (" (platine collée)", rect(-w + 4, w - 4, 0, 0.6), z - 4, z + rb)):
                solides.append({"nom": nom + suffixe, "poly": poly, "z0": z0, "z1": z1, "couleur": ALU, "cat": "mobilier", "tex": None, "trous": [], "cuve": None,
                                "forme": None, "option": option})
        return rect(-w, w, 0, pr)

    # P : sur le pan coupé
    pan = next(o for o in D["solides"] if o["nom"] == "Pan coupé douche")["poly"]
    coin = max(pan, key=lambda q: q[0] + q[1])                      # l'angle plein, derrière le pan
    a, b = [q for q in pan if q is not coin]                          # la face visible du pan coupé
    L = math.dist(a, b)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    n = (m[0] - coin[0], m[1] - coin[1])
    ln = math.hypot(*n)
    poser("P", m, ((b[0] - a[0]) / L, (b[1] - a[1]) / L), (n[0] / ln, n[1] / ln), TAB["largeur"] / 2)

    # M : sur la face intérieure du muret bas (habillage côté WC), calées à 1 cm de la paroi côté kitchenette
    face, cote_k = _boite(D, "Douche (paroi côté WC)"), _boite(D, "Douche (paroi côté kitchenette)")
    x0 = cote_k[2] + 1
    plateau = poser("M", (x0 + TAB["largeur"] / 2, face[3]), (1, 0), (0, 1), TAB["largeur"] / 2)
    # jeu avec la porte repliée : distance du plateau au premier volet plié à fond (axe du verre), moins la demi-épaisseur du verre
    pd = porte(D)["porte"]
    H, ang = pd["charniere"], math.radians(pd["max"])
    d1 = (pd["u"][0] * math.cos(ang) + pd["n"][0] * pd["sens"] * math.sin(ang), pd["u"][1] * math.cos(ang) + pd["n"][1] * pd["sens"] * math.sin(ang))
    jeu = min(abs((q[0] - H[0]) * d1[1] - (q[1] - H[1]) * d1[0]) for q in plateau) - pd["ep"] / 2
    libre = face[2] - x0                                              # longueur de muret disponible

    f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".").replace(".", ",")
    options = {"titre": "Tablettes", "defaut": "P", "sans": "Sans tablettes", "choix": [
        {"cle": "P", "nom": "Tablettes · pan coupé",
         "texte": f"Tablettes sur le pan coupé ({f(L)} cm de large), à l'opposé de la robinetterie : loin de la porte repliée, mais du côté où arrive le jet de l'option A."},
        {"cle": "M", "nom": "Tablettes · muret bas",
         "texte": f"Tablettes sur le muret bas, à gauche de la robinetterie, derrière la porte repliée : il reste environ {f(jeu)} cm entre le plateau et le verre "
                  f"porte ouverte (sans compter une poignée), d'après des cotes non confirmées. À l'abri du jet."}]}
    c = lambda nom, v, origine, note: {"section": "rangement", "nom": nom, "valeur": round(v, 1), "origine": origine, "note": note}
    parametres = [
        c("tablette_largeur", TAB["largeur"], "proxy", "D'après le titre d'une fiche tesa Aluxx (17 × 16 × 26 cm), à vérifier sur le modèle acheté"),
        c("tablette_profondeur", TAB["profondeur"], "proxy", "Même source, à vérifier"),
        c("tablette_basse_hauteur", TAB["hauteurs"][0], "projet", "Dessus du plateau, depuis le sol"),
        c("tablette_haute_hauteur", TAB["hauteurs"][1], "projet", "Hauteur d'épaule pour une personne de 1,80 m"),
        c("P_pan_coupe_largeur_visible", L, "mesure", "Emplacement P : face du pan coupé"),
        c("M_muret_bas_longueur_libre", libre, "deduit", "Emplacement M : face intérieure du muret bas, entre la paroi côté kitchenette et le bout du muret"),
        c("M_jeu_avec_la_porte_repliee", jeu, "deduit", "Entre le coin du plateau et le verre du volet plié à 88°. Dépend de l'ouverture (non confirmée) et de la tablette (proxy)"),
    ]
    return {"solides": solides, "parametres": parametres, "options": options}


def ajouts(D):
    """Tout ce que la zone douche ajoute à la découpe : la porte, la robinetterie au choix, les tablettes à coller."""
    p, r, t = porte(D), robinetterie(D), tablettes(D)
    return {"solides": p["solides"] + r["solides"] + t["solides"], "parametres": p["parametres"] + r["parametres"] + t["parametres"],
            "porte": p["porte"], "options": [r["options"], t["options"]]}
