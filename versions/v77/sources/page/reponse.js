/* ---------- la réponse ---------- */
const busT = z => D.sim.plan.bl.reduce((t, n, e) => t + (n ? n * (z.tt[e] < 1e4 ? z.tt[e] : E0[e][4] / (E0[e][5] / 3.6) + E0[e][7]) : 0), 0);
function calc(b) {
  const e = b.ev,
    r = b.refS0,
    s = b.shares,
    w = s[1] + s[2] + s[3],
    lc = v => (s[1] * v.times[1] + s[2] * v.times[2] + s[3] * v.times[3]) / w,
    d = (a, c) => (c > 0 ? 100 * (a / c - 1) : 0);
  return {
    e,
    r,
    loc: lc(e),
    loc0: lc(r),
    dT: e.times.map((t, i) => d(t, r.times[i])),
    dTC: r.transitCommuneS > 1 ? d(e.transitCommuneS, r.transitCommuneS) : 0,
    dAll: d(e.allWeighted, r.allWeighted),
    dL: d(lc(e), lc(r)),
    dV: d(e.vehCommuneH, r.vehCommuneH),
    dR: d(e.vehReseauH, r.vehReseauH),
    dQ: r.vkmTrQuartiers >= 0.5 ? d(e.vkmTrQuartiers, r.vkmTrQuartiers) : 0,
    by: 100 * (1 - e.trCrossShare),
    by0: 100 * (1 - r.trCrossShare),
  };
}
function multi(niv = S.niv) {
  if (
    !NV ||
    recal() ||
    S.rules.length ||
    S.l15 ||
    (S.rep && S.sc) ||
    S.wm !== (D.sim.bench_cfg?.wardrop_mode || 'symetrique') ||
    !['peak', 'offpeak'].includes(S.prd)
  )
    return null;
  return NV.multiseed[niv][S.prd === 'offpeak' ? 'off' : 'pk'][S.rep ? 'r' : cid()] || null;
}
const nivs = () =>
  NV && S.sc && multi() ? NV.ordre.map(n => ({ n, lab: NV.libelles[n], cible: NV.cibles_interne_pct[n][cs_()], m: multi(n) })) : [];
