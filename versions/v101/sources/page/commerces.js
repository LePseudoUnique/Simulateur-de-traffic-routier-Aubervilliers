/* ---------- commerces ---------- */
/* v73 : classe les commerces selon le trafic de leur rue avant / après. Aucun effet sur les ventes n'est chiffré. Seuils : conventions. */
const CH = { seuil: 50, mini: 0.2, accord: 0.8 };
/* variation du trafic, ou null si la rue est déjà calme ou change peu */
function comVar(b, a) {
  if (Math.max(a, b) < CH.seuil) return null;
  const dv = b > 0 ? (a - b) / b : 1;
  return Math.abs(dv) < CH.mini - 1e-9 ? null : dv;
}
/* tirages : liste de {b,a}, deux fonctions tronçon -> véh/h */
function comImpact(data, tirages) {
  const segs = {},
    n = tirages.length;
  data.commerces.forEach(c => {
    if (c[4] >= 0) (segs[c[4]] || (segs[c[4]] = { n: 0 })).n++;
  });
  const o = { segs, total: data.commerces.length, calme: 0, charge: 0, flou: 0, n };
  for (const i in segs) {
    const g = segs[i];
    let nc = 0,
      nh = 0;
    tirages.forEach(t => {
      const dv = comVar(t.b(+i), t.a(+i));
      if (dv != null) dv > 0 ? nh++ : nc++;
    });
    g.st = nc >= CH.accord * n ? 'calme' : nh >= CH.accord * n ? 'charge' : nc + nh <= (1 - CH.accord) * n + 1e-9 ? 'stable' : 'flou';
    if (g.st !== 'stable') o[g.st] += g.n;
  }
  return o;
}
const VENTES = 'Effet sur les ventes probablement faible, incertain dans les deux sens, non mesuré à Aubervilliers.';

const K = D.commerces;
let KT = D.sit.sit[S.sit].tir;
const KI = {};
KT.segs.forEach((g, i) => (KI[g] = i));
const FAM = {
  supermarche: 'supermarché',
  alimentaire: 'alimentation',
  restauration: 'restauration',
  automobile: 'automobile',
  equipement_lourd: 'gros équipement',
  autre_detail: 'autre boutique',
  services: 'coiffure, pressing, réparation',
};
let KR = null;
function com() {
  if (!B) return null;
  const m = !S.rep && multi() && S.niv === (NV ? NV.actif : S.niv),
    f = KT[S.prd === 'offpeak' ? 'off' : 'pk'];
  const t = m ? f.map(x => ({ b: i => x[0][KI[i]], a: i => x[KT.cols.indexOf(cid())][KI[i]] })) : [{ b: i => flow(i, 1), a: i => flow(i) }];
  return (KR = comImpact(K, t));
}
const KST = {
  calme: ['--less', 'rue plus calme'],
  charge: ['--more', 'rue plus chargée'],
  flou: ['--mid', 'sens incertain'],
  stable: ['--stbig', 'peu de changement'],
};
function comRues() {
  const m = {};
  for (const i in KR.segs) {
    const g = KR.segs[i],
      q = m[C[i].nom] || (m[C[i].nom] = { nom: C[i].nom, n: 0, calme: 0, charge: 0, flou: 0, stable: 0 });
    q.n += g.n;
    q[g.st] += g.n;
  }
  return Object.values(m).sort((a, b) => b.calme + b.charge - a.calme - a.charge || b.n - a.n);
}
function drawCom() {
  const on = changed();
  com();
  for (const i in KR.segs) {
    const g = KR.segs[i],
      st = on ? g.st : 'stable';
    line(
      C[i].coords,
      { color: col(KST[st][0]), weight: st === 'stable' ? 3 : 7, opacity: st === 'stable' ? 0.7 : 0.85, dashArray: st === 'flou' ? '3 8' : null },
      dat,
    );
  }
  K.commerces.forEach(c => {
    const st = on && c[4] >= 0 ? KR.segs[c[4]].st : 'stable';
    boutique(c, st === 'stable' ? '--shop' : KST[st][0], st === 'stable' && on ? 0.55 : 1).addTo(dat);
  });
}
function comCard(i) {
  const g = KR?.segs[i];
  if (!g) return '';
  const f = {};
  K.commerces.forEach(c => {
    if (c[4] === i) {
      const k = FAM[K.familles[c[2]]];
      f[k] = (f[k] || 0) + 1;
    }
  });
  const on = changed();
  return `<h3>${plur(g.n, 'commerce', 'commerces')} sur ce tronçon</h3><p class="meta" style="margin:0">${esc(
    Object.entries(f)
      .sort((a, b) => b[1] - a[1])
      .map(([k, n]) => n + ' ' + k)
      .join(', '),
  )}</p>${!on ? '' : `<p style="margin:6px 0 0;font-size:15px">${{ calme: 'La rue devient plus calme.', charge: 'La rue devient plus chargée.', flou: 'Les tirages ne donnent pas tous le même sens.', stable: 'Le trafic change peu, ou la rue est déjà calme.' }[g.st]}${g.st === 'calme' || g.st === 'charge' ? ' ' + VENTES : ''}</p>`}`;
}
function comLeg() {
  const on = changed(),
    r = KR,
    row = (k, t, n) =>
      `<div class="k"><svg width="34" height="12"><path d="M2 6h30" stroke="var(${KST[k][0]})" stroke-width="7" ${k === 'flou' ? 'stroke-dasharray="3 6"' : ''}/></svg> ${t} <b>${n}</b></div>`;
  return on
    ? `<h2>Commerces et trafic de leur rue</h2><div class="k">${boutSvg('--shop')} Commerce, de la couleur de sa rue</div>${row('calme', 'Rue plus calme', r.calme)}${row('charge', 'Rue plus chargée', r.charge)}${row('flou', 'Sens incertain', r.flou)}<p style="display:block">Nombre de commerces, sur ${r.total}. ${VENTES}</p>`
    : `<h2>${r.total} commerces repérés</h2><div class="k">${boutSvg('--shop')} Commerce</div><p style="display:block">Boutiques, restaurants et services employeurs, base Sirene de décembre 2026. Choisissez un aménagement dans la phrase pour voir quelles rues commerçantes changent.</p>`;
}
/* v100 : en-tête de la page « Commerces ». Il résume le calcul et ne remplace aucun détail en dessous.
   Les parts additionnent tous les commerces : rien n'est caché, y compris ceux qui ne sont rattachés à aucune rue. */
