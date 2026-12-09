// Relève, dans la page de la variante, l'encombrement des objets qui bougent (armoire-lit, canapé, table basse, bureau, meuble du
// four, réfrigérateur, portes), pour chaque configuration du mobilier. Blender s'en sert comme écrans quand il calcule l'occlusion
// des murs et des sols (modele/rendu_blender.py --occlusion) : ainsi l'ombrage sous et derrière les meubles suit la configuration.
// Usage : node modele/occulteurs.js [adresse de la page servie en local] → modele/occulteurs_v2.json (boîtes en cm, repère du plan)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const url = process.argv[2] || 'http://localhost:8772/index.html';
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  await p.goto(url);
  await p.waitForFunction(() => typeof ANIM !== 'undefined' && ANIM && ANIM.pret && MECA.pret && OBJ.frigo.pret && PORTES.filter(q => q.objet).length === 2, null, { timeout: 180000 });
  const sortie = await p.evaluate(() => {
    const boites = racines => { const L = []; for (const g of racines) { g.updateMatrixWorld(true); g.traverse(o => {
      if (!o.isMesh || !visibleDansScene(o) || [].concat(o.material)[0].transparent) return;
      const bx = new THREE.Box3().setFromObject(o), c = v => +(v * 100).toFixed(1);
      if (bx.isEmpty()) return;
      L.push([c(bx.min.x), c(-bx.max.z), c(bx.min.y), c(bx.max.x), c(-bx.min.z), c(bx.max.y)]); }); } return L; };
    const S = { fixes: boites([MECA.g, gFrigo, gPortesObj]), jeux: {} };
    for (const c of CONFIGS) { poserMob(c.mobilier); poserAnim(); S.jeux[c.cle] = boites([gAnim]); }
    return S;
  });
  fs.writeFileSync(path.join(__dirname, 'occulteurs_v2.json'), JSON.stringify(sortie));
  console.log('fixes', sortie.fixes.length, Object.entries(sortie.jeux).map(([k, v]) => k + ' ' + v.length).join(', '));
  await b.close();
})();
