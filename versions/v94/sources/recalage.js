/* Part de transit et comptages (v93). Refait le réglage des trajets de transit pour plusieurs parts de transit imposées, puis compare chaque réglage aux comptages.
   node recalage.js donnees_page.json moteur.js dossier_tirages sortie.json [dossier_poids]     (poids présents dans le dossier : ils sont relus ; vider le dossier pour refaire le réglage)
   Part de transit = voitures qui traversent au moins 200 m de rues de la ville sans s'y arrêter / (ces voitures + trajets locaux), ville rouverte, heure de pointe.
   Les trajets locaux ne bougent pas : même nombre, mêmes origines, mêmes destinations. Seul le transit est ajusté (chaque couple entre ×0,5 et ×2, puis total fixé pour tenir la part imposée).
   Une part imposée est une hypothèse, pas une mesure.
   Le test « axe caché » n'est pas refait ici : il faudrait repartir des trajets d'avant réglage (étude Python). Partir des trajets publiés, déjà réglés sur ces axes, donnerait un résultat trop flatteur. */
const fs = require('fs'), { Worker, isMainThread, parentPort, workerData: w } = require('worker_threads'), ET = require('./etats.js');
const [, , DON, MOT, TIR, OUT, POIDS] = process.argv, L = f => JSON.parse(fs.readFileSync(f)), TOURS = 12;
const geh = (m, c) => (m + c ? Math.sqrt((2 * (m - c) ** 2) / (m + c)) : 0), med = a => { a = [...a].sort((x, y) => x - y); const n = a.length; return n ? (a[(n - 1) >> 1] + a[n >> 1]) / 2 : null; };
const stat = l => (l.length ? { n: l.length, obs: l.reduce((s, p) => s + p[0], 0), mod: l.reduce((s, p) => s + p[1], 0), geh_med: med(l.map(p => geh(p[1], p[0]))), geh5: l.filter(p => geh(p[1], p[0]) < 5).length, abs_med: med(l.map(p => Math.abs(p[1] - p[0]))), rel_med: med(l.map(p => Math.abs(p[1] / p[0] - 1) * 100)) } : null);
if (isMainThread) {
  /* deux familles. Locaux inchangés : le total des voitures augmente avec la part de transit. Total inchangé (« t ») : les trajets locaux sont réduits d'autant, ce qui revient à dire que l'estimation tirée de l'INSEE est trop haute. */
  const J = []; for (const [part, tot] of [[null, 0], [0.3, 0], [0.5, 0], [0.7, 0], [0.3, 1], [0.5, 1], [0.7, 1]]) for (let t = 0; t < 5; t++) J.push({ part, tot, t });
  const R = []; let k = 0; const t0 = Date.now();
  const go = () => { const j = J[k++]; if (!j) return; new Worker(__filename, { argv: process.argv.slice(2), workerData: j }).on('message', m => {
    const { poids, ...r } = m; R.push(r);
    if (poids && POIDS) fs.writeFileSync(`${POIDS}/t${Math.round(100 * j.part)}${j.tot ? 't' : ''}_${j.t}.json`, JSON.stringify(poids));
    console.log(J.length - R.length, Math.round((Date.now() - t0) / 1e3) + ' s', JSON.stringify(j), 'part', r.part_obtenue.toFixed(3), 'calage', r.reg && `${r.reg.geh_med.toFixed(1)} ${r.reg.geh5}/${r.reg.n} ×${(r.reg.mod / r.reg.obs).toFixed(2)}`, 'autres', r.val && `${r.val.geh_med.toFixed(1)} ${r.val.geh5}/${r.val.n} ×${(r.val.mod / r.val.obs).toFixed(2)}`, 'portes', r.portes.map(x => x.toFixed(0)).join('/'));
    if (R.length === J.length) fs.writeFileSync(OUT, JSON.stringify(R)); else go(); }).on('error', e => { throw e; }); };
  for (let i = 0; i < 4; i++) go();
} else {
  const d = L(DON), S0 = d.sim, o = L(TIR + '/od_' + w.t + '.json'), P = d.notes.points;
  S0.od = o.od; S0.params.transit_equiv_units = +(+o.units).toFixed(4);
  const poids0 = S0.od.transit_pur.map(x => x[6]), marque = new Int32Array(S0.edges.length); P.forEach((p, i) => { if (!marque[p.e]) marque[p.e] = i + 1; });
  const util = P.filter(p => p.reg);
  const passe = it => { S0.params.bpr_iters = it; const M = new Function(fs.readFileSync(MOT, 'utf8') + ';return createTrafficEngine')()(ET.sim(S0, S0.situations.rouverte, null), d.cat.length, { page: true }), C = M.etatCoeur; return C.evaluateCore(C.etat(0), 'peak', [0, 0, 0, 0], false, false, null, null, undefined, marque); };
  const part = ev => { let x = 0, l = 0; const c = ev.couples; for (let i = 0; i < c.p.length; i++) if (i < c.deb[1]) x += c.p[i] * c.x[i]; else l += c.p[i]; return x / (x + l); };
  const poids = poids0.slice(); let units = S0.params.transit_equiv_units, ev = passe(20);
  const pa0 = part(ev); let locf = 1; /* part du réglage publié */
  if (w.tot) { locf = (1 - w.part) / (1 - pa0); S0.params.local_ref_equiv_units *= locf; ev = passe(20); }
  /* poids déjà calculés : on ne refait que la mesure, à 50 étapes comme les résultats publiés */
  const deja = w.part && POIDS && `${POIDS}/t${Math.round(100 * w.part)}${w.tot ? 't' : ''}_${w.t}.json`;
  if (deja && fs.existsSync(deja)) { const z = L(deja); poids.splice(0, poids.length, ...z.w); units = z.units; S0.params.transit_equiv_units = units; S0.od.transit_pur.forEach((x, i) => { x[6] = poids[i]; }); }
  else if (w.part) for (let k = 0; k < TOURS; k++) {
    const F = p => ev.usageEdges[p.e] * ev.scaleMult, a = ev.couples.a;
    /* un tour : chaque couple suit l'écart moyen aux points qu'il emprunte (comptage réel : poids 3, étude Systra : poids 1), comme dans le réglage d'origine */
    for (let i = 0; i < poids.length; i++) {
      let s = 0, q = 0; for (const p of util) { const u = a[i * (ev.couples.a.length / ev.couples.p.length) + marque[p.e] - 1] || 0; if (u > 0) { const z = (p.nat === 'compte' ? 3 : 1) * u; s += z * Math.log(Math.min(4, Math.max(0.25, p.obs / Math.max(1, F(p))))); q += z; } }
      if (q > 0) poids[i] = Math.min(2 * poids0[i], Math.max(0.5 * poids0[i], poids[i] * Math.exp((0.6 * s) / q)));
    }
    const pa = part(ev), cible = w.part;
    units *= Math.max(0.5, Math.min(2.5, (cible / (1 - cible)) / (pa / (1 - pa)))); S0.params.transit_equiv_units = units;
    S0.od.transit_pur.forEach((x, i) => { x[6] = poids[i]; });
    ev = passe(k > TOURS - 3 ? 40 : 20);
  }
  ev = passe(50);
  const F = p => [p.obs, ev.usageEdges[p.e] * ev.scaleMult], g = l => stat(l.map(F)), somme = a => a.reduce((x, y) => x + y, 0);
  const cat = {}; P.forEach(p => { const c = d.cat[p.cat].struct ? 'axes' : 'autres rues'; (cat[c] = cat[c] || []).push(p); });
  parentPort.postMessage({ ...w, part_obtenue: part(ev), units, conv: ev.conv, reg: g(util), val: g(P.filter(p => !p.reg)), compte: g(P.filter(p => p.nat === 'compte')), cat: Object.fromEntries(Object.entries(cat).map(([k, l]) => [k, g(l)])), portes: [somme(ev.gateInH), somme(ev.gateOutH)], q: ev.vkmTrQuartiers, veh: ev.vehCommuneH, vkm: ev.vehKmUrbainH,
    loc_facteur: locf, points: w.t === 0 ? P.map(p => [p.id, Math.round(F(p)[1])]) : null, poids: w.part ? { units, loc: locf, w: poids.map(x => +x.toFixed(6)) } : null });
}
