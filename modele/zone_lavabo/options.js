// Zone lavabo : comparaison de vasques et de dessous, options A et B. Injecté par modele/zone_lavabo.py dans la page de la zone seulement.
// =================================================================== lavabos compacts à comparer
// Chaque modèle est posé contre le mur du miroir (y = 284), entre la cloison de douche (x = 559,2) et le mur droit (x = 657,2).
// Cotes extérieures : fiches fabricant. Cuve, épaisseur et plage de robinetterie : estimées d'après les photos (marquées « estimé »).
const LAV = { mur: 284, xg: 559.2132034355964, xd: 657.2132034355964, xBonde: 599.1132034355964, yRadia: 135, haut: 85 };
const LAV_NOMS = /^(Plan du lavabo|Vasque|Bonde|Robinet lavabo|Siphon lavabo)/;
const LAV_ACTUEL = D.solides.filter(o => LAV_NOMS.test(o.nom));
LAV_ACTUEL.forEach(o => { o.lavabo = true; });
const BLANC = "#fbfbf9", INOX = "#d5d8da", GRIS = "#9aa0a6", NOIR = "#3a3d40";

function lavSolide(nom, poly, z0, z1, couleur, plus) {
  return Object.assign({ nom, poly, z0, z1, couleur, cat: "mobilier", tex: null, trous: [], cuve: null, forme: null, lavabo: true }, plus || {});
}
function rectArr(x0, y0, x1, y1, r) {
  r = Math.max(0.3, Math.min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01));
  const pts = [], coins = [[x1 - r, y1 - r, 0], [x0 + r, y1 - r, 90], [x0 + r, y0 + r, 180], [x1 - r, y0 + r, 270]];
  for (const [cx, cy, a0] of coins) for (let i = 0; i <= 5; i++) { const a = (a0 + 18 * i) * Math.PI / 180; pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
  return pts;
}
function ellipse(cx, cy, ra, rb, n) {
  n = n || 48; const pts = [];
  for (let i = 0; i < n; i++) { const a = 2 * Math.PI * i / n; pts.push([cx + ra * Math.cos(a), cy + rb * Math.sin(a)]); }
  return pts;
}
function lavCylindre(nom, c, axe, r, l, couleur, sphere) {
  const n = Math.hypot(...axe) || 1, u = axe.map(a => a / n), e = [Math.abs(u[0]) * l / 2 + r, Math.abs(u[1]) * l / 2 + r, Math.abs(u[2]) * l / 2 + r];
  return lavSolide(nom, [[c[0] - e[0], c[1] - e[1]], [c[0] + e[0], c[1] - e[1]], [c[0] + e[0], c[1] + e[1]], [c[0] - e[0], c[1] + e[1]]], c[2] - e[2], c[2] + e[2], couleur,
    { forme: { type: sphere ? "sphere" : "cylindre", c, axe, r, r2: r, l } });
}
// Mitigeur sur plage, mêmes proportions que celui relevé sur place
function lavMitigeur(cx, y, z) {
  return [
    lavCylindre("Mitigeur (corps)", [cx, y, z + 4.5], [0, 0, 1], 2.3, 9, INOX),
    lavCylindre("Mitigeur (bec)", [cx, y - 5.6, z + 5.6], [0, -1, -0.18], 1.25, 11, INOX),
    lavCylindre("Mitigeur (levier)", [cx, y - 2.6, z + 11.4], [0, -0.85, 0.5], 0.7, 10, INOX),
    lavCylindre("Mitigeur (tête)", [cx, y, z + 9.2], [0, 0, 1], 2.3, 0, INOX, true),
  ];
}
function lavBonde(cx, cy, z) {
  return [lavSolide("Bonde", ellipse(cx, cy, 3.15, 3.15, 20), z, z + 0.4, GRIS), lavSolide("Bonde (trou)", ellipse(cx, cy, 1.9, 1.9, 20), z + 0.4, z + 0.5, NOIR)];
}
// Siphon bouteille chromé, visible sous un lavabo suspendu, avec son départ vers le mur
function lavSiphon(cx, cy, zBas, apparent) {
  const c = apparent ? "#c9ccce" : "#8f9499";
  return [
    lavCylindre("Siphon (tube)", [cx, cy, zBas - 7], [0, 0, 1], 1.6, 14, c),
    lavCylindre("Siphon (culot)", [cx, cy, zBas - 17], [0, 0, 1], 3, 9, c),
    lavCylindre("Siphon (départ au mur)", [cx, (cy + LAV.mur) / 2, zBas - 15], [0, 1, 0], 1.6, LAV.mur - cy, c),
  ];
}
// Vasque rectangulaire : corps plein, rebord percé de la cuve. encastre = la cuve plonge dans un meuble, seul le plateau dépasse.
function lavVasque(m, cx) {
  const y0 = LAV.mur - m.P, x0 = cx - m.L / 2, x1 = cx + m.L / 2, zh = LAV.haut, zf = zh - m.prof;
  const bx0 = cx - m.li / 2, bx1 = cx + m.li / 2, by0 = y0 + m.avant, by1 = by0 + m.pi;
  const ext = rectArr(x0, y0, x1, LAV.mur, m.r), cuve = rectArr(bx0, by0, bx1, by1, m.ri), paroi = rectArr(bx0 - 1.2, by0 - 1.2, bx1 + 1.2, by1 + 1.2, m.ri + 1.2);
  const nom = m.court, s = [];
  if (m.encastre) {
    s.push(lavSolide(nom + " (plateau)", ext, zh - m.ep, zh, BLANC, { trous: [cuve] }));
    s.push(lavSolide(nom + " (cuve)", paroi, zf, zh - m.ep, BLANC, { trous: [cuve] }));
    s.push(lavSolide(nom + " (fond de cuve)", paroi, zf - 1.2, zf, BLANC));
  } else {
    s.push(lavSolide(nom + " (corps)", ext, zh - m.h, zf, BLANC));
    s.push(lavSolide(nom + " (cuve)", ext, zf, zh, BLANC, { trous: [cuve] }));
  }
  const bcy = (by0 + by1) / 2;
  s.push(...lavBonde(cx, bcy, zf));
  s.push(...lavMitigeur(cx, LAV.mur - (m.P - m.avant - m.pi) / 2 - 0.5, zh));
  s.push(...lavSiphon(cx, bcy, m.encastre ? zf - 1.2 : zh - m.h, !m.meuble));
  return { solides: s, paroi, zf };
}
// Meuble suspendu sous vasque : caisson + façades (portes ou tiroirs). Le haut du caisson est creusé pour laisser plonger la cuve.
function lavMeuble(m, cx, v) {
  const mb = m.meuble, x0 = cx - mb.L / 2, x1 = cx + mb.L / 2, y0 = LAV.mur - mb.P, zh = LAV.haut - m.ep, z0 = zh - mb.H, ep = 1.6, s = [];
  const caisson = [[x0, y0 + ep], [x1, y0 + ep], [x1, LAV.mur], [x0, LAV.mur]], zc = v.zf - 1.5;
  s.push(lavSolide(m.court + " (meuble)", caisson, z0, zc, mb.couleur));
  s.push(lavSolide(m.court + " (meuble, haut)", caisson, zc, zh, mb.couleur, { trous: [v.paroi] }));
  const jeu = 0.3;
  if (mb.facades === "portes") {
    for (const [a, b] of [[x0, cx - jeu / 2], [cx + jeu / 2, x1]]) s.push(lavSolide(m.court + " (porte)", [[a, y0], [b, y0], [b, y0 + ep], [a, y0 + ep]], z0, zh, mb.facade));
  } else {
    const zm = z0 + mb.H * 0.55;
    s.push(lavSolide(m.court + " (tiroir bas)", [[x0, y0], [x1, y0], [x1, y0 + ep], [x0, y0 + ep]], z0, zm - jeu / 2, mb.facade));
    s.push(lavSolide(m.court + " (tiroir haut)", [[x0, y0], [x1, y0], [x1, y0 + ep], [x0, y0 + ep]], zm + jeu / 2, zh, mb.facade));
  }
  return s;
}
// Plan court en chêne sur consoles + vasque ovale à poser + robinetterie murale
function lavPlanVasque(m, cx) {
  const p = m.plan, x0 = cx - p.L / 2, x1 = cx + p.L / 2, y0 = LAV.mur - p.P, zp = LAV.haut - m.h, s = [];
  s.push(lavSolide("Plan chêne " + p.L + " × " + p.P, [[x0, y0], [x1, y0], [x1, LAV.mur], [x0, LAV.mur]], zp - p.ep, zp, "#c9a77c"));
  for (const xc of [x0 + 6, x1 - 6]) {
    s.push(lavSolide("Console (bras)", [[xc - 1.5, y0 + 4], [xc + 1.5, y0 + 4], [xc + 1.5, LAV.mur], [xc - 1.5, LAV.mur]], zp - p.ep - 2, zp - p.ep, "#2b2b2b"));
    s.push(lavSolide("Console (patte)", [[xc - 1.5, LAV.mur - 1], [xc + 1.5, LAV.mur - 1], [xc + 1.5, LAV.mur], [xc - 1.5, LAV.mur]], zp - p.ep - 22, zp - p.ep, "#2b2b2b"));
  }
  const cy = LAV.mur - 1.5 - m.P / 2, ra = m.L / 2, rb = m.P / 2, e = 1.6;
  s.push(lavSolide(m.court + " (vasque)", ellipse(cx, cy, ra, rb), zp, LAV.haut, BLANC, { trous: [ellipse(cx, cy, ra - e, rb - e)] }));
  s.push(lavSolide(m.court + " (cuve)", ellipse(cx, cy, ra - e, rb - e), LAV.haut - m.prof, LAV.haut, "#f6f6f2", { cat: "cuve", cuve: { cx, cy, ra: ra - e, rb: rb - e } }));
  s.push(...lavBonde(cx, cy, LAV.haut - m.prof));
  // sous le miroir (bas à 98 cm) : bec à 91, manette au-dessus
  s.push(lavCylindre("Robinet mural (rosace)", [cx, LAV.mur - 0.75, LAV.haut + 7], [0, -1, 0], 3, 1.5, INOX));
  s.push(lavCylindre("Robinet mural (bec)", [cx, LAV.mur - 9.5, LAV.haut + 6], [0, -1, 0], 1.2, 18, INOX));
  s.push(lavCylindre("Robinet mural (manette)", [cx, LAV.mur - 3, LAV.haut + 9.5], [0, -0.6, 0.8], 0.7, 5, INOX));
  s.push(...lavSiphon(cx, cy, zp - p.ep, true));
  return s;
}

