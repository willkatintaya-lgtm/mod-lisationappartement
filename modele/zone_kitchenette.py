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
import kitchenette_equipements as KE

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


# ------------------------------------------------------------------ capot pliant (option retenue avec une autre session, page « Mur de la kitchenette »)
# Repère de cette page : x le long du mur (kitchenette à gauche), y vers le haut, z depuis le mur. Ici : y = 127,25 − x, X = 375 − z.
# Repris tel quel : version A (sans rallonge), avec panneau mural. Four Moulinex Optimo 19 L : 46,2 × 27,9 × 31,8 (fiche produit).
CP = dict(bx0=5.25 - 33.3, bw=66.6, y0=143.0, h=32.0, prof=45.0, panneau=(2.0, 3.8, 36.0, 211.5), table=(60.0, 58.0, 2.6), four=(46.2, 27.9, 31.8, 8.2))
yy = lambda x: 127.25 - x
XX = lambda zz: X_MUR - zz


def capot(etat):
    """etat : 'ferme' (capot fermé, table repliée) ou 'cuisson' (capot relevé contre le mur, table ouverte)."""
    b = []
    add = lambda nom, poly, z0, z1, c="#e3cfa6": b.append(dict(nom=nom, poly=poly, z0=round(z0, 2), z1=round(z1, 2), couleur=c))
    bx0, bx1 = CP["bx0"], CP["bx0"] + CP["bw"]
    ya, yb = yy(bx1), yy(bx0)                                   # 91,25 → 165,25
    pz0, pz1, ph0, ph1 = CP["panneau"]
    add("Panneau mural (contreplaqué)", rect(XX(pz1), yy(48.5), XX(pz0), yb), ph0, ph1)
    t0, yt = CP["y0"], CP["y0"] + CP["h"]
    add("Tablette du four", rect(XX(CP["prof"]), ya, XX(pz1), yb), t0 - 1.8, t0)
    add("Joue gauche", rect(XX(CP["prof"]), yb - 1.8, XX(pz1), yb), t0, yt)
    add("Joue droite", rect(XX(CP["prof"]), ya, XX(pz1), ya + 1.8), t0, yt)
    add("Bande fixe (charnière du capot)", rect(XX(5.9), ya, XX(pz1), yb), yt, yt + 1.8)
    fl, fh, fp, foz = CP["four"]
    yc = (ya + yb) / 2
    add("Mini-four Optimo 19 L (46,2 × 27,9 × 31,8)", rect(XX(foz + fp), yc - fl / 2, XX(foz), yc + fl / 2), t0, t0 + fh, "#c9cdd1")
    add("Mini-four : vitre", rect(XX(foz + fp) - 0.3, yc - fl / 2 + 11, XX(foz + fp), yc + fl / 2 - 3), t0 + 4, t0 + 23, "#2b2f33")
    if etat == "ferme":
        add("Capot fermé : dessus", rect(XX(CP["prof"]), ya, XX(5.9), yb), yt, yt + 1.8)
        add("Capot fermé : façade", rect(XX(CP["prof"]) - 1.8, ya, XX(CP["prof"]), yb), t0 - 1.8, yt + 1.8)
    else:   # dessus relevé contre le mur, façade repliée dessus
        L = CP["prof"] - 5.9
        add("Capot relevé contre le mur", rect(XX(5.9 + 3.6), ya, XX(5.9), yb), yt + 1.8, yt + 1.8 + L)
    tl, tp, te = CP["table"]
    ty0, ty1 = yy(bx0 + CP["bw"] / 2 + tl / 2), yy(bx0 + CP["bw"] / 2 - tl / 2)
    if etat == "ferme":
        add("Table repliée (60 × 58)", rect(XX(pz1 + 2.9 + te), ty0, XX(pz1 + 2.9), ty1), 89.5 - tp, 89.5, "#c9a578")
    else:
        add("Table ouverte (60 × 58, dessus à 89,5)", rect(XX(pz1 + 2.9 + tp), ty0, XX(pz1 + 2.9), ty1), 89.5 - te, 89.5, "#c9a578")
    for dy in (-22, 22):
        yb_ = (ty0 + ty1) / 2 + dy
        add("Console Häfele", rect(XX(pz1 + 2.9), yb_ - 1.4, XX(pz1), yb_ + 1.4), 89.5 - te - 17, 89.5 - te, "#8a8f94")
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
    add("Porte (poignée)", rect(x0 - 1.6, y1 - 7.2, x0, y1 - 6), HAUT_Z0 + 3, HAUT_Z0 + 15, POIGNEE)   # barre verticale, comme les rangements du projet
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


