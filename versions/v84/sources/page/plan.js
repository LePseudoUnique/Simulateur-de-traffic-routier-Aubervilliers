/* ---------- alertes et recalcul du plan (v64) ---------- */
const MW = new Set(E0.filter(e => e[11] & 2).map(e => e[13]));
const segDe = r =>
  r.scope === 'street' && r.nom !== '(sans nom)'
    ? C.map((c, i) => (c.nom === r.nom ? i : -1)).filter(i => i >= 0)
    : AX?.[r.catIdx]?.grp || [r.catIdx];
const tri = a => [...new Set(a)].sort((x, y) => String(x).localeCompare(String(y), 'fr', { numeric: true }));
function busDe(r) {
  const ici = tri(segDe(r).flatMap(i => C[i].bus_lines));
  return {
    ici,
    rue: ici.length || r.nom === '(sans nom)' ? [] : tri(C.filter(c => c.nom === r.nom && (c._t ?? inTown(c.lat, c.lon))).flatMap(c => c.bus_lines)),
  };
}
const lig = a => (a.length > 1 ? 'lignes ' : 'ligne ') + a.join(', ');
function busCard(r) {
  const b = busDe(r);
  if (r.action === 'ferme')
    return `<div class="warn">${b.ici.length ? 'Bus à dévier : ' + esc(lig(b.ici)) + '.' : b.rue.length ? 'Aucun bus repéré sur ce tronçon, mais la rue porte ailleurs : ' + esc(lig(b.rue)) + '. À vérifier.' : 'Aucune ligne de bus repérée ici.'}</div>`;
  if (!b.ici.length) return '';
  return r.action === 'oneway'
    ? `<div class="warn">Rue de bus (${esc(lig(b.ici))}). Si le bus roule dans les deux sens, il lui faut un couloir en sens inverse.</div>`
    : r.action === 'filter'
      ? `<div class="warn">Rue de bus (${esc(lig(b.ici))}). Le filtre doit laisser passer le bus.</div>`
      : '';
}
const sig = () =>
  JSON.stringify([
    rmap()
      .map(r => [r.key, r.action, r.action === 'oneway' ? r.direction : '', r.scope])
      .sort(),
    S.rep,
    S.l15,
    S.sit,
  ]);
const parRue = b => {
  const o = {};
  b.filter(e => e >= 0).forEach(e => (o[nomB(e)] = o[nomB(e)] || []).push(e));
  return o;
};

