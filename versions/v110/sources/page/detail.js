/* ---------- détail et méthode ----------
   Refait en v96 : un menu en quatre groupes, une page par question, des sections repliées qui affichent déjà leur réponse.
   Ajouter une page : une ligne dans TABS et une dans PAGES. Le menu, le pliage et, dans « Vos résultats », la carte de « L'essentiel » suivent seuls.
   Une section = un titre h2t(titre, réponse courte) et ce qui suit, jusqu'au titre d'après. Un h2 simple marche aussi, sans réponse. */
const GRP = [
  ['res', 'Vos résultats'],
  ['cmp', 'Comparer les plans'],
  ['fia', "Peut-on s'y fier ?"],
  ['mod', 'Comprendre et régler'],
];
/* clé, nom, groupe, à quoi sert la page, 'ouvert' si rien ne doit être replié */
const TABS = [
  ['res', "L'essentiel", 'res', 'Ce qui s\'améliore, ce qui se dégrade.', 'ouvert'],
  ['rue', 'Rues', 'res', 'Quelles rues se chargent, lesquelles s\'allègent.'],
  ['tps', 'Temps de trajet', 'res', 'En voiture, en bus et dans les bouchons.'],
  ['voi', 'Voitures', 'res', 'Combien de voitures, et où passent les trajets.'],
  ['cli', 'CO2 et accidents', 'res', 'Ce que le modèle estime, et ce que des arbres absorberaient.'],
  ['cout', 'Coût', 'res', 'Ce que coûterait le plan, ce qui est compté et ce qui ne l\'est pas.', 'ouvert'],
  ['bru', 'Bruit', 'res', 'Le bruit du trafic devant les façades, et ce que le plan y change.'],
  ['com', 'Commerces', 'res', 'Les commerces dont la rue change.'],
  ['eco', 'Écoles', 'res', 'Le trafic devant chaque école, avant et après.'],
  ['veg', 'Végétaliser', 'res', 'La place gagnée pour des arbres quand une rue passe à sens unique.'],
  ['jour', 'La journée', 'res', 'L\'effet heure par heure.'],
  ['cmp', 'Plans côte à côte', 'cmp', 'Les plans publiés, avec les mêmes indicateurs.'],
  ['niv', 'Niveaux', 'cmp', 'Ce que veut dire « modéré » ou « ambitieux ».', 'ouvert'],
  ['plan', 'Vos propositions', 'cmp', 'Les simulations faites depuis l\'ouverture de la page.', 'ouvert'],
  ['ctl', 'Ce résultat', 'fia', 'Le résultat affiché tient-il, et de quoi dépend-il ?'],
  ['sol', 'Solidité des plans', 'fia', 'L\'effet des plans reste-t-il le même si une hypothèse est fausse ?'],
  ['cnt', 'Comptages', 'fia', 'Le modèle face aux chiffres du terrain.'],
  ['src', 'Sources', 'fia', 'D\'où vient chaque donnée, et combien elle pèse.'],
  ['aud', 'Contrôles', 'fia', 'Les vérifications automatiques.'],
  ['gui', 'Guide', 'mod', 'Comment le modèle calcule.'],
  ...(OR ? [['ori', 'Origine des voitures', 'mod', 'D\'où viennent celles qui passent en ville.']] : []),
  ['pha', 'Phases', 'mod', 'Poser un plan en plusieurs fois, et dans quel ordre.', 'ouvert'],
  ['reg', 'Réglages', 'mod', 'Changer les hypothèses du calcul affiché.', 'ouvert'],
  ['ver', 'Versions', 'mod', 'Ce qui a changé, version par version.'],
];
let tab = 'res',
  sf = 'ALL';
const h2t = (t, rep = '', id = '') => `<h2${id ? ` id="${id}"` : ''}${rep ? ` data-r="${String(rep).replace(/"/g, '&quot;')}"` : ''}>${t}</h2>`,
  bornes = l => [Math.min(...l), Math.max(...l)],
  sec = x => nf(x) + ' s',
  secE = x => (x < 0 ? '−' : '+') + sec(Math.abs(x)),
  extreme = (l, k) => { const m = [...l].sort((a, b) => a[0] - b[0])[0]; return k === 'int' ? `De ${de(...bornes(l.map(x => x[0])))}` : `Le plus bas : ${m[1]}, ${pct(m[0])}`; };
