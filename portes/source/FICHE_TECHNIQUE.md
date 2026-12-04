# Porte pliante-pivotante accessible 1/3 – 2/3 : fiche technique du modèle

Modèle 3D d'étude de 52 pièces, reconstruit d'après la documentation publique de Küffner (porte « Raumspartür RST »).
Ce document n'est pas une fiche officielle du fabricant. Les cotes marquées « hypothèse » ne sont pas publiées.

Toutes les cotes sont en millimètres.

## 1. Contenu du dossier

| Fichier | Rôle |
|---|---|
| `Porte_RST_fermee.step`, `Porte_RST_ouverte_90.step` | CAO volumique, pièces nommées et colorées, 6 sous-ensembles. À ouvrir dans Fusion 360, SolidWorks, FreeCAD, Onshape, Rhino. |
| `Porte_RST_fermee.glb`, `Porte_RST_ouverte_90.glb` | Maillage avec matériaux et hiérarchie, pour Blender et les visionneuses 3D (mètres, Y vers le haut). |
| `Porte_RST_fermee.stl`, `Porte_RST_ouverte_90.stl`, `Porte_RST_fermee.obj` | Maillage seul, sans le mur. |
| `script/build_rst.py` + `script/profiles.json` | Script paramétrique CadQuery qui régénère tous les fichiers à l'identique. |
| `visionneuse/index.html` + `visionneuse/model.json` | La page 3D interactive. |
| `gabarit.csv` | Encombrement à l'ouverture, tous les 10 mm le long du mur. |
| `FICHE_TECHNIQUE.md` | Ce document. |
| `LISEZ-MOI.txt` | Résumé court. |

Pour reproduire le modèle exactement : donner `script/build_rst.py` et `script/profiles.json`. Pour l'utiliser tel quel : ouvrir un fichier STEP.
Ce document seul permet de reconstruire une porte fidèle dans ses cotes principales, mais pas les profils d'huisserie (près de 200 points chacun, uniquement dans `profiles.json`).

## 2. Repère

- X : largeur. Le pivot est côté +X, la serrure côté −X (ouverture DIN droite). X = 0 au milieu de la baie.
- Y : épaisseur du mur. −Y est le couloir (côté paumelles, côté où part la béquille), +Y est la pièce. Y = 0 est le plan médian des vantaux fermés.
- Z : hauteur. Z = 0 est le sol fini.
- Pour une ouverture à gauche, prendre le symétrique par rapport au plan X = 0.

## 3. Cotes générales

| Élément | Cote |
|---|---|
| Baie brute dans le mur | 1060 × 2130 |
| Mur | 145 d'épaisseur, de Y = -10.53 à Y = 134.47 |
| Passage entre montants (LZD) | 986 |
| Fond de feuillure à fond de feuillure (ZFM) | 1016, feuillure de 15 |
| Huisserie aluminium EUROKS à 2 coquilles | face vue de 55, dont 18 en recouvrement sur le mur ; profondeur 170 ; dépasse de 12,5 de chaque côté du mur |
| Sous-face de la traverse haute | Z = 2093 |
| Vantail 2/3 | 670.82 de large, de X = -504.0 à X = 166.82 |
| Vantail 1/3 | 334.18 de large, de X = 169.82 à X = 504.0 |
| Joint au pli | 3 |
| Épaisseur des vantaux | 40 (41 au descriptif) |
| Hauteur des vantaux | 2083.2, de Z = 7 à Z = 2090.2 |
| Jeux | 4 sur les côtés (cotés 5 au plan), 3 en haut sous le rail, 7 au sol |
| Chant du vantail 1/3 côté pivot | chanfrein de 3 sur la moitié arrière de l'épaisseur |
| Chant du vantail 2/3 côté pli | lèvre de 10,4 côté couloir, puis retrait de 11,5 avec 2 rainures pour le joint anti-pince-doigts |

## 4. Mécanisme

