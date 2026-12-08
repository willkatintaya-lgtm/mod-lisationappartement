# Zone lavabo : bilan à fusionner dans la maquette complète

Branche : `claude/zone-lavabo` (partie de `claude/awesome-hamilton-br1zt8`). Page de la zone : https://claude.ai/artifact/6HQk9SoFJ4sxP4NPGsoNYS
Le propriétaire a déclaré la modélisation de la zone terminée. Repère : celui de l'appartement, en cm.
Origines des cotes : **mesure** (relevé), **deduit**, **proxy** (supposé), **projet** (fiche fabricant d'un produit choisi).

## 1. Choix faits par le propriétaire

| Élément | Choix | Cotes | Origine | Source |
|---|---|---|---|---|
| Éclairage au-dessus du miroir | Applique LED 50 cm noir mat **à la place de la réglette à tube** | 50 × 11,2 (saillie) × 4,4 ; centrée sur le miroir, bas à 169,5 | longueur : fiche ; saillie et hauteur : déduites de « 500 x 112 x 44 mm » (axes non nommés) ; socle, bras, profilé : estimés ; hauteur de pose : estimée (le propriétaire accepte) | Alpinaluz 12 W, 1260 lm, 4000 K, Castorama réf. 8435759608559, 26,95 €. La fiche dit IP44 dans le titre, IP20 dans le tableau : à confirmer |
| Chauffage, petit mur à droite de la porte | **Deux options, pas encore tranchées** (voir 2) | — | — | — |
| Trait rouge vertical optionnel | Repère de travail sur le mur droit, 0 → 182 cm, déplaçable | — | — | Case « Trait rouge » dans la page |

## 2. Options laissées ouvertes (le propriétaire choisira plus tard)

**Chauffage** (panneau « Chauffage » de la page ; Blender : option A dans la scène, option B avec `--chauffage B`) :
- **A — sèche-serviettes Noirot Flobain II 750 W blanc** (N182312, EAN 3465700055946) : 50 × 140, épaisseur 8,6 avec pattes (catalogue Noirot 2026, 15,1 kg, IP24, classe II). 18 tubes ronds en 4 + 6 + 8, boîtier de commande en bas à droite, 2 patères : relevés sur la photo du catalogue. Bas à 20 (proxy). Sur le petit mur, de x 607,2 à 657,2, à la place de l'ancien radiateur.
- **B — radiateur Bestherm Lara 1000 W blanc** (Leroy Merlin 95511353) : 50 × 60 × 12 (fiche LM, 7,3 kg), bas à 25 (minimum de la notice Milla du même vendeur). Même place. Arêtes arrondies, grilles, commande sur le dessus : estimés (aucune photo lisible). À vérifier : l'annonce dit « horizontal » mais donne L 50 < H 60 ; s'il fait 60 de large, il ne tient pas (petit mur 59,2 dans la maquette). Dégagements latéraux de la notice (25 cm) non respectés : 0 côté mur droit, 9,2 côté porte.
- Un Thomson Milla 1000 W (69,2 de large) a été écarté : trop large pour le petit mur.

**Lavabo** (panneau « Lavabo », page reçue du propriétaire puis intégrée) :
- **Option A** : vasque à poser GoodHome Samal Ø 40, plan de 4 cm avec chant rapporté (aspect 11 cm), 3 tiroirs jusqu'au sol, siphon gain de place ; ≈ 160 L ; budget ≈ 185–255 € en récup, ≈ 950 € neuf.
- **Option B** : vasque actuelle gardée, mitigeur neuf, siphon actuel gardé, plan de 4 cm + chant (aspect 15,2), 3 tiroirs dont celui du haut en U ; ≈ 145 L ; ≈ 50–190 €.
- Plus des essais libres (8 vasques, 4 meubles compacts, 9 dessous). Tout est dans `modele/zone_lavabo/options.js`.

## 3. Corrections de la scène (constats du propriétaire, appliquées dans la zone seulement)

| Élément | Avant (maquette complète) | Dans la zone | Origine |
|---|---|---|---|
| Ancien radiateur SDB | sèche-serviettes vertical 50 × 120 (proxy) | supprimé, remplacé par l'option A ou B | — |
| Cloison douche côté lavabo | 40 de profondeur (relevé) | **55**, au ras du bord avant du plan (y 229 → 284) | constat du propriétaire ; contredit le relevé de 40 : **à mesurer, frontière avec la zone douche** |
| Placards hauts SDB, panneau bois sous le lavabo | présents | supprimés | constat |
| Grande étagère | absente | 3 tablettes sur 98 × 30 : bas à 180,5 (101 au-dessus du plan), 220, 257,5 | 180,5 : mesure à confirmer (« 101 au mur jusqu'à la grande étagère » relu comme une hauteur) ; profondeur et 2ᵉ tablette : proxy |
| Miroir | 56 × 87, de 98 à 185 | 56 × 70, de 98 à 168 | proxy |
| Bonde et siphon | sous le centre de la vasque | décalés de 1,1 vers la douche | déduit (repères 1 et 12) |
| Plan du lavabo | « Meuble lavabo » 98 × 55, 56 → 79,5 | même géométrie, renommé ; cotes 99 relevé / 98 entre murs, 23 relevé / 23,5 modélisé, vasque → mur droit 29 (relevé 32) | mesures |
| Retour palier | présent | retiré de la zone : il doublait la cloison et le mur droit (faces confondues, bande noire dans Blender). **Probablement à corriger aussi dans la maquette complète.** | — |

Écarts restant ouverts : mur droit SDB 153 mesuré contre 157 modélisé ; cloison douche 55 contre 40 relevé ; hauteur réelle du miroir et de l'arrivée électrique de l'applique (non bloquant selon le propriétaire).

## 4. Fichiers

Propres à la zone (à reprendre tels quels ou à porter dans `generer.py`) :
- `modele/zone_lavabo.py` : `ajuster(Z)` (corrections, applique, chauffage, cotes, contrôles) et `injecter(html)` (panneaux de la page).
- `modele/zone_lavabo/` : `options.js`, `options.css`, `panneau.html`, `meta.html` (lavabo), `chauffage.js`, `chauffage.html`, `fiche_lavabo.png` (fiche annotée : 98 entre murs, étagère à 180,5, bonde décalée).
- `sorties/v2/zones/lavabo/` : page, `scene.json` (toute la géométrie, options de chauffage dans `zone.chauffage`), `lavabo.blend`, `lavabo.glb`, `rendus/` (face, biais, mur_droit, chauffage, chauffage_pres, + `_option_B`), `cotes.md`. Archive : `sorties/v2/zones/lavabo.zip`.

Fichiers communs modifiés (au plus juste, à fusionner avec les autres zones) :
- `modele/generer.py`, `modele/parametres.yaml` : radiateur SDB horizontal bas (hauteur 45, bas 12, saillie 8, proxys). Dépassé par les options A/B dans la zone ; la maquette complète, elle, montre encore l'ancien radiateur tant que `sorties/v2` n'est pas régénéré.
- `modele/vue3d_modele.html` : option « trait rouge » (`Z.ligne`), active seulement si la zone la déclare.
- `modele/zones.py` : appel de `zone_lavabo.ajuster` / `injecter` et copie de la fiche annotée pour la zone lavabo ; `ligne` et vues `chauffage`, `chauffage_pres` dans la définition de la zone.
- `modele/rendu_blender.py` : diffuseur « (diffuseur LED) » lumineux avec 3 points de lumière invisibles à la caméra ; option `--chauffage X` (images suffixées `_option_X`) ; `lampe()` renvoie l'objet.

Point d'attention pour la fusion : `zones.py` lit `sorties/v2/scene.json`. La zone lavabo en sort désormais identique quelle que soit la version de ce fichier (vérifié), mais il faut régénérer la maquette complète (`generer.py --variante v2`) avant les zones.

Régénérer la zone : `python3 modele/generer.py --variante v2 && python3 modele/zones.py --variante v2 lavabo && python3 modele/rendu_blender.py --variante v2 --zone lavabo && python3 modele/rendu_blender.py --variante v2 --zone lavabo --chauffage B chauffage chauffage_pres && python3 modele/zones.py --variante v2 lavabo --zip`.
