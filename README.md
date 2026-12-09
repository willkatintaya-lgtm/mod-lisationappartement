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

## Mobilier retenu

Les meubles conçus dans la conversation « Lit-canapé hybride » sont repris tels quels, à leurs cotes exactes :
armoire-lit sur rail avec canapé escamotable (modes salon, salle à manger, nuit), rangement mural avec niche télé,
bureau rabattable côté fenêtre, table de cuisine rabattable sur le petit mur près de la porte, table Levante.

- `mobilier/source/lit-canape-hybride.html` : la page d'origine, avec tous ses mécanismes. C'est la référence pour modifier ces meubles.
- `modele/extraire_mobilier.js` : fait tourner cette page sans écran et exporte ses meubles en glTF, déjà replacés dans l'appartement.
- `sorties/mobilier/*.json` : les meubles exportés (armoire-lit dans ses trois modes ; rangement, bureaux et table fermés ou ouverts).
- `modele/mobilier_boites.json` : leurs encombrements, utilisés pour le plan, les collisions et la maquette FreeCAD.

Après une modification de la page d'origine :

```bash
node modele/extraire_mobilier.js
python3 modele/generer.py
python3 modele/rendu_blender.py --export
```

## Rendus photoréalistes (Blender)

`modele/rendu_blender.py` reconstruit la scène dans Blender à partir de `sorties/scene.json` et calcule des vues avec le moteur Cycles : matériaux physiques, lumière du jour par la fenêtre, lampes, reflets.

```bash
pip install bpy pillow numpy
python3 modele/rendu_blender.py
```

- `sorties/rendus/*.png` : les images.
- `sorties/appartement.blend` : la scène complète, à ouvrir dans Blender pour s'y promener ou la modifier. Le plafond et le décor extérieur sont dans une collection masquée, utilisée seulement pour les rendus.
- `sorties/appartement.glb` : l'appartement seul, ouvert par le dessus, pour les visionneuses 3D en ligne (format glTF). Couleurs unies, sans les textures.
- `python3 modele/rendu_blender.py --export` refait ces deux fichiers sans recalculer les images.
- Ajouter `--essai` pour un rendu rapide en petite taille, ou des noms de vues (`kitchenette`, `fenetre`, `salle_de_bain`, `evier`, `entree`).

## Visite à pied avec l'éclairage de Blender

Dans la page, le bouton « Visite à pied » charge `sorties/visite/` : la géométrie exportée de Blender (`visite.json`, un glTF en un seul fichier ; `visite.glb` en est la version binaire) et trois images de lumière cuite (`lm_murs.jpg`, `lm_sols.jpg`, `lm_equipements.jpg`).

```bash
pip install bpy pillow numpy scipy
python3 modele/rendu_blender.py --cuisson
```

Le calcul prend une vingtaine de minutes. Ajouter `--essai` pour une version rapide et grossière.

## Variantes

Une variante reprend l'appartement avec ses propres choix, sans toucher au modèle de base. Elle est décrite dans
`modele/variantes/NOM.yaml` et ses fichiers vont dans `sorties/NOM/` (plan, IFC, page, rendus, visite).

- `v2`, « entrée ouverte » : rangement mural retiré sauf le meuble télé, trois rangements hauts et peu profonds dans
  l'entrée, et un choix de porte pour la pièce principale et la salle de bain (voir « Portes de l'entrée » plus bas ;
  la porte d'entrée et celles du placard restent).
  Le rangement du mur long s'arrête avant le débattement de la porte d'entrée ; celui du mur de la salle de bain est à
  fleur de la façade du placard ; un petit rangement à clés (37 × 12 cm, toute hauteur) occupe le coin entre la porte de
  la salle de bain et celle de l'entrée, hors du débattement de cette dernière (elle passe à 8 cm).
  Dans la page, chaque rangement se masque et sa profondeur se règle.

  Le rangement du mur long existe en deux options, au choix dans la page : **raccourci** (106 cm, il s'arrête à 40 cm de
  la porte de la pièce principale, passage en biais de 72 cm ; c'est l'option retenue, `options_retenues` dans le fichier
  de la variante) et sur toute la longueur (144 cm, passage en biais de 60 cm).

