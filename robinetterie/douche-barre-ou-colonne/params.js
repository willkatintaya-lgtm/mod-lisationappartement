/* =====================================================================
   PARAMÈTRES DE LA COMPARAISON — à modifier ici (toutes les cotes en cm)
   La page les relit au chargement. Le panneau « Paramètres » de la page
   permet aussi de les changer en direct puis de copier ce bloc mis à jour.
   ===================================================================== */
window.PARAMS = {
  /* --- Pièce et utilisateur --- */
  hauteurSousPlafond: 260,     // sol fini → plafond
  hauteurMitigeur: 105,        // axe des deux arrivées d'eau (entraxe 150 mm), depuis le sol
  positionMitigeur: 39,        // distance de l'axe du mitigeur au mur du fond, le long de la cloison kitchenette
  largeurDouche: 109,          // de la cloison kitchenette (mur du mitigeur) jusqu'au muret côté lavabo, d'après ton plan
  tailleUtilisateur: 180,      // taille de la personne la plus grande
  distanceUtilisateurMur: 45,  // où la personne se tient, mesuré depuis la cloison du mitigeur

  /* --- Option A : set de douche, barre haute + grosse douchette --- */
  barreBas: 120,               // hauteur du support bas de la barre
  longueurBarre: 90,           // longueur de la barre (85 à 90 cm courant, 110 cm existe)
  diametreDouchette: 13,       // Ø de la douchette (12 à 15)
  inclinaisonDouchette: 40,    // en position haute : angle du jet sous l'horizontale (0 = jet horizontal, 90 = vers le bas)
  longueurFlexibleA: 160,      // 160 à 175
  debitA: 12,                  // L/min sous 3 bar (douchette 12 cm : 8,5 à 15 selon modèle)
  angleJetA: 15,               // demi-angle d'ouverture du jet (douchette)
  usageA: 'haut',              // 'haut' = curseur en haut, ou 'main' = douchette décrochée

  /* --- Option B : colonne de douche classique --- */
  longueurColonne: 110,        // hauteur du tube au-dessus de l'axe du mitigeur (réglable ~95 à 125)
  longueurBras: 37,            // avancée du bras (35 à 45)
  diametrePomme: 25,           // Ø de la pomme de tête (20 à 30)
  inclinaisonPomme: 0,         // inclinaison de la pomme vers l'utilisateur, en degrés (0 à 15)
  debitB: 15,                  // L/min sous 3 bar (pomme pluie : 9 si limiteur « éco », 12 à 15 sinon)
  angleJetB: 5,                // demi-angle d'ouverture de la pluie
  massePomme: 0.9,             // kg, pomme + bras (pour le couple sur la fixation haute)

  /* --- Eau chaude (hypothèse : petit ballon électrique) --- */
  volumeBallon: 75,            // litres
  tempBallon: 55,              // °C
  tempEauFroide: 12,           // °C
  tempDouche: 38               // °C
};
