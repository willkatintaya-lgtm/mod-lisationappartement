import math
import numpy as np
import mapbox_earcut as earcut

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