| Élément | Position et cotes |
|---|---|
| Axe du pivot (haut et bas) | X = 473.0, Y = 0. À 20 du nu de l'huisserie, à 31 du chant du vantail |
| Axe des paumelles | X = 168.32, Y = -20.0 : milieu du joint, dans le plan de la face côté couloir |
| Doigt de guidage du vantail 2/3 | X = -136.36, Y = 0, porte fermée. À 303,2 du chant côté pli. Hypothèse calculée (voir section 9) |
| Distance pivot–pli = distance pli–doigt | 305.34 |
| Paumelles | 2 paumelles inox à 3 nœuds, ⌀16 × 163 (nœuds 55 / 53 / 55). Basse : Z = 212.5 à 375.5. Haute : Z = 1756.8 à 1919.8. Nœud central sur le vantail 2/3, débrayable par une vis Torx TX15 côté couloir |
| Rail de guidage | profilé aluminium en C de 41 × 15, parois de 1,3, fente basse de 18,3, dans la feuillure haute de Z = 2093 à 2108, avec 2 joints brosse |
| Pivot haut | platine 70 × 30 × 3 encastrée dans le haut du vantail 1/3, tourillon ⌀12 à tête bombée, palier dans le rail |
| Doigt de guidage | platine oblongue 110 × 22 × 4, doigt ⌀12 à tête bombée, coulisseau à bague laiton dans le rail |
| Pivot bas | équerre 80 × 30, goujon M8, écrou borgne à tête sphérique ⌀15, douille laiton ⌀24 × 30 percée dans le bas du vantail |
| Béquille | hauteur 850 (accessible ; 1050 en standard), axe à 65 du chant, rosaces ⌀58 × 7,2, dépasse de 68 de chaque face |
| Serrure | à mortaiser classe 3, têtière inox 235 × 20 × 3, carré de 8, condamnation WC à 78 sous la béquille (Z = 772) |

## 5. Cinématique

Soit t l'angle d'ouverture, de 0° (fermée) à 90° (ouverte).

- Le vantail 1/3 tourne de −t autour de l'axe vertical passant par le pivot (473.0 ; 0).
- Le vantail 2/3 tourne de +t autour de l'axe des paumelles, qui suit le vantail 1/3.
- Le doigt de guidage reste sur la droite Y = 0 et coulisse dans le rail.
- Le triangle pivot – pli – doigt est isocèle : les deux vantaux tournent du même angle en sens opposés et finissent à plat l'un contre l'autre, perpendiculaires au mur.

Formules (a = 304,68 ; b = 20) :

- Axe du pli : X = 473.0 − a·cos t − b·sin t ; Y = a·sin t − b·cos t
- Doigt de guidage : X = X_pli − a·cos t − b·sin t ; Y = 0
- Coin avant du chant côté serrure : X = 473.0 − 977·cos t − 20·sin t ; Y = −367,64·sin t − 20·cos t

| t (°) | X du doigt de guidage | Axe du pli (X ; Y) | Coin du chant côté serrure (X ; Y) |
|---|---|---|---|
| 0 | -136.4 | 168.3 ; -20.0 | -504.0 ; -20.0 |
| 15 | -125.9 | 173.5 ; 59.5 | -475.9 ; -114.5 |
| 30 | -74.7 | 199.1 ; 135.0 | -383.1 ; -201.1 |
| 45 | 13.8 | 243.4 ; 201.3 | -232.0 ; -274.1 |
| 60 | 133.7 | 303.3 ; 253.9 | -32.8 ; -328.4 |
| 75 | 276.6 | 374.8 ; 289.1 | 200.8 ; -360.3 |
| 90 | 433.0 | 453.0 ; 304.7 | 453.0 ; -367.6 |

Contrôle d'interférences fait sur le modèle à 0 ; 1,5 ; 3,5 ; 8 ; 20 ; 45 ; 70 et 90° : aucune collision entre les vantaux et le bâti.
Pendant l'ouverture, le chant côté serrure s'approche au plus à environ 2 mm du fond de feuillure (X = −505,84 pour un fond à −508).

