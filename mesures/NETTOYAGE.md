# Nettoyage des mesures (30/11/2026)

Données propres : [`mesures.yaml`](mesures.yaml). Sources brutes : [`brut/`](brut/).

## Corrections tirées de la dictée

| Dicté | Retenu | Pourquoi |
|---|---|---|
| « 60… non, 59,5 » (faïence gauche cuisine) | 59,5 | auto-correction |
| « 101,5. Non, annuler, 101 » (meuble SDB) | 101 | auto-correction |
| « longueur 43,5, largeur 47, enfin le contraire » | 47 × 43,5 | inversion signalée |
| « 56, un tout petit peu moins » | 55,5 | approximation |
| « 79, un peu plus, 79,5 » | 79,5 | auto-correction |
| « 64 et des poussières, 64,3 » | 64,3 | précision donnée |
| « 50 cm en haut / en bas… entrée douche » | douche, pas fenêtre | rangé sous FENÊTRE par erreur |
| « Encastrement du lavabo » (section cuisine) | découpe de l'**évier** | rangé avec la plaque de cuisson |

## Relecture du croquis (image redressée et zoomée)

Erreurs de ma première lecture, corrigées dans `mesures.yaml` :

| Première lecture | Lecture corrigée |
|---|---|
| « 84 » près du placard | **118** : largeur de la niche de la kitchenette (écrit de côté) |
| placard « 47 » | **67** : longueur du placard |
| « mur porte », épaisseur de mur 30 | **« même porte »** : la porte SDB est celle du mur de l'entrée, largeur **70** |
| cuisine absente du croquis | c'est la niche 118 × 60 dans l'angle de la pièce principale |
| « 36 » et « 40 » non identifiés en SDB | murets de la douche : 36 (épaisseur 7) et 40 |

Cotes relues et confirmées : 375, 283, 284, 250, 100, 21,5, 86, 40, 89, 30, 98, 153, 80, 70, 85/90, 50, 60, 31.

## Vérifications croisées

- ✅ **Kitchenette** : croquis 118 × 60, dictée 118,5 × 59 à 61.
- ✅ **Placard 67** = niche 60 + cloison.
- ✅ **Porte SDB** : 86 côté entrée, 85/90 côté SDB.
- ✅ **Largeur SDB** : 89 + ~21 + 98 = 208 au fond, 86 + 70 + 50 = 206 côté entrée.
- ✅ **Meuble lavabo** (99 à 101) : tient dans les 98 entre le muret et le mur de droite.
- ✅ **Largeur totale** : SDB 153 + cloison ~10 + entrée ~121 = 284, la largeur de la pièce principale.
- ✅ **Pièce principale** : 283 / 284 de large, d'équerre à 1 cm près.
- ✅ **Étagère cuisine 120,3 contre niche 118,5** : épaisseur de la faïence (~0,9 cm par côté).
- ✅ **Meuble SDB** : 79,5 − 56 = 23,5, cohérent avec le plateau de 23.
- ✅ **Vasque** : 32 + 56 + 13 = 101 = longueur du plateau. La vasque est décentrée.
- ➕ **Hauteur sous plafond déduite** : ≈ 267 cm (chaîne de 5 mesures dans la kitchenette).
- ⚠️ **Mur de la porte d'entrée** : ~13 cm de biais d'après les cotes (263 en haut, 250 en bas).
- ⚠️ **Hauteur SDB** : 157 côté douche/WC contre ~174 côté droit, ~17 cm d'écart.
- ⚠️ **Meuble SDB** : 101 côté mur contre 99 à l'avant.
- ⚠️ **Entrée de douche 50** : ne colle pas avec la position des deux murets sur le croquis (~70).
- ❌ **Fenêtre** : « petite vitre 129 » ne tient pas dans une largeur totale de 128,5.

## Questions ouvertes

1. **Hauteur sous plafond** : une mesure directe dans la pièce principale (estimation 267).
2. **Le 31** près du placard : profondeur du placard, ou pan de mur entre l'angle de l'entrée et le placard ? Le placard s'ouvre de quel côté ?
3. **Mur de la porte d'entrée** : il est vraiment en biais ?
4. **Porte de la pièce principale** : largeur.
5. **Fenêtre** : largeur de la 2ᵉ vitre (129 impossible), distance depuis l'angle, hauteur d'allège.
6. **SDB** : hauteur totale du mur côté douche/WC, et le « 7 » au bout du muret de 36, c'est bien son épaisseur ?
7. **Épaisseur des cloisons** : une mesure dans l'embrasure d'une porte suffit.
8. Cuisine : le 76 (robinet sous l'évier → sol ?) et le 23 (hauteur de la canalisation depuis le sol ?).
9. Vasque : de quel côté est la marge de 32 ? Est-ce que tu la gardes ?
10. Radiateurs : dimensions et position.

## Ce que la vidéo a apporté (30/11)

Images extraites à 2 par seconde ; neuf images de référence sont dans `brut/video/`. Le mobilier présent est ignoré.

- **Fenêtre** : à peu près carrée, donc 128,5 de large × 129 de haut (les « 128 » et « 129 » dictés sont des hauteurs). Elle est décalée vers le mur de la kitchenette, à ~47 cm de ce mur. Allège estimée à ~92 cm. Un coffre de volet roulant est au-dessus.
- **Kitchenette** : évier à gauche, plaque à deux foyers à droite, réfrigérateur sous la plaque. Plan de travail et meubles blancs, faïence blanche, panneau orange avec bouche de ventilation au-dessus du meuble haut.
- **Portes** : porte de la pièce principale orange, les autres crème.
- **Sols** : lino beige dans la pièce et l'entrée, sol gris moucheté dans la salle de bain.
- **Salle de bain** : le meuble lavabo est bien entre la cloison de douche et le mur de droite, avec miroir et placards hauts. La vasque est du côté de la cloison (marge de 13), les 32 sont côté mur. Cabine de douche en panneaux taupe avec rideau. WC dos au mur de la kitchenette.
- Estimations tirées de la vidéo (position et allège de la fenêtre) : précision de l'ordre de ±10 cm, à confirmer au mètre.
