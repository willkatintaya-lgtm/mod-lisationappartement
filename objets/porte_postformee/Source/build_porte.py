"""Bloc-porte acoustique postformé Chauvat H.204 x l.73 cm, poussant gauche (Leroy Merlin réf. 63025025),
finition marron foncé, avec béquilles sur rosaces. Construit avec Blender (bpy) + numpy.

Repère de travail (mm) : x vers la droite (vu du côté poussant), y vers le haut (0 = sol),
z vers le côté poussant. Origine finale : au sol, au centre de la baie et au milieu de l'épaisseur de cloison.
Export : 1 unité = 1 m.
"""
import math, os, sys
import numpy as np
import mapbox_earcut as earcut
import bpy

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["out", "tex"]
OUT, TEX = ARGS[0], ARGS[1]
os.makedirs(OUT, exist_ok=True)

ZSHIFT = -36.0   # centre la cloison de 72 mm sur z = 0

# ---------------------------------------------------------------- cotes (mm)
LEAF_W, LEAF_H, LEAF_T = 730.0, 2040.0, 40.0
FLOOR_GAP = 10.0
LIP = 16.0                    # recouvrement du vantail sur l'huisserie
LIP_T, BODY_T = 15.0, 25.0    # épaisseur lèvre (côté tirant) + corps (côté poussant) = 40
JAMB_W, JAMB_D = 45.0, 72.0   # section huisserie 72 x 45
BLOC_W, BLOC_H = 775.0, 2069.0
R_EDGE = 2.0                  # arrondi des chants postformés

x_out = BLOC_W / 2                    # 387.5
x_stop = x_out - JAMB_W               # 342.5 (butée)
x_reb = 351.0                         # fond de feuillure
z_reb = 28.0                          # profondeur de feuillure (côté tirant)
y_head = BLOC_H - JAMB_W              # 2024 dessous de traverse (butée)
y_head_reb = 2032.5

body_x = x_reb - 2.0                  # 349 (jeu 2 mm)
lip_x = LEAF_W / 2                    # 365
y0 = FLOOR_GAP
lip_top = y0 + LEAF_H                 # 2050
body_top = y_head_reb - 2.0           # 2030.5
z_body = (0.0, BODY_T)                # 0..25
z_lip = (-LIP_T, 0.0)                 # -15..0

# panneaux (mesurés sur la photo produit, relatifs au vantail 730 x 2040)
STILE = 110.0
px = lip_x - STILE                    # 255
LOW = (y0 + 214.0, y0 + 769.0)
UP_BOT, UP_SIDE, UP_PEAK = y0 + 870.0, y0 + 1893.0, y0 + 1968.0
# profil de moulure postformée : (retrait mm, profondeur mm)
PROFILE = [(0.0, 0.0), (0.8, 2.2), (2.5, 3.0), (4.5, 4.2), (6.5, 5.5), (8.5, 6.0), (10.5, 5.5),
           (14.0, 4.2), (19.0, 3.2), (24.0, 2.8)]

HANDLE_Y, KEY_Y, BACKSET = 1050.0, 980.0, 40.0
handle_x = body_x - BACKSET           # 309
HINGE_Y = [lip_top - 180.0, (lip_top - 180.0 + y0 + 250.0) / 2, y0 + 250.0]
PIVOT = (-(lip_x + 7.0), -LIP_T / 2)  # axe des paumelles (x, z)


def srgb(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


# ---------------------------------------------------------------- mini-bibliothèque de maillage (numpy)
class M:
    def __init__(self, v=None, f=None):
        self.v = [] if v is None else [np.asarray(p, float) for p in v]
        self.f = [] if f is None else [list(x) for x in f]

    def add(self, other):
        o = len(self.v)
        self.v += other.v
        self.f += [[i + o for i in face] for face in other.f]
        return self

    def V(self):
        return np.array(self.v)


def newell(pts):
    n = np.zeros(3)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n += [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])]
    l = np.linalg.norm(n)
    return n / l if l > 1e-12 else n


def orient(m, want):
    """Retourne chaque face dont la normale ne va pas dans le sens voulu. want(centre, normale)->bool"""
    V = m.V()
    for i, face in enumerate(m.f):
        p = V[face]
        if not want(p.mean(0), newell(p)):
            m.f[i] = face[::-1]
    return m


