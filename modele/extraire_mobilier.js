#!/usr/bin/env node
// Extrait les meubles de la page « Lit-canapé hybride » (mobilier/source/lit-canape-hybride.html) :
// la page tourne dans un navigateur sans écran, ses meubles sont exportés en glTF, déjà replacés dans le repère de
// l'appartement (x = 0 au mur de la fenêtre, y = 0 au mur du radiateur, en mètres), avec leurs boîtes d'encombrement.
//
// Sorties : sorties/mobilier/*.glb (et .json, la même chose en un seul fichier texte, pour la page publiée)
//           modele/mobilier_boites.json (encombrements, en cm, dans le repère de la page source)
// Usage : node modele/extraire_mobilier.js   (Playwright et Chromium requis)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), http = require('http'), os = require('os');

const RACINE = path.resolve(__dirname, '..');
const SOURCE = path.join(RACINE, 'mobilier', 'source', 'lit-canape-hybride.html');
const SORTIE = path.join(RACINE, 'sorties', 'mobilier');

function glbVersJson(glb) {   // glTF en un seul fichier JSON (données en base64) : servi par la page publiée
  const lgJson = glb.readUInt32LE(12), doc = JSON.parse(glb.subarray(20, 20 + lgJson).toString());
  const lgBin = glb.readUInt32LE(20 + lgJson), bin = glb.subarray(28 + lgJson, 28 + lgJson + lgBin);
  doc.buffers[0].uri = 'data:application/octet-stream;base64,' + bin.toString('base64');
  return JSON.stringify(doc);
}

