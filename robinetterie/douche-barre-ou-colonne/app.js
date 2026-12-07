{
/* ------------------------------------------------------------------
   Comparaison A (barre haute + grosse douchette) / B (colonne)
   Unités : cm. Repère du plan : x, y au sol, z en hauteur.
   ------------------------------------------------------------------ */
const P = window.PARAMS, S = window.SCENE, P0 = JSON.parse(JSON.stringify(P));
const WALL = 443, BACK = 283;           // face de la cloison kitchenette (habillage), face du mur du fond
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const fr = (x, d = 0) => Number(x).toLocaleString('fr-FR', {minimumFractionDigits: d, maximumFractionDigits: d});
const m2 = x => `${fr(x / 100, 2)} m`;
const rad = d => d * Math.PI / 180;

/* ---------- calcul : géométrie et métriques des deux options ---------- */
function compute() {
  const yc = BACK - P.positionMitigeur, xFar = WALL + P.largeurDouche, T = P.tailleUtilisateur;
  const xu = WALL + P.distanceUtilisateurMur, zHeadC = T * 0.935, zS = T * 0.82, xm = WALL + 6.5, Hm = P.hauteurMitigeur;
  const user = {x: xu, y: yc, T, zHeadC, zS, rHead: T * 0.065};
  const water = Q => { const f = (P.tempDouche - P.tempEauFroide) / (P.tempBallon - P.tempEauFroide); return 0.9 * P.volumeBallon / (f * Q); };
  const coneEval = (o, n, r0, al) => {
    /* points du corps : sont-ils dans le cône ? (corps immobile ; le dos est masqué si le jet vient du mur) */
    const inCone = (x, dy, z) => { const v = [x - o[0], z - o[1]], along = v[0] * n[0] + v[1] * n[1]; if (along <= 0) return false; const rx = Math.hypot(v[0] - along * n[0], v[1] - along * n[1]); return Math.hypot(rx, dy) <= r0 + along * Math.tan(al) + 4; };
    const pts = [['tête', 0, zHeadC, 0], ['épaules', T * 0.11, zS, 0], ['torse', 0, T * 0.68, -T * 0.07], ['dos', 0, T * 0.68, T * 0.07]];
    const shadowBack = n[0] > 0.3;
    const hits = pts.filter(([nm, dy, z, dx]) => !(nm === 'dos' && shadowBack) && (inCone(xu + dx, dy, z) || inCone(xu + dx, -dy, z))).map(p => p[0]);
    let atUser = null, shoulder = null;
    if (n[0] > 0.2) { const t = (xu - o[0]) / n[0]; if (t > 0) atUser = {z: o[1] + n[1] * t, d: 2 * (r0 + t * Math.tan(al))}; }
    if (n[1] < -0.05) { const t = (o[1] - zS) / -n[1]; if (t > 0) { const minor = 2 * (r0 + t * Math.tan(al)); shoulder = {x: o[0] + n[0] * t, minor, major: Math.min(minor / -n[1], 400)}; } }
    return {hits, atUser, shoulder};
  };

  /* --- A --- */
  const A = {yc, xm, Hm, barX: WALL + 4.5, barB: P.barreBas, barT: P.barreBas + P.longueurBarre, D: P.diametreDouchette};
  if (P.usageA === 'main') {
    A.Hc = [xu - 26, T * 0.8];
    const tg = [xu, T * 0.6], d = [tg[0] - A.Hc[0], tg[1] - A.Hc[1]], L = Math.hypot(...d);
    A.n = [d[0] / L, d[1] / L];
  } else {
    const th = rad(P.inclinaisonDouchette);
    A.n = [Math.cos(th), -Math.sin(th)];
    A.slider = [A.barX + 2.5, A.barT - 6];
  }
  A.h = [-A.n[1], A.n[0]];
  if (P.usageA !== 'main') A.Hc = [A.slider[0] + A.h[0] * (4 + 0.45 * A.D) + A.n[0] * 1.5, A.slider[1] + A.h[1] * (4 + 0.45 * A.D) + A.n[1] * 1.5];
  A.handTop = [A.Hc[0] - A.h[0] * 0.45 * A.D, A.Hc[1] - A.h[1] * 0.45 * A.D];
  A.handBot = [A.handTop[0] - A.h[0] * 18, A.handTop[1] - A.h[1] * 18];
  A.outlet = [xm, Hm - 5];
  A.flexNeed = Math.hypot(A.handBot[0] - A.outlet[0], A.handBot[1] - A.outlet[1]);
  A.flexOk = A.flexNeed <= P.longueurFlexibleA * 0.92;
  A.zLow = Math.max(4, (A.outlet[1] + A.handBot[1] - 0.9 * P.longueurFlexibleA) / 2);
  A.r0 = 0.38 * A.D; A.al = rad(P.angleJetA);
  A.top = P.usageA === 'main' ? A.barT + 2 : Math.max(A.barT + 2, A.Hc[1] + A.D / 2 * Math.abs(A.n[0]) + 1);
  A.saillie = (P.usageA === 'main' ? Math.max(xm + 5, A.barX + 8) : Math.max(xm + 5, A.Hc[0] + A.D / 2 * Math.abs(A.n[1]) + 2)) - WALL;
  A.zw = A.Hc[1];
  Object.assign(A, coneEval(A.Hc, A.n, A.r0, A.al));
  A.minutes = water(P.debitA);

  /* --- B --- */
  const B = {yc, xm, Hm, zT0: Hm + 4, zTT: Hm + P.longueurColonne, D: P.diametrePomme};
  B.Hc = [xm + P.longueurBras, B.zTT - 3.5];
  const ph = rad(P.inclinaisonPomme), sg = xu >= B.Hc[0] ? 1 : -1;
  B.n = [Math.sin(ph) * sg, -Math.cos(ph)];
  B.r0 = 0.45 * B.D; B.al = rad(P.angleJetB);
  B.top = B.zTT + 2;
  B.saillie = B.Hc[0] + B.D / 2 - WALL;
  B.zw = B.Hc[1];
  B.handset = [xm + 6, Hm + 42];
  Object.assign(B, coneEval(B.Hc, B.n, B.r0, B.al));
  B.minutes = water(P.debitB);
  B.couple = P.massePomme * 9.81 * P.longueurBras / 100;
  return {yc, xFar, user, A, B};
}

/* ---------- 3D ---------- */
if (!window.THREE) { document.querySelectorAll('.loading').forEach(e => e.textContent = "La 3D n'a pas pu se charger ici."); }
const T3 = window.THREE;
const V = (x, y, z = 0) => new T3.Vector3(x, z, -y);
let R = compute();
let mode = '3d', cut = true, showUser = true, showCone = true;

function makeView(host, which) {
  const renderer = new T3.WebGLRenderer({antialias: true, alpha: true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputEncoding = T3.sRGBEncoding; renderer.localClippingEnabled = true;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T3.PCFSoftShadowMap;
  host.querySelector('.loading')?.remove();
  host.prepend(renderer.domElement);
  const scene = new T3.Scene();
  scene.add(new T3.HemisphereLight(0xfff8ee, 0x6d6457, 0.8));
  const sun = new T3.DirectionalLight(0xffffff, 0.65); sun.position.copy(V(640, 60, 420)); sun.target.position.copy(V(495, 240, 0));
  sun.castShadow = true; sun.shadow.mapSize.set(1536, 1536);
  Object.assign(sun.shadow.camera, {left: -200, right: 200, top: 200, bottom: -200, near: 50, far: 1200});
  scene.add(sun, sun.target);
  const camP = new T3.PerspectiveCamera(40, 1, 5, 5000);
  const camO = new T3.OrthographicCamera(-100, 100, 100, -100, 1, 3000);
  const ctlP = new T3.OrbitControls(camP, renderer.domElement); ctlP.enableDamping = true; ctlP.maxPolarAngle = Math.PI * 0.495;
  const ctlO = new T3.OrbitControls(camO, renderer.domElement); ctlO.enableRotate = false; ctlO.enabled = false;
  const cutPlane = new T3.Plane(new T3.Vector3(0, -1, 0), 110);
  const secPlane = new T3.Plane(new T3.Vector3(0, 0, -1), 0);
  const floorPlane = new T3.Plane(new T3.Vector3(0, 1, 0), 0.2);
  const farPlane = new T3.Plane(new T3.Vector3(-1, 0, 0), 552);

  /* sol granité */
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d');
  g.fillStyle = '#9b9994'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 5200; i++) { const c = [70, 120, 175, 225][i % 4] + ((i * 7919) % 25); g.fillStyle = `rgb(${c},${c - 2},${c - 6})`; g.fillRect((i * 37) % 256, (i * 101) % 256, 1.5, 1.5); }
  const tex = new T3.CanvasTexture(cv); tex.wrapS = tex.wrapT = T3.RepeatWrapping; tex.repeat.set(0.02, 0.02); tex.encoding = T3.sRGBEncoding;
  const prism = (poly, z0, z1, mat) => {
    const geo = new T3.ExtrudeGeometry(new T3.Shape(poly.map(p => new T3.Vector2(p[0], p[1]))), {depth: z1 - z0, bevelEnabled: false});
    geo.rotateX(-Math.PI / 2); geo.translate(0, z0, 0);
    const m = new T3.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; return m;
  };
  const wallMats = {};
  for (const s of S.solides) {
    if (s.skip) continue;
    let mat;
    if (s.tex === 'granite') mat = new T3.MeshStandardMaterial({map: tex, roughness: 0.7});
    else mat = wallMats[s.couleur] ||= new T3.MeshStandardMaterial({color: s.couleur, roughness: 0.85, side: T3.DoubleSide, clippingPlanes: [cutPlane]});
    const mesh = prism(s.poly, s.z0, s.z1, mat);
    if (s.tex === 'granite') { const pos = mesh.geometry.attributes.position, uv = mesh.geometry.attributes.uv; for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i), pos.getZ(i)); }
    scene.add(mesh);
  }
  scene.add(prism(S.vasque.poly, S.vasque.z0, S.vasque.z1, new T3.MeshStandardMaterial({color: 0xf6f5f2, roughness: 0.6, clippingPlanes: [cutPlane]})));
  /* porte pliante retenue, fermée (rappel) */
  const glass = new T3.MeshStandardMaterial({color: 0xbfe3ec, transparent: true, opacity: 0.22, depthWrite: false, side: T3.DoubleSide});
  const unit = new T3.BoxGeometry(1, 1, 1);
  const boxAlong = (a, b, z0, z1, th, mat) => { const m = new T3.Mesh(unit, mat); const dx = b[0] - a[0], dy = b[1] - a[1]; m.position.copy(V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (z0 + z1) / 2)); m.rotation.set(0, Math.atan2(dy, dx), 0); m.scale.set(Math.hypot(dx, dy), z1 - z0, th); return m; };
  const door = boxAlong(S.porte.P, S.porte.Q, 0.8, 200, 0.8, glass); scene.add(door);

  /* matériaux équipement */
  const chrome = new T3.MeshStandardMaterial({color: 0xe9edf0, metalness: 0.55, roughness: 0.22});
  const knob = new T3.MeshStandardMaterial({color: 0x9aa0a4, metalness: 0.4, roughness: 0.4});
  const hose = new T3.MeshStandardMaterial({color: 0xd4d8db, metalness: 0.5, roughness: 0.3});
  const waterMat = new T3.MeshBasicMaterial({color: 0x4f9fd1, transparent: true, opacity: 0.17, depthWrite: false, side: T3.DoubleSide, clippingPlanes: [floorPlane, farPlane]});
  const personMat = new T3.MeshStandardMaterial({color: 0x8e99a3, roughness: 0.9, transparent: true, opacity: 0.55});
  const ceilMat = new T3.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0.35, depthWrite: false, side: T3.DoubleSide});
  const dyn = new T3.Group(); scene.add(dyn);
  const cylAlong = (r, a, b, mat, seg = 20) => { const A3 = V(...a), B3 = V(...b), d = B3.clone().sub(A3); const m = new T3.Mesh(new T3.CylinderGeometry(r, r, d.length(), seg), mat); m.position.copy(A3.clone().add(B3).multiplyScalar(0.5)); m.quaternion.setFromUnitVectors(new T3.Vector3(0, 1, 0), d.clone().normalize()); m.castShadow = true; return m; };
  const disc = (r, th, c, n, mat) => { const m = new T3.Mesh(new T3.CylinderGeometry(r, r, th, 40), mat); m.position.copy(V(...c)); m.quaternion.setFromUnitVectors(new T3.Vector3(0, 1, 0), V(n[0], 0, n[1]).normalize()); m.castShadow = true; return m; };
  const line = (pts, color, dashed) => { const geo = new T3.BufferGeometry().setFromPoints(pts.map(p => V(...p))); const l = new T3.Line(geo, dashed ? new T3.LineDashedMaterial({color, dashSize: 3, gapSize: 2.5}) : new T3.LineBasicMaterial({color})); if (dashed) l.computeLineDistances(); return l; };

  function mixer(yc, Hm, inv) {
    const X = WALL;
    dyn.add(cylAlong(2.6, [X + 6.5, yc - 14, Hm], [X + 6.5, yc + 14, Hm], chrome));
    dyn.add(cylAlong(3.3, [X + 6.5, yc - 18, Hm], [X + 6.5, yc - 14, Hm], knob));
    dyn.add(cylAlong(3.3, [X + 6.5, yc + 14, Hm], [X + 6.5, yc + 18, Hm], knob));
    for (const dy of [-7.5, 7.5]) dyn.add(cylAlong(1.5, [X, yc + dy, Hm], [X + 4, yc + dy, Hm], chrome));
    dyn.add(cylAlong(1.1, [X + 6.5, yc, Hm - 2], [X + 6.5, yc, Hm - 5], chrome));
    if (inv) dyn.add(cylAlong(1.8, [X + 9, yc, Hm], [X + 12, yc, Hm], knob));
  }
  function flex(a, b, zLow, y) {
    const pts = [[a[0], y, a[1]], [a[0] + 3, y + 5, (a[1] + zLow) / 2], [(a[0] + b[0]) / 2 + 3, y + 7, zLow], [b[0] + 2, y + 4, (b[1] + zLow) / 2], [b[0], y, b[1]]].map(p => V(...p));
    dyn.add(new T3.Mesh(new T3.TubeGeometry(new T3.CatmullRomCurve3(pts), 48, 0.6, 8), hose));
  }
  function cone(o, n, r0, al, y, xFar) {
    const tF = n[1] < -0.02 ? o[1] / -n[1] : 1e4, tW = n[0] > 0.02 ? (xFar - o[0]) / n[0] : 1e4, L = Math.min(tF, tW) + 12;
    const rEnd = r0 + L * Math.tan(al);
    const geo = new T3.CylinderGeometry(r0, rEnd, L, 40, 1, true);
    const m = new T3.Mesh(geo, waterMat);
    const a3 = V(n[0], 0, n[1]).normalize();
    m.position.copy(V(o[0], y, o[1]).add(a3.clone().multiplyScalar(L / 2)));
    m.quaternion.setFromUnitVectors(new T3.Vector3(0, 1, 0), a3.clone().negate());
    dyn.add(m);
  }
  function ring(o, n, r0, al, y, pl, color, dashed) {
    /* pl = {n:[nx,ny,nz], d} : plan n·p = d (repère du plan) */
    const a = [n[0], 0, n[1]], e1 = [0, 1, 0], e2 = [a[1] * e1[2] - a[2] * e1[1], a[2] * e1[0] - a[0] * e1[2], a[0] * e1[1] - a[1] * e1[0]];
    const pts = [];
    for (let i = 0; i <= 48; i++) {
      const ps = i / 48 * Math.PI * 2, c = Math.cos(ps), s = Math.sin(ps);
      const rimv = [c * e1[0] + s * e2[0], c * e1[1] + s * e2[1], c * e1[2] + s * e2[2]];
      const O = [o[0] + r0 * rimv[0], y + r0 * rimv[1], o[1] + r0 * rimv[2]];
      const d = [a[0] * Math.cos(al) + rimv[0] * Math.sin(al), a[1] * Math.cos(al) + rimv[1] * Math.sin(al), a[2] * Math.cos(al) + rimv[2] * Math.sin(al)];
      const den = pl.n[0] * d[0] + pl.n[1] * d[1] + pl.n[2] * d[2]; if (Math.abs(den) < 1e-4) continue;
      const t = (pl.d - (pl.n[0] * O[0] + pl.n[1] * O[1] + pl.n[2] * O[2])) / den; if (t < 0) continue;
      const q = [O[0] + d[0] * t, O[1] + d[1] * t, O[2] + d[2] * t]; if (q[2] < 0 || q[0] > R.xFar + 0.5) continue;
      pts.push(q);
    }
    if (pts.length > 3) dyn.add(line(pts, color, dashed));
  }
  function person(u) {
    const T = u.T, x = u.x, y = u.y, add = m => { m.castShadow = true; dyn.add(m); return m; };
    const cyl = (r1, r2, z0, z1, dx, dy, sx = 1) => { const m = new T3.Mesh(new T3.CylinderGeometry(r1, r2, z1 - z0, 20), personMat); m.position.copy(V(x + dx, y + dy, (z0 + z1) / 2)); m.scale.set(sx, 1, 1); return add(m); };
    for (const dy of [-0.055 * T, 0.055 * T]) cyl(0.045 * T, 0.035 * T, 0, 0.47 * T, 0, dy);
    const tor = cyl(0.13 * T, 0.11 * T, 0.47 * T, 0.81 * T, 0, 0, 0.55);
    const nk = cyl(0.03 * T, 0.03 * T, 0.81 * T, 0.87 * T, 0, 0);
    for (const dy of [-0.15 * T, 0.15 * T]) cyl(0.03 * T, 0.025 * T, 0.5 * T, 0.8 * T, 0, dy);
    const head = new T3.Mesh(new T3.SphereGeometry(u.rHead, 24, 16), personMat); head.position.copy(V(x, y, u.zHeadC)); add(head);
  }

  function rebuild() {
    while (dyn.children.length) { const c = dyn.children.pop(); c.geometry && c.geometry !== unit && c.geometry.dispose(); }
    const {yc, xFar, user} = R, O = R[which], H = P.hauteurSousPlafond;
    farPlane.constant = xFar;
    /* plafond au-dessus de la douche */
    const ce = new T3.Mesh(unit, ceilMat); ce.position.copy(V((WALL + xFar) / 2, (205 + BACK) / 2, H + 0.5)); ce.scale.set(xFar - WALL, 1, BACK - 205); dyn.add(ce);
    dyn.add(line([[WALL, yc, H], [xFar, yc, H]], 0xa8402c, true));
    if (Math.abs(xFar - 552.2) > 1) dyn.add(line([[xFar, 205, 0.6], [xFar, BACK, 0.6]], 0xa8402c, true));
    if (which === 'A') {
      mixer(yc, O.Hm, false);
      dyn.add(cylAlong(1.1, [O.barX, yc, O.barB], [O.barX, yc, O.barT], chrome));
      for (const z of [O.barB, O.barT]) dyn.add(cylAlong(1.6, [WALL, yc, z], [O.barX + 0.5, yc, z], chrome));
      if (P.usageA !== 'main') dyn.add(cylAlong(2, [O.barX, yc, O.slider[1] - 2.5], [O.barX, yc, O.slider[1] + 2.5], knob));
      dyn.add(cylAlong(1.7, [O.handBot[0], yc, O.handBot[1]], [O.handTop[0], yc, O.handTop[1]], chrome));
      dyn.add(disc(O.D / 2, 2.6, [O.Hc[0], yc, O.Hc[1]], O.n, chrome));
      flex(O.outlet, O.handBot, O.zLow, yc);
    } else {
      mixer(yc, O.Hm, true);
      dyn.add(cylAlong(1.1, [O.xm, yc, O.zT0], [O.xm, yc, O.zTT], chrome));
      const el = new T3.Mesh(new T3.SphereGeometry(1.5, 16, 12), chrome); el.position.copy(V(O.xm, yc, O.zTT)); dyn.add(el);
      dyn.add(cylAlong(1.1, [O.xm, yc, O.zTT], [O.Hc[0], yc, O.zTT], chrome));
      dyn.add(cylAlong(1.5, [WALL, yc, O.zTT - 18], [O.xm, yc, O.zTT - 18], chrome));
      dyn.add(cylAlong(0.8, [O.Hc[0], yc, O.zTT], [O.Hc[0], yc, O.Hc[1]], chrome));
      dyn.add(disc(O.D / 2, 1.4, [O.Hc[0], yc, O.Hc[1]], O.n, chrome));
      dyn.add(cylAlong(2, [O.xm, yc, O.handset[1] - 2.5], [O.xm, yc, O.handset[1] + 2.5], knob));
      dyn.add(cylAlong(1.6, [O.handset[0] - 1, yc, O.handset[1] - 16], [O.handset[0] + 1, yc, O.handset[1] + 4], chrome));
      dyn.add(disc(5.5, 1.8, [O.handset[0] + 1.6, yc, O.handset[1] + 8], [0.35, 0.94], chrome));
      flex([O.xm, O.Hm - 5], [O.handset[0] - 1, O.handset[1] - 16], 40, yc);
    }
    if (showCone) {
      cone(O.Hc, O.n, O.r0, O.al, yc, xFar);
      if (O.n[0] > 0.2) ring(O.Hc, O.n, O.r0, O.al, yc, {n: [1, 0, 0], d: user.x}, 0x1f6fa3, false);
      else ring(O.Hc, O.n, O.r0, O.al, yc, {n: [0, 0, 1], d: user.zS}, 0x1f6fa3, false);
      ring(O.Hc, O.n, O.r0, O.al, yc, {n: [0, 0, 1], d: 0.8}, 0x1f6fa3, true);
    }
    if (showUser) person(user);
    /* cotes */
    const L = [], xd = user.x + 24;
    if (P.usageA !== 'main' || which === 'B') {
      dyn.add(line([[xd, yc, user.T], [xd, yc, O.zw]], 0xa8402c));
      for (const z of [user.T, O.zw]) dyn.add(line([[xd - 3, yc, z], [xd + 3, yc, z]], 0xa8402c));
      const dz = O.zw - user.T;
      L.push({p: [xd + 4, yc, user.T + 5], t: `${dz >= 0 ? '+' : ''}${fr(dz)} cm / tête`, c: dz >= 10 ? 'ok' : 'non', a: 'g'});
    }
    L.push({p: [O.Hc[0] + O.D / 2 + 4, yc, O.Hc[1] + 3], a: 'g', t: `${which === 'A' ? (P.usageA === 'main' ? 'douchette à la main' : 'douchette') : 'pomme'} ${m2(O.zw)}`});
    L.push({p: [xFar - 4, yc, H - 9], t: `plafond : ${fr(H - O.top)} cm de marge`, c: H - O.top >= 10 ? 'gris' : 'non'});
    dyn.add(line([[WALL, yc, O.top + 6], [WALL + O.saillie, yc, O.top + 6]], 0xa8402c));
    L.push({p: [WALL + O.saillie / 2, yc, O.top + 13], t: `avancée ${fr(O.saillie)} cm`, c: 'gris'});
    labels = L.map(l => ({...l, v: V(...l.p)}));
    lab.innerHTML = labels.map(l => `<div class="lbl ${l.c || ''}${l.a ? ' left' : ''}">${esc(l.t)}</div>`).join('');
    fitOrtho();
    req();
  }
  const lab = host.querySelector('.labels'); let labels = [];
  function fitOrtho() {
    const w = host.clientWidth || 1, h = host.clientHeight || 1, a = w / h;
    const x0 = 422, x1 = R.xFar + 16, z0 = -8, z1 = P.hauteurSousPlafond + 16;
    let hh = (z1 - z0) / 2, hw = hh * a; if (hw < (x1 - x0) / 2) { hw = (x1 - x0) / 2; hh = hw / a; }
    Object.assign(camO, {left: -hw, right: hw, top: hh, bottom: -hh}); camO.updateProjectionMatrix();
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    return [cx, cz];
  }
  function setMode(m, instant) {
    const yc = R.yc;
    ctlP.enabled = m !== 'profil'; ctlO.enabled = m === 'profil';
    renderer.clippingPlanes = m === 'profil' ? [secPlane] : [];
    door.visible = m !== 'profil';
    secPlane.constant = -(yc - 32);
    cutPlane.constant = m === 'profil' ? 1000 : (cut ? 110 : 1000);
    if (m === 'profil') {
      const [cx, cz] = fitOrtho();
      camO.position.copy(V(cx, yc - 400, cz)); ctlO.target.copy(V(cx, yc, cz)); camO.zoom = 1; camO.updateProjectionMatrix(); ctlO.update();
    } else if (m === 'top') {
      camP.fov = 16; camP.position.copy(V(500, 243.5, 1250)); ctlP.target.copy(V(500, 244, 0));
    } else {
      camP.fov = 40; camP.position.copy(V(705, 85, 335)); ctlP.target.copy(V(480, 246, 108));
    }
    camP.updateProjectionMatrix(); ctlP.update(); req();
  }
  let pending = false, sync = null;
  const req = () => { if (!pending) { pending = true; requestAnimationFrame(frame); } };
  function frame() {
    pending = false;
    const cam = mode === 'profil' ? camO : camP, ctl = mode === 'profil' ? ctlO : ctlP;
    const moved = ctl.update();
    renderer.render(scene, cam);
    const W = host.clientWidth, H = host.clientHeight, els = lab.children;
    labels.forEach((l, i) => { const p = l.v.clone().project(cam), e = els[i]; if (!e) return; const vis = p.z < 1 && Math.abs(p.x) < 1.05 && Math.abs(p.y) < 1.05; e.style.display = vis ? '' : 'none'; e.style.left = `${(p.x + 1) / 2 * W}px`; e.style.top = `${(1 - p.y) / 2 * H}px`; });
    if (moved) req();
  }
  const onChange = () => { req(); if (sync && !sync.busy) sync.copy(api); };
  ctlP.addEventListener('change', onChange); ctlO.addEventListener('change', onChange);
  new ResizeObserver(() => { const w = host.clientWidth, h = host.clientHeight; renderer.setSize(w, h, false); camP.aspect = w / h; camP.updateProjectionMatrix(); fitOrtho(); req(); }).observe(host);
  const api = {rebuild, setMode, req, camP, camO, ctlP, ctlO, setSync: s => sync = s};
  return api;
}

