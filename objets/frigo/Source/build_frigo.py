"""Schneider SCRF880S-D – réfrigérateur table top intégrable 116 L (100 L + congélateur 4* 16 L), blanc.
Modèle 3D complet : caisson, porte réversible (charnières à droite), 3 balconnets, compartiment congélateur
à abattant, 2 clayettes en verre, couvercle et bac à légumes, thermostat électronique + LED,
niche d'encastrement (560 x 560 x 880 mm) avec porte décor en chêne fixée par charnières invisibles
et reliée à la porte du frigo par glissières, et aliments comme sur les photos produit.

Repère de travail (mm) : x à droite (vu de face), y vers le haut (0 = sol), z vers l'avant
(z = 0 : façade du caisson). Export : mètres, Y vers le haut (glTF).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from meshlib import M, newell, orient, fix_volume, tri2d, offset, box, prism, lathe, tube, transform, rot_to
import bpy

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["out", "tex"]
OUT, TEX = ARGS[0], os.path.abspath(ARGS[1])
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(42)

# ---------------------------------------------------------------- cotes (mm) – notice SCRF880S-D p. FR-16
W, H, D = 540.0, 875.0, 540.0
BODY_D = 490.0                    # caisson (la porte fait le reste des 540 mm)
DOOR_Y0, DOOR_Y1 = 40.0, 859.0    # porte 819 mm, 38-40 mm de socle dessous, 14 mm de capot dessus
TOP_Y0 = 861.0
CAV = dict(x=227.0, y0=92.0, y1=812.0, z0=-455.0)   # cuve intérieure
NICHE_W, NICHE_D, NICHE_H = 560.0, 560.0, 880.0
DOOR_PIVOT = (270.0, 52.0)        # charnières côté droit
DECOR_Z0, DECOR_T = 60.0, 18.0    # porte décor 18 mm, 10 mm devant la porte du frigo (glissières)
DECOR_PIVOT = (298.0, 59.0)
FLAP_PIVOT = (216.0, -116.0)


def rrect(x0, x1, y0, y1, r, n=6):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(pts)


def cavity(poly, z0, z1):
    """Cuve ouverte vers +z, normales vers l'intérieur."""
    n = len(poly)
    m = M()
    m.v = [np.array([p[0], p[1], z0]) for p in poly] + [np.array([p[0], p[1], z1]) for p in poly]
    for i in range(n):
        j = (i + 1) % n
        m.f.append([i, j, j + n, i + n])
    _, tris = tri2d([poly])
    m.f += [list(map(int, t)) for t in tris]
    c = poly.mean(0)
    return orient(m, lambda ctr, nn: (nn[2] > 0) if abs(nn[2]) > 0.5 else np.dot(nn[:2], c - ctr[:2]) > 0)


def frame_face(outer, hole, z, s=1):
    pts, tris = tri2d([outer, hole])
    m = M([(p[0], p[1], z) for p in pts], [list(map(int, t)) for t in tris])
    return orient(m, lambda c, n: n[2] * s > 0)


def closed_tube(poly2d, z, r, seg=12):
    path = [(p[0], p[1], z) for p in poly2d] + [(poly2d[0][0], poly2d[0][1], z), (poly2d[1][0], poly2d[1][1], z)]
    return tube(path, r, seg)


def ball(r, seg=10, rings=7):
    prof = [(0, -r)] + [(r * math.sin(math.pi * k / rings), -r * math.cos(math.pi * k / rings)) for k in range(1, rings)] + [(0, r)]
    return lathe(prof, seg)


def up(m):
    """lathe() tourne autour de z : on le redresse autour de y."""
    return transform(m, rot_to((0, 0, 1), (0, 1, 0)))


def at(m, x, y, z, R=None):
    return transform(m, np.eye(3) if R is None else R, (x, y, z))