```bash
python3 modele/generer.py --variante v2
python3 modele/rendu_blender.py --variante v2 --cuisson
python3 modele/rendu_blender.py --variante v2 entree_rangements entree_depuis_porte entree_mur_long entree_mur_sdb meuble_tele
# l'option raccourcie : mêmes commandes avec --option, fichiers suffixés « _court »
python3 modele/rendu_blender.py --variante v2 --option entree_long_court --cuisson
python3 modele/rendu_blender.py --variante v2 --option entree_long_court entree_depuis_porte entree_rangements
```

Fichiers Blender de la variante, dans `sorties/v2/` :

| Option du mur long | Scène Blender | glTF | glTF avec la lumière cuite | Visite de la page |
|---|---|---|---|---|
| Raccourci (retenu) | `appartement_court.blend` | `appartement_court.glb` | `appartement_eclaire_court.glb` | `visite_court/` |
| Toute la longueur | `appartement.blend` | `appartement.glb` | `appartement_eclaire.glb` | `visite/` |

La page d'une variante utilise les mêmes fichiers `mobilier/` et `fiches/` que la page de base.

### Portes de l'entrée

Dans `v2`, les deux passages (entrée → pièce principale, entrée → salle de bain) reçoivent une porte au choix, décrite
dans `modele/variantes/v2.yaml`, section `portes` (`retenue` : le type posé par défaut) :

- **battante** (retenue) : une porte ordinaire. Celle de la pièce principale est inversée par rapport à aujourd'hui :
  charnières côté mur long, elle s'ouvre vers la pièce principale et se range à plat contre le mur long, ce qui libère
  l'entrée pour les rangements. Celle de la salle de bain reste comme aujourd'hui (elle s'ouvre vers la salle de bain).
- **pliante** : une porte pliante-pivotante 1/3 – 2/3 (type « Raumspartür RST »), deux vantaux qui se replient à plat
  contre un montant.
- **sans** : passage libre.

Le plan et l'IFC montrent le type retenu. Dans la page, panneau « Portes de l'entrée » : le type se change pour chaque
passage ; clic sur une porte battante, double-clic sur une porte pliante pour l'ouvrir ou la fermer (touche E dans la
visite à pied). Fermée, une porte arrête le marcheur.

La porte pliante :

- `portes/source/` : le dossier d'origine (fiche technique, script CadQuery, pièces en mm dans `visionneuse/model.json`,
  archive complète). Il décrit la porte pour une baie de 1 060 × 2 130 mm dans un mur de 145 mm. C'est un modèle
  d'étude d'après la documentation publique du fabricant, pas un fichier officiel.
- `modele/porte_rst.py` : remet ces pièces aux cotes de chaque ouverture (70 et 73 cm de large, 215 de haut, cloison de 7 cm)
  et les place dans l'appartement. La quincaillerie garde sa taille réelle ; l'huisserie du dossier ne descend pas sous
  105 mm de mur environ, son adaptation à une cloison de 7 cm est donc approximative. `python3 modele/porte_rst.py 70 215 7`
  affiche les cotes obtenues pour une baie donnée.
- `sorties/v2/portes/*.json` : une porte par fichier (glTF), avec quatre ensembles : bâti, vantail 1/3, vantail 2/3, coulisseau.

Dans Blender : `appartement*.blend` contient les portes retenues, fermées. Pour les images, `--portes battante|pliante|sans`
pose un autre type (fichiers suffixés `_pliante`…) et `--portes-ouvertes` ouvre les portes en grand (suffixe `_ouvertes`).
La lumière cuite de la visite est calculée sans ces portes : la page les pose et les anime.

```bash
python3 modele/rendu_blender.py --variante v2 --option entree_long_court porte_piece_entree porte_piece_salon porte_sdb_entree entree_cles
python3 modele/rendu_blender.py --variante v2 --option entree_long_court --portes-ouvertes porte_piece_entree porte_piece_salon porte_sdb_entree
python3 modele/rendu_blender.py --variante v2 --option entree_long_court --portes pliante --portes-ouvertes porte_piece_entree porte_piece_salon porte_sdb_entree
```

