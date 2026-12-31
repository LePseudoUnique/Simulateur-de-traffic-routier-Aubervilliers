/* ---------- calques (v70) ----------
   Une seule couleur à la fois (COUL), des informations à cumuler par-dessus (SUR).
   Ajouter un calque : une ligne ici, son dessin dans draw(), sa légende dans legend(). */
const COUL = [
  ['delta', 'Évolution du trafic', 'Les rues qui gagnent ou perdent des voitures.'],
  ['trafic', 'Trafic', 'Voitures par heure.'],
  ['bou', 'Bouchons', 'Temps de passage, comparé à une rue vide.'],
  ['com', 'Rues commerçantes', 'Les commerces dont la rue devient plus calme ou plus chargée.'],
  ['vert', 'Rues à végétaliser', 'Où un sens unique laisse la place de planter des arbres.'],
  ['enjeu', 'Rues à enjeu', 'Où agir en premier : accidents, transit, écoles.'],
  ['hab', 'Voitures des habitants', 'Par quartier, recensement.'],
  ...(OR ? [['orig', 'Origine des voitures', "D'où viennent les voitures, à l'échelle de la région."]] : []),
  ['fond', 'Carte simple', 'Sans couleur, pour bien voir ce qui est ajouté par-dessus.'],
];
const SUR = [
  ['anim', 'Voitures animées'],
  ['amen', 'Aménagements'],
  ['acc', 'Accidents'],
  ['shop', 'Commerces'],
  ['portes', 'Entrées de ville'],
  ['fiab', 'Comptages'],
  ['mailles', 'Quartiers'],
];
/* combinaisons illisibles : couleur -> calque ('*' = tous) -> raison */
const NON = {
  orig: { '*': "La carte est à l'échelle de la région." },
  hab: {
    mailles: 'La carte montre déjà un autre découpage en quartiers.',
    anim: 'Cette carte montre où habitent les voitures, pas où elles roulent.',
  },
  com: { shop: 'Les commerces sont déjà sur la carte.' },
  enjeu: { acc: "La note d'enjeu compte déjà les accidents." },
};
const VUES = [
  ['Apaiser', 'delta', ['amen']],
  ['Sécurité', 'fond', ['acc', 'amen']],
  ['Commerces', 'com', ['amen']],
  ['Végétaliser', 'vert', []],
];
const bloc = k => {
    const n = NON[S.lens];
    return (n && (n[k] || n['*'])) || '';
  },
  on = k => !!S.sur[k] && !bloc(k);