function ecart(b) {
  const p = parRue(PB()),
    n = parRue(b);
  return {
    meme: Object.keys(n).filter(k => p[k] && p[k].join() === n[k].join()),
    autre: Object.keys(n).filter(k => p[k] && p[k].join() !== n[k].join()),
    entre: Object.keys(n).filter(k => !p[k]),
    sort: Object.keys(p).filter(k => !n[k]),
  };
}
const net = x => (Math.abs(x[0]) > 2.6 * x[1] && Math.abs(x[0]) >= 1 ? Math.sign(x[0]) : 0);
const avis = c => {
  const q = net(c.q),
    t = net(c.t);
  return q < 0 && t <= 0
    ? ['mieux', 'Il fait mieux que le plan de départ.']
    : q > 0 || (t > 0 && q === 0)
      ? ['pire', "Il fait moins bien que le plan de départ, qu'il vaut mieux garder."]
      : q < 0
        ? ['part', 'Il réduit plus le transit, mais allonge les trajets dans la ville.']
        : ['egal', "Il ne fait pas nettement mieux que le plan de départ : changer les panneaux n'apporterait rien de sûr."];
};
let RC = null;
function alertes() {
  const h = [],
    bt = (k, t, c = '') => `<button data-al="${k}" class="${c}">${t}</button>`,
    pr = alerteProjet();
  if (pr) h.push(pr);
  if (B) {
    const an = S.rules.filter(r => B.blockedRules?.[r.key]);
    if (an.length) h.push(`<span><b>Coupure non appliquée</b> : ${esc(tri(an.map(r => r.nom)).join(', '))}. Elle isolerait tout un secteur.</span>`);
  }
  const f = S.rules.filter(r => r.action === 'ferme' && !B?.blockedRules?.[r.key]),
    bu = tri(f.flatMap(r => busDe(r).ici));
  if (bu.length) h.push(`<span><b>Bus à dévier</b> : ${esc(lig(bu))}.</span>`);
  if (S.rules.length && CTL) {
    if (CTL.perdus)
      h.push(
        `<span><b>Accès coupé</b> : ${plur(CTL.perdus, 'carrefour ne peut plus être rejoint ou quitté', 'carrefours ne peuvent plus être rejoints ou quittés')} en voiture.</span>`,
      );
    if (CTL.rac?.length) {
      const x = CTL.rac.find(x => x.de && x.vers) || CTL.rac[0],
        v = [...new Set(x.b.map(nomB).filter(n => n !== '(sans nom)'))];
      h.push(
        `<span><b>Raccourci rouvert</b> entre ${esc(x.de || 'un grand axe')} et ${esc(x.vers || 'un autre axe')}${v.length ? ', par ' + esc(v.join(', ')) : ''}. Il faut déplacer ou ajouter un filtre.</span>` +
          bt('rac', 'Voir'),
      );
    } else if (CTL.rac) h.push('<span>Les filtres tiennent : ' + "vos changements n'ouvrent aucun nouveau raccourci." + '</span>');
  }
  if (S.sc === 1) {
    const vieux = S.plan ? S.plan.sig !== sig() : S.rules.length || S.rep || S.l15;
    if (RC)
      h.push(
        `<div class="av" aria-live="off"><b>Actualisation</b><b class="avp">${Math.floor(RC.p * 100)} %</b><progress max="1" value="${RC.p}" aria-label="Avancement de l'actualisation"></progress><span class="avt">${RC.t}</span><span class="avr">${resteTxt()}</span></div>` +
          bt('stop', 'Arrêter'),
      );
    else if (RCE) h.push(`<span>L'actualisation a échoué : ${esc(RCE)}</span>` + bt('calc', 'Réessayer', 'go2'));
    else if (vieux)
      h.push(
        `<span><b>Le plan de sens uniques n'est plus à jour.</b> Il ne tient pas compte de ${S.rules.length ? (S.plan ? 'vos dernières modifications' : 'vos modifications') : 'ce projet'}.</span>` +
          bt('calc', 'Actualiser', 'go2') +
          (S.plan ? bt('pub', 'Revenir au plan de départ') : ''),
      );
    else if (S.plan)
      h.push(
        `<span><b>Plan à jour.</b> ${S.plan.garde ? 'Le plan de départ reste le meilleur trouvé.' : `${{ mieux: 'Mieux que le plan de départ', pire: 'Pas mieux que le plan de départ', part: 'Moins de transit, mais trajets plus longs', egal: 'Pas nettement mieux que le plan de départ' }[avis(S.plan.cmp)[0]]} : transit de quartier ${pct(S.plan.cmp.q[0])} ± ${nf(S.plan.cmp.q[1], 1)}, sur ${S.plan.cmp.n} tirages.`} Les chiffres du bas viennent d'un seul tirage.</span>${S.plan.garde ? '' : bt('voir', 'Voir les rues') + bt('pub', 'Revenir au plan de départ')}`,
      );
  }
  /* v84 : une rue modifiée sans plan de sens uniques. Le bouton choisit le plan de sens uniques en cours et l'adapte aussitôt ; pour les filtres, la page dit pourquoi rien ne se recalcule. */
  if (S.rules.length && !S.sc)
    h.push("<span><b>Aucun plan n'est choisi.</b> L'outil peut chercher des sens uniques adaptés à vos modifications.</span>" + bt('cher', 'Chercher un plan', 'go2'));
  if (S.rules.length && S.sc > 1) h.push("<span><b>Ce plan ne s'adapte pas à vos modifications.</b> Seuls les plans de sens uniques se recalculent.</span>");
  $('al').innerHTML = h.map((x, i) => `<div${pr && !i ? ' class="nonr"' : ''}>${x}</div>`).join('');
  const hid = !h.length;
  if ($('al').hidden !== hid) {
    $('al').hidden = hid;
    map.invalidateSize({ animate: false });
  }
}
let RCE = null;
$('al').onclick = e => {
  const k = e.target.closest('[data-al]')?.dataset.al;
  if (!k) return;
  if (k === 'calc') recalcul();
  if (k === 'cher') {
    if (RC) {
      RC.fin();
      RC = null;
    }
    S.eq = false;
    S.sc = 1;
    S.plan = null;
    upd();
    recalcul();
  }
  if (k === 'stop') {
    RC?.fin();
    RC = null;
    alertes();
  }
  if (k === 'pub') {
    S.plan = null;
    upd();
  }
  if (k === 'voir') show('plan');
  if (k === 'prj') voirProjet();
  if (k === 'prjd') show('res');
  if (k === 'rouv') {
    situation('rouverte');
    upd();
  }
  if (k === 'rac') {
    const x = CTL.rac.find(x => x.de && x.vers) || CTL.rac[0];
    map.fitBounds(L.latLngBounds(x.b.flatMap(b => [D.sim.nodes[E0[b][0]], D.sim.nodes[E0[b][1]]]).map(n => [n[0], n[1]])), {
      padding: [70, 70],
      maxZoom: 17,
    });
    selL.clearLayers();
    x.b.forEach(b => {
      const c = C[catB(b)]?.coords;
      if (c) L.polyline(c, { renderer: rData, interactive: false, color: col('--more'), weight: 13, opacity: 0.35 }).addTo(selL);
    });
  }
};