def fix_volume(m):
    V = m.V()
    vol = 0.0
    for face in m.f:
        for k in range(1, len(face) - 1):
            vol += np.dot(V[face[0]], np.cross(V[face[k]], V[face[k + 1]]))
    if vol < 0:
        m.f = [face[::-1] for face in m.f]
    return m


def tri2d(rings):
    """rings: liste de polylignes Nx2 (1re = contour, suivantes = trous). Retourne (pts, tris)."""
    pts = np.vstack(rings)
    ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
    return pts, earcut.triangulate_float64(pts, ends).reshape(-1, 3)


def offset(poly, d):
    """Décale un polygone fermé CCW vers l'intérieur de d (onglets)."""
    n = len(poly)
    out = []
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        e1, e2 = b - a, c - b
        n1 = np.array([-e1[1], e1[0]]) / np.linalg.norm(e1)
        n2 = np.array([-e2[1], e2[0]]) / np.linalg.norm(e2)
        m = n1 + n2
        m /= np.linalg.norm(m)
        out.append(b + m * d / np.dot(m, n1))
    return np.array(out)


def box(x0, x1, y0_, y1, z0, z1):
    v = [(x0, y0_, z0), (x1, y0_, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0_, z1), (x1, y0_, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return fix_volume(M(v, f))


def prism(poly, t0, t1, axis):
    """Extrude un polygone 2D. axis='y' : poly en (x,z) ; axis='x' : poly en (y,z) ; axis='z' : poly en (x,y)."""
    def P(a, b, t):
        return {"y": (a, t, b), "x": (t, a, b), "z": (a, b, t)}[axis]
    poly = [tuple(p) for p in poly]
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    if area < 0:
        poly = poly[::-1]
    n = len(poly)
    m = M()
    m.v = [np.array(P(a, b, t0)) for a, b in poly] + [np.array(P(a, b, t1)) for a, b in poly]
    _, tris = tri2d([np.asarray(poly, float)])
    for t in tris:
        a, b, c = (int(i) for i in t)
        A, B, C = (np.array(poly[i]) for i in (a, b, c))
        ccw = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]) > 0
        tri = [a, b, c] if ccw else [a, c, b]          # CCW dans le plan (a,b)
        m.f.append(tri[::-1])                          # cap t0
        m.f.append([i + n for i in tri])               # cap t1
    for i in range(n):
        j = (i + 1) % n
        m.f.append([i, j, j + n, i + n])
    return fix_volume(m)


def lathe(profile, seg=48):
    """Révolution autour de l'axe z local d'un profil [(r, z)], fermé sur l'axe aux extrémités si r=0."""
    m = M()
    rings = []
    for r, z in profile:
        if r < 1e-9:
            m.v.append(np.array([0, 0, z])); rings.append([len(m.v) - 1] * seg)
        else:
            idx = []
            for k in range(seg):
                a = 2 * math.pi * k / seg
                m.v.append(np.array([r * math.cos(a), r * math.sin(a), z])); idx.append(len(m.v) - 1)
            rings.append(idx)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            q = [a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]]
            q2 = []
            for i in q:
                if i not in q2:
                    q2.append(i)
            if len(q2) >= 3:
                m.f.append(q2)
    return fix_volume(m)