function show(t) {
  if (t !== tab) $('pane').scrollTop = 0;
  tab = TABS.some(x => x[0] === t) ? t : 'res';
  menuDet(false);
  pane();
  if (!$('dlg').open) $('dlg').showModal();
}
$('b_ver').textContent = 'Version ' + D.versions[0].v;
$('b_ver').onclick = () => show('ver');
$('b_meth').onclick = () => show('src');
$('dlgx').onclick = () => $('dlg').close();
$('dlg').onclick = e => {
  if (e.target === $('dlg')) $('dlg').close();
};
/* sur téléphone, le menu est derrière un bouton */
function menuDet(o) {
  $('dlg').classList.toggle('mo', o);
  $('tabm').setAttribute('aria-expanded', o);
}
$('tabm').onclick = () => menuDet(!$('dlg').classList.contains('mo'));
$('tabs').onclick = e => {
  const b = e.target.closest('[data-t]');
  if (b) {
    show(b.dataset.t);
    $('pane').scrollTop = 0;
    ($('tabm').offsetParent ? $('tabm') : $('tabs').querySelector('[aria-current]')).focus();
  }
};
const tr = (...c) => '<tr>' + c.map((x, i) => `<td class="${i ? 'n' : 'name'}">${x}</td>`).join('') + '</tr>',
  th = (...c) => '<tr>' + c.map((x, i) => `<th class="${i ? 'n' : 'name'}">${x}</th>`).join('') + '</tr>',
  tb = (h, r) => `<div class="scroll"><table>${h}${r.join('')}</table></div>`;