// Mitigeur standard neuf, lignes droites (type Grohe Start / Starloop), noir mat
function lavMitigeurModerne(cx, y, z) {
  const N = "#2b2d30";
  return [
    lavCylindre("Mitigeur neuf (corps)", [cx, y, z + 7.5], [0, 0, 1], 2.4, 15, N),
    lavCylindre("Mitigeur neuf (bec)", [cx, y - 5.5, z + 13.6], [0, -1, 0], 1.1, 11, N),
    lavCylindre("Mitigeur neuf (levier)", [cx, y + 2.5, z + 15.6], [0, 1, 0.35], 0.6, 6, N),
  ];
}
// ------------------------------------------------------------------- vasques dans le plan actuel
// Le plan ne change pas : 98 × 55, plaque de 56 à 79,5. Seule la vasque change, avec sa robinetterie.
// « Recul » = distance du bord avant du plan au bord avant de la vasque (négatif : la vasque dépasse du plan).
const PLAN = { x0: LAV.xg, x1: LAV.xd, y0: 229, y1: 284, z0: 56, z1: 79.5, couleur: "#f4f2ec" };
const BONDE_ACTUELLE = [LAV.xBonde, 256.5];
function lavPlan(trous, encoche) {
  let poly = [[PLAN.x0, PLAN.y0], [PLAN.x1, PLAN.y0], [PLAN.x1, PLAN.y1], [PLAN.x0, PLAN.y1]];
  if (encoche) { const [a, b, fond] = encoche; poly = [[PLAN.x0, PLAN.y0], [a, PLAN.y0], [a, fond], [b, fond], [b, PLAN.y0], [PLAN.x1, PLAN.y0], [PLAN.x1, PLAN.y1], [PLAN.x0, PLAN.y1]]; }
  return lavSolide(`Plan du lavabo (98 × 55, ${fr(PLAN.z1 - PLAN.z0)} cm d'épaisseur, dessus à ${fr(PLAN.z1)})`, poly, PLAN.z0, PLAN.z1, PLAN.couleur, { trous: trous || [] });
}
const contour = (m, cx, cy, L, P, r) => m.forme === "rect" ? rectArr(cx - L / 2, cy - P / 2, cx + L / 2, cy + P / 2, r) : ellipse(cx, cy, L / 2, P / 2, 56);
// Mitigeur rehaussé, posé sur le plan derrière une vasque à poser
function lavMitigeurHaut(cx, y, zBec, tipY) {
  const Ls = Math.max(6, y - tipY);
  return [
    lavCylindre("Mitigeur rehaussé (corps)", [cx, y, (PLAN.z1 + zBec + 2) / 2], [0, 0, 1], 2, zBec + 2 - PLAN.z1, INOX),
    lavCylindre("Mitigeur rehaussé (bec)", [cx, y - Ls / 2, zBec], [0, -1, 0], 1.1, Ls, INOX),
    lavCylindre("Mitigeur rehaussé (levier)", [cx, y + 1.5, zBec + 4], [0, 0.6, 0.8], 0.7, 7, INOX),
  ];
}
// Cuve creuse : demi-ellipsoïde pour les ovales et les rondes, parois + fond pour les rectangulaires
function lavCuve(m, cx, cy, zFond, zHaut, nom) {
  if (m.forme !== "rect") return [lavSolide(nom + " (cuve)", ellipse(cx, cy, m.iL / 2, m.iP / 2), zFond, zHaut, "#f6f6f2", { cat: "cuve", cuve: { cx, cy, ra: m.iL / 2, rb: m.iP / 2 } })];
  const int = contour(m, cx, cy, m.iL, m.iP, m.ri || 3), ext = contour(m, cx, cy, m.iL + 2.4, m.iP + 2.4, (m.ri || 3) + 1.2);
  return [lavSolide(nom + " (cuve)", ext, zFond, zHaut, BLANC, { trous: [int] }), lavSolide(nom + " (fond de cuve)", ext, zFond - 1.2, zFond, BLANC)];
}
function lavDansPlan(m, cx, recul) {
  const s = [], nom = m.court, yF = PLAN.y0 + recul;
  let zHaut, zFond, icy, tap;
  if (m.type === "dessus") {             // à encastrer par le dessus : rebord posé sur le plan
    const cy = yF + m.P / 2; icy = cy; zHaut = PLAN.z1 + 1; zFond = PLAN.z1 - m.prof;
    s.push(lavPlan([contour(m, cx, cy, m.iL, m.iP, m.ri)]));
    s.push(lavSolide(nom + " (rebord)", contour(m, cx, cy, m.L, m.P, m.r), PLAN.z1, zHaut, BLANC, { trous: [contour(m, cx, cy, m.iL, m.iP, m.ri)] }));
    s.push(...lavCuve(m, cx, cy, zFond, PLAN.z1, nom));
    tap = { y: yF + m.P - 2.6, z: PLAN.z1 };   // sur le rebord, comme le robinet relevé (2,6 cm avant le bord arrière)
  } else if (m.type === "sous") {        // sous le plan : on ne voit que la découpe du plan
    icy = yF + m.iP / 2; zHaut = PLAN.z1; zFond = PLAN.z1 - m.prof;
    s.push(lavPlan([contour(m, cx, icy, m.iL, m.iP, m.ri)]));
    s.push(...lavCuve(m, cx, icy, zFond, PLAN.z1, nom));
    tap = { y: Math.min(yF + m.iP + 4.5, PLAN.y1 - 3), z: PLAN.z1 };
  } else if (m.type === "poser") {       // à poser sur le plan, mitigeur rehaussé derrière
    const cy = yF + m.P / 2; icy = cy; zHaut = PLAN.z1 + m.h; zFond = zHaut - m.prof;
    s.push(lavPlan());
    if (m.forme === "rect") s.push(lavSolide(nom + " (corps)", contour(m, cx, cy, m.L, m.P, m.r), PLAN.z1, zFond, BLANC));
    s.push(lavSolide(nom + " (vasque)", contour(m, cx, cy, m.L, m.P, m.r), m.forme === "rect" ? zFond : PLAN.z1, zHaut, BLANC, { trous: [contour(m, cx, cy, m.iL, m.iP, m.ri)] }));
    if (m.forme !== "rect") s.push(...lavCuve(m, cx, cy, zFond, zHaut, nom));
    const yT = Math.min(yF + m.P + 3.5, PLAN.y1 - 3), dos = cy + m.iP / 2;
    s.push(...lavMitigeurHaut(cx, yT, zHaut + 7, dos - Math.min(9, m.iP * 0.3)));
  } else if (m.type === "semi") {        // semi-encastrée : l'arrière dans une encoche du plan, l'avant dépasse
    zHaut = PLAN.z1 + 2; zFond = zHaut - m.prof;
    const y1 = yF + m.P, iy0 = yF + m.iAvant; icy = iy0 + m.iP / 2;
    s.push(lavPlan(null, [cx - m.L / 2 + 2, cx + m.L / 2 - 2, y1 - 2]));
    const ext = rectArr(cx - m.L / 2, yF, cx + m.L / 2, y1, m.r), int = rectArr(cx - m.iL / 2, iy0, cx + m.iL / 2, iy0 + m.iP, m.ri);
    s.push(lavSolide(nom + " (corps)", ext, zHaut - m.h, zFond, BLANC));
    s.push(lavSolide(nom + " (cuve)", ext, zFond, zHaut, BLANC, { trous: [int] }));
    tap = { y: (iy0 + m.iP + y1) / 2, z: zHaut };
  }
  if (tap) s.push(...(lavEtat.robinet === "moderne" ? lavMitigeurModerne : lavMitigeur)(cx, tap.y, tap.z));
  s.push(...lavBonde(cx, icy, zFond));
  const zSous = m.type === "poser" ? PLAN.z0 : m.type === "semi" ? Math.min(PLAN.z0, zHaut - m.h) : Math.min(PLAN.z0, zFond - (m.forme === "rect" ? 1.2 : 0));
  const d = lavDessousModele();
  if (d.siphon === "actuel") s.push(...lavSiphonActuel(cx, icy));
  else if (d.siphonPlat) s.push(...lavSiphonPlat(cx, icy, zSous));
  else s.push(...lavSiphon(cx, icy, Math.min(zSous, PLAN.z0 + 2), d.type === "ouvert"));
  lavDernier = { zSous, cx, cy: icy, type: m.type };
  return s;
}