function comTete(r, on) {
  const hors = K.commerces.filter(c => c[4] < 0).length,
    N = r.total,
    part = n => nf((100 * n) / N, (100 * n) / N > 0 && (100 * n) / N < 10 ? 1 : 0) + ' %';
  let cases;
  if (on)
    cases = [
      ['calme', 'Rue plus calme', r.calme],
      ['charge', 'Rue plus chargée', r.charge],
      ['flou', 'Tendance incertaine', r.flou],
      ['stable', 'Peu de changement, ou très peu de voitures', N - hors - r.calme - r.charge - r.flou],
      ['hors', 'Rue non étudiée', hors],
    ];
  else {
    const f = {};
    K.commerces.forEach(c => {
      const k = FAM[K.familles[c[2]]];
      f[k] = (f[k] || 0) + 1;
    });
    cases = Object.entries(f)
      .sort((a, b) => b[1] - a[1])
      .map(([k, n], i) => ['f' + i, k[0].toUpperCase() + k.slice(1), n]);
  }
  const accord = Math.ceil(CH.accord * r.n - 1e-9),
    etape = (i, t, d) => `<li><i aria-hidden="true">${i}</i><b>${t}</b><span>${d}</span></li>`;
  return (
    `<div class="ctete">` +
    `<p class="ctot"><b>${N}</b> commerces repérés${on ? ', classés selon le trafic de leur rue' : ', par activité'}</p>` +
    `<div class="cbarre" aria-hidden="true">${cases.map(([k, , n]) => (n ? `<i class="c-${k}" style="flex-grow:${n}"></i>` : '')).join('')}</div>` +
    `<ul class="ccases">${cases.map(([k, t, n]) => `<li class="c-${k}"><b>${n}</b><span>${t}</span><small>${part(n)}</small></li>`).join('')}</ul>` +
    `<h3>Le calcul, en trois temps</h3><ol class="cetapes">` +
    etape(1, 'Situer', `${N - hors} commerces sur ${N} sont placés dans une rue étudiée.`) +
    etape(2, 'Comparer', on ? 'On estime les voitures par heure dans cette rue, sans puis avec le changement.' : 'Choisissez un aménagement pour comparer avant et après.') +
    etape(
      3,
      'Classer',
      `La rue change si son trafic monte ou baisse d'au moins ${nf(100 * CH.mini)} %, avec au moins ${CH.seuil} voitures par heure.${!on ? '' : r.n > 1 ? ` On refait le calcul ${r.n} fois : ${accord} doivent dire la même chose.` : ' Calcul fait une seule fois.'}`,
    ) +
    `</ol><p class="csrc">Commerces : Insee, base Sirene géolocalisée, décembre 2026. Trafic : estimation par simulation. Les ventes ne sont pas estimées.</p></div>`
  );
}
function comPane() {
  com();
  const r = KR,
    on = changed(),
    A = (u, t) => `<a href="${u}" target="_blank" rel="noopener" style="color:var(--link)">${t}</a>`;
  return (
    comTete(r, on) +
    h2t('Commerces et trafic de leur rue', on ? `${r.calme} dans une rue plus calme, ${r.charge} dans une rue plus chargée, sur ${r.total}` : `${r.total} commerces repérés`) + `<p>${VENTES} La page ne chiffre donc pas cet effet. Elle montre ce que le modèle calcule : les commerces dont la rue devient plus calme ou plus chargée.</p>` +
    (on
      ? `<p>${r.calme} commerces sur ${r.total} sont dans une rue plus calme, ${r.charge} dans une rue plus chargée et ${r.flou} dans une rue où le sens est incertain. ${r.n > 1 ? `Une rue est classée quand au moins 4 tirages sur ${r.n} vont dans le même sens.` : 'Un seul tirage : le classement des rues peut changer.'}</p><h2>Rue par rue</h2>` +
        tb(
          th('Rue', 'Commerces', 'Plus calme', 'Plus chargée', 'Incertain'),
          comRues()
            .filter(q => q.calme + q.charge + q.flou)
            .map(q => tr(esc(q.nom), q.n, q.calme || '', q.charge || '', q.flou || '')),
        ) +
        "<p>Toutes les rues où au moins un commerce est concerné.</p>"
      : '<p>Choisissez un aménagement pour voir les rues qui changent.</p>') +
    `<p>Une rue compte comme plus calme ou plus chargée à partir de ${nf(100 * CH.mini)} % d'écart, et seulement au-dessus de ${CH.seuil} voitures par heure. Ces deux seuils sont des choix.</p>
 <h2>Pourquoi ne pas chiffrer les ventes</h2><p>Les études faites ailleurs trouvent des baisses, des hausses ou aucun effet net. Exemples : ${A('https://council.vancouver.ca/20110728/documents/penv3-BusinessImpactStudyReportDowntownSeparatedBicycleLanes-StantecReport.pdf', 'Vancouver')}, ${A('https://senseable.mit.edu/papers/pdf/20211028_Yoshimura-etal_StreetPedestrianization_Cities.pdf', 'Espagne')}, ${A('https://www.zukunft-nachhaltige-mobilitaet.de/wp-content/uploads/2020/10/Arancibia-et-al.-2019_Measuring-the-Local-Economic-Impacts-of-Replacing-On-Street-Parking-With-Bike-Lanes.pdf', 'Toronto et New York')}. Aucune ne porte sur une ville comme Aubervilliers. Leurs résultats sont détaillés dans la note methode_commerces.md. Demander aux commerçants comment viennent leurs clients serait le meilleur moyen d'en savoir plus.</p>
 <h2>Quels commerces</h2><p>${r.total} établissements employeurs de la base ${A('https://www.data.gouv.fr/datasets/geolocalisation-des-etablissements-du-repertoire-sirene-pour-les-etudes-statistiques', 'Sirene géolocalisée')} (Insee, décembre 2026). Les boutiques sans salarié, les marchés, les grossistes, les banques et les agences n'y sont pas. ${K.commerces.filter(c => c[4] < 0).length} commerces ne sont rattachés à aucune rue du modèle, dont ${K.commerces.filter(c => c[4] === -2).length} dans la partie piétonne de la rue du Moutier.</p>
 <h2>Rue du Moutier</h2><p>La partie est est piétonne depuis ${A('https://www.aubervilliers.fr/IMG/pdf/lna_84-bat-web_compressed.pdf', 'les travaux lancés fin novembre 2024')}. Deux ans après, la rue entière est passée de 55 à 58 boutiques (+5 %), contre +4 % dans la ville. L'écart est trop faible pour conclure.</p>`
  );
}
