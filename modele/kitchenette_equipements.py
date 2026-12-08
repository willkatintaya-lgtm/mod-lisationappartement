#!/usr/bin/env python3
"""Kitchenette : les équipements retenus (plaque, évier, robinet) et le capot pliant détaillé, en solides au format de scene.json.

Repère de l'appartement (cm) : x depuis le mur de la fenêtre (le plan de travail va de x = 376, son bord avant, à 435, le mur du fond),
y depuis le mur du radiateur (la niche va de 165,5, cloison du placard, à 284, mur long), z depuis le sol.
Chaque cote porte son origine en commentaire : fiche (fiche produit), mesure, proxy (supposé), page (page « Mur de la kitchenette »).

Produits retenus (choix de Claude, 08/12, à valider par le propriétaire) :
  plaque  Electrolux LIT30230C, domino induction 2 foyers, verre noir sans cadre : 29 × 52 × 4,4 cm, découpe 27 × 49 (fiche)
  évier   Leroy Merlin « Stylo » inox 1 bac, réf. 66807615 : 46,5 × 48,5 cm, posé tourné (48,5 le long du plan) (fiche ; cuve : proxy)
  robinet Grohe Minta 32488000, bec en U pivotant : 30,9 cm de haut (fiche ; portée : proxy)
"""
import math

PLAN_Z = 89.5          # mesure : dessus du plan
PLAN_X0, PLAN_X1 = 376.0, 435.0
NICHE_Y0, NICHE_Y1 = 165.5, 284.0

# ---------------------------------------------------------------- produits
PLAQUE = dict(l=29.0, p=52.0, ep_verre=0.4, decoupe=(27.0, 49.0), corps=4.4, zones=(21.0, 14.5))       # fiche
PLAQUE_Y0 = NICHE_Y0 + 8.0                                                                            # proxy : 8 cm de la cloison, comme l'ancienne
EVIER = dict(long=48.5, prof=46.5, rebord=0.4)                                                        # fiche (posé tourné)
EVIER_Y1 = NICHE_Y1 - 8.0                                                                             # proxy : 8 cm du mur long, comme l'ancien
CUVE = dict(long=38.0, prof=34.0, h=18.0, avant=2.5)                                                  # proxy : cuve non publiée
ROBINET = dict(h=30.9, portee=20.0, r_tube=1.15)                                                      # fiche (hauteur) ; proxy (portée)

NOIR_VERRE, INOX, CHROME, NOIR = "#0e0f11", "#c9cdd0", "#e3e5e6", "#161618"


def rect(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def boite(nom, x0, y0, x1, y1, z0, z1, couleur, cat="mobilier", **k):
    return dict(nom=nom, poly=rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), z0=round(min(z0, z1), 3), z1=round(max(z0, z1), 3),
                couleur=couleur, cat=cat, tex=None, trous=[], cuve=None, forme=None, **k)


def tube(nom, a, b, r, couleur, cat="mobilier", r2=None):
    """Cylindre de a à b (points en cm)."""
    d = [b[i] - a[i] for i in range(3)]
    l = math.sqrt(sum(v * v for v in d)) or 0.01
    c = [(a[i] + b[i]) / 2 for i in range(3)]
    m = max(r, r2 or r)
    o = boite(nom, min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m, min(a[2], b[2]) - m, max(a[2], b[2]) + m, couleur, cat)
    o["forme"] = dict(type="cylindre", c=[round(v, 3) for v in c], axe=[round(v / l, 4) for v in d], r=r, r2=r2 if r2 is not None else r, l=round(l, 3))
    return o


def disque(nom, x, y, z, r, ep, couleur, axe=(0, 0, 1), cat="mobilier"):
    a = [x - axe[0] * ep / 2, y - axe[1] * ep / 2, z - axe[2] * ep / 2]
    b = [x + axe[0] * ep / 2, y + axe[1] * ep / 2, z + axe[2] * ep / 2]
    return tube(nom, a, b, r, couleur, cat)


