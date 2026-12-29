/* Effet de chaque plan, heure par heure, sur 5 tirages de trajets (v78). La page en tire les moyennes et les marges de « La journée en accéléré ».
   Même moteur, mêmes cas et mêmes définitions que situations.js ; seul le niveau de trafic change (calcul/profil_journee.csv, ETAT.heure).
   node heures_tirages.js donnees_page.json moteur.js dossier_tirages quartiers_par_troncon.json profil_journee.csv sortie.json     (NT=1 pour un essai) */
const fs = require('fs'), { Worker, isMainThread, parentPort, workerData } = require('worker_threads'), ET = require('./etats.js');
const [, , DON, MOT, TIR, QUA, PRO, OUT] = process.argv, L = f => JSON.parse(fs.readFileSync(f));
const MES = ['q', 'vcom', 'loc', 'int', 'att']; /* transit de quartier (km/h), voitures dans la ville (voit./h), petites rues (km/h), durée d'un trajet en ville (s), dont temps perdu (s) */
const casDe = (d, k) => (k === 'chantier' ? ['0'] : [...(k === 'definitive' ? ['0'] : []), '1', '2', '3', '4', '5', ...(k === 'rouverte' ? ['r'] : []), ...d.variantes.liste.filter(v => v.brins).map(v => v.id)]);
if (isMainThread) {
  const d = L(DON), NT = +process.env.NT || 5, SIT = Object.keys(d.sim.situations), R = {}, file = [];
  const H = fs.readFileSync(PRO, 'utf8').replace(/^\ufeff/, '').trim().split(/\r?\n/).slice(1).map(l => +l.split(';')[1].replace(',', '.')), KS = [...new Set(H)].sort((a, b) => a - b);
  for (let t = 0; t < NT; t++) for (const k of SIT) for (const eq of k === 'chantier' ? [0] : [0, 1]) file.push({ t, k, eq, KS });
  const tot = file.length, t0 = Date.now(); let n = 0;
  const aller = w => { const j = file.shift(); j ? w.postMessage(j) : w.terminate(); };
  const fin = () => {
    const o = { n: NT, mesures: MES, niveaux: KS, sit: {}, locs: R.locs };
    for (const k of SIT) { const s = (o.sit[k] = { ref: {}, cas: {} }); /* par niveau : une ligne par tirage, dans l'ordre de mesures */
      for (const v of KS) { s.ref[v] = Array.from({ length: NT }, (_, t) => R[[t, k, v, 'ref']]); for (const c of casDe(d, k)) (s.cas[c] ??= {})[v] = Array.from({ length: NT }, (_, t) => R[[t, k, v, c]]); } }
    fs.writeFileSync(OUT, JSON.stringify(o)); console.log('fini', Math.round((Date.now() - t0) / 1000), 's');
  };
  for (let i = 0; i < Math.min(4, tot); i++) {
    const w = new Worker(__filename, { argv: process.argv.slice(2) });
    w.on('message', m => { Object.assign(R, m); process.stderr.write(`${++n}/${tot} ${Math.round((Date.now() - t0) / 1000)} s\n`); if (n === tot) fin(); aller(w); }).on('error', e => { throw e; }); aller(w);
  }
} else {
  const d = L(DON), C = d.cat, T = L(QUA).troncons, F = new Function(fs.readFileSync(MOT, 'utf8') + ';return createTrafficEngine')(), wm = d.sim.params.wardrop_mode || 'symetrique', od0 = d.sim.od, u0 = d.sim.params.transit_equiv_units;
  parentPort.on('message', ({ t, k, eq, KS }) => {
    const S0 = { ...d.sim, params: { ...d.sim.params } }, r = {};
    if (t) { const o = L(TIR + '/od_' + t + '.json'); S0.od = o.od; S0.params.transit_equiv_units = +(+o.units).toFixed(4); }
    const net = ET.sim(S0, S0.situations[k], eq ? d.plan.rendus : null), len = {}, mot = {};
    net.edges.forEach(e => { if (e[13] >= 0 && e[11] & 8) { len[e[13]] = e[4] / 1000; if (e[11] & 2) mot[e[13]] = 1; } });
    const locs = C.map((c, i) => i).filter(i => { if (!len[i] || mot[i] || C[i].struct) return false; const [a, b] = C[i].id.split('_').map(Number), x = T[Math.min(a, b) + '_' + Math.max(a, b)]; return !(x && x.axe); }); /* « petites rues » de situations.js */
    const mes = z => [z.vkmTrQuartiers, z.vehCommuneH, locs.reduce((s, i) => s + z.segFlow[i] * z.scaleMult * len[i], 0), z.times[3], Math.max(0, z.times[3] - z.timesVide[3])].map(x => +x.toFixed(2));
    for (const v of KS) {
      const M = F(ET.heure(net, v), C.length, { page: true });
      for (const c of casDe(d, k).filter(c => (c === '4' || c === '5') === !!eq)) {
        const va = d.variantes.liste.find(x => x.id === c), sc = va ? 1 : c === 'r' ? 0 : c === '4' ? 2 : c === '5' ? 3 : +c;
        if (sc === 1) M.poserPlan(1, va ? va.brins : null, va && va.interdits);
        const x = M.simulate(sc, 'peak', [], false, c === 'r', c === 'r', wm, 'central'); r[[t, k, v, c]] = mes(x.ev); r[[t, k, v, 'ref']] = mes(x.refS0);
      }
    }
    if (!t && k === 'aujourdhui') r.locs = locs;
    parentPort.postMessage(r);
  });
}