const parDefaut = () => !S.rid && SUR.every(([k]) => k === 'anim' || !!S.sur[k] === (k === 'amen')) && S.lens === (changed() ? 'delta' : 'trafic');
function lens() {
  const g = $('lens').firstElementChild,
    x = g.scrollLeft,
    n = COUL.find(c => c[0] === S.lens)[1];
  g.innerHTML =
    `<button class="dd" data-c aria-haspopup="true" aria-expanded="${!$('pop').hidden}"><span>Couleur :</span> ${n}</button><button data-r aria-pressed="${!!S.rid}" ${changed() ? '' : 'aria-disabled="true" title="Choisissez d\'abord un aménagement."'}>Rideau avant / après</button><span class="sep">Ajouter :</span>` +
    SUR.map(([k, t]) => {
      const b = bloc(k);
      return `<button data-s="${k}" aria-pressed="${on(k)}" ${b ? `aria-disabled="true" title="${esc(b)}"` : ''}>${t}</button>`;
    }).join('') +
    (parDefaut() ? '' : '<button class="txt" data-z>Remettre à zéro</button>');
  g.scrollLeft = x;
}
function pop(o) {
  const p = $('pop');
  p.hidden = !o;
  if (o) {
    p.innerHTML =
      '<p>Vues prêtes</p><div class="pick">' +
      VUES.map(([t], i) => `<button data-v="${i}">${t}</button>`).join('') +
      '</div><p>Couleur de la carte, une seule à la fois</p>' +
      COUL.map(([k, t, d]) => opt(S.lens === k, t, k === 'delta' && !changed() ? "Choisissez d'abord un aménagement." : d, k)).join('');
    (p.querySelector('[aria-checked=true]') || p.querySelector('button')).focus({ preventScroll: true });
  }
  lens();
}
function couleur(k) {
  const old = S.lens;
  if (S.rid && !RLENS.includes(k)) {
    S.rid = false;
    animPoser(false);
  }
  S.lens = k;
  pop(false);
  if (k === 'orig') oHome();
  else if (old === 'orig' || k === 'hab') home();
  draw();
  if (['orig', 'hab'].includes(old) || ['orig', 'hab'].includes(k)) labels();
  if (S.sel != null) card();
}
$('lens').onclick = e => {
  const b = e.target.closest('button');
  if (!b) return;
  const d = b.dataset;
  if ('c' in d) {
    pop($('pop').hidden);
    return;
  }
  if ('r' in d) {
    rideau(!S.rid);
    $('lens').querySelector('[data-r]').focus({ preventScroll: true });
    return;
  }
  if ('z' in d) {
    S.rid = false;
    S.sur = { amen: true, anim: S.sur.anim };
    couleur(changed() ? 'delta' : 'trafic');
    $('lens').querySelector('[data-c]').focus();
    return;
  }
  if (bloc(d.s)) {
    toast(bloc(d.s), false);
    return;
  }
  S.sur[d.s] = !S.sur[d.s];
  if (d.s === 'anim') {
    vicAnim = false;
    animPoser(false);
    animDessin();
  }
  lens();
  draw();
  $('lens').querySelector(`[data-s=${d.s}]`).focus({ preventScroll: true });
};
$('pop').onclick = e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.dataset.v) {
    const [, c, s] = VUES[b.dataset.v];
    S.sur = { ...Object.fromEntries(s.map(k => [k, true])), anim: S.sur.anim };
    couleur(c === 'delta' && !changed() ? 'trafic' : c);
  } else couleur(b.dataset.k);
  $('lens').querySelector('[data-c]').focus({ preventScroll: true });
};
document.addEventListener('pointerdown', e => {
  if (!$('pop').hidden && !e.target.closest('#pop,[data-c]')) pop(false);
});
document.addEventListener('keydown', e => {
  if ($('pop').hidden) return;
  if (e.key === 'Escape') {
    pop(false);
    $('lens').querySelector('[data-c]').focus();
  }
  if (/Arrow(Up|Down)/.test(e.key)) {
    const f = [...$('pop').querySelectorAll('button')],
      i = f.indexOf(document.activeElement);
    e.preventDefault();
    f[(i + (e.key === 'ArrowDown' ? 1 : -1) + f.length) % f.length].focus();
  }
});

/* ---------- bouchons (v70) : temps de passage / temps sur rue vide, dans le sens le plus lent ---------- */
const BC = [
    [0, '--stbig', 2.2, 'Fluide', 'moins de 1,3 fois'],
    [1.3, '--b1', 4, 'Ralenti', 'de 1,3 à 2 fois'],
    [2, '--b2', 5.5, 'Chargé', 'de 2 à 3 fois'],
    [3, '--b3', 7, 'Saturé', '3 fois ou plus'],
  ],
  BUSM = new Set(D.bouchonsMesures || []);
const bt = (i, ref) => {
  const e = ref ? B.refS0 : B.ev;
  return e.segSens[i] < 0 || e.segVide[i] <= 0
    ? null
    : { t: e.segTemps[i], v: e.segVide[i], r: e.segTemps[i] / e.segVide[i], l: E0[e.segSens[i]][4] };
};
const bcl = r => {
    let k = 0;
    BC.forEach((b, i) => {
      if (r >= b[0]) k = i;
    });
    return k;
  },
  dur = t => (t < 60 ? Math.max(1, Math.round(t)) + ' s' : Math.floor(Math.round(t) / 60) + ' min ' + String(Math.round(t) % 60).padStart(2, '0'));
