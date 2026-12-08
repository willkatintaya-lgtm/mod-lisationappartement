# Kitchenette : décisions retenues (08/12/2026)

Validées par le propriétaire (« on a terminé la modélisation »). Branche : `claude/zone-kitchenette`.
Repère de l'appartement, en cm : x depuis le mur de la fenêtre, y depuis le mur du radiateur, z depuis le sol.
Origine de chaque cote : **mesure**, **deduit**, **proxy** (supposé), **fiche** (fiche produit), **projet** (choix).

## 1. Mur du placard (petit mur à droite de la niche, face x = 375, de y = 78 à 165,5) : capot pliant + table

| Élément | Cotes | Origine |
|---|---|---|
| Mur disponible | 87,5 (y 78 → 165,5) | deduit de deux proxys (porte 73, 5 cm à l'angle) |
| Panneau mural contreplaqué 18 | y 78,75 → 165,25, z 36 → 211,5, x 371,2 → 373 (sur tasseaux), découpé autour de la prise | projet |
| Caisson du four | **66,6 × 45** (74 − 10 %), **centré** sur le mur (axe y = 122) : y 88,7 → 155,3, x 330 → 375 ; tablette z 141,2 → 143, bande fixe z 175 → 176,8 ; joues percées 3 × 6 | projet |
| Four | Moulinex Optimo 19 L : 46,2 × 27,9 × 31,8, posé à 143, dos au mur (8,2), jamais encastré | fiche |
| Capot pliant | contreplaqué 12, charnières piano, 2 vérins ; fermé il cache le four ; en cuisson la façade se rabat sur le dessus et l'ensemble se relève contre le mur (jusqu'à ≈ 216) | projet |
| Table « plaid roulé » | plateau 60 × 58 × 2,9 aux angles rayon 10, dessus à 89,5, centrée sous le caisson (y 92 → 152) ; dépliée jusqu'à x ≈ 310 ; consoles rabattables entraxe 36 ; feutre de laine 3 mm bleu nuit, bande et 2 sangles de cuir à pression, jonc Ø 1, languette | projet |

Écart assumé (demande du propriétaire) : à 66,6 cm, il reste 8,4 cm d'air de chaque côté du four au lieu de 12 ; trajet du cordon
non revu. À reprendre avant fabrication.

## 2. Rangement au-dessus du meuble haut, côté droit

y 165,5 → 225,05 (s'arrête 15 cm avant la bouche d'aération), x 400 → 435 (profondeur 35, comme le meuble haut), z 211,5 → 259,5 ;
porte relevable. Rien côté ventilation. Hauteur : 48,5 dans le modèle contre « 56 » dicté (à relever) ; bouche : position proxy.

## 3. Équipements du plan de travail (remplacent plaque, évier et robinet actuels)

| Élément | Produit | Cotes et position | Origine |
|---|---|---|---|
| Plaque | Electrolux LIT30230C, domino induction 2 foyers, verre noir sans cadre | 29 × 52 × 4,4, découpe 27 × 49 ; y 173,5 → 202,5, x 379,5 → 431,5 | fiche ; position proxy (8 cm de la cloison) |
| Évier | Leroy Merlin « Stylo » inox 1 bac, réf. 66807615 | 46,5 × 48,5, posé tourné (48,5 le long du plan) ; y 227,5 → 276, x 382,25 → 428,75 ; cuve 38 × 34 × 18 | fiche ; cuve et position proxy |
| Robinet | Grohe Minta 32488000, bec en U pivotant | 30,9 de haut, sur la plage arrière de l'évier (x ≈ 423,8, y 251,75), portée 20 | fiche ; portée proxy |

## Points ouverts (mesures avant achat ou fabrication)

1. Largeur réelle du petit mur (angle de la niche → chambranle) et côté des charnières de la porte de la pièce.
2. 51 × 28,8 et 47 × 43,5 : taille des anciens appareils ou des découpes ? (hypothèse retenue : des appareils).
3. Espace entre le dessus du réfrigérateur et le dessous du plan (le caisson de la plaque descend jusqu'à z 85,1) ; notice de la plaque
   sur la pose au-dessus d'un réfrigérateur ; ligne électrique (électricien).
4. Évier : découpe exacte, profondeur de cuve, trou de robinet.
5. Hauteur au-dessus du meuble haut (48,5 / 56), position de la bouche, profondeur du meuble haut (35 proxy).
6. Prise (≈ 107 estimée), longueur du cordon de l'Optimo, nature de la cloison (fixations M8), intérieur du placard (non mesuré).

## Abandonné

Mini-four OX484100 encastré dans la cloison (four posable : non conforme), colonnes du four à niche ouverte, table nue, micro-ondes
dans le meuble haut. Gardés dans l'historique git uniquement.

## Fichiers

- `sorties/v2/zones/kitchenette/kitchenette.html` : **la** page de la kitchenette (publiée sur l'artefact de la zone,
  https://claude.ai/artifact/9WTMkhGbLb7cBvsobHUwo1), écrite par `modele/zone_kitchenette.py` à partir de
  `references/mur_kitchenette_capot_pliant.html` (page de travail du capot, reçue du propriétaire) ; étude de la table :
  `references/plaid_roule.html`.
- `modele/zone_kitchenette.py` (zone + page), `modele/kitchenette_equipements.py` (plaque, évier, robinet, capot et table détaillés,
  en solides au format scene.json), `modele/fiche_four_encastre.py` (obsolète).
- `scene.json`, `index.html`, `page.html` (visionneuse de zone), `kitchenette.blend` / `.glb` (capot fermé),
  `kitchenette_cuisson.blend` / `.glb` (cuisson), `rendus/` et `rendus_web/` (Blender), `SIMULATIONS.md` (historique).
- Fichiers communs touchés, au plus juste :
  - `modele/vue3d_modele.html` : en mode zone, le bloc des rangements affiche `Z.ag_titre`, `Z.ag_texte`, `Z.ag_notes` ; pas de
    « · retenu » ; un solide peut porter `masque_si` (masqué quand un rangement listé est affiché) ; `construireFixe()` relancé au
    changement de rangement.
  - `modele/rendu_blender.py` : matière « vitrocéramique noire » pour les solides dont le nom commence par « Vitrocéramique ».
  - Aucun changement à `generer.py`, `zones.py`, `parametres.yaml`.

Régénérer : `python3 modele/generer.py --variante v2`, puis `python3 modele/zone_kitchenette.py` (relance zones.py), puis
`python3 modele/rendu_blender.py --variante v2 --zone kitchenette` et `… --option capot_cuisson ensemble mur_capot table`, puis de
nouveau `python3 modele/zone_kitchenette.py` (galerie des rendus).