let views = [];
if (T3) {
  views = [makeView($('#vA'), 'A'), makeView($('#vB'), 'B')];
  const sync = {busy: false, copy(src) {
    this.busy = true;
    for (const v of views) if (v !== src) {
      v.camP.position.copy(src.camP.position); v.ctlP.target.copy(src.ctlP.target); v.camP.fov = src.camP.fov; v.camP.updateProjectionMatrix();
      v.camO.position.copy(src.camO.position); v.ctlO.target.copy(src.ctlO.target); v.camO.zoom = src.camO.zoom; v.camO.updateProjectionMatrix();
      v.ctlP.update(); v.ctlO.update(); v.req();
    }
    this.busy = false;
  }};
  views.forEach(v => { v.setSync(sync); v.rebuild(); v.setMode(mode); });
}

/* ---------- interface ---------- */
document.querySelectorAll('[data-mode]').forEach(b => b.onclick = () => {
  mode = b.dataset.mode;
  document.querySelectorAll('[data-mode]').forEach(x => x.setAttribute('aria-pressed', x === b));
  views.forEach(v => v.setMode(mode));
});
$('#tUser').onchange = e => { showUser = e.target.checked; views.forEach(v => v.rebuild()); };
$('#tCone').onchange = e => { showCone = e.target.checked; views.forEach(v => v.rebuild()); };
$('#tCut').onchange = e => { cut = e.target.checked; views.forEach(v => v.setMode(mode)); };