## Zones isolées

Trois morceaux de l'appartement restent à aménager. Chacun est découpé dans la maquette `v2` et posé seul dans un espace
vide (fond noir), pour travailler dessus sans le reste : murs, sol et dalle sont coupés net au bord de la zone, les
équipements sont gardés entiers ou pas du tout. Les coordonnées restent celles de l'appartement.

| Zone | Ce qu'elle contient |
|---|---|
| `kitchenette` | La niche avec ses trois murs sur toute la hauteur (fond, bout du mur long, cloison du placard), le tronçon de mur du placard qui la prolonge, 90 cm de sol devant. |
| `lavabo` | La salle de bain à droite du muret qui sépare la douche du lavabo, muret compris : lavabo, miroir, placards hauts, mur de droite, radiateur, mur de l'entrée avec la porte entière. |
| `douche` | La douche, ses murs, son receveur, et le recul devant elle jusqu'au mur de l'entrée, WC compris. |

```bash
python3 modele/generer.py --variante v2                          # la maquette complète, d'abord
python3 modele/zones.py --variante v2                            # les trois zones (ou : … kitchenette)
python3 modele/rendu_blender.py --variante v2 --zone kitchenette # scène Blender, glTF et images de la zone
python3 modele/zones.py --variante v2 --zip                      # les archives
```

Dans `sorties/v2/zones/CLE/` : `index.html` (la page de la zone, autonome : elle s'ouvre d'un double-clic, sans
connexion), `page.html` (la même, pour une publication en ligne), `CLE.blend`, `CLE.glb`, `rendus/`, `cotes.md` (les cotes
de la zone et leur origine : mesuré, déduit ou proxy), `fiches/`, `scene.json`. L'archive `sorties/v2/zones/CLE.zip`
réunit le tout.

- `modele/zones.py` : la découpe de chaque zone (fonction `zones`), calculée d'après les murs de la scène ; la vue de départ,
  les lampes et les vues Blender de la zone y sont aussi.
- La page d'une zone est la page de la maquette en « mode zone » (`D.zone` dans `modele/vue3d_modele.html`) : mêmes outils
  (mesure, coupe des murs, visite à pied, ajout de volumes), aménagements enregistrés à part pour chaque zone.
- `modele/lib/` : les bibliothèques three.js incluses dans les pages autonomes.

### Les zones reportées dans la maquette complète

Les trois zones ont été travaillées à part, chacune dans sa session et sur sa branche (`claude/zone-kitchenette`,
`claude/zone-lavabo`, `claude/zone-douche`), puis fusionnées ici. Ce que chacune a retenu est décrit dans
`sorties/v2/zones/CLE/DECISIONS.md` (choix, cotes avec leur origine, points encore ouverts).

La variante `v2` déclare ces zones (`zones` dans `modele/variantes/v2.yaml`) ; `generer.py` reporte alors leur contenu dans
la maquette complète avec `modele/integrer_zones.py` :

- dans l'emprise de chaque zone, les équipements de la maquette de départ sont remplacés par ceux de la zone (plaque, évier
  et robinet neufs, capot du mini-four et table sur le mur du placard, rangement au-dessus du meuble haut ; douche sans
  receveur avec sa porte pliante, sa robinetterie et ses tablettes ; applique, étagère, miroir et chauffage côté lavabo) ;
- les murs restent ceux de la maquette, sauf la cloison entre douche et lavabo, que la zone lavabo porte de 40 à 55 cm
  (constat du propriétaire, à mesurer) ;
- les choix encore ouverts restent des options (solides marqués `option`) : robinetterie de la douche A ou B, tablettes sur le
  pan coupé ou le muret bas, chauffage A ou B. La page en montre une par groupe et permet d'en changer (bloc « Kitchenette,
  douche, lavabo ») ; Blender, le plan et l'IFC posent l'option par défaut (`--choix CLE` pour une autre dans Blender) ;
- le capot du four (fermé ou en cuisson) et le rangement haut de la kitchenette sont des rangements de projet comme ceux de
  l'entrée ; la table de cuisine rabattable du mobilier retenu (`bureau2`) est retirée, la table de la kitchenette la remplace ;