def tube(path, r, seg=32):
    """Balayage d'un cercle le long d'une polyligne 3D (repères à transport parallèle)."""
    path = np.asarray(path, float)
    T = np.gradient(path, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    ref = np.array([0, 1.0, 0]) if abs(T[0][1]) < 0.9 else np.array([1.0, 0, 0])
    N = np.cross(T[0], ref); N /= np.linalg.norm(N)
    m = M()
    for i, p in enumerate(path):
        if i > 0:
            b = np.cross(T[i - 1], T[i])
            if np.linalg.norm(b) > 1e-9:
                b /= np.linalg.norm(b)
                ang = math.acos(np.clip(np.dot(T[i - 1], T[i]), -1, 1))
                N = N * math.cos(ang) + np.cross(b, N) * math.sin(ang) + b * np.dot(b, N) * (1 - math.cos(ang))
        B = np.cross(T[i], N)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            m.v.append(p + r * (math.cos(a) * N + math.sin(a) * B))
    for i in range(len(path) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            m.f.append([a, b, b + seg, a + seg])
    return m


def transform(m, R=np.eye(3), t=(0, 0, 0), mirror=False):
    m.v = [R @ p + np.asarray(t, float) for p in m.v]
    if mirror:
        m.f = [face[::-1] for face in m.f]
    return m


def rot_to(axis_from, axis_to):
    a = np.asarray(axis_from, float); b = np.asarray(axis_to, float)
    a /= np.linalg.norm(a); b /= np.linalg.norm(b)
    v = np.cross(a, b); c = np.dot(a, b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3) if c > 0 else np.diag([1, -1, -1])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K * (1 / (1 + c))


# ---------------------------------------------------------------- vantail postformé
def panel_outlines():
    low = np.array([[-px, LOW[0]], [px, LOW[0]], [px, LOW[1]], [-px, LOW[1]]])
    top = [[-px, UP_BOT], [px, UP_BOT]]
    for k in range(49):
        t = 1 - 2 * k / 48                      # de +1 (droite) à -1 (gauche)
        x = px * t
        top.append([x, UP_SIDE + (UP_PEAK - UP_SIDE) * (1 + math.cos(math.pi * t)) / 2])
    return [low, np.array(top)]


def relief_face(rect, z0, s):
    """Face moulurée (2 panneaux) ; s=+1 normale +z (côté poussant), s=-1 normale -z (côté tirant)."""
    x0, x1, ya, yb = rect
    outl = panel_outlines()
    outer = np.array([[x0, ya], [x1, ya], [x1, yb], [x0, yb]])
    m = M()
    pts, tris = tri2d([outer] + outl)
    m.v = [np.array([p[0], p[1], z0]) for p in pts]
    m.f = [list(map(int, t)) for t in tris]
    start = len(outer)
    for o in outl:
        prev = list(range(start, start + len(o)))
        start += len(o)
        ring = None
        for d, depth in PROFILE[1:]:
            ring2d = offset(o, d)
            idx = []
            for p in ring2d:
                m.v.append(np.array([p[0], p[1], z0 - s * depth])); idx.append(len(m.v) - 1)
            n = len(idx)
            for k in range(n):
                m.f.append([prev[k], prev[(k + 1) % n], idx[(k + 1) % n], idx[k]])
            prev, ring = idx, ring2d
        _, t2 = tri2d([ring])
        m.f += [[prev[a], prev[b], prev[c]] for a, b, c in t2]
    return orient(m, lambda c, n: n[2] * s > 0)


def loft_edges(xh, ytop, profile, zmid):
    """Chants gauche/haut/droit avec arrondi. profile: [(retrait, z)] du parement vers l'intérieur."""
    path = np.array([[-xh, y0], [-xh, ytop], [xh, ytop], [xh, y0]])
    normals = []
    for i in range(len(path)):
        es = []
        if i > 0: es.append(path[i] - path[i - 1])
        if i < len(path) - 1: es.append(path[i + 1] - path[i])
        ns = [np.array([e[1], -e[0]]) / np.linalg.norm(e) for e in es]   # normale droite = intérieur
        mm = sum(ns); mm /= np.linalg.norm(mm)
        normals.append(mm / np.dot(mm, ns[0]))
    m = M()
    P = len(profile)
    for p, nrm in zip(path, normals):
        for d, z in profile:
            q = p + nrm * d
            m.v.append(np.array([q[0], q[1], z]))
    for i in range(len(path) - 1):
        for k in range(P - 1):
            a, b = i * P + k, i * P + k + 1
            m.f.append([a, b, b + P, a + P])
    return orient(m, lambda c, n: np.dot(n, c - np.array([0, 1030, zmid])) > 0)


def arc_profile(z_face, s, r=R_EDGE, n=5):
    """Arrondi de chant : de (r, z_face) vers (0, z_face - s*r)."""
    pts = []
    for k in range(n + 1):
        a = math.pi / 2 * k / n
        pts.append((r - r * math.sin(a), z_face - s * (r - r * math.cos(a))))
    return pts


def build_leaf():
    m = M()
    m.add(relief_face((-(body_x - R_EDGE), body_x - R_EDGE, y0, body_top - R_EDGE), z_body[1], +1))
    m.add(relief_face((-(lip_x - R_EDGE), lip_x - R_EDGE, y0, lip_top - R_EDGE), z_lip[0], -1))
    m.add(loft_edges(body_x, body_top, arc_profile(z_body[1], +1) + [(0.0, z_body[0])], 12.5))
    m.add(loft_edges(lip_x, lip_top, [(0.0, z_lip[1])] + arc_profile(z_lip[0], -1)[::-1], -7.5))
    # bande de recouvrement (face z=0 côté poussant, entre lèvre et corps)
    poly = [(-lip_x, y0), (-body_x, y0), (-body_x, body_top), (body_x, body_top), (body_x, y0), (lip_x, y0),
            (lip_x, lip_top), (-lip_x, lip_top)]
    pts, tris = tri2d([np.array(poly)])
    r = M([(p[0], p[1], 0.0) for p in pts], [list(map(int, t)) for t in tris])
    m.add(orient(r, lambda c, n: n[2] > 0))
    # chant bas
    poly = [(-lip_x, z_lip[0]), (lip_x, z_lip[0]), (lip_x, 0), (body_x, 0), (body_x, z_body[1]), (-body_x, z_body[1]),
            (-body_x, 0), (-lip_x, 0)]
    pts, tris = tri2d([np.array(poly)])
    b = M([(p[0], y0, p[1]) for p in pts], [list(map(int, t)) for t in tris])
    m.add(orient(b, lambda c, n: n[1] < 0))
    return m


# ---------------------------------------------------------------- huisserie
def build_frame():
    parts = {}
    for side, sgn in (("gauche", -1), ("droit", 1)):
        poly = [(x_out, 0), (x_out, JAMB_D), (x_stop, JAMB_D), (x_stop, z_reb), (x_reb, z_reb), (x_reb, 0)]
        poly = [(sgn * a, b) for a, b in poly]
        if sgn < 0:
            poly = poly[::-1]
        parts[f"Huisserie_montant_{side}"] = prism(poly, 0, BLOC_H, "y")
    tr = prism([(BLOC_H, 0), (BLOC_H, JAMB_D), (y_head, JAMB_D), (y_head, z_reb), (y_head_reb, z_reb), (y_head_reb, 0)],
               -x_stop, x_stop, "x")
    tr.add(box(-x_reb, -x_stop, y_head_reb, BLOC_H, 0, z_reb)).add(box(x_stop, x_reb, y_head_reb, BLOC_H, 0, z_reb))
    parts["Huisserie_traverse"] = tr
    seal = M()
    for sgn in (-1, 1):
        a, b = sorted((sgn * (x_stop + 1.5), sgn * (body_x - 0.5)))
        seal.add(box(a, b, y0 + 2, y_head + 5.5, z_body[1], z_reb))
    seal.add(box(-(body_x - 0.5), body_x - 0.5, y_head + 1.0, y_head + 5.5, z_body[1], z_reb))
    parts["Joint_isophonique"] = seal
    # gâche (côté serrure, à droite)
    g = box(x_reb - 0.2, x_reb + 0.6, HANDLE_Y - 75, HANDLE_Y + 85, 3.0, 24.0)
    parts["Gache"] = g
    parts["Gache_lumiere"] = box(x_reb + 0.2, x_reb + 0.7, HANDLE_Y - 18, HANDLE_Y + 18, 6.5, 19.5)
    # paumelles (noeuds visibles côté tirant)
    pm = M()
    for y in HINGE_Y:
        prof = [(0, -52), (4.5, -52), (6.2, -50.5), (6.5, -48), (6.5, -2), (5.6, -1), (5.6, 1), (6.5, 2),
                (6.5, 48), (6.2, 50.5), (4.5, 52), (0, 52)]
        k = lathe([(r, z) for r, z in prof], 32)
        transform(k, rot_to((0, 0, 1), (0, 1, 0)), (PIVOT[0], y, PIVOT[1]))
        pm.add(k)
        # lames visibles (bord) : fines plaques sur la lèvre et sur l'huisserie
        pm.add(box(PIVOT[0] + 2, -lip_x + 0.5, y - 46, y + 46, z_lip[0] + 1.5, z_lip[0] + 4.0))
    parts["Paumelles"] = pm
    return parts


# ---------------------------------------------------------------- quincaillerie de l'ouvrant
def lever_assembly(z_face, s):
    """Béquille + rosace + rosace à clé, sur la face z_face, sortant vers s (+1 / -1)."""
    out = {}
    ros = lathe([(0, 0), (26, 0), (26, 4.5), (25.3, 6.8), (23.6, 8), (0, 8)], 64)
    neck = lathe([(0, 7), (11, 7), (11, 14), (0, 14)], 40)
    path = [(0, 0, 10.0)]
    for k in range(1, 6):
        path.append((0, 0, 10 + 30 * k / 5))
    for k in range(1, 13):
        a = math.pi / 2 * k / 12
        path.append((-18 + 18 * math.cos(a), 0, 40 + 18 * math.sin(a)))
    for k in range(1, 9):
        path.append((-18 - 112 * k / 8, 0, 58))
    lev = tube(path, 9.5, 36)
    cap = lathe([(0, 3.2), (4.5, 2.9), (7.5, 1.9), (9.0, 0.9), (9.5, 0)], 36)
    transform(cap, rot_to((0, 0, 1), (-1, 0, 0)), (-130, 0, 58))
    cap0 = lathe([(9.5, 0), (0, 0)], 36)
    transform(cap0, np.eye(3), (0, 0, 10.0))
    bq = M().add(ros).add(neck).add(lev).add(cap).add(cap0)
    keyros = lathe([(0, 0), (26, 0), (26, 4.5), (25.3, 6.8), (23.6, 8), (0, 8)], 64)
    # entrée de clé (forme de serrure à clé L)
    a0 = math.atan2(-math.sqrt(4.6 ** 2 - 2.4 ** 2), 2.4)
    hole = [(-2.4, -9.0), (2.4, -9.0)]
    for k in range(31):
        a = a0 + (math.pi - 2 * a0) * k / 30
        hole.append((4.6 * math.cos(a), 4.0 + 4.6 * math.sin(a)))
    keyh = prism(hole, 7.95, 8.6, "z")
    D = np.diag([1, 1, s])
    mir = s < 0
    for name, m, y in (("Bequille", bq, HANDLE_Y), ("Rosace_cle", keyros, KEY_Y), ("Entree_cle", keyh, KEY_Y)):
        transform(m, D, (handle_x, y, z_face), mirror=mir)
        out[name] = m
    return out


def build_lock():
    m = M()
    m.add(box(body_x - 1.2, body_x + 0.05, HANDLE_Y - 150, HANDLE_Y + 85, 2.5, 22.5))   # têtière
    latch = M()
    # pêne demi-tour biseauté (côté poussant = biseau vers +z)
    poly = [(body_x, 6.0), (body_x + 11, 6.0), (body_x + 11, 13.0), (body_x, 19.0)]
    latch.add(prism(poly, HANDLE_Y - 14, HANDLE_Y + 14, "y"))
    bolt = box(body_x - 0.3, body_x + 0.4, KEY_Y - 12, KEY_Y + 12, 7.5, 17.5)
    return {"Serrure_tetiere": m, "Pene_demi_tour": latch, "Pene_dormant": bolt}


# ---------------------------------------------------------------- Blender
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'


def material(name, rgb, rough, metal=0.0, tex=None, normal=None, nstrength=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    col = (*[srgb(c) for c in rgb], 1.0)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    mat.diffuse_color = col
    if tex:
        it = nt.nodes.new("ShaderNodeTexImage")
        it.image = bpy.data.images.load(os.path.abspath(tex))
        nt.links.new(it.outputs["Color"], b.inputs["Base Color"])
    if normal:
        nm = nt.nodes.new("ShaderNodeTexImage")
        nm.image = bpy.data.images.load(os.path.abspath(normal))
        nm.image.colorspace_settings.name = 'Non-Color'
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = nstrength
        nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    return mat


MAT_WOOD = material("Bois_peint_marron_fonce", (74, 53, 40), 0.55, 0.0,
                    f"{TEX}/bois_couleur.jpg", f"{TEX}/bois_normal.jpg", 0.3)
MAT_BLACK = material("Bequille_noir_mat", (24, 24, 24), 0.42, 0.6)
MAT_HOLE = material("Entree_de_cle", (5, 5, 5), 0.9, 0.0)
MAT_NICKEL = material("Acier_nickele_satine", (200, 200, 198), 0.32, 1.0)
MAT_SEAL = material("Joint_caoutchouc_gris", (98, 98, 98), 0.85, 0.0)


def to_blender(p):
    x, y, z = p
    return (x * 0.001, -(z + ZSHIFT) * 0.001, y * 0.001)


def make_obj(name, m, mat, smooth_angle=30, grain="v", parent=None, bevel=0.0):
    V = m.V()
    me = bpy.data.meshes.new(name)
    me.from_pydata([to_blender(p) for p in V], [], m.f)
    me.validate()
    # UV par projection boîte dans le repère de travail (grain vertical ou horizontal)
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        idx = [me.loops[li].vertex_index for li in poly.loop_indices]
        n = np.abs(newell(V[idx]))
        ax = int(np.argmax(n))
        for li in poly.loop_indices:
            x, y, z = V[me.loops[li].vertex_index]
            a, b = {2: (x, y), 0: (z, y), 1: (x, z)}[ax]
            if grain == "h":
                a, b = b, a
            uv.data[li].uv = ((a + 365.0) / 730.0, b / 2040.0)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    me.materials.append(mat)
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=0.00001)
    bpy.ops.object.mode_set(mode='OBJECT')
    if bevel > 0:
        mod = ob.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel * 0.001; mod.segments = 2
        mod.limit_method = 'ANGLE'; mod.angle_limit = math.radians(60)
        mod.harden_normals = False
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_angle))
    ob.select_set(False)
    if parent is not None:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


