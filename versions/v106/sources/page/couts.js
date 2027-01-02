/* ---------- combien ça coûte (v106) ----------
   Demande de Léo du 1er janvier 2027 : le coût de chaque plan, et surtout ce que ce montant représente et ses limites, de façon claire, visuelle et accessible.
   Le calcul est dans ../couts.js, les prix dans calcul/couts_prix.csv, les quantités et les textes dans calcul/couts_regles.json. Rien n'agit sur le trafic. */
const CO = D.couts,
  coE = x => nf(COUT.arrondi(x)),
  coF = ([a, b]) => (coE(a) === coE(b) ? `environ ${coE(b)} €` : `de ${coE(a)} à ${coE(b)} €`),
  coMaj = t => t[0].toUpperCase() + t.slice(1);
/* ce qui change dans la liste affichée, compté en rues et en tronçons */
function coListe() {
  const sens = new Set(), dbl = new Set(), lent = new Set(), ferme = new Set(), regle = new Set();
  let f = 0, fb = 0;
  S.rules.forEach(r => {
    const l = r.scope === 'street' ? C.flatMap((c, i) => (c.nom === r.nom ? [i] : [])) : [idx[r.key]];
    l.forEach(i => regle.add(i));
    if (r.action === 'filter') l.some(i => VGE[i] != null && vgBus(i)) ? fb++ : f++;
    else ({ oneway: sens, twoway: dbl, calm20: lent, ferme })[r.action] && l.forEach(i => ({ oneway: sens, twoway: dbl, calm20: lent, ferme })[r.action].add(i));
  });
  brinsSU().forEach(e => { const i = E0[e < 0 ? ~e : e][13]; if (i >= 0 && !regle.has(i)) sens.add(i); });
  const su = l => [new Set([...l].map(i => C[i].nom)).size, l.size],
    plan = S.sc >= 2;
  if (plan) duPlan(D.plan.filtres).forEach(x => (x.bus?.length ? fb++ : f++));
  if (S.sc === 3) X_.lent[1].forEach(e => E0[e][13] >= 0 && lent.add(E0[e][13]));
  if (S.sc === 6) catsLent().forEach(i => lent.add(i));
  const dd = su(dbl), nd = plan ? duPlan(D.plan.double_sens).length : 0;
  const l = su(lent);
  return { Q: { sens: su(sens), double: [dd[0] + nd, dd[1] + nd], filtre: [f, f], filtre_bus: [fb, fb], lent: [l[0], l[0]] }, ferme: su(ferme)[0] };
}
/* barre : part du maximum, avec le texte à côté pour ne jamais dépendre de la couleur */
const coBarre = (nom, [a, b], max, cl = '', note = '') =>
  `<li class="${cl}"><span>${nom}</span><b>${coMaj(coF([a, b]))}</b><div class="cob" aria-hidden="true"><i style="left:${a < b ? (100 * a) / max : 0}%;width:max(8px,${(100 * (a < b ? b - a : b)) / max}%)"></i></div>${note ? `<small>${note}</small>` : ''}</li>`;