- la comparaison des lavabos (options A et B) reste dans la page de la zone lavabo : la maquette garde la vasque actuelle.

`sorties/v2/scene_base.json` est la maquette avant report : c'est d'elle que `zones.py` découpe les zones, pour qu'elles ne
changent pas quand leurs choix reviennent dans `scene.json`. Ordre de génération :

```bash
python3 modele/generer.py --variante v2                 # maquette complète, zones reportées, scene_base.json
python3 modele/zones.py --variante v2 douche lavabo     # pages des zones
python3 modele/zone_kitchenette.py                      # la kitchenette a son propre script (il relance zones.py)
```

Une incohérence reste ouverte à la frontière de deux zones : la porte de douche a été dessinée sur une cloison de 40 cm
(ouverture de 84,3 cm, non confirmée), la zone lavabo dit que cette cloison fait 55 cm. La maquette garde les deux tels
quels ; il faut mesurer la cloison et l'ouverture de la douche avant toute commande.

## Mécanismes et meubles déplaçables (page de `v2`)

La page de `v2` ne montre plus des poses fixes : elle rejoue les mécanismes des pages d'origine du propriétaire.

- **Armoire-lit, canapé, bureau** : `generer.py` extrait de `mobilier/source/lit-canape-hybride.html` le calcul lui-même
  (paramètres, cinématique, enchaînement des étapes et ses messages) et l'embarque dans la page (objet `MOT`). Les pièces
  viennent de `sorties/mobilier/pieces.json`, exportées une fois à plat par `node modele/moteur_mobilier.js`. Modes salon,
  salle à manger et nuit animés ; l'armoire roule sur son rail (curseur, trois positions, ou en l'attrapant) ; le canapé sorti,
  le bureau et la table Levante se déplacent en les attrapant ; l'abattant du bureau s'ouvre.
- **Capot du mini-four et table de la kitchenette** : `node modele/mecanisme_capot.js` fait tourner la page de la kitchenette
  et enregistre, pas à pas, la position de chaque pièce pendant l'ouverture du capot et de la table
  (`sorties/v2/mecanismes/capot.json` et `capot_pistes.json`). La page rejoue ces positions (boutons du bloc « Mécanismes »).
- **Meuble télé** : il glisse le long de son mur, entre le radiateur et la porte ouverte (`glisse` de son rangement).
- Blender, le plan et l'IFC gardent l'état de repos : mode salon, armoire à sa position par défaut, capot fermé.

Ces réglages se déclarent dans `modele/variantes/v2.yaml`, clé `page` : `avec` (mobilier animé, capot animé), `fige` (ce qui
est validé et n'a plus de réglage : rangements, portes) et `sans` (blocs retirés de la page : lit au plafond, variantes,
fiches, écarts, cotes). Les choix arrêtés dans une zone s'y notent avec `tranche` (douche : barre haute, tablettes sur le pan coupé).

## Interface de la page de `v2`

La page de `v2` se présente comme un logiciel (`interface: pro` dans la clé `page` de la variante) : la maquette occupe l'écran,
avec une barre d'outils fine (vues, mesure, coupe des murs) et un tiroir « Composition » (choix encore ouverts, validation,
ajout de meubles).

- **Une étiquette sobre sur l'objet survolé ou visé** : son nom, puis « Manipuler » (double-clic ou touche `O`) et
  « Plus d'informations » (touche `I`). Les portes et la porte de douche n'ont pas de panneau : le double-clic ou `O` les ouvre
  et les ferme directement ; le chauffage de la salle de bain propose « Changer ».
- **Manipuler** ouvre un panneau d'actions en toutes lettres et **fige la navigation** (on ne marche plus, la vue ne tourne
  plus ; les mécanismes, eux, bougent). Flèches haut et bas pour déplacer le curseur, `Entrée` pour faire, ou le chiffre de la
  ligne ; un point marque l'état en place. Pour l'armoire-lit : « Ranger le canapé », « Déplier le canapé », « Déplier le lit »,
  « Déplacer le lit » (second panneau : 10 cm à gauche, 10 cm à droite). Le meuble du four et la table de la kitchenette sont
  deux objets distincts.
