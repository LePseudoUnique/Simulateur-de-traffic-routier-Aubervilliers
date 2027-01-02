/* Phases du plan de la page, calculées d'avance. usage : node phases_calcul.js donnees_page.json dossier_tirages sortie.json      environ 6 min sur 4 coeurs
   À relancer si les rues du plan, les trajets ou le moteur changent : sinon phases.py s'arrête (empreinte du plan).
   1. ordres en 2, 3 et 4 phases, pour les deux priorités : phases_ordre.js, 4 tirages, comparaison rapide (evalPlan), comme dans la page.
   2. effets de chaque phase : même calcul que les résultats publiés (situations.js), 5 tirages. */
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads'), fs = require('fs'), path = require('path'), H = __dirname, [, , DP, TI, OUT] = process.argv;
const ET = require('./etats.js'), OPT = require('./optim.js'), DOSE = require('./dosage.js'), RUES = require('./rues.js'), PHASES = require('./phases_ordre.js'),
  F = new Function(fs.readFileSync(path.join(H, 'moteur.js'), 'utf8') + ';return createTrafficEngine')(), d = JSON.parse(fs.readFileSync(DP, 'utf8')), net = ET.sim(d.sim, d.sim.situations.aujourdhui, null), su = d.dose.su, N = su.length,
  LR = RUES.liste(d.cat, net.edges, net.nodes), W = LR.map(r => (d.cat[r.i].struct ? 0 : r.l / 1000)), PLEIN = PHASES.cle(su.map((_, i) => i)), rues = e => (e ? e.split(',').map(i => su[+i]) : []);
const plan = e => { const l = rues(e), P = DOSE.plan(net, { ...d.dose, su: l.map(r => ({ n: r.n, l: r.l })) }, OPT, { su: l.length, fi: 0, v20: 0, brinsF: [] }); P.parts[0] = l.length / N; return P; };
if (!isMainThread) {
  const t = workerData.t, pc = (a, b) => 100 * (a / b - 1);
  const x = workerData.vite ? [null, ...d.tir.app][t] : t ? JSON.parse(fs.readFileSync(path.join(workerData.TI, `od_${t}.json`), 'utf8')) : null,
    M = F(x ? { ...net, od: x.od, params: { ...net.params, transit_equiv_units: +(+x.units).toFixed(4) } } : net, d.cat.length, { page: true }), km = {};
  net.edges.forEach(e => { if (e[13] >= 0 && e[11] & 8) km[e[13]] = e[4] / 1000; });
  const pet = z => d.petitesRues.reduce((s, i) => s + z.segFlow[i] * z.scaleMult * km[i], 0);
  let q0;
  parentPort.on('message', l => parentPort.postMessage(l.map(e => {
    if (workerData.vite) {
      q0 ??= M.evalPlan([], { reference: 1 }, 12).q;
      const r = e === 'ref' ? M.evalPlan([], { reference: 1 }, 12) : M.evalPlan(plan(e).brins, { regles: [], filtres: [], lent: [] }, 12), f = new Float64Array(d.cat.length);
      r.tot.forEach((v, i) => { const c = net.edges[i][13]; if (c >= 0) f[c] += v; });
      return { q: pc(r.q, q0), f: RUES.moyennes(LR, i => f[i]) };
    }
    if (e === PLEIN) { const v = d.variantes.liste.find(v => v.id === d.variantes.defaut); M.poserDose(1, null); M.poserPlan(1, v.brins, v.interdits); } else M.poserDose(1, plan(e));
    const { ev: a, refS0: r } = M.simulate(1, 'peak', [], false, false, false, net.params.wardrop_mode || 'symetrique', d.sim.niveaux_velo ? d.sim.niveaux_velo.actif : undefined);
    return { q: pc(a.vkmTrQuartiers, r.vkmTrQuartiers), vcom: pc(a.vehCommuneH, r.vehCommuneH), loc: pc(pet(a), pet(r)), int: pc(a.times[3], r.times[3]), a: RUES.moyennes(LR, i => a.segFlow[i] * a.scaleMult), r: RUES.moyennes(LR, i => r.segFlow[i] * r.scaleMult) };
  })));
} else (async () => {
  const t0 = Date.now(), lance = (n, vite) => Array.from({ length: n }, (_, t) => new Worker(__filename, { argv: process.argv.slice(2), workerData: { t, vite, TI: path.resolve(TI) } })),
    dem = (w, m) => new Promise((ok, ko) => { w.once('message', ok); w.once('error', ko); w.postMessage(m); }), moy = l => l.reduce((a, b) => a + b, 0) / l.length;
  let ws = lance(4, true);
  const memo = new Map(), ordres = { vois: {}, tot: {} }, detail = {}, etats = {}, voulus = new Set();
  for (const prio of ['vois', 'tot']) for (const n of [2, 3, 4]) {
    const r = await PHASES.chercher({ N, n, prio, W, memo, evalue: async l => { const R = await Promise.all(ws.map(w => dem(w, l))); return l.map((_, i) => ({ q: moy(R.map(x => x[i].q)), f: LR.map((_, k) => moy(R.map(x => x[i].f[k]))) })); } });
    ordres[prio][n] = r.ordre.map(l => l.map(i => su[i].n)); detail[prio + n] = { gene: +r.gene.toFixed(1), transit_apres_phase: r.q.map(x => +x.toFixed(1)) };
    let av = []; r.ordre.forEach(l => voulus.add(PHASES.cle((av = [...av, ...l]))));
    console.log(prio, n, 'phases', Math.round((Date.now() - t0) / 1000) + ' s', JSON.stringify(detail[prio + n]), ordres[prio][n].map(l => l.join(', ')).join(' | '));
  }
  ws.forEach(w => w.terminate());
  const L = [...voulus], T = [];
  for (const g of [[0, 1, 2], [3, 4]]) { ws = g.map(t => new Worker(__filename, { argv: process.argv.slice(2), workerData: { t, TI: path.resolve(TI) } })); T.push(...await Promise.all(ws.map(w => dem(w, L)))); ws.forEach(w => w.terminate()); }
  L.forEach((e, i) => {
    const X = T.map(t => t[i]), o = {};
    for (const q of ['q', 'loc', 'vcom', 'int']) { const a = X.map(x => x[q]), m = moy(a); o[q] = [+m.toFixed(2), +Math.sqrt(a.reduce((s, v) => s + (v - m) ** 2, 0) / (a.length - 1)).toFixed(2), a.filter(v => Math.sign(v) === Math.sign(m)).length / a.length]; }
    etats[rues(e).map(r => r.n).sort().join('|')] = { ...o, ...RUES.bilan(LR, X) };
  });
  const pub = d.sit.sit.aujourdhui.ind.pk['1'], f = etats[su.map(r => r.n).sort().join('|')];
  for (const q of ['q', 'vcom', 'int']) if (Math.abs(pub[q][0] - f[q][0]) > 0.05) throw Error(`plan complet, ${q} : ${f[q][0]} ici, ${pub[q][0]} dans les résultats publiés`);
  fs.writeFileSync(OUT, JSON.stringify({ n: 5, plan: JSON.stringify(su.map(r => [r.n, r.l])), detail, ordres, etats }, null, 1) + '\n');
  console.log(L.length, 'états mesurés,', Math.round((Date.now() - t0) / 1000), 's');
})().catch(e => { console.error(e); process.exit(1); });