// ------------------------------------------------------------------- plan et dessous
// Siphon extra-plat déporté (type Valentin TBXP : 4 cm sous la vasque) : il file vers le mur, la descente reste dans un vide technique au fond.
let lavDernier = { zSous: PLAN.z0, cx: LAV.xBonde, cy: 256.5, type: "dessus" };
const PVC = "#8f9499", CHENE = "#c8a77e", CAISSON = "#e7e1d6", Y_FACADE = 230.5, VIDE_TECH = 5;
function lavSiphonPlat(cx, cy, zS) {
  const yMur = LAV.mur - 2.5;
  return [
    lavCylindre("Siphon extra-plat (sortie de bonde)", [cx, cy, zS - 2], [0, 0, 1], 1.6, 4, PVC),
    lavCylindre("Siphon extra-plat (déporté vers le mur)", [cx, (cy + yMur) / 2, zS - 3], [0, 1, 0], 1.6, yMur - cy, PVC),
    lavCylindre("Évacuation (descente au fond)", [cx, yMur, (40 + zS - 3) / 2], [0, 0, 1], 1.6, zS - 3 - 40, PVC),
  ];
}
const lavD = (nom, poly, z0, z1, couleur, plus) => lavSolide(nom, poly, z0, z1, couleur, Object.assign({ dessous: true }, plus || {}));
const rectXY = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
function lavPoignee(xc, y, z) { return lavD("Poignée", rectXY(xc - 12, y - 1.2, xc + 12, y), z - 1, z, INOX); }
// Façades de tiroirs entre zBas et zHaut, bandeau au-dessus jusqu'au plan pour cacher le siphon
// Un tiroir = façade + caisson (fond et côtés). encoche = découpe en U autour du siphon, ouverte vers le fond.
function lavTiroir(nom, a, b, prof, encoche, hautFacade) {   // hautFacade : la façade monte plus haut que le caisson (cache le siphon)
  const ouvert = !!lavEtat.ouverts, dy = ouvert ? -Math.min(34, prof * 0.8) : 0, s = [];
  const x0 = PLAN.x0 + 0.2, x1 = PLAN.x1 - 0.2, xc = (PLAN.x0 + PLAN.x1) / 2, yF = Y_FACADE + dy, ep = 1.8;
  const bf = hautFacade || b;
  s.push(lavD(nom, rectXY(x0, yF, x1, yF + ep), a + 0.15, bf - 0.15, CHENE));
  s.push(lavPoignee(xc, yF, bf - 3));
  const bx0 = PLAN.x0 + 2.5, bx1 = PLAN.x1 - 2.5, by0 = yF + ep, by1 = by0 + prof, za = a + 1.5, zb = b - 3, e = 1.2, BOIS = "#efe9dd";
  let poly = rectXY(bx0, by0, bx1, by1), creux = 0;
  if (encoche) {
    const ex0 = encoche.x - encoche.w / 2, ex1 = encoche.x + encoche.w / 2, ey = Math.max(by0 + 6, encoche.y + dy);
    poly = [[bx0, by0], [bx1, by0], [bx1, by1], [ex1, by1], [ex1, ey], [ex0, ey], [ex0, by1], [bx0, by1]];
    creux = encoche.w * (by1 - ey);
  }
  s.push(lavD(nom + " (fond)", poly, za, za + e, BOIS));
  for (let k = 0; k < poly.length; k++) {
    const p = poly[k], q = poly[(k + 1) % poly.length], L = Math.hypot(q[0] - p[0], q[1] - p[1]); if (L < 0.5) continue;
    const n = [-(q[1] - p[1]) / L * e, (q[0] - p[0]) / L * e];
    s.push(lavD(nom + " (côté)", [p, q, [q[0] + n[0], q[1] + n[1]], [p[0] + n[0], p[1] + n[1]]], za, zb, BOIS));
  }
  const litres = ((bx1 - bx0 - 2 * e) * (prof - 2 * e) - creux) * (zb - za - e) / 1000;
  return { s, litres };
}
function lavMeubleTiroirs(liste, hautFacade, plinthe, encoche) {
  let s = [], litres = 0;
  const haut = hautFacade && hautFacade - liste[liste.length - 1][1] > 0.5 ? hautFacade : null;
  liste.forEach(([a, b, prof, avecEncoche], k) => {
    const t = lavTiroir(`Tiroir ${liste.length - k}`, a, b, prof, avecEncoche ? encoche : null, k === liste.length - 1 ? haut : null);
    s = s.concat(t.s); litres += t.litres;
  });
  if (plinthe) s.push(lavD("Plinthe (amovible)", rectXY(PLAN.x0, Y_FACADE + 4, PLAN.x1, Y_FACADE + 5.6), 0, plinthe - 0.3, "#8f8a82"));
  const h = liste.map(([a, b], k) => Math.round((k === liste.length - 1 && haut ? haut : b) - a));
  const enU = liste.some(t => t[3]);
  return { s, litres, detail: `${liste.length} tiroirs (façades de ${h.join(", ")} cm)${enU ? ", celui du haut découpé en U autour du siphon" : ""}${haut ? ", façade du haut jusqu'au plan" : ""}` };
}
// Petits tiroirs de part et d'autre d'une cuve qui descend sous le plan
function lavTiroirsCote(a, b, xBol0, xBol1) {
  const s = []; let litres = 0, n = 0;
  for (const [xa, xb] of [[PLAN.x0 + 0.2, xBol0 - 1], [xBol1 + 1, PLAN.x1 - 0.2]]) {
    if (xb - xa < 10 || b - a < 8) continue; n++;
    const xc = (xa + xb) / 2, yF = Y_FACADE + (lavEtat.ouverts ? -30 : 0), w = Math.min(6, (xb - xa) / 3);
    s.push(lavD("Petit tiroir de côté", rectXY(xa, yF, xb, yF + 1.8), a + 0.15, b - 0.15, CHENE));
    s.push(lavD("Poignée", rectXY(xc - w, yF - 1.2, xc + w, yF), b - 4, b - 3, INOX));
    const bx0 = xa + 1.3, bx1 = xb - 1.3, by0 = yF + 1.8, za = a + 1.5, zb = b - 2.5;
    s.push(lavD("Petit tiroir de côté (caisson)", rectXY(bx0, by0, bx1, by0 + 44), za, zb, "#efe9dd"));
    litres += (bx1 - bx0 - 2.4) * 42 * Math.max(0, zb - za - 1.2) / 1000;
  }
  // devant la cuve : une façade fixe, alignée sur les petits tiroirs
  s.push(lavD("Façade fixe (devant la cuve)", rectXY(Math.max(PLAN.x0 + 0.2, xBol0 - 0.85), Y_FACADE, Math.min(PLAN.x1 - 0.2, xBol1 + 0.85), Y_FACADE + 1.8), a + 0.15, b - 0.15, CHENE));
  return { s, litres, n };
}
function lavTiroirs(n, zBas, zHaut, plinthe) {
  const h = (zHaut - zBas) / n, prof = LAV.mur - VIDE_TECH - Y_FACADE - 1.8 - 1, liste = [];
  for (let k = 0; k < n; k++) liste.push([zBas + k * h, zBas + (k + 1) * h, prof, false]);
  const r = lavMeubleTiroirs(liste, [zHaut, PLAN.z0], plinthe ? zBas : 0, null);
  r.detail += `, ${fr(Math.round(prof))} cm de profondeur`; return r;
}
// Siphon actuel : 20 cm de haut (relevé), de 44,3 à 64,3. Diamètre de la bouteille et hauteur de sortie estimés.
function lavSiphonActuel(cx, cy) {
  const G = "#8f9499";
  return [
    lavCylindre("Siphon actuel (tube)", [cx, cy, 60.15], [0, 0, 1], 1.6, 8.3, G),
    lavCylindre("Siphon actuel (bouteille, Ø 8 estimé)", [cx, cy, 50.15], [0, 0, 1], 4, 11.7, G),
    lavCylindre("Siphon actuel (sortie au mur, hauteur estimée)", [cx, (cy + LAV.mur) / 2, 52], [0, 1, 0], 1.6, LAV.mur - cy, G),
  ];
}
function lavDessous(d, m) {
  const zS = lavDernier.zSous;
  const mode = modeHaut();
  if (d.type === "tiroirs") {
    const prof = LAV.mur - VIDE_TECH - Y_FACADE - 1.8 - 1, pend = m.type !== "poser", plinthe = d.bas >= 8 ? d.bas : 0;
    const pile = (n, bas, top) => { const h = (top - bas) / n, l = []; for (let k = 0; k < n; k++) l.push([bas + k * h, bas + (k + 1) * h, prof, false]); return l; };
    if (mode === "tiroir" && !pend) {   // vasque à poser : le tiroir du haut monte jusqu'au plan, découpé en U autour du siphon extra-plat
      const zA = PLAN.z0 - 13.5;
      const r = lavMeubleTiroirs(pile(d.n - 1, d.bas, zA).concat([[zA, PLAN.z0, prof, true]]), null, plinthe, { x: lavDernier.cx, y: lavDernier.cy - 6, w: 12 });
      r.siphon = "Siphon extra-plat juste sous le plan : le tiroir du haut est découpé en U autour, puis le tuyau descend au fond, derrière les tiroirs.";
      return r;
    }
    const top = zS - 7, r = lavMeubleTiroirs(pile(d.n, d.bas, top), mode === "facade" ? PLAN.z0 : null, plinthe, null);
    if (mode === "epais") r.planBas = top;
    r.siphon = mode === "epais" ? "Siphon gain de place : il passe juste sous le plan, derrière le chant, puis descend au fond derrière les tiroirs. Pour y accéder, on retire le tiroir du haut."
      : "Le siphon extra-plat passe derrière la façade du haut, puis descend au fond, derrière les tiroirs : les tiroirs sont entiers, sans découpe.";
    if (mode === "tiroir") {   // la cuve descend sous le plan : il ne reste de la place que sur les côtés
      const t = lavTiroirsCote(top, PLAN.z0, lavDernier.cx - m.L / 2, lavDernier.cx + m.L / 2);
      r.s = r.s.concat(t.s); r.litres += t.litres; if (t.n) r.detail += `, + ${t.n} petits tiroirs de côté (la cuve occupe le milieu)`;
    }
    return r;
  }
  if (d.type === "siphon-actuel") {
    const enc = { x: lavDernier.cx, y: lavDernier.cy - 7, w: 14 }, txt = "Siphon actuel : il descend sous la cuve jusqu'à 44 cm du sol, le tiroir du haut est découpé en U autour. Pour y accéder, on retire le tiroir du haut.";
    if (!d.bandeau) return Object.assign(lavMeubleTiroirs(d.tiroirs, null, d.plinthe, enc), { siphon: txt });
    const top = d.tiroirs[d.tiroirs.length - 1][1], r = lavMeubleTiroirs(d.tiroirs, mode === "facade" ? PLAN.z0 : null, d.plinthe, enc); r.siphon = txt;
    if (mode === "epais") r.planBas = d.bandeau[0];
    if (mode === "tiroir") {
      const t = lavTiroirsCote(top + 0.3, PLAN.z0, lavDernier.cx - 28, lavDernier.cx + 28);
      r.s = r.s.concat(t.s); r.litres += t.litres; if (t.n) r.detail += `, + ${t.n} petits tiroirs de côté (la cuve occupe le milieu)`;
    }
    return r;
  }
  if (d.type === "tiroir-plaque") {
    if (m.type !== "poser") return { s: [], litres: 0, alerte: "Avec cette vasque, la cuve plonge dans l'épaisseur : le tiroir ne passe pas. Choisis une vasque à poser." };
    const zH = PLAN.z1 - 3 - 5, zB = PLAN.z0 + 1.5, xc = (PLAN.x0 + PLAN.x1) / 2;
    return { s: [lavD("Tiroir dans l'épaisseur", rectXY(PLAN.x0 + 1.5, PLAN.y0 - 0.8, PLAN.x1 - 1.5, PLAN.y0), zB, zH, CHENE), lavPoignee(xc, PLAN.y0 - 0.8, zH - 3)],
      litres: (PLAN.x1 - PLAN.x0 - 6) * 40 * (zH - zB - 4) / 1000, detail: `1 tiroir de ${fr(Math.round(zH - zB - 4))} cm de haut utile, dessous toujours vide` };
  }
  const s = [];
  if (d.type === "ouvert") {
    const xg1 = PLAN.x0 + 54;
    s.push(lavD("Tablette", rectXY(PLAN.x0, 239, xg1, LAV.mur), 36, 38, CHENE));
    s.push(lavD("Panier à linge (40 × 36 × 60)", rectXY(PLAN.x1 - 42, 242, PLAN.x1 - 2, 278), 0, 60, "#b89a6a"));
    for (const [x, z0, z1] of [[PLAN.x0 + 2, 38, 58], [PLAN.x0 + 28, 38, 58], [PLAN.x0 + 2, 0, 28], [PLAN.x0 + 28, 0, 28]])
      s.push(lavD("Boîte de rangement", rectXY(x, 246, x + 24, 279), z0, z1, "#d9d2c4"));
    return { s, litres: 86 + 54 * 45 * zS / 1000, detail: "panier à linge de 86 L + une niche de 54 cm avec tablette et boîtes" };
  }
  if (d.type === "lavelinge") {
    const x1 = PLAN.x1 - 0.5, x0 = x1 - 51, xm = (x0 + x1) / 2;
    s.push(lavD("Lave-linge compact 51 × 46 × 70", rectXY(x0, 235.5, x1, 281.5), 1, 71, "#f2f3f4"));
    s.push(lavD("Lave-linge (bandeau de commande)", rectXY(x0 + 1, 235, x1 - 1, 235.5), 62, 69, "#d4d8dc"));
    s.push(lavCylindre("Lave-linge (hublot)", [xm, 235.1, 36], [0, -1, 0], 15, 0.8, "#b9c0c6"));
    s.push(lavCylindre("Lave-linge (vitre)", [xm, 234.6, 36], [0, -1, 0], 11, 0.6, "#6f7a84"));
    s.push(lavD("Tablette", rectXY(PLAN.x0, 239, x0 - 1, LAV.mur), 36, 38, CHENE));
    const litres = (x0 - 1 - PLAN.x0) * 45 * Math.min(zS, PLAN.z0) / 1000;
    const alerte = lavDernier.cx + 4 > x0 ? "La vasque est au-dessus de la machine : mets-la côté douche." : null;
    return { s, litres, detail: `lave-linge 4 kg + niche de ${fr(Math.round(x0 - 1 - PLAN.x0))} cm à gauche`, alerte };
  }
  return { s: [], litres: 0, detail: "aucun rangement" };
}
const LAV_DESSOUS = [
  { cle: "actuel", nom: "Actuel : plaque de 23,5 cm, vide dessous", ep: 23.5, haut: 79.5, type: "vide" },
  { cle: "garder-tout", nom: "Siphon actuel gardé : plaque actuelle + 3 tiroirs", ep: 23.5, haut: 79.5, type: "siphon-actuel", siphon: "actuel",
    tiroirs: [[8, 30, 48], [30, 43.5, 48], [44, 55.8, 40, true]], plinthe: 8 },
  { cle: "garder-siphon", nom: "Siphon actuel gardé : plan de 4 cm + 3 tiroirs", ep: 4, haut: 79.5, type: "siphon-actuel", siphon: "actuel",
    tiroirs: [[8, 26, 48], [26, 43.5, 48], [44, 64, 40, true]], plinthe: 8, bandeau: [64.3, 75.5] },
  { cle: "plaque-tiroir", nom: "Plaque actuelle + un tiroir dans l'épaisseur", ep: 23.5, haut: 79.5, type: "tiroir-plaque", siphonPlat: true },
  { cle: "fin-suspendu", nom: "Siphon extra-plat : plan de 4 cm + 2 tiroirs suspendus", ep: 4, haut: 79.5, type: "tiroirs", n: 2, bas: 24, siphonPlat: true },
  { cle: "fin-sol", nom: "Siphon extra-plat : plan de 4 cm + 3 tiroirs jusqu'au sol", ep: 4, haut: 79.5, type: "tiroirs", n: 3, bas: 10, siphonPlat: true },
  { cle: "fin-bas", nom: "Siphon extra-plat : plan de 4 cm abaissé à 76 + 3 tiroirs", ep: 4, haut: 76, type: "tiroirs", n: 3, bas: 10, siphonPlat: true },
  { cle: "fin-ouvert", nom: "Plan de 4 cm + niche ouverte et panier à linge", ep: 4, haut: 79.5, type: "ouvert" },
  { cle: "fin-lavelinge", nom: "Plan de 4 cm + lave-linge compact (51 × 46 × 70)", ep: 4, haut: 79.5, type: "lavelinge", siphonPlat: true },
];
const LAV_HAUT = [
  { cle: "epais", nom: "Plan de 4 cm + chant rapporté devant (aspect épais)" },
  { cle: "tiroir", nom: "Plan de 6 cm + petit tiroir en haut" },
  { cle: "facade", nom: "Plan de 4 cm + façade haute" },
];
const modeHaut = () => (LAV_HAUT.find(h => h.cle === lavEtat.haut) || LAV_HAUT[0]).cle;
const hautPossible = d => d.type === "tiroirs" || (d.type === "siphon-actuel" && !!d.bandeau);
const lavDessousModele = () => LAV_DESSOUS.find(d => d.cle === lavEtat.dessous) || LAV_DESSOUS[0];
const ACTUEL_PARAM = { groupe: "plan", cle: "actuel", court: "Lavabo actuel (même cuve)", type: "dessus", forme: "ovale", L: 56, P: 44.4, iL: 49, iP: 37.4, prof: 15.2, recul: 5.3 };

