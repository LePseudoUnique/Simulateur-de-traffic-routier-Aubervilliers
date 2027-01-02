/* ce que la recherche a trouvé, et son écart avec le changement demandé seul */
const impose = () => (S.rules.length + gardees().length ? (S.rules.length + gardees().length > 1 ? 'Vos choix seuls' : 'Votre choix seul') : S.dose.niv < 0 && (S.dose.nf || S.dose.v) ? 'Vos réglages sans sens unique' : 'Sans rien changer'),
  pmS = x => `${pct(x[0])} ± ${nf(x[1], 1)}`;
const defauts = p => [
  sens(p.ms.q, 1) < 0 ? '' : sens(p.ms.q, 1) > 0 ? 'le transit augmente quand même par rapport à la ville de départ' : 'le transit ne baisse pas nettement par rapport à la ville de départ',
  p.lim != null ? (p.ms.int[0] > p.lim + 0.5 ? `les trajets s'allongent un peu plus que prévu à ce niveau (${pcA(p.lim)} % au plus)` : '') : p.ms.int[0] > NS.bilan_max_interne_pen_pct ? `les trajets en ville s'allongent de ${pcA(p.ms.int[0])} %` : '',
].filter(Boolean);
/* titre et phrase : liste améliorée, liste gardée, ou aucune proposition utile */
function issue(p) {
  if (!p.bon) return ['Aucune bonne réponse trouvée', ''];
  const l = defauts(p),
    d = l.length ? `Défaut restant : ${l.join(', et ')}.` : '';
  return [sens(p.ms.q, 1) > 0 ? 'Aucune bonne réponse, la hausse est seulement limitée' : p.garde ? "L'outil n'a pas trouvé nettement mieux que la liste actuelle" : l.length ? 'Réponse partielle' : 'Réponse trouvée', d];
}
const diffTxt = d => [d.mel, d.plus.length && plur(d.plus.length, 'rue ajoutée', 'rues ajoutées'), d.moins.length && plur(d.moins.length, 'rue retirée', 'rues retirées'), d.autre.length && plur(d.autre.length, 'rue changée de sens', 'rues changées de sens')].filter(Boolean).join(', ');
/* ce qui a été remis en question, même quand rien ne change */
const essaisTxt = p => (p.essais?.r || p.essais?.a ? ` Filtres remis en question : ${[p.essais.r && `${plur(p.essais.r, 'retrait essayé', 'retraits essayés')}`, p.essais.a && `${plur(p.essais.a, 'nouvel emplacement essayé', 'nouveaux emplacements essayés')}`].filter(Boolean).join(', ')}.` : '');
function reponseTxt() {
  const p = S.plan,
    [t, d] = issue(p),
    c = diffTxt(p.diff);
  return p.bon
    ? `<span><b>${t}.</b> ${c ? `Dans les suggestions : ${c}. ` : ''}${d} ${p.seul.q[0] || p.seul.int[0] ? `${impose()} : transit de quartier ${pmS(p.seul.q)}, trajets ${pmS(p.seul.int)}. ` : ''}${p.garde || !p.avant ? '' : `Avec la liste d'avant : transit de quartier ${pmS(p.avant.q)}, trajets ${pmS(p.avant.int)}. `}Avec la liste : transit de quartier ${pmS(p.ms.q)}, trajets ${pmS(p.ms.int)}.${p.leger ? " Le résultat est aussi bon qu'avant, avec moins d'aménagements." : ''}${essaisTxt(p)}${p.garde ? " Relancer essaie d'autres mélanges." : ''}</span><button data-al="voir">Voir la liste</button>`
    : `<span><b>${t}.</b> Aucun des changements essayés n'apporte un gain net dans ce cas.${c ? ` Dans les suggestions : ${c}.` : ''} La carte montre ${impose().replace(/^V/, 'v').replace(/^S/, 's')} : transit de quartier ${pmS(p.seul.q)}, trajets ${pmS(p.seul.int)}. Essayez l'autre sens, un seul tronçon, ou un niveau plus ambitieux.</span>`;
}
const cap = e => {
  const a = D.sim.nodes[E0[e][1]],
    b = D.sim.nodes[E0[e][0]],
    y = b[0] - a[0],
    x = (b[1] - a[1]) * 0.657;
  return Math.abs(y) > Math.abs(x) ? (y > 0 ? 'vers le nord' : 'vers le sud') : x > 0 ? "vers l'est" : "vers l'ouest";
};
function planPane() {
  const p = recal() ? S.plan : null;
  return (
    (p
      ? `<h2>${issue(p)[0]}</h2>${issue(p)[1] ? `<p>${issue(p)[1]}</p>` : ''}` +
        tb(th('Par rapport à la ville de départ', impose(), ...(p.avant && !p.garde ? ["La liste d'avant"] : []), ...(p.bon ? ['Avec la liste'] : [])), [
          ...[['q', 'Transit dans les rues de quartier'], ['int', 'Durée des trajets dans la ville']].map(([k, t]) => tr(t, pmS(p.seul[k]), ...(p.avant && !p.garde ? [pmS(p.avant[k])] : []), ...(p.bon ? [pmS(p.ms[k])] : []))),
        ]) +
        `<p>${relI('ko', 14)} Simple estimation du modèle, à l'heure de pointe moyenne. Les rues sont choisies sur ${p.app} tirages de trajets, puis contrôlées sur ${p.n} autres. ± : écart type entre tirages. Recherche faite en ${p.s} secondes. La liste ne change que si le gain est net, transit et durée des trajets comptés ensemble, ou si le résultat est aussi bon avec moins d'aménagements.</p>`
      : '') + etapesPane()
  );
}