function coutPane() {
  const { Q, ferme } = coListe(),
    T = COUT.total(CO, Q),
    P = CO.prix,
    vide = !T.l.length,
    lien = x => `<a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.s)}</a>`,
    manque = [
      S.rep && "<b>Le projet de l'avenue de la République.</b> Son coût n'a pas été trouvé dans les documents publics. Il n'est pas dans le total.",
      DEF() && "<b>La fermeture définitive de la traversée.</b> Aucun projet n'existe, donc aucun prix.",
      S.l15 && "<b>La ligne 15 du métro.</b> Elle n'est pas payée avec ce plan.",
      S.sit === 'date' && '<b>Les travaux datés.</b> Ces chantiers ont leur propre budget. Ils ne sont pas dans le total.',
      ferme && `<b>${plur(ferme, 'rue fermée', 'rues fermées')} par vous.</b> Une fermeture temporaire n'est pas chiffrée.`,
    ].filter(Boolean),
    alerte = manque.length ? `<div class="coav"><b>Pas chiffré dans ce scénario</b><ul>${manque.map(x => `<li>${x}</li>`).join('')}</ul></div>` : '';
  if (vide) return h2t('Combien coûterait ce plan ?', manque.length ? 'Coût non trouvé' : 'Aucun aménagement à payer') + `<p>${manque.length ? "Nous ne pouvons pas donner de montant pour ce scénario." : "<b>Aucun aménagement à payer.</b> Aucune rue ne change.  Choisissez un aménagement ou modifiez une rue."}</p>` + alerte;
  const bus = Q.filtre_bus[1],
    { libre } = vgListe(),
    a = vgSom(vgRues(libre, false)).n,
    b = Math.max(a, vgSom(vgRues(libre, true)).n),
    A = COUT.arbres(CO, a || b, b),
    rp = P[CO.reperes.rue],
    ch = P[CO.reperes.chantier],
    nr = Q.sens[0],
    seulSens = nr && T.l.length === 1,
    q = seulSens ? rp.p.map(x => x * nr) : null,
    max = Math.max(...(q || [0]), ch.p[1], T.t[1], b ? A[1] : 0),
    fois = ch.p[1] / T.t[1],
    nomU = x => `${x.q[0]} ${x.q[0] > 1 ? CO.elements[x.k].des : CO.elements[x.k].un}`;
  return (
    h2t('Combien coûterait ce plan ?', coMaj(coF(T.t))) +
    `<div class="cot"><p class="cog"><span>Environ</span> <b>${coE(T.t[0])} à ${coE(T.t[1])} €</b></p><p><b>C'est un ordre de grandeur pour comparer les plans, pas un devis.</b> Il compte surtout des panneaux, de la peinture et des potelets.${bus ? ' Les bornes pour laisser passer les bus sont comptées au minimum.' : ''}</p></div>` +
    alerte +
    `<div class="coc"><section class="oui"><h3>Ce que le montant comprend</h3><ul>${CO.compris.filter((_, i) => i < 2 || (i === 2 && Q.filtre[1]) || (i === 3 && bus)).map(x => `<li>${esc(x)}</li>`).join('')}</ul></section><section class="non"><h3>Ce qu'il ne comprend pas</h3><ul>${CO.exclus.map(([t, d]) => `<li><b>${esc(t)}.</b> ${esc(d)}</li>`).join('')}</ul></section></div>` +
    h2t("D'où vient ce montant", T.l.map(nomU).join(', ')) +
    '<p>Chaque barre va du montant le plus bas au montant le plus haut.</p>' +
    `<ul class="cod">${[...T.l].sort((x, y) => y.t[1] - x.t[1]).map(x => coBarre(`${esc(CO.elements[x.k].nom)} : ${nomU(x)}`, x.t, T.t[1], '', `${esc(CO.elements[x.k].contenu)}. ${coMaj(coF(x.u))} ${x.k === 'sens' || x.k === 'double' ? 'par changement' : `par ${CO.elements[x.k].un}`}.`)).join('')}</ul>` +
    (nr ? `<p>Pour les sens uniques, le bas compte un changement par rue (${nr}), le haut un par tronçon de rue (${Q.sens[1]}).</p>` : '') +
    h2t('Est-ce beaucoup ?', fois >= 2 ? `Refaire 200 m de rue coûte ${nf(Math.floor(fois))} fois plus, ou davantage` : 'Comparé à un vrai chantier') +
    `<ul class="cod">${coBarre('Ce plan', T.t, max)}${q ? coBarre('Ce plan, au prix par rue prévu au Quesnoy (Nord)', q, max, 'rep', "Estimation d'un bureau d'études en 2023, pour passer une rue en zone 30 avec marquage vélo.") : ''}${b ? coBarre(`En option : ${vgAr(b)}`, A, max, 'arb', `${a ? '' : 'En remplaçant des places de stationnement. '}Fosse et plantation. <button class="lk" data-det="veg">Voir les arbres</button>`) : ''}${coBarre('Refaire 200 m de la rue du Landy', ch.p, max, 'rep', `Coût prévu en 2026 par le Département, hors taxes : pistes cyclables, traversées, chaussée réduite. ${lien(ch)}`)}</ul>` +
    `<p><b>Changer des panneaux coûte peu. Refaire une rue coûte cher.</b>${fois >= 2 ? ` Ce seul chantier coûterait au moins ${nf(Math.floor(fois))} fois ce plan.` : ''} Si ce plan demande aussi des travaux de chaussée, le montant ci-dessus ne suffit plus.</p>` +
    h2t("Jusqu'où peut-on s'y fier ?", 'Prix connus, nombre de panneaux supposé') +
    '<p>Le prix d\'un panneau est bien connu. Le nombre de panneaux par rue est supposé.</p>' +
    `<ul class="cofi">${CO.fiabilite.filter((_, i) => i === 0 || (i === 1 && b) || i === 2 || (i === 3 && bus)).map(([t, n, d]) => `<li><span class="cop" aria-hidden="true">${[1, 2, 3].map(i => `<i${i <= n ? ' class="on"' : ''}></i>`).join('')}</span><div><b>${esc(t)}</b> <span class="tag">${['', 'Fragile', 'Moyen', 'Solide'][n]}</span><br>${esc(d)}</div></li>`).join('')}</ul>` +
    `<h3>Les limites à connaître</h3><ol class="col">${CO.limites.map(([t, d]) => `<li><b>${esc(t)}</b> ${esc(d)}</li>`).join('')}</ol>` +
    `<details class="src"><summary>Tous les prix et leurs sources</summary>${Object.values(P).map(x => `<p><b>${esc(x.n)}</b> : ${x.p[0] === x.p[1] ? nf(x.p[0], x.p[0] % 1 ? 2 : 0) : `${nf(x.p[0], x.p[0] % 1 ? 2 : 0)} à ${nf(x.p[1], x.p[1] % 1 ? 2 : 0)}`} ${/livres/.test(x.u) ? '£' : '€'} par ${esc(x.u)}. Taxes : ${esc(x.t)}. ${esc(coMaj(x.q))}, ${esc(x.d)}. ${lien(x)}</p>`).join('')}</details>`
  );
}
