/* ce que la recherche a trouvé, et son écart avec le changement demandé seul */
const impose = () => (S.rules.length ? (S.rules.length > 1 ? 'Vos changements seuls' : 'Votre changement seul') : S.dose.fi || S.dose.v20 ? 'Vos réglages sans sens unique' : 'Sans sens unique'),
  pmS = x => `${pct(x[0])} ± ${nf(x[1], 1)}`;
/* trois issues : bonne réponse, réponse partielle (mieux que le changement seul, mais un défaut reste), rien */
function issue(p) {
  if (!p.bon) return ['Aucune bonne réponse trouvée', ''];
  const l = [
    sens(p.ms.q, 1) < 0 ? '' : sens(p.ms.q, 1) > 0 ? 'le transit augmente quand même par rapport à la ville de départ' : 'le transit ne baisse pas nettement par rapport à la ville de départ',
    p.ms.int[0] > NS.bilan_max_interne_pen_pct ? `les trajets en ville s'allongent de ${pcA(p.ms.int[0])} %` : '',
  ].filter(Boolean);
  return l.length ? [sens(p.ms.q, 1) > 0 ? 'Aucune bonne réponse, la hausse est seulement limitée' : 'Réponse partielle', `Elle fait mieux que ${S.rules.length ? 'votre changement seul' : 'vos réglages seuls'}, mais ${l.join(' et ')}.`] : ['Réponse trouvée', ''];
}
function reponseTxt() {
  const p = S.plan,
    [t, d] = issue(p);
  return p.bon
    ? `<span><b>${t} : ${plur(Object.keys(OPT.parRue(D.sim, p.brins)).length, 'rue change', 'rues changent')} de sens.</b> ${d} ${impose()} : transit de quartier ${pmS(p.seul.q)}, trajets ${pmS(p.seul.int)}. Avec la réponse : ${pmS(p.ms.q)}, trajets ${pmS(p.ms.int)}.</span><button data-al="voir">Voir les rues</button>`
    : `<span><b>${t}.</b> Aucun ensemble de sens uniques essayé ne réduit nettement le transit dans ce cas. La carte montre ${S.rules.length ? 'votre changement seul' : 'vos réglages seuls'} : transit de quartier ${pmS(p.seul.q)}, trajets ${pmS(p.seul.int)}. Essayez l'autre sens, un seul tronçon, ou des filtres.</span>`;
}
const cap = e => {
  const a = D.sim.nodes[E0[e][1]],
    b = D.sim.nodes[E0[e][0]],
    y = b[0] - a[0],
    x = (b[1] - a[1]) * 0.657;
  return Math.abs(y) > Math.abs(x) ? (y > 0 ? 'vers le nord' : 'vers le sud') : x > 0 ? "vers l'est" : "vers l'ouest";
};
function planPane() {
  if (!recal()) return "<p>Aucune réponse calculée pour l'instant.</p>";
  const p = S.plan,
    R = parRue(p.brins);
  return (
    `<h2>${issue(p)[0]}</h2>${issue(p)[1] ? `<p>${issue(p)[1]}</p>` : ''}` +
    tb(th('Par rapport à la ville de départ', impose(), ...(p.bon ? ['Avec la réponse'] : [])), [
      ...[['q', 'Transit dans les rues de quartier'], ['int', 'Durée des trajets dans la ville']].map(([k, t]) => tr(t, pmS(p.seul[k]), ...(p.bon ? [pmS(p.ms[k])] : []))),
    ]) +
    `<p>${relI('ko', 14)} Simple estimation du modèle, à l'heure de pointe moyenne. Le plan est choisi sur ${p.app} tirages de trajets, puis contrôlé sur ${p.n} autres. ± : écart type entre tirages. Recherche faite en ${p.s} secondes.</p>` +
    (p.bon
      ? `<h3>Rues proposées</h3><ul>${Object.keys(R)
          .sort((a, b) => a.localeCompare(b, 'fr'))
          .map(n => `<li>${esc(n)}, ${[...new Set(R[n].map(cap))].join(' puis ')}</li>`)
          .join('')}</ul><p>Les rues que vous avez modifiées ne sont jamais touchées. Pas de rue de bus, pas de grand axe, aucun carrefour isolé.</p>`
      : '')
  );
}
