"""Modèle 3D de la suspension IKEA KRANBALK (beige), construit avec Blender (bpy).
Dimensions IKEA : hauteur 37 cm, largeur 49 cm, globes Ø 13 cm.
Origine = point de fixation au plafond (centre du haut de la rosace), la lampe pend vers -Z.
Unités Blender : mètres.
"""
import math, os, sys
import bpy
import bmesh
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "out"
os.makedirs(OUT, exist_ok=True)
CM = 0.01

# ---------- paramètres (cm) ----------
H_TOTAL = 37.0
W_TARGET = 49.0
GLOBE_R = 6.5
CANOPY_R, CANOPY_H = 5.5, 4.0
COLLAR_R, COLLAR_H = 1.1, 2.0
ROD_R = 0.7
TUBE_R = 1.9
STUB = 5.5           # longueur du tube derrière la tige
CUP_R, CUP_T = 3.0, 1.2   # coupelle entre tube et globe
GLOBE_INSET = 1.0    # le globe s'emboîte dans la coupelle
PITCH = 6.3          # entraxe vertical des bras
# angle de chaque bras en plan (degrés, depuis +X), du haut vers le bas
ARM_ANGLES = [105.0, 15.0, 200.0]

z_axes = [-(H_TOTAL - GLOBE_R) + PITCH * i for i in (2, 1, 0)]  # haut, milieu, bas


def srgb_to_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


# ---------- scène propre ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

# ---------- matériaux ----------
def make_mat(name, rgb, rough, metal=0.0, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*[srgb_to_lin(v) for v in rgb], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*[srgb_to_lin(v) for v in rgb], 1.0)
    return m

MAT_METAL = make_mat("Acier_laque_beige", (181, 174, 154), 0.62, 0.0)
MAT_GLASS = make_mat("Verre_opale_blanc", (243, 243, 240), 0.35, 0.0)

# ---------- helpers ----------
def finish(obj, mat, name, bevel=0.0, smooth=True):
    obj.name = name
    obj.data.name = name
    obj.data.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel * CM
        mod.segments = 3
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(40)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if smooth:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    obj.select_set(False)
    return obj


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=MAT_METAL, bevel=0.0, verts=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r * CM, depth=depth * CM,
                                        location=[v * CM for v in loc], rotation=rot)
    return finish(bpy.context.active_object, mat, name, bevel)


def sphere(name, r, loc, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r * CM,
                                         location=[v * CM for v in loc])
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    o.select_set(False)
    return o


# ---------- longueur des bras ajustée pour 49 cm de large ----------
def footprint(L):
    xs, ys = [], []
    for a in ARM_ANGLES:
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        R = L + CUP_T + GLOBE_R - GLOBE_INSET
        for s in (R + GLOBE_R, -STUB):
            p = d * s
            xs.append(p.x); ys.append(p.y)
        c = d * R
        for k in (-1, 1):
            xs.append(c.x + k * GLOBE_R); ys.append(c.y + k * GLOBE_R)
    xs.append(CANOPY_R); xs.append(-CANOPY_R); ys.append(CANOPY_R); ys.append(-CANOPY_R)
    return max(max(xs) - min(xs), max(ys) - min(ys))

lo, hi = 5.0, 40.0
for _ in range(60):
    mid = (lo + hi) / 2
    if footprint(mid) > W_TARGET:
        hi = mid
    else:
        lo = mid
L_ARM = lo
print(f"Longueur bras (tige -> bout du tube) : {L_ARM:.2f} cm, emprise {footprint(L_ARM):.2f} cm")

# ---------- construction ----------
parts = []
parts.append(cyl("Rosace", CANOPY_R, CANOPY_H, (0, 0, -CANOPY_H / 2), bevel=0.35, verts=96))
parts.append(cyl("Manchon_haut", COLLAR_R, COLLAR_H, (0, 0, -CANOPY_H - COLLAR_H / 2), bevel=0.1))

rod_top = -CANOPY_H - COLLAR_H
rod_bot = z_axes[-1] - TUBE_R * 0.6
parts.append(cyl("Tige_centrale", ROD_R, rod_top - rod_bot, (0, 0, (rod_top + rod_bot) / 2), verts=32))

for i, (a, z) in enumerate(zip(ARM_ANGLES, z_axes), start=1):
    ar = math.radians(a)
    d = Vector((math.cos(ar), math.sin(ar), 0))
    # bague de raccord sur la tige, juste au-dessus du bras
    parts.append(cyl(f"Bague_{i}", ROD_R + 0.15, 0.8, (0, 0, z + TUBE_R + 0.4), bevel=0.05, verts=32))
    # tube horizontal : de -STUB à +L_ARM le long de d
    length = L_ARM + STUB
    center = d * ((L_ARM - STUB) / 2)
    rot = (Matrix.Rotation(ar, 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'Y')).to_euler()
    parts.append(cyl(f"Bras_{i}", TUBE_R, length, (center.x, center.y, z), rot=rot, bevel=0.25))
    # coupelle porte-globe
    c = d * (L_ARM + CUP_T / 2)
    parts.append(cyl(f"Coupelle_{i}", CUP_R, CUP_T, (c.x, c.y, z), rot=rot, bevel=0.3))
    # globe en verre opale
    g = d * (L_ARM + CUP_T + GLOBE_R - GLOBE_INSET)
    sphere(f"Globe_{i}", GLOBE_R, (g.x, g.y, z), MAT_GLASS)

# ---------- regroupement sous un parent ----------
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
root = bpy.context.active_object
root.name = "KRANBALK_suspension_beige"
for o in list(bpy.data.objects):
    if o is not root:
        o.parent = root

# vérif dimensions
mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
size = (maxs - mins) / CM
print(f"Boîte englobante (cm) : X {size.x:.1f}  Y {size.y:.1f}  Z {size.z:.1f}")

# ---------- exports ----------
base = os.path.join(OUT, "KRANBALK")
bpy.ops.wm.save_as_mainfile(filepath=base + ".blend")
bpy.ops.export_scene.gltf(filepath=base + ".glb", export_format='GLB', export_yup=True)
os.makedirs(os.path.join(OUT, "gltf"), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "gltf", "KRANBALK.gltf"), export_format='GLTF_SEPARATE', export_yup=True)
bpy.ops.wm.obj_export(filepath=base + ".obj", export_materials=True, forward_axis='NEGATIVE_Z', up_axis='Y')
bpy.ops.export_scene.fbx(filepath=base + ".fbx", apply_scale_options='FBX_SCALE_UNITS', object_types={'EMPTY', 'MESH'})
# (le .ply et le .3mf sont générés ensuite depuis le .glb avec trimesh, voir README)
# STL en millimètres (convention impression 3D)
bpy.ops.wm.stl_export(filepath=base + "_mm.stl", global_scale=1000.0, forward_axis='Y', up_axis='Z')
bpy.ops.wm.usd_export(filepath=base + ".usdz")
print("EXPORT_OK")
