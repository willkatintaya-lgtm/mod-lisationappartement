{
const D = window.DATA;
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fr = (x, d = 0) => Number(x).toLocaleString('fr-FR', {minimumFractionDigits: d, maximumFractionDigits: d});
const VCLS = {ok: 'v-ok', cond: 'v-cond', non: 'v-non'};
const VTXT = {ok: 'Adapté', cond: 'Sous conditions', non: 'À écarter'};

/* ---------- géométrie plane ---------- */
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const mul = (a, k) => [a[0] * k, a[1] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
const len = a => Math.hypot(a[0], a[1]);
const nrm = a => mul(a, 1 / len(a));
const lerp = (a, b, t) => a + (b - a) * t;
const rad = d => d * Math.PI / 180;

function lineOf(id) {
  const l = D.lines[id];
  const u = nrm(sub(l.Q, l.P));
  const n = [u[1], -u[0]]; /* normale vers la pièce */
  const L = len(sub(l.Q, l.P));
  return {...l, u, n, L, pw0: l.pw[0], pw1: l.pw[1], W: L - l.pw[0] - l.pw[1], pt: (s, d = 0) => add(add(l.P, mul(u, s)), mul(n, d))};
}

/* Cinématique : renvoie les vantaux {a,b,type,rot,ends:[bool,bool]} pour t∈[0,1] */
function leaves(v, ln, t) {
  const p = v.p || {}, out = [], {u, n, L, pw0, pw1, W, pt} = ln;
  const G = (a, b, rot = false, type = 'glass', ends = [true, true]) => out.push({a, b, rot, type, ends});
  const k = v.kind;
  if (k === 'slide2') {
    const ov = p.ov ?? 4, w = (W + ov) / 2;
    G(pt(pw0, -1.2), pt(pw0 + w, -1.2), false, 'fixed');
    const s0 = lerp(L - pw1 - w, pw0 + 2, t);
    G(pt(s0, 1.2), pt(s0 + w, 1.2));
  } else if (k === 'slide3') {
    const ov = p.ov ?? 4, w = (W + 2 * ov) / 3;
    G(pt(pw0, -2.4), pt(pw0 + w, -2.4), false, 'fixed');
    const m0 = lerp(pw0 + w - ov, pw0 + 1, t); G(pt(m0, 0), pt(m0 + w, 0));
    const o0 = lerp(L - pw1 - w, pw0 + 2, t); G(pt(o0, 2.4), pt(o0 + w, 2.4));
  } else if (k === 'bifold' || k === 'bifold2x2') {
    const packs = k === 'bifold' ? [p.h || 'B'] : ['A', 'B'];
    const w = k === 'bifold' ? (W - 1) / 2 : (W - 2) / 4, sg = p.dir ?? 1, ph = rad((p.max ?? 88) * t);
    for (const h of packs) {
      const H = h === 'B' ? pt(L - pw1) : pt(pw0), e = h === 'B' ? mul(u, -1) : u;
      const d1 = add(mul(e, Math.cos(ph)), mul(n, sg * Math.sin(ph)));
      const K = add(H, mul(d1, w)), E = add(H, mul(e, 2 * w * Math.cos(ph)));
      G(H, K, true, 'glass', [true, false]); G(K, E, true, 'glass', [false, false]);
    }
  } else if (k === 'swing' || k === 'swing2') {
    const sides = k === 'swing' ? [p.h || 'A'] : ['A', 'B'];
    const w = k === 'swing' ? W - 1 : (W - 1.5) / 2, sg = p.dir ?? 1, th = rad((p.max ?? 90) * t);
    for (const h of sides) {
      const H = h === 'B' ? pt(L - pw1) : pt(pw0), e = h === 'B' ? mul(u, -1) : u;
      const dd = add(mul(e, Math.cos(th)), mul(n, sg * Math.sin(th)));
      G(H, add(H, mul(dd, w)), true, 'glass', [true, false]);
    }
  } else if (k === 'pivot') {
    const sa = pw0 + (p.ax ?? 0.33) * W, O = pt(sa), th = rad((p.max ?? 90) * t), sg = p.dir ?? 1;
    const dd = add(mul(u, Math.cos(th)), mul(n, sg * Math.sin(th)));
    G(add(O, mul(dd, -(sa - pw0 - 0.5))), add(O, mul(dd, L - pw1 - sa - 0.5)), true, 'glass', [false, false]);
  } else if (k === 'fixswing') {
    const wf = p.wf ?? 30, sg = p.dir ?? 1, th = rad((p.max ?? 90) * t), w = W - wf - 1.6;
    G(pt(pw0), pt(pw0 + wf), false, 'fixed');
    const H = p.hinge === 'B' ? pt(L - pw1) : pt(pw0 + wf + 0.6), e = p.hinge === 'B' ? mul(u, -1) : u;
    const dd = add(mul(e, Math.cos(th)), mul(n, sg * Math.sin(th)));
    G(H, add(H, mul(dd, w)), true, 'glass', [true, false]);
  } else if (k === 'walkin') {
    G(pt(pw0), pt(pw0 + (p.wf ?? 35)), false, 'fixed');
  } else if (k === 'curtain' || k === 'accordion') {
    const stack = p.stack ?? (k === 'curtain' ? 9 : 11);
    const s1 = L - pw1, s0 = lerp(pw0, s1 - stack, t);
    G(pt(s0), pt(s1), false, k === 'curtain' ? 'curtain' : 'pvc');
  }
  for (const s of v.statics || []) out.push({a: s.a, b: s.b, rot: false, type: s.type || 'fixed', ends: [true, true], static: true});
  return out;
}

/* collisions */
function segInter(p1, p2, p3, p4) {
  const d = (p2[0] - p1[0]) * (p4[1] - p3[1]) - (p2[1] - p1[1]) * (p4[0] - p3[0]);
  if (Math.abs(d) < 1e-9) return false;
  const a = ((p3[0] - p1[0]) * (p4[1] - p3[1]) - (p3[1] - p1[1]) * (p4[0] - p3[0])) / d;
  const b = ((p3[0] - p1[0]) * (p2[1] - p1[1]) - (p3[1] - p1[1]) * (p2[0] - p1[0])) / d;
  return a > 0 && a < 1 && b > 0 && b < 1;
}
function inPoly(pt, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > pt[1]) !== (yj > pt[1]) && pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi) c = !c;
  }
  return c;
}
let OBST = [];
function buildObstacles(withVasque) {
  OBST = D.scene.solides.filter(s => s.cat === 'mur' || (s.cat === 'mobilier' && s.collide)).map(s => ({name: s.label || s.nom, poly: s.poly}));
  if (withVasque) OBST.push({name: 'plan vasque', poly: D.vasque.poly});
}
function collide(lv) {
  for (const l of lv) {
    if (!l.rot) continue;
    const dir = nrm(sub(l.b, l.a)), m = 1.2;
    const a = l.ends[0] ? add(l.a, mul(dir, m)) : l.a, b = l.ends[1] ? sub(l.b, mul(dir, m)) : l.b;
    for (const o of OBST) {
      const P = o.poly;
      if (inPoly(a, P) || inPoly(b, P)) return o.name;
      for (let i = 0; i < P.length; i++) if (segInter(a, b, P[i], P[(i + 1) % P.length])) return o.name;
    }
  }
  return null;
}
function analyse(v) {
  const ln = lineOf(v.line);
  let tmax = 1, hit = null;
  if (v.kind !== 'fixed') for (let i = 1; i <= 400; i++) {
    const t = i / 400, c = collide(leaves(v, ln, t));
    if (c) { tmax = (i - 1) / 400; hit = c; break; }
  }
  /* débattement et trajectoires */
  let dPlus = 0, dMinus = 0; const paths = [];
  for (let i = 0; i <= 60; i++) {
    const lv = leaves(v, ln, tmax * i / 60);
    lv.forEach((l, j) => {
      if (l.static) return;
      for (const q of [l.a, l.b]) { const d = dot(sub(q, ln.P), ln.n); dPlus = Math.max(dPlus, d); dMinus = Math.min(dMinus, d); }
      if (l.rot) { (paths[j] ||= []).push(l.b); }
    });
  }
  return {ln, tmax, hit, dPlus, dMinus: -dMinus, paths: paths.filter(Boolean), pass: passage(v, ln, tmax)};
}
function segDist(a, b, c, d) {
  if (segInter(a, b, c, d)) return 0;
  const pd = (p, q, r) => { const qr = sub(r, q), L2 = dot(qr, qr); const k = L2 ? Math.max(0, Math.min(1, dot(sub(p, q), qr) / L2)) : 0; return len(sub(p, add(q, mul(qr, k)))); };
  return Math.min(pd(a, c, d), pd(b, c, d), pd(c, a, b), pd(d, a, b));
}
function passage(v, ln, t) {
  const B = 60, items = [{s0: 0, s1: ln.pw0, seg: [ln.pt(0), ln.pt(ln.pw0)]}, {s0: ln.L - ln.pw1, s1: ln.L, seg: [ln.pt(ln.L - ln.pw1), ln.pt(ln.L)]}];
  for (const l of leaves(v, ln, t)) {
    if (l.static) continue;
    const sa = dot(sub(l.a, ln.P), ln.u), da = dot(sub(l.a, ln.P), ln.n);
    const sb = dot(sub(l.b, ln.P), ln.u), db = dot(sub(l.b, ln.P), ln.n);
    let t0 = 0, t1 = 1;
    if (Math.abs(db - da) > 1e-6) {
      let x0 = (-B - da) / (db - da), x1 = (B - da) / (db - da);
      if (x0 > x1) [x0, x1] = [x1, x0];
      t0 = Math.max(0, x0); t1 = Math.min(1, x1);
    } else if (Math.abs(da) > B) continue;
    if (t1 <= t0) continue;
    const s0 = lerp(sa, sb, t0), s1 = lerp(sa, sb, t1);
    const pa = [lerp(l.a[0], l.b[0], t0), lerp(l.a[1], l.b[1], t0)], pb = [lerp(l.a[0], l.b[0], t1), lerp(l.a[1], l.b[1], t1)];
    items.push({s0: Math.min(s0, s1) - 0.5, s1: Math.max(s0, s1) + 0.5, seg: [pa, pb]});
  }
  const bl = items.map(x => [x.s0, x.s1]).sort((a, b) => a[0] - b[0]);
  let best = [0, 0], cur = 0;
  for (const [a, b] of bl) { if (a - cur > best[1] - best[0]) best = [cur, a]; cur = Math.max(cur, b); }
  if (ln.L - cur > best[1] - best[0]) best = [cur, ln.L];
  const mid = (best[0] + best[1]) / 2, left = items.filter(x => (x.s0 + x.s1) / 2 < mid), right = items.filter(x => (x.s0 + x.s1) / 2 >= mid);
  let w = Infinity;
  for (const a of left) for (const b of right) w = Math.min(w, segDist(a.seg[0], a.seg[1], b.seg[0], b.seg[1]) - 0.4);
  if (!isFinite(w)) w = best[1] - best[0];
  return {w: Math.max(0, Math.min(w, ln.L)), s0: best[0], s1: best[1]};
}

