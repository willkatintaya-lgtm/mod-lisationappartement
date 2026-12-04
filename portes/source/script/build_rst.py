#!/usr/bin/env python3
"""
Porte gain de place accessible type "Raumspartuer RST" (pliante-pivotante 1/3 - 2/3)
Modele parametrique d'etude, reconstruit d'apres la documentation publique du fabricant
(plan DXF "RST in Aluminiumzarge Typ EUROKS" du 20.12.2016, notice de pose V2.0 du 11.03.2024,
descriptif technique et brochure 03/2023). Ce n'est PAS un fichier officiel du fabricant.

Repere : X = largeur (pivot cote +X, serrure cote -X  -> DIN droite), Y = epaisseur du mur
(-Y = couloir / cote paumelles, +Y = piece), Z = hauteur (0 = sol fini). Unites : mm.

Usage : python3 build_rst.py <profiles.json> <dossier_sortie>
"""
import sys, json, math, base64, struct, os
import cadquery as cq
from cadquery import Vector as V

PROF = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------------------- parametres
WO_W, WO_H = 1060.0, 2130.0          # baie brute (Rohbaumass / WOe) - mini DIN 18040
WALL_Y0, WALL_Y1 = -10.53, 134.47    # mur de 145 mm (plan DXF)
X_REV = 493.0                        # nu interieur huisserie (LZD = 986)
X_FALZ = 508.0                       # fond de feuillure (ZFM = 1016, feuillure 15)
X_LEAF = 504.0                       # chants du vantail (jeu 4 mm, cote "5" au plan)
T = 40.0                             # epaisseur vantail
Z_OUT = WO_H + 18.0                  # dessus huisserie (recouvrement 18 sur le mur)
Z_REV = Z_OUT - 55.0                 # sous-face traverse haute (2093)
Z_FALZ = Z_REV + 15.0                # fond de feuillure haute (2108)
ZB = 7.0                             # jeu au sol
ZT = Z_FALZ - 17.8                   # dessus du vantail (rail 15 + jeu 3)
PX = 473.0                           # axe du pivot (20 mm du nu de l'huisserie, 31 mm du chant)
HX, HY = 168.32, -20.0               # axe des paumelles : milieu du joint, plan de la face couloir
GX = 2 * HX - PX                     # doigt de guidage : symetrique du pivot par rapport au pli (-136.36)
X_J13 = 169.82                       # chant du vantail 1/3 cote pli
X_J23 = 166.82                       # chant (levre) du vantail 2/3 cote pli
HZ = 850.0                           # hauteur de bequille (DIN 18040 ; 1050 en standard)
WCZ = HZ - 78.0                      # condamnation WC (entraxe 78)
AX = -X_LEAF + 65.0                  # axe de bequille (axe a 65 du chant)
HINGES = [(ZB + 205.5, ZB + 368.5), (ZT - 170.4 - 163.0, ZT - 170.4)]   # paumelles h=163 (3 noeuds 55/53/55)
KN_R = 8.0

# ----------------------------------------------------------------------------- outils
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cylz(x, y, z0, z1, r):
    return cq.Solid.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))

def cyly(x, z, y0, y1, r):
    return cq.Solid.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))

def cylx(y, z, x0, x1, r):
    return cq.Solid.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))

def wire(pts, f, closed=True):
    edges = []
    n = len(pts)
    for i in (range(n) if closed else range(n - 1)):
        x1, y1, b = pts[i]
        x2, y2, _ = pts[(i + 1) % n]
        if abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6:
            continue
        p1, p2 = V(*f(x1, y1)), V(*f(x2, y2))
        if abs(b) < 1e-4:
            edges.append(cq.Edge.makeLine(p1, p2))
        else:
            dx, dy = x2 - x1, y2 - y1
            mx, my = (x1 + x2) / 2 + b / 2 * dy, (y1 + y2) / 2 - b / 2 * dx
            edges.append(cq.Edge.makeThreePointArc(p1, V(*f(mx, my)), p2))
    return cq.Wire.assembleEdges(edges)

def extrude(pts, f, vec):
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire(pts, f)), V(*vec))

def poly(pts2d, f, vec):
    return extrude([(x, y, 0) for x, y in pts2d], f, vec)

