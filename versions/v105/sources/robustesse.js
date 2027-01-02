/* Sensibilité et robustesse (v93). Refait les plans avec d'autres hypothèses, sur les mêmes tirages, ville d'aujourd'hui.
   node robustesse.js un|combi|tirages sortie.json      Reprise possible : ce qui est déjà dans sortie.json n'est pas refait.
   un      : une hypothèse change à la fois (jeux ci-dessous), 5 tirages
   combi   : NC combinaisons plausibles, toutes les hypothèses changent ensemble (hypercube latin, graine fixe), 5 tirages
   tirages : réglage publié, 17 tirages, pour séparer le hasard des hypothèses
   Ajouter une hypothèse : une ligne dans JEUX, et une dans PLAGES si elle doit varier dans les combinaisons.
   Les bornes sont des choix d'exploration, pas des intervalles mesurés. */
const fs = require('fs'), { Worker, isMainThread, parentPort, workerData: w } = require('worker_threads'), ET = require('./etats.js'), CA = require('./cas.js');
const H = __dirname + '/', L = f => JSON.parse(fs.readFileSync(f)), CAS = ['1', '4', '5', '2', '3', 'r'], [, , MODE, OUT] = process.argv, NC = 48;
const JEUX = [
  { id: 'base', nom: 'Réglage publié' },
  { id: 'aucune', nom: 'Aucun trajet ne disparaît ni ne change de mode', dem: 'aucune' },
  { id: 'forte', nom: '22 % des trajets passant par une rue fermée ou inversée disparaissent', dem: 'forte' },
  { id: 'elas_bas', nom: 'Les conducteurs renoncent deux fois moins', elas: 0.5 },
  { id: 'elas_haut', nom: 'Les conducteurs renoncent une fois et demie plus', elas: 1.5 },
  { id: 'velo_bas', nom: 'Report vers le vélo prudent', niv: 'prudent' },
  { id: 'velo_haut', nom: 'Report vers le vélo optimiste', niv: 'optimiste' },
  { id: 't30', nom: '30 % de transit, trajets locaux inchangés', part: '30' },
  { id: 't50', nom: '50 % de transit, trajets locaux inchangés', part: '50' },
  { id: 't70', nom: '70 % de transit, trajets locaux inchangés', part: '70' },
  { id: 't30t', nom: '30 % de transit, total des voitures inchangé', part: '30t' },
  { id: 't50t', nom: '50 % de transit, total des voitures inchangé', part: '50t' },
  { id: 't70t', nom: '70 % de transit, total des voitures inchangé', part: '70t' },
  { id: 'dem_bas', nom: '15 % de voitures en moins partout', k: 0.85 },
  { id: 'dem_haut', nom: '15 % de voitures en plus partout', k: 1.15 },
  { id: 'cap_bas', nom: 'Rues et feux : 20 % de capacité en moins', cap: 0.8 },
  { id: 'cap_haut', nom: 'Rues et feux : 20 % de capacité en plus', cap: 1.2 },
  { id: 'cong_bas', nom: 'Bouchons 30 % moins pénalisants dans les rues', cong: 0.7 },
  { id: 'cong_haut', nom: 'Bouchons 30 % plus pénalisants dans les rues', cong: 1.3 },
  { id: 'gps0', nom: 'Aucun transit guidé par GPS', gps: 0 },
  { id: 'gps1', nom: 'Tout le transit guidé par GPS', gps: 1 },
  { id: 'fond72', nom: 'Autre estimation du trafic régional (v72)', fond: 1 },
  { id: 'l15', nom: 'Métro 15 ouvert, avant et après le plan', l15: 1 },
  { id: 'matin', nom: 'Matin : 30 % d\'entrées en plus, 30 % de sorties en moins', prd: 'hpm', sens: 0.3 },
  { id: 'soir', nom: 'Soir : 30 % de sorties en plus, 30 % d\'entrées en moins', prd: 'hps', sens: 0.3 },
];
/* hypothèses qui varient dans les combinaisons : intervalle continu, ou liste de valeurs également probables */
const PLAGES = {
  dem: ['aucune', 'moderee', 'forte'], elas: [0.5, 1.5, 'c'], niv: ['prudent', 'central', 'optimiste'], part: [null, '30t', '50t'],
  k: [0.85, 1.15, 'c'], cap: [0.8, 1.2, 'c'], cong: [0.7, 1.3, 'c'], gps: [0, 0.8, 'c'], fond: [0, 1], l15: [0, 1],
};
function combinaisons() {
  let a = 20930; const u = () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const J = Array.from({ length: NC }, (_, i) => ({ id: 'c' + (i + 1), nom: 'Combinaison ' + (i + 1) }));
  for (const h in PLAGES) { const p = PLAGES[h], o = J.map((_, i) => i); for (let i = NC - 1; i > 0; i--) { const j = Math.floor(u() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } J.forEach((x, i) => { const v = (o[i] + u()) / NC; x[h] = p[2] === 'c' ? +(p[0] + v * (p[1] - p[0])).toFixed(3) : p[Math.floor(v * p.length)]; }); }
  return J;
}
const jeux = () => (MODE === 'combi' ? combinaisons() : MODE === 'tirages' ? [JEUX[0]] : JEUX);
if (isMainThread && require.main === module) {
  const R = fs.existsSync(OUT) ? L(OUT) : { mode: MODE, jeux: jeux(), r: [] }, fait = new Set(R.r.map(x => x.id + '|' + x.t)), file = [];
  if (JSON.stringify(R.jeux) !== JSON.stringify(jeux())) throw Error('les hypothèses ont changé : effacer ' + OUT);
  for (let t = 0; t < (MODE === 'tirages' ? 17 : 5); t++) for (const j of jeux()) if (!fait.has(j.id + '|' + t)) file.push({ j, t });
  const tot = file.length, t0 = Date.now(); let n = 0;
  const ecrire = () => { fs.writeFileSync(OUT + '.tmp', JSON.stringify(R)); fs.renameSync(OUT + '.tmp', OUT); };
  const go = () => { const x = file.shift(); if (!x) return; new Worker(__filename, { argv: process.argv.slice(2), workerData: x }).on('message', m => { R.r.push(m); ecrire(); n++; console.log(`${n}/${tot} ${Math.round((Date.now() - t0) / 1e3)} s ${m.id} ${m.t}`, CAS.map(c => c + ' ' + m.c[c].q.toFixed(0) + '/' + m.c[c].int.toFixed(1)).join(' | ')); go(); }).on('error', e => { throw e; }); };
  for (let i = 0; i < (+process.env.COEURS || 4); i++) go();
} else if (!isMainThread) {
  const { j, t } = w, d = L(H + 'donnees_page.json'), S0 = d.sim, P = S0.params, o = L(H + '../tirages/od_' + t + '.json'), pc = (a, b) => (b > 1e-9 ? 100 * (a / b - 1) : 0), r2 = x => +x.toFixed(3);
  S0.od = o.od; P.transit_equiv_units = +(+o.units).toFixed(4);
  if (j.part) { const q = L(H + `../tirages/part_transit/t${j.part}_${t}.json`); S0.od.transit_pur.forEach((x, i) => { x[6] = q.w[i]; }); P.transit_equiv_units = q.units; P.local_ref_equiv_units *= q.loc; }
  if (j.gps != null) S0.od.transit_pur.forEach((x, i) => { x[7] = (i * 0.6180339887) % 1 < j.gps ? 1 : 0; });
  if (j.cap) S0.edges.forEach(e => { e[15] *= j.cap; e[16] *= j.cap; if (e[22] > 0) e[22] *= j.cap; });
  if (j.fond) { const f = L(H + 'plan2/fond_regional_v72.json'); S0.edges.forEach((e, i) => { if (f[i]) { e[17] = f[i][0]; e[18] = f[i][1]; } }); }
  if (j.cong) { P.loc_a *= j.cong; P.str_a *= j.cong; }
  if (j.elas) P.modal_shift_elasticity *= j.elas;
  if (j.sens) { P.part_sens_matin = [1, 1 - j.sens, 1 + j.sens, 1]; P.part_sens_soir = [1, 1 + j.sens, 1 - j.sens, 1]; }
  const E = S0.edges, N = S0.nodes, C = d.cat, prd = j.prd || 'peak', PR = new Set(d.petitesRues), len = {}, ville = E.map(e => N[e[0]][2] && N[e[1]][2]);
  E.forEach(e => { if (e[13] >= 0 && e[11] & 8) len[e[13]] = e[4] / 1000; });
  const V = Object.keys(len).map(Number).filter(i => !E.some(e => e[13] === i && e[11] & 2)), cl = i => (C[i].struct ? 'axe' : PR.has(i) ? 'loc' : 'coll'), som = (z, k) => V.reduce((s, i) => s + (cl(i) === k ? z.segFlow[i] * z.scaleMult * len[i] : 0), 0);
  /* kilomètres hors de la ville, hors autoroutes : communes voisines */
  const ext = z => E.reduce((s, e, i) => s + (!ville[i] && !(e[11] & 2048) ? (z.usageEdges[i] * z.scaleMult * e[4]) / 1000 : 0), 0);
  /* quartier de chaque extrémité située dans la ville */
  const Q = d.habitants.quartiers, dans = (la, lo, c) => c.some(a => { let k = false; for (let i = 0, m = a.length - 1; i < a.length; m = i++) if (a[i][1] > la !== a[m][1] > la && lo < ((a[m][0] - a[i][0]) * (la - a[i][1])) / (a[m][1] - a[i][1]) + a[i][0]) k = !k; return k; }), qn = {}, quart = n => (qn[n] ??= Q.findIndex(q => dans(N[n][0], N[n][1], q.contour)));
  const cp = ['transit_pur', 'echange_sortant', 'echange_entrant', 'interne'].flatMap((k, c) => S0.od[k].map(x => [c, c === 2 ? quart(x[1]) : c ? quart(x[0]) : -1]));
  const res = { id: j.id, t, c: {} };
  for (const eq of [0, 1]) {
    const S1 = ET.sim(S0, S0.situations.aujourdhui, eq ? L(H + 'plan2/rend.json') : null), S = j.k ? ET.heure(S1, j.k) : S1, M = new Function(fs.readFileSync(H + 'moteur.js', 'utf8') + ';return createTrafficEngine')()(S, C.length, { page: true });
    const sim = (sc, rep) => M.simulate(sc, prd, [], !!j.l15, rep, rep, P.wardrop_mode, j.niv || 'central', j.dem || 'moderee');
    const l0 = j.l15 ? sim(0, false).ev : null;
    for (const c of CAS.filter(c => CA.lire(d, c).eq === !!eq)) {
      const { va, sc, rep } = CA.lire(d, c); if (sc === 1) M.poserPlan(1, va ? va.brins : null, va && va.interdits);
      const x = sim(sc, rep), e = x.ev, b = l0 || x.refS0, h = x.shares, dl = y => h[1] * y.times[1] + h[2] * y.times[2] + h[3] * y.times[3], A = b.couples, B = e.couples, D = M.decomposer(e, b);
      /* temps et distances sur les mêmes trajets, avant et après, pondérés par la demande de départ */
      const di = [0, 0, 0, 0], d0 = [0, 0, 0, 0], tq = Q.map(() => [0, 0]); let lg = 0, tl = 0;
      cp.forEach(([k, q], i) => { const p = A.p[i]; if (!k || !(p > 0) || !(A.duree[i] > 0) || !(B.duree[i] > 0)) return; d0[k] += p * A.dist[i]; di[k] += p * B.dist[i]; tl += p; if (B.duree[i] - A.duree[i] > 120) lg += p; if (q >= 0) { tq[q][0] += p * A.duree[i]; tq[q][1] += p * B.duree[i]; } });
      const dq = tq.map(y => (y[0] > 0 ? pc(y[1], y[0]) : null)), ok = dq.filter(y => y != null), z = {
        q: pc(e.vkmTrQuartiers, b.vkmTrQuartiers), qkm: e.vkmTrQuartiers - b.vkmTrQuartiers, tr: pc(D.transit.apres, D.transit.avant), trv: D.transit.apres - D.transit.avant, trc: pc(e.transitCommuneS, b.transitCommuneS), byp: 100 * (b.trCrossShare - e.trCrossShare),
        loc: pc(som(e, 'loc'), som(b, 'loc')), coll: pc(som(e, 'coll'), som(b, 'coll')), axe: pc(som(e, 'axe'), som(b, 'axe')), ext: pc(ext(e), ext(b)), extkm: ext(e) - ext(b), vcom: pc(e.vehCommuneH, b.vehCommuneH),
        sor: pc(e.times[1], b.times[1]), ent: pc(e.times[2], b.times[2]), int: pc(e.times[3], b.times[3]), des: pc(dl(e), dl(b)), dsor: pc(di[1], d0[1]), dent: pc(di[2], d0[2]), dint: pc(di[3], d0[3]), long2: (100 * lg) / tl, pire: Math.max(...ok), ret: pc(D.local.apres, D.local.avant), conv: b.conv.ok && e.conv.ok ? 1 : 0, ecart: Math.max(b.conv.ecart, e.conv.ecart) };
      for (const k in z) z[k] = k === 'ecart' ? +z[k].toExponential(2) : r2(z[k]);
      if (MODE !== 'combi') { z.dec = JSON.parse(JSON.stringify(D, (k, v) => (typeof v === 'number' ? +v.toFixed(2) : v))); if (j.id === 'base') z.dq = dq.map(y => (y == null ? null : +y.toFixed(1))); }
      res.c[c] = z;
      if (!res.b) res.b = { q: r2(b.vkmTrQuartiers), x: r2(D.transit.avant), l: r2(D.local.avant), t: [1, 2, 3].map(k => r2(b.times[k])), veh: r2(b.vehCommuneH), loc: r2(som(b, 'loc')), nonservis: r2(b.vehNonServisH) };
    }
  }
  parentPort.postMessage(res);
}
module.exports = { JEUX, PLAGES, CAS, combinaisons };
