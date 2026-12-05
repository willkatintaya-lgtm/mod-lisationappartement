# Salle de bain, côté lavabo, isolé : cotes du modèle

Toute la partie de la salle de bain à droite du muret qui sépare la douche du lavabo (le muret compris, prolongé par une ligne droite jusqu'au mur de l'entrée) : lavabo et son meuble, miroir, réglette, placards hauts, mur de droite, radiateur, et le mur de l'entrée avec la porte entière.

Unité : cm. Origine : **mesure** = relevé sur place ; **deduit** = calculé d'après des mesures ; **proxy** = valeur vraisemblable faute de mesure, à vérifier avant de s'en servir.

| Section | Cote | cm | Origine | Commentaire |
|---|---|---|---|---|
| general | hauteur_plafond | 260 | mesure | Re-mesurée directement |
| general | hauteur_portes | 215 | mesure | « 210 ou 220 », moyenne retenue |
| general | ep_cloison | 7 | proxy | Cloison standard 7 cm ; cohérent avec placard 67 = niche 60 + 7 et muret de douche 7 |
| general | ep_mur_exterieur | 20 | proxy | Murs porteurs / mitoyens |
| salle_de_bain | porte_largeur | 70 | mesure |  |
| salle_de_bain | douche_largeur | 89 | mesure |  |
| salle_de_bain | douche_profondeur | 80 | mesure |  |
| salle_de_bain | muret_bas_longueur | 36 | mesure |  |
| salle_de_bain | muret_epaisseur | 7 | mesure | Lu « 7 » au bout du muret |
| salle_de_bain | zone_wc | 70 | mesure |  |
| salle_de_bain | pan_coupe | 30 | mesure | Modélisé à 45° |
| salle_de_bain | muret_cote_longueur | 40 | mesure |  |
| salle_de_bain | mur_lavabo | 98 | mesure | Du muret jusqu'au mur de droite |
| salle_de_bain | mur_droit | 153 | mesure | Le modèle donne 157 (80 + 7 + 70) : 4 cm d'écart non résolu |
| salle_de_bain | radiateur_largeur | 50 | mesure |  |
| salle_de_bain | radiateur_hauteur | 45 | proxy | Radiateur horizontal bas (vu sur la vidéo, non mesuré) : taille moyenne supposée |
| salle_de_bain | radiateur_bas | 12 | proxy | Sol → bas du radiateur, supposé |
| salle_de_bain | radiateur_epaisseur | 8 | proxy | Saillie depuis le mur, supposée |
| salle_de_bain | meuble_profondeur | 55 | mesure | Approximatif |
| salle_de_bain | meuble_dessous | 56 | mesure | Sol → dessous du plateau |
| salle_de_bain | meuble_dessus | 79.5 | mesure | Sol → dessus du plateau |
| salle_de_bain | vasque_longueur | 56 | mesure |  |
| salle_de_bain | vasque_largeur | 44.4 | mesure |  |
| salle_de_bain | vasque_marge_muret | 13 | mesure | Vidéo : la vasque est plus près de la cloison de douche ; les 32 sont côté mur droit |
| salle_de_bain | bonde_diametre | 6.3 | mesure | Avec son anneau |
| salle_de_bain | evacuation_base | 64.3 | mesure | Sol → base de l'évacuation, donc fond de la cuve. Profondeur de cuve déduite : 15,2 |
| salle_de_bain | evacuation_hauteur | 20 | mesure | Module principal d'évacuation, sous la cuve |
| salle_de_bain | wc_longueur | 63 | proxy |  |
| salle_de_bain | wc_largeur | 37 | proxy |  |

## Là où le modèle s'écarte des mesures

| Élément | Modèle | Mesuré |
|---|---|---|
| Mur droit de la SDB | 157 | 153 |
| Espace libre entre la porte de la SDB et le radiateur | 9.2 | non mesuré |

## Éléments de la zone

Emprise en plan et hauteurs, dans le repère de l'appartement.

| Élément | Nature | x | y | z |
|---|---|---|---|---|
| Mur long (kitchenette, SDB) | mur | 552.213 → 677.213 | 284 → 304 | 0 → 260 |
| Mur droit SDB | mur | 657.213 → 677.213 | 120 → 304 | 0 → 260 |
| Retour palier | mur | 638 → 677.213 | 120 → 127 | 0 → 260 |
| Cloison SDB / entrée | mur | 598 → 657.213 | 120 → 127 | 0 → 260 |
| Cloison SDB / entrée | mur | 528 → 598 | 120 → 127 | 215 → 260 |
| Cloison SDB / entrée | mur | 518 → 528 | 120 → 127 | 0 → 260 |
| Porte battante de la salle de bain | porte | 528 → 598 | 121.5 → 125.5 | 0 → 215 |
| Muret douche (côté) | mur | 552.213 → 559.213 | 244 → 284 | 0 → 260 |
| Panneau bois sous le lavabo | mobilier | 559.213 → 657.213 | 281 → 284 | 0 → 56 |
| Miroir | mobilier | 581.213 → 637.213 | 283 → 284 | 98 → 185 |
| Réglette (boîtier) | mobilier | 581.213 → 637.213 | 280.5 → 284 | 191.5 → 200.5 |
| Réglette (tube) | mobilier | 587.213 → 631.213 | 256.8 → 300.8 | 174 → 218 |
| Réglette (embout) | mobilier | 581.013 → 588.413 | 275.1 → 282.5 | 192.3 → 199.7 |
| Réglette (embout) | mobilier | 630.013 → 637.413 | 275.1 → 282.5 | 192.3 → 199.7 |
| Placards hauts SDB | mobilier | 559.213 → 657.213 | 249 → 284 | 215 → 260 |
| Meuble lavabo | mobilier | 559.213 → 657.213 | 229 → 284 | 56 → 79.5 |
| Vasque (rebord, 56 × 44,4) | mobilier | 572.213 → 628.213 | 234.3 → 278.7 | 79.5 → 80.5 |
| Vasque (cuve) | cuve | 575.713 → 624.713 | 237.8 → 275.2 | 64.3 → 80.5 |
| Bonde (Ø 6,3) | mobilier | 597.063 → 603.363 | 253.35 → 259.65 | 64.3 → 65 |
| Bonde (trou Ø 3,8) | mobilier | 598.313 → 602.113 | 254.6 → 258.4 | 65 → 65.1 |
| Robinet lavabo (corps) | mobilier | 595.713 → 604.713 | 271.6 → 280.6 | 80.5 → 89.5 |
| Robinet lavabo (bec) | mobilier | 594.713 → 605.713 | 265 → 276 | 80.6 → 91.6 |
| Robinet lavabo (levier) | mobilier | 595.213 → 605.213 | 268.5 → 278.5 | 86.9 → 96.9 |
| Robinet lavabo (tête) | mobilier | 597.913 → 602.513 | 273.8 → 278.4 | 87.4 → 92 |
| Siphon lavabo (20 cm) | mobilier | 596.213 → 604.213 | 252.5 → 260.5 | 44.3 → 64.3 |
| Radiateur SDB | mobilier | 607.213 → 657.213 | 127 → 135 | 12 → 57 |