- **Plus d'informations** ouvre une fenêtre en portrait qui arrête la maquette. Elle est vide pour l'instant.
- **Toutes les fenêtres se ferment par une petite croix encadrée** (ou `Échap`), qui remonte d'un niveau.
- **`Échap` met la vue en pause**, comme dans un jeu, aux couleurs de la barre d'outils (qui reste utilisable) : « Reprendre »,
  « Configuration » (les trois dispositions), « Informations », « Valeurs par défaut » (tout revient comme à l'ouverture :
  configuration de départ, portes fermées, murs entiers ; `reinitialiser`). « Informations » ouvre une liste qui défile
  (flèches ou souris), chaque ligne ouvre son texte. La liste vient de `page.informations` dans la variante
  (`[{titre, texte}]`) ; tant qu'elle n'y est pas, des lignes « X » sans texte. Au doigt, le petit bouton pause à droite
  de la barre remplace `Échap`.
- **Outils de la vue**, réunis en bas à droite (`#outils3d`). En vue 3D : « Coupe des murs » (un bouton qui déplie sa jauge), « Informations »,
  « Étiquettes ». « Informations » pose un point rouge sur chaque objet qui a une fiche (`ciblesInfo`, `majPointsInfo`) ; le
  point grossit sous le pointeur, un clic ouvre la fiche. « Étiquettes » affiche ou non l'étiquette au survol (le double-clic
  ouvre toujours « Manipuler »). Les points s'estompent puis disparaissent quand on regarde d'en haut (ils se confondraient), et s'écartent s'ils se
  touchent. En vue 2D : seulement « Mesurer » (premier point posé au clic, trait rouge épais qui suit le pointeur, distance
  écrite au-dessus du trait une fois le second point posé), aucune étiquette. En visite à pied : aucun de ces outils,
  et « Plus d'informations » (`I`) reste sur l'étiquette de l'objet visé.
- **Table basse** : « Hauteur » et « Rallonges » ouvrent chacun leur panneau. **En visite à pied**, le bureau et le meuble
  télé ne se déplacent pas (on les déplace en vue 3D) et la coupe des murs n'est pas affichée.
- **La barre d'outils** ne porte plus que les vues (« Vue 3D », « Vue 2D », « Visite à pied »), la mesure et la coupe des murs : le titre, la case « Noms » et le tiroir
  « Composition » (ajout de meubles, meubles posés, validation) ont été retirés de cette page.
- **Dans la visite à pied**, seuls les murs arrêtent le marcheur : on traverse les meubles et les portes fermées. La mesure
  n'y est pas proposée ; les flèches sont petites, en bas à gauche. Aucun message d'explication ne s'affiche en bas d'écran.
- **La coupe des murs ne coupe que les murs** : le mobilier reste entier.
- **L'éclairage calculé par Blender n'est pas chargé** (`lumiere_calculee` dans `page.sans`) tant qu'il date d'avant les
  couleurs du projet ; retirer ce mot de la liste après un nouveau calcul.
- Le code est dans `modele/vue3d_modele.html`, section « interface logiciel » (`cibleSous`, `ficheDe`, `etiquetteDe`,
  `ouvrirManip`, `ouvrirInfo`, `ouvrirPause`, `majHud`).

### Couleurs du projet