/* ---------- état ---------- */
let cur = Math.max(0, D.variants.findIndex(v => v.id === 'p2i')), iface = 'joint', tSlider = 1, A = null;
try { const s = localStorage.getItem('douche-var'); const i = D.variants.findIndex(v => v.id === s); if (i >= 0) cur = i; } catch (e) {}
buildObstacles(true);
const results = D.variants.map(analyse);

/* ---------- tableaux et rail (sans 3D) ---------- */
const fams = [...new Set(D.variants.map(v => v.fam))];
$('#count').textContent = `(${D.variants.length})`;
$('#famtabs').innerHTML = fams.map(f => `<button data-f="${esc(f)}" aria-pressed="false">${esc(f)}</button>`).join('');
$('#rail').innerHTML = D.variants.map((v, i) => {
  const r = results[i];
  return `<button class="vc" data-i="${i}" aria-current="false"><span class="f">${esc(v.fam)}</span><span class="n">${esc(v.name)}</span><span class="p"><span class="${VCLS[v.verdict]}">${VTXT[v.verdict]}</span><span><b>${fr(r.pass.w)}</b> cm</span></span></button>`;
}).join('');
$('#tab tbody').innerHTML = D.variants.map((v, i) => {
  const r = results[i];
  return `<tr data-i="${i}"><td><b>${esc(v.name)}</b></td><td>${esc(v.fam)}</td><td class="num">${fr(r.pass.w)} cm</td><td>${deb(r)}</td><td>${esc(v.fix)}</td><td class="${VCLS[v.verdict]}">${VTXT[v.verdict]}</td></tr>`;
}).join('');
$('#tabsol tbody').innerHTML = D.interfaces.map(f => `<tr><td><b>${esc(f.name)}</b></td><td>${esc(f.principe)}</td><td>${esc(f.h)}</td><td>${esc(f.pvc)}</td><td class="${VCLS[f.verdict]}">${esc(f.verdictTxt || VTXT[f.verdict])}</td></tr>`).join('');
$('#hyp').textContent = D.hyp;
$('#mesures').innerHTML = D.mesures.map(m => `<li>${esc(m)}</li>`).join('');
$('#sources').innerHTML = D.sources.map(s => `<li><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.t)}</a></li>`).join('');
function deb(r) {
  const p = [];
  if (r.dPlus > 3) p.push(`${fr(r.dPlus)} cm côté pièce`);
  if (r.dMinus > 3) p.push(`${fr(r.dMinus)} cm côté douche`);
  return p.length ? p.join(', ') : 'aucun';
}
function compatOf(v, f) {
  if (v.compat && v.compat[f]) return v.compat[f];
  const r = D.compat[f] || {}; return r[v.open] || r['*'] || ['cond', ''];
}