DETAIL = "references/mur_kitchenette_capot_pliant.html"
FUSION = "kitchenette.html"     # LA page de la kitchenette, celle qu'on publie


PLAID_JS = r"""/* table « plaid roulé » (references/plaid_roule.html), ajoutée par modele/zone_kitchenette.py */
function tablePlaid(p,{zw,brk,tx}){const TH=2.9,HW=30,DEP=58,R=10,T=.3,OV=.5,ZA=1,BW=2.2,R0=2.7;
 const mFeutre=M(0x2e4a6b),mCuir=M(0x9a5a2c),mLaiton=M(0xb8913a),mBois=M(0xd0aa7a);
 const pv=new THREE.Group();pv.position.set(tx,89.5-TH,zw+2.9);p.add(pv);
 const ol=(h,d,r,o)=>{const s=new THREE.Shape(),Q=r+o;s.moveTo(-h+r,-o);s.lineTo(h-r,-o);s.absarc(h-r,r,Q,-Math.PI/2,0,false);s.lineTo(h+o,d-r);s.absarc(h-r,d-r,Q,0,Math.PI/2,false);s.lineTo(-h+r,d+o);s.absarc(-h+r,d-r,Q,Math.PI/2,Math.PI,false);s.lineTo(-h-o,r);s.absarc(-h+r,r,Q,Math.PI,1.5*Math.PI,false);return s};
 const plaque=(h,d,r,o,ep,y,m)=>{const g=new THREE.ExtrudeGeometry(ol(h,d,r,o),{depth:ep,bevelEnabled:false,curveSegments:24});g.rotateX(Math.PI/2);g.translate(0,y,0);const k=new THREE.Mesh(g,m);pv.add(k);return k};
 plaque(HW,DEP,R,0,TH,TH,mBois);
 [-18,18].forEach(x=>{B(tx+x-1.5,tx+x+1.5,89.5-TH-17,89.5-TH,zw,zw+2.9,brk,p);B(x-1.4,x+1.4,-2.2,0,0,36,brk,pv)});
 B(-24,24,TH+T,TH+T+.3,ZA,ZA+BW,mCuir,pv);[-22,-13,0,13,22].forEach(x=>C(x,TH+T+.34,ZA+BW/2,.42,.12,'y',mLaiton,pv));
 B(-1.6,1.6,.9,1.2,DEP-1.5,DEP+3.6,mCuir,pv);
 const plat=new THREE.Group(),roule=new THREE.Group();pv.add(plat,roule);
 {const g=new THREE.ExtrudeGeometry(ol(HW,DEP-ZA,R,OV),{depth:T,bevelEnabled:false,curveSegments:24});g.rotateX(Math.PI/2);g.translate(0,TH+T,ZA);plat.add(new THREE.Mesh(g,mFeutre))}
 [-13,13].forEach(x=>B(x-1.1,x+1.1,TH+T,TH+T+.25,ZA+BW,ZA+BW+22,mCuir,plat));
 const zc=ZA+BW+.15+R0+T/2,yc=TH+T/2+R0;C(0,yc,zc,R0+T/2,54,'x',mFeutre,roule);C(0,yc,zc,.5,56,'x',M(0xc9a26b),roule);
 [-13,13].forEach(x=>{const pts=[new THREE.Vector3(x,TH+T+.3,ZA+BW)];for(let a=180;a>=-45;a-=15)pts.push(new THREE.Vector3(x,yc+(R0+.5)*Math.sin(a*Math.PI/180),zc+(R0+.5)*Math.cos(a*Math.PI/180)));pts.push(new THREE.Vector3(x,TH+.15,zc+R0+1.2));
  roule.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),60,.35,8,false),mCuir));C(x,TH+.1,zc+R0+1.2,.75,.2,'y',mLaiton,roule)});
 pv.userData.plaid=t=>{const f=t>.2;plat.visible=f;roule.visible=!f};pv.userData.plaid(0);
 tables.push(pv);return pv}
"""


