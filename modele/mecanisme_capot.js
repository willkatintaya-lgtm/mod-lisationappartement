#!/usr/bin/env node
// Reprend le capot pliant du mini-four et sa table, avec leur mouvement, depuis la page de la kitchenette
// (sorties/v2/zones/kitchenette/kitchenette.html, écrite par modele/zone_kitchenette.py d'après la page de travail du propriétaire).
//
// La page tourne dans un navigateur sans écran. Le meuble retenu (variante « pliant ») est exporté une fois, avec toute sa
// hiérarchie de pièces ; puis chaque mécanisme est joué pas à pas et la position de chaque pièce qui bouge est enregistrée.
// La maquette rejoue ces positions : c'est exactement le mouvement de la page d'origine.
//
// Sorties, dans sorties/v2/mecanismes/ :
//   capot.json         le meuble (glTF en un seul fichier), dans le repère de la page d'origine, en cm
//   capot_pistes.json  le repère pour le poser dans l'appartement, les pièces cachées au repos, et une piste par mécanisme :
//                      pour chaque pièce qui bouge, sa position, sa rotation et sa taille à chaque pas (0 = fermé, 1 = ouvert)
// Usage : node modele/mecanisme_capot.js   (Playwright et Chromium requis ; la page charge three.js depuis internet)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), http = require('http');

const RACINE = path.resolve(__dirname, '..');
const SOURCE = path.join(RACINE, 'sorties', 'v2', 'zones', 'kitchenette');
const SORTIE = path.join(RACINE, 'sorties', 'v2', 'mecanismes');

function glbVersJson(glb) {
  const lgJson = glb.readUInt32LE(12), doc = JSON.parse(glb.subarray(20, 20 + lgJson).toString());
  const lgBin = glb.readUInt32LE(20 + lgJson), bin = glb.subarray(28 + lgJson, 28 + lgJson + lgBin);
  doc.buffers[0].uri = 'data:application/octet-stream;base64,' + bin.toString('base64');
  return JSON.stringify(doc);
}