/* ---------- les pages de résultats ---------- */
const SANS = '<p>Vous regardez la ville de départ. Choisissez un aménagement ou modifiez une rue pour voir un effet.</p>';
function essPage() {
  if (!B) return '<p>Calcul en cours.</p>';
  const x = changed() && effets();
  return (
    projetPane() +
    (x ? resumeDet(x) : SANS) +
    bilan() +
    (x ? contrePane([...contreparties(x), ...contreClimat(climat())]) : '') +
    tuiles()
  );
}
/* une carte par page de résultats : son nom et la réponse de sa première section */
function tuiles() {
  const l = TABS.filter(([k, , g]) => (g || 'res') === 'res' && k !== 'res').concat(TABS.filter(([k]) => k === 'ctl'));
  return (
    '<h2>Pour aller plus loin</h2><div class="tui">' +
    l
      .map(([k, t, , d]) => {
        const r = plier(k, PAGES[k]()).find(z => z.rep)?.rep;
        return `<button data-t="${k}"><b>${t}</b><span>${r || d || ''}</span></button>`;
      })
      .join('') +
    '</div>'
  );
}
function ruePage() {
  if (!B) return '<p>Calcul en cours.</p>';
  const k = calc(B), e = k.e, r = k.r, s = B.shares;
  return (
    (changed() ? typesPane() + ruesPane() : SANS) +
    h2t('Deux axes suivis de près', changed() ? `République ${pct(ecartP(e.republiqueFlow, r.republiqueFlow))}, Landy ${pct(ecartP(e.landyFlow, r.landyFlow))}` : '') +
        tb(
          th('Axe', RF(), 'Avec', 'Écart'),
          [
            [
              'Avenue de la République, trajets équivalents',
              nf(r.republiqueFlow, 1),
              nf(e.republiqueFlow, 1),
              pct(r.republiqueFlow ? 100 * (e.republiqueFlow / r.republiqueFlow - 1) : 0),
            ],
            [
              'Rue du Landy, trajets équivalents',
              nf(r.landyFlow, 1),
              nf(e.landyFlow, 1),
              pct(r.landyFlow ? 100 * (e.landyFlow / r.landyFlow - 1) : 0),
            ],
          ].map(x => tr(...x)),
        ) +
    h2t('Axes les plus chargés', esc(e.top5[0].nom)) + '<ol>' +
        e.top5.map(x => `<li>${esc(x.nom)} (${nf(x.val, 1)} trajets équivalents)</li>`).join('') +
'</ol>'
  );
}
function tpsPage() {
  if (!B) return '<p>Calcul en cours.</p>';
  const k = calc(B), e = k.e, r = k.r, s = B.shares;
  return (
    h2t('Durée des trajets en voiture', changed() ? `Habitants et trafic local : ${pct(k.dL)}` : `Trajets dans la ville : ${sec(r.times[3])}`) +
        (NV ? '<p>Temps comparés sur les mêmes trajets, avant et après.</p>' : '') +
        tb(
          th('Trajets', RF(), 'Avec', 'Écart'),
          [
            ['Transit régional (' + nf(100 * s[0]) + ' % des flux)', r.times[0], e.times[0], k.dT[0]],
            ["dont traversée d'Aubervilliers", r.transitCommuneS, e.transitCommuneS, k.dTC],
            ['Habitants qui sortent (' + nf(100 * s[1]) + ' %)', r.times[1], e.times[1], k.dT[1]],
            ['Personnes qui entrent (' + nf(100 * s[2]) + ' %)', r.times[2], e.times[2], k.dT[2]],
            ['Trajets dans la ville (' + nf(100 * s[3]) + ' %)', r.times[3], e.times[3], k.dT[3]],
            ['<b>Habitants et trafic local</b>', k.loc0, k.loc, k.dL],
            ['Tous les trajets', r.allWeighted, e.allWeighted, k.dAll],
          ].map(x => tr(x[0], sec(x[1]), sec(x[2]), pct(x[3]))),
        ) +
    (changed() ? habPane() : '') +
    h2t('Temps perdu dans les bouchons', (() => { const f = x => Math.max(0, x.times[3] - x.timesVide[3]); return `Trajets dans la ville : ${changed() ? secE(f(e) - f(r)) : sec(f(r))}`; })()) + '<p>Durée du trajet moins durée du même trajet dans des rues vides, avec le délai normal des feux.</p>' +
        tb(
          th('Trajets', RF(), 'Avec', 'Écart'),
          [
            ['Habitants qui sortent', 1],
            ['Personnes qui entrent', 2],
            ['Trajets dans la ville', 3],
          ].map(([n, i]) => {
            const f = x => Math.max(0, x.times[i] - x.timesVide[i]),
              a = f(r),
              b = f(e);
            return tr(n, sec(a), sec(b), (b - a < 0 ? '−' : '+') + sec(Math.abs(b - a)) + (a >= 1 ? `, <b>${pct(100 * (b / a - 1))}</b>` : ''));
          }),
        ) +
    h2t('Les bus', changed() ? `Durée des lignes : ${pct(100 * (busT(e) / busT(r) - 1))}` : '') + '<p>Durée de toutes les lignes de jour dans la ville : ' +
        pct(100 * (busT(e) / busT(r) - 1)) +
        '. Aucune rue de bus ne change de sens dans le plan de sens uniques. Avec les filtres, les bus passent.</p>'
  );
}
function voiPage() {
  if (!B) return '<p>Calcul en cours.</p>';
  const k = calc(B), e = k.e, r = k.r, s = B.shares;
  return (
    h2t('Voitures et kilomètres, par heure', changed() ? `Voitures dans la ville : ${pct(ecartP(e.vehCommuneH, r.vehCommuneH))}` : `${nf(r.vehCommuneH)} voitures par heure dans la ville`) +
        tb(
          th('Mesure', RF(), 'Avec', 'Écart'),
          [
            ['Voitures sur tout le réseau', r.vehReseauH, e.vehReseauH],
            ['Voitures dans la ville, hors A86', r.vehCommuneH, e.vehCommuneH],
            ['dont trafic local', r.vehLocauxH, e.vehLocauxH],
            ['Kilomètres parcourus en ville', r.vehKmUrbainH, e.vehKmUrbainH],
            ['Voitures présentes au même moment', r.stockVehUrbain, e.stockVehUrbain],
            ['Km de transit dans les rues de quartier', r.vkmTrQuartiers, e.vkmTrQuartiers],
          ].map(x => tr(x[0], nf(x[1]), nf(x[2]), pct(x[1] ? 100 * (x[2] / x[1] - 1) : 0))),
        ) +
        `<p>${nf(k.by, 1)} % du transit contourne la ville, contre ${nf(k.by0, 1)} % au départ. Report modal du transit : ${nf(B.modalShiftPct || 0, 1)} %.</p>` +
    (changed() ? decPane() : '')
  );
}
const cliPage = () => (B ? (climatPane() || SANS) + carbonePane() + repereSecu() : '<p>Calcul en cours.</p>');
function ctlPage() {
  if (!B) return '<p>Calcul en cours.</p>';
  return (
    (changed()
      ? h2t('Les trois objectifs', `${verd.filter(x => x === 'OK').length} sur 3 atteints`) +
            tb(th('Objectif', 'Verdict'), [
              tr('Au moins ' + nf(NS.bilan_min_quartiers_drop_pct) + ' % de transit en moins dans les rues de quartier', VT[verd[0]]),
              tr(
                'Transit découragé : traversée plus longue de ' +
                  nf(NS.bilan_min_tr_pen_pct) +
                  ' %, ' +
                  nf(NS.bilan_min_veh_com_drop_pct) +
                  ' % de voitures en moins en ville, ou ' +
                  nf(NS.bilan_min_bypass_gain_pts) +
                  ' points de contournement en plus',
                VT[verd[1]],
              ),
              tr(
                'Trajets dans la ville allongés de ' +
                  nf(NS.bilan_max_interne_pen_pct, 1) +
                  ' % au plus, trajets sortants de ' +
                  nf(NS.bilan_max_sortant_pen_pct) +
                  ' %, ensemble local de ' +
                  nf(NS.bilan_max_desserte_pen_pct) +
                  ' %',
                VT[verd[2]],
              ),
            ]) +
            '<p>' +
            (multi()
              ? 'Verdicts établis sur ' + D.sim.multiseed.n_seeds + ' tirages. Les pages « Temps de trajet » et « Voitures » montrent le tirage affiché sur la carte.'
              : 'Verdicts et tableaux établis sur un seul tirage.') +
            '</p>' +
        controlePane(effets()) +
        infRes()
      : SANS) +
    (nivs().length
      ? h2t('Selon le report vers le vélo', `Durée en ville : ${de(...bornes(nivs().map(x => x.m.int_m)))}`) + "<p>Part des trajets dans la ville qui passent de la voiture au vélo. Les écarts entre hypothèses restent souvent plus petits que la variation d'un tirage à l'autre (±).</p>" +
            tb(
              th('Hypothèse', 'Report visé', 'Durée en ville', 'Voitures en ville', 'Transit de quartier', 'Habitants'),
              nivs().map(x =>
                tr(
                  x.lab,
                  nf(x.cible, x.cible % 1 ? 1 : 0) + ' %',
                  pct(x.m.int_m) + ' ± ' + nf(x.m.int_sd, 1),
                  pct(x.m.vcom_m) + ' ± ' + nf(x.m.vcom_sd, 1),
                  pct(x.m.q_m) + ' ± ' + nf(x.m.q_sd),
                  VT[x.m.v_h] || x.m.v_h,
                ),
              ),
            )
      : '')
  );
}
/* ---------- comparer, fiabilité, réglages ---------- */
function cmpPage() {
  let h;
    const p = S.prd === 'offpeak' ? 'off' : 'pk',
      m = (NV ? NV.multiseed[S.niv] : D.sim.multiseed)?.[p];
    h = `<p><b>Les aménagements, ${p === 'off' ? 'en journée' : "à l'heure de pointe"}.</b> Le point est la moyenne de ${D.sim.multiseed?.n_seeds || 0} tirages de trajets, la barre l'écart type autour. Situation : ${S.sit === 'date' ? "la ville d'aujourd'hui, avec le seul chantier de la ligne 15. Ces moyennes n'existent pas mois par mois" : SITS[S.sit][1].toLowerCase()}. Sans ligne 15, sans projet et sans rue modifiée.</p>`;
    if (m)
      [
        ['q', 'Transit dans les rues de quartier', 'v_q'],
        ['vcom', 'Voitures dans la ville', ''],
        ['int', 'Durée des trajets dans la ville', 'v_h'],
      ].forEach(([k, t, v]) => {
        const a = ORDV.map(i => m[i]),
          lo = Math.min(0, ...a.map(x => x[k + '_m'] - x[k + '_sd'])),
          hi = Math.max(0, ...a.map(x => x[k + '_m'] + x[k + '_sd'])),
          P = x => 4 + (92 * (x - lo)) / (hi - lo || 1);
        h +=
          h2t(t, extreme(a.map((x, i) => [x[k + '_m'], NOMC[ORDV[i]]]), k)) + `<div class="cmp">` +
          a
            .map(
              (x, i) =>
                `<b>${NOMC[ORDV[i]]}</b><div class="t" style="--z:${P(0)}%"><span class="r" style="left:${P(x[k + '_m'] - x[k + '_sd'])}%;width:${P(x[k + '_m'] + x[k + '_sd']) - P(x[k + '_m'] - x[k + '_sd'])}%"></span><span class="d" style="left:${P(x[k + '_m'])}%"></span></div><span><b>${pct(x[k + '_m'])}</b><br><span class="tag">${v ? VT[x[v]] || x[v] : ''}</span></span>`,
            )
            .join('') +
          '</div>';
      });
    h += bilCmp();
    const tq = D.sit.sit[S.sit].transit?.[p];
    if (tq)
      h +=
        h2t('Où passe le transit dans les quartiers', 'Petites rues et rues collectrices séparées') + '<p>Le premier graphique compte ensemble les petites rues et les rues collectrices (Charles Tillon, Henri Barbusse, quais). Les filtres ferment les traversées des petites rues, pas celles des collectrices : ' +
        QE[1] +
        ' quartiers sur ' +
        QE[2] +
        ' avec ' +
        nF +
        ' filtres, ' +
        QE[0] +
        ' avec ' +
        nE +
        ' filtres.</p>' +
        tb(th('Transit, moyenne de 5 tirages', ...ORDV.map(i => NOMC[i])), [
          tr('Petites rues', ...ORDV.map(i => tq.local[i]).map(tqv)),
          tr('Rues collectrices', ...ORDV.map(i => tq.coll[i]).map(tqv)),
        ]);
    const q = D.sim.sensitivity,
      VQ = [...VL.map(v => v.id).filter(i => q?.by_sc[i]), '4', '2'];
    if (q && p === 'pk' && S.sit === 'aujourdhui')
      h +=
        h2t('Premiers essais de solidité (v80)', q.n_configs + ' calculs') + '<p>Une hypothèse changée à la fois. La page « Solidité des plans » les change toutes ensemble. ' +
        q.n_configs +
        " calculs en tout. Un aménagement tient quand les trois objectifs sont atteints ensemble.</p>" +
        tb(
          th('Aménagement', 'Tient dans', 'Avis'),
          ORDV.filter(i => q.by_sc[i]).map(i => tr(NOMC[i], nf(q.by_sc[i].glob_pct) + ' % des cas', esc(q.by_sc[i].tag.toLowerCase()))),
        ) +
        solPane(q) +
        (q.jeux
          ? '<p>Transit dans les rues de quartier, puis durée des trajets en ville, avec chaque hypothèse.</p>' +
            tb(
              th('Hypothèse', ...VQ.map(c => NOMC[c])),
              q.jeux.map(j => tr(esc(j.nom), ...VQ.map(c => pct(j.r[c].q[0]) + ' ± ' + nf(j.r[c].q[1], 0) + ', durée ' + pct(j.r[c].int[0])))),
            ) +
            '<p>± : écart type entre 5 tirages de trajets.</p>'
          : '');
    return h;
}
const cntPage = () =>
      notePane() +
      h2t('En voitures par jour', 'Comme dans les versions précédentes') + "<h3>Comptages réels</h3><p>Véhicules par jour. Le simulé vient du modèle, avec la traversée rouverte : tous les comptages datent d'avant le chantier.</p>" +
      ['ok', 'mid']
        .map(
          f =>
            (f === 'mid'
              ? "<h3>Volumes de l'étude Systra</h3><p>Lus sur les cartes de l'étude, à 20 % près. L'étude s'appuie sur 50 comptages.</p>"
              : '') +
            tb(
              th('Axe', f === 'ok' ? 'Compté' : 'Étude', 'Simulé', 'Écart'),
              D.cnt
                .filter(c => c.f === f)
                .map(c =>
                  tr(
                    `<span style="display:inline-flex;gap:7px">${relI(c.f)}<span>${esc(c.rue)} ${VERS[c.sens]}<br><small class="tag">${f === 'ok' ? esc(c.src) : ''}</small></span></span>`,
                    nf(c.obs),
                    nf(c.sim),
                    pct(100 * (c.sim / c.obs - 1)),
                  ),
                ),
            ),
        )
        .join('') +
      h2t('Entrées de ville', plur(D.gates.length, 'porte', 'portes')) +
      tb(
        th('Porte', 'Entrées/j', 'Sorties/j', 'Simulé/h'),
        D.gates.map(g =>
          tr(
            esc(g.nom),
            ...[
              ['ent', 'fe'],
              ['sor', 'fs'],
            ].map(([v, f]) => (g[v] == null ? '' : `<span style="display:inline-flex;gap:6px">${g[f] ? relI(g[f], 15) : ''}${nf(g[v])}</span>`)),
            B?.ev.gateInH ? `${nf(B.ev.gateInH[g.g] || 0)} / ${nf(B.ev.gateOutH[g.g] || 0)}` : '',
          ),
        ),
      );
