/* CO2 et accidents de chaque plan sur 5 tirages (v81), de 6 h à 22 h. Même moteur et mêmes cas que heures_tirages.js.
   1) node climat_tirages.js ref donnees_page.json moteur.js dossier_tirages trafic_reference.json          (trafic avant chantier, puis risque.py)
   2) node climat_tirages.js plans donnees_page.json moteur.js dossier_tirages sortie.json parametres.json risque.json profil_journee.csv    (NT=1 NIV=1 SIT=aujourdhui pour un essai)
   Trois calculs par plan : complet ; velo = sans les trajets supposés passer au vélo ; fixe = sans aucun trajet supposé supprimé ou reporté. */
const fs = require('fs'), { Worker, isMainThread, parentPort } = require('worker_threads'), ET = require('./etats.js'), CL = require('./climat.js');
const [, , MODE, DON, MOT, TIR, OUT, PAR, RIS, PRO] = process.argv, L = f => JSON.parse(fs.readFileSync(f)), NT = +process.env.NT || 5;
const casDe = (d, k) => (k === 'chantier' ? ['0'] : [...(k === 'definitive' ? ['0'] : []), '1', '2', '3', '4', '5', ...(k === 'rouverte' ? ['r'] : []), ...d.variantes.liste.filter(v => v.brins).map(v => v.id)]);
const niveaux = () => { const o = {}; fs.readFileSync(PRO, 'utf8').replace(/^\ufeff/, '').trim().split(/\r?\n/).slice(1).forEach(l => { const v = +l.split(';')[1].replace(',', '.'); o[v] = (o[v] || 0) + 1; }); return process.env.NIV ? { [process.env.NIV]: 1 } : o; };
const NOMS = ['complet', 'velo', 'fixe'];
if (isMainThread) {
  /* une tâche = un tirage, une situation, une heure type, tous les plans ; les heures sont additionnées ici */
  const d = L(DON), R = [], file = [], t0 = Date.now(), H = MODE === 'ref' ? {} : niveaux(), som = Object.entries(H).reduce((s, [v, n]) => s + v * n, 0), A = {}, arr = x => +x.toFixed(4);
  for (let t = 0; t < NT; t++) MODE === 'ref' ? file.push({ t }) : Object.keys(d.sim.situations).filter(k => !process.env.SIT || process.env.SIT === k).forEach(k => (k === 'chantier' ? [0] : [0, 1]).forEach(eq => Object.keys(H).forEach(v => file.push({ t, k, eq, v: +v }))));
  const tot = file.length; let n = 0;
  const recu = m => {
    if (MODE === 'ref') return R.push(m);
    const h = H[m.v];
    for (const c in m.cas) {
      const a = (A[[m.k, c, m.t]] ??= { k: m.k, c, t: m.t, q: 0, co2: {}, f: {} });
      if (m.v === 1) a.q = arr(m.cas[c].q);
      for (const nom of ['ref', ...NOMS]) { const x = nom === 'ref' ? m.ref : m.cas[c][nom], e = (a.co2[nom] ??= [0, 0]), f = (a.f[nom] ??= new Float64Array(d.cat.length)); e[0] += h * x.co2[0]; e[1] += h * x.co2[1]; x.f.forEach((y, i) => (f[i] += (h * y) / som)); }
    }
  };
  const fin = () => {
    if (MODE === 'ref') fs.writeFileSync(OUT, JSON.stringify(R.sort((a, b) => a.t - b.t).map(x => x.f)));
    else {
      const o = { n: NT, niveaux: H, sit: {} }, RI = L(RIS);
      for (const a of Object.values(A).sort((x, y) => x.t - y.t)) {
        const r = { q: a.q, co2: {}, acc: {} };
        for (const nom in a.co2) r.co2[nom] = a.co2[nom].map(arr);
        for (const nom of NOMS) { const x = (r.acc[nom] = CL.risque(RI, i => a.f.ref[i], i => a.f[nom][i])); for (const b in x) for (const q in x[b]) x[b][q] = arr(x[b][q]); }
        ((o.sit[a.k] ??= {})[a.c] ??= []).push(r);
      }
      fs.writeFileSync(OUT, JSON.stringify(o));
    }
    console.log('fini', Math.round((Date.now() - t0) / 1000), 's');
  };
  for (let i = 0; i < Math.min(4, tot); i++) {
    const w = new Worker(__filename, { argv: process.argv.slice(2) }), aller = () => { const j = file.shift(); j ? w.postMessage(j) : w.terminate(); };
    w.on('message', m => { recu(m); process.stderr.write(`${++n}/${tot} ${Math.round((Date.now() - t0) / 1000)} s\n`); if (n === tot) fin(); aller(); }).on('error', e => { throw e; }); aller();
  }
} else {
  const d = L(DON), nC = d.cat.length, F = new Function(fs.readFileSync(MOT, 'utf8') + ';return createTrafficEngine')(), P = PAR && L(PAR), z = [0, 0, 0, 0], nul = { evap_cairns_rate: 1e-12, modal_shift_elasticity: 0, modal_shift_cong_sens: 0, modal_shift_max: 0, l15_max_capture: [0, 0, 0, 0], rep_corridor_max_capture: [0, 0, 0, 0] };
  parentPort.on('message', ({ t, k, eq, v }) => {
    const S0 = { ...d.sim, params: { ...d.sim.params, edp_lambda_levels: { ...d.sim.params.edp_lambda_levels, aucun: [z, z, z, z] } } };
    if (t) { const o = L(TIR + '/od_' + t + '.json'); S0.od = o.od; S0.params.transit_equiv_units = +(+o.units).toFixed(4); }
    const wm = S0.params.wardrop_mode || 'symetrique', flux = x => Array.from(x.segFlow, y => +(y * x.scaleMult).toFixed(3));
    if (MODE === 'ref') return parentPort.postMessage({ t, f: flux(F(ET.sim(S0, S0.situations.rouverte, null), nC, { page: true }).simulate(0, 'peak', [], false, false, false, wm, 'central').refS0) });
    const net = ET.heure(ET.sim(S0, S0.situations[k], eq ? d.plan.rendus : null), v), M = F(net, nC, { page: true }), M0 = F({ ...net, params: { ...net.params, ...nul } }, nC, { page: true }), mes = x => ({ co2: CL.co2(net.edges, net.nodes, x, P.co2), f: flux(x) }), out = { t, k, v, cas: {} };
    for (const c of casDe(d, k).filter(c => (!process.env.CAS || process.env.CAS.split(',').includes(c)) && (c === '4' || c === '5') === !!eq)) {
      const va = d.variantes.liste.find(x => x.id === c), sc = va ? 1 : c === 'r' ? 0 : c === '4' ? 2 : c === '5' ? 3 : +c;
      if (sc === 1) [M, M0].forEach(m => m.poserPlan(1, va ? va.brins : null, va && va.interdits));
      const s = (m, niv) => m.simulate(sc, 'peak', [], false, c === 'r', c === 'r', wm, niv), x = s(M, 'central'), r = x.refS0;
      if (!out.ref) { out.ref = mes(r); M0.amorcer('peak', r); }
      out.cas[c] = { q: r.vkmTrQuartiers >= 0.5 ? 100 * (x.ev.vkmTrQuartiers / r.vkmTrQuartiers - 1) : 0, complet: mes(x.ev), velo: mes(s(M, 'aucun').ev), fixe: mes(s(M0, 'aucun').ev) };
    }
    parentPort.postMessage(out);
  });
}