# ---------------------------------------------------------------- plaque, évier, robinet
def plaque():
    y0, y1 = PLAQUE_Y0, PLAQUE_Y0 + PLAQUE["l"]
    xc = (PLAN_X0 + PLAN_X1) / 2
    x0, x1 = xc - PLAQUE["p"] / 2, xc + PLAQUE["p"] / 2
    z1 = PLAN_Z + PLAQUE["ep_verre"]
    dl, dp = PLAQUE["decoupe"]
    s = [boite("Vitrocéramique LIT30230C (verre noir 29 × 52)", x0, y0, x1, y1, PLAN_Z, z1, NOIR_VERRE),
         boite("Plaque : caisson sous le plan (27 × 49 × 4,4)", xc - dp / 2, (y0 + y1) / 2 - dl / 2, xc + dp / 2, (y0 + y1) / 2 + dl / 2,
               PLAN_Z - PLAQUE["corps"], PLAN_Z, "#3a3d41")]
    yc = (y0 + y1) / 2
    for nom, xz, d in (("arrière", x1 - 15.5, PLAQUE["zones"][0]), ("avant", x0 + 21.5, PLAQUE["zones"][1])):
        s.append(disque(f"Plaque : repère du foyer {nom} (Ø {d:g})", xz, yc, z1 + 0.01, d / 2, 0.02, "#7d8186"))
        s.append(disque(f"Plaque : foyer {nom}", xz, yc, z1 + 0.025, d / 2 - 0.35, 0.02, NOIR_VERRE))
    for i in range(5):    # commandes tactiles, au bord avant
        s.append(disque(f"Plaque : touche {i + 1}", x0 + 3.2, y0 + 5 + i * 4.75, z1 + 0.01, 0.55, 0.02, "#d9dcdf"))
    return s


def evier():
    y1 = EVIER_Y1
    y0 = y1 - EVIER["long"]
    xc = (PLAN_X0 + PLAN_X1) / 2
    x0, x1 = xc - EVIER["prof"] / 2, xc + EVIER["prof"] / 2
    z1 = PLAN_Z + EVIER["rebord"]
    cx0 = x0 + CUVE["avant"]
    cx1 = cx0 + CUVE["prof"]
    cy0, cy1 = (y0 + y1) / 2 - CUVE["long"] / 2, (y0 + y1) / 2 + CUVE["long"] / 2
    zb = PLAN_Z - CUVE["h"]
    e = 0.1
    s = [boite("Évier Stylo : rebord avant", x0, y0, cx0, y1, PLAN_Z, z1, INOX),
         boite("Évier Stylo : plage arrière", cx1, y0, x1, y1, PLAN_Z, z1, INOX),
         boite("Évier Stylo : rebord gauche", cx0, y0, cx1, cy0, PLAN_Z, z1, INOX),
         boite("Évier Stylo : rebord droit", cx0, cy1, cx1, y1, PLAN_Z, z1, INOX),
         boite("Évier Stylo : paroi avant", cx0, cy0, cx0 + e, cy1, zb, PLAN_Z, INOX),
         boite("Évier Stylo : paroi arrière", cx1 - e, cy0, cx1, cy1, zb, PLAN_Z, INOX),
         boite("Évier Stylo : paroi gauche", cx0, cy0, cx1, cy0 + e, zb, PLAN_Z, INOX),
         boite("Évier Stylo : paroi droite", cx0, cy1 - e, cx1, cy1, zb, PLAN_Z, INOX),
         boite("Évier Stylo : fond de cuve", cx0, cy0, cx1, cy1, zb - 0.5, zb, INOX)]
    bx, by = (cx0 + cx1) / 2, (cy0 + cy1) / 2
    s.append(disque("Bonde évier (grille)", bx, by, zb + 0.15, 4.2, 0.3, "#b9bfc4"))
    s.append(tube("Siphon évier", [bx, by, zb - 0.5], [bx, by, zb - 23.5], 4.0, "#8f9499"))   # mesure : module de 23
    cuve = rect(cx0, cy0, cx1, cy1)
    return s, cuve, (cx1, x1, (y0 + y1) / 2)