const DEF = [
  ['Pièce et utilisateur', [
    ['hauteurSousPlafond', 'Hauteur sous plafond', 220, 300, 1],
    ['hauteurMitigeur', 'Hauteur du mitigeur', 85, 125, 1],
    ['positionMitigeur', 'Mitigeur : distance au mur du fond', 15, 65, 1],
    ['largeurDouche', 'Largeur de la douche (depuis le mur du mitigeur)', 80, 130, 1],
    ['tailleUtilisateur', 'Taille de l’utilisateur', 150, 200, 1],
    ['distanceUtilisateurMur', 'Utilisateur : distance au mur', 25, 80, 1]]],
  ['Option A', [
    ['barreBas', 'Support bas de la barre', 95, 140, 1],
    ['longueurBarre', 'Longueur de barre', 60, 110, 1],
    ['diametreDouchette', 'Ø douchette', 10, 15, 0.5],
    ['inclinaisonDouchette', 'Inclinaison en position haute (° sous l’horizontale)', 10, 75, 1],
    ['longueurFlexibleA', 'Flexible', 125, 200, 5],
    ['debitA', 'Débit douchette (L/min)', 5, 16, 0.5],
    ['angleJetA', 'Ouverture du jet (demi-angle °)', 6, 25, 1]]],
  ['Option B', [
    ['longueurColonne', 'Colonne au-dessus du mitigeur', 90, 130, 1],
    ['longueurBras', 'Longueur du bras', 25, 50, 1],
    ['diametrePomme', 'Ø pomme de tête', 18, 35, 1],
    ['inclinaisonPomme', 'Inclinaison de la pomme (°)', 0, 15, 1],
    ['debitB', 'Débit pomme (L/min)', 6, 20, 0.5],
    ['angleJetB', 'Ouverture de la pluie (demi-angle °)', 2, 15, 1],
    ['massePomme', 'Masse pomme + bras (kg)', 0.3, 2.5, 0.1]]],
  ['Eau chaude', [
    ['volumeBallon', 'Volume du ballon (L)', 30, 200, 5],
    ['tempBallon', 'Température du ballon (°C)', 45, 70, 1],
    ['tempEauFroide', 'Eau froide (°C)', 5, 20, 1],
    ['tempDouche', 'Douche (°C)', 34, 42, 1]]]
];
function renderParams() {
  $('#params').innerHTML = DEF.map(([g, items]) => `<fieldset><legend>${esc(g)}</legend>${items.map(([k, l, mi, ma, st]) => `
    <label class="pr"><span>${esc(l)}</span><input type="range" data-k="${k}" min="${mi}" max="${ma}" step="${st}" value="${P[k]}" aria-label="${esc(l)}"><b data-o="${k}">${fr(P[k], st < 1 ? 1 : 0)}</b></label>`).join('')}
    ${g === 'Option A' ? `<label class="pr"><span>Usage montré</span><select id="usageA"><option value="haut"${P.usageA === 'haut' ? ' selected' : ''}>curseur en haut (pomme de tête)</option><option value="main"${P.usageA === 'main' ? ' selected' : ''}>douchette à la main</option></select><b></b></label>` : ''}</fieldset>`).join('');
}
renderParams();
let deb = null;
function changed() { R = compute(); metrics(); clearTimeout(deb); deb = setTimeout(() => views.forEach(v => { v.rebuild(); if (mode === 'profil') v.setMode(mode); }), 40); }
$('#params').addEventListener('input', e => {
  const k = e.target.dataset.k;
  if (k) { P[k] = +e.target.value; const st = +e.target.step; $(`[data-o="${k}"]`).textContent = fr(P[k], st < 1 ? 1 : 0); changed(); }
});
$('#params').addEventListener('change', e => { if (e.target.id === 'usageA') { P.usageA = e.target.value; $('#usageTop').value = P.usageA; changed(); } });
$('#usageTop').onchange = e => { P.usageA = e.target.value; const s = $('#usageA'); if (s) s.value = P.usageA; changed(); };
$('#reset').onclick = () => { Object.assign(P, JSON.parse(JSON.stringify(P0))); renderParams(); $('#usageTop').value = P.usageA; changed(); };
const block = () => 'window.PARAMS = ' + JSON.stringify(P, null, 2).replace(/"(\w+)":/g, '$1:') + ';';
$('#copy').onclick = async () => {
  $('#bloc').textContent = block(); $('#bloc').hidden = false;
  try { await navigator.clipboard.writeText(block()); $('#copy').textContent = 'Copié'; } catch (e) { $('#copy').textContent = 'Sélectionne le texte ci-dessous'; }
  setTimeout(() => $('#copy').textContent = 'Copier le bloc de paramètres', 2500);
};

