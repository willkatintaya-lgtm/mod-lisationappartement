# Kitchenette : simulations

Ajoutées par `python3 modele/zone_kitchenette.py` (il relance d'abord `zones.py --variante v2 kitchenette`). Dans la page : bloc « Mini-four Moulinex OX484100 : où le mettre ».

## 1. Colonne du mini-four (Moulinex OX484100) — à l'étude, rien de décidé

> **Erreur corrigée (07/12)** : l'OX484100 est un four **posable**, non prévu pour l'encastrement (air libre tout autour exigé par les
> notices de la gamme). Les versions « encastré » et la fiche `four_encastre.png` sont marquées non conformes et gardées pour mémoire ;
> les niches ouvertes restent limites. Pistes : four encastrable compact, ou four posable à l'air libre. Avant toute découpe : type de
> cloison, câbles et tuyaux, ligne électrique dédiée (NF C 15-100, électricien), contenu du placard.

Mur du placard, à droite de la kitchenette (face x = 375, de y = 78 à 165,5).

| Cote | cm | Origine |
|---|---|---|
| Four L × H × P | 56,4 × 36,4 × 40,4 | fiche revendeur (Auchan, Boulanger) |
| Air au-dessus / derrière | 11 / 12 | proxy : ancienne notice Optimo, notice du modèle non trouvée |
| Air sur les côtés | 5 | proxy |
| Colonne L × P | 70 × 53 | déduit des lignes ci-dessus (panneaux 1,8) |
| Mur disponible | 87,5 | déduit, dépend de deux proxys (porte 73, 5 cm à l'angle) |
| Reste vers la porte | 17,5 | déduit |

- **Four à hauteur du plan** (montré par défaut) : colonne du sol au plafond, four posé à 89,5. Plus de place pour la table rabattable.
- **Four au-dessus de la table** : table rabattable prévue gardée ; caisson suspendu de 53 cm de profondeur dès 145 cm : à hauteur de tête.

- **Encastré, au-dessus de la table** : niche découpée dans la cloison (non porteuse, dit le propriétaire), caisson dans le placard, four à 145 ; table gardée ; rien ne dépasse.
- **Encastré, à hauteur du plan** : même chose, four à 89,5 ; plus de table.

### Placard derrière (ajouté à la zone)

Repris de la maquette complète, **rien n'y est mesuré à part la longueur 67 hors tout** : intérieur 53 (x, déduit de 67) × 62,5 (y, déduit des
cotes voisines), portes côté entrée (supposé), cloisons de 7 (proxy). Les profondeurs de faïence 61 / 59,5 mesurent la niche dans le sens
des 67, pas la profondeur du placard. Encastré : la niche prend les 62,5 → 3 cm d'air de chaque côté du four ; le caisson occupe 47,7 cm
sur les 53 du placard, sur 51 cm de haut.

À relever : largeur réelle du mur entre l'angle de la kitchenette et le chambranle de la porte ; position de la prise ; intérieur du placard (largeur, profondeur, hauteur, étagères, ce qui passe sur le mur commun) ; sens des portes ; épaisseur et type de la cloison.

### Fiche cotée

`fiches/four_encastre.png` (écrite par `modele/fiche_four_encastre.py`, appelé par `zone_kitchenette.py`) : version « encastré au-dessus
de la table » en trois vues (mur vu de la pièce, coupe en plan, coupe de côté), chaque cote colorée selon son origine (mesuré, déduit,
estimé, fiche produit, choix du projet). Lien dans le bloc « Mini-four » de la page.

## 2. Rangement au-dessus du meuble haut, côté droit — à l'étude

Dans la zone orange, du dessus du meuble haut (211,5, mesuré) au plafond, de la cloison du placard jusqu'à y = 225,05 (aligné sur la
jonction des portes du meuble haut), soit 15 cm (choix) avant la bouche d'aération (position estimée sur photo). 59,55 × 48 cm de
façade, porte relevable, profondeur réglable dans la page (35 par défaut = meuble haut, proxy ; 20 à 59). Côté gauche : ~15 cm entre
la bouche (+15 d'air) et le mur long, trop étroit pour un placard. Hauteur : 48,5 dans le modèle contre « 56 » dicté, à relever.

## 3. Capot pliant (option retenue avec une autre session, 08/12)

Page de référence : `references/mur_kitchenette_capot_pliant.html` (reçue du propriétaire). Repris dans la zone, version A sans rallonge
avec panneau mural : Optimo 19 L (46,2 × 27,9 × 31,8, fiche produit) posé à 143 cm dos au mur, caisson 74 × 45 collé côté kitchenette
(y 91,25 → 165,25), capot pliant qui le cache fermé, relevé contre le mur en cuisson ; table 60 × 58 sur consoles Häfele, dessus à 89,5,
centrée sous le caisson. Options « Capot pliant · fermé (retenu) » et « Capot pliant · cuisson » ; les anciennes restent pour mémoire.
Leur repère concorde avec le nôtre (mur 87,5, placard 62,5 × 53, découpe de porte identique) : x_page = 127,25 − y, z_page = 375 − x.

## 4. Harmonisation (08/12) : une seule page

À la demande du propriétaire, une seule page publiée : `kitchenette.html`, écrite par `zone_kitchenette.py` = la page détaillée du
capot pliant (référence) + le rangement au-dessus du meuble haut, côté droit, + deux lignes au tableau des décisions (rangement haut ;
plaque, évier et robinet à remplacer, prochaine étape). Retenu : capot pliant et table en bas, rangement haut à droite de la ventilation.
Les anciennes options (colonnes, encastré, fiche `four_encastre.png`) sont retirées des pages ; elles restent dans l'historique git.
`index.html` / `page.html` (visionneuse de zone) ne gardent que le retenu, en volumes simplifiés.

## 5. Équipements retenus et capot détaillé (08/12)

`modele/kitchenette_equipements.py` : plaque Electrolux LIT30230C (29 × 52 × 4,4, découpe 27 × 49, fiche), évier Leroy Merlin Stylo
46,5 × 48,5 posé tourné (fiche ; cuve 38 × 34 × 18 proxy), robinet Grohe Minta 32488000 (30,9 de haut, fiche ; portée 20 proxy).
Positions le long du plan : 8 cm des murs comme les anciens (proxy). Ils remplacent les anciens dans la zone (Blender) et dans la 3D de
`kitchenette.html`. Capot pliant détaillé pour Blender (panneau découpé autour de la prise, tasseaux, joues percées 3 × 6, charnières
piano, vérins, four Optimo 19 L avec vitre et boutons, consoles Häfele) d'après les cotes de la page de référence.
Point à vérifier : le caisson de la plaque (4,4 sous le plan, jusqu'à 85,1) descend dans le volume du réfrigérateur (dessus à 86,6, supposé).
`rendu_blender.py` : une ligne ajoutée (matière « Vitrocéramique… » en verre noir).

## 6. Table « plaid roulé » (08/12)

Remplace la table nue (demande du propriétaire). Étude : `references/plaid_roule.html` (reçue). Plateau 60 × 58 × 2,9 aux angles
rayon 10, feutre de laine 3 mm bleu nuit débordant de 0,5, bande de cuir vissée, 2 sangles à pression, jonc Ø 1, languette ; consoles
à 36 cm d'entraxe. Dans la 3D de `kitchenette.html` (fonction `tablePlaid`, roulé table ouverte, déroulé table repliée) et dans Blender.

## 7. Caisson réduit et centré (08/12)

Caisson du four 66,6 cm (74 − 10 %) au lieu de 74, centré sur le petit mur (axe x_page = 5,25, soit y = 122), table centrée dessous :
≈ 10 cm de mur libre de chaque côté. À la demande du propriétaire, ni le trajet du cordon ni l'air autour du four n'ont été revus
(8,4 cm de chaque côté du four au lieu de 12).
