/* ---------- une fiche par école ----------
   Données : calcul/ecoles.csv (Annuaire de l'éducation). Une ligne par établissement, modifiable à la main ; la colonne rue_entree remplace la rue de l'adresse quand l'entrée des élèves est ailleurs.
   Le trafic vient de etatRue (moi.js), avec les mêmes règles que « Ma rue » : rien n'est recalculé ici. */
const EC = {
  autour: 150 /* mètres autour de l'école (choix) */,
  premieres: 3 /* rues à apaiser montrées d'abord (choix) */,
  sel: null,
  retour: null,
  tout: false,
};
const ecMin = s => s[0].toLowerCase() + s.slice(1),
  ecRue = a => a.replace(/^[\d\s-]*(bis |ter )?/i, ''),
  ecOuv = i => RT.roul[i] && !MW.has(i);
/* distance d'un point à une rue, en mètres */
function ecDist(p, i) {
  let b = 1e9;
  const c = C[i].coords,
    x = q => [(q[0] - p[0]) * 111195, (q[1] - p[1]) * 73100];
  for (let j = 1; j < c.length; j++) {
    const u = x(c[j - 1]),
      v = x(c[j]),
      dx = v[0] - u[0],
      dy = v[1] - u[1],
      L2 = dx * dx + dy * dy,
      t = L2 ? Math.max(0, Math.min(1, -(u[0] * dx + u[1] * dy) / L2)) : 0;
    b = Math.min(b, Math.hypot(u[0] + t * dx, u[1] + t * dy));
  }
  return b;
}
/* une adresse = un repère sur la carte, même si plusieurs écoles la partagent */
const ESITES = [];
D.ecoles.liste.forEach((e, k) => {
  const r = TRAJET.accroche(RT, e.la, e.lo, e.entree || ecRue(e.adr));
  let s = ESITES.find(s => s.r.i === r.i && TRAJET.dist(s.p, [e.la, e.lo]) < 30);
  if (!s) ESITES.push((s = { p: [e.la, e.lo], r, e: [], rues: {} }));
  s.e.push(k);
  e.s = s;
});
/* rues à moins de EC.autour mètres : un tronçon par rue, le plus proche de l'école */
ESITES.forEach(s =>
  C.forEach((c, i) => {
    if (!ecOuv(i) || c.nom === '(sans nom)' || TRAJET.dist(s.p, [c.lat, c.lon]) > 1200) return;
    const d = ecDist(s.p, i);
    if (d > EC.autour) return;
    const o = s.rues[c.nom];
    if (!o) s.rues[c.nom] = { n: c.nom, i, d, l: [i] };
    else {
      o.l.push(i);
      if (d < o.d) Object.assign(o, { i, d });
    }
  }),
);
const EST = {
  calme: ['--less', 'Moins de trafic', '▼'],
  charge: ['--more', 'Plus de trafic', '▲'],
  stable: ['--mute', 'Peu de changement', ''],
  flou: ['--mute', 'Effet incertain', '?'],
};
const ecolePic = (st, s = 26) => {
  const f = st === 'calme' || st === 'charge';
  return `<svg width="${s}" height="${s}" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="12" fill="var(${f ? EST[st][0] : '--paper'})" stroke="var(${f ? '--paper' : '--ink'})" stroke-width="${f ? 2 : 1.6}"/><path d="M13 6.2l8 3.7-8 3.7-8-3.7z M8.4 12.9v3.6c2.6 2 6.6 2 9.2 0v-3.6L13 15z" fill="var(${f ? '--paper' : '--ink'})"/>${f ? `<path d="${st === 'calme' ? 'M10.4 19h5.2L13 22.4z' : 'M10.4 22.2h5.2L13 18.8z'}" fill="var(--paper)"/>` : ''}</svg>`;
};
const ecSt = i => (B && changed() ? etatRue(i).st : 'stable');
function ecolesDessin() {
  if (!on('ecole') || S.lens === 'orig' || S.lens === 'hab') return;
  const s0 = EC.sel != null && D.ecoles.liste[EC.sel].s;
  if (s0) {
    L.circle(s0.p, { renderer: rData, interactive: false, radius: EC.autour, color: col('--ink'), weight: 2, dashArray: '5 6', fill: false }).addTo(dat);
    L.polyline(C[s0.r.i].coords, { renderer: rData, interactive: false, color: col('--ink'), weight: 15, opacity: 0.25 }).addTo(dat);
  }
  ESITES.forEach(s => {
    const st = ecSt(s.r.i);
    mark(s.p, ecolePic(st, s === s0 ? 36 : 26), s === s0 ? 36 : 26, s.e.map(k => `<b>${esc(D.ecoles.liste[k].nom)}</b>`).join('<br>') + (B && changed() ? `<br>${EST[st][1]} devant` : ''), () => ecoleOuvrir(s.e.includes(EC.sel) ? EC.sel : s.e[0])).setZIndexOffset(s === s0 ? 900 : 500);
  });
}
/* légende du calque, avec la liste pour choisir une école */
function ecolesLeg() {
  const n = { calme: 0, charge: 0 };
  if (B && changed()) ESITES.forEach(s => n[ecSt(s.r.i)]++);
  const g = {};
  D.ecoles.liste.forEach((e, k) => (g[e.niv === 'Collège' || e.niv === 'Lycée' ? 'Collèges et lycées' : 'Écoles'] ||= []).push([e.nom, k]));
  return (
    `<label class="ecs">Choisir une école<select id="ecsel"><option value="">${D.ecoles.liste.length} établissements</option>${Object.entries(g)
      .sort((a, b) => b[1].length - a[1].length)
      .map(([t, l]) => `<optgroup label="${t}">${l.map(([x, k]) => `<option value="${k}" ${k === EC.sel ? 'selected' : ''}>${esc(x)}</option>`).join('')}</optgroup>`)
      .join('')}</select></label>` +
    (B && changed()
      ? `<div class="k">${ecolePic('calme', 22)} Moins de trafic devant <b>${n.calme}</b></div><div class="k">${ecolePic('charge', 22)} Plus de trafic devant <b>${n.charge}</b></div><div class="k">${ecolePic('', 22)} Peu de changement ou effet incertain <b>${ESITES.length - n.calme - n.charge}</b></div>`
      : '') +
    `<p style="display:block">Un repère par adresse, selon la rue devant l'entrée. Le résumé compte autrement : il ajoute les crèches et regarde les rues autour.</p>`
  );
}
/* ce que les changements en cours font à une rue */
const ecPlan = n => {
  const p = S.prop.find(p => p.n === n),
    r = S.rules.find(r => r.nom === n);
  return r ? ACT[r.action] : p ? 'Sens unique ' + sensP(p) : '';
};
function ecoleHtml() {
  const e = D.ecoles.liste[EC.sel],
    s = e.s,
    i = s.r.i,
    c = C[i],
    x = etatRue(i),
    ch = changed(),
    nomR = c.nom.split(' / ')[0],
    mx = Math.max(x.a, x.b, 1),
    av = Maj(avant()),
    mem = s.e.filter(k => k !== EC.sel),
    barre = (t, v) => `<div><span>${t}</span><i style="width:${Math.max(1, (100 * v) / mx)}%"></i><span>${vph(v).replace('moins de', '<')}</span></div>`;
  const R = Object.values(s.rues),
    n = { calme: 0, charge: 0, flou: 0, stable: 0 };
  R.forEach(r => (r.st = ch ? etatRue(r.i).st : 'stable') && n[r.st]++);
  const V = D.acc.filter(a => TRAJET.dist(s.p, a) <= EC.autour),
    pi = V.filter(a => a[3] === 0).length,
    gr = V.filter(a => a[4] < 2).length;
  /* à apaiser : rues locales, classées par la note d'enjeu déjà utilisée par la carte « Rues à enjeu » */
  const A_ = R.filter(r => !C[r.i].struct)
      .map(r => {
        const j = r.l.reduce((a, b) => (C[b].enjeu > C[a].enjeu ? b : a)),
          f = r.l.reduce((a, k) => a + B.refS0.segFlow[k], 0),
          t = r.l.reduce((a, k) => a + B.refS0.segTrFlow[k], 0);
        return { ...r, j, en: C[j].enjeu, v: C[r.i].spd0, acc: V.filter(a => r.l.some(k => ecDist(a, k) < 20)).length, tr: f * B.ev.scaleMult >= 10 ? t / f : 0, pl: ecPlan(r.n) };
      })
      .sort((a, b) => b.en - a.en),
    gx = [...new Set(R.filter(r => C[r.i].struct).map(r => r.n.split(' / ')[0]))];
  const why = r =>
    [r.acc && plur(r.acc, 'victime', 'victimes'), r.tr >= 0.3 && 'beaucoup de voitures ne font que traverser', r.v > 30 && r.v + ' km/h'].filter(Boolean).join(', ');
  const li = r =>
    `<li><button class="go" data-go="${r.i}"><span><b>${esc(r.n.split(' / ')[0])}</b>${why(r) ? `<small>${Maj(why(r))}</small>` : ''}</span><span class="ecv" style="color:var(${EST[r.st][0]})">${ch ? (r.pl ? `<em>Modifiée</em>` : '') + `${EST[r.st][2]} ${{ calme: 'moins', charge: 'plus', stable: 'peu changé', flou: 'incertain' }[r.st]}` : ''}</span></button></li>`;
  const cpt = CG.some(g => g[0].f === 'ok' && g[0].rue.split(' / ').some(q => c.nom.split(' / ').includes(q)));
  return `<button class="x" aria-label="Fermer">×</button><h2>${esc(e.nom)}</h2><p class="meta">${esc(e.adr)}${e.sect === 'Privé' ? ', établissement privé' : ''}</p>
 ${mem.length ? `<p class="ecm">Au même endroit : ${mem.map(k => `<button class="lk" data-ec="${k}">${esc(D.ecoles.liste[k].nom)}</button>`).join(', ')}</p>` : ''}
 <h3>Devant ${{ Collège: 'le collège', Lycée: 'le lycée' }[e.niv] || "l'école"}, ${quand()}</h3>
 ${
   ch
     ? `<div class="now ecn"><b style="color:var(${EST[x.st][0]})">${EST[x.st][2]} ${EST[x.st][1]}</b></div><p class="meta" style="margin:2px 0 0">${esc(nomR)}, voitures par heure, environ</p><div class="bars">${barre(av, x.b)}${barre('Après', x.a)}</div>`
     : `<div class="now"><b>${vph(x.a)}</b><span>voitures par heure environ, ${esc(nomR)}</span></div>`
 }
 ${s.r.sa ? '' : `<p class="nota">Cette adresse n'est pas dans une rue du modèle. Nous montrons la rue la plus proche, à ${nf(s.r.d)} m.</p>`}
 <div class="rel">${relI(cpt ? 'ok' : 'ko', 20)}<span>${c.struct ? (cpt ? '<b>Rue comptée.</b> Le chiffre reste une estimation du modèle.' : '<b>Aucun comptage réel ici.</b> Le chiffre est un ordre de grandeur.') : `<b>Nombre à ne pas citer.</b> ${cpt ? '' : 'Aucun comptage dans cette rue, et l'}${cpt ? 'L' : ''}e modèle compte trop peu de voitures dans les petites rues. ${ch ? 'Regardez plutôt si le trafic monte ou baisse.' : ''}`}</span></div>
 <h3>À moins de ${EC.autour} m</h3><ul class="ecl">${ch ? `<li>${n.calme + n.charge ? [n.calme && `<b>${plur(n.calme, 'rue', 'rues')}</b> avec moins de trafic`, n.charge && (n.calme ? `<b>${n.charge}</b> avec plus` : `<b>${plur(n.charge, 'rue', 'rues')}</b> avec plus de trafic`)].filter(Boolean).join(', ') + `, sur ${R.length}` : `Aucun changement net dans les ${R.length} rues`}</li>` : ''}<li>${V.length ? `<b>${plur(V.length, 'victime', 'victimes')}</b> d'accidents de ${YR[0]} à ${YR[1]}${pi ? `, dont ${plur(pi, 'piéton', 'piétons')}` : ''}. ${gr ? `<b>${gr}</b> ${gr > 1 ? 'ont été tuées ou hospitalisées' : 'a été tuée ou hospitalisée'}.` : 'Aucune tuée ni hospitalisée.'}` : `Aucune victime d'accident de ${YR[0]} à ${YR[1]}`}</li>${gx.length ? `<li>Grand axe proche : ${esc(gx.slice(0, 2).join(', '))}</li>` : ''}</ul>
 ${A_.length ? `<h3>Rues à apaiser en premier</h3><p class="meta" style="margin:0 0 4px">Touchez une rue pour y tester un changement.</p><ol class="eca">${A_.slice(0, EC.tout ? 99 : EC.premieres).map(li).join('')}</ol>${A_.length > EC.premieres ? `<button class="txt" data-ectout>${EC.tout ? 'Montrer moins' : `Voir les ${A_.length} rues`}</button>` : ''}` : ''}
 <details class="stu" ${EC.det ? 'open' : ''}><summary>D'où viennent ces informations ?</summary><p style="font-size:14.5px;margin:6px 0">École et adresse : ${lienS(D.ecoles.source, "Annuaire de l'éducation")}, ministère de l'Éducation nationale, ${jm(D.ecoles.date)}. L'entrée des élèves peut donner sur une autre rue${e.sur ? '' : ', et la position de cette école est approximative'}.</p><p style="font-size:14.5px;margin:6px 0">Trafic : estimation du modèle${x.n > 1 ? `, moyenne de ${x.n} calculs` : ', sur un seul calcul'}. Ordre des rues : accidents, voitures qui ne font que traverser, écoles et parcs proches.</p><p style="font-size:14.5px;margin:6px 0">Idées d'aménagement : ${lienS('https://www.education.gouv.fr/sites/default/files/document/fiche-pratique-amenager-les-abords-en-favorisant-les-deplacements-actifs-524457.pdf', 'fiche du ministère sur les abords des écoles')}.</p></details>`;
}
function ecoleCarte() {
  if (EC.sel == null || !B) return;
  const h = $('card'),
    y = h.scrollTop;
  EC.det = h.querySelector('details.stu')?.open;
  h.innerHTML = ecoleHtml();
  fiche(true);
  h.scrollTop = y;
}
function ecoleOuvrir(k) {
  shut();
  if (innerWidth <= 640 && TR.ouvert) moiOuvrir(false);
  S.sel = null;
  EC.retour = null;
  EC.tout = EC.det = false;
  EC.sel = k;
  S.sur.ecole = true;
  $('card').scrollTop = 0;
  ecoleCarte();
  map.setView(D.ecoles.liste[k].s.p, Math.max(map.getZoom(), 16.5), { animate: false });
  /* téléphone : l'école reste visible entre les boutons de la carte et la fiche */
  if (tel()) {
    const m = $('map').getBoundingClientRect(),
      bas = Math.min(m.bottom, $('card').getBoundingClientRect().top) - m.top,
      haut = $('lb').getBoundingClientRect().bottom - m.top;
    /* pas assez de place dessous : à droite des boutons */
    if (bas - haut > 44) map.panBy([0, m.height / 2 - (bas + haut) / 2], { animate: false });
    else map.panBy([m.width / 2 - ($('lb').getBoundingClientRect().right + m.right) / 2 + m.left, m.height / 2 - bas / 2], { animate: false });
  }
  lens();
  draw();
}
/* passe avant le clic de la fiche d'une rue : les deux fiches occupent la même place */
$('card').addEventListener(
  'click',
  e => {
    const t = e.target.closest('button');
    if (!t) return;
    const d = t.dataset;
    if ('ecret' in d) {
      e.stopPropagation();
      return ecoleOuvrir(EC.retour);
    }
    if (EC.sel == null) return;
    e.stopPropagation();
    if (t.className === 'x') return closeCard();
    if (d.ec) return ecoleOuvrir(+d.ec);
    if ('ectout' in d) {
      EC.tout = !EC.tout;
      return ecoleCarte();
    }
    if (d.go) {
      const k = EC.sel;
      open_(+d.go);
      EC.retour = k;
      card();
      draw();
    }
  },
  true,
);
$('leg').addEventListener('change', e => e.target.id === 'ecsel' && e.target.value !== '' && ecoleOuvrir(+e.target.value));
/* lien du résumé : allume le calque, et la liste pour choisir */
function ecolesVoir() {
  S.sur.ecole = true;
  OUV.clear();
  OUV.add('ecole');
  panneau(true);
  draw();
  $('ecsel')?.focus();
}
/* ---------- page « Écoles » de « Voir les détails » ---------- */
const ecVic = s => (s.v ||= D.acc.filter(a => TRAJET.dist(s.p, a) <= EC.autour));
const ecNoms = s => s.e.map(k => `<button class="lk" data-ecf="${k}">${esc(D.ecoles.liste[k].nom)}</button>`).join('<br>');
function ecoPane() {
  if (!B) return '<p>Calcul en cours.</p>';
  const on = changed(),
    N = ESITES.length,
    T = ESITES.map(s => ({ s, x: etatRue(s.r.i), v: ecVic(s) })),
    n = { charge: 0, calme: 0, flou: 0, stable: 0 },
    O = Object.keys(n),
    part = (k, t) => nf((100 * k) / t, (100 * k) / t > 0 && (100 * k) / t < 10 ? 1 : 0) + ' %',
    nbN = l => D.ecoles.liste.filter(e => l.includes(e.niv)).length,
    nE = D.ecoles.liste.length;
  T.forEach(t => n[(t.st = on ? t.x.st : 'stable')]++);
  const tot = on ? N : nE,
    cases = on
      ? [
          ['calme', 'Moins de trafic devant', n.calme],
          ['charge', 'Plus de trafic devant', n.charge],
          ['flou', 'Effet incertain', n.flou],
          ['stable', 'Peu de changement', n.stable],
        ]
      : [
          ['f0', 'Écoles', nE - nbN(['Collège', 'Lycée'])],
          ['f1', 'Collèges', nbN(['Collège'])],
          ['f2', 'Lycées', nbN(['Lycée'])],
        ],
    lieu = s => `${ecNoms(s)}<br><small class="tag">${esc(C[s.r.i].nom.split(' / ')[0])}${s.r.sa ? '' : ', rue la plus proche'}</small>`,
    L_ = [...T].sort((a, b) => O.indexOf(a.st) - O.indexOf(b.st) || b.v.length - a.v.length),
    A_ = [...T].filter(t => t.v.length).sort((a, b) => b.v.length - a.v.length).slice(0, 5),
    pie = t => t.v.filter(a => a[3] === 0).length,
    gra = t => t.v.filter(a => a[4] < 2).length,
    flou = D.ecoles.liste.filter(e => !e.sur).length;
  return (
    `<div class="ctete eco"><p class="ctot"><b>${tot}</b> ${on ? `adresses, pour ${nE} écoles, collèges et lycées` : 'écoles, collèges et lycées'}</p>` +
    `<div class="cbarre" aria-hidden="true">${cases.map(([k, , q]) => (q ? `<i class="c-${k}" style="flex-grow:${q}"></i>` : '')).join('')}</div>` +
    `<ul class="ccases">${cases.map(([k, t, q]) => `<li class="c-${k}"><b>${q}</b><span>${t}</span><small>${part(q, tot)}</small></li>`).join('')}</ul>` +
    `<p class="csrc">${on ? `On regarde la rue de l'adresse, ${quand()}. ` : 'Choisissez un aménagement pour comparer avant et après. '}Touchez un nom pour ouvrir la fiche de l'école sur la carte.</p></div>` +
    h2t('École par école', on ? `${plur(n.calme, 'adresse', 'adresses')} avec moins de trafic devant, ${n.charge} avec plus, sur ${N}` : `${nE} établissements, à ${N} adresses`) +
    `<p>Voitures par heure devant l'adresse. Ces nombres sont des ordres de grandeur : le modèle en compte trop peu dans les petites rues.</p>` +
    (on
      ? tb(th('École et rue', 'Effet', RF(), 'Après'), L_.map(t => tr(lieu(t.s), `<b style="color:var(${EST[t.st][0]})">${EST[t.st][2]} ${EST[t.st][1]}</b>`, vph(t.x.b), vph(t.x.a))))
      : tb(th('École et rue', 'Voitures par heure'), [...T].sort((a, b) => b.x.a - a.x.a).map(t => tr(lieu(t.s), vph(t.x.a))))) +
    (A_.length
      ? h2t("Où il y a eu le plus d'accidents", `${esc(D.ecoles.liste[A_[0].s.e[0]].nom)} : ${plur(A_[0].v.length, 'victime', 'victimes')} à moins de ${EC.autour} m`) +
        `<p>Victimes d'accidents à moins de ${EC.autour} m, de ${YR[0]} à ${YR[1]}. Ce sont toutes les victimes, pas seulement des élèves. Une même victime peut compter pour deux écoles voisines.</p>` +
        tb(th('École et rue', 'Victimes', 'Dont piétons', 'Tuées ou hospitalisées'), A_.map(t => tr(lieu(t.s), t.v.length, pie(t), gra(t))))
      : '') +
    h2t("Jusqu'où s'y fier", 'La hausse ou la baisse, plutôt que le nombre de voitures') +
    `<ul><li><b>Le trafic est estimé.</b> Presque aucune de ces rues n'a été comptée.</li><li><b>L'entrée des élèves</b> peut donner sur une autre rue que l'adresse.</li><li><b>La position est à vérifier</b> pour ${flou} établissements sur ${nE}.</li><li><b>Les crèches n'y sont pas.</b> Le résumé (« écoles et crèches ») compte autrement : il les ajoute et regarde toutes les rues proches.</li></ul>` +
    h2t("D'où vient la liste", 'Ministère de l\'Éducation nationale') +
    `<p>${lienS(D.ecoles.source, "Annuaire de l'éducation")}, mis à jour le ${jm(D.ecoles.date)}, Licence Ouverte 2.0. Accidents : ceux de la page « CO2 et accidents ». Distance de ${EC.autour} m : un choix de l'outil. La liste et la rue de l'entrée se modifient dans calcul/ecoles.csv.</p>`
  );
}
$('pane').addEventListener('click', e => {
  const b = e.target.closest('[data-ecf]');
  if (!b) return;
  $('dlg').close();
  ecoleOuvrir(+b.dataset.ecf);
});