/* ---------- métriques et tableau ---------- */
function metrics() {
  const {A, B, user} = R, T = user.T;
  const card = (o, w) => {
    const dz = o.zw - T, sh = o.shoulder, au = o.atUser;
    const shTxt = au ? `jet centré à ${m2(au.z)}, Ø ≈ ${fr(au.d)} cm` : sh ? `pluie Ø ≈ ${fr(sh.minor)} cm aux épaules, centrée à ${fr(sh.x - WALL)} cm du mur` : '—';
    const hitTxt = o.hits.length ? o.hits.join(', ') : 'rien sans bouger';
    const hitC = o.hits.includes('tête') && o.hits.includes('épaules') ? 'ok' : o.hits.length ? 'mid' : 'bad';
    const rows = [
      [w === 'A' ? 'Point d’eau (douchette)' : 'Point d’eau (pomme)', w === 'A' && P.usageA === 'main' ? 'à la main, ≈ ' + m2(o.zw) : m2(o.zw), ''],
      ['Au-dessus de ta tête', w === 'A' && P.usageA === 'main' ? '—' : `${dz >= 0 ? '+' : ''}${fr(dz)} cm`, w === 'A' && P.usageA === 'main' ? '' : dz >= 10 ? 'ok' : 'bad'],
      ['Marge sous plafond', `${fr(P.hauteurSousPlafond - o.top)} cm`, P.hauteurSousPlafond - o.top >= 10 ? 'ok' : 'bad'],
      ['Avancée dans la douche', `${fr(o.saillie)} cm sur ${fr(P.largeurDouche)}`, ''],
      ['À ta position (' + fr(P.distanceUtilisateurMur) + ' cm du mur)', shTxt, ''],
      ['Arrosé sans bouger', hitTxt, hitC],
      ['Débit', `${fr(w === 'A' ? P.debitA : P.debitB, 1)} L/min`, ''],
      ['Eau chaude (ballon ' + fr(P.volumeBallon) + ' L)', `≈ ${fr(o.minutes)} min de douche`, o.minutes >= 8 ? 'ok' : 'mid']
    ];
    if (w === 'A') rows.push(['Flexible', A.flexOk ? `${fr(P.longueurFlexibleA)} cm, suffisant` : `trop court (il faut ≈ ${fr(A.flexNeed / 0.92)} cm)`, A.flexOk ? 'ok' : 'bad']);
    if (w === 'B') rows.push(['Couple sur la fixation haute', `≈ ${fr(B.couple, 1)} N·m`, '']);
    return `<dl class="kv">${rows.map(([k, v, c]) => `<dt>${esc(k)}</dt><dd class="${c ? 'c-' + c : ''}">${esc(v)}</dd>`).join('')}</dl>`;
  };
  $('#mA').innerHTML = card(A, 'A'); $('#mB').innerHTML = card(B, 'B');
  const cmp = [
    ['Effet sous la douche', `Jet de biais depuis le mur${A.atUser ? ` : à ta position, il arrive à ${m2(A.atUser.z)} sur Ø ≈ ${fr(A.atUser.d)} cm` : ''}. Arrosé sans bouger : ${A.hits.join(', ') || 'rien'}. Le dos reste à l’abri tant qu’on ne se tourne pas.`, `Pluie verticale${B.shoulder ? ` : Ø ≈ ${fr(B.shoulder.minor)} cm aux épaules` : ''}, centrée à ${fr(B.Hc[0] - WALL)} cm du mur. Arrosé sans bouger : ${B.hits.join(', ') || 'rien'}.`, 'C’est la vraie différence : l’angle de l’eau. Une grosse douchette en haut donne une douche « de tête » correcte, pas une pluie.'],
    ['Encombrement', `${fr(A.saillie)} cm d’avancée, collé au mur.`, `${fr(B.saillie)} cm d’avancée, mais au-dessus de ${m2(B.zw)} : rien ne gêne le corps, seulement les bras levés.`, 'Sur 109 cm de large, aucune des deux ne gêne la porte pliante (repliée plus bas, contre le muret bas).'],
    ['Hauteur sous plafond', `Haut de l’ensemble à ${m2(A.top)}.`, `Haut de la colonne à ${m2(B.top)}.`, `Avec ${fr(P.hauteurSousPlafond)} cm, les deux passent. Une colonne demande ≈ 2,20 m sous plafond minimum.`],
    ['Eau chaude', `${fr(P.debitA, 1)} L/min → ≈ ${fr(A.minutes)} min.`, `${fr(P.debitB, 1)} L/min → ≈ ${fr(B.minutes)} min.`, 'Ce n’est pas la taille qui compte mais le débit annoncé (L/min sous 3 bar) : une pomme pluie « éco » à 9 L/min consomme moins qu’une douchette à 12.'],
    ['Fixation (placo)', '2 supports de barre vissés + le mitigeur sur ses arrivées. Charge faible, presque pas de levier.', `1 support haut + le mitigeur. Levier du bras : ≈ ${fr(B.couple, 1)} N·m au support.`, 'Contrairement à l’intuition, A a plus de points de fixation ; B a plus de levier. Les deux tiennent dans du placo avec des chevilles métalliques à expansion. Le vrai risque : quelqu’un qui s’accroche à la colonne.'],
    ['Simplicité et prix', 'Mitigeur sans inverseur + set barre (dès ≈ 57 €, prix conseillé). Thermostatique en plus : ≈ 45 à 190 €.', 'Colonne thermostatique complète, mitigeur inclus : dès ≈ 78 à 113 € en entrée de gamme, ≈ 190 € et plus en marque.', 'En entrée de gamme, une colonne complète coûte à peu près le prix d’un set + un thermostatique. A n’est nettement moins cher que si tu gardes ton mitigeur actuel.']
  ];
  $('#cmp tbody').innerHTML = cmp.map(r => `<tr><td>${esc(r[0])}</td><td>${esc(r[1])}</td><td>${esc(r[2])}</td><td>${esc(r[3])}</td></tr>`).join('');
}
metrics();
}