(async () => {
  const types = { '.html': 'text/html; charset=utf-8', '.jpg': 'image/jpeg', '.png': 'image/png' };
  const serveur = http.createServer((q, r) => {
    const f = path.join(SOURCE, decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/, '') || 'kitchenette.html');
    if (!f.startsWith(SOURCE) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; return r.end(); }
    r.setHeader('Content-Type', types[path.extname(f)] || 'application/octet-stream');
    if (!f.endsWith('kitchenette.html')) return r.end(fs.readFileSync(f));
    // copie de la page avec un point d'accès à ses objets (rien d'autre n'est modifié)
    const ancre = 'window.__k={', src = fs.readFileSync(f, 'utf8');
    if (src.split(ancre).length !== 2) throw new Error('Point d’ancrage introuvable dans la page de la kitchenette');
    // sans les trous d'aération des joues du meuble du four (retirés à la demande du propriétaire)
    if (src.split('vents:true').length !== 2) throw new Error('Option des trous d’aération introuvable dans la page de la kitchenette');
    r.end(src.replace('vents:true', 'vents:false').replace(ancre, 'window.__m={G,RD,CAPS,poseCaps,pose,set s(v){s=v},set goal(v){goal=v}};' + ancre));
  }).listen(0);
  const nav = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await nav.newPage({ viewport: { width: 1200, height: 900 } });
  await pg.goto(`http://localhost:${serveur.address().port}/kitchenette.html`);
  await pg.waitForFunction(() => window.__k && window.__m && window.THREE, null, { timeout: 60000 });
  await pg.addScriptTag({ url: 'https://cdn.jsdelivr.net/npm/three@0.147.0/examples/js/exporters/GLTFExporter.js' });
  await pg.waitForFunction(() => THREE.GLTFExporter, null, { timeout: 60000 });
  await pg.waitForTimeout(800);

  const r = await pg.evaluate(async () => {
    const m = window.__m, { G, RD, poseCaps, pose } = m;
    window.__k.show('pliant');
    const racine = G.pliant;
    // repos : capot fermé, table repliée (dans la page : s = 1 table repliée, RD.f = 0 capot fermé)
    RD.f = RD.goal = 0; poseCaps(); m.s = m.goal = 1; pose(); racine.updateMatrixWorld(true);
    // hors du meuble : le morceau de plafond dessiné avec lui
    const boite = new THREE.Box3();
    for (const o of racine.children.slice()) { boite.setFromObject(o); if (boite.min.y >= 255) racine.remove(o); }
    let i = 0; racine.traverse(o => { o.name = 'n' + (i++); });
    const lire = () => { const e = {}; racine.traverse(o => { e[o.name] = [o.visible ? 1 : 0, ...o.position.toArray(), ...o.quaternion.toArray(), ...o.scale.toArray()].map(v => Math.round(v * 1e4) / 1e4); }); return e; };
    const repos = lire();
    const piste = (regler, n) => {   // les pièces qui changent, à chaque pas
      const pas = []; for (let k = 0; k < n; k++) { regler(k / (n - 1)); racine.updateMatrixWorld(true); pas.push(lire()); }
      const noeuds = {};
      for (const nom in repos) if (pas.some(e => e[nom].some((v, j) => Math.abs(v - pas[0][nom][j]) > 1e-4))) noeuds[nom] = pas.map(e => e[nom]);
      return { n, noeuds };
    };
    const capot = piste(t => { RD.f = t; poseCaps(); }, 49);
    RD.f = 0; poseCaps();
    const table = piste(t => { m.s = m.goal = 1 - t; pose(); }, 31);
    m.s = m.goal = 1; pose(); racine.updateMatrixWorld(true);
    // export : une copie sans les données internes de la page ; tout est exporté, la visibilité est rétablie par la maquette
    // rôle de chaque pièce, pour les couleurs et le pointage dans la maquette : la table (tout ce qui tourne avec elle), le panneau mural, le reste (meuble du four)
    const roles = {}, sousTable = new Set();
    for (const nom in table.noeuds) { const o = racine.getObjectByName(nom); if (o) o.traverse(c => sousTable.add(c.name)); }
    racine.traverse(o => {
      if (!o.isMesh) return;
      boite.setFromObject(o); const t = boite.getSize(new THREE.Vector3());
      roles[o.name] = sousTable.has(o.name) ? 'table' : (t.z < 2.6 && t.x > 60 && t.y > 100) ? 'panneau' : (boite.max.y < 92 && boite.min.y > 60) ? 'table' : 'four';
    });
    const copie = racine.clone(true); copie.traverse(o => { o.userData = roles[o.name] ? { role: roles[o.name] } : {}; });
    const caches = []; racine.traverse(o => { if (!o.visible) caches.push(o.name); });
    copie.traverse(o => { o.visible = true; });
    const ab = await new Promise((ok, ko) => new THREE.GLTFExporter().parse(copie, ok, ko, { binary: true, onlyVisible: false }));
    let b = ''; const u = new Uint8Array(ab); for (let k = 0; k < u.length; k += 0x8000) b += String.fromCharCode.apply(null, u.subarray(k, k + 0x8000));
    boite.setFromObject(racine);
    return { glb: btoa(b), caches, pistes: { capot, table }, boite: [boite.min.toArray(), boite.max.toArray()], pieces: i };
  });
  fs.mkdirSync(SORTIE, { recursive: true });
  const glb = Buffer.from(r.glb, 'base64');
  fs.writeFileSync(path.join(SORTIE, 'capot.json'), glbVersJson(glb));
  // repère de la page d'origine (zone_kitchenette.py) : x le long du mur, y vers le haut, z depuis le mur ; ici y = 127,25 − x, X = 375 − z
  const meta = { source: 'sorties/v2/zones/kitchenette/kitchenette.html', racine: 'n0', repere: { x0: 375, y0: 127.25 }, caches: r.caches, pistes: r.pistes };
  fs.writeFileSync(path.join(SORTIE, 'capot_pistes.json'), JSON.stringify(meta));
  console.log(`${r.pieces} pièces, ${Object.keys(r.pistes.capot.noeuds).length} bougent avec le capot, ${Object.keys(r.pistes.table.noeuds).length} avec la table ; ` +
    `encombrement (page) ${JSON.stringify(r.boite.map(v => v.map(x => Math.round(x * 10) / 10)))} ; capot.json ${(glb.length / 1e3).toFixed(0)} ko, pistes ${(JSON.stringify(meta).length / 1e3).toFixed(0)} ko`);
  await nav.close(); serveur.close();
})().catch(e => { console.error(e); process.exit(1); });