function srcPage() {
  let h;
    const R = D.sim.sources_registry,
      F = {
        ALL: 'Toutes',
        OFFICIEL_OBSERVE: 'Données officielles',
        SCRAPE_GEOSPATIAL: 'OpenStreetMap et API',
        HYPOTHESE_MODELE: 'Hypothèses du modèle',
      };
    h =
      infPane() +
      h2t('D\'où viennent les données', plur(R.length, 'source', 'sources')) + (INF ? '<p>Rangées de la plus influente à la moins influente. Ouvrez une fiche pour voir les essais.</p>' : '') + '<div class="pick">' +
      Object.entries(F)
        .map(
          ([k, t]) =>
            `<button data-f="${k}" aria-pressed="${sf === k}">${t} (${k === 'ALL' ? R.length : R.filter(r => r.statut === k).length})</button>`,
        )
        .join('') +
      '</div>' +
      infGroupes(
        R.filter(r => sf === 'ALL' || r.statut === sf),
          r =>
            `<details class="src" id="s_${esc(r.id_source)}"><summary>${esc(r.domaine)} <span class="tag">${esc(r.statut_label)}</span> ${infTag(r.id_source)}</summary>${infFiche(r.id_source)}<p><b>Source.</b> ${esc(r.source_exacte)}</p><p><b>Valeurs.</b> ${esc(r.valeurs_injectees)}</p><p><b>Rôle.</b> ${esc(r.usage_modele)}</p><p><b>Limite.</b> ${esc(r.limite_et_verification)}</p></details>`,
      );
    return h;
}
function verPage() {
  let h;
    const jr = d => new Date(d + 'T12:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
    h =
      `<p>Vous utilisez la version ${D.versions[0].v}, du ${jr(D.versions[0].date)}. Les chiffres d'une version à l'autre ne sont pas toujours comparables, car le modèle change.</p>` +
      D.versions
        .map(
          x =>
            `${h2t(`Version ${x.v} : ${esc(x.titre)}`, jr(x.date))}<div class="jv"><ul>${x.points.map(p => `<li>${esc(p)}</li>`).join('')}</ul>${x.correction ? `<p class="cor"><b>Correction.</b> ${esc(x.correction)}</p>` : ''}</div>`,
        )
        .join('') +
      h2t('Versions 1 à 56') + '<p>Elles ont été faites avant ce journal.</p>';
    return h;
}
const regPage = () =>
      (NV
        ? '<h2>Report vers le vélo</h2><p>Combien de trajets dans la ville quittent la voiture quand les rues sont apaisées. Le réglage central sert par défaut.</p><div class="pick">' +
          NV.ordre.map(k => `<button data-n="${k}" aria-pressed="${S.niv === k}">${NV.libelles[k]}</button>`).join('') +
          '</div>' +
          tb(
            th('Aménagement', ...NV.ordre.map(k => NV.libelles[k])),
            [1, 2, 3].map(i => tr(COURT[i], ...NV.ordre.map(k => nf(NV.cibles_interne_pct[k][i], 1) + ' %'))),
          )
        : '') +
      '<h2>Trajets qui disparaissent</h2><p>Quand un plan gêne les voitures, une partie des trajets peut cesser. On ne sait pas combien. Comparez les trois hypothèses.</p><div class="pick">' +
      ['aucune', '', 'forte'].map(k => `<button data-e="${k}" aria-pressed="${(S.dem || '') === k}">${DEM[k][0]}</button>`).join('') +
      `</div><p>${DEM[S.dem || ''][1]}</p>` +
      (PTR
        ? '<h2>Part de transit au départ</h2><p>Hypothèses à explorer, pas des mesures. Un seul tirage. Voir « Solidité ».</p><div class="pick">' +
          [['', 'Réglage publié, ' + nf(PTR.base) + ' %'], ...Object.entries(PTR.jeux).map(([k, x]) => [k, nf(x.part) + ' %'])].map(([k, t]) => `<button data-p="${k}" aria-pressed="${(S.tr || '') === k}">${t}</button>`).join('') +
          `</div><p>${PTR.note}</p>`
        : '') +
      '<h2>Réglage avancé</h2><p>Quand la route devient plus lente, une partie des conducteurs renonce à la voiture. Ce réglage évite que ce report rende la route plus rapide qu\'aujourd\'hui.</p><div class="pick">' +
      [
        ['symetrique', 'Sur tous les trajets'],
        ['transit', 'Sur le transit seul'],
        ['off', 'Sans amortissement'],
      ]
        .map(([k, t]) => `<button data-w="${k}" aria-pressed="${S.wm === k}">${t}</button>`)
        .join('') +
'</div>';
const audPage = () =>
  [
        ['INTEGRITE', 'Le calcul est-il cohérent ?'],
        ['VALIDATION', 'Le modèle colle-t-il au terrain ?'],
      ]
        .map(([f, t]) => {
          const a = D.sim.audit.checks.filter(c => c.family === f);
          return (
            h2t(t, `${a.filter(c => c.ok).length} réussis sur ${a.length}`) +
            [...a.filter(c => !c.ok), ...a.filter(c => c.ok)]
              .map(c => `<details class="src"><summary>${c.ok ? 'Réussi' : 'Échoué'} : ${esc(c.label)}</summary><p>${esc(c.detail)}</p>${c.pourquoi ? `<p><b>Ce que cela veut dire.</b> ${esc(c.pourquoi)}</p>` : ''}</details>`)
              .join('')
          );
        })
        .join('');
/* contenu de chaque page */
const PAGES = {
  res: essPage,
  veg: vgPane,
  cout: coutPane,
  rue: ruePage,
  tps: tpsPage,
  voi: voiPage,
  cli: cliPage,
  bru: () => bruitPage(),
  eco: () => ecoPane(),
  com: () => (B ? comPane() : '<p>Calcul en cours.</p>'),
  jour: jPane,
  cmp: cmpPage,
  niv: nivPane,
  plan: planPane,
  ctl: ctlPage,
  sol: solPaneV93,
  cnt: cntPage,
  src: srcPage,
  aud: audPage,
  gui: guidePane,
  ori: () => oPane(),
  pha: () => phPane(),
  reg: regPage,
  ver: verPage,
};
/* ---------- pliage ----------
   La première section est ouverte, les autres montrent leur titre et leur réponse. Ce que la personne ouvre ou ferme est gardé tant que la page reste ouverte. */
const PLIS = {};
/* coupe une page à chaque h2 de premier niveau. La première entrée est ce qui vient avant, sans titre. */
function plier(k, h) {
  const t = document.createElement('template'),
    l = [{ h: '' }];
  t.innerHTML = h;
  for (const n of t.content.childNodes) {
    if (n.nodeName === 'H2') l.push({ cle: k + '|' + n.textContent.split(' :')[0], rep: n.dataset.r || '', t: (n.removeAttribute('data-r'), n.outerHTML), h: '' });
    else l.at(-1).h += n.nodeType === 1 ? n.outerHTML : esc(n.textContent);
  }
  return l;
}
function pane() {
  const T = TABS.filter(([k]) => k !== 'plan' || HI.length);
  if (!T.some(([k]) => k === tab)) tab = 'res';
  const [, nom, gr = 'res', desc = '', mode] = T.find(([k]) => k === tab);
  $('tabs').innerHTML = GRP.map(
    ([g, t]) =>
      `<h3>${t}</h3>` +
      T.filter(x => (x[2] || 'res') === g)
        .map(([k, n]) => `<button data-t="${k}"${k === tab ? ' aria-current="page"' : ''}>${n}</button>`)
        .join(''),
  ).join('');
  $('tabm').innerHTML = `<small>${GRP.find(([g]) => g === gr)[1]}</small><b>${nom}</b>`;
  const [av, ...l] = plier(tab, PAGES[tab]()),
    plie = mode !== 'ouvert' && l.length > 1;
  $('pane').innerHTML =
    `<div class="tp"><div><h1>${nom}</h1>${desc ? `<p>${desc}</p>` : ''}</div>${plie ? '<button id="b_tout"></button>' : ''}</div>` +
    av.h +
    l
      .map((x, i) =>
        plie
          ? `<details class="sec" data-s="${esc(x.cle)}"${PLIS[x.cle] ?? !i ? ' open' : ''}><summary>${x.t}${x.rep ? `<span class="rep">${x.rep}</span>` : ''}</summary><div>${x.h}</div></details>`
          : x.t + x.h,
      )
      .join('');
  toutTxt();
}
const secs = () => [...$('pane').querySelectorAll('.sec')];
const toutTxt = () => $('b_tout') && ($('b_tout').textContent = secs().every(x => x.open) ? 'Tout replier' : 'Tout déplier');
/* ouvre ou ferme toutes les sections de la page affichée */
function deplier(o = true) {
  secs().forEach(x => (x.open = PLIS[x.dataset.s] = o));
  toutTxt();
}
$('pane').addEventListener(
  'toggle',
  e => {
    if (!e.target.classList.contains('sec')) return;
    PLIS[e.target.dataset.s] = e.target.open;
    toutTxt();
  },
  true,
);
$('pane').onclick = e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (vgClic(b)) return;
  if (b.id === 'b_tout') return deplier(!secs().every(x => x.open));
  if (b.dataset.det === 'carb') {
    show('cli');
    $('h_carb')?.closest('details')?.setAttribute('open', '');
    $('h_carb')?.scrollIntoView({ block: 'start' });
    return;
  }
  if (b.dataset.det) b.dataset.t = b.dataset.det === 'clim' ? 'cli' : b.dataset.det;
  if (b.dataset.t) {
    show(b.dataset.t);
    $('pane').scrollTop = 0;
    return;
  }
  if (b.dataset.rue) {
    $('dlg').close();
    open_(+b.dataset.rue, true);
    return;
  }
  if (b.dataset.im) {
    inm = b.dataset.im;
    const y = $('pane').scrollTop;
    pane();
    $('pane').scrollTop = y;
    $('pane').querySelector(`[data-im=${inm}]`)?.focus({ preventScroll: true });
    return;
  }
  if (b.dataset.f) {
    sf = b.dataset.f;
    pane();
  }
  if (b.dataset.n) {
    S.niv = b.dataset.n;
    pane();
    run();
  }
  if (b.dataset.e != null) {
    S.dem = b.dataset.e || null;
    pane();
    run();
  }
  if (b.dataset.p != null) {
    S.tr = b.dataset.p || null;
    pane();
    run();
  }
  if (b.dataset.w) {
    S.wm = b.dataset.w;
    pane();
    run();
  }
};
