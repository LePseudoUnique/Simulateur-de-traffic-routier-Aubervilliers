/* Incertitude numérique (v93) : les mêmes plans avec 50 étapes (réglage publié) et 200 étapes. Tout écart vient du calcul, pas des hypothèses.
   node precision.js sortie.json     5 tirages, ville d'aujourd'hui, heure de pointe moyenne ; puis 5 tirages avec 15 % de voitures en plus */
const fs = require('fs'), { Worker, isMainThread, parentPort, workerData: w } = require('worker_threads'), H = __dirname + '/', L = f => JSON.parse(fs.readFileSync(f)), CAS = ['1', '4', '5', '2', '3', 'r'];
if (isMainThread) {
  const r = [], file = [1, 1.15].flatMap(k => [0, 1, 2, 3, 4].map(t => ({ t, k }))), go = () => { if (!file.length) return; new Worker(__filename, { workerData: file.shift() }).on('message', m => { r.push(...m); if (r.length === 10 * CAS.length) fs.writeFileSync(process.argv[2], JSON.stringify(r)); console.log(m.map(x => `voitures x ${x.k}, tirage ${x.t}, cas ${x.c} : transit ${x.q.map(y => y.toFixed(2))}, durée ${x.int.map(y => y.toFixed(2))}`).join('\n')); go(); }).on('error', e => { throw e; }); };
  for (let i = 0; i < (+process.env.COEURS || 4); i++) go();
} else {
  const { t, k } = w, ET = require('./etats.js'), CA = require('./cas.js'), d = L(H + 'donnees_page.json'), S0 = d.sim, o = L(H + `../tirages/od_${t}.json`), pc = (a, b) => 100 * (a / b - 1), z = {}, moteur = fs.readFileSync(H + 'moteur.js', 'utf8');
  S0.od = o.od; S0.params.transit_equiv_units = +(+o.units).toFixed(4);
  for (const n of [50, 200]) { S0.params.bpr_iters = n;
    for (const eq of [0, 1]) { const S1 = ET.sim(S0, S0.situations.aujourdhui, eq ? L(H + 'plan2/rend.json') : null), S = k === 1 ? S1 : ET.heure(S1, k), M = new Function(moteur + ';return createTrafficEngine')()(S, d.cat.length, { page: true });
      for (const c of CAS.filter(c => CA.lire(d, c).eq === !!eq)) { const { va, sc, rep } = CA.lire(d, c); if (sc === 1) M.poserPlan(1, va ? va.brins : null, va && va.interdits);
        const x = M.simulate(sc, 'peak', [], false, rep, rep, S0.params.wardrop_mode, 'central', 'moderee'), y = (z[c] ??= { t, k, c, q: [], int: [], ecart: [], etapes: [] }), h = x.shares, dl = e => h[1] * e.times[1] + h[2] * e.times[2] + h[3] * e.times[3];
        y.q.push(pc(x.ev.vkmTrQuartiers, x.refS0.vkmTrQuartiers)); y.int.push(pc(x.ev.times[3], x.refS0.times[3])); (y.des ??= []).push(pc(dl(x.ev), dl(x.refS0))); y.ecart.push(x.ev.conv.ecart); y.etapes.push(x.ev.conv.etapes); } } }
  parentPort.postMessage(Object.values(z));
}
