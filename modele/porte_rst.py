#!/usr/bin/env python3
"""Porte pliante-pivotante 1/3 – 2/3 (type « Raumspartür RST ») posée dans une ouverture de l'appartement.

Le dossier d'origine (portes/source/) décrit la porte pour une baie de 1 060 × 2 130 mm dans un mur de 145 mm.
Ici ses pièces (visionneuse/model.json, en mm) sont remises aux cotes de chaque ouverture :

- largeur : les pièces de chaque zone (côté serrure, doigt de guidage, pli, côté pivot) sont décalées d'un bloc, ce qui
  garde la quincaillerie à sa taille réelle ; le pli reste au tiers et le doigt de guidage reste le symétrique du
  pivot par rapport au pli, condition pour que la porte se replie à plat ;
- hauteur : tout ce qui est au-dessus de 1,30 m est décalé d'un bloc ;
- épaisseur du mur : la coquille de l'huisserie côté pièce est rapprochée et les ailes qui s'emboîtent sont raccourcies.
  Le profil du dossier ne descend pas sous 105 mm de mur environ : sur une cloison de 70 mm c'est une adaptation d'étude.

Repère de la porte, en mm : X = largeur (pivot en +X, serrure en −X), Y = épaisseur du mur (−Y = côté où part le
grand vantail, appelé « couloir » ; +Y = côté où part le pli, appelé « pièce »), Z = hauteur.
Mouvement : le vantail 1/3 tourne de −t autour du pivot, le vantail 2/3 de +t autour des paumelles, qui suivent le
vantail 1/3 ; son doigt de guidage coulisse dans le rail. t va de 0 (fermée) à 90° (repliée contre le montant).
"""
import base64
import json
import math
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).resolve().parent.parent / "portes" / "source"
MUR_Y0 = -10.53                      # face « couloir » du mur dans le repère de la porte
SANS = ("Mur 145", "cadre de renfort", "âme aggloméré", "coffre à mortaiser")   # contexte et pièces cachées dans le vantail
NOEUDS = {"static": "bati", "leaf13": "vantail13", "leaf23": "vantail23", "handle": "vantail23", "latch": "vantail23", "glider": "coulisseau"}
MATIERES = {   # couleur du dossier, métal, rugosité
    "alu": ((0.78, 0.79, 0.80), 0.9, 0.42), "hpl": ((0.95, 0.95, 0.93), 0.0, 0.55), "inox": ((0.75, 0.76, 0.77), 1.0, 0.32),
    "zinc": ((0.62, 0.64, 0.67), 0.9, 0.5), "brass": ((0.80, 0.64, 0.28), 1.0, 0.4), "tpe": ((0.12, 0.12, 0.13), 0.0, 0.85),
    "brush": ((0.2, 0.2, 0.22), 0.0, 0.95), "pom": ((0.20, 0.20, 0.21), 0.0, 0.7), "dark": ((0.08, 0.08, 0.09), 0.3, 0.6)}


def source():
    brut = json.loads((SOURCE / "visionneuse" / "model.json").read_text())
    pieces = []
    for r in brut[1:]:
        if any(s in r["n"] for s in SANS):
            continue
        v = np.frombuffer(base64.b64decode(r["p"]), dtype=np.float32).reshape(-1, 3).astype(float)
        t = np.frombuffer(base64.b64decode(r["i"]), dtype=np.uint16 if r["u16"] else np.uint32).reshape(-1, 3).astype(np.int64)
        pieces.append({"nom": r["n"], "noeud": NOEUDS[r["g"]], "mat": r["m"], "v": v, "t": t})
    return brut[0]["meta"], pieces


