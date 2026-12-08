#!/usr/bin/env node
// Relève le lavabo retenu dans la zone lavabo (option A ou B de sa page : vasque, plan, robinet, meuble du dessous) pour le
// reporter dans la maquette complète. La page de la zone construit ces pièces elle-même (modele/zone_lavabo/options.js) : on la
// fait tourner sans écran, on choisit l'option, et on relève les solides tels qu'elle les pose, tiroirs fermés.
// Sortie : sorties/v2/zones/lavabo/lavabo_retenu.json   Usage : node modele/lavabo_retenu.js [A|B]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const RACINE = path.resolve(__dirname, '..'), ZONE = path.join(RACINE, 'sorties', 'v2', 'zones', 'lavabo');
const option = process.argv[2] || 'A';
(async () => {
  const nav = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] });
  const pg = await nav.newPage({ viewport: { width: 1200, height: 900 } });
  await pg.route(/fonts\.googleapis|gstatic/, r => r.abort());
  await pg.goto('file://' + path.join(ZONE, 'index.html'));
  await pg.waitForFunction(() => typeof choisirOption === 'function' && typeof D !== 'undefined', null, { timeout: 60000 });
  const r = await pg.evaluate(k => {
    /* global choisirOption, lavEtat, D, LAV_OPTIONS, LAV_BUDGET, lavModele, lavDessousModele */
    lavEtat.ouverts = false; lavEtat.voirSiphon = false; lavEtat.recul = {}; choisirOption(k);
    const solides = D.solides.filter(o => o.lavabo).map(o => { const c = JSON.parse(JSON.stringify(o)); delete c.lavabo; delete c.dessous; return c; });
    return { option: k, config: LAV_OPTIONS[k], budget: LAV_BUDGET[k], modele: lavModele().nom, dessous: lavDessousModele().nom, texte: document.getElementById('lav-info') ? document.getElementById('lav-info').innerText : '', solides };
  }, option);
  fs.writeFileSync(path.join(ZONE, 'lavabo_retenu.json'), JSON.stringify(r));
  console.log(`option ${r.option} : ${r.modele} ; ${r.dessous} ; ${r.solides.length} solides ; ${r.budget}`);
  await nav.close();
})().catch(e => { console.error(e); process.exit(1); });
