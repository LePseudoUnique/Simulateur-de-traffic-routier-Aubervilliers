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
const VALH = { aucune: 'aucun', moderee: 'hypothèse de base', forte: 'beaucoup', null: '21 %', '30t': '30 %', '50t': '50 %', prudent: 'prudent', central: 'central', optimiste: 'optimiste', bas: 'valeur basse', moyen: 'valeur moyenne', haut: 'valeur haute' };
/* valeurs basse, moyenne et haute, dites avec les mots de l'hypothèse (v103) */
const VALB = { k: ['moins de voitures', 'nombre de voitures de base', 'plus de voitures'], cap: ['rues et feux moins efficaces', 'rues et feux de base', 'rues et feux plus efficaces'], cong: ['bouchons moins pénalisants', 'bouchons de base', 'bouchons plus pénalisants'], gps: ['peu de GPS', 'GPS, valeur moyenne', 'beaucoup de GPS'], elas: ['peu renoncent', 'renoncement moyen', 'beaucoup renoncent'] };
const valH = (h, v) => (VALB[h] ? VALB[h][['bas', 'moyen', 'haut'].indexOf(v)] : h === 'l15' ? (v === '1' ? 'ouvert' : 'non ouvert') : h === 'fond' ? (v === '1' ? 'estimation de la v72' : 'estimation publiée') : VALH[v] || v);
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
/* page « Solidité des plans », réécrite en v103 pour être lue sans vocabulaire technique.
   Les fréquences sont données en nombre de calculs (« 46 fois sur 48 »), jamais en pourcentage. Les mots de la première section viennent des seuils de MOTF et de motDuree. */
const fois = x => Math.round((x * RO.n_combi) / 100),
  MOTF = [[100, 'Oui, toujours'], [90, 'Oui, presque toujours'], [70, 'Oui, souvent'], [50, 'Une fois sur deux ou un peu plus'], [0, 'Rarement']],
  motF = x => MOTF.find(y => x >= y[0])[1],
  pctA = x => nf(Math.abs(x), Math.abs(x) < 1 ? 1 : 0);