def robinet(plage):
    """Grohe Minta à bec en U, sur la plage arrière de l'évier, au milieu."""
    cx1, x1, yc = plage
    xr = (cx1 + x1) / 2
    z0 = PLAN_Z + EVIER["rebord"]
    h, R, r = ROBINET["h"], ROBINET["portee"] / 2, ROBINET["r_tube"]
    s = [tube("Robinet Minta : embase", [xr, yc, z0], [xr, yc, z0 + 1.2], 2.7, CHROME),
         tube("Robinet Minta : corps", [xr, yc, z0 + 1.2], [xr, yc, z0 + 13.5], 2.35, CHROME),
         tube("Robinet Minta : manette", [xr, yc + 2.2, z0 + 11], [xr - 1.5, yc + 8.5, z0 + 12.5], 0.75, CHROME, r2=0.6)]
    zh = z0 + h - R - r                      # centre de l'arc du bec
    s.append(tube("Robinet Minta : bec (montée)", [xr, yc, z0 + 13.5], [xr, yc, zh], r, CHROME))
    pts = [(xr - R + R * math.cos(math.pi * i / 10), zh + R * math.sin(math.pi * i / 10)) for i in range(11)]
    for i in range(10):
        (xa, za), (xb, zb) = pts[i], pts[i + 1]
        s.append(tube(f"Robinet Minta : bec (arc {i + 1})", [xa, yc, za], [xb, yc, zb], r, CHROME))
    xs = xr - 2 * R
    s.append(tube("Robinet Minta : bec (descente)", [xs, yc, zh], [xs, yc, zh - 6.5], r, CHROME))
    s.append(tube("Robinet Minta : mousseur", [xs, yc, zh - 6.5], [xs, yc, zh - 7.6], r * 1.05, "#9aa0a6"))
    return s


def equipements(Z):
    """Retire de la zone l'ancienne plaque, l'ancien évier et le robinet ; pose les nouveaux ; met à jour les découpes du plan."""
    vieux = ("Plaque de cuisson", "Foyer", "Pastille", "Manette", "Voyant", "Évier", "Bonde", "Siphon", "Robinet")
    Z["solides"] = [o for o in Z["solides"] if not (o["cat"] == "mobilier" and o["nom"].startswith(vieux))]
    ev, cuve, plage = evier()
    for o in Z["solides"]:
        if o["nom"] in ("Plan de travail", "Meuble sous évier (partie haute)", "Meuble sous évier"):
            o["trous"] = [cuve]
    Z["solides"] += plaque() + ev + robinet(plage)
    return cuve


# ---------------------------------------------------------------- capot pliant détaillé (cotes de la page « Mur de la kitchenette »)
# Repère de cette page : x le long du mur, y vers le haut, z depuis le mur. Ici : y = 127,25 − x_page, X = 375 − z_page.
YP = lambda xp: 127.25 - xp
XP = lambda zp: 375.0 - zp
BOIS, BOIS_CHANT, CP, ACIER, SOMBRE = "#e3cfa6", "#d4bd8f", "#dcc8a0", "#9aa0a6", "#2b2d30"


def bp(nom, xa, xb, ya, yb, za, zb, couleur, cat="agencement"):
    """Boîte donnée dans le repère de la page."""
    return boite(nom, XP(zb), YP(xb), XP(za), YP(xa), ya, yb, couleur, cat)


def tp(nom, a, b, r, couleur, cat="agencement"):
    conv = lambda p: [XP(p[2]), YP(p[0]), p[1]]
    return tube(nom, conv(a), conv(b), r, couleur, cat)