## 6. Encombrement à l'ouverture

Profondeurs mesurées depuis la surface du mur. Le détail tous les 10 mm est dans `gabarit.csv`.

| Grandeur | Valeur |
|---|---|
| Profondeur maximale côté couloir | 358 (soit 368.2 depuis l'axe de la porte), atteinte vers t = 87° près du montant côté pivot |
| Dépassement maximal côté pièce, au-delà d'un mur de 145 | 169. Pour un mur d'épaisseur e : 314 − e |
| Forme côté couloir | quart d'ellipse centré sur le pivot, demi-axes 977 le long du mur × 368 en profondeur |
| Forme côté pièce | quart de cercle de rayon 305 autour du pivot |
| Surface de sol balayée côté couloir | environ 0,27 m², contre 0,80 m² pour une porte battante de 1008 |
| Débord latéral | aucun : vantaux et béquilles restent dans la largeur de l'huisserie (X entre −506 et 521 pour une huisserie de −548 à 548) |
| Passage libre porte ouverte | 906 mesuré sur le plan (le fabricant annonce LZD − 85 = 901) ; 838 au niveau de la béquille |
| Porte ouverte | vantaux repliés sur 80 d'épaisseur, de X = 413 à X = 493, de Y = −367,6 à Y = 303,2 |

| Distance au montant côté pivot | Profondeur côté couloir | Dépassement côté pièce |
|---|---|---|
| 50 | 357 | 169 |
| 100 | 358 | 169 |
| 200 | 356 | 152 |
| 300 | 349 | 78 |
| 400 | 339 | 0 |
| 500 | 323 | 0 |
| 600 | 302 | 0 |
| 700 | 274 | 0 |
| 800 | 234 | 0 |
| 900 | 178 | 0 |
| 980 | 94 | 0 |

Règle approchée pour une autre largeur : la profondeur côté couloir vaut environ un tiers de la largeur totale des vantaux, plus 20.

## 7. Performances

Données du fabricant :

- Endurance : 500 000 cycles d'ouverture.
- Certification d'accessibilité DIN CERTCO selon DIN 18040.
- Acoustique : 36 dB uniquement pour la version à vantail de 50 en huisserie aluminium. Aucune valeur publiée pour la version de 40.
- Thermique : aucune valeur publiée.

Estimations calculées pour la version de 40 (non mesurées, ± 3 dB et ± 0,3 W/m²·K) :

| | Ce modèle, vantail de 40 | Porte alvéolaire courante |
|---|---|---|
| Affaiblissement acoustique, porte posée | environ 23 dB | environ 19 dB |
| Coefficient thermique du panneau | environ 1,6 W/m²·K | environ 2,0 W/m²·K |
| Masse du panneau | environ 15 kg/m² | environ 7 kg/m² |

Le jour de 7 sous la porte plafonne l'acoustique à environ 25 dB quel que soit le panneau.

## 8. Nomenclature

### Bâti fixe

| Pièce | Matière | Origine de la géométrie | Volume (cm³) |
|---|---|---|---|
| Mur 145 mm (contexte) | mur | plan | 825369.0 |
| Huisserie alu EUROKS - montant côté serrure (coquille feuillure) | aluminium anodisé | plan | 1357.2 |
| Huisserie alu EUROKS - montant côté pivot (coquille feuillure) | aluminium anodisé | plan | 1360.2 |
| Huisserie alu EUROKS - traverse haute (coquille feuillure) | aluminium anodisé | plan | 658.1 |
| Huisserie alu EUROKS - montant côté serrure (coquille contre-chambranle) | aluminium anodisé | plan | 934.2 |
| Huisserie alu EUROKS - montant côté pivot (coquille contre-chambranle) | aluminium anodisé | plan | 934.2 |
| Huisserie alu EUROKS - traverse haute (coquille contre-chambranle) | aluminium anodisé | plan | 451.2 |
| Joint de feuillure TPE - côté serrure | élastomère TPE | simplifié | 110.8 |
| Joint de feuillure TPE - côté pivot | élastomère TPE | simplifié | 110.8 |
| Gâche inox dans la feuillure | inox | doc | 3.8 |
| Rail de guidage alu 41 x 15 (Gleitschiene) | aluminium anodisé | plan | 139.0 |
| Joint brosse du rail (couloir) | brosse | plan | 33.5 |
| Joint brosse du rail (pièce) | brosse | plan | 33.5 |
| Palier de pivot dans le rail (Zapfenlager) | acier zingué | notice | 18.5 |
| Crapaudine d'angle (Winkel-Bodenlager) - équerre | acier zingué | notice | 14.5 |
| Crapaudine - goujon M8 et rondelles de réglage | acier zingué | notice | 1.0 |
| Crapaudine - écrou borgne (appui sphérique, réglage de la cote A) | inox | notice | 2.4 |

### Vantail 1/3 (pivotant)

| Pièce | Matière | Origine de la géométrie | Volume (cm³) |
|---|---|---|---|
| Vantail 1/3 - chants ABS 2 mm | stratifié HPL / ABS | doc | 291.3 |
| Vantail 1/3 - parement HPL 0,8 mm côté couloir | stratifié HPL / ABS | doc | 556.2 |
| Vantail 1/3 - parement HPL 0,8 mm côté pièce | stratifié HPL / ABS | doc | 550.6 |
| Vantail 1/3 - cadre de renfort 4 côtés (caché) | bois massif | hypothèse | 9774.1 |
| Vantail 1/3 - âme aggloméré tubulaire | aggloméré tubulaire | hypothèse | 16523.3 |
| Pivot haut (Zapfenband) : platine 70x30, tourillon d12 | inox | plan+notice | 23.6 |
| Douille de crapaudine d24 (Einbohr-Lagerbuchse) | laiton | plan | 12.1 |
| Paumelle basse - nœuds extérieurs + lame (vantail 1/3) | inox | plan+photo | 31.4 |
| Paumelle haute - nœuds extérieurs + lame (vantail 1/3) | inox | plan+photo | 31.4 |

### Vantail 2/3 (guidé)

| Pièce | Matière | Origine de la géométrie | Volume (cm³) |
|---|---|---|---|
| Vantail 2/3 - chants ABS 2 mm | stratifié HPL / ABS | doc | 280.7 |
| Vantail 2/3 - parement HPL 0,8 mm côté couloir | stratifié HPL / ABS | doc | 1118.3 |
| Vantail 2/3 - parement HPL 0,8 mm côté pièce | stratifié HPL / ABS | doc | 1095.7 |
| Vantail 2/3 - cadre de renfort 4 côtés (caché) | bois massif | hypothèse | 14187.1 |
| Vantail 2/3 - âme aggloméré tubulaire | aggloméré tubulaire | hypothèse | 38056.8 |
| Doigt de guidage 2D (2D-Führungsstift) d12 | inox | plan+notice | 10.6 |
| Joint anti-pince-doigts TPE du pli (Fingerschutzdichtung) | élastomère TPE | plan (simplifié) | 965.3 |
| Paumelle basse - nœud central débrayable (vantail 2/3) | inox | plan+photo | 8.6 |
| Paumelle basse - vis Torx TX15 d'ouverture de secours | acier bruni | notice | 0.0 |
| Paumelle haute - nœud central débrayable (vantail 2/3) | inox | plan+photo | 8.6 |
| Paumelle haute - vis Torx TX15 d'ouverture de secours | acier bruni | notice | 0.0 |
| Serrure - têtière inox 235 x 20 x 3 | inox | doc | 11.9 |
| Serrure - coffre à mortaiser (classe 3, silencieuse) | acier zingué | doc (cotes approchées) | 220.3 |
| Serrure - pêne dormant de condamnation (rentré) | inox | doc | 9.4 |
| Rosace de béquille d58 côté pièce | inox | plan | 18.6 |
| Rosace de condamnation WC d58 côté pièce | inox | plan | 18.6 |
| Rosace de béquille d58 côté couloir | inox | plan | 18.6 |
| Rosace de condamnation WC d58 côté couloir | inox | plan | 18.6 |
| Bouton de condamnation WC (côté pièce) | inox | doc | 6.7 |
| Décondamnation de secours à fente + voyant (côté couloir) | inox | doc | 1.0 |

### Béquilles

| Pièce | Matière | Origine de la géométrie | Volume (cm³) |
|---|---|---|---|
| Béquille inox forme U côté pièce | inox | plan | 54.5 |
| Béquille inox forme U côté couloir | inox | plan | 54.6 |
| Carré de béquille 8 mm | acier zingué | doc | 5.1 |

### Pêne

| Pièce | Matière | Origine de la géométrie | Volume (cm³) |
|---|---|---|---|
| Serrure - pêne 1/2 tour revêtu polyamide | polyamide | doc | 12.7 |

### Coulisseau

| Pièce | Matière | Origine de la géométrie | Volume (cm³) |
|---|---|---|---|
| Coulisseau du rail (Gleiter) | polyamide | notice | 13.7 |
| Bague laiton du coulisseau | laiton | notice | 1.1 |

## 9. Ce qui est relevé, ce qui est supposé

- Relevé point par point sur le plan DXF du fabricant, à l'échelle 1 : profils d'huisserie, contours des vantaux, jeux, pivot, axe des paumelles, rail, pivot bas, position ouverte, béquille et rosaces.
- D'après la notice de pose et le descriptif : liste et forme générale des ferrures, serrure, paumelles, matériaux.
- Hypothèse, position du doigt de guidage : calculée pour que la porte se replie à plat, comme sur le plan et les photos. Le croquis de position intermédiaire du même plan suggère un doigt 24 mm plus loin du pli, ce qui empêcherait ce repli. À vérifier sur une porte réelle ou sur une maquette.
- Hypothèses de forme : intérieur des vantaux (cadre de renfort, âme), intérieur de la serrure, équerre du pivot bas, joints.
- Non modélisé : ancrages muraux, vis, joints de raccord au mur.
- Le système de paumelles à ouverture de secours est présenté comme breveté par le fabricant.

## 10. Régénérer ou modifier le modèle

```
pip install cadquery trimesh numpy
cd script
python3 build_rst.py profiles.json sortie
```

Les paramètres sont en tête de `build_rst.py`. La largeur de baie est liée aux profils relevés : pour une autre largeur, décaler aussi les profils de `profiles.json`.

Pour ouvrir la page 3D hors ligne, la servir en local, car un navigateur bloque le chargement de `model.json` depuis un simple double-clic :

```
cd visionneuse
python3 -m http.server 8000
```

puis ouvrir http://localhost:8000. La page charge la bibliothèque three.js depuis Internet.

## 11. Sources

- Küffner, fiche RST en huisserie aluminium (plans DWG, DXF, PDF, descriptif) : https://kueffner.de/produkte/raumspartueren/rst-aluminiumzarge
- Küffner, notice de pose RST V2.0 du 11.03.2024 : https://kueffner.de/sites/default/files/2024-11/Einbauanleitung%20RST-V2.0.pdf
- Küffner, brochure Raumspartüren 03/2023 : https://kueffner.de/sites/default/files/2023-05/K%C3%BCffner%20Raumspart%C3%BCr%202023%20DE.pdf
- Küffner, formulaire de commande 2025 : https://kueffner.de/sites/default/files/2025-08/K%C3%BCffner%20Raumspart%C3%BCr%202025%20Anfrage-Bestellung.pdf

Les documents du fabricant ne sont pas recopiés dans ce dossier : ils se téléchargent aux adresses ci-dessus.
