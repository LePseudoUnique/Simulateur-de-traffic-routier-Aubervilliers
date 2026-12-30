/* Résume les calculs de robustesse (v93) pour la page et pour le rapport.
   node robustesse_bilan.js     lit robustesse/un.json, combi.json, tirages.json et recalage.json ; écrit robustesse/bilan.json et ../robustesse_*.csv
   Marge du hasard : écart entre tirages, sur les mêmes tirages pour tous les plans (comparaisons appariées). */
const fs = require('fs'), H = __dirname + '/', L = f => JSON.parse(fs.readFileSync(H + f)), { JEUX, PLAGES, CAS } = require('./robustesse.js');
const U = L('robustesse/un.json'), K = L('robustesse/combi.json'), T = L('robustesse/tirages.json'), F = L('recalage.json'), P = L('donnees_page.json').sim.params;
const moy = a => a.reduce((x, y) => x + y, 0) / a.length, sd = a => { const m = moy(a); return a.length > 1 ? Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / (a.length - 1)) : 0; }, qt = (a, q) => { a = [...a].sort((x, y) => x - y); const i = q * (a.length - 1), k = Math.floor(i); return a[k] + (i - k) * ((a[k + 1] ?? a[k]) - a[k]); };
const r1 = x => Math.round(x * 10) / 10, r2 = x => Math.round(x * 100) / 100;
const gr = (R, id) => R.r.filter(x => x.id === id).sort((a, b) => a.t - b.t);
const MES = ['q', 'loc', 'coll', 'axe', 'ext', 'vcom', 'tr', 'sor', 'ent', 'int', 'des', 'dint', 'long2', 'pire', 'ret'];
/* les trois objectifs publiés (mêmes seuils que la page), sur la moyenne des tirages */
const obj = m => ({ q: m.q <= -P.bilan_min_quartiers_drop_pct, hab: m.int <= P.bilan_max_interne_pen_pct && m.des <= P.bilan_max_desserte_pen_pct && m.sor <= P.bilan_max_sortant_pen_pct, tr: m.trc >= P.bilan_min_tr_pen_pct || m.vcom <= -P.bilan_min_veh_com_drop_pct || m.byp >= P.bilan_min_bypass_gain_pts });
const moyCas = (l, c) => Object.fromEntries(Object.keys(l[0].c[c]).filter(k => typeof l[0].c[c][k] === 'number').map(k => [k, moy(l.map(x => x.c[c][k]))]));
const o = { n_un: U.jeux.length, n_combi: K.jeux.length, cas: CAS, plages: PLAGES };
/* écart net entre deux plans : plus grand que la marge à 95 % entre tirages (appariés) et que l'incertitude du calcul lui-même */
const NT = L('robustesse/precision.json'), N0 = NT.filter(x => x.k === 1), haut = q => Math.max(...N0.map(x => Math.abs(x[q][1] - x[q][0]))), TOL = { q: haut('q'), loc: haut('q'), des: haut('des') };
o.precision = { q: r2(TOL.q), plus: r2(Math.max(...NT.filter(x => x.k > 1).map(x => Math.abs(x.q[1] - x.q[0])))), plusint: r2(Math.max(...NT.filter(x => x.k > 1).map(x => Math.abs(x.int[1] - x.int[0])))), int: r2(haut('int')), des: r2(TOL.des), c: Object.fromEntries(CAS.map(c => [c, r2(Math.max(...N0.filter(x => x.c === c).map(x => Math.abs(x.q[1] - x.q[0]))))])) };
const net = (l, a, b, q) => { const d = l.map(x => x.c[a][q] - x.c[b][q]), m = moy(d), s = (2.13 * sd(d)) / Math.sqrt(d.length); const e = Math.max(s, TOL[q]); return m < -e ? -1 : m > e ? 1 : 0; };
const premier = (l, q, C = CAS.slice(0, 5)) => { const m = C.map(c => [moy(l.map(x => x.c[c][q])), c]).sort((x, y) => x[0] - y[0]); return net(l, m[0][1], m[1][1], q) < 0 ? m[0][1] : null; };
/* 1. une hypothèse à la fois */
const base = gr(U, 'base');
o.base = Object.fromEntries(CAS.map(c => [c, Object.fromEntries(MES.concat('qkm', 'trv', 'extkm').map(q => [q, [r2(moy(base.map(x => x.c[c][q]))), r2(sd(base.map(x => x.c[c][q])))]]))]));
o.quartiers = Object.fromEntries(CAS.map(c => [c, base[0].c[c].dq.map((_, i) => { const a = base.map(x => x.c[c].dq[i]).filter(v => v != null); return a.length ? r1(moy(a)) : null; })]));
o.depart = { q: r1(moy(base.map(x => x.b.q))), transit: Math.round(moy(base.map(x => x.b.x))), local: Math.round(moy(base.map(x => x.b.l))), nonservis: r1(moy(base.map(x => x.b.nonservis))) };
o.un = U.jeux.map(j => { const l = gr(U, j.id); return { id: j.id, nom: j.nom, c: Object.fromEntries(CAS.map(c => [c, Object.fromEntries(['q', 'loc', 'int', 'des', 'ext'].map(q => [q, [r1(moy(l.map(x => x.c[c][q]))), r1(sd(l.map(x => x.c[c][q])))]]))])), rang: CAS.slice(0, 5).map(c => [moy(l.map(x => x.c[c].q)), c]).sort((a, b) => a[0] - b[0]).map(x => x[1]), premier: premier(l, 'q'), stable: l.every(x => CAS.every(c => x.c[c].conv)) }; });
/* où vont les trajets, pour les trois hypothèses de disparition */
const somme = l => { const f = (a, ...r) => (typeof a === 'number' ? r1(moy([a, ...r])) : Object.fromEntries(Object.keys(a).map(k => [k, f(a[k], ...r.map(x => x[k]))]))); return f(...l); };
o.dec = Object.fromEntries(['aucune', 'base', 'forte'].map(id => [id, Object.fromEntries(CAS.map(c => [c, somme(gr(U, id).map(x => x.c[c].dec))]))]));
/* 2. combinaisons */
const G = K.jeux.map(j => gr(K, j.id)), M = CAS.map(c => G.map(l => moyCas(l, c)));
o.combi = {};
CAS.forEach((c, i) => {
  const m = M[i], z = (o.combi[c] = { m: {} });
  for (const q of ['q', 'loc', 'int', 'des', 'sor', 'ent', 'ext', 'vcom', 'tr', 'pire', 'long2']) { const a = m.map(x => x[q]); z.m[q] = [0.1, 0.5, 0.9].map(p => r1(qt(a, p))).concat(r1(Math.min(...a)), r1(Math.max(...a))); }
  const f = g => Math.round((100 * m.filter(g).length) / m.length);
  z.f = { qbas: f(x => x.q < -1), q15: f(x => obj(x).q), locbas: f(x => x.loc < 0), hab: f(x => obj(x).hab), tr: f(x => obj(x).tr), tout: f(x => { const y = obj(x); return y.q && y.hab && y.tr; }), double: f(x => x.q < -1 && x.loc < 0 && x.des <= 0.5) };
  /* hasard et hypothèses : variance entre tirages d'une même combinaison, variance entre combinaisons */
  z.v = Object.fromEntries(['q', 'int'].map(q => { const w = moy(G.map(l => sd(l.map(x => x.c[c][q])) ** 2)), b = Math.max(0, sd(m.map(x => x[q])) ** 2 - w / G[0].length); return [q, [r1(Math.sqrt(w)), r1(Math.sqrt(w / G[0].length)), r1(Math.sqrt(b))]]; }));
  /* influence : part de la variance expliquée par chaque hypothèse seule, valeurs continues coupées en trois tiers ; corrigée du hasard d'un découpage en g groupes */
  z.inf = Object.fromEntries(['q', 'int'].map(q => {
    const y = m.map(x => x[q]), my = moy(y), tot = y.reduce((s, v) => s + (v - my) ** 2, 0), n = y.length;
    return [q, Object.keys(PLAGES).map(h => {
      const cont = PLAGES[h][2] === 'c', v = K.jeux.map(j => j[h]), t = cont ? [qt(v, 1 / 3), qt(v, 2 / 3)] : null, gp = {}; v.forEach((x, k) => { const a = cont ? (x < t[0] ? 'bas' : x < t[1] ? 'moyen' : 'haut') : String(x); (gp[a] = gp[a] || []).push(y[k]); });
      const g = Object.keys(gp).length, sb = Object.values(gp).reduce((s, a) => s + a.length * (moy(a) - my) ** 2, 0), e = tot > 0 ? Math.max(0, (sb - (g - 1) * ((tot - sb) / (n - g))) / tot) : 0;
      return { h, part: Math.round(100 * e), moy: Object.fromEntries(Object.entries(gp).map(([k, a]) => [k, r1(moy(a))])) };
    }).sort((a, b) => b.part - a.part)];
  }));
});
/* plan « jamais battu » : aucun autre plan, ni la ville sans plan, n'est meilleur sur les trois mesures à la fois (transit de quartier, petites rues, durée des trajets locaux) */
o.pref = Object.fromEntries(['rien', ...CAS.slice(0, 5)].map(c => [c, { q: 0, loc: 0, des: 0, bon: 0 }])); o.pref.egal = { q: 0, loc: 0, des: 0 };
G.forEach(l => {
  const l0 = l.map(x => ({ c: { ...x.c, rien: { q: 0, loc: 0, des: 0 } } })), C = ['rien', ...CAS.slice(0, 5)], Q = ['q', 'loc', 'des'];
  for (const q of Q) o.pref[premier(l0, q, C) || 'egal'][q]++;
  for (const a of C) if (!C.some(b => b !== a && Q.every(q => net(l0, b, a, q) <= 0) && Q.some(q => net(l0, b, a, q) < 0))) o.pref[a].bon++;
});
for (const a in o.pref) for (const q in o.pref[a]) o.pref[a][q] = Math.round((100 * o.pref[a][q]) / G.length);
/* 3. nombre de tirages */
const X = gr(T, 'base'); o.tirages = { n: [3, 5, 8, 12, 17], c: Object.fromEntries(CAS.map(c => [c, Object.fromEntries(['q', 'int', 'loc'].map(q => [q, [3, 5, 8, 12, 17].map(n => { const a = X.slice(0, n).map(x => x.c[c][q]); return [r1(moy(a)), r1((2.13 * sd(a)) / Math.sqrt(n))]; })]))])) };
/* 4. équilibre */
const tous = [...U.r.filter(x => x.id !== 'base'), ...K.r, ...T.r].flatMap(x => CAS.map(c => ({ id: x.id, t: x.t, cas: c, ok: x.c[c].conv, e: x.c[c].ecart }))); o.conv = { n: tous.length, ok: tous.filter(x => x.ok).length, pire: Math.max(...tous.map(x => x.e)), tag: tous.filter(x => x.e <= P.conv_ecart_max).length };
const groupe = g => { const l = tous.filter(g); return { n: l.length, ok: l.filter(x => x.ok).length, tag: l.filter(x => x.e <= P.conv_ecart_max).length, pire: Math.max(...l.map(x => x.e)) }; };
o.conv.gr = [['Réglage publié, 17 tirages', x => x.id === 'base'], ...['1', '4', '5', '2', '3', 'r'].map(c => ['', x => x.id === 'base' && x.cas === c, c]), ['50 ou 70 % de transit', x => /^t[57]0/.test(x.id)], ['15 % de voitures en plus', x => x.id === 'dem_haut'], ['Autres hypothèses, une à la fois', x => !/^(base|t[57]0|dem_haut|c\d)/.test(x.id)], ['Combinaisons', x => /^c\d/.test(x.id)]].map(([nom, g, cas]) => ({ nom, cas, ...groupe(g) }));
/* 5. part de transit face aux comptages */
const fam = {}; F.forEach(x => { const k = x.part ? Math.round(100 * x.part) + (x.tot ? 't' : '') : 'base'; (fam[k] = fam[k] || []).push(x); });
o.part = Object.entries(fam).map(([k, l]) => { const s = (g, f) => moy(l.map(x => f(x[g]))); return { id: k, part: r1(100 * moy(l.map(x => x.part_obtenue))), locaux: Math.round(6888 * moy(l.map(x => x.loc_facteur ?? 1))), ...Object.fromEntries(['compte', 'reg', 'val'].map(g => [g, { n: l[0][g].n, bon: r1(s(g, y => y.geh5)), geh: r1(s(g, y => y.geh_med)), rel: Math.round(s(g, y => y.rel_med)), abs: Math.round(s(g, y => y.abs_med)), vol: r2(s(g, y => y.mod / y.obs)) }])), cat: Object.fromEntries(Object.keys(l[0].cat).map(g => [g, { n: l[0].cat[g].n, bon: r1(moy(l.map(x => x.cat[g].geh5))), geh: r1(moy(l.map(x => x.cat[g].geh_med))), rel: Math.round(moy(l.map(x => x.cat[g].rel_med))), vol: r2(moy(l.map(x => x.cat[g].mod / x.cat[g].obs))) }])), portes: l[0].portes.map((_, i) => Math.round(moy(l.map(x => x.portes[i])))) }; });
fs.writeFileSync(H + 'robustesse/bilan.json', JSON.stringify(o));
const v = x => (x == null ? '' : String(x).replace('.', ',')), csv = (f, l) => fs.writeFileSync(H + '../' + f, '\uFEFF' + l.map(x => x.map(y => (typeof y === 'number' ? v(y) : y)).join(';')).join('\n') + '\n');
csv('robustesse_une_hypothese.csv', [['hypothese', 'cas', 'mesure', 'moyenne_pct', 'ecart_type_5_tirages'], ...o.un.flatMap(j => CAS.flatMap(c => Object.entries(j.c[c]).map(([q, [m, s]]) => [j.nom, c, q, m, s])))]);
csv('robustesse_combinaisons.csv', [['combinaison', ...Object.keys(PLAGES), 'cas', 'transit_quartier_pct', 'petites_rues_pct', 'duree_en_ville_pct', 'duree_locale_pct', 'communes_voisines_pct'], ...K.jeux.flatMap((j, k) => CAS.map((c, i) => [j.id, ...Object.keys(PLAGES).map(h => j[h] ?? 'publié'), c, ...['q', 'loc', 'int', 'des', 'ext'].map(q => r2(M[i][k][q]))]))]);
console.log(JSON.stringify(o, null, 0).length, 'octets ; équilibres stables', o.conv.ok, 'sur', o.conv.n);
