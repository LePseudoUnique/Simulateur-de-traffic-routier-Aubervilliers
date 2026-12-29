function planPane() {
  if (!S.plan) return "<p>Aucun plan actualisé pour l'instant.</p>";
  const x = ecart(S.plan.brins),
    c = S.plan.cmp,
    li = (t, a) =>
      a.length
        ? `<h3>${t}</h3><ul>${a
            .sort((p, q) => p.localeCompare(q, 'fr'))
            .map(n => `<li>${esc(n)}</li>`)
            .join('')}</ul>`
        : '',
    pm = v => pct(v[0]) + ' ± ' + nf(v[1], 1);
  return (
    `<h2>${avis(c)[1]}</h2>${S.plan.sig === sig() ? '' : '<p><b>Ce plan a été calculé pour une autre situation.</b></p>'}` +
    tb(th('À la place du plan de départ', 'Écart'), [
      tr('Transit dans les rues de quartier', pm(c.q)),
      tr('Durée des trajets dans la ville', pm(c.t)),
    ]) +
    `<p>${relI('ko', 14)} Simple estimation du modèle, à l'heure de pointe moyenne. Le plan est choisi sur ${c.app} tirages de trajets, puis comparé sur ${c.n} autres. ± : erreur type de la moyenne.</p>${li('Rues qui entrent dans le plan', x.entre)}${li('Rues dont le sens ou la longueur change', x.autre)}${li('Rues qui sortent du plan', x.sort)}${li('Rues inchangées', x.meme)}<h2>Comment le plan est actualisé</h2><p>L'outil part du plan de départ. Il essaie de retirer, d'inverser ou d'ajouter des sens uniques dans les rues les plus empruntées par le transit, à moins de 700 m de vos changements. Il ne garde que ce qui améliore le résultat. Aucun carrefour n'est isolé. Les rues de bus et les rues que vous avez modifiées ne sont jamais touchées. Les filtres ne sont pas recalculés.</p>${D.etudePlan || ''}`
  );
}