def roty(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rotx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


# ---------------------------------------------------------------- Blender : matériaux
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def srgb(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


MATS = {}


def mat(name, rgb, rough=0.5, metal=0.0, alpha=1.0, trans=0.0, emit=None, tex=None, normal=None, nstr=0.5, double=False, ior=1.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    col = (*[srgb(c) for c in rgb], 1.0)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    m.diffuse_color = (col[0], col[1], col[2], alpha)
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = 'BLENDED'
    if trans > 0:
        b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = (*[srgb(c) for c in emit[0]], 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    if tex:
        it = nt.nodes.new("ShaderNodeTexImage"); it.image = bpy.data.images.load(f"{TEX}/{tex}")
        nt.links.new(it.outputs["Color"], b.inputs["Base Color"])
    if normal:
        nm = nt.nodes.new("ShaderNodeTexImage"); nm.image = bpy.data.images.load(f"{TEX}/{normal}")
        nm.image.colorspace_settings.name = 'Non-Color'
        nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = nstr
        nt.links.new(nm.outputs["Color"], nmap.inputs["Color"]); nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    m.use_backface_culling = not double
    MATS[name] = m
    return m


mat("Acier_laque_blanc", (242, 242, 240), 0.32)
mat("ABS_cuve_blanc", (247, 247, 245), 0.18)
mat("Joint_porte", (228, 229, 227), 0.65)
mat("Verre_clayette", (232, 244, 240), 0.03, trans=1.0, alpha=0.35)
mat("Plastique_transparent", (236, 242, 246), 0.08, alpha=0.32, double=True)
mat("Bande_chromee", (214, 216, 218), 0.18, 1.0)
mat("Profil_clayette_gris", (196, 199, 201), 0.4)
mat("Acier_charniere", (190, 192, 194), 0.32, 1.0)
mat("Plastique_gris_fonce", (70, 72, 74), 0.6)
mat("Givre_evaporateur", (214, 220, 226), 0.45, 0.3)
mat("Ecran_thermostat", (28, 30, 34), 0.25)
mat("LED_eclairage", (255, 255, 255), 0.3, emit=((236, 244, 255), 6.0))
mat("Voyants_thermostat", (120, 190, 255), 0.3, emit=((120, 190, 255), 3.0))
mat("Chene_clair", (214, 184, 146), 0.55, tex="chene_couleur.jpg", normal="chene_normal.jpg", nstr=0.35)
mat("Plan_de_travail_pierre", (216, 205, 190), 0.55, tex="pierre_couleur.jpg")
mat("Grille_ventilation", (40, 40, 42), 0.7)
# aliments
mat("Oeuf", (233, 204, 168), 0.6)
mat("Lait", (249, 248, 243), 0.35)
mat("Verre_bouteille", (240, 248, 246), 0.02, trans=1.0, alpha=0.25, double=True)
mat("PET_eau", (236, 246, 250), 0.04, trans=1.0, alpha=0.22, double=True)
mat("Bouchon_liege", (190, 146, 94), 0.85)
mat("Bouchon_blanc", (245, 245, 245), 0.4)
mat("Ceramique_bol", (250, 250, 248), 0.22)
mat("Myrtille", (46, 52, 84), 0.5)
mat("Herbes_vert", (78, 122, 46), 0.6)
mat("Herbes_vert_clair", (112, 158, 64), 0.6)
mat("Fenouil_bulbe", (232, 238, 210), 0.5)
mat("Fenouil_tige", (164, 196, 112), 0.5)
mat("Salade_feuille", (94, 143, 53), 0.55, double=True)
mat("Poireau_blanc", (236, 238, 220), 0.5)
mat("Poireau_vert", (82, 120, 62), 0.55)
mat("Pate_a_tartiner", (178, 138, 94), 0.55)
mat("Confiture", (66, 30, 28), 0.3)
mat("Chocolat", (70, 44, 30), 0.45)
mat("Couvercle_dore", (205, 172, 110), 0.3, 0.9)
mat("Couvercle_creme", (236, 226, 204), 0.4)
mat("Etiquette", (242, 236, 224), 0.7)
mat("Yaourt_pot", (247, 246, 240), 0.3)
mat("Sachet_petits_pois", (54, 140, 66), 0.45)
mat("Bac_glacons", (220, 236, 245), 0.2, alpha=0.6)
mat("Glacon", (230, 242, 250), 0.1, alpha=0.7)
mat("Plateau_oeufs", (250, 250, 250), 0.4)


def to_bl(p):
    x, y, z = p
    return (x * 0.001, -z * 0.001, y * 0.001)


def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    e.location = to_bl(loc)
    if parent is not None:
        e.parent = parent
    bpy.context.view_layer.update()
    return e


def obj(name, m, material, parent, bevel=0.0, smooth=35, grain="v"):
    V = m.V()
    me = bpy.data.meshes.new(name)
    me.from_pydata([to_bl(p) for p in V], [], m.f)
    me.validate()
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        idx = [me.loops[li].vertex_index for li in poly.loop_indices]
        ax = int(np.argmax(np.abs(newell(V[idx]))))
        for li in poly.loop_indices:
            x, y, z = V[me.loops[li].vertex_index]
            a, b = {2: (x, y), 0: (z, y), 1: (x, z)}[ax]
            if grain == "h":
                a, b = b, a
            uv.data[li].uv = (a / 600.0 + 0.5, b / 900.0)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    me.materials.append(MATS[material])
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=0.00001)
    bpy.ops.object.mode_set(mode='OBJECT')
    if bevel > 0:
        md = ob.modifiers.new("Bevel", 'BEVEL')
        md.width = bevel * 0.001; md.segments = 3 if bevel >= 3 else 2
        md.limit_method = 'ANGLE'; md.angle_limit = math.radians(50)
        bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth))
    ob.select_set(False)
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


# ---------------------------------------------------------------- hiérarchie
root = empty("SCRF880S-D_scene")
G_FRIDGE = empty("Refrigerateur", root)
G_DOOR = empty("Porte_refrigerateur", G_FRIDGE, (DOOR_PIVOT[0], 0, DOOR_PIVOT[1]))
G_FLAP = empty("Abattant_congelateur", G_FRIDGE, (FLAP_PIVOT[0], 0, FLAP_PIVOT[1]))
G_CRISP = empty("Bac_a_legumes", G_FRIDGE)
G_FOOD = empty("Aliments", root)
G_FOOD_DOOR = empty("Aliments_porte", G_DOOR)
G_FOOD_CRISP = empty("Aliments_bac", G_CRISP)
G_NICHE = empty("Meuble_niche", root)
G_DECOR = empty("Porte_decor_bois", root, (DECOR_PIVOT[0], 0, DECOR_PIVOT[1]))

# ================================================================= CAISSON
outer = np.array([[-W / 2, DOOR_Y0], [W / 2, DOOR_Y0], [W / 2, TOP_Y0], [-W / 2, TOP_Y0]])
hole = rrect(-CAV["x"], CAV["x"], CAV["y0"], CAV["y1"], 22)
shell = box(-W / 2, W / 2, DOOR_Y0, TOP_Y0, -BODY_D, 0)
shell.f = [f for f in shell.f if not all(abs(shell.v[i][2]) < 1e-6 for i in f)]   # enlève la face avant pleine
shell.add(frame_face(outer, hole[::-1], 0.0, +1))
obj("Caisson_tole", shell, "Acier_laque_blanc", G_FRIDGE)
obj("Cuve_interieure", cavity(hole, CAV["z0"], 0.0), "ABS_cuve_blanc", G_FRIDGE, smooth=60)
obj("Capot_superieur", box(-W / 2, W / 2, TOP_Y0, H, -BODY_D, 3), "ABS_cuve_blanc", G_FRIDGE, bevel=2.5)
obj("Socle", box(-W / 2 + 2, W / 2 - 2, 12, DOOR_Y0, -BODY_D + 5, -8), "Acier_laque_blanc", G_FRIDGE, bevel=1.5)
g = box(-W / 2 + 25, W / 2 - 25, 15, 36, -8, -6)
for i in range(22):
    x0 = -W / 2 + 40 + i * 21
    g.add(box(x0, x0 + 11, 19, 32, -6, -5.5))
obj("Grille_socle", g, "Grille_ventilation", G_FRIDGE)
feet = M()
for x in (-W / 2 + 35, W / 2 - 35):
    for z in (-40, -BODY_D + 40):
        feet.add(at(up(lathe([(0, 0), (14, 0), (14, 12), (0, 12)], 24)), x, 0, z))
obj("Pieds_reglables", feet, "Plastique_gris_fonce", G_FRIDGE)
# charnières (côté droit)
hg = box(W / 2 - 46, W / 2 + 1, TOP_Y0 - 1, TOP_Y0 + 2.5, -30, 47)
hg.add(box(W / 2 - 50, W / 2 + 1, DOOR_Y0 - 6, DOOR_Y0 - 1.5, -34, 47))
for y0_, y1_ in ((DOOR_Y0 - 14, DOOR_Y0 - 1), (DOOR_Y1 + 1, TOP_Y0 - 1)):
    hg.add(at(up(lathe([(0, 0), (5, 0), (5, y1_ - y0_), (0, y1_ - y0_)], 20)), DOOR_PIVOT[0] - 8, y0_, DOOR_PIVOT[1] - 12))
obj("Charnieres_porte", hg, "Acier_charniere", G_FRIDGE, smooth=50)

# ---------------- intérieur : nervures de clayettes, clayettes, couvercle bac, thermostat, évacuation
SH1, SH2, COVER = 620.0, 430.0, 304.0
rib = M()
for y in (SH1, SH2, 520.0, COVER, 690.0):
    for s in (-1, 1):
        a, b = sorted((s * (CAV["x"] - 0.5), s * (CAV["x"] - 7)))
        rib.add(box(a, b, y - 12, y - 4, -440, -140))
obj("Nervures_supports", rib, "ABS_cuve_blanc", G_FRIDGE, bevel=1.5)


def shelf(name, y, cover=False):
    obj(f"{name}_verre", box(-CAV["x"] + 4, CAV["x"] - 4, y - 4, y, -446, -126), "Verre_clayette", G_FRIDGE)
    fr = box(-CAV["x"] + 3, CAV["x"] - 3, y - 9, y + 3, -130, -119)
    fr.add(box(-CAV["x"] + 3, CAV["x"] - 3, y - 7, y + 2, -451, -443))
    obj(f"{name}_profils", fr, "ABS_cuve_blanc" if cover else "Profil_clayette_gris", G_FRIDGE, bevel=2)


shelf("Clayette_haute", SH1)
shelf("Clayette_milieu", SH2)
shelf("Couvercle_bac_legumes", COVER, cover=True)

th = box(194, CAV["x"] - 0.5, 556, 610, -330, -168)
obj("Boitier_thermostat", th, "ABS_cuve_blanc", G_FRIDGE, bevel=9)
obj("Ecran_thermostat", box(193.2, 194.2, 574, 594, -300, -198), "Ecran_thermostat", G_FRIDGE, bevel=0.4)
leds = M()
for k in range(5):
    leds.add(box(192.8, 193.3, 582, 586, -276 + k * 14, -270 + k * 14))
leds.add(box(192.8, 193.3, 581, 587, -294, -286))
obj("Voyants_thermostat", leds, "Voyants_thermostat", G_FRIDGE)
obj("LED_eclairage", box(193.5, 194.5, 561, 569, -322, -176), "LED_eclairage", G_FRIDGE, bevel=0.4)
obj("Evacuation_degivrage", at(lathe([(0, 0), (9, 0), (9, 1.2), (0, 1.2)], 24), 0, COVER + 26, CAV["z0"] + 0.2),
    "Plastique_gris_fonce", G_FRIDGE)

# ---------------- compartiment congélateur 4 étoiles (16 L)
FX0, FX1, FY0, FY1, FZ0, FZ1 = -224.0, 224.0, 645.0, 810.0, -452.0, -124.0
t = 8.0
fz = M()
fz.add(box(FX0, FX1, FY0, FY0 + t, FZ0, FZ1))            # fond / bac de dégivrage
fz.add(box(FX0, FX1, FY1 - t, FY1, FZ0, FZ1))            # dessus
fz.add(box(FX0, FX0 + t, FY0, FY1, FZ0, FZ1))
fz.add(box(FX1 - t, FX1, FY0, FY1, FZ0, FZ1))
fz.add(box(FX0, FX1, FY0, FY1, FZ0, FZ0 + t))
obj("Congelateur_coque", fz, "ABS_cuve_blanc", G_FRIDGE, bevel=2.5)
ev = M()
ev.add(box(FX0 + t, FX1 - t, FY0 + t, FY0 + t + 2, FZ0 + t, FZ1 - 4))
ev.add(box(FX0 + t, FX1 - t, FY1 - t - 2, FY1 - t, FZ0 + t, FZ1 - 4))
ev.add(box(FX0 + t, FX1 - t, FY0 + t, FY1 - t, FZ0 + t, FZ0 + t + 2))
obj("Congelateur_evaporateur", ev, "Givre_evaporateur", G_FRIDGE)
# abattant (pivot vertical à droite, poignée à gauche)
fl = box(FX0 + 6, FLAP_PIVOT[0], FY0 + 4, FY1 - 4, -121, -110)
obj("Abattant_porte", fl, "ABS_cuve_blanc", G_FLAP, bevel=3)
hd = box(-212, -184, 690, 772, -110, -107)
obj("Abattant_poignee", hd, "ABS_cuve_blanc", G_FLAP, bevel=2.5)
obj("Abattant_poignee_creux", box(-207, -197, 698, 764, -107.1, -106.9), "Profil_clayette_gris", G_FLAP)
pins = M()
for y in (FY0 + 12, FY1 - 18):
    pins.add(at(up(lathe([(0, 0), (4, 0), (4, 6), (0, 6)], 16)), FLAP_PIVOT[0] + 2, y, FLAP_PIVOT[1]))
obj("Abattant_axes", pins, "Profil_clayette_gris", G_FLAP)

# ---------------- bac à légumes (coulissant)
cr = M()
CX = 218.0
cr.add(box(-CX, CX, 96, 99, -448, -128))
cr.add(box(-CX, -CX + 3, 96, 286, -448, -128)).add(box(CX - 3, CX, 96, 286, -448, -128))
cr.add(box(-CX, CX, 96, 286, -448, -445))
front = [(-CX, 96), (CX, 96), (CX, 286), (70, 286), (55, 270), (-55, 270), (-70, 286), (-CX, 286)]
cr.add(prism(front, -128, -124, "z"))
cr.add(box(-60, 60, 150, 212, -124, -121))
obj("Bac_legumes", cr, "Plastique_transparent", G_CRISP, bevel=1.5)

# ================================================================= PORTE DU RÉFRIGÉRATEUR
obj("Porte_tole", box(-W / 2, W / 2, DOOR_Y0, DOOR_Y1, 8, 50), "Acier_laque_blanc", G_DOOR, bevel=3)
gpath = rrect(-256, 256, DOOR_Y0 + 12, DOOR_Y1 - 12, 18, 4)
obj("Joint_magnetique", closed_tube(gpath, 4.5, 5.5, 10), "Joint_porte", G_DOOR, smooth=60)
obj("Contre_porte", box(-213, 213, 98, 802, -24, 8), "ABS_cuve_blanc", G_DOOR, bevel=12)
rib = M()
for s in (-1, 1):
    a, b = sorted((s * 213, s * 205))
    rib.add(box(a, b, 110, 790, -36, -24))
obj("Contre_porte_flancs", rib, "ABS_cuve_blanc", G_DOOR, bevel=3)


def balcony(name, yb, hf, hs, deep=80.0, w=200.0):
    z1, z0 = -24.0, -24.0 - deep
    b = M()
    b.add(box(-w, w, yb, yb + 3, z0, z1))
    b.add(box(-w, w, yb, yb + hf, z0, z0 + 3))
    for s in (-1, 1):
        a, c = sorted((s * w, s * (w - 6)))
        side = [(z0, yb), (z1, yb), (z1, yb + hs), (z0 + 18, yb + hs), (z0, yb + hf)]
        pr = prism(side, a, c, "x")
        pr.v = [np.array([p[0], p[1], p[2]]) for p in pr.v]
        # prism(axis='x') : poly en (y,z) -> on a passé (z,y) : on échange
        pr.v = [np.array([p[0], p[2], p[1]]) for p in pr.v]
        b.add(fix_volume(pr))
    obj(f"{name}", b, "Plastique_transparent", G_DOOR, bevel=1.2)
    obj(f"{name}_bande_chromee", box(-w + 5, w - 5, yb + hf - 13, yb + hf - 1, z0 - 2.5, z0), "Bande_chromee", G_DOOR, bevel=0.6)


BAL = [(DOOR_Y0 + 651, 56, 74), (DOOR_Y0 + 487, 54, 72), (DOOR_Y0 + 92, 72, 190)]
balcony("Balconnet_haut", *BAL[0])
balcony("Balconnet_milieu", *BAL[1])
balcony("Balconnet_bas_bouteilles", *BAL[2])
# glissières : ferrures sur la face avant de la porte du frigo (côté ouverture, à gauche)
fe = M()
for y in (DOOR_Y1 - 60, DOOR_Y0 + 25):
    fe.add(box(-262, -226, y, y + 36, 50, 52))
    fe.add(box(-252, -236, y + 8, y + 28, 52, 58))
obj("Glissieres_ferrures_porte", fe, "Acier_charniere", G_DOOR, bevel=0.8)

# ================================================================= NICHE + PORTE DÉCOR
nx = NICHE_W / 2
sides = box(-nx - 18, -nx, 0, NICHE_H, -NICHE_D - 20, 58).add(box(nx, nx + 18, 0, NICHE_H, -NICHE_D - 20, 58))
obj("Niche_cotes_meuble", sides, "Chene_clair", G_NICHE, bevel=1.0)
obj("Niche_fond_ventile", box(-nx, nx, 140, NICHE_H - 60, -NICHE_D - 20, -NICHE_D - 12), "Acier_laque_blanc", G_NICHE)
obj("Plan_de_travail", box(-nx - 20, nx + 20, NICHE_H, NICHE_H + 38, -NICHE_D - 40, 98), "Plan_de_travail_pierre", G_NICHE, bevel=2, grain="h")
gr = box(-nx, nx, 0, 38, 16, 20)
for i in range(26):
    x0 = -nx + 16 + i * 20.5
    gr.add(box(x0, x0 + 9, 7, 31, 20, 20.6))
obj("Plinthe_grille_ventilation", gr, "Grille_ventilation", G_NICHE)
plates = M()
for y in (140, 780):
    plates.add(box(nx - 1.5, nx, y - 22, y + 22, 8, 50))
obj("Charnieres_invisibles_embases", plates, "Acier_charniere", G_NICHE)

DX = nx + 17
obj("Porte_decor_chene", box(-DX, DX, DOOR_Y0, NICHE_H - 3, DECOR_Z0, DECOR_Z0 + DECOR_T), "Chene_clair", G_DECOR, bevel=1.5)
hc = M()
for y in (140, 780):
    hc.add(at(lathe([(0, 0), (24, 0), (24, 1.5), (0, 1.5)], 32), DX - 39.5, y, DECOR_Z0 - 1.5))
    hc.add(box(DX - 46, nx - 1.5, y - 8, y + 8, 44, DECOR_Z0 - 1.5))
obj("Charnieres_invisibles", hc, "Acier_charniere", G_DECOR, bevel=0.6)
rails = M()
for y in (DOOR_Y1 - 60, DOOR_Y0 + 25):
    rails.add(box(-275, -165, y + 2, y + 34, DECOR_Z0 - 9, DECOR_Z0))
obj("Glissieres_rails", rails, "Plastique_gris_fonce", G_DECOR, bevel=1.0)

# ================================================================= ALIMENTS
def egg():
    prof = []
    for k in range(17):
        yy = 57 * k / 16
        c = 25.0
        rr = 22 * math.sqrt(max(0.0, 1 - ((yy - c) / (c if yy < c else 57 - c)) ** 2))
        prof.append((rr, yy))
    prof[0] = (0, 0); prof[-1] = (0, 57)
    return up(lathe(prof, 24))


def jar(content, lid, label=True, r=28.0, h=60.0):
    out = {}
    body = up(lathe([(0, 0), (r - 4, 0), (r, 4), (r, h - 6), (r - 3, h), (0, h)], 32))
    out[content] = body
    if label:
        out["Etiquette"] = up(lathe([(r + 0.1, 12), (r + 0.7, 12), (r + 0.7, h - 18), (r + 0.1, h - 18), (r + 0.1, 12)], 32))
    out[lid] = up(lathe([(0, h - 2), (r + 1.5, h - 2), (r + 1.5, h + 12), (r, h + 14), (0, h + 14)], 32))
    return out


def bowl(R=70.0, H=55.0):
    k = R / 70.0
    prof = [(0, 0), (30 * k, 0), (34 * k, 2), (56 * k, 25 * H / 55), (R, 52 * H / 55), (R - 0.5, H), (R - 4, H),
            (54 * k, 30 * H / 55), (30 * k, 8), (0, 7)]
    return up(lathe(prof, 48))


def place(parts, x, y, z, group, prefix, R=None):
    for mname, m in parts.items():
        obj(f"{prefix}_{mname}", at(m, x, y, z, R), mname, group, smooth=70)


# --- porte : oeufs (balconnet haut), bocaux (milieu), lait + eau (bas)
yb = BAL[0][0] + 3
tray = box(-196, -16, yb, yb + 10, -100, -28)
for i in range(4):
    tray.add(at(up(lathe([(15, 0), (20, 0), (20, 8), (15, 8)], 24)), -172 + i * 45, yb + 10, -64))
obj("Plateau_oeufs", tray, "Plateau_oeufs", G_FOOD_DOOR, bevel=1)
eg = M()
for i in range(4):
    eg.add(at(egg(), -172 + i * 45, yb + 6, -64, rotz(math.radians(rng.uniform(-6, 6)))))
obj("Oeufs", eg, "Oeuf", G_FOOD_DOOR, smooth=80)
yb = BAL[1][0] + 3
place(jar("Pate_a_tartiner", "Couvercle_creme"), -95, yb, -64, G_FOOD_DOOR, "Bocal_pate")
place(jar("Confiture", "Couvercle_creme"), -28, yb, -64, G_FOOD_DOOR, "Bocal_confiture")
yb = BAL[2][0] + 3
glass = up(lathe([(0, 0), (34, 0), (38, 5), (38, 140), (30, 170), (18, 186), (17.5, 200), (19, 203), (0, 203)], 40))
milk = up(lathe([(0, 2), (35.5, 2), (35.5, 140), (28, 168), (0, 168)], 40))
cork = up(lathe([(0, 192), (16, 192), (17.5, 220), (16, 224), (0, 224)], 32))
obj("Carafe_lait_verre", at(glass, -140, yb, -64), "Verre_bouteille", G_FOOD_DOOR, smooth=70)
obj("Carafe_lait_contenu", at(milk, -140, yb, -64), "Lait", G_FOOD_DOOR, smooth=70)
obj("Carafe_lait_bouchon", at(cork, -140, yb, -64), "Bouchon_liege", G_FOOD_DOOR, smooth=70)
prof = [(0, 0), (28, 0), (31, 4)]
for k in range(9):
    yy = 12 + k * 15
    prof += [(32, yy), (30.5, yy + 6)]
prof += [(32, 150), (24, 180), (13.5, 200), (13.5, 214), (0, 214)]
obj("Bouteille_eau", at(up(lathe(prof, 40)), -58, yb, -64), "PET_eau", G_FOOD_DOOR, smooth=70)
obj("Bouteille_eau_bouchon", at(up(lathe([(0, 212), (15, 212), (15, 232), (0, 232)], 32)), -58, yb, -64), "Bouchon_blanc", G_FOOD_DOOR, smooth=70)

# --- clayette du milieu : bol d'herbes + petit bocal de chocolat
obj("Bol_herbes", at(bowl(66, 52), 40, SH2, -290), "Ceramique_bol", G_FOOD, smooth=70)
hb, hb2 = M(), M()
for i in range(90):
    a = rng.uniform(0, 2 * math.pi); r = 52 * math.sqrt(rng.uniform(0, 1))
    yy = SH2 + 34 + 22 * (1 - (r / 56) ** 2) + rng.uniform(-3, 5)
    s = rng.uniform(5, 9)
    m = at(transform(ball(1.0, 8, 5), np.diag([s, s * rng.uniform(0.5, 0.8), s * rng.uniform(0.8, 1.2)])),
           40 + r * math.cos(a), yy, -290 + r * math.sin(a), roty(rng.uniform(0, 6.28)))
    (hb if i % 3 else hb2).add(m)
obj("Herbes_fraiches", hb, "Herbes_vert", G_FOOD, smooth=80)
obj("Herbes_fraiches_clair", hb2, "Herbes_vert_clair", G_FOOD, smooth=80)
place(jar("Chocolat", "Couvercle_dore", label=False, r=27, h=58), -180, SH2, -210, G_FOOD, "Bocal_chocolat")

# --- couvercle du bac : bol de myrtilles + pot de yaourt
obj("Bol_myrtilles", at(bowl(62, 48), -125, COVER, -265), "Ceramique_bol", G_FOOD, smooth=70)
bb = M(); pts = []
for i in range(400):
    a = rng.uniform(0, 2 * math.pi); r = 50 * math.sqrt(rng.uniform(0, 1))
    yy = COVER + 22 + 22 * (1 - (r / 54) ** 2) * rng.uniform(0.6, 1.0)
    p = np.array([-125 + r * math.cos(a), yy, -265 + r * math.sin(a)])
    if all(np.linalg.norm(p - q) > 12.5 for q in pts):
        pts.append(p)
    if len(pts) >= 58:
        break
for p in pts:
    s = rng.uniform(6.2, 7.2)
    bb.add(at(transform(ball(1.0, 12, 7), np.diag([s, s * 0.88, s])), *p))
obj("Myrtilles", bb, "Myrtille", G_FOOD, smooth=80)
place({"Yaourt_pot": up(lathe([(0, 0), (30, 0), (33, 4), (33, 62), (0, 62)], 40)),
       "Couvercle_dore": up(lathe([(0, 60), (34.5, 60), (34.5, 72), (33, 74), (0, 74)], 40))}, 25, COVER, -235, G_FOOD, "Pot_yaourt")


# --- bac à légumes : 2 fenouils, salade, poireau
def fennel(x, z, ang, tilt):
    R = roty(ang) @ rotz(tilt)
    bulb = up(lathe([(0, 0), (18, 1), (34, 10), (40, 28), (36, 50), (24, 66), (14, 74), (0, 76)], 32))
    transform(bulb, np.diag([1.0, 1.0, 0.82]))
    stalks = M(); fronds = M()
    for k, (dx, dz, hh) in enumerate(((0, 0, 115), (-14, 6, 100), (13, -5, 105), (4, 12, 92))):
        pth = [(dx * 0.4, 60, dz * 0.4), (dx * 0.8, 60 + hh * 0.5, dz * 0.8), (dx * 1.3, 60 + hh, dz * 1.3)]
        pth = [np.array(p) for p in pth]
        fine = []
        for i in range(len(pth) - 1):
            for u in np.linspace(0, 1, 6, endpoint=False):
                fine.append(pth[i] * (1 - u) + pth[i + 1] * u)
        fine.append(pth[-1])
        stalks.add(tube(fine, 7.5 - k * 0.6, 12))
        tip = pth[-1]
        for j in range(5):
            a = rng.uniform(0, 6.28)
            d = np.array([math.cos(a) * 0.7, rng.uniform(0.4, 1.0), math.sin(a) * 0.7]); d /= np.linalg.norm(d)
            fronds.add(tube([tip, tip + d * 22, tip + d * 40 + np.array([0, -6, 0])], 1.6, 6))
    out = {}
    for name, m in (("Fenouil_bulbe", bulb), ("Fenouil_tige", stalks), ("Herbes_vert_clair", fronds)):
        out[name] = at(m, x, 99, z, R)
    return out


for i, (x, z, a, tl) in enumerate(((-150, -210, 0.4, -0.18), (-55, -330, 2.0, 0.22))):
    for name, m in fennel(x, z, a, tl).items():
        obj(f"Fenouil{i + 1}_{name}", m, name, G_FOOD_CRISP, smooth=70)


def leaf(L, Wd, curl, ruffle, nu=14, nv=9):
    m = M()
    for i in range(nu + 1):
        u = i / nu
        w = Wd * math.sin(math.pi * min(u * 1.08, 1.0)) ** 0.75 + 4
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            x = v * w
            z = curl * (v * v) * w * 0.6 + ruffle * math.sin(u * 19 + v * 2.5) * abs(v) ** 1.4 * (0.3 + u)
            m.v.append(np.array([x, u * L, z]))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            m.f.append([a, a + 1, a + nv + 2, a + nv + 1])
    return m


lettuce = M(); ribs = M()
for k in range(10):
    yaw = 2 * math.pi * k / 10 + rng.uniform(-0.2, 0.2)
    tilt = rng.uniform(0.35, 0.75)
    L, Wd = rng.uniform(150, 185), rng.uniform(42, 58)
    lf = leaf(L, Wd, rng.uniform(0.25, 0.5), rng.uniform(5, 9))
    R = roty(yaw) @ rotx(-tilt)
    lettuce.add(at(lf, 120, 104, -300, R))
    ribs.add(at(tube([(0, 0, 0), (0, L * 0.5, 2), (0, L * 0.85, 4)], 3.2, 8), 120, 104, -300, R))
# feuilles couchées vers l'avant (vues sur la photo)
for k in range(3):
    lf = leaf(rng.uniform(170, 200), 55, 0.35, 8)
    R = roty(rng.uniform(-0.5, 0.5)) @ rotx(math.radians(78))
    lettuce.add(at(lf, 60 + k * 50, 112 + k * 4, -390, R))
obj("Salade_feuilles", lettuce, "Salade_feuille", G_FOOD_CRISP, smooth=80)
obj("Salade_cotes", ribs, "Fenouil_tige", G_FOOD_CRISP, smooth=80)
lk = [np.array([-196, 116, -430]) + (np.array([0, 22, 290]) * u) for u in np.linspace(0, 1, 12)]
obj("Poireau_blanc", tube(lk[:5], 14, 20), "Poireau_blanc", G_FOOD_CRISP, smooth=70)
obj("Poireau_vert", tube(lk[4:], 13, 20), "Poireau_vert", G_FOOD_CRISP, smooth=70)

# --- congélateur : bac à glaçons + sachet de petits pois
it_ = box(-200, -50, FY0 + 10, FY0 + 34, -430, -215)
obj("Bac_a_glacons", it_, "Bac_glacons", G_FOOD, bevel=3)
ic = M()
for i in range(3):
    for j in range(7):
        ic.add(box(-192 + i * 47, -192 + i * 47 + 38, FY0 + 18, FY0 + 33, -424 + j * 29, -424 + j * 29 + 24))
obj("Glacons", ic, "Glacon", G_FOOD, bevel=3)
obj("Sachet_petits_pois", box(-20, 170, FY0 + 10, FY0 + 62, -420, -232), "Sachet_petits_pois", G_FOOD, bevel=14)

# ================================================================= vérifs + exports
bpy.context.view_layer.update()


def extent(names):
    P = np.array([o.matrix_world @ v.co for o in sc.objects if o.type == 'MESH' and o.name in names for v in o.data.vertices]) * 1000
    return P.min(0).round(1), P.max(0).round(1)


def under(e):
    out = []
    for o in sc.objects:
        p = o
        while p is not None:
            if p == e:
                out.append(o.name); break
            p = p.parent
    return out


lo, hi = extent(under(G_FRIDGE))
print("Réfrigérateur (mm, Blender X,Y,Z) min", lo, "max", hi, "taille", (hi - lo).round(1))
lo, hi = extent(under(G_NICHE))
print("Niche min", lo, "max", hi)
print("Objets :", len([o for o in sc.objects if o.type == 'MESH']))

base = os.path.join(OUT, "Schneider_SCRF880S-D")
bpy.ops.export_scene.gltf(filepath=base + ".glb", export_format='GLB', export_yup=True, export_image_format='JPEG')
os.makedirs(os.path.join(OUT, "gltf"), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "gltf", "Schneider_SCRF880S-D.gltf"), export_format='GLTF_SEPARATE',
                          export_yup=True, export_image_format='JPEG')
os.makedirs(os.path.join(OUT, "obj"), exist_ok=True)
bpy.ops.wm.obj_export(filepath=os.path.join(OUT, "obj", "Schneider_SCRF880S-D.obj"), export_materials=True, path_mode='COPY',
                      forward_axis='NEGATIVE_Z', up_axis='Y')
bpy.ops.export_scene.fbx(filepath=base + ".fbx", apply_scale_options='FBX_SCALE_UNITS', object_types={'EMPTY', 'MESH'},
                         path_mode='COPY', embed_textures=True)
bpy.ops.wm.stl_export(filepath=base + "_mm.stl", global_scale=1000.0, forward_axis='Y', up_axis='Z')
bpy.ops.wm.usd_export(filepath=base + ".usdz")
for img in bpy.data.images:
    img.pack()
bpy.ops.wm.save_as_mainfile(filepath=base + ".blend")
print("EXPORT_OK")
