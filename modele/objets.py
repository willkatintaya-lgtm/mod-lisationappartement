"""Objets 3D fournis par le propriétaire (dossier objets/) : chaque glTF (.gltf + .bin + images) est réuni en un seul fichier
JSON, lisible par la page (GLTFLoader) sans autre requête. Les reliefs (normalTexture) sont retirés : ils pèsent lourd pour un grain léger.

Les images sont rangées dans le tampon binaire (bufferView), comme dans les autres modèles de la page : une image donnée en
adresse « data: » n'est pas chargée par la page publiée (elle y est refusée), et tout le modèle manque alors.

Les fichiers de objets/ viennent d'archives reçues : ils sont lus comme des données, jamais exécutés (les scripts de Source/ sont gardés pour mémoire)."""
import base64
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent / "objets"
TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}


def embarquer(source, sortie, sans=(), sans_textures=False):
    """source : chemin du .gltf sous objets/ ; sortie : fichier JSON à écrire.
    sans : noms de nœuds à retirer de la scène (avec leurs enfants) ; sans_textures : matières en couleur unie."""
    src = RACINE / source
    g = json.loads(src.read_text())
    assert len(g.get("buffers", [])) == 1, "un seul tampon attendu"
    tampon = bytearray((src.parent / Path(g["buffers"][0]["uri"]).name).read_bytes())
    if sans:   # nœuds retirés : ils ne sont plus rattachés à rien
        retires = {i for i, n in enumerate(g["nodes"]) if n.get("name") in sans}
        for n in g["nodes"]:
            if "children" in n:
                n["children"] = [c for c in n["children"] if c not in retires]
        for sc in g.get("scenes", []):
            sc["nodes"] = [c for c in sc["nodes"] if c not in retires]
    for m in g.get("materials", []):
        m.pop("normalTexture", None)
        m.pop("extensions", None)   # transmission, intensité d'émission : la page s'en passe (verre en simple transparence)
        if sans_textures:
            m.get("pbrMetallicRoughness", {}).pop("baseColorTexture", None)
    g.pop("extensionsUsed", None); g.pop("extensionsRequired", None)
    # textures encore utilisées (couleur) : elles seules sont gardées, renumérotées
    gardees = []
    for m in g.get("materials", []):
        t = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if t:
            if t["index"] not in gardees:
                gardees.append(t["index"])
            t["index"] = gardees.index(t["index"])
    textures, images = [], []
    for i in gardees:
        t = dict(g["textures"][i]); im = g["images"][t["source"]]
        nom = Path(im["uri"]).name
        while len(tampon) % 4:
            tampon.append(0)
        octets = (src.parent / nom).read_bytes()
        g["bufferViews"].append({"buffer": 0, "byteOffset": len(tampon), "byteLength": len(octets)})
        tampon.extend(octets)
        images.append({"name": im.get("name", nom), "mimeType": TYPES[Path(nom).suffix.lower()], "bufferView": len(g["bufferViews"]) - 1})
        t["source"] = len(images) - 1; textures.append(t)
    for cle, v in (("textures", textures), ("images", images)):
        if v:
            g[cle] = v
        else:
            g.pop(cle, None)
    if not textures:
        g.pop("samplers", None)
    while len(tampon) % 4:
        tampon.append(0)
    g["buffers"] = [{"byteLength": len(tampon), "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(tampon)).decode()}]
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(json.dumps(g, separators=(",", ":")))
    return sortie