const LAV_MODELES = [
  { groupe: "plan", cle: "actuel", nom: "Actuel : ovale à encastrer 56 × 44,4", court: "Lavabo actuel", L: 56, P: 44.4, iL: 49, iP: 37.4, prof: 15.2, actuel: true,
    note: "Tel que relevé : plaque de 56 à 79,5 cm sans meuble dessous, cuve de 15,2 cm, 98 cm entre le muret et le mur droit (plan relevé à 99)." },
  { groupe: "plan", cle: "variform50", nom: "Geberit VariForm ovale à encastrer 50 × 40", court: "VariForm 50 × 40", type: "dessus", forme: "ovale", L: 50, P: 40, iL: 44, iP: 34, prof: 15, recul: 5,
    note: "Même famille que l'actuel, 6 cm plus étroite et 4 cm moins profonde. Largeur du rebord estimée.",
    url: "https://www.ahlsell.se/en/products/heating-and-sanitation/bath-shower-toilet-and-furnishings/sanitaryware/washbasins/wash-basin/7523110---geberit-variform-tvattstall-inbyggn.ovalt-b50.t40.-vit" },
  { groupe: "plan", cle: "carillon", nom: "Jacob Delafon Carillon ronde à encastrer Ø 44", court: "Carillon ronde", type: "dessus", forme: "ronde", L: 44.2, P: 44.2, iL: 38, iP: 38, prof: 14, recul: 5,
    note: "Ronde, à encastrer par le dessus, 44,2 × 44,2 cm. Cuve estimée.",
    url: "https://www.castorama.fr/mkp/vasque-encastrer-par-dessus-jacob-delafon-carillon-ronde/3440894066701_CAFR.prd" },
  { groupe: "plan", cle: "variform42", nom: "Geberit VariForm ovale sous plan 42 × 33", court: "VariForm sous plan", type: "sous", forme: "ovale", L: 42, P: 33, iL: 40, iP: 31, prof: 15, recul: 4,
    note: "Collée sous le plan : pas de rebord, on ne voit que la découpe. Découpe estimée à 40 × 31.",
    url: "https://catalog.geberit.co.uk/en-GB/product/PRO_1833276" },
  { groupe: "plan", cle: "carla", nom: "Vasque semi-encastrée Carla 48 × 37", court: "Carla semi-encastrée", type: "semi", forme: "rect", L: 48, P: 37, iL: 40, iP: 25, iAvant: 4, prof: 13, h: 17, r: 2, ri: 4, recul: -12, reculMin: -18, reculMax: -6,
    note: "L'avant dépasse du plan : le robinet et la cuve se rapprochent du bord, sans toucher au plan. Cuve et dépassement estimés.",
    url: "https://www.castorama.fr/vasque-semi-encastree-rectangulaire-en-ceramique-blanc-l-48-x-p-37-cm-carla/3760232702970_CAFR.prd" },
  { groupe: "plan", cle: "pebble", nom: "Vasque à poser Pebble ovale 48 × 35,5", court: "Pebble à poser", type: "poser", forme: "ovale", L: 48, P: 35.5, iL: 45, iP: 32.5, h: 13, prof: 11, recul: 3,
    note: "Posée sur le plan : le bord monte à 92,5 cm. Mitigeur rehaussé sur le plan (la vasque n'a pas de trou).",
    url: "https://www.castorama.fr/vasque-a-poser-ovale-en-ceramique-blanc-brillant-l-48-x-h-13-cm-homesight-pebble/3701606504752_CAFR.prd" },
  { groupe: "plan", cle: "samal", nom: "Vasque à poser GoodHome Samal ronde Ø 40", court: "Samal à poser", type: "poser", forme: "ronde", L: 40, P: 40, iL: 37, iP: 37, h: 14.5, prof: 12.5, recul: 3,
    note: "Ronde de 40 cm, 14,5 cm de haut : le bord monte à 94 cm. Mitigeur rehaussé ou mural.",
    url: "https://www.castorama.fr/vasque-a-poser-ronde-en-ceramique-blanc-mat-40-x-h-14-5-cm-goodhome-samal/5059340392004_CAFR.prd" },
  { groupe: "plan", cle: "mae", nom: "Limite basse : vasque à poser ronde Ø 28", court: "Petite vasque Ø 28", type: "poser", forme: "ronde", L: 28, P: 28, iL: 26, iP: 26, h: 10, prof: 8, recul: 3,
    note: "Taille de lave-mains (type Ondee Maé, Ø 28 × 10 cm), pour voir où est la limite. Juste pour les mains, pas pour le visage." },
  // meubles compacts de la comparaison précédente : ils remplacent tout le plan
  { groupe: "meuble", cle: "ivosjon", nom: "IKEA IVÖSJÖN / SKATSJÖN : 50 × 35", court: "IVÖSJÖN / SKATSJÖN", L: 50, P: 35, encastre: true, ep: 2, prof: 13, li: 40, pi: 23.5, avant: 5, r: 2, ri: 4,
    meuble: { L: 50, P: 33, H: 57, couleur: "#64725a", facade: "#6f7d63", facades: "portes" },
    note: "Meuble 50 × 33 × 57 cm à portes coulissantes, lavabo 50 × 35. Cuve et épaisseur du lavabo estimées.",
    url: "https://www.ikea.com/ch/fr/p/ivoesjoen-skatsjoen-meuble-portes-couli-lavabo-mitigeur-vert-s79579899" },
  { groupe: "meuble", cle: "imandra", nom: "GoodHome Imandra + plan Nira : 60 × 36", court: "Imandra + Nira", L: 60.4, P: 36.3, encastre: true, ep: 2, prof: 14, li: 48, pi: 26, avant: 4, r: 1.5, ri: 4,
    meuble: { L: 60, P: 36, H: 60, couleur: "#bf9d73", facade: "#c8a77e", facades: "tiroirs" },
    note: "Meuble suspendu 60 × 36 × 60 cm à 2 tiroirs, plan vasque céramique 60,4 × 36,3. Cuve estimée.",
    url: "https://www.castorama.fr/plan-vasque-faible-profondeur-blanc-goodhome-nira-60-cm/5059340391878_CAFR.prd" },
  { groupe: "meuble", cle: "veroair", nom: "Duravit Vero Air Compact : 60 × 40 suspendu", court: "Vero Air Compact", L: 60, P: 40, h: 14, prof: 11, li: 50, pi: 28, avant: 3, r: 1, ri: 2.5,
    note: "Lavabo seul, fixé au mur, siphon apparent. Épaisseur et cuve estimées d'après les photos Duravit.",
    url: "https://www.duravit.com/en-in/p/Vero-Air-Washbasin-Compact-2368600027/" },
  { groupe: "meuble", cle: "pros", nom: "Laufen Pro S Compact : 48 × 28 suspendu", court: "Pro S Compact", L: 48, P: 28, h: 15, prof: 11, li: 40, pi: 18, avant: 3, r: 1.5, ri: 3,
    note: "Le plus mince : lavabo seul de 28 cm de profondeur. Épaisseur et cuve estimées.",
    url: "https://www.galaxus.ch/en/s4/product/laufen-hand-rinse-basin-pro-s-compact-48-x-28-cm-white-h8159540001041-280-mm-480-mm-sinks-21523402" },
];
const LAV_POS = ["axe", "gauche", "droite"];
// Les deux options retenues, affichables d'un clic
const LAV_OPTIONS = {
  A: { cle: "samal", dessous: "fin-sol", haut: "epais", pos: "axe", robinet: "actuel" },
  B: { cle: "actuel", dessous: "garder-siphon", haut: "epais", pos: "axe", robinet: "moderne" },
};
const LAV_BUDGET = { A: "≈ 185–255 € en récup, ≈ 950 € tout neuf", B: "≈ 50–190 € (récup + mitigeur standard neuf)" };
const LAV_CONFIG = LAV_OPTIONS.A;
const lavEtat = Object.assign({ recul: {}, ouverts: false, voirSiphon: false }, LAV_OPTIONS.A);
try { Object.assign(lavEtat, JSON.parse(localStorage.getItem("lavabo-config-v3") || "{}")); } catch (e) {}
const optionActive = () => Object.keys(LAV_OPTIONS).find(k => Object.keys(LAV_OPTIONS[k]).every(c => lavEtat[c] === LAV_OPTIONS[k][c])) || null;
const lavModele = () => LAV_MODELES.find(m => m.cle === lavEtat.cle) || LAV_MODELES[0];
if (!LAV_POS.includes(lavEtat.pos)) lavEtat.pos = "axe";
if (!lavEtat.recul || typeof lavEtat.recul !== "object") lavEtat.recul = {};
const reculMin = m => m.reculMin != null ? m.reculMin : 0;
const reculMax = m => m.reculMax != null ? m.reculMax : Math.floor(PLAN.y1 - PLAN.y0 - (m.type === "sous" ? m.iP : m.P) - 7);
const reculDe = m => Math.min(reculMax(m), Math.max(reculMin(m), lavEtat.recul[m.cle] != null ? lavEtat.recul[m.cle] : m.recul));