root = bpy.data.objects.new("Bloc_porte_postforme_204x73_poussant_gauche", None)
sc.collection.objects.link(root)
frame_grp = bpy.data.objects.new("Huisserie", None); sc.collection.objects.link(frame_grp); frame_grp.parent = root
pivot = bpy.data.objects.new("Ouvrant", None)
sc.collection.objects.link(pivot)
pivot.location = to_blender((PIVOT[0], 0, PIVOT[1]))
pivot.parent = root
bpy.context.view_layer.update()

# huisserie
fp = build_frame()
for name, m in fp.items():
    if name.startswith("Huisserie"):
        make_obj(name, m, MAT_WOOD, grain="h" if "traverse" in name else "v", parent=frame_grp, bevel=1.5)
    elif name == "Joint_isophonique":
        make_obj(name, m, MAT_SEAL, parent=frame_grp, bevel=0.8)
    elif name == "Gache_lumiere":
        make_obj(name, m, MAT_HOLE, parent=frame_grp)
    else:
        make_obj(name, m, MAT_NICKEL, parent=frame_grp, smooth_angle=40)

# ouvrant
make_obj("Vantail", build_leaf(), MAT_WOOD, smooth_angle=30, parent=pivot)
for name, m in build_lock().items():
    make_obj(name, m, MAT_NICKEL, parent=pivot, smooth_angle=40)
