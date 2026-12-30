/* ---------- effets d'un aménagement sur le trafic (v78) ----------
   Ce qui est affiché en premier : le transit et les voitures en moins. Une baisse n'est annoncée que si elle est nette. Sinon la page dit « pas net », ou annonce la hausse.
   Net = même règle partout (sens() dans bilan.js) : au moins 8 tirages sur 10 dans le même sens, au moins 1 %, et un effet au moins égal à sa marge.
   Sur un seul tirage, la marge n'est pas connue : on prend la marge habituelle des plans publiés (médiane).
   Un effet = { m: écart en %, sd: marge, s: -1 baisse nette, 0 pas net, 1 hausse nette, n: nombre de tirages }. */
const mediane = a => {
  a = a.filter(Number.isFinite).sort((x, y) => x - y);
  return a.length ? a[a.length >> 1] : 0;
};
const effet = (m, sd, acc, n) => ({ m, sd, n, s: sens([m, sd, acc], 1) });
const per = () => (S.prd === 'offpeak' ? 'off' : 'pk');
/* petites rues : mêmes tronçons que l'indicateur « Voitures dans les petites rues » (situations.js), km parcourus par heure */
const HT = D.heuresTirages || null,
  LKM = (() => {
    const o = {};
    E0.forEach(e => {
      if (e[13] >= 0 && e[11] & 8) o[e[13]] = e[4] / 1000;
    });
    return o;
  })(),
  kmPetites = (b, ref) => (D.petitesRues || []).reduce((s, i) => s + (ref ? b.refS0 : b.ev).segFlow[i] * b.ev.scaleMult * LKM[i], 0);
const ecartP = (a, b) => (b > 1e-9 ? 100 * (a / b - 1) : 0);
/* q = transit dans les rues de quartier, vcom = voitures dans la ville, loc = voitures dans les petites rues, int = durée d'un trajet en voiture dans la ville */
function effets() {
  const c = cas(),
    gr = S.sc === 6 && !S.prop.length && !S.rules.length && S.niv === NV.actif && S.wm === 'symetrique' ? mesure(simule()) : null,
    I = gr || (c && IN[per()][c]),
    m = multi(),
    k = calc(B),
    marge = q => mediane(pourMarge(IN[per()]).map(x => x[q][1])),
    vif = { q: k.dQ, vcom: k.dV, loc: ecartP(kmPetites(B), kmPetites(B, 1)), int: k.dT[3] };
  return Object.fromEntries(
    ['q', 'vcom', 'loc', 'int'].map(q => [
      q,
      { ...verifier(recal() && ['q', 'int'].includes(q) && S.plan.ms ? effet(...S.plan.ms[q], S.plan.n) : I ? effet(...I[q].slice(0, 3), IN.n) : m && m[q + '_m'] != null ? effet(m[q + '_m'], m[q + '_sd'], 1, D.sit.n) : effet(vif[q], marge(q), 1, 1), q), carte: vif[q] },
    ]),
  );
}
const VELO = 'La baisse des voitures dans la ville vient en partie de trajets supposés passer au vélo : c\'est une hypothèse du modèle.';
/* arrondi lisible : 1 chiffre après la virgule sous 10 % */
const pcA = x => nf(Math.abs(x), Math.abs(x) < 10 ? 1 : 0),
  mar = x => '± ' + nf(x, x < 10 ? 1 : 0);
/* la phrase de tête */
function phraseEffets(x) {
  const v = x.vcom.s < 0 ? `<b>${pcA(x.vcom.m)} %</b> de voitures en moins dans la ville (${mar(x.vcom.sd)})` : '';
  const pc = phraseControle(x.q);
  if (pc) return pc + (v ? ` Il y aurait environ ${v}.` : '');
  if (x.q.s < 0) return `Environ <b>${pcA(x.q.m)} %</b> de transit en moins dans les rues de quartier (${mar(x.q.sd)})${v ? `, et ${v}` : ''}.`;
  if (x.q.s > 0) return `Le transit augmente dans les rues de quartier : environ <b>${pcA(x.q.m)} %</b> de plus (${mar(x.q.sd)}).${v ? ` Il y aurait environ ${v}.` : ''}`;
  return `L'effet sur le transit des rues de quartier n'est pas net${nonNet(x.q)}.${v ? ` Il y aurait environ ${v}.` : ''}`;
}
/* une carte de résultat : la valeur, sa marge, et si l'effet est net */
const carteEffet = (x, l, note = '') =>
  `<div class="m ${x.s < 0 ? 'bon' : x.s > 0 ? 'mauv' : 'flou'}"><b>${pct(x.m)}</b><span class="mg">${mar(x.sd)}</span><span class="v">${verdictEffet(x)}</span><div class="l">${l}</div><small>${x.n > 1 ? `Moyenne de ${x.n} tirages. Carte : ${pct(x.carte)}.` : 'Un seul tirage. Marge habituelle des plans publiés.'}${x.alerte ? ` <b>${ctlTxt(x)}</b>` : ''}${note}</small></div>`;
