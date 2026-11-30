# Modélisation de l'appartement

Objectif : un modèle précis de l'appartement pour préparer des travaux.

## Organisation

- `mesures/brut/` : sources d'origine (croquis, transcription de la dictée, photos de la vasque). On n'y touche pas.
- `mesures/mesures.yaml` : mesures nettoyées, avec leur source et leur statut.
- `mesures/NETTOYAGE.md` : corrections, vérifications croisées et questions en suspens.
- `modele/parametres.yaml` : **toutes les cotes utilisées par le modèle**, chacune marquée `mesure`, `deduit` ou `proxy`.
- `modele/generer.py` : le script qui construit tout à partir des paramètres.
- `sorties/` : les fichiers générés.
  - `appartement.ifc` : maquette 3D, à ouvrir dans FreeCAD (Fichier → Ouvrir).
  - `plan_2d.pdf` / `.png` / `.svg` : plan coté.
  - `vue3d.html` : vue 3D pour navigateur.

## Modifier le modèle

1. Changer une valeur dans `modele/parametres.yaml`.
2. Relancer :

```bash
pip install ifcopenshell matplotlib pyyaml
python3 modele/generer.py
```

Les trois sorties sont régénérées.