def adapter(largeur, hauteur, mur):
    """Porte aux cotes d'une baie brute largeur × hauteur dans un mur d'épaisseur mur (mm). Renvoie (cotes, pièces)."""
    R, pieces = source()
    a = (R["WO_W"] - largeur) / 2                       # ce que chaque montant se rapproche de l'axe
    dz = hauteur - R["WO_H"]
    chant = R["X_LEAF"] - a                             # chants des vantaux, de part et d'autre de l'axe
    pivot = R["PX"] - a
    part13 = (R["X_LEAF"] - R["X_J13"]) / (2 * R["X_LEAF"])      # part du petit vantail : un tiers
    d_pli = (chant - part13 * 2 * chant) - R["X_J13"]            # décalage de la zone du pli
    pli = R["HX"] + d_pli
    doigt = 2 * pli - pivot                             # symétrique du pivot par rapport au pli
    d_doigt = doigt - R["GX"]
    assert -394 + a < -199 + d_doigt and -88 + d_doigt < 110 + d_pli and 215 + d_pli < 434 - a, "ouverture trop étroite pour cette porte"

    aile_a = min(92.0, mur + MUR_Y0 - 2.5)             # bout des ailes de la coquille côté couloir : 2,5 mm avant la face côté pièce
    dy = mur - (R["WALL_Y1"] - R["WALL_Y0"])
    bas_b = max(47.0 + dy, 45.0)                        # bout de l'aile de la coquille côté pièce
    assert aile_a > 46, "mur trop mince pour cette huisserie"

    for p in pieces:
        v = p["v"]
        x = v[:, 0].copy()
        v[:, 0] += np.select([x < -300, x < 0, x < 300], [a, d_doigt, d_pli], -a)
        v[v[:, 2] >= 1300, 2] += dz
        y = v[:, 1]
        if "coquille feuillure" in p["nom"]:
            v[:, 1] = np.where(y > 43, 43 + (y - 43) * (aile_a - 43) / (92 - 43), y)
        elif "coquille contre" in p["nom"]:
            v[:, 1] = np.where(y >= 136.9, y + dy, bas_b + (y - 47) * (137 + dy - bas_b) / 90)
    cotes = {"largeur": largeur, "hauteur": hauteur, "mur": mur, "pivot": [pivot, 0.0], "pli": [pli, R["HY"]], "doigt": [doigt, 0.0],
             "chant": chant, "nu": R["X_REV"] - a, "bas": R["ZB"], "haut": R["ZT"] + dz, "ep": R["T"],
             "vantail13": chant - (R["X_J13"] + d_pli), "vantail23": chant + R["X_J23"] + d_pli, "bequille": R["HZ"]}
    return cotes, pieces


def rot(p, c, ang):
    """Tourne les points p (n × 2) de ang (rad, sens trigo) autour de c."""
    co, si = math.cos(ang), math.sin(ang)
    d = np.asarray(p, float) - c
    return np.stack([c[0] + d[:, 0] * co - d[:, 1] * si, c[1] + d[:, 0] * si + d[:, 1] * co], axis=1)


def poses(c, t):
    """Transformations planes (centre, angle, glissement) de chaque nœud mobile, à l'angle d'ouverture t (rad)."""
    P, H, G = (np.array(c[k]) for k in ("pivot", "pli", "doigt"))
    Ht = rot([H], P, -t)[0]                              # les paumelles suivent le vantail 1/3
    Gt = Ht + rot([G - H], (0, 0), t)[0]                 # le doigt de guidage reste dans le rail (y = 0)
    assert abs(Gt[1]) < 1e-6
    return {"vantail13": (P, -t, (0, 0)), "vantail23": (H, t, Ht - H), "coulisseau": (G, 0.0, Gt - G)}


def bouger(pts, pose):
    centre, ang, glisse = pose
    return rot(pts, centre, ang) + glisse


def enveloppe(pts):
    """Enveloppe convexe (chaîne monotone), sens trigo."""
    pts = sorted(set((round(float(x), 3), round(float(y), 3)) for x, y in pts))
    def demi(suite):
        h = []
        for q in suite:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h[:-1]
    return demi(pts) + demi(pts[::-1])


