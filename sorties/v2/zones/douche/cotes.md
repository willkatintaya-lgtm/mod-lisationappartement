# Douche, isolée : cotes du modèle

La douche avec ses murs sur toute la hauteur (cloison du fond côté kitchenette, mur long, muret du lavabo, pan coupé, muret bas), sans receveur (le sol de la salle de bain y continue), la porte de douche pliante retenue, et le recul devant elle jusqu'au mur de l'entrée, avec les WC qui s'y trouvent.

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
| salle_de_bain | radiateur_hauteur | 120 | proxy | Type sèche-serviettes |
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
| porte_douche | ouverture_coin_a_coin | 84.3 | deduit | Entre les angles intérieurs des deux bouts de muret, d'après la maquette. Non confirmé : cote dictée de 50, à re-mesurer |
| porte_douche | biais_de_la_ligne | 28.3 | deduit | Angle de la ligne de pose par rapport au muret bas, en degrés |
| porte_douche | profile_mural | 2.5 | projet | Hypothèse de la fiche de la porte |
| porte_douche | volet_largeur | 39.2 | deduit | 2 volets égaux : (ouverture − 2 profilés − 1 cm de jeu) / 2 |
| porte_douche | hauteur | 200 | projet | Hypothèse de la fiche ; rail haut de 3 cm au-dessus |
| porte_douche | verre_epaisseur | 0.8 | projet | Verre de 8 mm |
| porte_douche | jour_bas | 0.8 | projet | 8 mm sous les volets, rien de fixé au sol |
| porte_douche | passage_ouvert | 76.6 | deduit | Volets pliés à 88°, rangés dans la douche contre le muret bas. Les fabricants annoncent souvent 5 à 10 cm de moins |

## Éléments de la zone

Emprise en plan et hauteurs, dans le repère de l'appartement.

| Élément | Nature | x | y | z |
|---|---|---|---|---|
| Mur long (kitchenette, SDB) | mur | 435 → 559.213 | 284 → 304 | 0 → 260 |
| Cloison kitchenette / placard | mur | 435 → 442 | 158.5 → 165.5 | 0 → 260 |
| Cloison fond kitchenette | mur | 435 → 442 | 127 → 284 | 0 → 260 |
| Muret douche (bas) | mur | 442 → 478 | 197 → 204 | 0 → 260 |
| Muret douche (côté) | mur | 552.213 → 559.213 | 244 → 284 | 0 → 260 |
| Pan coupé douche | mur | 531 → 552.213 | 262.787 → 284 | 0 → 260 |
| Douche (paroi du fond) | mobilier | 442 → 531 | 283 → 284 | 0 → 260 |
| Douche (paroi côté kitchenette) | mobilier | 442 → 443 | 204 → 284 | 0 → 260 |
| Douche (paroi côté WC) | mobilier | 442 → 478 | 204 → 205 | 0 → 260 |
| Douche (paroi côté lavabo) | mobilier | 551.213 → 552.213 | 244 → 262.787 | 0 → 260 |
| WC (cuvette) | mobilier | 458 → 505 | 143.5 → 180.5 | 0 → 40 |
| WC (réservoir) | mobilier | 442 → 458 | 142 → 182 | 0 → 78 |
| Porte de douche (profilé côté muret bas) | mobilier | 477.288 → 480.912 | 202.68 → 206.507 | 0.8 → 200 |
| Porte de douche (profilé côté lavabo) | mobilier | 549.301 → 552.925 | 241.493 → 245.32 | 0.8 → 200 |
| Porte de douche (rail haut) | mobilier | 477.051 → 553.162 | 202.239 → 245.761 | 200 → 203 |
| Porte de douche (cale biaise, muret bas) | mobilier | 478 → 482.12 | 197 → 204 | 0.8 → 200 |
| Porte de douche (cale biaise, muret côté) | mobilier | 548.093 → 552.213 | 244 → 251 | 0.8 → 200 |
| Porte de douche (volet 1, fermé) | vitre | 480.011 → 514.856 | 204.834 → 224.115 | 0.8 → 200 |
| Porte de douche (volet 2, fermé) | vitre | 514.477 → 549.322 | 223.411 → 242.692 | 0.8 → 200 |