def capot_detail(etat):
    """Version A (sans rallonge), avec panneau mural. etat : 'ferme' ou 'cuisson'."""
    PX0, PX1 = -38.0, 48.5
    Y0 = 143.0; T0 = Y0 - 1.8; yT = Y0 + 32
    PZ0, PZ1, ZH, ZFo = 2.0, 3.8, 5.9, 45.0
    BW = 66.6                     # 74 − 10 % (demande du 08/12), centré sur le petit mur (axe x_page = 5,25)
    BX0, BX1 = 5.25 - BW / 2, 5.25 + BW / 2
    BC = (BX0 + BX1) / 2
    s = []
    # panneau mural, découpé autour de la prise
    for xa, xb, ya, yb in ((PX0, -35, 36, 211.5), (-25, PX1, 36, 211.5), (-35, -25, 36, 99), (-35, -25, 115, 211.5)):
        s.append(bp("Panneau mural (contreplaqué 18)", xa, xb, ya, yb, PZ0, PZ1, BOIS))
    for xa, xb in ((PX0 + 4, PX0 + 8), (PX1 - 8, PX1 - 4)):
        s.append(bp("Tasseau du panneau", xa, xb, 36, 211.5, 0, PZ0, BOIS_CHANT))
    s.append(bp("Prise murale (estimée)", -33.5, -26.5, 100.5, 113.5, 0, 1.1, "#f5f1e6"))
    s.append(bp("Fiche du four, sortie vers le haut", -33, -27, 103.5, 110.5, 1.1, 4.2, SOMBRE))
    # caisson
    s.append(bp("Tablette du four", BX0, BX1, T0, Y0, PZ1, ZFo - 1.8, BOIS))
    s.append(bp("Joue gauche", BX0, BX0 + 1.8, Y0, yT, PZ1, ZFo - 1.8, BOIS))
    s.append(bp("Joue droite", BX1 - 1.8, BX1, Y0, yT, PZ1, ZFo - 1.8, BOIS))
    s.append(bp("Bande fixe", BX0, BX1, yT, yT + 1.8, PZ1, ZH, BOIS))
    s.append(tp("Charnière piano (côté mur)", [BX0 + 3, yT + 1.8, ZH], [BX1 - 3, yT + 1.8, ZH], 0.35, ACIER))
    for xj, sens in ((BX0, -1), (BX1, 1)):           # 3 × 6 trous d'aération par joue
        for i in range(3):
            for j in range(6):
                s.append(tp("Trou d'aération", [xj + sens * 0.05, Y0 + 7 + i * 8, 11 + j * 5.4], [xj + sens * (-0.35), Y0 + 7 + i * 8, 11 + j * 5.4],
                            0.65, "#1b1c1e"))
    # four Optimo 19 L
    fx0, fx1, fz0 = BC - 23.1, BC + 23.1, 8.2
    s.append(bp("Mini-four Optimo 19 L (46,2 × 27,9 × 31,8)", fx0, fx1, Y0, Y0 + 27.9, fz0, fz0 + 31.8, "#3b3f44", "mobilier"))
    s.append(bp("Mini-four : vitre", fx0 + 3, fx1 - 11, Y0 + 4, Y0 + 23, fz0 + 31.8, fz0 + 32, "#15171a", "mobilier"))
    s.append(bp("Mini-four : poignée", fx0 + 3, fx1 - 11, Y0 + 24, Y0 + 25.5, fz0 + 32, fz0 + 34.2, ACIER, "mobilier"))
    for dy in (21, 14, 7):
        s.append(tp("Mini-four : bouton", [fx1 - 5.5, Y0 + dy, fz0 + 31.8], [fx1 - 5.5, Y0 + dy, fz0 + 33], 1.8, ACIER, "mobilier"))
    # capot (contreplaqué 12 : 1,2 ; la page dessine 1,8)
    L = ZFo - ZH
    if etat == "ferme":
        s.append(bp("Capot : dessus", BX0, BX1, yT, yT + 1.8, ZH, ZFo, BOIS))
        s.append(bp("Capot : façade", BX0, BX1, Y0 - 1.8, yT, ZFo - 1.8, ZFo, BOIS))
        s.append(tp("Charnière piano (arête avant)", [BX0 + 3, yT + 1.8, ZFo], [BX1 - 3, yT + 1.8, ZFo], 0.35, ACIER))
        s.append(bp("Capot : prise de main", BC - 10, BC + 10, Y0 - 1.8, Y0 - 0.6, ZFo, ZFo + 1.4, ACIER))
        bout = lambda x: [x, yT, ZH + 14]
    else:
        h0 = yT + 1.8
        s.append(bp("Capot relevé : dessus", BX0, BX1, h0, h0 + L, ZH, ZH + 1.8, BOIS))
        s.append(bp("Capot relevé : façade repliée", BX0, BX1, h0 + L - 32 - 1.8, h0 + L, ZH + 1.8, ZH + 3.6, BOIS))
        s.append(tp("Charnière piano (arête avant)", [BX0 + 3, h0 + L, ZH + 1.8], [BX1 - 3, h0 + L, ZH + 1.8], 0.35, ACIER))
        bout = lambda x: [x, h0 + 14, ZH + 1.8]
    for x in (BX0 + 2.6, BX1 - 2.6):                 # vérins à gaz
        s.append(tp("Vérin à gaz", [x, Y0 + 13, 14], bout(x), 0.7, ACIER))
    # table « plaid roulé » (page references/plaid_roule.html) : plateau 60 × 58 × 2,9 aux angles rayon 10, feutre de laine 3 mm
    # bleu nuit qui déborde de 0,5, bande et sangles de cuir, consoles à 36 cm d'entraxe
    th, dep, zw, R, t, ov, za, bw = 2.9, 58.0, PZ1, 10.0, 0.3, 0.5, 1.0, 2.2
    pz = zw + 2.9
    FEUTRE, CUIR, LAITON = "#2e4a6b", "#9a5a2c", "#b8913a"
    for dx in (-18, 18):
        s.append(bp("Console rabattable (partie fixe)", BC + dx - 1.5, BC + dx + 1.5, PLAN_Z - th - 17, PLAN_Z - th, zw, pz, "#b9bec4"))
    if etat == "cuisson":
        def arrondi(h, d, r, o, n=6):
            pts = []
            for cx, cz, a0 in ((h - r, r, -90), (h - r, d - r, 0), (-h + r, d - r, 90), (-h + r, r, 180)):
                for k in range(n + 1):
                    a = math.radians(a0 + 90 * k / n)
                    pts.append((cx + (r + o) * math.cos(a), cz + (r + o) * math.sin(a)))
            return pts
        poly = [[round(XP(pz + zp), 3), round(YP(BC + xp), 3)] for xp, zp in arrondi(30, dep, R, 0)]
        s.append(dict(boite("Table ouverte (60 × 58 × 2,9, angles rayon 10)", 0, 0, 1, 1, PLAN_Z - th, PLAN_Z, "#d0aa7a", "agencement"), poly=poly))
        for dx in (-18, 18):
            s.append(bp("Console rabattable (bras)", BC + dx - 1.4, BC + dx + 1.4, PLAN_Z - th - 2.2, PLAN_Z - th, pz, pz + 36, "#b9bec4"))
        yb = PLAN_Z + t
        s.append(bp("Plaid : bande de cuir vissée", BC - 24, BC + 24, yb, yb + 0.3, pz + za, pz + za + bw, CUIR))
        r0 = 2.7
        zc, yc = pz + za + bw + 0.15 + r0 + t / 2, PLAN_Z + t / 2 + r0
        s.append(tp("Plaid roulé (feutre de laine 3 mm, Ø 5,7)", [BC - 27, yc, zc], [BC + 27, yc, zc], r0 + t / 2, FEUTRE))
        for dx in (-13, 13):            # sangle : derrière le rouleau, par-dessus, et fermée sur une pression du plateau
            arc = [(zc + (r0 + 0.5) * math.cos(math.radians(a)), yc + (r0 + 0.5) * math.sin(math.radians(a))) for a in range(180, -50, -23)]
            pts = [(pz + za + bw, yb + 0.3)] + arc + [(zc + r0 + 1.2, PLAN_Z + 0.15)]
            for (za_, ya_), (zb_, yb_) in zip(pts, pts[1:]):
                s.append(tp("Plaid : sangle de cuir", [BC + dx, ya_, za_], [BC + dx, yb_, zb_], 0.35, CUIR))
            s.append(tp("Plaid : pression laiton", [BC + dx, PLAN_Z, zc + r0 + 1.2], [BC + dx, PLAN_Z + 0.25, zc + r0 + 1.2], 0.75, LAITON))
        s.append(bp("Plaid : languette de cuir", BC - 1.6, BC + 1.6, PLAN_Z - 2.0, PLAN_Z - 1.7, pz + dep - 1.5, pz + dep + 3.6, CUIR))
    else:
        s.append(bp("Table repliée (60 × 58 × 2,9)", BC - 30, BC + 30, PLAN_Z - th - dep, PLAN_Z - th, pz, pz + th, "#d0aa7a"))
        s.append(bp("Plaid déroulé, qui pend devant la table", BC - 30 - ov, BC + 30 + ov, PLAN_Z - th - dep - ov, PLAN_Z - th - za,
                    pz + th, pz + th + t, FEUTRE))
        s.append(bp("Plaid : bande de cuir vissée", BC - 24, BC + 24, PLAN_Z - th - za - bw, PLAN_Z - th - za, pz + th + t, pz + th + t + 0.3, CUIR))
        for dx in (-13, 13):
            s.append(bp("Plaid : sangle de cuir (pend)", BC + dx - 1.1, BC + dx + 1.1, PLAN_Z - th - za - bw - 22, PLAN_Z - th - za - bw,
                        pz + th + t, pz + th + t + 0.25, CUIR))
        s.append(bp("Plaid : languette de cuir", BC - 1.6, BC + 1.6, PLAN_Z - th - dep - 3.6, PLAN_Z - th - dep + 1.5, pz + th + t, pz + th + t + 0.3, CUIR))
        for dx in (-18, 18):
            s.append(bp("Console rabattable (bras replié)", BC + dx - 1.4, BC + dx + 1.4, PLAN_Z - th - 36, PLAN_Z - th, pz - 2.2, pz, "#b9bec4"))
    return s