function renderDetail() {
  const v = D.variants[cur], r = results[cur];
  const bigCls = r.pass.w >= 60 ? '' : r.pass.w >= 50 ? 'mid' : 'bad';
  const blocked = r.hit ? `<dt>Ouverture max</dt><dd class="v-non">${Math.round((v.p?.max ?? 90) * r.tmax)}° : bute sur ${esc(r.hit)}</dd>` : '';
  const c = compatOf(v, iface);
  $('#detail').innerHTML = `
    <p class="fam">${esc(v.fam)}</p>
    <h2 class="vname">${esc(v.name)}</h2>
    <span class="verdict ${VCLS[v.verdict]}">${VTXT[v.verdict]}</span>
    <div><span class="big ${bigCls}">${fr(r.pass.w)} cm</span> <span class="muted">de passage libre, porte ouverte au maximum</span></div>
    <dl class="kv">
      ${blocked}
      <dt>Débattement</dt><dd>${deb(r)}</dd>
      <dt>Fixation</dt><dd>${esc(v.fix)}</dd>
      <dt>Fabrication</dt><dd>${esc(v.fab)}</dd>
      ${v.budget ? `<dt>Budget</dt><dd>${esc(v.budget)}</dd>` : ''}
    </dl>
    <p class="note">${esc(v.resume)}</p>
    <ul class="note">${(v.notes || []).map(x => `<li>${esc(x)}</li>`).join('')}</ul>
    <div class="ifc"><h3>Interface au sol</h3>
      <div class="ifbtns">${D.interfaces.map(f => { const cc = compatOf(v, f.id)[0]; return `<button data-if="${f.id}" aria-pressed="${f.id === iface}"><span class="dot d-${cc}"></span>${esc(f.short)}</button>`; }).join('')}</div>
      <p class="note"><b class="${VCLS[c[0]]}">${VTXT[c[0]]}</b> ${esc(c[1] || '')}</p>
    </div>`;
  document.querySelectorAll('.vc').forEach(b => b.setAttribute('aria-current', b.dataset.i == cur));
  document.querySelectorAll('#tab tbody tr').forEach(tr => tr.classList.toggle('sel', tr.dataset.i == cur));
  document.querySelectorAll('#famtabs button').forEach(b => b.setAttribute('aria-pressed', b.dataset.f === v.fam));
}
function select(i, scroll = true) {
  cur = (i + D.variants.length) % D.variants.length;
  try { localStorage.setItem('douche-var', D.variants[cur].id); } catch (e) {}
  renderDetail();
  if (scroll) railTo(cur, true);
  if (A) A.setVariant();
}
$('#rail').style.position = 'relative';
$('#rail').addEventListener('click', e => { const b = e.target.closest('.vc'); if (b) select(+b.dataset.i, false); });
$('#tab tbody').addEventListener('click', e => { const tr = e.target.closest('tr'); if (tr) { select(+tr.dataset.i); $('#view').scrollIntoView({behavior: 'smooth', block: 'center'}); } });
$('#famtabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) select(D.variants.findIndex(v => v.fam === b.dataset.f)); });
$('#detail').addEventListener('click', e => { const b = e.target.closest('[data-if]'); if (b) { iface = b.dataset.if; renderDetail(); if (A) A.setIface(); } });
$('#prev').onclick = () => select(cur - 1); $('#next').onclick = () => select(cur + 1);
$('#rail').addEventListener('keydown', e => { if (e.key === 'ArrowRight') { e.preventDefault(); select(cur + 1); } if (e.key === 'ArrowLeft') { e.preventDefault(); select(cur - 1); } });
renderDetail();
function railTo(i, smooth) { const r = $('#rail'), c = r.querySelector(`.vc[data-i="${i}"]`); if (c) r.scrollTo({left: c.offsetLeft - 4, behavior: smooth ? 'smooth' : 'auto'}); }
requestAnimationFrame(() => railTo(cur, false));

/* ---------- 3D ---------- */
if (!window.THREE) { $('#loading').textContent = "La 3D n'a pas pu se charger ici. Les tableaux restent valables."; }
else A = (() => {
  const T = THREE, view = $('#view');
  const V = (x, y, z = 0) => new T.Vector3(x, z, -y);
  const renderer = new T.WebGLRenderer({antialias: true, alpha: true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
  renderer.outputEncoding = T.sRGBEncoding; renderer.localClippingEnabled = true;
  const cutPlane = new T.Plane(new T.Vector3(0, -1, 0), 110);
  view.prepend(renderer.domElement);
  $('#loading').remove();
  const scene = new T.Scene();
  const cam = new T.PerspectiveCamera(42, 1, 5, 5000);
  const ctl = new T.OrbitControls(cam, renderer.domElement);
  ctl.enableDamping = true; ctl.maxPolarAngle = Math.PI * 0.495; ctl.minDistance = 60; ctl.maxDistance = 1800;
  scene.add(new T.HemisphereLight(0xfff8ee, 0x6d6457, 0.75));
  const sun = new T.DirectionalLight(0xffffff, 0.7); sun.position.copy(V(620, 40, 420)); sun.target.position.copy(V(500, 220, 0));
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, {left: -220, right: 220, top: 220, bottom: -220, near: 50, far: 1200});
  scene.add(sun, sun.target);
  const lamp = new T.PointLight(0xfff1dc, 0.35, 600); lamp.position.copy(V(500, 230, 240)); scene.add(lamp);

  /* texture granité générée */
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d');
  g.fillStyle = '#9b9994'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 5200; i++) { const c = [70, 120, 175, 225][i % 4] + Math.random() * 25; g.fillStyle = `rgb(${c},${c - 2},${c - 6})`; g.fillRect(Math.random() * 256, Math.random() * 256, 1 + Math.random() * 1.6, 1 + Math.random() * 1.6); }
  const tex = new T.CanvasTexture(cv); tex.wrapS = tex.wrapT = T.RepeatWrapping; tex.repeat.set(0.02, 0.02); tex.encoding = T.sRGBEncoding;

  function prism(poly, z0, z1, mat) {
    const sh = new T.Shape(poly.map(p => new T.Vector2(p[0], p[1])));
    const geo = new T.ExtrudeGeometry(sh, {depth: z1 - z0, bevelEnabled: false});
    geo.rotateX(-Math.PI / 2); geo.translate(0, z0, 0);
    const m = new T.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; return m;
  }
  const mats = {};
  const matOf = (col, extra = {}) => mats[col + JSON.stringify(extra)] ||= new T.MeshStandardMaterial({color: col, roughness: 0.85, ...extra});
  for (const s of D.scene.solides) {
    if (s.skip) continue;
    const m = s.tex === 'granite' ? new T.MeshStandardMaterial({map: tex, roughness: 0.7}) : matOf(s.couleur, {clippingPlanes: [cutPlane], clipShadows: true, side: T.DoubleSide});
    const mesh = prism(s.poly, s.z0, s.z1, m);
    if (s.tex === 'granite') { const pos = mesh.geometry.attributes.position, uv = mesh.geometry.attributes.uv; for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i), pos.getZ(i)); }
    scene.add(mesh);
  }
  const vasque = new T.Group();
  vasque.add(prism(D.vasque.poly, D.vasque.z0, D.vasque.z1, matOf('#f6f5f2')));
  scene.add(vasque);

  /* matériaux portes */
  const M = {
    glass: new T.MeshStandardMaterial({color: 0xbfe3ec, transparent: true, opacity: 0.4, roughness: 0.05, metalness: 0.1, depthWrite: false, side: T.DoubleSide}),
    fixed: new T.MeshStandardMaterial({color: 0xbfe0e8, transparent: true, opacity: 0.38, roughness: 0.05, metalness: 0.1, depthWrite: false, side: T.DoubleSide}),
    hit: new T.MeshStandardMaterial({color: 0xff6b5b, transparent: true, opacity: 0.45, depthWrite: false, side: T.DoubleSide}),
    pvc: new T.MeshStandardMaterial({color: 0xf1efe9, roughness: 0.6, transparent: true, opacity: 0.92, side: T.DoubleSide}),
    curtain: new T.MeshStandardMaterial({color: 0xcdbfae, roughness: 0.95, side: T.DoubleSide}),
    alu: new T.MeshStandardMaterial({color: 0xc9ccce, roughness: 0.35, metalness: 0.7}),
    rubber: new T.MeshStandardMaterial({color: 0x3b3f42, roughness: 0.8}),
    wedge: new T.MeshStandardMaterial({color: 0xe9e4da, roughness: 0.6}),
    silicone: new T.MeshStandardMaterial({color: 0xf4f4f2, roughness: 0.3, transparent: true, opacity: 0.85}),
    tapis: new T.MeshStandardMaterial({color: 0xd8cdb8, roughness: 1})
  };
  const edgeMat = new T.LineBasicMaterial({color: 0x2c6f7d, transparent: true, opacity: 0.85});
  const edgeHit = new T.LineBasicMaterial({color: 0xd23a2b});
  const unitBox = new T.BoxGeometry(1, 1, 1), unitEdges = new T.EdgesGeometry(unitBox);

  let doorG = new T.Group(), fixG = new T.Group(), dimG = new T.Group(), sweepG = new T.Group();
  scene.add(doorG, fixG, dimG, sweepG);
  function placeBox(m, a, b, z0, z1, th) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.max(0.01, Math.hypot(dx, dy));
    m.position.copy(V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (z0 + z1) / 2));
    m.rotation.set(0, Math.atan2(dy, dx), 0); m.scale.set(L, z1 - z0, th);
  }
  function boxAlong(a, b, z0, z1, th, mat) { const m = new T.Mesh(unitBox, mat); placeBox(m, a, b, z0, z1, th); m.castShadow = true; return m; }
  function lineMesh(pts, color, dashed) {
    const geo = new T.BufferGeometry().setFromPoints(pts);
    const mat = dashed ? new T.LineDashedMaterial({color, dashSize: 4, gapSize: 3}) : new T.LineBasicMaterial({color});
    const l = new T.Line(geo, mat); if (dashed) l.computeLineDistances(); return l;
  }
  const clear = g => { while (g.children.length) { const c = g.children.pop(); c.geometry && c.geometry !== unitBox && c.geometry !== unitEdges && c.geometry.dispose(); } };

  let pool = [], v, r, ln;
  const lab = $('#labels'); let labels = [];
  function setLabels(list) { labels = list; lab.innerHTML = list.map(l => `<div class="lbl ${l.c || ''}">${esc(l.t)}</div>`).join(''); }

  function setVariant() {
    v = D.variants[cur]; r = results[cur]; ln = r.ln;
    clear(doorG); clear(fixG); clear(dimG); clear(sweepG); pool = [];
    /* profilés muraux, rails, cales, montants */
    const H = v.h ?? 200;
    for (const pf of v.profiles ?? [[ln.pt(0), ln.pt(ln.pw0)], [ln.pt(ln.L - ln.pw1), ln.pt(ln.L)]]) fixG.add(boxAlong(pf[0], pf[1], 0.8, H, 3, M.alu));
    if (v.rail) fixG.add(boxAlong(ln.pt(0), ln.pt(ln.L), v.rail[0], v.rail[1], v.rail[2] ?? 5, M.alu));
    for (const w of v.wedges || []) fixG.add(prism(w, 0.8, H, M.wedge));
    for (const pst of v.posts || []) fixG.add(boxAlong(sub(pst, [1.5, 0]), add(pst, [1.5, 0]), 0.8, H, 3, M.alu));
    /* trajectoires des bords libres */
    if ($('#cotes').checked) for (const pth of r.paths) { const l = lineMesh(pth.map(q => V(q[0], q[1], 0.9)), 0xa8402c, true); sweepG.add(l); }
    setIface(false);
    apply(true);
  }
  function setIface(redraw = true) {
    for (const c of [...fixG.children]) if (c.userData.ifc) fixG.remove(c);
    const f = iface, segs = v.floorSegs ? v.floorSegs.map(s => [s[0], s[1]]) : [[ln.pt(0), ln.pt(ln.L)]];
    const nIn = v.ifaceSide ?? -1;
    const side = {out: -1, in: 1, slide: 1, both: 0, fixed: -1, soft: -1, acc: -1}[v.open] ?? -1;
    const off = side * (v.open === 'slide' ? 5 : 3.2);
    const add3 = m => { m.userData.ifc = 1; fixG.add(m); };
    for (const [a, b] of segs) {
      const uu = nrm(sub(b, a)), nn = [uu[1], -uu[0]];
      const A2 = add(add(a, mul(uu, 2.5)), mul(nn, off)), B2 = add(sub(b, mul(uu, 2.5)), mul(nn, off));
      if (f === 'souple') add3(boxAlong(A2, B2, 0, 1.2, 1.8, M.silicone));
      if (f === 'ecrasable') add3(boxAlong(A2, B2, 0, 2, 1.2, M.rubber));
      if (f === 'rigide') add3(boxAlong(A2, B2, 0, 1.4, 2.6, M.alu));
      if (f === 'cordon') add3(boxAlong(A2, B2, 0, 0.6, 0.9, M.silicone));
      if (f === 'tapis') { const c = mul(add(a, b), 0.5), h = mul(uu, 30), d = mul(nn, 52); add3(boxAlong(add(c, add(mul(h, -1), mul(nn, 30))), add(c, add(h, mul(nn, 30))), 0, 0.8, 42, M.tapis)); }
    }
    if (redraw) apply(true);
  }
  function apply(force) {
    const t = Math.min(tSlider, r.tmax);
    const lv = leaves(v, ln, t), hitNow = tSlider > r.tmax + 1e-6;
    while (pool.length < lv.length) {
      const m = new T.Mesh(unitBox, M.glass); const e = new T.LineSegments(unitEdges, edgeMat); m.add(e); m.userData.e = e;
      const j = new T.Mesh(unitBox, M.rubber); j.userData.j = 1; j.visible = false; doorG.add(j); m.userData.j = j;
      doorG.add(m); pool.push(m);
    }
    pool.forEach((m, i) => { m.visible = i < lv.length; m.userData.j.visible = false; m.userData.w && (m.userData.w.visible = false); });
    const H = v.h ?? 200;
    lv.forEach((l, i) => {
      const m = pool[i];
      if (l.type === 'curtain' || l.type === 'pvc') {
        m.visible = false;
        m.userData.w ||= (() => { const g = new T.Mesh(new T.BufferGeometry(), M.curtain); g.castShadow = true; doorG.add(g); return g; })();
        const w = m.userData.w; w.visible = true; w.material = l.type === 'pvc' ? M.pvc : M.curtain;
        w.geometry.dispose(); w.geometry = pleats(l, l.type === 'pvc', l.type === 'pvc' ? 1 : 2, l.type === 'pvc' ? 191 : 250);
        return;
      }
      m.material = hitNow && l.rot ? M.hit : (l.type === 'fixed' ? M.fixed : M.glass);
      m.userData.e.material = hitNow && l.rot ? edgeHit : edgeMat;
      placeBox(m, l.a, l.b, 0.8, H, 0.8);
      if (iface === 'joint') { const j = m.userData.j; j.visible = true; placeBox(j, l.a, l.b, 0, 0.9, 1.4); }
    });
    /* cotes */
    clear(dimG); const L = [];
    if ($('#cotes').checked) {
      const ps = passage(v, ln, t);
      if (ps.w > 1) {
        const a = ln.pt(ps.s0, 0), b = ln.pt(ps.s1, 0);
        const g = new T.Mesh(unitBox, new T.MeshBasicMaterial({color: 0x3aa36f, transparent: true, opacity: 0.35, depthWrite: false}));
        placeBox(g, add(a, mul(ln.n, 30)), add(b, mul(ln.n, 30)), 0.6, 0.9, 60); dimG.add(g);
        L.push({p: ln.pt((ps.s0 + ps.s1) / 2, 34), z: 2, t: `passage ${fr(ps.w)} cm`, c: 'ok'});
      }
      const off = -16;
      const p0 = ln.pt(0, off), p1 = ln.pt(ln.L, off);
      dimG.add(lineMesh([V(...ln.pt(0, 0), 205), V(...p0, 205), V(...p1, 205), V(...ln.pt(ln.L, 0), 205)], 0xa8402c));
      L.push({p: ln.pt(ln.L / 2, off - 4), z: 205, t: `${fr(ln.L, 1)} cm`});
      if (r.hit && hitNow) L.push({p: ln.pt(ln.L / 2, 55), z: 120, t: `bute sur ${r.hit}`, c: 'non'});
      for (const x of v.labels || []) L.push({p: x.p, z: x.z ?? 0, t: x.t, c: 'gris'});
    }
    setLabels(L.map(x => ({...x, v: V(x.p[0], x.p[1], x.z)})));
    req();
  }
  /* rideau ou accordéon : surface plissée */
  function pleats(l, sharp, z0, z1) {
    const Lg = len(sub(l.b, l.a)), u = nrm(sub(l.b, l.a)), n = [u[1], -u[0]];
    const N = sharp ? Math.max(4, Math.round(Math.max(Lg, 30) / 9) * 2) : 28;
    const full = sharp ? 88 : 120, comp = Math.min(1, Lg / full);
    const amp = sharp ? Math.sqrt(Math.max(0, 9 * 9 / 4 - (Lg / N) ** 2 / 4)) : 6 * Math.sqrt(1 - comp * comp) + 1.5;
    const pos = [], idx = [];
    for (let i = 0; i <= N; i++) {
      const s = Lg * i / N, d = sharp ? (i % 2 ? amp : -amp) * 0.5 : Math.sin(i / N * Math.PI * 9) * amp * 0.5;
      const q = add(add(l.a, mul(u, s)), mul(n, d));
      pos.push(q[0], z0, -q[1], q[0], z1, -q[1]);
      if (i < N) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
    }
    const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals(); return geo;
  }

  /* caméras */
  const target0 = V(508, 222, 80);
  const CAMS = {
    '3d': [V(720, 0, 430), V(510, 225, 30), 38],
    top: [V(512, 214.5, 1350), V(512, 215, 0), 15],
    eye: [V(...add([515, 224], mul([0.474, -0.881], 175)), 165), V(515, 232, 95), 55]
  };
  cam.position.copy(CAMS['3d'][0]); ctl.target.copy(CAMS['3d'][1]); cam.fov = CAMS['3d'][2]; cam.updateProjectionMatrix();
  let camAnim = null, camKey = '3d';
  const fovFor = f => Math.min(75, f * Math.max(1, 0.95 / cam.aspect));
  function goCam(k) {
    camKey = k; const [p, tg, fv] = CAMS[k], p0 = cam.position.clone(), t0 = ctl.target.clone(), f0 = cam.fov, st = performance.now();
    const dur = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 650;
    camAnim = now => { const x = dur ? Math.min(1, (now - st) / dur) : 1, e = x * x * (3 - 2 * x); cam.position.lerpVectors(p0, p, e); ctl.target.lerpVectors(t0, tg, e); cam.fov = f0 + (fovFor(fv) - f0) * e; cam.updateProjectionMatrix(); if (x >= 1) camAnim = null; };
    document.querySelectorAll('[data-cam]').forEach(b => b.setAttribute('aria-pressed', b.dataset.cam === k)); req();
  }
  document.querySelectorAll('[data-cam]').forEach(b => b.onclick = () => goCam(b.dataset.cam));

  /* lecture de l'ouverture */
  let playing = false, dirP = -1, lastT = 0;
  $('#play').onclick = () => { playing = !playing; $('#play').textContent = playing ? '❚❚' : '▶'; lastT = performance.now(); req(); };
  $('#t').oninput = e => { tSlider = e.target.value / 100; $('#tval').textContent = `${e.target.value} %`; playing = false; $('#play').textContent = '▶'; apply(); };
  $('#cotes').onchange = () => setVariant();
  $('#coupe').onchange = e => { cutPlane.constant = e.target.checked ? 110 : 1000; req(); };
  $('#vasque').onchange = e => { vasque.visible = e.target.checked; buildObstacles(e.target.checked); D.variants.forEach((vv, i) => results[i] = analyse(vv)); refreshNumbers(); setVariant(); };
  function refreshNumbers() {
    document.querySelectorAll('.vc').forEach(b => { const rr = results[b.dataset.i]; b.querySelector('.p b').textContent = fr(rr.pass.w); });
    document.querySelectorAll('#tab tbody tr').forEach(tr => { const rr = results[tr.dataset.i]; tr.children[2].textContent = `${fr(rr.pass.w)} cm`; tr.children[3].textContent = deb(rr); });
    renderDetail();
  }

  let pending = false;
  function req() { if (!pending) { pending = true; requestAnimationFrame(frame); } }
  function frame(now) {
    pending = false;
    if (camAnim) camAnim(now);
    if (playing) {
      const dt = (now - lastT) / 1000; lastT = now;
      tSlider = Math.max(0, Math.min(1, tSlider + dirP * dt * 0.45));
      if (tSlider <= 0 || tSlider >= 1) dirP *= -1;
      $('#t').value = Math.round(tSlider * 100); $('#tval').textContent = `${Math.round(tSlider * 100)} %`;
      apply();
    }
    const moved = ctl.update();
    renderer.render(scene, cam);
    const W = view.clientWidth, Hh = view.clientHeight, els = lab.children;
    labels.forEach((l, i) => { const p = l.v.clone().project(cam); const e = els[i]; if (!e) return; const vis = p.z < 1 && Math.abs(p.x) < 1.1 && Math.abs(p.y) < 1.1; e.style.display = vis ? '' : 'none'; e.style.left = `${(p.x + 1) / 2 * W}px`; e.style.top = `${(1 - p.y) / 2 * Hh}px`; });
    if (playing || camAnim || moved) req();
  }
  ctl.addEventListener('change', req);
  const ro = new ResizeObserver(() => { const w = view.clientWidth, h = view.clientHeight; renderer.setSize(w, h, false); cam.aspect = w / h; if (!camAnim) cam.fov = fovFor(CAMS[camKey][2]); cam.updateProjectionMatrix(); req(); });
  ro.observe(view);
  setVariant();
  return {setVariant, setIface};
})();
}
