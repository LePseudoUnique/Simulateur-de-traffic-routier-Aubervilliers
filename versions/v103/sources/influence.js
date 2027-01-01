/* Influence de chaque source (v94) : refait le calcul en retirant ou en changeant une source à la fois. Ville d'aujourd'hui, heure de pointe, 5 tirages.
   node influence.js dossier_des_essais sortie.json     Essais : influence_essais.json. Reprise possible : ce qui est déjà dans sortie.json n'est pas refait.
   Mesures : trafic de chaque rue sans plan, trafic aux points de comptage (ville rouverte, comme lors des comptages), effet des 6 plans.
   « hasard » : trajets publiés des 17 tirages, pour savoir de combien le trafic change sans rien toucher. */
const fs = require('fs'), path = require('path'), { Worker, isMainThread, parentPort, workerData: w } = require('worker_threads'), ET = require('./etats.js'), CA = require('./cas.js');
const H = __dirname + '/', L = f => JSON.parse(fs.readFileSync(f)), CAS = ['1', '4', '5', '2', '3', 'r'], [, , DOS, OUT] = process.argv;
if (isMainThread) {
  const X = L(H + 'influence_essais.json').essais, R = fs.existsSync(OUT) ? L(OUT) : { r: [] }, fait = new Set(R.r.map(x => x.id + '|' + x.t)), file = [];
  const pub = Array.from({ length: 17 }, (_, t) => ({ j: { id: 'publie', plans: t < 5 }, t }));
  for (const x of [...pub, ...[0, 1, 2, 3, 4].flatMap(t => X.filter(j => !j.memeTrafic).map(j => ({ j: { ...j, plans: !j.un }, t })))]) if (!fait.has(x.j.id + '|' + x.t)) file.push(x);
  const tot = file.length, t0 = Date.now(); let n = 0;
  const go = () => { const x = file.shift(); if (!x) return; new Worker(__filename, { argv: process.argv.slice(2), workerData: x }).on('message', m => { R.r.push(m); fs.writeFileSync(OUT + '.tmp', JSON.stringify(R)); fs.renameSync(OUT + '.tmp', OUT); console.log(`${++n}/${tot} ${Math.round((Date.now() - t0) / 1e3)} s ${m.id} ${m.t}`, m.veh.toFixed(0), m.c ? CAS.map(c => m.c[c].q.toFixed(0) + '/' + m.c[c].int.toFixed(1)).join(' ') : ''); go(); }).on('error', e => { throw e; }); };
  for (let i = 0; i < (+process.env.COEURS || 4); i++) go();
} else {
  const { j, t } = w, m = j.moteur || {}, d = L(H + 'donnees_page.json'), S0 = d.sim, P = S0.params, o = L((j.tirages ? (j.tirages.startsWith('../') ? H + j.tirages : path.resolve(DOS, j.tirages)) : H + '../tirages') + `/od_${t}.json`), pc = (a, b) => (b > 1e-9 ? 100 * (a / b - 1) : 0), r3 = x => +x.toFixed(3);
  if (JSON.stringify(o.nodes.map(x => x.slice(0, 2))) !== JSON.stringify(S0.nodes.map(x => x.slice(0, 2)))) throw Error('carrefours différents : ' + j.id);
  S0.od = o.od; P.transit_equiv_units = +(+o.units).toFixed(4);
  if (m.local) P.local_ref_equiv_units *= m.local;
  if (m.local_unites) P.local_ref_equiv_units = m.local_unites;
  if (m.virages === 0) S0.forbidden_turns = [];
  if (m.fond === 0) S0.edges.forEach(e => { e[17] = e[18] = 0; });
  if (m.fond72) { const f = L(H + 'plan2/fond_regional_v72.json'); S0.edges.forEach((e, i) => { if (f[i]) { e[17] = f[i][0]; e[18] = f[i][1]; } }); }
  if (m.periph) S0.edges.forEach(e => { if (/^Boulevard Périphérique/.test(S0.names[e[14]] || '') && e[5] === 50) e[5] = e[6] = m.periph; });
  if (m.cap) S0.edges.forEach(e => { e[15] *= m.cap; e[16] *= m.cap; if (e[22] > 0) e[22] *= m.cap; });
  if (m.cong) { P.loc_a *= m.cong; P.str_a *= m.cong; }
  if (m.retard === 0) S0.edges.forEach(e => { e[19] = 0; });
  if (m.gps != null) S0.od.transit_pur.forEach((x, i) => { x[7] = (i * 0.6180339887) % 1 < m.gps ? 1 : 0; });
  if (m.livraisons != null) P.freight_incompressible_share = m.livraisons;
  const n = d.cat.length, mot = S => new Function(fs.readFileSync(H + 'moteur.js', 'utf8') + ';return createTrafficEngine')()(S, n, { page: true }), sim = (M, sc, rep) => M.simulate(sc, 'peak', [], false, rep, rep, P.wardrop_mode, 'central', 'moderee');
  const res = { id: j.id, t };
  { const z = sim(mot(ET.sim(S0, S0.situations.aujourdhui, null)), 0, false).ev; res.seg = Array.from({ length: n }, (_, i) => Math.round(z.segFlow[i] * z.scaleMult * 10) / 10); res.veh = r3(z.vehCommuneH); res.q = r3(z.vkmTrQuartiers); res.t = t; res.tps = z.times.map(r3); }
  { const z = sim(mot(ET.sim(S0, S0.situations.rouverte, null)), 0, false).ev; res.pts = d.notes.points.map(p => Math.round(z.usageEdges[p.e] * z.scaleMult)); }
  if (j.plans) {
    res.c = {};
    for (const eq of [0, 1]) {
      const M = mot(ET.sim(S0, S0.situations.aujourdhui, eq ? L(H + 'plan2/rend.json') : null));
      for (const c of CAS.filter(c => CA.lire(d, c).eq === !!eq)) { const { va, sc, rep } = CA.lire(d, c); if (sc === 1) M.poserPlan(1, va ? va.brins : null, va && va.interdits); const x = sim(M, sc, rep), e = x.ev, b = x.refS0; res.c[c] = { q: r3(pc(e.vkmTrQuartiers, b.vkmTrQuartiers)), int: r3(pc(e.times[3], b.times[3])), conv: b.conv.ok && e.conv.ok ? 1 : 0 }; }
    }
  }
  parentPort.postMessage(res);
}