La variante porte une `palette` (bois clair du cadre de l'armoire-lit, bois foncé, blanc, poignées) et un `habillage` : des
règles « nom de pièce → couleur » appliquées après l'intégration des zones, et une liste de pièces à retirer (les trous
d'aération du meuble du four). Tous les rangements, les portes, le plan du lavabo, le bureau, le meuble télé et les placards
de la kitchenette sont en bois clair ; le panneau au-dessus de la kitchenette et le panneau derrière le four sont blancs ; la
table de la kitchenette est en bois foncé. `poignees: barres` pose des barres verticales sur les placards de la kitchenette,
`radiateur_piece: lara` remplace le convecteur de la pièce principale par le radiateur à inertie de la salle de bain,
`entree_long_niche: 0` remplace la niche du rangement du mur long par une porte (la niche du rangement à clés reste).
Les rendus Blender et l'éclairage calculé de la visite n'ont pas été refaits depuis : ils montrent encore les anciennes couleurs.

### Fiches d'information (`modele/variantes/v2_informations.yaml`)

Une fiche par objet : son titre, son texte (repris du document « Objets » du propriétaire ; cinq fiches qui n'y étaient pas
— rangement mural, sèche-serviette ou radiateur, rangements de la kitchenette, plaque de cuisson, évier — ont été rédigées
ensuite et arrêtées par lui), et ce qui la rattache à la maquette : `cibles` (objets manipulables), `noms` (expression sur le nom des volumes
fixes, limitée à une `zone`), `agencement` (rangements du projet), `sols` (pièces). `generer.py` retrouve les volumes et
passe le tout à la page (`page.informations`). La page les montre de trois façons : « Plus d'informations » (`I`) sur
l'objet visé en visite à pied, un point rouge par objet en vue 3D (bouton « Informations »), et la liste du menu pause.
Un objet sans fiche (le meuble télé, par exemple) ne propose pas d'information. Pour changer un texte : modifier le fichier,
puis `python3 modele/generer.py --variante v2`.

### Rendu réaliste (`page.rendu: realiste`)

Trois couches, aucune ne demande de calcul lourd au navigateur et aucune ne touche à l'interactivité :

1. **Dans la page** : matières physiques (`Mat()`), ambiance d'intérieur fournie avec la bibliothèque (`RoomEnvironment`,
   calculée une fois au chargement), soleil et ciel réglés pour garder les couleurs choisies (pas de courbe « filmique » :
   essayée, elle les délave), ombres recalculées seulement quand quelque chose a pu bouger (`ombres()`), léger
   assombrissement des coins de l'image en visite à pied (un simple calque).
2. **Relief du sol** : `modele/sols.py` écrit `sols/sols_relief.jpg` (le fil du bois et les joints, tirés de l'image du
   sol) ; la page s'en sert pour accrocher la lumière sur le parquet et le carrelage.
3. **Occlusion cuite par Blender** : `python3 modele/rendu_blender.py --variante v2 --option entree_long_court --occlusion`
   (environ 10 minutes) écrit `sorties/v2/occlusion/` : `scene.json` (murs, sols, équipements et rangements fixes, avec
   leurs coordonnées de cuisson) et `ao_<jeu>_<groupe>.jpg`. La page affiche cette géométrie à la place de la sienne quand
   les murs sont entiers (`montrerOcclusion`) : coins, dessous et arrière des meubles assombris. L'occlusion ne dépend que
   des formes — un changement de couleur ne la périme pas — et n'agit que sur la lumière d'ambiance ; le soleil, ses ombres
   et tout ce qui bouge restent calculés par la page.
   - **Un jeu par configuration** (Salon, Salle à manger, Chambre) pour les murs et les sols, plus un jeu « vide » sans les
     meubles mobiles, affiché dès qu'un meuble quitte sa place. L'encombrement des meubles mobiles est relevé dans la page
     elle-même : `node modele/occulteurs.js` → `modele/occulteurs_v2.json` (à refaire si une configuration change).
   - Ce que la page dessine ou anime elle-même n'est pas cuit : options encore ouvertes (chauffage), portes, meuble du four,
     objets 3D fournis (lampes, réfrigérateur).
   - Quand la coupe des murs descend, la page redessine les murs elle-même, sans occlusion.
   - À refaire quand une **forme** change (un mur, un rangement, une configuration) ; pas pour une couleur.

L'ancien éclairage complet cuit (`--cuisson`, dossier `visite_court/`) n'est plus chargé par cette page.

### Objets 3D fournis (`objets/`)

Deux modèles reçus du propriétaire, posés par la page de `v2` à la place des volumes du modèle (clé `objets` de la variante) :

- `objets/kranbalk/` : suspension IKEA KRANBALK beige (49 × 37 cm, trois globes), à l'emplacement du plafonnier de la pièce
  principale et de la suspension de l'entrée ;