def normales(v, t):
    n = np.zeros_like(v)
    f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])   # pondérées par l'aire
    for i in range(3):
        np.add.at(n, t[:, i], f)
    lg = np.linalg.norm(n, axis=1)
    lg[lg < 1e-12] = 1
    return n / lg[:, None]


def poser(cle, nom, centre, u, v, largeur, hauteur, mur, sortie):
    """Place la porte dans l'appartement et écrit sortie/cle.json (glTF en un seul fichier, repère de la page : mètres, Y en haut).

    centre : milieu de l'ouverture sur la face « couloir » du mur (cm). u : direction du côté pivot. v : direction de la pièce,
    où part le pli. Renvoie ce dont la page, le plan et Blender ont besoin (cm).
    """
    c, pieces = adapter(largeur * 10, hauteur * 10, mur * 10)
    centre, u, v = np.array(centre, float), np.array(u, float), np.array(v, float)
    sens = float(np.sign(u[0] * v[1] - u[1] * v[0]))     # −1 : porte en miroir du dossier (pivot à gauche vu du couloir)
    plan = lambda p: centre + np.outer(np.asarray(p, float)[:, 0] / 10, u) + np.outer((np.asarray(p, float)[:, 1] - MUR_Y0) / 10, v)

    # ---- glTF : un nœud par ensemble mobile, une primitive par matière
    blocs, vues, accesseurs, matieres, noeuds = [], [], [], [], []
    def tampon(tab, cible):
        brut = tab.tobytes()
        vues.append({"buffer": 0, "byteOffset": sum(len(b) for b in blocs), "byteLength": len(brut), "target": cible})
        blocs.append(brut + b"\0" * (-len(brut) % 4))
        return len(vues) - 1
    for m, (coul, metal, rug) in MATIERES.items():
        matieres.append({"name": "rst_" + m, "pbrMetallicRoughness": {"baseColorFactor": [*coul, 1], "metallicFactor": metal, "roughnessFactor": rug}})
    ordre = list(MATIERES)
    for noeud in ("bati", "vantail13", "vantail23", "coulisseau"):
        prims = []
        for m in ordre:
            lot = [p for p in pieces if p["noeud"] == noeud and p["mat"] == m]
            if not lot:
                continue
            pos, nor, tri, n0 = [], [], [], 0
            for p in lot:
                xy = plan(p["v"][:, :2])
                w = np.stack([xy[:, 0] / 100, p["v"][:, 2] / 1000, -xy[:, 1] / 100], axis=1)   # repère de la page
                t = p["t"] if sens > 0 else p["t"][:, ::-1]
                pos.append(w); nor.append(normales(w, t)); tri.append(t + n0); n0 += len(w)
            pos, nor, tri = np.concatenate(pos).astype(np.float32), np.concatenate(nor).astype(np.float32), np.concatenate(tri)
            petit = len(pos) < 65536
            accesseurs += [
                {"bufferView": tampon(pos, 34962), "componentType": 5126, "count": len(pos), "type": "VEC3", "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
                {"bufferView": tampon(nor, 34962), "componentType": 5126, "count": len(nor), "type": "VEC3"},
                {"bufferView": tampon(tri.astype(np.uint16 if petit else np.uint32), 34963), "componentType": 5123 if petit else 5125, "count": tri.size, "type": "SCALAR"}]
            k = len(accesseurs)
            prims.append({"attributes": {"POSITION": k - 3, "NORMAL": k - 2}, "indices": k - 1, "material": ordre.index(m)})
        noeuds.append({"name": f"{cle}_{noeud}", "mesh": len(noeuds), "_prims": prims})
    brut = b"".join(blocs)
    gltf = {"asset": {"version": "2.0", "generator": "modele/porte_rst.py"}, "scene": 0, "scenes": [{"name": cle, "nodes": [len(noeuds)]}],
            "nodes": [{"name": n["name"], "mesh": n["mesh"]} for n in noeuds] + [{"name": cle, "children": list(range(len(noeuds)))}],
            "meshes": [{"name": n["name"], "primitives": n["_prims"]} for n in noeuds], "materials": matieres, "accessors": accesseurs,
            "bufferViews": vues, "buffers": [{"byteLength": len(brut), "uri": "data:application/octet-stream;base64," + base64.b64encode(brut).decode()}]}
    sortie.mkdir(parents=True, exist_ok=True)
    (sortie / f"{cle}.json").write_text(json.dumps(gltf, separators=(",", ":")))

    # ---- encombrements au sol : vantaux seuls, puis avec les béquilles
    X, e = c["chant"], c["ep"] / 2
    x13, x23 = X - c["vantail13"], c["vantail23"] - X
    v13, v23 = [(x13, -e), (X, -e), (X, e), (x13, e)], [(-X, -e), (x23, -e), (x23, e), (-X, e)]
    mobiles = {n: np.concatenate([p["v"][:, :2] for p in pieces if p["noeud"] == n]) for n in ("vantail13", "vantail23")}
    ouvert = poses(c, math.pi / 2)
    tout = np.concatenate([bouger(mobiles[n], ouvert[n]) for n in mobiles])
    paquet = np.concatenate([bouger(v13, ouvert["vantail13"]), bouger(v23, ouvert["vantail23"])])
    balaye = []
    for i in range(19):
        ps = poses(c, math.radians(5 * i))
        balaye += list(bouger(v13, ps["vantail13"])) + list(bouger(v23, ps["vantail23"]))
    boite = lambda p: [[round(float(x), 2), round(float(y), 2)] for x, y in plan([(p[:, 0].min(), p[:, 1].min()), (p[:, 0].max(), p[:, 1].min()),
                                                                                (p[:, 0].max(), p[:, 1].max()), (p[:, 0].min(), p[:, 1].max())])]
    pt = lambda q: [round(float(x), 3) for x in plan([q])[0]]
    cm = lambda mm: round(float(mm) / 10, 1)
    return {
        "cle": cle, "nom": nom, "fichier": f"portes/{cle}.json", "sens": sens,
        "pivot": pt(c["pivot"]), "pli": pt(c["pli"]), "doigt": pt(c["doigt"]),
        "z0": cm(c["bas"]), "z1": cm(c["haut"]),
        "ferme": boite(np.array(v13 + v23)), "ouvert": boite(paquet), "debattement": [[round(x, 2), round(y, 2)] for x, y in enveloppe(plan(balaye))],
        "vantaux": [[pt(q) for q in v13], [pt(q) for q in v23]],
        "cotes": {"baie": [largeur, hauteur], "mur": mur, "entre_montants": cm(2 * c["nu"]), "passage_ouvert": cm(2 * c["nu"] - (c["nu"] - paquet[:, 0].min())),
                  "vantail13": cm(c["vantail13"]), "vantail23": cm(c["vantail23"]), "hauteur_vantail": cm(c["haut"] - c["bas"]), "paquet": cm(np.ptp(paquet[:, 0])),
                  "saillie_couloir": cm(MUR_Y0 - paquet[:, 1].min()), "saillie_piece": cm(paquet[:, 1].max() - (MUR_Y0 + mur * 10)),
                  "saillie_couloir_bequille": cm(MUR_Y0 - tout[:, 1].min()), "bequille_cote_pivot": cm(tout[:, 0].max() - c["nu"]), "bequille": cm(c["bequille"])},
    }


if __name__ == "__main__":   # essai : les cotes de la porte pour une baie donnée, en cm
    import sys
    import tempfile
    l, h, m = (float(x) for x in sys.argv[1:4]) if len(sys.argv) > 3 else (70, 215, 7)
    d = poser("essai", "Essai", (0, 0), (1, 0), (0, 1), l, h, m, Path(tempfile.mkdtemp()))
    print(json.dumps({k: d[k] for k in ("cotes", "pivot", "pli", "doigt", "ouvert", "ferme")}, indent=1))
