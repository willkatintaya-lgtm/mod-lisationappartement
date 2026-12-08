// =================================================================== chauffage : sèche-serviettes (A) ou radiateur (B)
// Les deux jeux de solides viennent de Z.chauffage (modele/zone_lavabo.py) ; la scène part de l'option A.
const CH = Z.chauffage;
let chChoix = "A";
try { const v = localStorage.getItem("lavabo-chauffage"); if (v === "A" || v === "B") chChoix = v; } catch (e) {}
function poserChauffage(k, reconstruire) {
  chChoix = k;
  for (let i = D.solides.length - 1; i >= 0; i--) if (D.solides[i].chauffage) D.solides.splice(i, 1);
  for (let i = OBST_BASE.length - 1; i >= 0; i--) if (OBST_BASE[i].chauffage) OBST_BASE.splice(i, 1);
  D.solides.push(...CH[k].solides); OBST_BASE.push(...CH[k].solides);
  ["A", "B"].forEach(c => $("ch-" + c).setAttribute("aria-pressed", String(c === k)));
  $("ch-info").innerHTML = `<span><b>${CH[k].titre}</b> · ${CH[k].sous}</span><span>${CH[k].texte}</span><span class="sous">${CH[k].prix}</span>`;
  try { localStorage.setItem("lavabo-chauffage", k); } catch (e) {}
  if (reconstruire) { construireFixe(); OBSTACLES = OBST_BASE.concat(boitesMobilier(), boitesAgencement(), boitesPortes()); dessinerMeubles(); }
}
if (CH) {
  ["A", "B"].forEach(k => { $("ch-" + k + "-sous").textContent = CH[k].sous; $("ch-" + k).onclick = () => poserChauffage(k, true); });
  poserChauffage(chChoix, false);
} else $("bloc-chauffage").hidden = true;