(async () => {
  // copie de la page avec un point d'accès aux objets 3D (rien d'autre n'est modifié)
  const ancre = 'const V = (x, y, z) => new THREE.Vector3(x, z, -y);';
  const src = fs.readFileSync(SOURCE, 'utf8');
  if (src.split(ancre).length !== 2) throw new Error('Point d’ancrage introuvable dans la page source');
  const dossier = fs.mkdtempSync(path.join(os.tmpdir(), 'mobilier-'));
  fs.writeFileSync(path.join(dossier, 'page.html'), src.replace(ancre, ancre +
    '\nwindow.__fus = () => ({THREE, scene, meshes, groupOf, levRoot, WS, p, st, tg, parts, bounds, derive, deskAng, desk2Ang, tabSt});' +
    '\nwindow.__placer = o => { Object.assign(p, o); applyParams(); };' +
    "\nimport('three/addons/exporters/GLTFExporter.js').then(m => { window.__GLTFExporter = m.GLTFExporter; });"));
  const serveur = http.createServer((q, r) => { r.setHeader('Content-Type', 'text/html; charset=utf-8'); r.end(fs.readFileSync(path.join(dossier, 'page.html'))); }).listen(0);
  const port = serveur.address().port;

  const nav = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await nav.newPage({ viewport: { width: 1400, height: 900 } });
  await pg.goto(`http://localhost:${port}/`);
  await pg.waitForFunction(() => window.__fus && window.__GLTFExporter, null, { timeout: 60000 });
  await pg.waitForTimeout(1500);
  // emplacements arrêtés par le propriétaire (modele/mobilier_place.json) : ils remplacent ceux de la page d'origine
  { const place = JSON.parse(fs.readFileSync(path.join(RACINE, 'modele', 'mobilier_place.json'), 'utf8')); delete place._;
    await pg.evaluate(o => window.__placer(o), place); await pg.waitForTimeout(1500); }
  const cliquer = sel => pg.evaluate(s => document.querySelector(s).click(), sel);   // boutons parfois dans un onglet masqué
  const attendre = async () => { await pg.waitForFunction(() => { const f = window.__fus(); return JSON.stringify(f.st) === JSON.stringify(f.tg); }, null, { timeout: 30000 }).catch(() => {}); await pg.waitForTimeout(3000); };
  // choix actés : table de cuisine rabattable sur le petit mur (le reste est actif par défaut dans la page)
  if (!(await pg.evaluate(() => window.__fus().p.desk2))) await cliquer('[data-chip="desk2"]');
  await pg.waitForTimeout(800);

  const exporter = (quoi, nom) => pg.evaluate(async ([quoi, nom]) => {
    const f = window.__fus(), T = f.THREE, d = f.derive(f.p);
    f.scene.traverse(o => { o.userData = {}; });   // les liens internes de la page (sélection, ouverture) ne s'exportent pas
    // les doublures des niches sont vues de l'intérieur (face arrière) : glTF ne connaît pas ce réglage, on retourne leurs faces
    f.scene.traverse(o => {
      if (!o.isMesh || !o.material || o.material.side !== T.BackSide || o.userData.retourne) return;
      const g = o.geometry.clone(), idx = g.index, nrm = g.attributes.normal;
      // la face côté pièce (z local maximal) est l'ouverture de la niche : on la supprime, sinon elle la ferme
      if (idx) { const pos = g.attributes.position, zmax = Math.max(...Array.from({ length: pos.count }, (_, i) => pos.getZ(i))), garde = [];
        for (let i = 0; i < idx.count; i += 3) { const t = [idx.getX(i), idx.getX(i + 1), idx.getX(i + 2)];
          if (!t.every(k => Math.abs(pos.getZ(k) - zmax) < 1e-6)) garde.push(t[0], t[2], t[1]); }   // ordre inversé : faces tournées vers l'intérieur
        g.setIndex(garde); }
      if (nrm) for (let i = 0; i < nrm.count; i++) nrm.setXYZ(i, -nrm.getX(i), -nrm.getY(i), -nrm.getZ(i));
      o.geometry = g; o.material = o.material.clone(); o.material.side = T.FrontSide; o.userData.retourne = true;
    });
    const R = f.parts(f.p, { ...f.st, desk: f.deskAng, desk2: f.desk2Ang, table: { H: f.tabSt.H, gap: f.tabSt.gap } });
    const mobile = ['meuble', 'lit', 'canape', 'meca', 'mur'];
    const garder = q => quoi === 'mobile' ? mobile.includes(q.group) : !mobile.includes(q.group) && !['tablette', 'radiateur'].includes(q.group);
    const boites = R.parts.filter(garder).map(q => { const b = f.bounds([q]); return { nom: q.name, groupe: q.group, lo: b.lo, hi: b.hi }; });
    const racine = new T.Group(); racine.name = nom;
    for (const [n, e] of Object.entries(f.meshes)) {
      if (!e.obj.visible) continue;
      const g = f.groupOf[n] || '', c = e.obj.clone(true); c.name = n;
      if (quoi === 'mobile' ? mobile.includes(g) : g.startsWith('bureau')) racine.add(c);
    }
    if (quoi === 'fixe') for (const [k, o] of [['table_levante', f.levRoot], ['rangement_mural', f.WS.root], ['rangement_mural_retour', f.WS.xroot]]) if (o.visible) { const c = o.clone(true); c.name = k; racine.add(c); }
    // pièces sans position valide (allonges de table rangées) : écartées, sinon les logiciels refusent le fichier
    racine.traverse(o => { if ([...o.position.toArray(), ...o.scale.toArray(), ...o.quaternion.toArray()].some(v => !Number.isFinite(v))) o.visible = false; });
    // repère de l'appartement : demi-tour (le mur de l'armoire devient y = 284, le coin fenêtre x = 0), cm → m
    const env = new T.Group(); env.name = nom; env.rotation.y = Math.PI; env.scale.setScalar(0.01); env.position.set(d.wallR / 100, 0, -f.p.roomD / 100); env.add(racine);
    const ab = await new window.__GLTFExporter().parseAsync(env, { binary: true, onlyVisible: true, maxTextureSize: 1024 });
    let s = ''; const u = new Uint8Array(ab); for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
    return { glb: btoa(s), boites, wallR: d.wallR, roomD: f.p.roomD, st: { ...f.st } };
  }, [quoi, nom]);

  fs.mkdirSync(SORTIE, { recursive: true });
  const ecrire = (nom, r) => { const b = Buffer.from(r.glb, 'base64'); fs.writeFileSync(path.join(SORTIE, nom + '.glb'), b); fs.writeFileSync(path.join(SORTIE, nom + '.json'), glbVersJson(b)); };
  const res = { source: 'mobilier/source/lit-canape-hybride.html', repere: null, modes: {}, fixes: {} };
  for (const m of ['salon', 'repas', 'nuit']) {
    await cliquer(`[data-m="${m}"]`); await attendre();
    const r = await exporter('mobile', 'armoire_lit_' + m); ecrire('armoire_lit_' + m, r);
    res.modes[m] = r.boites; res.repere = { wallR: r.wallR, roomD: r.roomD };
    console.log(`armoire-lit, mode ${m} : ${r.boites.length} pièces`);
  }
  await cliquer('[data-m="salon"]'); await attendre();
  let r = await exporter('fixe', 'meubles_fermes'); ecrire('meubles_fermes', r); res.fixes.fermes = r.boites;
  console.log(`rangement, bureaux, table, fermés : ${r.boites.length} pièces`);
  await cliquer('#wsAll'); await cliquer('[data-do="90"]'); await cliquer('[data-d2o="90"]'); await attendre(); await pg.waitForTimeout(2000);
  r = await exporter('fixe', 'meubles_ouverts'); ecrire('meubles_ouverts', r); res.fixes.ouverts = r.boites;
  console.log(`rangement, bureaux, table, ouverts : ${r.boites.length} pièces`);
  fs.writeFileSync(path.join(RACINE, 'modele', 'mobilier_boites.json'), JSON.stringify(res, null, 1));
  await nav.close(); serveur.close(); fs.rmSync(dossier, { recursive: true, force: true });
})().catch(e => { console.error(e); process.exit(1); });