- `objets/porte_postformee/` : bloc-porte postformé 204 × 73 marron foncé (hors tout 206,9 × 77,5), pour les deux portes
  intérieures. Les ouvertures du modèle font 73 et 70 de large sur 215 de haut : le bloc est resserré en largeur pour y
  tenir et le dessus est comblé sur 8 cm — **en vrai, ce bloc demande une ouverture de 77,5 de large**. Le sens du projet
  est gardé (charnières côté mur long pour la pièce principale, côté porte d'entrée pour la salle de bain ; ouverture vers
  la pièce) : le modèle, « poussant gauche », est retourné en miroir quand il le faut, la poignée suit.

- `objets/frigo/` : réfrigérateur intégrable Schneider SCRF880S-D avec sa porte décor, à la place du volume sous la plaque
  de cuisson. Le meuble et le plan de travail de l'archive ne sont pas repris. L'emplacement fait 58,9 de large et 85,1 de
  haut sous le caisson de la plaque : le modèle est resserré pour y tenir (largeur × 0,99, hauteur × 0,97). La porte décor
  prend la couleur des meubles et reçoit une poignée barre ; la porte s'ouvre et se referme (double-clic ou `O`), charnières
  côté colonne du four.

`modele/objets.py` réunit chaque glTF en un seul fichier (`sorties/v2/objets/*.json`) ; la page les charge (`chargerObjets`).
Le plan, l'IFC et Blender gardent les anciens volumes tant qu'ils ne sont pas refaits.

## Sols, lavabo, toilettes (variante `v2`)

- **Sols finis** : `sols: calepinage` dans la variante. `modele/sols.py` dessine chaque lame et chaque carreau du calepinage du
  propriétaire (`sols/source/calepinage_studio.json` : parquet Barlinek XL dans la pièce principale et l'entrée, carrelage
  Tiber 60,4 dans la salle de bain) dans une image, `sorties/v2/sols/sols.jpg`, plaquée sur les sols par la page et par Blender.
  Le bois et la pierre sont dessinés par le programme : une évocation, pas une photo des produits. Le calepinage ne carrelle pas
  l'emplacement de la douche.
- **Lavabo retenu** : option A de la zone lavabo (vasque à poser Samal Ø 40, plan de 4 cm, trois tiroirs). `node modele/lavabo_retenu.js A`
  fait tourner la page de la zone et relève les pièces qu'elle pose ; `tranche: {Lavabo: A}` les reporte dans la maquette.
- **Toilettes** : WC à poser à réservoir attenant, forme d'un pack courant (pied, cuvette, abattant, réservoir) ; les cotes
  d'ensemble restent celles du modèle (63 × 37, proxys).
- **Emplacements arrêtés dans la page** (armoire sur son rail, bureau, table Levante, meuble télé) : reportés dans
  `modele/mobilier_place.json` et `tele_debut`, donc dans la page, Blender, le plan et l'IFC. Après un changement :
  `node modele/extraire_mobilier.js && node modele/moteur_mobilier.js`.

## Valider des choix dans la page

Dans le bloc « Aménagement », **Valider ces choix** garde ce qui est affiché comme référence : rangements (affichés ou non,
profondeur, option), type des portes, options encore ouvertes des zones, meubles posés et mobilier sur mesure gardé.
**Revenir aux choix validés** remet cet état en place, et une variante A, B ou C où rien n'est encore enregistré en part.

L'état validé est écrit dans la base de la page publiée (document `validations/choix-valides` ; pour une zone,
`validations/zone-CLE-choix-valides`) et, à défaut, dans le navigateur. C'est ce document qu'on relit pour reporter les
choix dans la maquette elle-même (`modele/variantes/v2.yaml`, puis plan, IFC et Blender) : la page ne modifie pas les fichiers.

## Modifier le modèle

1. Changer une valeur dans `modele/parametres.yaml`.
2. Relancer :

```bash
pip install ifcopenshell matplotlib pyyaml
python3 modele/generer.py
python3 modele/rendu_blender.py   # pour refaire aussi les rendus
```

Les trois sorties sont régénérées.