def fuse(*shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s.clean()

def cut(s, *others):
    for o in others:
        s = s.cut(o)
    return s

def fillet_try(solid, radii, selector=None):
    for r in radii:
        try:
            wp = cq.Workplane(obj=solid)
            wp = wp.edges(selector) if selector else wp.edges()
            res = wp.fillet(r).val()
            if res.isValid():
                return res
        except Exception:
            pass
    return solid

def hexz(x, y, z0, z1, af):
    r = af / 2 / math.cos(math.pi / 6)
    pts = [(x + r * math.cos(math.pi / 3 * i), y + r * math.sin(math.pi / 3 * i)) for i in range(6)]
    return poly(pts, lambda a, b: (a, b, z0), (0, 0, z1 - z0))

def mirror_x(s):
    return s.mirror("YZ")

PARTS = []   # dict(name, group, mat, shape, note)
def add(name, group, mat, shape, src="plan"):
    PARTS.append(dict(name=name, group=group, mat=mat, shape=shape, src=src))

# ----------------------------------------------------------------------------- mur (contexte)
wall = cut(box(-1500, 1500, WALL_Y0, WALL_Y1, 0, 2650), box(-WO_W / 2, WO_W / 2, WALL_Y0 - 1, WALL_Y1 + 1, -1, WO_H))
add("Mur 145 mm (contexte)", "static", "wall", wall, "plan")

# ----------------------------------------------------------------------------- huisserie aluminium 2 coquilles
def jamb(pts, side):
    s = extrude(pts, lambda x, y: (x, y, 0), (0, 0, Z_OUT))
    wedge = poly([(-700, 1600 + 700), (-300, 1600 + 300), (-300, 2500), (-700, 2500)], lambda x, z: (x, -100, z), (0, 300, 0))
    s = s.cut(wedge)
    return s if side < 0 else mirror_x(s)

def head(pts):
    s = extrude(pts, lambda x, y: (-548.0, y, 1600.0 - x), (1096.0, 0, 0))
    keep = poly([(-700, 2300), (-300, 1900), (300, 1900), (700, 2300), (700, 2500), (-700, 2500)], lambda x, z: (x, -100, z), (0, 300, 0))
    return s.intersect(keep)

latch_z0, latch_z1 = HZ + 6.0, HZ + 38.0
bolt_z0, bolt_z1 = HZ - 62.0, HZ - 30.0
for key, nm in (("zarge_A", "coquille feuillure"), ("zarge_B", "coquille contre-chambranle")):
    jl = jamb(PROF[key], -1)
    jr = jamb(PROF[key], +1)
    if key == "zarge_A":
        # reservations : gache (pene 1/2 tour + pêne dormant) et passage de l'équerre de crapaudine
        jl = cut(jl, box(-520, -505, -8, 8, latch_z0 - 3, latch_z1 + 3), box(-520, -505, -8, 8, bolt_z0 - 3, bolt_z1 + 3))
        jr = cut(jr, box(505, 516, -16.5, 16.5, -1, 6.5))
    add(f"Huisserie alu EUROKS - montant côté serrure ({nm})", "static", "alu", jl)
    add(f"Huisserie alu EUROKS - montant côté pivot ({nm})", "static", "alu", jr)
    add(f"Huisserie alu EUROKS - traverse haute ({nm})", "static", "alu", head(PROF[key]))

# joints de feuillure TPE (montants)
seal_pts = [(-506.3, 20.1), (-503.6, 20.1), (-497.0, 24.6), (-496.6, 29.0), (-503.8, 29.0), (-503.8, 25.2)]
seal = poly(seal_pts, lambda x, y: (x, y, 0), (0, 0, Z_REV))
add("Joint de feuillure TPE - côté serrure", "static", "tpe", seal, "simplifié")
add("Joint de feuillure TPE - côté pivot", "static", "tpe", mirror_x(seal), "simplifié")

# gache inox affleurante dans la feuillure
strike = cut(box(-508.0, -506.6, -17, 7, bolt_z0 - 25, latch_z1 + 25),
             box(-509, -506, -6.5, 6.5, latch_z0 - 1.5, latch_z1 + 1.5), box(-509, -506, -6.5, 6.5, bolt_z0 - 1.5, bolt_z1 + 1.5))
add("Gâche inox dans la feuillure", "static", "inox", strike, "doc")

# ----------------------------------------------------------------------------- rail de guidage (Gleitschiene) dans la feuillure haute
RZ = Z_FALZ - 15.0     # dessous des levres du rail (= sous-face traverse)
rail_pts = [(9.15, 0), (11.9, 0), (11.9, 2), (20.5, 2), (20.5, 15), (-20.5, 15), (-20.5, 2), (-11.9, 2), (-11.9, 0),
            (-9.15, 0), (-9.15, 4.1), (-19.2, 4.1), (-19.2, 13.7), (19.2, 13.7), (19.2, 4.1), (9.15, 4.1)]
rail = poly(rail_pts, lambda y, z: (-X_FALZ + 0.5, y, RZ + z), (2 * X_FALZ - 1.0, 0, 0))
add("Rail de guidage alu 41 x 15 (Gleitschiene)", "static", "alu", rail)
for sgn in (-1, 1):
    y0, y1 = (11.0, 17.6) if sgn > 0 else (-17.6, -11.0)
    add("Joint brosse du rail " + ("(pièce)" if sgn > 0 else "(couloir)"), "static", "brush",
        box(-X_FALZ + 0.5, X_FALZ - 0.5, y0, y1, RZ - 3.0, RZ + 2.0))

def t_block(x0, x1):
    return fuse(box(x0, x1, -8.6, 8.6, RZ + 0.4, RZ + 4.4), box(x0, x1, -18.8, 18.8, RZ + 4.4, RZ + 13.4))

# palier de pivot dans le rail (Gleitschienen-Zapfenlager)
pb = cut(t_block(455.0, 507.0), cylz(PX, 0, RZ - 1, RZ + 14, 6.15),
         fuse(box(487, 497, -3, 3, RZ - 1, RZ + 14), cylz(487, 0, RZ - 1, RZ + 14, 3), cylz(497, 0, RZ - 1, RZ + 14, 3)))
add("Palier de pivot dans le rail (Zapfenlager)", "static", "zinc", pb, "notice")

# crapaudine d'angle au sol (Winkel-Bodenlager)
fb = fuse(box(434.0, 514.0, -15, 15, 1.5, 5.5), box(511.0, 514.0, -15, 15, 1.5, 62.0))
fb = cut(fb, cylx(-0, 22, 510, 515, 2.6), cylx(0, 40, 510, 515, 2.6), cylx(0, 54, 510, 515, 2.6))
add("Crapaudine d'angle (Winkel-Bodenlager) - équerre", "static", "zinc", fb, "notice")
stud = fuse(cylz(PX, 0, 1.5, 12, 4.0), cylz(PX, 0, 5.5, 6.5, 9.5), cylz(PX, 0, 6.5, 7.5, 9.5))
add("Crapaudine - goujon M8 et rondelles de réglage", "static", "zinc", stud, "notice")
capnut = fuse(hexz(PX, 0, 7.5, 17.6, 13.0), cq.Solid.makeSphere(7.5, V(PX, 0, 17.6), V(0, 0, 1), 0, 90, 360))
add("Crapaudine - écrou borgne (appui sphérique, réglage de la cote A)", "static", "inox", capnut, "notice")

# ----------------------------------------------------------------------------- vantaux
def leaf_layers(body, x0, x1, stile_l, stile_r, label, group):
    """decoupe le vantail en : 2 parements HPL 0,8 mm, cadre de renfort 4 cotes, ame"""
    hpl_f = body.intersect(box(-600, 600, -T / 2 - 1, -T / 2 + 0.8, 0, 2300))
    hpl_b = body.intersect(box(-600, 600, T / 2 - 0.8, T / 2 + 1, 0, 2300))
    mid = body.intersect(box(-600, 600, -T / 2 + 0.8, T / 2 - 0.8, 0, 2300))
    inb = box(x0 + 2.0, x1 - 2.0, -T, T, ZB + 2.0, ZT - 2.0)
    band = mid.cut(inb)
    mid = mid.intersect(inb)
    add(f"Vantail {label} - chants ABS 2 mm", group, "hpl", band, "doc")
    inner = box(x0 + stile_l, x1 - stile_r, -T, T, ZB + 60, ZT - 60)
    core = mid.intersect(inner)
    frame = mid.cut(inner)
    add(f"Vantail {label} - parement HPL 0,8 mm côté couloir", group, "hpl", hpl_f, "doc")
    add(f"Vantail {label} - parement HPL 0,8 mm côté pièce", group, "hpl", hpl_b, "doc")
    add(f"Vantail {label} - cadre de renfort 4 côtés (caché)", group, "wood", frame, "hypothèse")
    add(f"Vantail {label} - âme aggloméré tubulaire", group, "core", core, "hypothèse")

def hinge_notches():
    s = None
    for z0, z1 in HINGES:
        b = box(HX - 9.5, HX + 9.5, -T / 2 - 1, -T / 2 + 10.5, z0 - 1.25, z1 + 1.25)
        s = b if s is None else s.fuse(b)
    return s

# --- vantail 1/3 (pivotant)
l13 = extrude(PROF["leaf13"], lambda x, y: (x, y, ZB), (0, 0, ZT - ZB))
l13 = cut(l13, hinge_notches(),
          box(434.0, X_LEAF + 1, -15, 15, ZT - 3.0, ZT + 1),            # platine du pivot haut encastree
          cylz(PX, 0, ZT - 65, ZT + 1, 9.2),                            # fut du pivot haut
          cylz(PX, 0, ZB - 1, 16.0, 13.5), cylz(PX, 0, 15.9, 46.0, 12.0))  # douille de crapaudine
for z0, z1 in HINGES:
    l13 = l13.cut(box(X_J13 - 0.1, X_J13 + 2.5, -16, 14, z0, z1))
leaf_layers(l13, X_J13, X_LEAF, 45, 70, "1/3", "leaf13")

# pivot haut (Gleitschienen-Zapfenband) : platine 70x30x3 + tourillon d12 a tête bombée + fut
tp = fuse(cut(box(434.0, X_LEAF, -15, 15, ZT - 3.0, ZT), cylz(446, 0, ZT - 4, ZT + 1, 2.5), cylz(458, 0, ZT - 4, ZT + 1, 2.5)),
          cylz(PX, 0, ZT - 65, ZT - 3.0, 9.0),
          cylz(PX, 0, ZT, RZ + 7.4, 6.0),
          cq.Solid.makeSphere(6.0, V(PX, 0, RZ + 7.4), V(0, 0, 1), 0, 90, 360))
add("Pivot haut (Zapfenband) : platine 70x30, tourillon d12", "leaf13", "inox", tp, "plan+notice")

# douille de crapaudine (Einbohr-Lagerbuchse) d24 dans le bas du vantail
bush = cut(cylz(PX, 0, 16.0, 46.0, 12.0), cylz(PX, 0, 15, 17.7, 7.7), cq.Solid.makeSphere(7.7, V(PX, 0, 17.7), V(0, 0, 1), 0, 90, 360))
for zz in (33.0, 36.0, 39.0, 42.0):
    bush = bush.cut(cut(cylz(PX, 0, zz, zz + 1.2, 12.5), cylz(PX, 0, zz - 1, zz + 2, 11.3)))
add("Douille de crapaudine d24 (Einbohr-Lagerbuchse)", "leaf13", "brass", bush, "plan")

# --- vantail 2/3 (guide)
l23 = extrude(PROF["leaf23"], lambda x, y: (x, y, ZB), (0, 0, ZT - ZB))
gp_x0, gp_x1 = GX - 62.0, GX + 48.0
gp_slot = fuse(box(gp_x0 + 11, gp_x1 - 11, -11, 11, ZT - 4.0, ZT + 1), cylz(gp_x0 + 11, 0, ZT - 4.0, ZT + 1, 11), cylz(gp_x1 - 11, 0, ZT - 4.0, ZT + 1, 11))
lock_case = box(-X_LEAF + 3.0, -X_LEAF + 90.0, -7.75, 7.75, HZ - 112.0, HZ + 53.0)
forend_z0, forend_z1 = HZ - 141.0, HZ + 94.0
forend_box = box(-X_LEAF - 1, -X_LEAF + 3.0, -10, 10, forend_z0, forend_z1)
l23 = cut(l23, hinge_notches(), gp_slot, lock_case, forend_box,
          cyly(AX, HZ, -T, T, 10.5), cyly(AX, WCZ, -T, T, 6.0))
for z0, z1 in HINGES:
    l23 = l23.cut(box(X_J23 - 2.5, X_J23 + 0.1, -16, -9.59, z0, z1))
leaf_layers(l23, -X_LEAF, X_J23, 110, 56, "2/3", "leaf23")

# doigt de guidage 2D (2D-Führungsstift) : platine oblongue + doigt d12 a tête bombée
gp = fuse(box(gp_x0 + 11, gp_x1 - 11, -11, 11, ZT - 4.0, ZT), cylz(gp_x0 + 11, 0, ZT - 4.0, ZT, 11), cylz(gp_x1 - 11, 0, ZT - 4.0, ZT, 11))
gp = cut(gp, cylz(GX - 40, 0, ZT - 5, ZT + 1, 2.5), cylz(GX - 20, 0, ZT - 5, ZT + 1, 2.5), cylz(GX + 20, 0, ZT - 5, ZT + 1, 2.5),
         fuse(box(GX + 34, GX + 42, -2.6, 2.6, ZT - 5, ZT + 1), cylz(GX + 34, 0, ZT - 5, ZT + 1, 2.6), cylz(GX + 42, 0, ZT - 5, ZT + 1, 2.6)))
gp = fuse(gp, box(GX - 7, GX + 7, -7, 7, ZT, ZT + 2.2), cylz(GX, 0, ZT, RZ + 7.4, 6.0),
          cq.Solid.makeSphere(6.0, V(GX, 0, RZ + 7.4), V(0, 0, 1), 0, 90, 360))
add("Doigt de guidage 2D (2D-Führungsstift) d12", "leaf23", "inox", gp, "plan+notice")

# coulisseau à bague laiton (Gleiter mit Buchse) - se translate dans le rail
gl = cut(t_block(GX - 20.0, GX + 20.0), cylz(GX, 0, RZ - 1, RZ + 14, 8.0))
gl = fillet_try(gl, [1.0], "|Z")
add("Coulisseau du rail (Gleiter)", "glider", "pom", gl, "notice")
add("Bague laiton du coulisseau", "glider", "brass", cut(cylz(GX, 0, RZ + 0.4, RZ + 13.4, 8.0), cylz(GX, 0, RZ - 1, RZ + 14, 6.15)), "notice")

# joint anti-pince-doigts TPE (monte sur le chant du 2/3 par 2 pieds)
gas_pts = [(146.9, -9.35), (168.2, -9.35), (169.45, -6.5), (169.45, 16.5), (166.8, 19.9), (158.2, 19.9), (155.55, 17.6),
           (155.55, 15.25), (149.25, 15.25), (149.25, 10.6), (155.55, 10.6), (155.55, -4.75), (146.9, -4.75)]
gas = poly(gas_pts, lambda x, y: (x, y, ZB + 2), (0, 0, ZT - ZB - 4))
for z0, z1 in HINGES:
    gas = gas.cut(box(HX - 9.5, HX + 9.5, -12, -8.0, z0 - 1.25, z1 + 1.25))
add("Joint anti-pince-doigts TPE du pli (Fingerschutzdichtung)", "leaf23", "tpe", gas, "plan (simplifié)")

# --- paumelles inox a 3 noeuds h=163 (2 nœuds extérieurs sur le 1/3, noeud central + vis Torx TX15 sur le 2/3)
for i, (z0, z1) in enumerate(HINGES):
    nm = "basse" if i == 0 else "haute"
    k_out = fuse(cylz(HX, HY, z0, z0 + 54.8, KN_R), cylz(HX, HY, z0 + 108.2, z1, KN_R),
                 cylz(HX, HY, z0 + 54, z0 + 109, 3.5),
                 box(X_J13, X_J13 + 2.5, -16, 14, z0, z0 + 54.8), box(X_J13, X_J13 + 2.5, -16, 14, z0 + 108.2, z1),
                 box(HX + 1, X_J13 + 2.5, -19, -13, z0, z0 + 54.8), box(HX + 1, X_J13 + 2.5, -19, -13, z0 + 108.2, z1))
    add(f"Paumelle {nm} - nœuds extérieurs + lame (vantail 1/3)", "leaf13", "inox", k_out, "plan+photo")
    zc = z0 + 81.5
    k_mid = fuse(cylz(HX, HY, z0 + 55.2, z0 + 107.8, KN_R), box(X_J23 - 2.5, X_J23, -16, -9.59, z0 + 55.2, z0 + 107.8),
                 box(X_J23 - 2.5, HX - 1, -19, -13, z0 + 55.2, z0 + 107.8))
    k_mid = cut(k_mid, cylz(HX, HY, z0 + 54, z0 + 109, 3.7))
    k_mid = cut(k_mid, cyly(HX, zc, HY - KN_R - 1, HY - KN_R + 2.0, 3.4))
    add(f"Paumelle {nm} - nœud central débrayable (vantail 2/3)", "leaf23", "inox", k_mid, "plan+photo")
    screw = cut(cyly(HX, zc, HY - KN_R + 0.3, HY - KN_R + 2.0, 3.2), cyly(HX, zc, HY - KN_R, HY - KN_R + 1.2, 1.5))
    add(f"Paumelle {nm} - vis Torx TX15 d'ouverture de secours", "leaf23", "dark", screw, "notice")

# --- serrure a mortaiser (têtière inox 235 x 20 x 3, axe 65, carre 8, entraxe 78 WC)
forend = cut(box(-X_LEAF, -X_LEAF + 3.0, -10, 10, forend_z0, forend_z1),
             box(-X_LEAF - 1, -X_LEAF + 4, -6.2, 6.2, latch_z0, latch_z1), box(-X_LEAF - 1, -X_LEAF + 4, -5.2, 5.2, bolt_z0, bolt_z1))
add("Serrure - têtière inox 235 x 20 x 3", "leaf23", "inox", forend, "doc")
case = cut(lock_case, cyly(AX, HZ, -T, T, 5.0), cyly(AX, WCZ, -T, T, 4.5))
add("Serrure - coffre à mortaiser (classe 3, silencieuse)", "leaf23", "zinc", case, "doc (cotes approchées)")
bolt = box(-X_LEAF + 0.2, -X_LEAF + 30, -5, 5, bolt_z0 + 0.3, bolt_z1 - 0.3)
add("Serrure - pêne dormant de condamnation (rentré)", "leaf23", "inox", bolt, "doc")
latch = poly([(-X_LEAF - 11.5, -6), (-X_LEAF - 11.5, -1.5), (-X_LEAF - 2.5, 6), (-X_LEAF + 25, 6), (-X_LEAF + 25, -6)],
             lambda x, y: (x, y, latch_z0 + 0.3), (0, 0, latch_z1 - latch_z0 - 0.6))
add("Serrure - pêne 1/2 tour revêtu polyamide", "latch", "pom", latch, "doc")

# --- rosaces d58 x 7,2 + bequilles (profil du plan) + condamnation WC
ros_pts = [(a + 10.0, b, c) for a, b, c in PROF["rosette_plan"]]
for sgn, side in ((1, "pièce"), (-1, "couloir")):
    f = (lambda x, y: (x, y, 0)) if sgn > 0 else (lambda x, y: (x, -y, 0))
    # rosace : revolution approchee -> cylindre a arete arrondie
    r1 = cyly(AX, HZ, T / 2, T / 2 + 7.2, 29.0) if sgn > 0 else cyly(AX, HZ, -T / 2 - 7.2, -T / 2, 29.0)
    r2 = cyly(AX, WCZ, T / 2, T / 2 + 7.2, 29.0) if sgn > 0 else cyly(AX, WCZ, -T / 2 - 7.2, -T / 2, 29.0)
    r1 = fillet_try(r1, [2.4, 1.5])
    r2 = fillet_try(r2, [2.4, 1.5])
    add(f"Rosace de béquille d58 côté {side}", "leaf23", "inox", r1, "plan")
    add(f"Rosace de condamnation WC d58 côté {side}", "leaf23", "inox", r2, "plan")
    hp = [(a + 10.0, b, c) for a, b, c in PROF["handle_plan"]]
    if sgn > 0:
        h = extrude(hp, lambda x, y: (x, y, HZ - 11.0), (0, 0, 22.0))
    else:
        hp = [(x, -y, -b) for x, y, b in hp]
        h = extrude(hp, lambda x, y: (x, y, HZ - 11.0), (0, 0, 22.0))
    h = fillet_try(h, [5.0, 4.0, 3.0, 2.0])
    add(f"Béquille inox forme U côté {side}", "handle", "inox", h, "plan")
spindle = box(AX - 4, AX + 4, -T / 2 - 20, T / 2 + 20, HZ - 4, HZ + 4)
add("Carré de béquille 8 mm", "handle", "zinc", spindle, "doc")
knob = fuse(cyly(AX, WCZ, T / 2 + 7.2, T / 2 + 12, 9.0), fillet_try(box(AX - 5.5, AX + 5.5, T / 2 + 12, T / 2 + 27, WCZ - 19, WCZ + 19), [4.0, 2.5]))
add("Bouton de condamnation WC (côté pièce)", "leaf23", "inox", knob, "doc")
emer = cut(cyly(AX, WCZ, -T / 2 - 10.0, -T / 2 - 7.2, 11.0), box(AX - 9, AX + 9, -T / 2 - 11, -T / 2 - 8.6, WCZ - 1.3, WCZ + 1.3))
add("Décondamnation de secours à fente + voyant (côté couloir)", "leaf23", "inox", emer, "doc")

# ----------------------------------------------------------------------------- cinematique
def pose(theta_deg):
    """renvoie les transformations (cq.Location) de chaque groupe pour un angle d'ouverture du vantail 1/3"""
    th = math.radians(theta_deg)
    def rot_about(px, py, ang):   # rotation d'angle ang (rad, trigo) autour de l'axe vertical passant par (px,py)
        return cq.Location(V(px, py, 0)) * cq.Location(V(0, 0, 0), V(0, 0, 1), math.degrees(ang)) * cq.Location(V(-px, -py, 0))
    L13 = rot_about(PX, 0, -th)
    hx = PX + (HX - PX) * math.cos(-th) - (HY - 0) * math.sin(-th)
    hy = 0 + (HX - PX) * math.sin(-th) + (HY - 0) * math.cos(-th)
    L23 = cq.Location(V(hx - HX, hy - HY, 0)) * rot_about(HX, HY, th)
    gx = hx + (GX - HX) * math.cos(th) - (0 - HY) * math.sin(th)
    gy = hy + (GX - HX) * math.sin(th) + (0 - HY) * math.cos(th)
    assert abs(gy) < 1e-6, gy
    return {"static": cq.Location(), "leaf13": L13, "leaf23": L23, "handle": L23, "latch": L23,
            "glider": cq.Location(V(gx - GX, 0, 0))}, (gx, hx, hy)

# ----------------------------------------------------------------------------- exports
COLORS = {"wall": (0.93, 0.93, 0.91, 1), "alu": (0.78, 0.79, 0.80, 1), "hpl": (0.95, 0.95, 0.93, 1), "wood": (0.72, 0.56, 0.38, 1),
          "core": (0.80, 0.70, 0.52, 1), "inox": (0.75, 0.76, 0.77, 1), "zinc": (0.62, 0.64, 0.67, 1), "brass": (0.80, 0.64, 0.28, 1),
          "tpe": (0.12, 0.12, 0.13, 1), "brush": (0.2, 0.2, 0.22, 1), "pom": (0.20, 0.20, 0.21, 1), "dark": (0.08, 0.08, 0.09, 1)}
GROUP_LABEL = {"static": "Bati_fixe", "leaf13": "Vantail_1-3", "leaf23": "Vantail_2-3", "handle": "Bequilles", "latch": "Pene", "glider": "Coulisseau"}

def safe(n):
    import unicodedata, re
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", n).strip("_")[:60]

def assembly(theta, with_wall=True):
    locs, _ = pose(theta)
    asm = cq.Assembly(name=f"Porte_RST_1-3_2-3_theta{int(theta)}")
    subs = {}
    for g in ("static", "leaf13", "leaf23", "handle", "latch", "glider"):
        subs[g] = cq.Assembly(name=GROUP_LABEL[g], loc=locs[g])
    seen = {}
    for p in PARTS:
        if p["mat"] == "wall" and not with_wall:
            continue
        nm = safe(p["name"]); seen[nm] = seen.get(nm, 0) + 1
        if seen[nm] > 1: nm += f"_{seen[nm]}"
        subs[p["group"]].add(p["shape"], name=nm, color=cq.Color(*COLORS[p["mat"]]))
    for g in subs:
        asm.add(subs[g])
    return asm

if __name__ == "__main__":
    for p in PARTS:
        assert p["shape"].isValid(), p["name"]
    print(len(PARTS), "pieces")
    # volumes / masses indicatives
    # STEP
    assembly(0).save(os.path.join(OUT, "Porte_RST_fermee.step"))
    assembly(90).save(os.path.join(OUT, "Porte_RST_ouverte_90.step"))
    print("STEP ok")

    # maillage commun (viewer JSON, GLB, STL, OBJ)
    import numpy as np, trimesh
    meshes = []
    for p in PARTS:
        tol = 0.25 if p["mat"] in ("wall",) else 0.08
        vs, ts = p["shape"].tessellate(tol, 0.35)
        v = np.array([[a.x, a.y, a.z] for a in vs], dtype=np.float32)
        t = np.array(ts, dtype=np.uint32)
        meshes.append((p, v, t))
    ntri = sum(len(t) for _, _, t in meshes)
    print("triangles", ntri)

    recs = [dict(meta=dict(PX=PX, HX=HX, HY=HY, GX=GX, AX=AX, HZ=HZ, ZT=ZT, ZB=ZB, RZ=RZ, WO_W=WO_W, WO_H=WO_H, X_REV=X_REV,
                           X_FALZ=X_FALZ, X_LEAF=X_LEAF, X_J13=X_J13, X_J23=X_J23, Z_REV=Z_REV, WALL_Y0=WALL_Y0, WALL_Y1=WALL_Y1, T=T,
                           hinges=HINGES, WCZ=WCZ))]
    for p, v, t in meshes:
        idx = t.astype(np.uint16) if len(v) < 65536 else t
        vol = 0.0
        try: vol = p["shape"].Volume()
        except Exception: pass
        recs.append(dict(n=p["name"], g=p["group"], m=p["mat"], s=p["src"], vol=round(vol / 1000.0, 1), u16=bool(len(v) < 65536),
                         p=base64.b64encode(v.tobytes()).decode(), i=base64.b64encode(idx.tobytes()).decode()))
    with open(os.path.join(OUT, "model.json"), "w", encoding="utf-8") as fh:
        fh.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) for r in recs) + "\n]\n")
    print("model.json", os.path.getsize(os.path.join(OUT, "model.json")) // 1024, "kB")

    def mat4(loc):
        t = loc.wrapped.Transformation()
        return np.array([[t.Value(r, c) for c in range(1, 5)] for r in range(1, 4)] + [[0, 0, 0, 1]], dtype=float)

    def scene(theta, with_wall, gltf):
        locs, _ = pose(theta)
        sc = trimesh.Scene()
        root = np.eye(4)
        if gltf:   # glTF : metres, Y vers le haut
            root = trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0])
            root[:3, :3] *= 0.001
        sc.graph.update(frame_to="Porte_RST", frame_from="world", matrix=root)
        for g in GROUP_LABEL:
            sc.graph.update(frame_to=GROUP_LABEL[g], frame_from="Porte_RST", matrix=mat4(locs[g]))
        seen = {}
        for p, v, t in meshes:
            if p["mat"] == "wall" and not with_wall:
                continue
            m = trimesh.Trimesh(vertices=v.astype(float), faces=t, process=False)
            c = COLORS[p["mat"]]
            metal = p["mat"] in ("alu", "inox", "zinc", "brass")
            m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
                name=p["mat"], baseColorFactor=[int(255 * x) for x in c], metallicFactor=0.9 if metal else 0.0,
                roughnessFactor=0.35 if metal else 0.7))
            nm = safe(p["name"]); seen[nm] = seen.get(nm, 0) + 1
            if seen[nm] > 1: nm += f"_{seen[nm]}"
            sc.add_geometry(m, node_name=nm, geom_name=nm, parent_node_name=GROUP_LABEL[p["group"]])
        return sc

    for theta, tag in ((0, "fermee"), (90, "ouverte_90")):
        open(os.path.join(OUT, f"Porte_RST_{tag}.glb"), "wb").write(scene(theta, True, True).export(file_type="glb"))
        scn = scene(theta, False, False)
        merged = trimesh.util.concatenate([g.copy().apply_transform(scn.graph.get(n)[0]) for n in scn.graph.nodes_geometry
                                           for g in [scn.geometry[scn.graph[n][1]]]])
        merged.visual = trimesh.visual.ColorVisuals(merged)
        merged.export(os.path.join(OUT, f"Porte_RST_{tag}.stl"))
        if theta == 0:
            merged.export(os.path.join(OUT, f"Porte_RST_{tag}.obj"))
    print("mesh exports ok")
    # controle cinematique
    for th in (0, 30, 60, 90):
        _, (gx, hx, hy) = pose(th)
        print(f"theta={th:>3}  coulisseau X={gx:8.2f}  axe pli=({hx:7.2f},{hy:7.2f})")
