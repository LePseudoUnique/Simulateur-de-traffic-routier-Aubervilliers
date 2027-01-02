/* ---------- bilan : les mêmes indicateurs pour tous les aménagements (v63) ---------- */
let IN = D.sit.sit[S.sit].ind;
const CAS = NOMC;
const IK = [
  ['loc', 'Voitures dans les petites rues', -1, 'km parcourus'],
  ['coll', 'Voitures dans les rues collectrices', -1, 'km parcourus'],
  ['axe', 'Voitures sur les grands axes', 0, 'km parcourus'] /* v82 : ni bien ni mal, c'est là que le trafic doit aller */,
  ['q', 'Transit dans les rues de quartier', -1, 'km parcourus'],
  ['vcom', 'Voitures dans la ville', -1, ''],
  ['int', 'Durée des trajets en voiture dans la ville', -1, ''],
  ['att', 'Temps perdu aux feux et dans les bouchons', -1, 'par trajet dans la ville'],
  ['bus', 'Durée des bus dans la ville', -1, 'toutes les lignes de jour'],
  ['hd', 'Habitants : trafic autour de chez eux', 1, 'hm', 'hp', ' %'],
  ['ed', 'Écoles et crèches : trafic autour', 1, 'em', 'ep', ''],
];
/* casPub : le cas publié affiché, quel que soit le moment ; cas : seulement à l'heure de pointe et en journée */
const cas = () => (['peak', 'offpeak'].includes(S.prd) ? casPub() : null);
const casPub = () =>
  !IN ||
  S.sit === 'date' ||
  S.sc === 6 ||
  recal() ||
  S.rules.length ||
  S.l15 ||
  S.wm !== 'symetrique' ||
  S.dem ||
  S.tr ||
  (NV && S.niv !== NV.actif)
    ? null
    : S.rep
      ? IN.pk[casProjet()]
        ? casProjet()
        : null
      : S.sc
        ? cid()
        : SEUL()
          ? '0'
          : null;
const sens = (x, g) => (x[2] < 0.8 || Math.abs(x[0]) < 1 || Math.abs(x[0]) < x[1] ? 0 : Math.sign(x[0]) * g);
const pv = (x, k) => (k.length > 4 ? '' : pct(x[0]) + ' ± ' + nf(x[1], x[1] < 10 ? 1 : 0));
const pair = (o, k) => `${nf(o[k[3]][0])}${k[5]} avec moins de trafic, ${nf(o[k[4]][0])}${k[5]} avec plus`;
function bilan() {
  const c = cas();
  if (!c)
    return changed() && IN
      ? "<h2>Gains et contreparties</h2><p>Ce bilan existe pour chaque aménagement seul, et pour le projet République seul ou avec les 12 sens uniques, à l'heure de pointe moyenne ou en journée.</p>"
      : '';
  const o = IN[S.prd === 'offpeak' ? 'off' : 'pk'][c],
    G = { 1: [], '-1': [], 0: [] };
  IK.filter(k => k[2]).forEach(k => G[sens(o[k[0]], k[2])].push(k));
  const li = k =>
      `<li><b>${k.length > 4 ? pair(o, k) : pv(o[k[0]], k)}</b><span>${k[1]}${k.length < 5 && k[3] ? ` (${k[3]})` : ''}${k[0] === 'ed' ? `, sur ${IN.ecoles}` : ''}</span></li>`,
    b = (t, l, cl) => `<section class="${cl}"><h3>${t}</h3>${l.length ? `<ul>${l.map(li).join('')}</ul>` : '<p>Rien de net.</p>'}</section>`;
  return `<h2>Gains et contreparties</h2><p>${relI('ko', 14)} Simples estimations du modèle, moyenne de ${IN.n} tirages. Un effet est dit net si au moins 8 tirages sur 10 vont dans le même sens et si l\'effet dépasse sa marge (±).</p><div class="bil">${b("Ce qui s'améliore", G[1], 'dn')}${b('Ce qui se dégrade', G[-1], 'up')}</div>${G[0].length ? `<details class="src"><summary>Pas d'effet net (${G[0].length})</summary><ul class="bn">${G[0].map(li).join('')}</ul></details>` : ''}<p><b>${pv(o.axe, IK.find(k => k[0] === 'axe'))}</b> de voitures sur les grands axes. Ce n'est compté ni comme un gain ni comme un défaut\u00a0: c'est là que le trafic doit aller.</p>`;
}
function repereSecu() {
  if (!IN) return '';
  return `${h2t('Repères sur la sécurité', `${nf(IN.victimes)} victimes de ${IN.ans[0]} à ${IN.ans[1]}`)}<p>${relI('ok', 14)} De ${IN.ans[0]} à ${IN.ans[1]}, ${nf(IN.victimes20)} des ${nf(IN.victimes)} victimes d'accidents l'ont été dans les rues prévues à 20 km/h.</p><p>${relI('mid', 14)} À Londres, les quartiers à trafic limité ont eu 35 % de blessés en moins, sans hausse nette sur les rues voisines (<a href="https://researchonline.lshtm.ac.uk/id/eprint/4676732" target="_blank" rel="noopener">étude 2012-2024</a>). Ce résultat ne se transpose pas directement à Aubervilliers.</p>`;
}
const tqv = x => (x[1] > 50 ? 'trop variable' : pct(x[0]) + ' ± ' + nf(x[1]));
const bilCmp = () => {
  if (!IN) return '';
  const o = IN[S.prd === 'offpeak' ? 'off' : 'pk'],
    K = [...(SEUL() ? ['0'] : []), ...(S.sit === 'chantier' ? [] : ORDV), ...['r', 'r1'].filter(k => o[k])];
  return (
    h2t('Tous les indicateurs, côte à côte', IK.length + ' indicateurs') + '<p>Moyenne de ' +
    IN.n +
    " tirages ± écart type. Habitants : trafic en baisse ou en hausse d'au moins 10 % autour de chez eux. Écoles : au moins 20 %.</p>" +
    tb(
      th('Indicateur', ...K.map(k => CAS[k])),
      IK.map(k =>
        tr(
          k[1],
          ...K.map(c => {
            const x = o[c],
              s = sens(x[k[0]], k[2]);
            return `<span class="${s > 0 ? 'dn' : s < 0 ? 'up' : 'tag'}">${k.length > 4 ? nf(x[k[3]][0]) + k[5] + ' moins<br>' + nf(x[k[4]][0]) + k[5] + ' plus' : pv(x[k[0]], k)}</span>`;
          }),
        ),
      ),
    )
  );
};