/* un intervalle en toutes lettres ; x : borne basse, y : borne haute */
const enMots = (x, y) => (y <= 0 ? `de ${pctA(y)} à ${pctA(x)} % de moins` : x >= 0 ? `de ${pctA(x)} à ${pctA(y)} % de plus` : `entre ${pctA(x)} % de moins et ${pctA(y)} % de plus`);
const motDuree = y => (y <= 2 ? 'Non, ou très peu' : y <= 10 ? 'Oui, un peu' : 'Oui, beaucoup');
function solPaneV93() {
  if (!RO) return '<p>Calcul de solidité absent de cette page.</p>';
  const C = RO.cas, c = casRo(), nom = k => NOMC[k], N = RO.n_combi, f = x => nf(fois(x)), m = (k, q) => RO.combi[k].m[q], pb = RO.part.find(p => p.id === 'base');
  const ref = c || '1', ex = q => `${nom(ref)} : ${de(m(ref, q)[0], m(ref, q)[2])}`;
  const inf = (k, q) => RO.combi[k].inf[q].filter(x => x.part >= 5).slice(0, 3);
  const cote = Math.floor(0.1 * (N - 1)) + 1, garde = N - 2 * cote; /* calculs laissés de chaque côté de la fourchette 10 % - 90 % */
  const un = (id, k) => RO.un.find(x => x.id === id)?.c[k].q[0];
  const haut = C.filter(k => RO.base[k].q[0] < m(k, 'q')[0]);
  const table = (q, d) => tb(th('Plan', 'Chiffre annoncé', 'Le plus souvent', 'Du plus bas au plus haut'), C.map(k => tr(nom(k), pct(RO.base[k][q][0]) + ' ± ' + nf(RO.base[k][q][1], d), de(m(k, q)[0], m(k, q)[2]), de(m(k, q)[3], m(k, q)[4]))));
  return (
    `<p><b>Et si l'outil se trompait sur un point ?</b> Pour prévoir l'effet d'un plan, il faut supposer des choses que personne n'a mesurées ici. Par exemple : combien de conducteurs passeront au vélo, ou combien ne font que traverser la ville. Ce sont des hypothèses.</p>` +
    `<p>Chaque plan a donc été recalculé <b>${N} fois</b>, en changeant ces hypothèses à chaque fois. Si l'effet reste le même presque partout, on peut compter dessus. S'il change beaucoup, il faut rester prudent.</p>` +
    h2t('Ce qu\'on peut retenir', `${nom(ref)} : moins de transit ${f(RO.combi[ref].f.qbas)} fois sur ${N}`) +
    '<p>Le transit, ce sont les voitures qui traversent la ville sans s\'y arrêter.</p>' +
    `<div class="retenir">${C.map(k => `<div><h3>${nom(k)}</h3><p><b>Moins de transit dans les rues de quartier ?</b> ${motF(RO.combi[k].f.qbas)} : ${f(RO.combi[k].f.qbas)} calculs sur ${N}. Le plus souvent, ${enMots(m(k, 'q')[0], m(k, 'q')[2])}.</p><p><b>Des trajets en voiture plus longs dans la ville ?</b> ${motDuree(m(k, 'int')[2])}. Le plus souvent, ${enMots(m(k, 'int')[0], m(k, 'int')[2])}.</p></div>`).join('')}</div>` +
    `<p>Ville d'aujourd'hui, à l'heure de pointe. Ces nombres ne sont pas des probabilités : « 46 fois sur 48 » compte des calculs, pas des chances de réussite.</p>`.replace('46 fois sur 48', `${f(RO.combi[ref].f.qbas)} fois sur ${N}`) +
    h2t('Transit dans les rues de quartier', ex('q')) +
    `<p><b>Chiffre annoncé</b> : celui du reste de l'outil, avec les hypothèses de base. Le ± est l'effet du hasard.<br><b>Le plus souvent</b> : le résultat de ${garde} calculs sur ${N}, sans les ${cote} plus bas ni les ${cote} plus hauts.<br><b>Du plus bas au plus haut</b> : tous les calculs, même les plus extrêmes.</p>` +
    table('q', 0) +
    (haut.length
      ? `<p><b>À savoir.</b> Pour ${haut.map(k => `« ${nom(k)} »`).join(' et ')}, le chiffre annoncé est plus favorable que presque tous les autres calculs. Retenez plutôt la colonne « Le plus souvent ».${un('dem_bas', haut[0]) != null ? ` L'effet dépend beaucoup du nombre de voitures. Pour « ${nom(haut[0])} », il est de ${pct(RO.base[haut[0]].q[0])} avec les hypothèses de base, de ${pct(un('dem_bas', haut[0]))} avec 15 % de voitures en moins et de ${pct(un('dem_haut', haut[0]))} avec 15 % de voitures en plus.` : ''}</p>`
      : '') +
    h2t('Durée des trajets en voiture dans la ville', ex('int')) +
    '<p>Un signe + veut dire que les trajets durent plus longtemps. Les colonnes se lisent comme dans le tableau du transit.</p>' +
    table('int', 1) +
    h2t('Combien de fois chaque objectif est atteint', `Les trois ensemble : ${f(Math.max(...C.map(k => RO.combi[k].f.tout)))} fois sur ${N} au mieux`) +
    `<p>Nombre de calculs, sur ${N}. L'outil se fixe trois objectifs : au moins ${nf(NS.bilan_min_quartiers_drop_pct)} % de transit en moins dans les rues de quartier, des trajets à peine plus longs pour les habitants, et un passage par la ville moins intéressant pour le transit.</p>` +
    tb(th('Plan', `Objectif 1 : ${nf(NS.bilan_min_quartiers_drop_pct)} % de transit en moins`, 'Objectif 2 : trajets préservés', 'Objectif 3 : transit découragé', 'Les trois ensemble', 'Moins de voitures dans les petites rues'), C.map(k => tr(nom(k), ...['q15', 'hab', 'tr', 'tout', 'locbas'].map(x => f(RO.combi[k].f[x]))))) +
    h2t('Quel plan arrive premier', 'Selon ce qu\'on regarde') + `<p>Nombre de fois, sur ${N} calculs, où chaque choix arrive en tête. Quand deux plans sont trop proches, on ne les départage pas. « Aucun choix ne fait mieux partout » : aucun autre n'est meilleur à la fois sur le transit, les petites rues et la durée des trajets.</p>` +
    tb(th('', 'Moins de transit', 'Moins de voitures dans les petites rues', 'Trajets les plus courts', 'Aucun choix ne fait mieux partout'), ['rien', '1', '4', '5', '2', '3', 'egal'].map(k => tr(k === 'rien' ? 'Ne rien changer' : k === 'egal' ? 'Trop proches pour trancher' : nom(k), f(RO.pref[k].q), f(RO.pref[k].loc), f(RO.pref[k].des), RO.pref[k].bon == null ? '' : f(RO.pref[k].bon)))) +
    h2t('Ce qui fait le plus changer le résultat', inf(ref, 'q')[0] ? `${nom(ref)} : ${HYP[inf(ref, 'q')[0].h].toLowerCase()}` : '') +
    '<p>Pour chaque plan, les hypothèses qui pèsent le plus, avec l\'effet moyen dans chaque cas.</p>' +
    tb(th('Plan', 'Transit dans les rues de quartier', 'Durée des trajets'), C.map(k => tr(nom(k), ...['q', 'int'].map(q => inf(k, q).map(x => { const l = Object.entries(x.moy).sort((a, b) => b[1] - a[1]); return `${HYP[x.h]} : ${pct(l[0][1])} (${valH(x.h, l[0][0])}), ${pct(l.at(-1)[1])} (${valH(x.h, l.at(-1)[0])})`; }).join('<br>') || 'Aucune ne domine')))) +
    h2t('L\'effet du hasard', `De ${RO.tirages.n[0]} à ${RO.tirages.n.at(-1)} tirages`) + '<p>Les trajets simulés sont tirés au sort, un peu comme les personnes interrogées dans un sondage. Un autre tirage donne un résultat un peu différent. Plus on fait de tirages, plus la marge (±) diminue. Cette marge est à 95 % environ.</p>' +
    tb(th('Transit de quartier', ...RO.tirages.n.map(n => n + ' tirages')), C.map(k => tr(nom(k), ...RO.tirages.c[k].q.map(x => `${pct(x[0])} ± ${nf(x[1])}`)))) +
    '<p>D\'où vient l\'incertitude sur le transit ? Plus le nombre est grand, plus le résultat change (écart type, en points).</p>' +
    tb(th('Plan', 'À cause du hasard (5 tirages)', 'À cause des hypothèses'), C.map(k => tr(nom(k), nf(RO.combi[k].v.q[1], 1) + ' points', nf(RO.combi[k].v.q[2], 1) + ' points'))) +
    h2t('Quelle est la vraie part de transit ?', 'Jamais mesurée') + '<p>Personne n\'a mesuré combien de voitures traversent la ville sans s\'y arrêter. Le modèle trouve ' + nf(pb.part) + ' % des voitures. D\'autres parts ont été essayées, puis comparées aux mêmes comptages et aux mêmes études de trafic.</p>' +
    tb(th('Part de transit essayée', 'Trajets des habitants et visiteurs', 'Trafic total, points du réglage', 'Points bien reproduits', 'Trafic total, autres points', 'Points bien reproduits'), [pb, ...RO.part.filter(p => p !== pb)].map(p => tr(p.id === 'base' ? nf(p.part) + ' % (annoncé)' : nf(p.part) + ' %', nf(p.locaux) + '/h', '×' + nf(p.reg.vol, 2), nf(p.reg.bon) + ' sur ' + p.reg.n, '×' + nf(p.val.vol, 2), nf(p.val.bon) + ' sur ' + p.val.n))) +
    '<p>Trafic total : ×1 veut dire que le modèle trouve autant de voitures que le terrain, ×2 deux fois trop. Un point est bien reproduit quand l\'écart est faible (indicateur GEH sous 5).</p>' + (PTR?.lecture ? `<p>${PTR.lecture}</p>` : '') +
    h2t('Une hypothèse changée à la fois', RO.n_un + ' calculs') +
    `<p>Ici, une seule hypothèse change et toutes les autres restent celles de base. Premier chiffre : transit dans les rues de quartier. Second chiffre : durée des trajets en ville.</p>${tb(th('Hypothèse', ...C.map(nom)), RO.un.map(j => tr(j.id === 'base' ? 'Hypothèses de base (chiffre annoncé)' : esc(j.nom), ...C.map(k => pct(j.c[k].q[0]) + ', ' + pct(j.c[k].int[0])))))}` +
    h2t('Stabilité du calcul', B?.ev.conv ? `Calcul affiché ${B.ev.conv.ok ? 'stable' : 'pas assez stable'}` : '') +
    (B?.ev.conv ? `<p>Calcul affiché : ${B.ev.conv.ok ? 'stable' : '<b>pas assez stable</b>'}. Après ${B.ev.conv.etapes} étapes, les conducteurs pourraient encore gagner ${nf(100 * B.ev.conv.ecart, 3)} % de temps au total en changeant de route. Le guide britannique demande moins de 0,1 % (${lienS('https://www.gov.uk/government/publications/tag-unit-m3-1-highway-assignment-modelling', 'TAG M3.1')}).</p>` : '') +
    `<p>Tous les calculs de cette page : ${nf(RO.conv.ok)} assez stables sur ${nf(RO.conv.n)}. Les autres ont surtout plus de voitures ou 35 filtres. Avec quatre fois plus d'étapes, les plans publiés bougent de ${nf(RO.precision.q, 1)} points de transit au plus, pour un tirage. Deux plans plus proches que cela ne sont pas départagés.</p>`
  );
}
