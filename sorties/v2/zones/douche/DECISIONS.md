# Zone douche : remise à la session principale

Branche : `claude/zone-douche` (part de `e3193ce` sur `claude/awesome-hamilton-br1zt8`, 7 commits, avance rapide possible tant que
la branche principale n'a pas bougé). Modélisation déclarée terminée par le propriétaire le 8 décembre 2026.

**Consigne du propriétaire pour la fusion : ne rien exécuter avant d'avoir reçu les données de toutes les sessions filles
(kitchenette, lavabo, douche).**

Unité : cm. Repère de l'appartement. Origine des cotes : mesure, deduit, proxy (supposé), projet (choisi, pas encore posé).

## Ce qui est décidé

| Sujet | Décision | État |
|---|---|---|
| Receveur | Retiré : il n'y en a pas, le sol PVC de la salle de bain continue dans la douche | décidé |
| Fermeture | Porte pliante 2 volets, repliée dans la douche (à la place de la coulissante envisagée au départ) | retenue par le propriétaire (sa fiche) |
| Robinetterie | Deux options modélisées : A barre haute + douchette, B colonne | **choix A / B non tranché** |
| Rangement | Deux tablettes à coller, sans perçage | décidé ; **emplacement non tranché** (pan coupé par défaut, muret bas en variante) |
| Étagère télescopique, tablettes vissées, niche encastrée | Écartées pour l'instant | discuté, non modélisé |

## 1. Receveur retiré

- Quoi : le solide « Receveur de douche » (89 × 80, haut de 2, hauteur jamais mesurée) n'est plus dans la zone ; les 4 parois taupe
  descendent à z = 0. Son emplacement reste montrable dans la page (bouton « Où était le receveur »).
- Pourquoi : demande du propriétaire ; sa fiche de porte indique « sol PVC continu, non percé ».
- À reporter dans la maquette complète : supprimer la ligne `objet("Receveur de douche", …)` de `modele/generer.py` (ligne 262) et
  faire partir les 4 parois « Douche (paroi …) » de 0 au lieu de 2. La zone le fait aujourd'hui par `"sans"` et `"au_sol"` dans
  `zones.py` ; une fois `generer.py` corrigé, ces deux clés deviennent inutiles (le pointage, lui, lit le solide dans la scène
  complète : il faudra lui donner le polygone autrement, ou le retirer).
- Non vérifié : pente du sol, seuil éventuel, position de la bonde. Aucune photo du sol de la douche.

## 2. Porte de douche pliante

- Source : fiche du propriétaire, copiée dans `portes/porte-douche-pliante/` (variante « p2i »). Géométrie : `modele/zone_douche.py`, `porte()`.
- Ligne de pose : en biais, de l'angle intérieur du bout du muret bas (478, 204) à celui du muret côté lavabo (552,2, 244).

| Cote | Valeur | Origine |
|---|---|---|
| Ouverture coin à coin | 84,3 | deduit de la maquette, **non confirmé** (cote dictée de 50, jamais expliquée) |
| Biais de la ligne par rapport au muret bas | 28,3° | deduit |
| Profilés muraux | 2,5 de large, 3 d'épaisseur | projet (hypothèse de la fiche) |
| Volets | 2 × 39,2, verre de 0,8 | deduit / projet |
| Hauteur | 0,8 à 200, rail haut 200 à 203 (4 d'épaisseur) | projet |
| Cales biaises | 2 triangles contre les tranches des murets | projet |
| Pli maximal | 88°, paquet rangé dans la douche contre le muret bas | projet |
| Passage porte ouverte | 76,6 | deduit (les fabricants annoncent souvent 5 à 10 de moins) |

- Rien n'est fixé au sol. Charnière côté muret bas.
- Réserve : tout repose sur l'ouverture de 84,3. À re-mesurer coin à coin (bas, milieu, haut) avant toute commande.

## 3. Robinetterie : deux options, choix ouvert

- Source : fiche du propriétaire « Barre haute ou colonne », copiée dans `robinetterie/douche-barre-ou-colonne/` (valeurs de son
  `params.js`). Géométrie : `modele/zone_douche.py`, `robinetterie()`. Sur la paroi côté kitchenette (x = 443).

| Cote | A · barre haute + douchette | B · colonne | Origine |
|---|---|---|---|
| Mitigeur : hauteur de l'axe | 105 | 105 | projet |
| Mitigeur : distance au mur du fond | 39 | 39 | **proxy**, à mesurer |
| Mitigeur | sans inverseur | à inverseur + douchette à main | projet |
| Ensemble | barre de 90, support bas à 120, douchette Ø 13 inclinée de 40° | colonne de 110 au-dessus du mitigeur, bras de 37, pomme Ø 25 | projet |
| Point d'eau | 211 | 211,5 | deduit |
| Haut de l'ensemble | 216 | 217 | deduit |
| Avancée depuis la paroi | 20 | 56 | deduit |

- Non repris de la fiche : cônes d'eau, silhouette, calcul d'eau chaude.
- Le propriétaire n'a pas choisi entre A et B. La zone garde les deux (solides marqués `"option": "A"` ou `"B"`).

## 4. Tablettes à coller

- Deux tablettes de 26 × 16 (proxy : lu dans le titre d'une fiche tesa Aluxx, fiche non ouverte), dessus à 120 et 150 du sol (projet).
  Géométrie : `modele/zone_douche.py`, `tablettes()`.
- Emplacement P (défaut) : sur le pan coupé (30 de large, mesure), à l'opposé de la robinetterie. 2 de marge de chaque côté,
  environ 14 du verre de la porte fermée. Reçoit le jet de l'option A.
- Emplacement M (variante) : face intérieure du muret bas (34 de long libres), à gauche de la robinetterie. Hors du jet, mais
  **1,7 de jeu seulement** avec la porte repliée (sans poignée), sur des cotes non confirmées. Viable avec une tablette de 10 à 12 de profondeur.
- Le propriétaire n'a pas tranché ; conseil donné : pan coupé, ou décider sur place une fois la porte posée.
- Inconnues : matière des panneaux taupe (il faut du lisse non poreux pour coller), ce qu'il y a derrière le pan coupé.

## Fichiers

Propres à la zone :
- `modele/zone_douche.py` : porte, robinetterie, tablettes (solides, cotes, options).
- `sorties/v2/zones/douche/` : `scene.json` (117 solides), `index.html` (autonome), `page.html` (publiée), `cotes.md` (55 cotes),
  `LISEZ-MOI.txt`, `douche.blend` et `douche.glb` (option A, tablettes sur le pan coupé, porte fermée), `douche_B.blend` et
  `douche_B.glb` (option B), `rendus/` (9 images), ce fichier. Archive : `sorties/v2/zones/douche.zip` (7,8 Mo).
- `portes/porte-douche-pliante/` et `robinetterie/douche-barre-ou-colonne/` : les fiches du propriétaire (sans les bibliothèques three.js).
- Page publiée : https://claude.ai/artifact/Ho7CWtSGKeuKcrjbZY86sK (version 7).

Fichiers communs modifiés (à fusionner avec ceux des autres sessions ; aucun effet hors d'une zone qui s'en sert) :
- `modele/zones.py` (+44) : clés de zone `sans`, `au_sol`, `pointages`, `ajouts` (module.fonction qui renvoie solides, cotes,
  porte, options) ; `Z.zone.pointages`, `Z.zone.porte`, `Z.zone.options` (liste de groupes) ; vues `robinetterie`, `tablettes`,
  `muret` ; LISEZ-MOI complété quand la zone a des options ; le compte d'équipements ignore les solides à option.
- `modele/vue3d_modele.html` (+81) : boutons de pointage ; porte pliante de zone animée (`PZ`, solides `volet`) ; sélecteurs
  d'options (`GRZ`, `OPTZ`, solides `option`) ; noms de sections `porte_douche`, `robinetterie`, `rangement`. Tout est conditionné à `Z`.
- `modele/rendu_blender.py` (+19) : `--choix CLE[,CLE]` (option posée, suffixe des fichiers) ; pas de portail de fenêtre dans une
  zone ; matières « Robinetterie… », « Porte de douche (… », « Tablette à coller… ».
- `README.md`, `generer.py`, `parametres.yaml`, `mesures/` : non touchés.

Régénérer la zone : `python3 modele/zones.py --variante v2 douche`, `python3 modele/rendu_blender.py --variante v2 --zone douche`,
`python3 modele/rendu_blender.py --variante v2 --zone douche --choix B robinetterie interieur`, puis `zones.py … --zip`.
`--choix M muret` donne l'image de la variante muret bas (les `douche_M.blend/.glb` produits ont été supprimés).

## Pour la fusion dans la maquette complète

1. Receveur : voir section 1 (`generer.py`).
2. Porte, robinetterie, tablettes : `zone_douche.ajouts(D)` prend la scène complète et rend des solides dans le repère de
   l'appartement ; ils peuvent être ajoutés tels quels à la scène complète. La page complète n'anime pas la porte de zone et n'a pas
   les sélecteurs (code conditionné à `Z`) : à étendre si on veut les mêmes boutons hors zone.
3. Options : tant que A / B et P / M ne sont pas tranchés, garder les deux et le marquage `option`.
4. Le muret côté lavabo est la frontière avec la zone lavabo : rien n'y a été modifié ici. La fiche robinetterie suppose un plan
   vasque qui dépasse de 15 au-delà de ce muret (proxy de la fiche, non repris dans la zone).

## Mesures et photos encore attendues du propriétaire

Aucune n'a été fournie pendant la session. Par ordre d'importance :
1. Ouverture de la douche coin à coin, en bas, au milieu, en haut (le « 50 » dicté contre 84,3 dans le modèle) ; les deux bouts de
   muret sont-ils face à face ou décalés.
2. Position réelle des arrivées d'eau : mur, hauteur, distance au mur du fond.
3. Épaisseur et hauteur des deux murets ; angle réel du pan coupé ; ce qu'il y a derrière.
4. Sol de la douche : pente, seuil, position de la bonde.
5. Matière des panneaux taupe ; nature du plafond au-dessus de la douche.
6. Photos : ouverture de face, intérieur (robinetterie actuelle, sol), pan coupé et muret côté lavabo.
L'écart de fermeture de la salle de bain (4 sur le mur droit, environ 17 selon le chemin) reste non résolu.

## Vérifications faites

- Page : captures Playwright (ordinateur et téléphone) du pointage, de la porte fermée et ouverte, des sélecteurs, de la variante
  muret bas porte ouverte ; aucune erreur de script.
- Blender : rendus regardés pour la porte, les deux robinetteries, les tablettes (pan coupé et muret bas).
- Non vérifié : ouverture des `.blend` et `.glb` dans un autre logiciel ; `douche.blend` date d'avant le marquage `option` des
  tablettes (même géométrie).
