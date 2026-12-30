/* ---------- guide : comment le modèle calcule (v82) ----------
   Les nombres viennent des réglages du modèle (D.sim.params), du plan et des résultats. Pour ajouter un point : une ligne dans la liste. */
function guidePane() {
  const p = NS,
    od = D.sim.od,
    pc = x => nf(100 * x) + ' %',
    guide = od.transit_pur.reduce((s, x) => s + (x[7] ? x[6] : 0), 0) / od.transit_pur.reduce((s, x) => s + x[6], 0),
    local = p.local_ref_equiv_units * p.peak_demand_factor * p.demand_scale_h,
    velo = i => NV.ordre.map(k => nf(NV.cibles_interne_pct[k][i], NV.cibles_interne_pct[k][i] % 1 ? 1 : 0)),
    fv = i => ((a) => `${a[1]} %, entre ${a[0]} et ${a[2]} % selon l'hypothèse`)(velo(i));
  const L = [
    ['Les trajets', `Le modèle ne suit pas de vraies voitures. Il crée des trajets types à partir du recensement et de l'enquête régionale sur les déplacements. À l'heure de pointe, environ ${nf(Math.round(local / 100) * 100)} trajets par heure partent d'Aubervilliers, y arrivent ou restent dans la ville. Le trafic de passage s'y ajoute. Il est réglé pour se rapprocher des comptages réels et des volumes de l'étude Systra.`],
    ['Le choix de la route', `Chaque voiture prend le trajet le plus rapide. Comme les voitures se gênent entre elles, le calcul est refait ${p.bpr_iters} fois, jusqu'à un équilibre. Les conducteurs préfèrent un peu les grands axes. Pour le trafic de passage, environ ${pc(guide)} des conducteurs suivent un GPS et coupent plus facilement par les petites rues : c'est une hypothèse, sans mesure publique.`],
    ["Les grands axes d'abord", `${PRINCIPE} Dans le modèle, une petite rue à double sens accepte environ ${nf(capType('loc')[0])} voitures par heure et par sens, un grand axe environ ${nf(capType('axe')[0])}, avant l'effet des feux. Quand elle est pleine, on roule environ ${nf(plein(0), 1)} fois plus lentement dans une petite rue, et ${nf(plein(1), 1)} fois sur un grand axe. Une voiture peut quand même couper par une petite rue si elle y gagne du temps : c'est ce que les plans cherchent à éviter. L'onglet « Résultats » compare les trois types de rue.`],
    ['Les bouchons et les feux', `Une rue ralentit quand elle se remplit, et plus vite si elle est étroite et à double sens. Chaque feu a un cycle de ${nf(p.feu_cycle_s)} secondes, partagé selon le trafic. Une file trop longue bloque le carrefour précédent. Les retards sont comparés aux horaires des bus.`],
    ['Les sens uniques', `${rueB(PB())} rues locales passent en sens unique ou changent de sens dans le plan affiché par défaut ou choisi. Le plan a été trouvé par essais successifs. Il ne touche aucune rue de bus et n'isole aucun carrefour. Les vélos gardent le double sens.`],
    ['Les filtres modaux', `Un filtre laisse passer les vélos, les piétons, les bus et les secours, mais pas les voitures. Le grand plan compte ${nF} filtres, le plan léger ${nE}. Dans les quartiers traités, aucun trajet en voiture par les petites rues ne relie plus deux grands axes. Chaque adresse reste accessible.`],
    ['Les trajets qui passent au vélo', `Quand les rues sont plus calmes, une partie des trajets dans la ville quitte la voiture. Report visé avec les sens uniques : ${fv(1)}. Avec les filtres : ${fv(2)}. Ces valeurs sont des hypothèses. Elles se changent dans « Réglages et contrôles ».`],
    ['Les conducteurs qui renoncent', `Quand un trajet s'allonge, une partie des conducteurs renonce à la voiture : ${pc(p.modal_shift_elasticity / 10).replace(' %', '')} % de moins pour 10 % de durée en plus, environ. Une synthèse d'études trouve des effets plus forts après la fermeture d'une rue : la moitié des cas dépasse 11 % de trafic en moins (Cairns, 2002). Ce n'est pas certain ici. « Réglages et contrôles » permet de comparer trois hypothèses, dont aucune disparition.`],
    ['La solidité', `Chaque plan publié est recalculé avec ${RO ? RO.n_combi : ''} combinaisons d'hypothèses. L'onglet « Solidité » montre ce qui tient et ce qui dépend d'une hypothèse.`],
    ['La ligne 15', `Hypothèse pour 2031 : le métro prend jusqu'à ${pc(p.l15_max_capture[0])} du trafic de passage et ${pc(p.l15_max_capture[1])} des trajets entrants et sortants, seulement pour les trajets est-ouest proches des gares. Les autres trajets changent peu.`],
    ["Le projet avenue de la République", "Une file vers les Quatre-Chemins, un couloir de bus en face et une piste cyclable. Le centre piéton, avec détour par la rue Ferragus, vient de l'étude Systra, pas du Département. On peut l'activer avec n'importe quel autre choix. Si un choix le contredit, par exemple une traversée fermée pour toujours, une alerte dit lequel : le résultat est alors une hypothèse, pas le projet."],
    ['Plusieurs tirages', `Les trajets types sont tirés au sort. Les plans publiés sont calculés sur ${D.sit.n} tirages. La marge (±) montre l'écart entre ces tirages. Elle ne couvre pas toutes les erreurs du modèle. Avec une rue modifiée, il n'y a qu'un tirage.`],
    ["Le score d'enjeu", "Il va de 0 à 100 : gravité des accidents proches (45 points au plus), transit actuel (25) et écoles ou parcs proches (30)."],
  ];
  return (
    `<h2>Comment le modèle calcule</h2><p>L'outil compare deux situations, avant et après. Il donne des ordres de grandeur, pas une prévision exacte pour une rue.</p><div id="guide">${L.map(([t, x]) => `<div><h3>${t}</h3><p>${x}</p></div>`).join('')}</div>` +
    `<h2>Pour aller plus loin</h2><p><button class="lk" data-t="sol">La solidité des résultats</button>, <button class="lk" data-t="cnt">le modèle face aux comptages</button>, <button class="lk" data-t="src">les sources</button>, <button class="lk" data-t="reg">les contrôles automatiques</button>, <button class="lk" data-t="com">les commerces</button>.</p>`
  );
}
/* solidité, objectif par objectif : le critère ne change pas, on montre seulement lequel échoue (v82) */
function solPane(q) {
  const l = q.jeux ? c => q.jeux.map(j => j.r[c].int[0]) : null,
    dur = c => [Math.min(...l(c)), Math.max(...l(c))].map(pct).join(' à '),
    A = (u, t) => `<a href="${u}" target="_blank" rel="noopener" style="color:var(--link)">${t}</a>`,
    p = x => nf(x) + ' %';
  return (
    '<h3>Quel objectif échoue</h3><p>Part des jeux d\'hypothèses où chaque objectif est atteint, pris séparément.</p>' +
    tb(
      th('Aménagement', 'Moins de transit dans les quartiers', 'Transit découragé', 'Durée des trajets préservée', ...(l ? ['Durée des trajets en ville'] : [])),
      ORDV.filter(i => q.by_sc[i]).map(i => tr(NOMC[i], p(q.by_sc[i].q_pct), p(q.by_sc[i].tr_pct), p(q.by_sc[i].hab_pct), ...(l ? [dur(i)] : []))),
    ) +
    (l
      ? `<p><b>Pourquoi les filtres échouent.</b> Des trajets en voiture un peu plus longs font partie du principe : ${A('https://www.livingstreets.org.uk/media/smynmwyj/lcc021-low-traffic-neighbourhoods-detail-v9.pdf', 'le guide de Living Streets et de la London Cycling Campaign')} parle de détours légers, qui découragent la voiture. Ici, avec ${nF} filtres, l'allongement est bien plus fort : ${dur(2)}. C'est une vraie contrepartie pour les habitants qui ont besoin de leur voiture. L'objectif reste donc le même pour tous les plans, et l'échec reste affiché.</p>`
      : '')
  );
}
