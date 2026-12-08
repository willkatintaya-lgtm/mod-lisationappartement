#!/usr/bin/env node
// Prépare le mobilier animé de la maquette à partir de la page « Lit-canapé hybride » (mobilier/source/lit-canape-hybride.html).
//
// La page d'origine calcule la position de chaque pièce d'après l'état des mécanismes (angle du lit, canapé sorti ou rentré,
// armoire sur son rail, abattant du bureau…) : ce calcul est repris tel quel dans la maquette (generer.py l'extrait du source).
// Ce script, lui, fournit les pièces elles-mêmes : chaque pièce est exportée une fois, à plat, sans position ni rotation ;
// la maquette les pose ensuite à chaque image d'après le calcul.
//
// Sorties : sorties/mobilier/pieces.json (glTF en un seul fichier : les pièces de l'armoire-lit, du canapé et du bureau,
//             plus la table Levante à sa place)
//           modele/moteur_mobilier.json (taille de chaque pièce à l'export, groupes, paramètres et repère de la page source)
// Usage : node modele/moteur_mobilier.js   (Playwright et Chromium requis)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), http = require('http'), os = require('os');

const RACINE = path.resolve(__dirname, '..');
const SOURCE = path.join(RACINE, 'mobilier', 'source', 'lit-canape-hybride.html');
const SORTIE = path.join(RACINE, 'sorties', 'mobilier');

function glbVersJson(glb) {
  const lgJson = glb.readUInt32LE(12), doc = JSON.parse(glb.subarray(20, 20 + lgJson).toString());
  const lgBin = glb.readUInt32LE(20 + lgJson), bin = glb.subarray(28 + lgJson, 28 + lgJson + lgBin);
  doc.buffers[0].uri = 'data:application/octet-stream;base64,' + bin.toString('base64');
  return JSON.stringify(doc);
}

