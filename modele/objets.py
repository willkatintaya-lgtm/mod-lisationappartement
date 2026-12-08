"""Objets 3D fournis par le propriétaire (dossier objets/) : chaque glTF (.gltf + .bin + images) est réuni en un seul fichier
JSON, lisible par la page (GLTFLoader) sans autre requête. Les reliefs (normalTexture) sont retirés : ils pèsent lourd pour un grain léger.

Les fichiers de objets/ viennent d'archives reçues : ils sont lus comme des données, jamais exécutés (les scripts de Source/ sont gardés pour mémoire)."""
import base64
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent / "objets"
TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".bin": "application/octet-stream"}


def embarquer(source, sortie):
    """source : chemin du .gltf sous objets/ ; sortie : fichier JSON à écrire."""
    src = RACINE / source
    g = json.loads(src.read_text())
    uri = lambda nom: "data:%s;base64,%s" % (TYPES[Path(nom).suffix.lower()], base64.b64encode((src.parent / Path(nom).name).read_bytes()).decode())
    for m in g.get("materials", []):
        m.pop("normalTexture", None)
    utiles = {t["source"] for t in (g["textures"][m["pbrMetallicRoughness"]["baseColorTexture"]["index"]] for m in g.get("materials", []) if "baseColorTexture" in m.get("pbrMetallicRoughness", {}))}
    for i, im in enumerate(g.get("images", [])):
        # une image qui ne sert plus garde une place (les numéros ne bougent pas) mais ne pèse rien : un pixel
        im["uri"] = uri(im["uri"]) if i in utiles else "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
    for b in g.get("buffers", []):
        b["uri"] = uri(b["uri"])
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(json.dumps(g, separators=(",", ":")))
    return sortie