function drawBou(ref, g = dat) {
  const a = [];
  C.forEach((c, i) => {
    const x = bt(i, ref);
    if (x && flow(i, ref) >= 1) a.push([x.r, i]);
  });
  a.sort((p, q) => p[0] - q[0]).forEach(([r, i]) => {
    const b = BC[bcl(r)],
      m = BUSM.has(i);
    line(C[i].coords, { color: col(b[1]), weight: m ? b[2] : b[2] * 0.55, opacity: (m ? 0.95 : 0.6) * (C[i]._t ? 1 : 0.6) }, g);
  });
}
const bouTip = i => {
  const x = bt(i),
    z = bt(i, 1);
  if (!x || flow(i) < 1) return '<br>Pas de trafic simulé';
  return (
    `<br>${dur(x.t)} pour ${nf(x.l)} m, ${dur(x.v)} si la rue était vide<br>${BC[bcl(x.r)][3]} : ${nf(x.r, 1)} fois plus long` +
    (z && changed() && Math.abs(z.t - x.t) >= 1 ? `<br>${RF()} : ${dur(z.t)}` : '') +
    (BUSM.has(i) ? '<br>Réglé sur les horaires de bus' : '<br>Aucun bus ici : retard moyen supposé')
  );
};
const feuCard = i => {
  const e = B.ev.segSens[i];
  if (e < 0 || !E0[e][22]) return '';
  const g = E0[e],
    q = B.ev.usageEdges[e] * B.ev.scaleMult,
    w = Math.max(0, B.ev.segTemps[i] - g[4] / (g[5] / 3.6) - g[4] * g[21]),
    n = Math.round(w / NS.feu_cycle_s);
  return `<p style="margin:6px 0 0;font-size:15px">Au bout, le feu laisse passer environ <b>${nf(Math.round(g[22] / 10) * 10)} voitures par heure</b>, soit ${nf(Math.round(g[23] * NS.feu_cycle_s))} s de vert toutes les ${nf(NS.feu_cycle_s)} s. ${nf(Math.round(q / 10) * 10)} s'y présentent.${n >= 2 ? ` On attend environ ${n} feux.` : ''}</p>`;
};
const bouCard = i => {
  const x = bt(i),
    z = bt(i, 1);
  return !x || flow(i) < 1
    ? ''
    : `<h3>Bouchons</h3><p style="margin:0;font-size:15px"><b>${dur(x.t)}</b> pour parcourir ces ${nf(x.l)} m, contre ${dur(x.v)} si la rue était vide.${z && changed() && Math.abs(z.t - x.t) >= 1 ? ` ${RF()} : ${dur(z.t)}.` : ''}</p><p class="meta" style="margin:4px 0 0">Sens le plus lent. ${BUSM.has(i) ? 'Estimation réglée sur les horaires de bus.' : 'Simple estimation : aucun bus ne passe ici, le retard est une moyenne.'}</p>${feuCard(i)}`;
};
const bouLeg = () =>
  `<h2>Bouchons ${S.prd === 'offpeak' ? 'en journée' : S.prd === 'peak' ? "à l'heure de pointe" : PRD[S.prd][0]}</h2>${BC.map(b => `<div class="k">${sw(b[1], b[2])} ${b[3]} <span class="tag">${b[4]}</span></div>`).join('')}<div class="k"><svg width="34" height="12"><path d="M2 6h30" stroke="var(--b2)" stroke-width="3" opacity=".6"/></svg> Trait fin et pâle : moins fiable</div><p>Temps de passage comparé à une rue vide, dans le sens le plus lent. Estimation réglée sur les horaires de bus, pas mesurée en direct. Sans bus dans la rue, le retard est une moyenne.</p>`;
