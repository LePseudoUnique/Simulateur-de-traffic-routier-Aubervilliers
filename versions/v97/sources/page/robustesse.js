/* ---------- solidité des résultats, trajets qui disparaissent, effets pour les habitants (v93) ----------
   Résultats calculés d'avance par sources/robustesse.js et robustesse_bilan.js : D.robustesse. Calcul affiché : B.dec (répartition des trajets) et B.ev.conv (équilibre). */
const RO = D.robustesse || null,
  PTR = D.partTransit || null;
const DEM = {
  aucune: ['Aucun', 'Toutes les voitures restent. Seules les routes changent.'],
  '': ['Réglage publié', 'Quand la route s\'allonge, une partie des conducteurs renonce. Une partie des trajets courts passe au vélo.'],
  forte: ['Beaucoup', `En plus, ${nf(100 * NS.evap_forte)} % des trajets qui passaient par une rue fermée ou mise en sens unique disparaissent.`],
};
const HYP = { dem: 'Trajets qui disparaissent', elas: 'Conducteurs qui renoncent quand la route s\'allonge', niv: 'Report vers le vélo', part: 'Part de transit au départ', k: 'Nombre de voitures', cap: 'Capacité des rues et des feux', cong: 'Effet des bouchons', gps: 'Transit guidé par GPS', fond: 'Trafic régional', l15: 'Métro 15' };
const VALH = { aucune: 'aucun', moderee: 'réglage publié', forte: 'beaucoup', null: '21 %', '30t': '30 %', '50t': '50 %', prudent: 'prudent', central: 'central', optimiste: 'optimiste', bas: 'valeur basse', moyen: 'valeur moyenne', haut: 'valeur haute' };
const valH = (h, v) => (h === 'l15' ? (v === '1' ? 'ouvert' : 'non ouvert') : h === 'fond' ? (v === '1' ? 'estimation de la v72' : 'estimation publiée') : VALH[v] || v);
/* cas publié, seule situation où les hypothèses ont été croisées */
const casRo = () => (RO && cas() && S.sit === 'aujourdhui' && S.prd === 'peak' && RO.combi[cas()] ? cas() : null);
const de = (a, b) => (pct(a) === pct(b) ? pct(a) : `${pct(a)} à ${pct(b)}`);
/* réglages ou calcul inhabituels : [avis court du résumé, texte complet du détail]. Un calcul pas assez stable reste signalé dans le résumé. */
function avisRes() {
  const v = B.ev.conv,
    l = [];
  if (v && !(v.ok && (B.refS0.conv?.ok ?? 1))) l.push(['<b>Calcul pas assez stable.</b>', '<b>Calcul pas assez stable.</b> Les routes changent encore à la fin du calcul : ne comparez pas de petits écarts.']);
  if (S.dem) l.push(['Hypothèse modifiée.', `Hypothèse choisie : ${S.dem === 'aucune' ? 'aucun trajet ne disparaît' : 'beaucoup de trajets disparaissent'}.`]);
  if (S.tr) l.push(['Part de transit modifiée.', `Hypothèse choisie : ${nf(PTR.jeux[S.tr].part)} % de transit au départ.`]);
  return l;
}
/* une ligne sous la phrase de tête du détail */
function phraseSolide() {
  if (!changed() || !B) return '';
  const l = avisRes().map(x => x[1]),
    c = casRo();
  if (c) l.push(`Avec d'autres hypothèses, le transit de quartier varie le plus souvent de <b>${de(RO.combi[c].m.q[0], RO.combi[c].m.q[2])}</b>. <button class="lk" data-det="sol">Solidité</button>`);
  return l.length ? `<span class="hab" id="sol">${l.join(' ')}</span>` : '';
}
/* où sont passés les trajets : chaque voiture n'est comptée qu'une fois */
function decPane(d = B.dec, titre = 'Où vont les trajets') {
  if (!d) return '';
  const t = d.transit,
    q = d.kmQuartier,
    r = x => x.velo + x.bus + x.l15 + x.retrait,
    n = x => nf(x, Math.abs(x) < 10 ? 1 : 0);
  const li = (a, x) => [
    ['Trajets par heure, avant', a.avant],
    ...(a.contournent == null ? [] : [['Contournent la ville', -a.contournent], ['Se mettent à la traverser', a.reviennent]]),
    ['Passent au vélo (hypothèse)', -a.retires.velo],
    ['Prennent le bus de l\'avenue de la République (hypothèse)', -a.retires.bus],
    ['Prennent la ligne 15 (hypothèse)', -a.retires.l15],
    ['Renoncent ou changent de mode, sans qu\'on sache lequel (hypothèse)', -a.retires.retrait],
    ['Trajets par heure, après', a.apres],
  ].filter((y, i, l) => !i || i === l.length - 1 || Math.abs(y[1]) >= 0.05).map(y => tr(y[0], (y[1] < 0 ? '−' : '') + n(Math.abs(y[1]))));
  return (
    h2t(titre, `Transit : ${n(t.avant)} voitures par heure avant, ${n(t.apres)} après`) + `<p>Une voiture qui change de rue n'a pas disparu. Chaque trajet est compté une seule fois.</p>` +
    '<h3>Transit qui traverse la ville</h3>' + tb(th('', 'Voitures par heure'), li(t)) +
    '<h3>Trajets des habitants et des visiteurs</h3>' + tb(th('', 'Voitures par heure'), li(d.local)) +
    (q.avant >= 0.5
      ? '<h3>Transit dans les rues de quartier</h3>' +
        tb(th('', 'Km par heure'), [
          tr('Avant', n(q.avant)),
          tr('Passe par une autre rue de la ville', (q.itineraire > 0 ? '−' : '+') + n(Math.abs(q.itineraire))),
          tr('Contourne la ville', (q.contournent > 0 ? '−' : '+') + n(Math.abs(q.contournent))),
          ...(q.retires >= 0.05 ? [tr('Trajet disparu (hypothèse)', '−' + n(q.retires))] : []),
          tr('Après', n(q.apres)),
        ]) +
        (B && d === B.dec && B.refS0.vkmTousQuartiers ? `<p>Dans ces rues, le transit ne fait que <b>${nf((100 * B.refS0.vkmTrQuartiers) / B.refS0.vkmTousQuartiers, 1)} %</b> des kilomètres parcourus. Le reste vient de trajets qui partent de la ville ou y arrivent. Toutes voitures confondues, l'écart est de ${pct(100 * (B.ev.vkmTousQuartiers / B.refS0.vkmTousQuartiers - 1))}.</p>` : '')
      : '')
  );
}
/* temps et distances des trajets locaux, par quartier, pour le calcul affiché */
const dansC = (la, lo, c) => c.some(a => { let k = false; for (let i = 0, m = a.length - 1; i < a.length; m = i++) if (a[i][1] > la !== a[m][1] > la && lo < ((a[m][0] - a[i][0]) * (la - a[i][1])) / (a[m][1] - a[i][1]) + a[i][0]) k = !k; return k; });
let QCP = null;
function quartierCouples() {
  const N = D.sim.nodes, m = {}, q = n => (m[n] ??= D.habitants.quartiers.findIndex(x => dansC(N[n][0], N[n][1], x.contour)));
  return (QCP ??= ['transit_pur', 'echange_sortant', 'echange_entrant', 'interne'].flatMap((k, c) => D.sim.od[k].map(x => [c, c === 2 ? q(x[1]) : c ? q(x[0]) : -1])));
}
function habPane() {
  const A = B.refS0.couples, Z = B.ev.couples;
  if (!A || !Z || !changed()) return '';
  const L = [0, 1, 2, 3].map(() => ({ p: 0, t0: 0, t1: 0, d0: 0, d1: 0, g: 0 })), Q = D.habitants.quartiers.map(q => ({ nom: q.nom, p: 0, t0: 0, t1: 0 }));
  quartierCouples().forEach(([c, q], i) => {
    const p = A.p[i];
    if (!c || !(p > 0) || !(A.duree[i] > 0) || !(Z.duree[i] > 0)) return;
    for (const x of [L[c], ...(q >= 0 ? [Q[q]] : [])]) (x.p += p), (x.t0 += p * A.duree[i]), (x.t1 += p * Z.duree[i]), (x.d0 += p * A.dist[i]), (x.d1 += p * Z.dist[i]);
    if (Z.duree[i] - A.duree[i] > 120) L[c].g += p;
  });
  const e = x => 100 * (x.t1 / x.t0 - 1), mn = s => nf(s / 60, 1) + ' min', qs = Q.filter(x => x.p > 0).sort((a, b) => e(b) - e(a)), ligne = x => tr(esc(x.nom), mn(x.t0 / x.p), mn(x.t1 / x.p), pct(e(x)));
  const voisin = z => E0.reduce((s, x, i) => s + (!(D.sim.nodes[x[0]][2] && D.sim.nodes[x[1]][2]) && !(x[11] & 2048) ? z.usageEdges[i] * z.scaleMult * x[4] / 1000 : 0), 0), v0 = voisin(B.refS0), v1 = voisin(B.ev);
  return (
    h2t('Accès à la ville en voiture', `Entrer ${pct(e(L[2]))}, sortir ${pct(e(L[1]))}`) + '<p>Mêmes trajets, avant et après. Un seul tirage : le détail par quartier est un ordre de grandeur.</p>' +
    tb(th('Trajets', 'Durée avant', 'Après', 'Écart', 'Distance', 'Allongés de plus de 2 min'), [[2, 'Entrer dans la ville'], [1, 'Sortir de la ville'], [3, 'Aller d\'un quartier à l\'autre']].map(([c, t]) => tr(t, mn(L[c].t0 / L[c].p), mn(L[c].t1 / L[c].p), pct(e(L[c])), pct(100 * (L[c].d1 / L[c].d0 - 1)), nf((100 * L[c].g) / L[c].p) + ' %'))) +
    `<details class="src"><summary>Par quartier, du plus pénalisé au moins pénalisé</summary>${tb(th('Quartier', 'Durée avant', 'Après', 'Écart'), qs.map(ligne))}<p>Tous les trajets en voiture qui partent du quartier ou y arrivent.</p></details>` +
    `<p>Communes voisines, hors autoroutes : ${pct(100 * (v1 / v0 - 1))} de kilomètres parcourus, soit ${v1 >= v0 ? '+' : '−'}${nf(Math.abs(v1 - v0))} km par heure. Le modèle connaît mal ces rues : aucun comptage n'y sert au réglage.</p>`
  );
}
/* onglet « Solidité » */
function solPaneV93() {
  if (!RO) return '<p>Calcul de solidité absent de cette page.</p>';
  const C = RO.cas, c = casRo(), nom = k => NOMC[k], f = x => nf(x) + ' %', pb = RO.part.find(p => p.id === 'base');
  const ref = c || '1', ex = q => `${nom(ref)} : ${de(RO.combi[ref].m[q][0], RO.combi[ref].m[q][2])}`;
  const inf = (k, q) => RO.combi[k].inf[q].filter(x => x.part >= 5).slice(0, 3);
  return (
    `<p><b>Ce que cette page vérifie.</b> ${RO.n_combi} combinaisons d'hypothèses plausibles, sur les mêmes 5 tirages. Ville d'aujourd'hui, heure de pointe. « 8 sur 10 » : la fourchette de huit combinaisons sur dix, sans les extrêmes. Ce ne sont pas des probabilités : ces hypothèses n'ont pas été mesurées.</p>` +
    h2t('Transit dans les rues de quartier', ex('q')) +
    tb(th('Plan', 'Réglage publié', '8 sur 10', 'Extrêmes'), C.map(k => tr(nom(k), pct(RO.base[k].q[0]) + ' ± ' + nf(RO.base[k].q[1]), de(RO.combi[k].m.q[0], RO.combi[k].m.q[2]), de(RO.combi[k].m.q[3], RO.combi[k].m.q[4])))) +
    h2t('Durée des trajets en voiture dans la ville', ex('int')) +
    tb(th('Plan', 'Réglage publié', '8 sur 10', 'Extrêmes'), C.map(k => tr(nom(k), pct(RO.base[k].int[0]) + ' ± ' + nf(RO.base[k].int[1], 1), de(RO.combi[k].m.int[0], RO.combi[k].m.int[2]), de(RO.combi[k].m.int[3], RO.combi[k].m.int[4])))) +
    h2t('Dans combien de combinaisons', `Les trois objectifs ensemble : ${f(Math.max(...C.map(k => RO.combi[k].f.tout)))} au plus`) +
    tb(th('Plan', 'Moins de transit de quartier', 'Moins de voitures dans les petites rues', 'Durée des trajets préservée', 'Les trois objectifs'), C.map(k => tr(nom(k), f(RO.combi[k].f.qbas), f(RO.combi[k].f.locbas), f(RO.combi[k].f.hab), f(RO.combi[k].f.tout)))) +
    h2t('Quel plan arrive premier', 'Selon ce qu\'on regarde') + '<p>Un plan est premier seulement si l\'écart avec le suivant dépasse la marge entre tirages et l\'imprécision du calcul. « Jamais battu » : aucun autre choix n\'est meilleur à la fois sur le transit, les petites rues et la durée des trajets.</p>' +
    tb(th('', 'Moins de transit', 'Moins de voitures dans les petites rues', 'Trajets les plus courts', 'Jamais battu'), ['rien', '1', '4', '5', '2', '3', 'egal'].map(k => tr(k === 'rien' ? 'Ne rien changer' : k === 'egal' ? 'Pas départagés' : nom(k), f(RO.pref[k].q), f(RO.pref[k].loc), f(RO.pref[k].des), RO.pref[k].bon == null ? '' : f(RO.pref[k].bon)))) +
    h2t('Les hypothèses qui comptent le plus', inf(ref, 'q')[0] ? `${nom(ref)} : ${HYP[inf(ref, 'q')[0].h].toLowerCase()}` : '') +
    tb(th('Plan', 'Pour le transit de quartier', 'Pour la durée des trajets'), C.map(k => tr(nom(k), ...['q', 'int'].map(q => inf(k, q).map(x => { const l = Object.entries(x.moy).sort((a, b) => b[1] - a[1]); return `${HYP[x.h]} : ${pct(l[0][1])} si ${valH(x.h, l[0][0])}, ${pct(l.at(-1)[1])} si ${valH(x.h, l.at(-1)[0])}`; }).join('<br>') || 'Aucune ne domine')))) +
    h2t('Le hasard des tirages', `De ${RO.tirages.n[0]} à ${RO.tirages.n.at(-1)} tirages`) + '<p>Marge à 95 % environ sur la moyenne, selon le nombre de tirages. Elle diminue quand on en ajoute.</p>' +
    tb(th('Transit de quartier', ...RO.tirages.n.map(n => n + ' tirages')), C.map(k => tr(nom(k), ...RO.tirages.c[k].q.map(x => `${pct(x[0])} ± ${nf(x[1])}`)))) +
    tb(th('Écart type sur le transit', 'Dû au hasard (5 tirages)', 'Dû aux hypothèses'), C.map(k => tr(nom(k), nf(RO.combi[k].v.q[1], 1) + ' points', nf(RO.combi[k].v.q[2], 1) + ' points'))) +
    h2t('Quelle est la vraie part de transit ?', 'Jamais mesurée') + '<p>Personne ne l\'a mesurée. Le modèle donne ' + nf(pb.part) + ' % des voitures de la ville. D\'autres parts ont été imposées, le transit a été réglé à nouveau, puis comparé aux mêmes chiffres.</p>' +
    tb(th('Part imposée', 'Trajets locaux', 'Volume, points du réglage', 'Bonnes notes', 'Volume, autres points', 'Bonnes notes'), [pb, ...RO.part.filter(p => p !== pb)].map(p => tr(p.id === 'base' ? nf(p.part) + ' % (publié)' : nf(p.part) + ' %', nf(p.locaux) + '/h', '×' + nf(p.reg.vol, 2), nf(p.reg.bon) + ' sur ' + p.reg.n, '×' + nf(p.val.vol, 2), nf(p.val.bon) + ' sur ' + p.val.n))) +
    '<p>Volume : total du modèle divisé par le total compté ou étudié. 1 = juste.</p>' + (PTR?.lecture ? `<p>${PTR.lecture}</p>` : '') +
    h2t('Une hypothèse à la fois', RO.n_un + ' calculs') +
    `<p>Transit de quartier, puis durée des trajets en ville.</p>${tb(th('Hypothèse', ...C.map(nom)), RO.un.map(j => tr(esc(j.nom), ...C.map(k => pct(j.c[k].q[0]) + ', ' + pct(j.c[k].int[0])))))}` +
    h2t('Stabilité du calcul', B?.ev.conv ? `Calcul affiché ${B.ev.conv.ok ? 'stable' : 'pas assez stable'}` : '') +
    (B?.ev.conv ? `<p>Calcul affiché : ${B.ev.conv.ok ? 'stable' : '<b>pas assez stable</b>'}. Après ${B.ev.conv.etapes} étapes, les conducteurs pourraient encore gagner ${nf(100 * B.ev.conv.ecart, 3)} % de temps au total en changeant de route. Le guide britannique demande moins de 0,1 % (${lienS('https://www.gov.uk/government/publications/tag-unit-m3-1-highway-assignment-modelling', 'TAG M3.1')}).</p>` : '') +
    `<p>Calculs de solidité : ${nf(RO.conv.ok)} assez stables sur ${nf(RO.conv.n)}. Les autres ont surtout plus de voitures ou 35 filtres. Avec quatre fois plus d'étapes, les plans publiés bougent de ${nf(RO.precision.q, 1)} points de transit au plus, pour un tirage. Deux plans plus proches que cela ne sont pas départagés.</p>`
  );
}
