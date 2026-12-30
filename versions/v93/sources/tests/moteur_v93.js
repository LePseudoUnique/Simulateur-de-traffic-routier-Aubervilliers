// Corrections du moteur (v93), sans la page. node moteur_v93.js [moteur de la v92, pour vérifier que les résultats par défaut n'ont pas bougé]
const fs = require('fs'), path = require('path'), H = path.join(__dirname, '../'), ET = require('../etats.js'), L = f => JSON.parse(fs.readFileSync(H + f)), D = L('donnees_page.json'), n = D.cat.length, src = fs.readFileSync(H + 'moteur.js', 'utf8');
const mot = (s, S) => new Function(s + ';return createTrafficEngine')()(S, n, { page: true }), sim = (k, eq) => ET.sim(D.sim, D.sim.situations[k], eq ? L('plan2/rend.json') : null);
let ko = 0; const ok = (t, v, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); }, pr = (a, b, e = 1e-9) => Math.abs(a - b) <= e * Math.max(1, Math.abs(a));
const S = sim('aujourdhui'), M = mot(src, S), go = (c, d, r = []) => M.simulate(c, 'peak', r, false, false, false, 'symetrique', 'central', d), R = {};
for (const d of ['aucune', 'moderee', 'forte']) R[d] = go(1, d);
const loc = b => M.decomposer(b.ev, b.refS0).local, tr = b => M.decomposer(b.ev, b.refS0).transit;
for (const d in R) {
  const b = R[d], x = M.decomposer(b.ev, b.refS0), s = r => r.velo + r.bus + r.l15 + r.retrait, q = x.kmQuartier;
  ok(d + ' : transit, avant = après + ce qui est parti, à une voiture près', pr(x.transit.avant - x.transit.contournent + x.transit.reviennent - s(x.transit.retires), x.transit.apres, 1e-9), x.transit.apres.toFixed(1));
  ok(d + ' : trajets locaux, avant = après + ce qui est parti', pr(x.local.avant - s(x.local.retires), x.local.apres));
  ok(d + ' : km de transit de quartier, somme des causes', pr(q.avant - q.contournent - q.itineraire - q.retires, q.apres));
  ok(d + ' : même total que le trafic de la carte', pr(q.apres, b.ev.vkmTrQuartiers, 1e-6) && pr(q.avant, b.refS0.vkmTrQuartiers, 1e-6), q.apres.toFixed(2) + ' ' + b.ev.vkmTrQuartiers.toFixed(2));
  ok(d + ' : calcul stable', b.ev.conv.ok && b.refS0.conv.ok, 'écart ' + (100 * b.ev.conv.ecart).toFixed(3) + ' %');
}
ok('aucune disparition : aucun trajet local en moins', pr(loc(R.aucune).avant, loc(R.aucune).apres));
ok('plus on suppose de disparitions, moins il reste de voitures', loc(R.aucune).apres > loc(R.moderee).apres && loc(R.moderee).apres > loc(R.forte).apres, [R.aucune, R.moderee, R.forte].map(b => loc(b).apres.toFixed(0)).join(' > '));
/* part des couples par point de comptage : leur somme redonne le trafic du tronçon */
{ const m = new Int32Array(S.edges.length), P = D.notes.points; P.forEach((p, i) => { if (!m[p.e]) m[p.e] = i + 1; }); const C = M.etatCoeur, e = C.evaluateCore(C.etat(0), 'peak', [0, 0, 0, 0], false, false, null, null, undefined, m), c = e.couples, K = c.a.length / c.p.length; let x = 0;
  P.forEach(p => { if (!(e.usageEdges[p.e] > 0)) return; let s = 0; for (let i = 0; i < c.p.length; i++) s += c.p[i] * c.a[i * K + m[p.e] - 1]; x = Math.max(x, Math.abs(s / e.usageEdges[p.e] - 1)); }); ok('trajets qui passent par chaque point = trafic du point', x < 1e-9, x.toExponential(1)); }
/* matin et soir : même nombre de trajets locaux qu'en pointe moyenne */
{ const t = p => { const c = M.simulate(1, p, [], false, false, false, 'symetrique', 'central').refS0.couples; let s = 0; for (let i = c.deb[1]; i < c.p.length; i++) s += c.p[i]; return s; }, a = t('peak'); ok('matin et soir : même nombre de trajets locaux', pr(a, t('hpm')) && pr(a, t('hps'))); }
if (process.argv[2]) { const v = fs.readFileSync(process.argv[2], 'utf8');
  for (const [k, c, eq] of [['aujourdhui', 1, 0], ['aujourdhui', 2, 0], ['aujourdhui', 2, 1], ['definitive', 3, 0], ['rouverte', 1, 0]]) for (const p of ['peak', 'offpeak']) { const Z = sim(k, eq), [a, b] = [v, src].map(s => mot(s, { ...Z, params: { ...Z.params, evap_cairns_rate: 0.175, evap_trigger_pen: 0.15, modal_shift_cong_sens: 0.1 } }).simulate(c, p, [], false, false, false, 'symetrique', 'central').ev); let x = 0; a.usageEdges.forEach((u, i) => { x = Math.max(x, Math.abs(u - b.usageEdges[i])); }); ok(`v92 = v93 par défaut : ${k}, cas ${eq ? c + 2 : c}, ${p}`, x === 0 && a.times.every((t, i) => t === b.times[i]), 'écart ' + x); } }
console.log(ko ? ko + ' problème(s)' : 'tout est bon'); process.exit(ko ? 1 : 0);
