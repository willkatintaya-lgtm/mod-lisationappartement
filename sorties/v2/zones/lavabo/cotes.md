# Salle de bain, côté lavabo, isolé : cotes du modèle

Toute la partie de la salle de bain à droite du muret qui sépare la douche du lavabo (le muret compris, prolongé par une ligne droite jusqu'au mur de l'entrée) : lavabo et son meuble, miroir, réglette, grande étagère, mur de droite, radiateur, et le mur de l'entrée avec la porte entière.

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
| salle_de_bain | muret_cote_longueur | 40 | mesure | Modélisée à 55 : la cloison arrive au bord du plan (constat). Les 40 relevés mesurent sans doute autre chose |
| salle_de_bain | mur_lavabo | 98 | mesure | Du muret jusqu'au mur de droite. Gardé pour la largeur du plan (relevé 99) : le plan va de mur à mur |
| salle_de_bain | mur_droit | 153 | mesure | Le modèle donne 157 (80 + 7 + 70) : 4 cm d'écart non résolu |
| salle_de_bain | radiateur_largeur | 50 | mesure |  |
| salle_de_bain | radiateur_hauteur | 120 | proxy | Type sèche-serviettes |
| salle_de_bain | meuble_profondeur | 55 | mesure | Approximatif |
| salle_de_bain | meuble_dessous | 56 | mesure | Sol → dessous du plateau |
| salle_de_bain | meuble_dessus | 79.5 | mesure | Sol → dessus du plateau |
| salle_de_bain | plan_longueur | 99 | mesure | Modélisé à 98, l'espace entre le muret et le mur droit |
| salle_de_bain | plaque_hauteur | 23 | mesure | Pas de meuble fermé dessous. 56 + 23 = 79 : on garde 56 et 79,5, soit 23,5 |
| salle_de_bain | etagere_au_dessus_du_plan | 101 | mesure | Dessus du plan → bas de la grande étagère, soit 180,5 du sol (à confirmer) |
| salle_de_bain | etagere_profondeur | 30 | proxy | Grande étagère non mesurée : profondeur et 2e tablette supposées |
| salle_de_bain | miroir | 70 | proxy | Miroir éventuel, non mesuré : 56 × 70, de 98 à 168, sous l'applique |
| salle_de_bain | applique_longueur | 50 | mesure | Applique LED choisie (Castorama 8435759608559) : fiche « 500 x 112 x 44 mm » |
| salle_de_bain | applique_saillie | 11.2 | deduit | 112 mm de la fiche, lu comme la saillie depuis le mur (axes non nommés) |
| salle_de_bain | applique_hauteur | 4.4 | deduit | 44 mm de la fiche, lu comme la hauteur du profilé ; posée 1,5 au-dessus du miroir (estimé) |
| salle_de_bain | vasque_longueur | 56 | mesure |  |
| salle_de_bain | vasque_largeur | 44.4 | mesure |  |
| salle_de_bain | vasque_marge_muret | 13 | mesure | Repère 18 → façade. Gardé côté douche ; les 32 relevés côté mur droit (repère 4) deviennent 29 pour tenir dans 98 |
| salle_de_bain | bonde_diametre | 6.3 | mesure | Avec son anneau |
| salle_de_bain | bonde_decalage | 1.1 | deduit | Vers la douche : bord → bonde 26,5 au repère 1 contre 28,7 au repère 12 |
| salle_de_bain | evacuation_base | 64.3 | mesure | Sol → base de l'évacuation, donc fond de la cuve. Profondeur de cuve : 79,5 − 64,3 = 15,2 |
| salle_de_bain | evacuation_hauteur | 20 | mesure | Module principal d'évacuation, sous la cuve |
| salle_de_bain | wc_longueur | 63 | proxy |  |
| salle_de_bain | wc_largeur | 37 | proxy |  |

## Là où le modèle s'écarte des mesures

| Élément | Modèle | Mesuré |
|---|---|---|
| Mur droit de la SDB | 157 | 153 |
| Espace libre entre la porte de la SDB et le radiateur | 9.2 | non mesuré |
| Longueur du plan du lavabo | 98 | 99 |
| Vasque → mur droit (repère 4 → façade) | 29 | 32 |
| Épaisseur de la plaque du plan | 23.5 | 23 |
| Cloison douche, côté lavabo (profondeur) | 55 | 40 |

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
| Cloison douche (côté lavabo), au ras du plan | mur | 552.213 → 559.213 | 229 → 284 | 0 → 260 |
| Miroir (56 × 70, estimé) | mobilier | 581.213 → 637.213 | 283 → 284 | 98 → 168 |
| Plan du lavabo (98 × 55, plaque de 56 à 79,5) | mobilier | 559.213 → 657.213 | 229 → 284 | 56 → 79.5 |
| Vasque (rebord, 56 × 44,4) | mobilier | 572.213 → 628.213 | 234.3 → 278.7 | 79.5 → 80.5 |
| Vasque (cuve, profondeur 15,2) | cuve | 575.713 → 624.713 | 237.8 → 275.2 | 64.3 → 79.5 |
| Bonde (Ø 6,3) | mobilier | 595.963 → 602.263 | 253.35 → 259.65 | 64.3 → 65 |
| Bonde (trou Ø 3,8) | mobilier | 597.213 → 601.013 | 254.6 → 258.4 | 65 → 65.1 |
| Robinet lavabo, estimé (corps) | mobilier | 595.713 → 604.713 | 271.6 → 280.6 | 80.5 → 89.5 |
| Robinet lavabo, estimé (bec) | mobilier | 594.713 → 605.713 | 265 → 276 | 80.6 → 91.6 |
| Robinet lavabo, estimé (levier) | mobilier | 595.213 → 605.213 | 268.5 → 278.5 | 86.9 → 96.9 |
| Robinet lavabo, estimé (tête) | mobilier | 597.913 → 602.513 | 273.8 → 278.4 | 87.4 → 92 |
| Siphon lavabo (20 cm) | mobilier | 595.113 → 603.113 | 252.5 → 260.5 | 44.3 → 64.3 |
| Radiateur SDB | mobilier | 607.213 → 657.213 | 127 → 133 | 50 → 170 |
| Applique LED 50 cm noir mat (socle mural, estimé) | mobilier | 605.213 → 613.213 | 282.5 → 284 | 169.5 → 173.9 |
| Applique LED 50 cm noir mat (bras, estimé) | mobilier | 607.213 → 611.213 | 274.8 → 282.5 | 172.4 → 173.9 |
| Applique LED 50 cm noir mat (profilé alu, 50 × 4,4) | mobilier | 584.213 → 634.213 | 272.8 → 274.8 | 169.7 → 173.9 |
| Applique LED 50 cm noir mat (diffuseur LED) | mobilier | 584.713 → 633.713 | 273 → 274.6 | 169.5 → 169.7 |
| Grande étagère, bas à 180,5 (101 au-dessus du plan) | mobilier | 559.213 → 657.213 | 254 → 284 | 180.5 → 183 |
| Grande étagère, 2e tablette (estimée) | mobilier | 559.213 → 657.213 | 254 → 284 | 220 → 222.5 |
| Grande étagère, dessus (estimé) | mobilier | 559.213 → 657.213 | 254 → 284 | 257.5 → 260 |