# ---------------------------------------------------------------- vers la page « Mur de la kitchenette » (three.js, son repère)
def vers_js(solides):
    """Code three.js qui dessine ces solides dans la page détaillée (boîtes et cylindres, matières simples)."""
    lignes = []
    for o in solides:
        mat = f"M(0x{o['couleur'][1:]})"
        if "Robinet" in o["nom"] or "Évier" in o["nom"] or "Bonde" in o["nom"]:
            mat = "mInox"
        if o.get("forme"):
            f = o["forme"]
            a = [f["c"][i] - f["axe"][i] * f["l"] / 2 for i in range(3)]
            b = [f["c"][i] + f["axe"][i] * f["l"] / 2 for i in range(3)]
            v = lambda p: f"new THREE.Vector3({127.25 - p[1]:.3f},{p[2]:.3f},{375 - p[0]:.3f})"
            lignes.append(f"{{const m=new THREE.Mesh(new THREE.CylinderGeometry({f['r2']},{f['r']},1,24),{mat});sc.add(m);bar(m,{v(a)},{v(b)})}}")
        else:
            xs, ys = [p[0] for p in o["poly"]], [p[1] for p in o["poly"]]
            lignes.append(f"B({127.25 - max(ys):.3f},{127.25 - min(ys):.3f},{o['z0']},{o['z1']},{375 - max(xs):.3f},{375 - min(xs):.3f},{mat});")
    return "\n".join(lignes)
