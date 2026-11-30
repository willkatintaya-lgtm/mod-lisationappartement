# Modélisation de l'appartement

Objectif : un modèle précis de l'appartement pour préparer des travaux.

## Organisation

- `mesures/brut/` : sources d'origine (croquis, transcription de la dictée, photos de la vasque). On n'y touche pas.
- `mesures/mesures.yaml` : mesures nettoyées et structurées. C'est **la référence unique**.
- `mesures/NETTOYAGE.md` : corrections, vérifications croisées et questions en suspens.

## Prochaines étapes

1. Répondre aux questions de `NETTOYAGE.md` et compléter les mesures manquantes.
2. Générer à partir de `mesures.yaml` :
   - un plan 2D coté (PDF/SVG, plus DXF pour les artisans) ;
   - une maquette 3D au format IFC (ouvrable dans FreeCAD ou BlenderBIM) ;
   - une vue 3D dans le navigateur.