const gLavCotes = new THREE.Group(); scene.add(gLavCotes);
const lavEtiq = [etiquette(0.3), etiquette(0.3), etiquette(0.34)];
const matLavCote = new THREE.LineBasicMaterial({ color: 0x2f6f55, depthTest: false });
const matLavJet = new THREE.LineBasicMaterial({ color: 0xa8402c, depthTest: false });

function lavEncombrement(m) {
  if (m.groupe === "plan") return { L: m.L, P: m.P };
  return m.plan ? { L: Math.max(m.L, m.plan.L), P: Math.max(m.P, m.plan.P) } : m.meuble ? { L: Math.max(m.L, m.meuble.L), P: Math.max(m.P, m.meuble.P) } : { L: m.L, P: m.P };
}
function lavCentre(m) {
  if (m.groupe === "plan" && lavDessousModele().type === "lavelinge") return LAV.xg + 6 + (m.actuel ? 28 : m.L / 2);
  if (m.actuel) return 600.2132034355964;
  const L = lavEncombrement(m).L, marge = m.groupe === "plan" ? 6 : 0;
  if (lavEtat.pos === "gauche") return LAV.xg + marge + L / 2;
  if (lavEtat.pos === "droite") return LAV.xd - marge - L / 2;
  return Math.min(Math.max(LAV.xBonde, LAV.xg + marge + L / 2), LAV.xd - marge - L / 2);
}
let lavStats = null;
function lavConstruire(m, cx) {
  const d = lavDessousModele(); lavStats = null;
  const ep = hautPossible(d) && modeHaut() === "tiroir" && d.ep === 4 ? 6 : d.ep;
  if (m.groupe === "plan") { PLAN.z1 = d.haut; PLAN.z0 = d.haut - ep; }
  if (m.actuel && d.cle === "actuel") return LAV_ACTUEL;
  if (m.actuel && d.cle === "garder-tout") {
    lavDernier = { zSous: 56, cx: LAV.xBonde, cy: 256.5, type: "dessus" }; lavStats = lavDessous(d, ACTUEL_PARAM); lavStats.ep = 23.5;
    return LAV_ACTUEL.filter(o => !/^Siphon/.test(o.nom)).concat(lavSiphonActuel(LAV.xBonde, 256.5), lavStats.s);
  }
  if (m.groupe === "plan") {
    const mm = m.actuel ? ACTUEL_PARAM : m, s = lavDansPlan(mm, cx, m.actuel ? 5.3 : reculDe(m));
    lavStats = lavDessous(d, mm); lavStats.ep = ep;
    if (lavStats.planBas != null) {   // aspect épais : plan fin + chant rapporté devant ; dessous ouvert, comme un meuble de salle de bain classique
      const bas = lavStats.planBas; lavStats.aspect = PLAN.z1 - bas;
      s.find(o => /^Plan du lavabo/.test(o.nom)).nom = `Plan de ${fr(PLAN.z1 - PLAN.z0)} cm`;
      s.push(lavSolide(`Chant rapporté devant (aspect ${fr(Math.round(lavStats.aspect * 10) / 10)} cm, ouvert derrière)`, rectXY(PLAN.x0, PLAN.y0, PLAN.x1, PLAN.y0 + 2), bas, PLAN.z0, PLAN.couleur));
    }
    return s.concat(lavStats.s);
  }
  if (m.plan) return lavPlanVasque(m, cx);
  const v = lavVasque(m, cx);
  return m.meuble ? v.solides.concat(lavMeuble(m, cx, v)) : v.solides;
}
// Ce qu'on mesure sur la géométrie posée : bout du bec, bonde, bord avant, hauteur du bord
function lavMesures(m, solides) {
  const bec = solides.find(o => /\(bec\)/.test(o.nom) && o.forme), bonde = solides.find(o => /^Bonde/.test(o.nom));
  const f = bec.forme, n = Math.hypot(...f.axe), jetY = f.c[1] + f.axe[1] / n * f.l / 2, jetZ = f.c[2] + f.axe[2] / n * f.l / 2;
  const bc = bonde.poly.reduce((a, p) => [a[0] + p[0] / bonde.poly.length, a[1] + p[1] / bonde.poly.length], [0, 0]);
  const vasque = solides.filter(o => o.nom !== bec.nom && !o.dessous && !/^Plan du lavabo|Mitigeur|Robinet|Siphon|Évacuation|Console|Bonde/.test(o.nom) && o.cat !== "cuve");
  const devant = Math.min(...solides.filter(o => o.z1 > 60 && o.z0 < 100 && !o.dessous && !/Siphon|Évacuation/.test(o.nom)).flatMap(o => o.poly.map(p => p[1])));
  const zBord = vasque.length ? Math.max(...vasque.map(o => o.z1)) : PLAN.z1;   // sous plan : le bord, c'est le plan
  return { jet: jetY - devant, jetY, jetZ, devant, bonde: bc, zBord };
}
const JET_ACTUEL = lavMesures(LAV_MODELES[0], LAV_ACTUEL).jet;
function lavCotes(m, cx, M) {
  vider(gLavCotes);
  const E = lavEncombrement(m), x0 = cx - E.L / 2, x1 = cx + E.L / 2, z = M.zBord + 3;
  const y0 = m.groupe === "plan" ? (m.actuel ? 234.3 : PLAN.y0 + reculDe(m) + (m.type === "sous" ? -1 : 0)) : LAV.mur - E.P, y1 = y0 + E.P;
  const pts = [V(x0, y0 - 3, z), V(x1, y0 - 3, z), V(x1 + 3, y0, z), V(x1 + 3, y1, z),
    V(x0, y0 - 1.5, z), V(x0, y0 - 4.5, z), V(x1, y0 - 1.5, z), V(x1, y0 - 4.5, z), V(x1 + 1.5, y0, z), V(x1 + 4.5, y0, z), V(x1 + 1.5, y1, z), V(x1 + 4.5, y1, z)];
  const l = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), matLavCote); l.renderOrder = 9; gLavCotes.add(l);
  lavEtiq[0].ecrire(fr(E.L), "", "#2f6f55"); lavEtiq[0].position.copy(V(cx, y0 - 3, z + 4)); gLavCotes.add(lavEtiq[0]);
  lavEtiq[1].ecrire(fr(E.P), "", "#2f6f55"); lavEtiq[1].position.copy(V(x1 + 3, (y0 + y1) / 2, z + 4)); gLavCotes.add(lavEtiq[1]);
  // portée : du bord avant (là où bute le ventre) jusqu'au jet du robinet
  const xj = x0 - 4, zj = M.jetZ, jp = [V(xj, M.devant, zj), V(xj, M.jetY, zj), V(xj, M.devant, zj - 2), V(xj, M.devant, zj + 2), V(xj, M.jetY, zj - 2), V(xj, M.jetY, zj + 2), V(xj, M.jetY, zj), V(cx, M.jetY, zj)];
  const j = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(jp), matLavJet); j.renderOrder = 9; gLavCotes.add(j);
  lavEtiq[2].ecrire(fr(M.jet), "", "#a8402c"); lavEtiq[2].position.copy(V(xj - 4, (M.devant + M.jetY) / 2, zj + 5)); gLavCotes.add(lavEtiq[2]);
  gLavCotes.visible = $("lav-cotes").checked;
}
function lavInfo(m, cx, M) {
  const E = lavEncombrement(m), dj = M.jet - JET_ACTUEL, d = lavDessousModele();
  const depl = Math.hypot(M.bonde[0] - BONDE_ACTUELLE[0], M.bonde[1] - BONDE_ACTUELLE[1]);
  const opt = optionActive();
  const epR = lavStats && lavStats.ep ? Math.round(lavStats.ep * 10) / 10 : d.ep, mode = modeHaut(), hp = hautPossible(d);
  const asp = lavStats && lavStats.aspect ? Math.round(lavStats.aspect * 10) / 10 : null;
  const plan = asp ? `plan de ${fr(d.ep)} cm avec chant devant (aspect ${fr(asp)} cm)` : `plan de ${fr(epR)} cm`;
  const dessous = { vide: "vide dessous", "tiroir-plaque": "un tiroir dans l'épaisseur", ouvert: "niche ouverte et panier à linge", lavelinge: "lave-linge compact et niche",
    tiroirs: `${d.n} tiroirs ${d.bas >= 8 ? "jusqu'au sol" : "suspendus"}${mode === "tiroir" ? (m.type === "poser" ? ", celui du haut en U" : " + petits tiroirs de côté") : mode === "facade" ? ", façade du haut jusqu'au plan" : ""}`,
    "siphon-actuel": `siphon actuel gardé, 3 tiroirs dont celui du haut en U${hp && mode === "tiroir" ? " + petits tiroirs de côté" : ""}` }[d.type] || "";
  const robinet = m.type === "poser" ? "mitigeur rehaussé" : lavEtat.robinet === "moderne" ? "robinet neuf" : "robinet actuel";
  const desc = m.groupe === "plan" ? `${m.actuel ? "vasque actuelle" : m.nom.replace(/^Limite basse : /, "")} · ${robinet} · ${plan} · ${dessous}` : m.nom;
  $("lav-resume").innerHTML = (opt ? `<b>Option ${opt}</b> : ` : "<b>Essai libre</b> : ") + desc + (opt ? `<br><span class="sous">Budget : ${LAV_BUDGET[opt]}</span>` : "");
  ["A", "B"].forEach(k => $("lav-opt-" + k).setAttribute("aria-pressed", String(opt === k)));
  const L = [];
  if (lavStats && lavStats.alerte) L.push(`<span class="alerte">${lavStats.alerte}</span>`);
  if (m.groupe === "plan") {
    const epV = lavStats && lavStats.ep ? Math.round(lavStats.ep * 10) / 10 : d.ep;
    const aspV = lavStats && lavStats.aspect ? ` + chant devant, aspect <b>${fr(Math.round(lavStats.aspect * 10) / 10)} cm</b>` : "";
    L.push(`Plan de <b>${fr(lavStats && lavStats.aspect ? d.ep : epV)} cm</b>${aspV}, dessus à <b>${fr(d.haut)} cm</b> · rangement <b>${lavStats && lavStats.litres ? "≈ " + Math.round(lavStats.litres / 5) * 5 + " L" : "aucun"}</b>`);
    if (lavStats && lavStats.detail && lavStats.litres) L.push(`<span class="sous">${lavStats.detail}</span>`);
    if (lavStats && lavStats.siphon) L.push(`<span class="dessous">${lavStats.siphon}</span>`);
  } else L.push(`<b>${fr(E.L)} × ${fr(E.P)} cm</b> au sol, sans le plan actuel · passage devant <b>${fr(M.devant - LAV.yRadia)} cm</b>`);
  L.push(`<span class="jet">Jet du robinet à <b>${fr(M.jet)} cm</b> du bord avant${m.actuel ? "" : ` (${dj > 0 ? "+" : ""}${fr(dj)} cm par rapport à aujourd'hui)`}</span> · bord de la vasque à <b>${fr(M.zBord)} cm</b>`);
  $("lav-info").innerHTML = L.map(t => `<span>${t}</span>`).join("");
  const cuve = m.iL ? `${fr(m.iL)} × ${fr(m.iP)}` : `${fr(m.li)} × ${fr(m.pi)}`;
  $("lav-technique").innerHTML = [`Vasque ${fr(E.L)} × ${fr(E.P)} cm, cuve utile ${cuve}, ${fr(m.prof)} cm de creux`,
    `Bonde à ${fr(M.bonde[1] - M.devant)} cm du bord avant · évacuation ${depl < 0.5 ? "à l'endroit actuel" : `déplacée de ${fr(depl)} cm`}`, m.note]
    .map(t => `<span>${t}</span>`).join("") + (m.url ? `<a href="${m.url}" target="_blank" rel="noopener">Fiche produit</a>` : "");
}
function poserLavabo(reconstruire) {
  const m = lavModele(), cx = lavCentre(m), neufs = lavConstruire(m, cx), M = lavMesures(m, neufs);
  let ou = D.solides.findIndex(o => o.lavabo); if (ou < 0) ou = D.solides.length;
  for (let k = D.solides.length - 1; k >= 0; k--) if (D.solides[k].lavabo) D.solides.splice(k, 1);
  D.solides.splice(ou, 0, ...neufs);
  for (let k = OBST_BASE.length - 1; k >= 0; k--) if (OBST_BASE[k].lavabo) OBST_BASE.splice(k, 1);
  OBST_BASE.push(...neufs.filter(o => o.cat !== "cuve"));
  lavCotes(m, cx, M); lavInfo(m, cx, M);
  LAV_POS.forEach(p => { const b = $("lav-" + p); b.setAttribute("aria-pressed", String(p === lavEtat.pos)); b.disabled = !!m.actuel; });
  const r = $("lav-recul"), avecRecul = m.groupe === "plan" && !m.actuel;
  $("lav-recul-ligne").hidden = !avecRecul;
  $("lav-dessous").disabled = m.groupe !== "plan";
  $("lav-haut-ligne").hidden = !(m.groupe === "plan" && hautPossible(lavDessousModele()));
  if (avecRecul) { r.min = reculMin(m); r.max = reculMax(m); r.value = reculDe(m); $("lav-recul-val").textContent = (reculDe(m) < 0 ? "dépasse de " + fr(-reculDe(m)) : fr(reculDe(m))) + " cm"; }
  try { localStorage.setItem("lavabo-config-v3", JSON.stringify(lavEtat)); } catch (e) {}
  if (reconstruire) { construireFixe(); OBSTACLES = OBST_BASE.concat(boitesMobilier(), boitesAgencement(), boitesPortes()); dessinerMeubles(); }
}
const optLav = g => LAV_MODELES.filter(m => m.groupe === g).map(m => `<option value="${m.cle}">${m.nom}</option>`).join("");
$("lav-modele").innerHTML = `<optgroup label="Dans le plan actuel (98 × 55, même épaisseur)">${optLav("plan")}</optgroup><optgroup label="Meubles compacts (sans le plan actuel)">${optLav("meuble")}</optgroup>`;
$("lav-modele").value = lavModele().cle;
$("lav-ouverts").checked = !!lavEtat.ouverts;
$("lav-haut").innerHTML = LAV_HAUT.map(h => `<option value="${h.cle}">${h.nom}</option>`).join("");
$("lav-haut").value = modeHaut();
$("lav-haut").onchange = e => { lavEtat.haut = e.target.value; poserLavabo(true); };
$("lav-dessous").innerHTML = LAV_DESSOUS.map(d => `<option value="${d.cle}">${d.nom}</option>`).join("");
$("lav-dessous").value = lavDessousModele().cle;
$("lav-dessous").onchange = e => {
  lavEtat.dessous = e.target.value;
  if (lavDessousModele().siphon === "actuel" && lavEtat.cle !== "actuel") { lavEtat.cle = "actuel"; $("lav-modele").value = "actuel"; }   // garder le siphon = garder la cuve
  poserLavabo(true);
};
$("lav-modele").onchange = e => {
  lavEtat.cle = e.target.value;
  if (lavDessousModele().siphon === "actuel" && lavEtat.cle !== "actuel") { lavEtat.dessous = "fin-sol"; $("lav-dessous").value = "fin-sol"; }   // nouvelle vasque = nouvelle bonde et nouveau siphon
  poserLavabo(true);
};
$("lav-ouverts").onchange = e => { lavEtat.ouverts = e.target.checked; poserLavabo(true); };
function choisirOption(k) {
  Object.assign(lavEtat, LAV_OPTIONS[k]);
  $("lav-modele").value = lavEtat.cle; $("lav-dessous").value = lavEtat.dessous; $("lav-haut").value = lavEtat.haut; $("lav-robinet").value = lavEtat.robinet;
  poserLavabo(true);
}
$("lav-opt-A").onclick = () => choisirOption("A");
$("lav-opt-B").onclick = () => choisirOption("B");
$("lav-robinet").value = lavEtat.robinet || "actuel";
$("lav-robinet").onchange = e => { lavEtat.robinet = e.target.value; poserLavabo(true); };
LAV_POS.forEach(p => { $("lav-" + p).onclick = () => { lavEtat.pos = p; poserLavabo(true); }; });
$("lav-recul").oninput = e => { lavEtat.recul[lavModele().cle] = +e.target.value; poserLavabo(true); };
$("lav-cotes").onchange = e => { gLavCotes.visible = e.target.checked; };
poserLavabo(false);

