/* ---------- fiche imprimable d'une page (v82) ----------
   Elle est refaite à chaque impression, avec le scénario affiché. La carte est dessinée exprès (SVG), toujours sur la ville entière et en couleurs claires.
   Elle n'affiche ni l'adresse ni le trajet saisis par un habitant. Contrôle : tests/partage.js (une seule page A4 pour tous les plans). */
const IMP = { l: 460, h: 440, rues: 60, regles: 14, liste: 5 }; /* carte en points ; nombres de lignes au plus */
/* rues changées par le plan : une ligne par rue, avec le même numéro sur la carte */
function impPlan() {
  const m = new Map(),
    ajout = (nom, quoi, c, subst) => {
      const o = m.get(nom) || { nom, quoi, pts: [], subst: false };
      if (!o.quoi.includes(quoi)) o.quoi += ' et ' + quoi;
      o.pts.push(c);
      o.subst ||= !!subst;
      m.set(nom, o);
    },
    SU = new Set(D.subst || []);
  if (S.sc === 1 || S.sc === 6)
    brinsSU()
      .filter(e => e >= 0)
      .forEach(e => {
        const c = C[catB(e)]?.coords || [D.sim.nodes[E0[e][0]], D.sim.nodes[E0[e][1]]];
        ajout(nomB(e), (INV(e) ? 'sens inversé' : 'sens unique') + (S.prop.some(p => p.k && p.n === nomB(e)) ? (PH ? ', cette phase' : ' (choisi)') : ''), c, SU.has(nomB(e)));
      });
  if (S.sc >= 2) {
    duPlan(D.plan.filtres).forEach(x => ajout(x.rue, 'filtre', [x.c], x.subst));
    duPlan(D.plan.double_sens).forEach(x => ajout(x.rue, 'double sens', x.c));
  }
  return [...m.values()].sort((a, b) => a.nom.localeCompare(b.nom, 'fr')).map((x, i) => ({ ...x, n: i + 1 }));
}
function impCarte(plan) {
  const la = D.comm.map(p => p[0]),
    lo = D.comm.map(p => p[1]),
    k = Math.cos((48.914 * Math.PI) / 180),
    b = [Math.min(...lo), Math.max(...lo), Math.min(...la), Math.max(...la)],
    z = Math.min((IMP.l - 16) / ((b[1] - b[0]) * k), (IMP.h - 16) / (b[3] - b[2])),
    dx = (IMP.l - (b[1] - b[0]) * k * z) / 2,
    dy = (IMP.h - (b[3] - b[2]) * z) / 2,
    P = p => [+(dx + (p[1] - b[0]) * k * z).toFixed(1), +(dy + (b[3] - p[0]) * z).toFixed(1)],
    T = c => 'M' + c.map(p => P(p).join(' ')).join('L'),
    mil = c => (c.length > 2 ? c[c.length >> 1] : c.length === 2 ? [(c[0][0] + c[1][0]) / 2, (c[0][1] + c[1][1]) / 2] : c[0]),
    trait = (d, s) => `<path d="${d}" fill="none" stroke-linecap="round" stroke-linejoin="round" style="${s}"/>`,
    aire = (l, s) => `<path d="${l.map(x => T(x.c || x) + 'Z').join('')}" style="${s}"/>`,
    ville = C.filter(c => c._t);
  let h =
    aire([D.comm], 'fill:#fbfaf7;stroke:#77756e;stroke-dasharray:5 4') +
    aire(D.parks, 'fill:#e2ecd8') +
    aire(D.water, 'fill:#bfdcea') +
    trait(ville.filter(c => !c.struct).map(c => T(c.coords)).join(''), 'stroke:#d3d1ca;stroke-width:1') +
    trait(ville.filter(c => c.struct).map(c => T(c.coords)).join(''), 'stroke:#bdbbb3;stroke-width:2');
  if (changed()) {
    const sc = echD(B),
      mini = Math.max(sc < 35 ? 0.25 : 1, sc * 0.05);
    C.map((c, i) => [flow(i) - flow(i, 1), c])
      .filter(x => x[1]._t && Math.abs(x[0]) >= mini)
      .sort((p, q) => Math.abs(p[0]) - Math.abs(q[0]))
      .forEach(([d, c]) => {
        const n = Math.min(1, Math.abs(d) / sc);
        h += trait(T(c.coords), `stroke:var(${d < 0 ? '--less' : '--more'});stroke-width:${(1.2 + 5.5 * n ** 0.6).toFixed(1)};opacity:${(0.4 + 0.55 * n ** 0.5).toFixed(2)}`);
      });
  } else {
    const mx = echT(B);
    C.map((c, i) => [flow(i), c])
      .filter(x => x[1]._t && x[0] > 1)
      .sort((p, q) => p[0] - q[0])
      .forEach(([v, c]) => (h += trait(T(c.coords), `stroke:${v > mx / 4 ? '#131c46' : '#7d8db5'};stroke-width:${(0.8 + 5 * Math.sqrt(Math.min(1, v / mx))).toFixed(1)}`)));
  }
  ETS()
    .filter(x => x.action === 'ferme')
    .forEach(x => catE(x).forEach(i => (h += trait(T(C[i].coords), 'stroke:#c3161c;stroke-width:3.2;stroke-dasharray:1.5 4.5;stroke-linecap:butt'))));
  S.rules.forEach(r => segDe(r).forEach(i => (h += trait(T(C[i].coords), 'stroke:#a87f00;stroke-width:3;stroke-dasharray:5 3'))));
  const pris = [],
    libre = (x, y, l, t) => !pris.some(p => Math.abs(p[0] - x) < (p[2] + l) / 2 && Math.abs(p[1] - y) < (p[3] + t) / 2),
    rond = (c, t, f, enc = '#fff') => {
      const [x, y] = P(c);
      pris.push([x, y, 13, 13]);
      h += `<g><circle cx="${x}" cy="${y}" r="6.6" style="fill:${f};stroke:#fff;stroke-width:1"/><text x="${x}" y="${y + 2.9}" text-anchor="middle" style="font-size:8px;font-weight:700;fill:${enc}">${t}</text></g>`;
    };
  plan.forEach(x => {
    if (S.sc === 1) x.pts.forEach(c => (h += trait(T(c), 'stroke:#0b4da2;stroke-width:1.6')));
    /* un seul numéro par rue si ses tronçons se touchent, un par filtre sinon */
    let mis = 0;
    x.pts.forEach(c => {
      const q = P(mil(c));
      if (!mis || libre(q[0], q[1], 13, 13)) {
        if (S.sc !== 1 || !mis) rond(mil(c), x.n, '#0b4da2');
        mis++;
      }
    });
  });
  S.rules.slice(0, 26).forEach((r, i) => rond(mil(C[idx[r.key]].coords), String.fromCharCode(65 + i), '#ffcf00', '#14181f'));
  let n = 0;
  for (const q of LN) {
    if (n >= 9) break;
    const t = q.n.replace('Avenue', 'Av.').replace('Boulevard', 'Bd'),
      [x, y] = P(mil(q.c.coords)),
      w = t.length * 4.2 + 4;
    if (!q.s || x < w / 2 + 4 || x > IMP.l - w / 2 - 4 || !libre(x, y, w, 11)) continue;
    pris.push([x, y, w, 11]);
    h += `<text x="${x}" y="${y + 2.5}" text-anchor="middle" style="font-size:8px;font-weight:600;fill:#14181f;stroke:#fbfaf7;stroke-width:2.6;paint-order:stroke">${esc(t)}</text>`;
    n++;
  }
  return `<svg viewBox="0 0 ${IMP.l} ${IMP.h}" role="img" aria-label="Carte du scénario">${h}</svg>`;
}
function impLegende(plan) {
  const t = (c, w, x, d = '') => `<span><svg width="20" height="8"><path d="M1 4h18" style="stroke:${c};stroke-width:${w};${d}"/></svg>${x}</span>`;
  return (
    '<p class="ilg">' +
    (changed() ? t('var(--less)', 5, 'moins de voitures') + t('var(--more)', 5, 'plus de voitures') : t('#131c46', 5, 'beaucoup de voitures') + t('#7d8db5', 2, 'moins de voitures')) +
    (ETS().some(x => x.action === 'ferme') ? t('#c3161c', 3.5, DEF() ? 'fermé, hypothèse testée' : S.sit === 'date' ? 'fermé pour travaux' : 'fermé, chantier de la ligne 15', 'stroke-dasharray:2 4') : '') +
    (plan.length ? '<span><i class="rd">1</i>rue changée</span>' : '') +
    (S.rules.length ? '<span><i class="rd j">A</i>rue modifiée à la main</span>' : '') +
    '</p>'
  );
}
/* les effets affichés : ceux de l'heure choisie dans « La journée », sinon ceux de la première page */
function impEffets() {
  if (PH?.rep && PH.k) return phEtat(PH.k) || effets();
  if (!JO) return effets();
  const o = Object.fromEntries(['q', 'vcom', 'loc', 'int'].map(q => [q, jEffet(JO.h, q)]));
  return Object.values(o).every(Boolean) ? o : effets();
}
const impTitre = () => {
  const l = [S.sc === 6 ? [S.dose.bSu.length && plur(rueB(S.dose.bSu), 'sens unique', 'sens uniques'), S.dose.nf && plur(S.dose.nf, 'filtre', 'filtres'), S.dose.v && V20N[S.dose.v]].filter(Boolean).join(', ') : S.sc ? COURT[cs_()] : '', S.sc === 1 && !recal() ? VA().court : ''],
    t = S.sc === 1 && !recal() ? l[1] : l[0],
    a = [t, S.rep && 'projet avenue de la République' + (ecartsProjet().length ? ' (non respecté)' : ''), S.l15 && 'métro ligne 15', S.rules.length && plur(S.rules.length, 'rue modifiée', 'rues modifiées')].filter(Boolean);
  return a.length ? Maj(a.join(', ')) : 'Aucun aménagement';
};
/* CO2 et accidents (v81) : un gain n'est annoncé que selon la règle de climat.js (co2ok, accok). Les chiffres sont donnés avec et sans les trajets supposés changer de mode. */
function impClimat(c) {
  if (!c) return '';
  const se = (v, f) => (v < 0 ? '−' : '+') + f(v),
    x = c.complet,
    f = c.fixe,
    gain = [c.co2ok && 'le CO2', c.accok && 'les accidents'].filter(Boolean).join(' et '),
    hausse = [x.co2.s > 0 && 'le CO2', x.acc.s > 0 && 'les accidents'].filter(Boolean).join(' et ');
  return `<h2>CO2 et accidents</h2><p>${gain ? `<b>Baisse nette pour ${gain}.</b>` : hausse ? `<b>Hausse nette pour ${hausse}.</b>` : '<b>Pas de gain certain.</b>'} CO2\u00a0: ${se(x.co2.m, kgC)} ${quandC(c)} (±\u00a0${kgC(x.co2.sd)})${f ? `, mais ${se(f.co2.m, kgC)} si aucun trajet ne quitte la voiture`.replace(', mais', (x.co2.m < 0) === (f.co2.m < 0) ? ', et' : ', mais') : ''}. Accidents corporels\u00a0: ${se(x.acc.m, nbA)} par an sur ${nf(x.acc.avant)} (±\u00a0${nbA(x.acc.sd)}${f ? ` ; ${se(f.acc.m, nbA)} si aucun trajet ne quitte la voiture` : ''}).</p>`;
}
function impPage() {
  const v = D.versions[0],
    jour = new Date().toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }),
    tete = `<div class="it"><b>Circuler à Aubervilliers</b><span>Version ${esc(v.v)}, fiche du ${jour}. Outil réalisé par Léo Hardi-Bost.</span></div>`;
  if (!B || busy) return tete + '<h1>Le calcul est en cours</h1><p>Attendez la fin du calcul, puis relancez l\'impression.</p>';
  const on = changed(),
    x = on ? impEffets() : null,
    ty = on ? parType() : null,
    plan = impPlan(),
    axes = on ? `<h2>Les grands axes d'abord</h2><p>${PRINCIPE} ${phraseTypes(ty)}</p>` : '',
    r = on ? (PH?.rep && PH.k && phEtat(PH.k)) || rues() : { plus: [], moins: [], n: 1 },
    c = cas(),
    I = c && IN[per()][c],
    li = (a, max, f) => a.slice(0, max).map(f).join('') + (a.length > max ? `<li>et ${a.length - max} de plus</li>` : ''),
    ch = (e, t) => `<div class="ic"><b>${pct(e.m)}</b> <span>${mar(e.sd)}</span><div>${t}</div><small>${verdictEffet(e).replace('Pas net', 'Effet pas net')}${e.alerte ? `. ${ctlTxt(e)}` : ''}</small></div>`,
    f0 = (n, t) => `<div class="ic"><b>${n}</b><div>${t}</div></div>`,
    ligne = q => `<li><b>${evoR(q[1], q[2])}</b> ${esc(q[0])} : de ${nf(q[1])} à ${nf(q[2])}${q[3] ? ' (±\u00a0' + nf(q[3]) + ')' : ''}</li>`,
    al = [...$('al').querySelectorAll(':scope > div > span')].map(e => e.textContent.trim()),
    cl = on ? climat() : null,
    co = on ? [...contreparties(x), ...contreClimat(cl)].map(a => a[1].replace(' La liste est dans la page « Rues ».', '')) : [],
    med = (D.sim.audit.checks.find(k => k.id.startsWith('V03'))?.detail.match(/MdAPE = ([\d.]+)/) || [])[1],
    re = FG[0].l,
    caR = re.filter(p => p.nivc != null),
    nl = plan.length > 14 ? 4 : IMP.liste,
    /* place des deux explications : sous les contreparties, sous une longue liste de rues, ou réparties à droite si cette liste est très longue */
    long = plan.length + S.rules.length,
    pos = plan.length <= 14 ? 'milieu' : long <= 36 ? 'gauche' : 'droite',
    k = calc(B),
    s = D.sim.sensitivity?.by_sc?.[cid()];
  return (
    tete +
    `<h1>${esc(PH?.rep ? `${PH.k ? `Phase ${PH.k} sur ${PH.n}` : 'Avant la phase 1'} : ${impTitre().replace(/^./, x => x.toLowerCase())}` : impTitre())}</h1><p class="iq">${esc(PRD[S.prd][1])}. Ville de départ : ${esc(SITS[S.sit][1].replace(/^La ville/, 'la ville').replace(/^Traversée/, 'traversée').replace(/^Fermeture/, 'fermeture'))}.${on ? ` Comparée à : ${esc(RF().toLowerCase())}${S.sit === 'definitive' || S.sit === 'chantier' ? '' : ', sans aménagement'}.` : ''}</p>` +
    (PH?.rep ? `<table class="iph"><tr><th>Phase</th><th>À modifier</th><th>Transit de quartier</th></tr>${Array.from({ length: PH.n }, (_, i) => `<tr${i + 1 === PH.k ? ' class="ici"' : ''}><td>${i + 1}</td><td>${phDe(i + 1).map(e => esc(e.nom)).join(', ') || 'Aucun changement'}</td><td>${(x => (x ? (x.q.s ? pct(x.q.m) : 'pas net') : ''))(phEtat(i + 1))}</td></tr>`).join('')}</table>` : '') +
    `<div class="ih"><div>${impCarte(plan)}${impLegende(plan)}</div><div class="in">${
      on
        ? ch(x.q, 'de transit dans les rues de quartier') +
          ch(x.vcom, 'de voitures dans la ville') +
          `<div class="ic"><table class="ity"><caption>Voitures, selon le type de rue</caption>${TYPES.map(([t, n]) => `<tr><th>${n}</th><td><b>${pct(ty[t].m)}</b></td><td>${mar(ty[t].sd)}</td></tr>`).join('')}</table></div>` +
          ch(x.int, 'de durée pour un trajet en voiture dans la ville') +
          (I ? ch(effet(...I.bus, IN.n), 'de durée pour les bus') : '')
        : f0(nf(k.r.vkmTrQuartiers) + ' km', 'parcourus chaque heure par le transit dans les rues de quartier') +
          f0(nf(k.r.vehCommuneH), 'voitures par heure dans la ville, hors A86') +
          f0(nf(kmPetites(B, 1)) + ' km', 'parcourus chaque heure dans les petites rues')
    }<p>${on ? (x.q.n > 1 ? `Moyenne de ${x.q.n} tirages ± écart type.${ty.loc.n > 1 ? '' : ' Types de rue : un seul tirage.'}` : 'Un seul tirage. Marge habituelle des plans publiés.') : 'Un seul tirage.'}${on && S.sc ? ' ' + VELO : ''}</p></div></div>` +
    `<div class="ib">${
      plan.length || S.rules.length || S.rep || S.l15
        ? `<section class="ir"><h2>Rues modifiées</h2><ol class="${plan.length > 14 ? 'deux' : ''}">${plan
            .slice(0, IMP.rues)
            .map(q => `<li><i>${q.n}</i>${esc(q.nom)}\u00a0: ${q.quoi}${q.subst ? ' *' : ''}</li>`)
            .join('')}${S.rules
            .slice(0, IMP.regles)
            .map((q, i) => `<li><i class="j">${String.fromCharCode(65 + i)}</i>${esc(q.nom === '(sans nom)' ? 'Voie sans nom' : q.nom)} : ${ACT[q.action].toLowerCase()}${q.action === 'oneway' ? ' ' + DIR[q.direction] : ''}${q.scope === 'street' ? ', toute la rue' : ''}</li>`)
            .join('')}${S.rules.length > IMP.regles ? `<li>et ${S.rules.length - IMP.regles} de plus</li>` : ''}</ol>${plan.some(q => q.subst) ? '<p>* Déviation prévue par le Département pendant le chantier.</p>' : ''}${S.sc === 1 && VA().boucles.length && !recal() ? '<p>Carrefour André Karman / Écoles : obligation de tourner.</p>' : ''}${S.rep ? '<p>Avenue de la République : sens unique vers les Quatre-Chemins, couloir de bus et piste cyclable.</p>' : ''}${S.l15 ? '<p>Métro ligne 15 ouvert : hypothèse, horizon 2031.</p>' : ''}${pos === 'gauche' && on ? `<div class="iax"><div>${axes}</div><div>${impClimat(cl)}</div></div>` : ''}</section>`
        : ''
    }${
      on
        ? `<section><h2>Contreparties et points à vérifier</h2><ul>${[...co, ...al.map(esc)].map(t => `<li>${t}</li>`).join('') || '<li>Aucune dégradation nette dans le modèle.</li>'}</ul>${pos === 'milieu' ? axes + impClimat(cl) : pos === 'droite' ? axes : ''}</section><section><h2>Rues qui se chargent le plus</h2><ul>${li(r.plus, nl, ligne) || '<li>Aucune.</li>'}</ul><h2>Rues qui s'allègent le plus</h2><ul>${li(r.moins, nl, ligne) || '<li>Aucune.</li>'}</ul><p>Voitures par heure, deux sens additionnés. ${notePeu([...r.plus.slice(0, nl), ...r.moins.slice(0, nl)])}</p>${pos === 'droite' ? impClimat(cl) : ''}</section>`
        : ''
    }</div>` +
    `<div class="if"><b>À quel point s'y fier ?</b> Ce sont les estimations d'un modèle, pas des mesures. Le modèle reproduit bien ${nbNote(re, 0)} comptages réels sur ${re.length}${caR.length ? `, qui ont servi à le régler. Quand on cache une route au modèle, il en retrouve bien ${nbNote(caR, 0, 'nivc')} sur ${caR.length}` : ''}${med ? `. Dans les rues gardées à part, il se trompe d'environ ${nf(med)} % (écart médian)` : ''}. Le chiffre d'une rue est un ordre de grandeur. ${s && !S.rep && S.sit === 'aujourdhui' && S.prd === 'peak' && !S.rules.length && !recal() ? `Les trois objectifs sont atteints ensemble dans ${nf(s.glob_pct)} % des ${D.sim.sensitivity.n_configs} jeux d'hypothèses testés. ` : ''}Aucun comptage ne date d'après la fermeture de l'avenue de la République. La marge (±) montre l'écart entre tirages, pas toutes les erreurs.<br>Sources : Insee, enquête régionale sur les déplacements, comptages du Département et de l'État, étude Systra, Île-de-France Mobilités, ministère des Transports et ADEME (CO2), © contributeurs OpenStreetMap. Détail dans la page « Sources » du détail de l'outil.${enLigne() ? `<br>Ce scénario en ligne : <span class="iu">${esc(location.origin + location.pathname + '#' + lienCode())}</span>` : ''}</div>`
  );
}
/* la fiche doit tenir sur une page A4 : si elle est trop longue, on la réduit un peu */
function impFaire() {
  const e = $('imp');
  e.innerHTML = impPage();
  e.style.zoom = '';
  e.hidden = false;
  e.classList.add('mes');
  const mm = 96 / 25.4,
    h = e.offsetHeight;
  e.classList.remove('mes');
  if (h > 272 * mm) e.style.zoom = Math.max(0.6, (272 * mm) / h).toFixed(3);
}
addEventListener('beforeprint', impFaire);
addEventListener('afterprint', () => {
  $('imp').hidden = true;
  $('imp').innerHTML = '';
});
function imprimer() {
  impFaire();
  window.print();
}