def page_fusionnee(Z, cuve):
    """La page de travail du capot pliant (reçue), plus le rangement au-dessus du meuble haut, côté droit.
    Repère de cette page : x = 127,25 − y, hauteur = z, profondeur = 375 − x (négative dans la niche)."""
    p = (DOSSIER / DETAIL).read_text()
    # plaque, évier et robinet retenus à la place des anciens ; plan et meuble bas découpés autour de la cuve
    neufs = [o for o in Z["solides"] if o["nom"].startswith(("Vitrocéramique", "Plaque :", "Évier Stylo", "Bonde", "Robinet Minta"))]
    xs, ys = [q[0] for q in cuve], [q[1] for q in cuve]
    a0, a1, c0, c1 = 127.25 - max(ys), 127.25 - min(ys), 375 - max(xs), 375 - min(xs)        # cuve dans le repère de la page
    def autour(x0, x1, y0, y1, z0, z1, m):
        return (f"B({x0},{a0},{y0},{y1},{z0},{z1},{m});B({a1},{x1},{y0},{y1},{z0},{z1},{m});"
                f"B({a0},{a1},{y0},{y1},{z0},{c0},{m});B({a0},{a1},{y0},{y1},{c1},{z1},{m});")
    rempl = {"B(-156.75,-38.25,86.6,89.5,-59,0,mWhite);": autour(-156.75, -38.25, 86.6, 89.5, -59, 0, "mWhite"),
             "B(-156.75,-38.25,0,86.6,-58,-1,mCab);": f"B(-156.75,-38.25,0,{PLAN - 18.5},-58,-1,mCab);" + autour(-156.75, -38.25, PLAN - 18.5, 86.6, -58, -1, "mCab"),
             "B(-148.75,-101.75,89.4,89.6,-51,-7.5,M(0xc8ccd0));": "/* évier, robinet et plaque retenus (modele/kitchenette_equipements.py) */\n" + KE.vers_js(neufs) + "\n",
             "B(-75,-46.25,89.5,89.8,-55,-4,mDark);": ""}
    for a, b in rempl.items():
        assert p.count(a) == 1, a
        p = p.replace(a, b)
    # table « plaid roulé » à la place de la table nue (pour la table de 58 cm du capot pliant)
    plaid_js = (PLAID_JS + "function table(p,o){if(o.dep===58)return tablePlaid(p,o);return table0(p,o)}\n")
    cle = "function table(p,{zw,top,topEdge,brk,th,dep,tx}){"
    assert p.count(cle) == 1
    p = p.replace(cle, plaid_js + cle.replace("function table(", "function table0("))
    cle = "tables.forEach(pv=>pv.rotation.x=t)"
    assert p.count(cle) == 1
    p = p.replace(cle, "tables.forEach(pv=>{pv.rotation.x=t;if(pv.userData.plaid)pv.userData.plaid(t)})")
    px = lambda y: round(127.25 - y, 2)
    pz = lambda x: round(X_MUR - x, 2)
    x0, x1 = px(RH_Y1), px(Y_NICHE)
    zf, zd = pz(435.0 - RH_PROF + 1.9), pz(435.0 - RH_PROF)
    js = (f"/* rangement au-dessus du meuble haut, côté droit (ajouté par modele/zone_kitchenette.py) */\n"
          f"B({x0},{x1},{HAUT_Z0},{HAUT_Z1},-60,{zf},mCab);B({x0},{x1},{HAUT_Z0},{HAUT_Z1},{zf},{zd},mWhite);"
          f"B({x0}+0.15,{x1}-0.15,{HAUT_Z0}-0.3,{HAUT_Z0},{zf},{zd},mDark);B({x0}+8,{x1}-8,{HAUT_Z0}+2,{HAUT_Z0}+3.5,{zd},{zd}+1.6,mSteel);\n")
    cle = "/* prise murale"
    assert p.count(cle) == 1
    p = p.replace(cle, js + cle)
    ligne = ("<tr><td>Rangement au-dessus du meuble haut</td><td>Côté droit seulement : de la cloison du placard jusqu'à 15 cm de la bouche "
             f"d'aération ({fr(round(RH_Y1 - Y_NICHE, 1))} × {fr(round(HAUT_Z1 - HAUT_Z0, 1))} cm de façade), {RH_PROF} cm de profondeur comme le meuble haut, porte relevable. "
             "Rien côté ventilation</td><td>La bouche doit rester dégagée ; à gauche il ne resterait qu'environ 15 cm. "
             "À relever : hauteur réelle sous plafond au-dessus du meuble haut (48,5 dans le modèle, « 56 » dicté), position de la bouche</td></tr>\n"
             "   <tr><td>Plaque de cuisson</td><td>Electrolux LIT30230C : domino induction 2 foyers, verre noir sans cadre, 29 × 52 × 4,4 cm, découpe 27 × 49, "
             "à 8 cm de la cloison (position estimée)</td><td>Moderne, verre qui chauffe peu, recouvre l'ancienne plaque (51 × 28,8). À vérifier : notice (installation "
             "au-dessus du réfrigérateur), place sous le plan (4,4 cm), ligne électrique, câble sans prise</td></tr>\n"
             "   <tr><td>Évier</td><td>Leroy Merlin « Stylo », inox, 1 bac, 46,5 × 48,5 cm (réf. 66807615, ≈ 90 €), posé tourné : 48,5 le long du plan</td>"
             "<td>Couvre l'ancien rebord (47 × 43,5) dans les deux sens. À vérifier : découpe exacte, profondeur de cuve (18 supposée), trou de robinet</td></tr>\n"
             "   <tr><td>Table rabattable</td><td>Le « plaid roulé » : plateau 60 × 58 × 2,9 aux angles arrondis (rayon 10), feutre de laine 3 mm bleu nuit qui pend devant la table repliée, "
             "roulé contre le mur et tenu par deux sangles de cuir pour cuisiner ; consoles à 36 cm d'entraxe</td><td>Table repliée, on ne voit que la laine. "
             "Étude complète : <a href=\"references/plaid_roule.html\" target=\"_blank\" rel=\"noopener\">Le plaid roulé</a></td></tr>\n"
             "   <tr><td>Robinet</td><td>Grohe Minta 32488000, bec en U pivotant, 30,9 cm de haut, sur la plage arrière de l'évier</td>"
             "<td>Lignes épurées ; passe sous le meuble haut (61,5 cm au-dessus du plan). Portée du bec supposée 20 cm</td></tr>\n   ")
    cle = "<tr><td>Four</td><td>Posé, jamais encastré"
    assert p.count(cle) == 1
    p = p.replace(cle, ligne + cle)
    p = p.replace("<title>Mur de la kitchenette</title>", "<title>Kitchenette</title>")
    # caisson du four réduit de 10 % (66,6 au lieu de 74) et centré sur le petit mur, table centrée dessous (demande du 08/12)
    cle = "BX0=PX0,BX1=PX0+74,BC=(BX0+BX1)/2,BW=74;"
    assert p.count(cle) == 1
    p = p.replace(cle, "BW=66.6,BX0=CX-BW/2,BX1=CX+BW/2,BC=CX;")
    for a_, b_ in (("74 × 45 cm, collé à gauche", "66,6 × 45 cm, centré sur le petit mur"), ("74 cm de large, collé à gauche, dans la continuité des meubles hauts",
                   "66,6 cm de large (74 réduit de 10 %), centré sur le petit mur, table centrée dessous"), ("74 × 45 cm, de", "66,6 × 45 cm, de"),
                   ("≈ 13 cm, côté porte", "≈ 10 cm de chaque côté"), ("Mur libre à droite", "Mur libre"),
                   ("= 73,8 → caisson de 74 cm.", "= 73,8 → caisson de 74 cm ; ramené à 66,6 cm (− 10 %) à la demande, sans revoir l'air autour du four.")):
        p = p.replace(a_, b_)
    # rendus Blender (rendu_blender.py --zone kitchenette, puis --option capot_cuisson), en JPEG pour la page
    from PIL import Image
    rendus = [("plan_travail", "Plan de travail : évier Stylo, robinet Grohe Minta, plaque Electrolux LIT30230C"), ("ensemble", "Vue d'ensemble · capot fermé"), ("ensemble_cuisson", "Vue d'ensemble · cuisson, table ouverte"),
              ("mur_capot", "Le mur du four · fermé"), ("mur_capot_cuisson", "Le mur du four · cuisson"), ("table", "La table « plaid roulé » · repliée"), ("table_cuisson", "La table « plaid roulé » · ouverte, plaid roulé et sanglé"),
              ("rangement_haut", "Rangement au-dessus du meuble haut, à droite de la bouche")]
    rendus = [(n, t) for n, t in rendus if (DOSSIER / "rendus" / f"{n}.png").exists()]
    if rendus:
        (DOSSIER / "rendus_web").mkdir(exist_ok=True)
        for n, _ in rendus:
            Image.open(DOSSIER / "rendus" / f"{n}.png").convert("RGB").save(DOSSIER / "rendus_web" / f"{n}.jpg", quality=86)
        cartes = "".join(f'<figure style="margin:0"><a href="rendus_web/{n}.jpg" target="_blank" rel="noopener"><img src="rendus_web/{n}.jpg" alt="{t}" '
                         f'style="width:100%;height:auto;display:block;border-radius:6px;background:#111"></a><figcaption style="font-size:13px;margin-top:4px">{t}</figcaption></figure>'
                         for n, t in rendus)
        bloc = ('<section class="band" id="rendus" style="padding-top:0"><div class="wrap"><h3>Rendus Blender</h3>'
                '<p style="margin:0 0 10px">Lumière et matières calculées dans Blender (Cycles), avec les cotes de la maquette. Capot, table, plaque, '
                'évier et robinet y sont aux cotes de leurs fiches ; ce qui n\'est pas publié (cuve, portée du bec, position le long du plan) est supposé.</p>'
                f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px">{cartes}</div></div></section>\n')
        cle = '<section class="band" id="decisions"'
        assert p.count(cle) == 1
        p = p.replace(cle, bloc + cle).replace('<a href="#decisions">Décisions</a>', '<a href="#rendus">Rendus</a><a href="#decisions">Décisions</a>')
    (DOSSIER / FUSION).write_text(p)


def avec_detail(page):
    """Insère la page détaillée du capot pliant (mécanisme animé, matériel, règles) au-dessus des fiches."""
    bloc = f"""<section class="cadre" style="display:flex;flex-direction:column">
    <div class="barre" style="justify-content:space-between"><h2 style="margin:0">Mur de la kitchenette : le capot pliant, en détail</h2>
      <a href="{DETAIL}" target="_blank" rel="noopener">Ouvrir en grand</a></div>
    <p class="sous" style="padding:8px 12px 0">La page de travail complète : mécanisme animé, variantes, matériel, règles du four. La maquette 3D au-dessus n'en montre que les volumes, pour les situer dans la zone.</p>
    <iframe src="{DETAIL}" title="Mur de la kitchenette, capot pliant" loading="lazy" style="width:100%;height:min(88vh,980px);border:0;display:block"></iframe>
  </section>
  """
    cle = '<section class="fiches">'
    assert page.count(cle) == 1
    return page.replace(cle, bloc + cle)


def ajuster(Z):
    """La zone découpée par zones.py, complétée par ce qui est retenu pour la kitchenette. Rend la zone et la cuve de l'évier.
    Sert à la page de la zone (main) et à la maquette complète (modele/integrer_zones.py)."""
    Z["solides"] += placard()
    cuve = KE.equipements(Z)            # plaque, évier et robinet retenus, à la place des anciens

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
    ucf, bcf = unite("capot_ferme", "Colonne du mini-four", "Capot pliant · fermé (retenu)",
                     "Option retenue avec l'autre session (page « Mur de la kitchenette ») : Optimo 19 L posé à 143 cm dos au mur, caisson 66,6 × 45, "
                     "capot qui le cache entièrement. Caisson 66,6 cm, centré sur le petit mur, table centrée dessous. Table 60 × 58 repliée. Version A (sans rallonge), avec panneau mural.", KE.capot_detail("ferme"), True, 31.5)
    ucc, bcc = unite("capot_cuisson", "Colonne du mini-four", "Capot pliant · cuisson",
                     "Même meuble pendant la cuisson : capot relevé contre le mur, rien au-dessus du four, table ouverte à 89,5 cm (58 cm de profondeur).",
                     KE.capot_detail("cuisson"), False, 86.9)
    for u in (ucf, ucc):
        u["o"], u["lg"], u["prof"] = [X_MUR, yy(CP["bx0"] + CP["bw"])], CP["bw"], CP["prof"]
    ucc["defaut"], ucc["suffixe"] = False, "cuisson"        # Blender : rendu_blender.py --option capot_cuisson
    for u in (ub,):
        u["retenu"] = False
    for u, boites in ((ucf, bcf), (ucc, bcc), (ub, bb), (ua, ba), (uc1, bc1), (uc2, bc2)):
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
    # seules les options retenues restent dans la page ; les anciennes (colonnes, encastré) sont dans l'historique git
    Z["agencement"] = [ucf, ucc, urh]
    garde = {u["cle"] for u in Z["agencement"]}
    Z["solides"] = [o for o in Z["solides"] if o["cat"] != "agencement" or o["groupe"] in garde]
    Z["solides"] = [dict(o, masque_si=None) if o.get("masque_si") else o for o in Z["solides"]]

    passage = round(Y0 - Y_PORTE, 1)
    Z["zone"]["ag_titre"] = "Ce qui est retenu"
    Z["zone"]["ag_texte"] = ("Capot pliant avec le mini-four Optimo 19 L et la table rabattable ; rangement au-dessus du meuble haut, côté droit.")
    Z["zone"]["ag_notes"] = [
        "Capot pliant et table : tirés de la page détaillée (kitchenette.html). Table dépliée jusqu'à 61 cm du mur, caisson à 45 cm.",
        f"Rangement du haut : {fr(round(RH_Y1 - Y_NICHE, 1))} × {fr(round(HAUT_Z1 - HAUT_Z0, 1))} cm de façade, 15 cm avant la bouche. "
        f"<span class=\"etroit\">À relever : hauteur au-dessus du meuble haut (48,5 dans le modèle, « 56 » dicté) et position de la bouche.</span>",
    ]
    # vues Blender propres à ce qui est retenu (rendu_blender.py --zone kitchenette lit celles de scene.json)
    Z["zone"]["vues"] = {"ensemble": ((175, 205, 160), (400, 165, 138)), "mur_capot": ((185, 92, 150), (375, 126, 132)),
                         "rangement_haut": ((300, 205, 175), (432, 205, 232)), "plan_travail": ((318, 222, 152), (412, 222, 92)), "table": ((268, 92, 128), (370, 128, 90))}
    return Z, cuve


def main():
    subprocess.run([sys.executable, str(zones.ICI / "zones.py"), "--variante", "v2", "kitchenette"], check=True, stdout=subprocess.DEVNULL)
    f = DOSSIER / "scene.json"
    Z, cuve = ajuster(json.loads(f.read_text()))
    passage = round(Y0 - Y_PORTE, 1)
    f.write_text(json.dumps(Z, ensure_ascii=False))
    (DOSSIER / "index.html").write_text(zones.page(Z, True))
    (DOSSIER / "page.html").write_text(zones.page(Z, False))
    page_fusionnee(Z, cuve)
    print(f"Colonne {LARG:g} × {PROF:g}, y {Y0:g} → {Y1:g} ; niche {NICHE_H:g} ; reste vers la porte {passage:g}")


if __name__ == "__main__":
    main()
