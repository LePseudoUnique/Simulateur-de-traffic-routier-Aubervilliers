/* Contrôle des cas publiés sur les 12 autres tirages de trajets (v84). Les chiffres de la page viennent des tirages 0 à 4 ; ce programme refait les mêmes cas sur les 17 et garde les tirages 5 à 16 pour vérifier.
   node controle_tirages.js donnees_page.json moteur.js dossier_tirages plan2/rend.json controle_tirages.json [travailleurs]
   À relancer après un changement de rue, de plan ou de trafic. Sinon construire.sh le signale et la page n'affiche plus le contrôle. */
const fs = require('fs'), { Worker, isMainThread, parentPort, workerData: w } = require('worker_threads'), ET = require('./etats.js'), CA = require('./cas.js');
const [, , D, E, O, REN, OUT, NW] = process.argv, L = f => JSON.parse(fs.readFileSync(f)), N = 17;
if (isMainThread) {
  const d = L(D), file = [], sit = {}, t0 = Date.now();
  for (let t = 0; t < N; t++) for (const k of Object.keys(d.sim.situations)) for (const eq of CA.reseaux(d, k)) file.push({ t, k, eq });
  const tot = file.length;
  let n = 0;
  const go = () => {
    const j = file.shift();
    if (!j) return;
    new Worker(__filename, { argv: process.argv.slice(2), workerData: j })
      .on('message', r => {
        for (const p in r) for (const c in r[p]) for (const q in r[p][c]) ((((sit[j.k] ??= {})[p] ??= {})[c] ??= {})[q] ??= Array(N).fill(null))[j.t] = r[p][c][q];
        process.stderr.write(`${++n}/${tot} ${Math.round((Date.now() - t0) / 1000)} s\n`);
        if (n === tot) fs.writeFileSync(OUT, JSON.stringify({ premiers: 5, n: N, sit }));
        else go();
      })
      .on('error', e => { throw e; });
  };
  for (let i = 0; i < Math.min(+NW || 4, tot); i++) go();
} else {
  const d = L(D), S0 = d.sim;
  if (w.t) {
    const o = L(O + '/od_' + w.t + '.json');
    S0.od = o.od;
    S0.params.transit_equiv_units = +(+o.units).toFixed(4);
  }
  const S = ET.sim(S0, S0.situations[w.k], w.eq ? L(REN) : null), M = new Function(fs.readFileSync(E, 'utf8') + ';return createTrafficEngine')()(S, d.cat.length), km = {}, wm = S.params.wardrop_mode, r = {}, pc = (a, b) => (b > 1e-9 ? 100 * (a / b - 1) : 0);
  S.edges.forEach(e => { if (e[13] >= 0 && e[11] & 8) km[e[13]] = e[4] / 1000; });
  const petites = z => d.petitesRues.reduce((s, i) => s + z.segFlow[i] * z.scaleMult * km[i], 0), off = M.simulate(1, 'offpeak', [], false, false, false, wm, 'central').refS0;
  for (const c of CA.liste(d, w.k).filter(c => CA.lire(d, c).eq === !!w.eq)) {
    const { va, sc, rep } = CA.lire(d, c);
    if (sc === 1) M.poserPlan(1, va ? va.brins : null, va && va.interdits);
    const x = M.simulate(sc, 'peak', [], false, rep, rep, wm, 'central');
    for (const [p, e, b] of [['pk', x.ev, x.refS0], ['off', x.offEv, off]])
      (r[p] ??= {})[c] = Object.fromEntries(Object.entries({ q: b.vkmTrQuartiers >= 0.5 ? pc(e.vkmTrQuartiers, b.vkmTrQuartiers) : 0, vcom: pc(e.vehCommuneH, b.vehCommuneH), loc: pc(petites(e), petites(b)), int: pc(e.times[3], b.times[3]) }).map(([q, v]) => [q, +v.toFixed(2)]));
  }
  parentPort.postMessage(r);
}
