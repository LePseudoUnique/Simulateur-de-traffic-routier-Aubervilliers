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
    S.sit === 'date' ||
    S.rules.length ||
    S.l15 ||
    S.dem ||
    S.tr ||
    S.wm !== (D.sim.bench_cfg?.wardrop_mode || 'symetrique') ||
    !['peak', 'offpeak'].includes(S.prd)
  )
    return null;
  return NV.multiseed[niv][S.prd === 'offpeak' ? 'off' : 'pk'][S.rep ? casProjet() : cid()] || null;
}
const SANS_T = () => (S.sit === 'date' ? 'Avec ces travaux' : 'Sans la traversée');
const nivs = () =>
  NV && S.sc && multi() ? NV.ordre.map(n => ({ n, lab: NV.libelles[n], cible: NV.cibles_interne_pct[n][S.sc], m: multi(n) })) : [];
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
function ruesPane() {
  const x = rues(),
    t = (h, a) =>
      h2t(h, a.length ? (a.length > 1 ? `${a.length} rues citées, d'abord ${esc(a[0][0])}` : esc(a[0][0])) : 'Aucune') +
      (a.length
        ? tb(
            th('Rue', RF(), 'Avec', 'Évolution', 'Écart'),
            a.map(v => tr(`<button class="lk" data-rue="${v[4]}">${esc(v[0])}</button>`, nf(v[1]), nf(v[2]), `<b>${evoR(v[1], v[2])}</b>`, sg(v[2] - v[1]) + (v[3] ? ' ± ' + nf(v[3]) : ''))),
          )
        : '<p>Aucune.</p>'),
    S_ = RUES.S;
  return (
    t('Rues qui se chargent le plus', x.plus) +
    t("Rues qui s'allègent le plus", x.moins) +
    `<p>Voitures par heure, deux sens additionnés, moyenne de la rue. ${x.n > 1 ? `Moyenne de ${x.n} tirages ± écart type.` : 'Un seul tirage.'} Une rue est citée si elle change d'au moins ${S_.ecart} voitures par heure et de ${nf(100 * S_.part)} %, ${x.n > 1 ? `dans le même sens pour ${nf(S_.accord * x.n)} tirages sur ${x.n}, ` : ''}et si elle en porte au moins ${S_.mini} avant ou après. Ces seuils sont des choix. ${notePeu([...x.plus, ...x.moins])} ${relI('ko', 14)} Simple estimation.</p>`
  );
}
function answer() {
  alertes();
  if (PH) return phReponse();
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
  verd = [vq, vt, vhb];
  const seul = SEUL() && !S.sc && !S.rules.length && !S.l15 && !S.rep;
  const x = on ? effets() : null;
  /* v96, demande de Léo : le résumé met en avant ce qui s'améliore, avec une seule contrepartie. Marges, hypothèses, solidité et autres contreparties sont en tête du détail (resumeDet). Une hausse du transit, ou un effet pas net, reste dit en premier. */
  $('say').innerHTML = JO
    ? jPhrase()
    : !on
      ? S.sit === 'aujourdhui'
        ? "La ville aujourd'hui, pendant les travaux. Aucun aménagement."
        : S.sit === 'date'
        ? `${SITS.date[1]}, avec ${plur(ruesT().length, 'rue', 'rues')} en travaux en plus de la ligne 15. Aucun aménagement.`
        : 'La ville avec la traversée rouverte. Aucun aménagement.'
      : seul
        ? x.q.s
          ? x.q.s > 0
            ? `${SANS_T()}, le transit augmente dans les rues de quartier.`
            : `${SANS_T()}, le transit recule dans les rues de quartier.`
          : `${SANS_T()}, le transit change peu dans les rues de quartier.`
        : x.q.s < 0
          ? `Ce qui s'améliore <small>selon le modèle</small>`
          : phraseEffets(x);
  const M = (v, l, sub) => `<div class="m"><b>${v}</b><div class="l">${l}</div><small>${sub}</small></div>`;
  /* v82 : aucun bilan des commerces en première page, quel que soit le résultat. Un lien mène au tableau complet, hausses et baisses, dans l'onglet Commerces. */
  $('res').innerHTML = on
    ? gainsHtml(gains(x), seul || x.q.s >= 0) + side(true, x)
    : M(nf(k.r.vkmTrQuartiers) + ' km', 'parcourus chaque heure par le transit dans les rues de quartier', 'Hors grands axes') +
      M(nf(k.r.vehCommuneH), 'voitures par heure dans la ville', 'Hors A86') +
      M(nf(kmPetites(B, 1)) + ' km', 'parcourus chaque heure dans les petites rues', 'Toutes les voitures, transit compris') +
      side();
}
/* tout ce qui s'améliore nettement, sans choisir : même règle « net » que partout. [variation, texte], ou [, phrase] pour un nombre qui n'est pas une variation : il s'écrit sous la colonne, sur sa propre ligne (v99) */
function gains(x) {
  const c = cas(),
    I = c && IN[per()][c],
    l = [],
    a = (e, t) => e.s < 0 && l.push([pct(e.m), t]);
  a(x.q, 'transit dans les rues de quartier');
  a(x.loc, 'voitures dans les petites rues');
  a(parType().coll, 'voitures dans les rues collectrices');
  a(x.vcom, 'voitures dans la ville');
  a(x.int, 'durée des trajets en voiture dans la ville');
  if (I) {
    if (sens(I.att, 1) < 0) l.push([pct(I.att[0]), 'temps perdu aux feux et dans les bouchons']);
    if (sens(I.bus, 1) < 0) l.push([pct(I.bus[0]), 'durée des trajets en bus']);
    if (sens(I.hd, 1) > 0) l.push([, `<b>${nf(I.hm[0])} % des habitants</b> avec moins de trafic autour de chez eux, ${nf(I.hp[0])} % avec plus`]);
    if (sens(I.ed, 1) > 0) l.push([, `<b>${nf(I.em[0])} écoles et crèches</b> avec moins de trafic autour, ${nf(I.ep[0])} avec plus`]);
  }
  const k = climat();
  if (k?.jour && k.co2ok) l.push(['−' + kgC(k.complet.co2.m), 'de CO2 par jour']);
  if (k?.jour && k.accok) l.push(['−' + nbA(k.complet.acc.m), 'accidents corporels par an']);
  return l;
}
const gainsHtml = (l, titre) =>
  l.length ? `<div class="gains">${titre ? '<h3>Ce qui s\'améliore</h3>' : ''}<ul>${[...l.filter(x => x[0]), ...l.filter(x => !x[0])].map(([v, t]) => (v ? `<li><b>${v}</b><span>${t}</span></li>` : `<li class="ph">${t}</li>`)).join('')}</ul></div>` : '<p class="gains">Aucune amélioration nette.</p>';