/* rues du plan prévues par le Département comme itinéraire de substitution */
function ruesSubst() {
  const SU = new Set(D.subst || []);
  if (S.sc >= 2 && S.sc !== 6)
    return [
      ...new Set(
        duPlan(D.plan.filtres)
          .filter(x => x.subst)
          .map(x => x.rue),
      ),
    ];
  if (!S.sc) return [];
  return [
    ...new Set(
      [...(S.sc === 6 ? duPlan(D.plan.filtres).filter(x => x.subst).map(x => x.rue) : []), ...brinsSU().filter(e => e >= 0).map(nomB)]
        .filter(n => SU.has(n)),
    ),
  ];
}
const substTxt = a =>
  `Ce plan ${S.sc === 1 || (S.sc === 6 && !S.dose.nf) ? 'change le sens de' : S.sc === 6 ? 'change ou coupe' : 'coupe'} ${plur(a.length, 'rue prévue', 'rues prévues')} par le Département comme itinéraire de substitution de l'avenue de la République : ${esc(a.join(', '))}.`;
/* contreparties : ce qui se dégrade nettement. La liste courte est un lien sous la phrase, le détail complet est dans l'onglet Résultats. */
function contreparties(x) {
  const c = cas(),
    I = c && IN[per()][c],
    r = rues().plus.length,
    s = ruesSubst().length,
    l = [];
  if (x.int.s > 0) l.push([`trajets en voiture dans la ville ${pct(x.int.dit.m)}`, `Les trajets en voiture dans la ville s'allongent d'environ ${pcA(x.int.dit.m)} % (${mar(x.int.dit.sd)}).`]);
  if (r)
    l.push([
      r > 1 ? `${r === 8 ? 'au moins ' : ''}${r} rues plus chargées` : '1 rue plus chargée',
      `${r > 1 ? `${r === 8 ? 'Au moins ' : ''}${r} rues se chargent` : '1 rue se charge'} nettement. La liste est plus bas.`,
    ]);
  if (I) {
    if (I.hp[0] > I.hm[0])
      l.push([
        `plus de trafic pour ${nf(I.hp[0])} % des habitants`,
        `Autour de chez eux, ${nf(I.hp[0])} % des habitants auraient plus de trafic et ${nf(I.hm[0])} % en auraient moins.`,
      ]);
    if (sens(I.bus, 1) > 0) l.push([`bus ${pct(I.bus[0])}`, `Les bus mettraient environ ${pcA(I.bus[0])} % de temps en plus.`]);
  }
  if (x.loc.s > 0) l.push([`petites rues ${pct(x.loc.dit.m)}`, `Toutes voitures confondues, les petites rues portent environ ${pcA(x.loc.dit.m)} % de trafic en plus (${mar(x.loc.dit.sd)}).`]);
  if (s) l.push([`${plur(s, 'rue de déviation touchée', 'rues de déviation touchées')}`, substTxt(ruesSubst())]);
  return l;
}
const lienContre = l =>
  l.length
    ? `<span class="hab">Contreparties : ${esc(
        l
          .slice(0, 2)
          .map(a => a[0])
          .join(', '),
      )}${l.length > 2 ? `, et ${plur(l.length - 2, 'autre point', 'autres points')}` : ''}. <button class="lk" data-det="res">Voir le détail</button></span>`
    : '';
const contrePane = l =>
  '<h2>Contreparties et points à vérifier</h2>' + (l.length ? `<ul>${l.map(a => `<li>${a[1]}</li>`).join('')}</ul>` : '<p>Aucune dégradation nette dans le modèle.</p>') + (S.sc ? `<p>${VELO}</p>` : '');