const velo = () => {
  const a = nivs();
  return a.length ? `<br>Selon le report vers le vélo : ${a.map(x => pct(x.m.int_m) + ' (' + x.lab.toLowerCase() + ')').join(', ')}.` : '';
};
let verd = [];
const VT = { OK: 'Objectif atteint', NON: 'Objectif manqué', 'INSIG.': 'Pas concluant' };
/* rue par rue : 5 tirages si le cas est publié, sinon le calcul affiché */
const LR = RUES.liste(C, E0, D.sim.nodes);
function rues() {
  const c = cas(),
    x = c && D.sit.sit[S.sit].rues?.[S.prd === 'offpeak' ? 'off' : 'pk']?.[c];
  return x ? { ...x, n: D.sit.n } : { ...RUES.bilan(LR, [{ r: RUES.moyennes(LR, i => flow(i, 1)), a: RUES.moyennes(LR, i => flow(i)) }]), n: 1 };
}
const rueTxt = () => {
  const x = rues(),
    a = x.plus.slice(0, 3);
  return `<span class="hab">${a.length ? `${a.length > 1 ? 'Rues qui se chargent le plus' : 'Rue qui se charge le plus'}, en voitures par heure : ${a.map(v => `<button class="lk" data-rue="${v[4]}">${esc(v[0])}</button> (de ${nf(v[1])} à ${nf(v[2])})`).join(', ')}.${x.n > 1 ? '' : ' Calculé sur un seul tirage.'}` : 'Aucune rue ne se charge nettement.'}</span>`;
};
function ruesPane() {
  const x = rues(),
    t = (h, a) =>
      `<h2>${h}</h2>` +
      (a.length
        ? tb(
            th('Rue', RF(), 'Avec', 'Écart'),
            a.map(v => tr(esc(v[0]), nf(v[1]), nf(v[2]), sg(v[2] - v[1]) + (v[3] ? ' ± ' + nf(v[3]) : ''))),
          )
        : '<p>Aucune.</p>'),
    S_ = RUES.S;
  return (
    t('Rues qui se chargent le plus', x.plus) +
    t("Rues qui s'allègent le plus", x.moins) +
    `<p>Voitures par heure, deux sens additionnés, moyenne de la rue. ${x.n > 1 ? `Moyenne de ${x.n} tirages ± écart type.` : 'Un seul tirage.'} Une rue est citée si elle change d'au moins ${S_.ecart} voitures par heure et de ${nf(100 * S_.part)} %, ${x.n > 1 ? `dans le même sens pour ${nf(S_.accord * x.n)} tirages sur ${x.n}, ` : ''}et si elle en porte au moins ${S_.mini} avant ou après. Ces seuils sont des choix. ${relI('ko', 14)} Simple estimation.</p>`
  );
}
function answer() {
  alertes();
  const k = calc(B),
    m = multi(),
    on = changed();
  const vq = m ? m.v_q : k.e.vkmTrQuartiers < 1 || k.dQ <= -NS.bilan_min_quartiers_drop_pct ? 'OK' : 'NON';
  const vt = m
    ? m.v_tr
    : k.dTC >= NS.bilan_min_tr_pen_pct || k.dV <= -NS.bilan_min_veh_com_drop_pct || k.by - k.by0 >= NS.bilan_min_bypass_gain_pts
      ? 'OK'
      : 'NON';
  const vhb = m
    ? m.v_h
    : k.dT[3] <= NS.bilan_max_interne_pen_pct && k.dL <= NS.bilan_max_desserte_pen_pct && k.dT[1] <= NS.bilan_max_sortant_pen_pct
      ? 'OK'
      : 'NON';
  const SU = new Set(D.subst || []),
    sub =
      S.sc >= 2
        ? [
            ...new Set(
              duPlan(D.plan.filtres)
                .filter(x => x.subst)
                .map(x => x.rue),
            ),
          ]
        : S.sc === 1
          ? [
              ...new Set(
                (recal() ? S.plan.brins : PB())
                  .filter(e => e >= 0)
                  .map(nomB)
                  .filter(n => SU.has(n)),
              ),
            ]
          : [];
  verd = [vq, vt, vhb];
  const seul = SEUL() && !S.sc && !S.rules.length && !S.l15,
    qq = m ? m.q_m : k.dQ,
    net_ = m ? Math.abs(m.q_m) > m.q_sd : Math.abs(k.dQ) >= 3;
  $('say').textContent = !on
    ? S.sit === 'aujourdhui'
      ? "La ville aujourd'hui, pendant les travaux. Aucun aménagement."
      : 'La ville avec la traversée rouverte. Aucun aménagement.'
    : seul
      ? net_
        ? qq > 0
          ? 'Sans la traversée, le transit augmente dans les rues de quartier.'
          : 'Sans la traversée, le transit recule dans les rues de quartier.'
        : 'Sans la traversée, le transit change peu dans les rues de quartier.'
      : {
          OK: 'Le transit recule dans les rues de quartier',
          NON:
            (m ? m.q_m : k.dQ) >= 0
              ? 'Le transit ne recule pas dans les rues de quartier'
              : 'Le transit ne recule pas assez dans les rues de quartier',
          'INSIG.':
            m && net_ && qq < 0
              ? `Le transit recule dans les rues de quartier, sans être sûr d'atteindre l'objectif de ${nf(-NS_Q())} %`
              : "L'effet sur les rues de quartier n'est pas net",
        }[vq] +
        (vq === 'OK'
          ? {
              OK:
                (m ? m.int_m : k.dT[3]) < -1
                  ? ', et les trajets dans la ville raccourcissent un peu.'
                  : ', sans trop allonger les trajets des habitants.',
              NON: ", mais certains trajets d'habitants s'allongent trop.",
              'INSIG.': ", mais l'effet sur les habitants n'est pas net.",
            }
          : {
              OK: ', et les trajets des habitants tiennent.',
              NON: ", et certains trajets d'habitants s'allongent trop.",
              'INSIG.': ', ni celui sur les habitants.',
            })[vhb]
          .replace(', ni', vq === 'NON' ? ". L'effet n'est pas net pour les habitants non plus|" : ', ni')
          .replace(/\|.*/, '.')
          .replace(', ni celui', vq === 'INSIG.' && m && net_ && qq < 0 ? ". L'effet n'est pas net pour les habitants. |" : ', ni celui')
          .replace(/ \|.*/, '');
  if (JO) $('say').textContent = jPhrase(k);
  else if (on && !seul && (m ? m.int_m : k.dT[3]) > 50)
    $('say').textContent = $('say').textContent.replace(
      /certains trajets d'habitants s'allongent trop/,
      "les trajets en voiture des habitants s'allongent très fortement",
    );
  const hc = on && cas(),
    ho = hc && hc !== 'r' ? IN[S.prd === 'offpeak' ? 'off' : 'pk'][hc] : null;
  if (ho)
    $('say').insertAdjacentHTML(
      'beforeend',
      `<span class="hab">Autour de chez eux, <b>${nf(ho.hp[0])} %</b> des habitants auraient plus de trafic et <b>${nf(ho.hm[0])} %</b> en auraient moins.${Math.abs(ho.bus[0]) < 1 || Math.abs(ho.bus[0]) < ho.bus[1] ? ' La durée des bus change peu.' : ` Les bus mettraient environ <b>${nf(Math.abs(ho.bus[0]), 1)} %</b> de temps en ${ho.bus[0] > 0 ? 'plus' : 'moins'}.`}</span>`,
    );
  if (sub.length)
    $('say').insertAdjacentHTML(
      'beforeend',
      `<span class="hab">Ce plan ${S.sc === 1 ? 'change le sens de' : 'coupe'} ${plur(sub.length, 'rue prévue', 'rues prévues')} par le Département comme itinéraire de substitution de l'avenue de la République : ${esc(sub.join(', '))}.</span>`,
    );
  if (on && !JO) $('say').insertAdjacentHTML('beforeend', rueTxt());
  const n5 = D.sim.multiseed?.n_seeds,
    big = (a, v) => pct(m ? a : v),
    ms = (b, v) => (m ? `Moyenne de ${n5} tirages, ± ${nf(b, b < 10 ? 1 : 0)}. Carte : ${pct(v)}.` : 'Calculé sur un seul tirage.');
  const M = (v, l, sub, ver = null) =>
    `<div class="m"><b>${v}</b>${ver && !seul ? `<span class="v">${VT[ver]}</span>` : ''}<div class="l">${l}</div><small>${sub}</small></div>`;
  const min = t => {
    t = Math.round(t);
    return Math.floor(t / 60) + ' min ' + String(t % 60).padStart(2, '0');
  };
  const pd = (x, i = 3) => Math.max(0, x.times[i] - x.timesVide[i]),
    bou = (a, b, z) => `<br>Un trajet dure ${min(b)} au lieu de ${min(a)}, dont ${min(z)} de bouchons et d'attente.`;
  const kc = com(),
    comOk = on && kc.calme > kc.charge;
  $('res').classList.toggle('four', comOk);
  /* v75 : le bilan des commerces n'est affiché ici que s'il est positif ; sinon, un lien neutre vers le tableau complet, toujours dans l'onglet Commerces */ const mc = `<div class="m"><b>${nf(kc.calme)}</b><div class="l">commerces dont la rue devient plus calme<span style="font-weight:400;color:var(--mute)">, et ${nf(kc.charge)} plus chargée</span></div><small>Sur ${nf(kc.total)}. Estimation du modèle.</small></div>`;
  $('res').innerHTML = on
    ? M(big(m?.q_m, k.dQ), 'transit dans les rues de quartier', ms(m?.q_sd, k.dQ), vq) +
      M(big(m?.vcom_m, k.dV), 'voitures dans la ville', ms(m?.vcom_sd, k.dV)) +
      M(
        big(m?.att_m, pd(k.r) > 0 ? 100 * (pd(k.e) / pd(k.r) - 1) : 0),
        'temps perdu aux feux et dans les bouchons',
        `${min(pd(k.e))} par trajet dans la ville, au lieu de ${min(pd(k.r))}. Trajet complet : ${big(m?.int_m, k.dT[3])}${m ? ' ± ' + nf(m.int_sd, 1) : ''}.` +
          (!m && vhb === 'NON' && k.dT[3] <= NS.bilan_max_interne_pen_pct ? ' Les autres trajets locaux dépassent la limite.' : ''),
        vhb,
      ) +
      (comOk ? mc : '') +
      side(!comOk)
    : M(nf(k.r.vkmTrQuartiers) + ' km', 'parcourus chaque heure par le transit dans les rues de quartier', 'Hors grands axes') +
      M(nf(k.r.vehCommuneH), 'voitures par heure dans la ville', 'Hors A86') +
      M(
        min(k.r.times[3]),
        'pour un trajet dans la ville',
        'Durée moyenne en voiture, dont ' + min(pd(k.r)) + ' perdues aux feux et dans les bouchons',
      ) +
      side();
}
function side(com) {
  const s = D.sim.sensitivity?.by_sc?.[cid()],
    m = multi();
  const t = !changed()
    ? `<b>${D.sim.audit.n_emp_ok} ${D.sim.audit.n_emp_ok > 1 ? 'contrôles de terrain réussis' : 'contrôle de terrain réussi'} sur ${D.sim.audit.n_emp_tot}</b><span>Le modèle colle encore mal aux comptages.</span>`
    : s && m && S.sit === 'aujourdhui' && S.prd !== 'offpeak' && (!NV || S.niv === NV.actif)
      ? `<b>Résultat ${{ FRAGILE: 'fragile', CONDITIONNEL: 'assez solide', ROBUSTE: 'solide' }[s.tag] || s.tag.toLowerCase()}</b><span>Il tient dans ${nf(s.glob_pct)} % des ${D.sim.sensitivity.n_configs} jeux d'hypothèses.</span>`
      : `<b>Solidité non testée</b><span>${m ? 'Moyenne de plusieurs tirages, sans varier les autres hypothèses.' : "Cette combinaison n'a été calculée qu'une fois."}</span>`;
  return `<div class="side">${innerWidth > 640 ? t : `<span>${t.match(/<b>.*?<\/b>/)[0]}</span>`}<button class="btn" id="b_det">Voir le détail</button>${com ? '<button class="lk" id="b_com">Commerces : voir le détail</button>' : ''}</div>`;
}
$('say').onclick = e => {
  const b = e.target.closest('[data-rue]');
  if (b) open_(+b.dataset.rue, true);
};
$('res').onclick = e => {
  if (e.target.id === 'b_det') show('res');
  if (e.target.id === 'b_com') show('com');
};