/* ce que le résumé ne dit plus : en tête de « L'essentiel » */
function resumeDet(x) {
  const c = cas(),
    o = c && IN[per()][c],
    ro = casRo();
  return (
    `<p class="tete">${phraseEffets(x)}</p>` +
    phraseTaille(x.q) +
    (o && (o.hm[0] || o.hp[0]) ? `<span class="hab">Autour de chez eux, <b>${nf(o.hm[0])} %</b> des habitants auraient moins de trafic et <b>${nf(o.hp[0])} %</b> en auraient plus.${sens(o.bus, 1) < 0 ? ` Les bus gagneraient environ <b>${pcA(o.bus[0])} %</b> de temps.` : ''}</span>` : '') +
    phraseClimat(climat()) +
    phraseSolide() +
    `<span class="hab">${solTxt(ro)}</span>` +
    phraseVegetal()
  );
}
/* le verdict de solidité : titre et explication */
function solTxt(ro) {
  const s = D.sim.sensitivity?.by_sc?.[cid()],
    m = multi();
  return ro
    ? `<b>Résultat ${RO.combi[ro].f.tout >= 80 ? 'solide' : RO.combi[ro].f.tout >= 50 ? 'assez solide' : 'fragile'}.</b> Le calcul a été refait ${RO.n_combi} fois en changeant les hypothèses. Les trois objectifs sont atteints ensemble ${fois(RO.combi[ro].f.tout) ? nf(fois(RO.combi[ro].f.tout)) + ' fois' : 'zéro fois'}.`
    : s && m && !S.rep && S.sit === 'aujourdhui' && S.prd !== 'offpeak' && (!NV || S.niv === NV.actif)
      ? `<b>Résultat ${{ FRAGILE: 'fragile', CONDITIONNEL: 'assez solide', ROBUSTE: 'solide' }[s.tag] || s.tag.toLowerCase()}.</b> Le calcul a été refait ${D.sim.sensitivity.n_configs} fois en changeant les hypothèses. Le résultat tient dans ${nf(s.glob_pct)} % des cas.`
      : `<b>Solidité non testée.</b> ${m || recal() || (S.sc === 6 && mesure(simule())) ? 'Moyenne de plusieurs tirages, sans varier les autres hypothèses.' : "Cette combinaison n'a été calculée qu'une fois."}`;
}
function side(com, x) {
  if (x) {
    const c = [...contreparties(x), ...contreClimat(climat())][0],
      a = avisRes();
    return `<div class="side court">${JO || !c ? '' : `<p class="cp"><b>Contrepartie :</b> ${esc(c[0])}.</p>`}${JO || !a.length ? '' : `<p class="cp">${a.map(z => z[0]).join(' ')}</p>`}${JO ? '' : courtVegetal()}<span class="act"><button class="btn" id="b_det">Voir les détails</button>${com ? '<button class="lk" id="b_com">Commerces</button>' : ''} <button class="lk" id="b_eco">Écoles</button></span>${phPossible() ? '<button class="bph" id="b_ph">Réaliser en plusieurs phases</button>' : ''}${pistes()}</div>`;
  }
  const t = `<b>${D.sim.audit.n_emp_ok} ${D.sim.audit.n_emp_ok > 1 ? 'contrôles de terrain réussis' : 'contrôle de terrain réussi'} sur ${D.sim.audit.n_emp_tot}</b><span>Le modèle colle encore mal aux comptages.</span>`;
  return `<div class="side">${innerWidth > 640 ? t : `<span>${t.match(/<b>.*?<\/b>/)[0]}</span>`}<button class="btn" id="b_det">Voir les détails</button>${com ? '<button class="lk" id="b_com">Commerces : voir le détail</button>' : ''}</div>`;
}
document.querySelector('footer').addEventListener('click', e => {
  const b = e.target.closest('[data-det]');
  if (b && b.dataset.det === 'clim') {
    show('cli');
  } else if (b) show(b.dataset.det);
});
$('res').onclick = e => {
  if (e.target.id === 'b_det') show('res');
  if (e.target.id === 'b_com') show('com');
  if (e.target.id === 'b_eco') ecolesVoir();
};