for side, z, s in (("cote_poussant", z_body[1], +1), ("cote_tirant", z_lip[0], -1)):
    for name, m in lever_assembly(z, s).items():
        make_obj(f"{name}_{side}", m, MAT_HOLE if name == "Entree_cle" else MAT_BLACK, smooth_angle=50, parent=pivot)

# vérification
bpy.context.view_layer.update()
pts = np.array([o.matrix_world @ v.co for o in sc.objects if o.type == 'MESH' for v in o.data.vertices])
ext = (pts.max(0) - pts.min(0)) * 1000
print(f"Boîte englobante (mm, Blender XYZ) : {ext.round(1)}")
leaf = bpy.data.objects["Vantail"]
lp = np.array([leaf.matrix_world @ v.co for v in leaf.data.vertices])
for o in sc.objects:
    if o.type == 'MESH':
        q = np.array([o.matrix_world @ v.co for v in o.data.vertices]) * 1000
        print(f"  {o.name:32s} Zmin {q[:,2].min():8.1f} Zmax {q[:,2].max():8.1f}")
print(f"Vantail (mm) : {((lp.max(0) - lp.min(0)) * 1000).round(1)}")

# ---------------------------------------------------------------- exports
base = os.path.join(OUT, "Porte_postformee_204x73")
bpy.ops.export_scene.gltf(filepath=base + ".glb", export_format='GLB', export_yup=True, export_image_format='JPEG')
os.makedirs(os.path.join(OUT, "gltf"), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "gltf", "Porte_postformee_204x73.gltf"),
                          export_format='GLTF_SEPARATE', export_yup=True, export_image_format='JPEG')
os.makedirs(os.path.join(OUT, "obj"), exist_ok=True)
bpy.ops.wm.obj_export(filepath=os.path.join(OUT, "obj", "Porte_postformee_204x73.obj"), export_materials=True,
                      path_mode='COPY', forward_axis='NEGATIVE_Z', up_axis='Y')
bpy.ops.export_scene.fbx(filepath=base + ".fbx", apply_scale_options='FBX_SCALE_UNITS', object_types={'EMPTY', 'MESH'},
                         path_mode='COPY', embed_textures=True)
bpy.ops.wm.stl_export(filepath=base + "_mm.stl", global_scale=1000.0, forward_axis='Y', up_axis='Z')
bpy.ops.wm.usd_export(filepath=base + ".usdz")
for img in bpy.data.images:
    img.pack()
bpy.ops.wm.save_as_mainfile(filepath=base + ".blend")
print("EXPORT_OK")