(async () => {
  const ancre = 'const V = (x, y, z) => new THREE.Vector3(x, z, -y);';
  const src = fs.readFileSync(SOURCE, 'utf8');
  if (src.split(ancre).length !== 2) throw new Error('Point d’ancrage introuvable dans la page source');
  const dossier = fs.mkdtempSync(path.join(os.tmpdir(), 'moteur-'));
  // accès aux objets de la page ; rien d'autre n'est modifié. poser() met la page dans un état donné, sans animation.
  fs.writeFileSync(path.join(dossier, 'page.html'), src.replace(ancre, ancre +
    '\nwindow.__fus = () => ({THREE, scene, levRoot, LVP, p, parts, derive, MODES, get meshes() { return meshes; }, groupOf,' +
    ' poser(e, bureau) { st = {...st, ...e}; tg = {...st}; deskAng = deskTg = bureau || 0; sync(); return parts(p, {...st, desk: deskAng, desk2: desk2Ang, table: {H: tabSt.H, gap: tabSt.gap}}); }});' +
    '\nwindow.__placer = o => { Object.assign(p, o); applyParams(); };' +
    "\nimport('three/addons/exporters/GLTFExporter.js').then(m => { window.__GLTFExporter = m.GLTFExporter; });"));
  const serveur = http.createServer((q, r) => { r.setHeader('Content-Type', 'text/html; charset=utf-8'); r.end(fs.readFileSync(path.join(dossier, 'page.html'))); }).listen(0);
  const nav = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await nav.newPage({ viewport: { width: 1400, height: 900 } });
  await pg.goto(`http://localhost:${serveur.address().port}/`);
  await pg.waitForFunction(() => window.__fus && window.__GLTFExporter, null, { timeout: 60000 });
  await pg.waitForTimeout(2500);
  // emplacements arrêtés par le propriétaire (modele/mobilier_place.json) : ils remplacent ceux de la page d'origine
  { const place = JSON.parse(fs.readFileSync(path.join(RACINE, 'modele', 'mobilier_place.json'), 'utf8')); delete place._;
    await pg.evaluate(o => window.__placer(o), place); await pg.waitForTimeout(1500); }

  const r = await pg.evaluate(async () => {
    const f = window.__fus(), T = f.THREE, d = f.derive(f.p), M = f.MODES(d);
    const GROUPES = ['meuble', 'lit', 'canape', 'meca', 'mur', 'bureau', 'bureau_vis'];
    // états visités pour rencontrer toutes les pièces : les trois modes, puis des états intermédiaires et les mécanismes ouverts
    const etats = [[M.salon, 0], [M.repas, 0], [M.nuit, 0], [{ ...M.repas, theta: 45 }, 45], [{ ...M.salon, back: 0.5, flap: 0.5 }, 90], [{ ...M.repas, roll: 1 }, 0]];
    const racine = new T.Group(); racine.name = 'pieces';
    const tailles = {}, groupes = {}, variables = {};
    for (const [e, bureau] of etats) {
      const R = f.poser(e, bureau);
      for (const q of R.parts) {
        if (!GROUPES.includes(q.group)) continue;
        if (tailles[q.name]) { if (tailles[q.name].some((v, i) => Math.abs(v - q.size[i]) > 0.26)) variables[q.name] = true; continue; }   // taille qui change avec l'état
        const e2 = f.meshes[q.name]; if (!e2) continue;
        const c = e2.obj.clone(true); c.name = q.name; c.position.set(0, 0, 0); c.rotation.set(0, 0, 0); c.visible = true;
        c.traverse(o => { o.userData = {}; o.visible = true; });
        racine.add(c); tailles[q.name] = q.size.slice(); groupes[q.name] = q.group;
      }
    }
    f.poser(M.salon, 0);
    if (f.levRoot.visible) {   // la table : ses pièces sont nommées, la maquette les repose d'après la hauteur et les rallonges (levApply de la page)
      const c = f.levRoot.clone(true); c.name = 'table_levante'; c.traverse(o => { o.userData = {}; });
      const noms = ['lvH0', 'lvH1', 'lvLeaf0', 'lvLeaf1', 'lvRail0', 'lvRail1', 'lvFrame', 'lvCol', 'lvRod', 'lvRing'];
      for (let i = 0; i < 4; i++) noms.push(`lvLeg${i}_t`, `lvLeg${i}_c1`, `lvLeg${i}_c2`, `lvLeg${i}_w`);
      if (c.children.length !== noms.length) throw new Error('Table Levante : ' + c.children.length + ' pièces au lieu de ' + noms.length);
      c.children.forEach((o, i) => { o.name = noms[i]; });
      racine.add(c);
    }
    racine.traverse(o => { if ([...o.position.toArray(), ...o.scale.toArray(), ...o.quaternion.toArray()].some(v => !Number.isFinite(v))) o.visible = false; });
    // même repère que extraire_mobilier.js : demi-tour, cm → m, coin fenêtre en x = 0
    const env = new T.Group(); env.name = 'mobilier'; env.rotation.y = Math.PI; env.scale.setScalar(0.01); env.position.set(d.wallR / 100, 0, -f.p.roomD / 100); env.add(racine);
    const ab = await new window.__GLTFExporter().parseAsync(env, { binary: true, onlyVisible: true, maxTextureSize: 1024 });
    let s = ''; const u = new Uint8Array(ab); for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
    const table = f.levRoot.visible ? f.levRoot.position.toArray() : null;
    return { glb: btoa(s), lvp: f.LVP, tailles, groupes, variables: Object.keys(variables), p: JSON.parse(JSON.stringify(f.p)), repere: { wallR: d.wallR, roomD: f.p.roomD }, table,
             rail: { course: d.railTravel, positions: d.positions, noms: d.posNames } };
  });
  fs.mkdirSync(SORTIE, { recursive: true });
  const glb = Buffer.from(r.glb, 'base64');
  fs.writeFileSync(path.join(SORTIE, 'pieces.json'), glbVersJson(glb));
  delete r.glb;
  fs.writeFileSync(path.join(RACINE, 'modele', 'moteur_mobilier.json'), JSON.stringify(r, null, 1));
  console.log(`${Object.keys(r.tailles).length} pièces (${r.variables.length} de taille variable : ${r.variables.join(', ')}) ; pieces.json ${(glb.length / 1e6).toFixed(1)} Mo ; rail ${JSON.stringify(r.rail)}`);
  await nav.close(); serveur.close(); fs.rmSync(dossier, { recursive: true, force: true });
})().catch(e => { console.error(e); process.exit(1); });
