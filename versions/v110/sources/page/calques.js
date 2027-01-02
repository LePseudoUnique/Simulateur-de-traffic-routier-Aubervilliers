/* ---------- calques (v70) ----------
   Une seule couleur à la fois (COUL), des informations à cumuler par-dessus (SUR).
   Ajouter un calque : une ligne ici, son dessin dans draw(), sa légende dans legend(). */
const COUL = [
  ['delta', 'Évolution du trafic', 'Les rues qui gagnent ou perdent des voitures.'],
  ['trafic', 'Trafic', 'Voitures par heure.'],
  ['bou', 'Bouchons', 'Temps de passage, comparé à une rue vide.'],
  ['bruit', 'Bruit du trafic', 'Estimation du bruit devant les façades, sur 24 heures.'],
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
  ['ecole', 'Écoles'],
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
/* ---------- panneau « Sur la carte » (v96) ----------
   Tout ce qui se choisit pour la carte est au même endroit : la couleur et sa légende, puis chaque ajout avec sa légende et ses réglages juste sous sa case.
   legende.js écrit les légendes : lc pour la couleur, AJ[clé] pour chaque ajout. Un ajout de plus = une ligne dans SUR et, s'il a une légende, AJ.clé dans legend(). */
const PETIT = matchMedia('(max-width: 640px), (max-height: 500px)'),
  OUV = new Set(['amen']); /* ajouts dont la légende est dépliée */
const panneau = o => {
  const v = !PETIT.matches && S.lens !== 'orig' && vueVille();
  document.body.classList.toggle('carte', o);
  if (!o) $('pop').hidden = true;
  lens();
  if (v) home(); /* la ville entière se recentre ; une rue regardée de près ne bouge pas */
};
PETIT.onchange = () => panneau(!PETIT.matches);
document.body.classList.toggle('carte', !PETIT.matches);
/* garde le bouton actif et le défilement quand le panneau est réécrit */
function tenir(f) {
  const g = $('leg'),
    y = g.scrollTop,
    a = document.activeElement,
    q = g.contains(a) && (a.id ? '#' + a.id : [...a.attributes].filter(x => /^data-|^name$|^value$/.test(x.name)).map(x => `[${x.name}="${CSS.escape(x.value)}"]`).join(''));
  f();
  g.scrollTop = y;
  if (q && document.activeElement !== a) g.querySelector(q)?.focus({ preventScroll: true });
}
function lens() {
  const n = COUL.find(c => c[0] === S.lens)[1],
    o = document.body.classList.contains('carte'),
    nb = SUR.filter(([k]) => on(k)).length;
  $('lb').innerHTML =
    `<button data-p aria-expanded="${o}" aria-controls="leg" aria-label="Sur la carte : ${n}. Couleur, ajouts et légende"><span>${innerWidth > 640 ? '<i>Sur la carte :</i> ' : ''}${n}</span>${nb ? `<small>+ ${nb}</small>` : ''}</button>` +
    `<button data-r aria-pressed="${!!S.rid}" ${changed() ? 'title="Rideau avant / après"' : 'aria-disabled="true" title="Choisissez d\'abord un aménagement."'}>${innerWidth > 640 ? 'Rideau avant / après' : 'Rideau'}</button>`;
  tenir(() => {
    $('lh').innerHTML =
      '<div class="lt"><b>Sur la carte</b><button data-f aria-label="Masquer le panneau">Masquer</button></div>' +
      `<button class="dd" data-c aria-expanded="${!$('pop').hidden}" aria-controls="pop"><small>Couleur des rues</small><b>${n}</b></button>`;
  });
  legend();
}
/* la liste des ajouts, chacun avec sa légende dessous */
function ajouts(AJ) {
  $('la').innerHTML =
    '<h3>Ajouter</h3>' +
    SUR.map(([k, t]) => {
      const b = bloc(k),
        x = on(k) && AJ[k],
        o = x && OUV.has(k);
      return (
        `<div class="aj"><div class="lr"><button data-s="${k}" aria-pressed="${on(k)}" ${b ? 'aria-disabled="true"' : ''}>${t}</button>` +
        (x ? `<button data-o="${k}" aria-expanded="${!!o}" aria-label="Légende et réglages : ${t}"></button>` : '') +
        `</div>${b ? `<small>${esc(b)}</small>` : ''}${o ? `<div class="ov">${x.replace(`<h2>${t}</h2>`, '')}</div>` : ''}</div>`
      );
    }).join('') +
    (parDefaut() ? '' : '<button class="txt" data-raz>Remettre à zéro</button>');
}
function pop(o) {
  const p = $('pop');
  p.hidden = !o;
  if (o) {
    p.innerHTML =
      '<p>Vues prêtes</p><div class="pick">' +
      VUES.map(([t], i) => `<button data-v="${i}">${t}</button>`).join('') +
      '</div><p>Une seule couleur à la fois</p>' +
      COUL.map(([k, t, d]) => opt(S.lens === k, t, k === 'delta' && !changed() ? "Choisissez d'abord un aménagement." : d, k)).join('');
    $('leg').scrollTop = 0;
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
$('lb').onclick = e => {
  const b = e.target.closest('button');
  if (!b) return;
  if ('p' in b.dataset) {
    panneau(!document.body.classList.contains('carte'));
    $('leg').querySelector('[data-c]').focus({ preventScroll: true });
  } else {
    rideau(!S.rid);
    $('lb').querySelector('[data-r]').focus({ preventScroll: true });
  }
};
$('leg').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b || $('pop').contains(b)) return;
  const d = b.dataset;
  if ('c' in d) return pop($('pop').hidden);
  if ('f' in d) {
    panneau(false);
    $('lb').querySelector('[data-p]').focus();
    return;
  }
  if ('raz' in d) {
    S.rid = false;
    S.sur = { amen: true, anim: S.sur.anim };
    couleur(changed() ? 'delta' : 'trafic');
    $('leg').querySelector('[data-c]').focus({ preventScroll: true });
    return;
  }
  if (d.o) {
    OUV.has(d.o) ? OUV.delete(d.o) : OUV.add(d.o);
    legend();
    return montrer(d.o);
  }
  if (!d.s) return;
  if (bloc(d.s)) {
    toast(bloc(d.s), false);
    return;
  }
  S.sur[d.s] = !S.sur[d.s];
  /* l'ajout coché s'ouvre, les autres se replient : sa légende reste à l'écran */
  OUV.clear();
  if (S.sur[d.s]) OUV.add(d.s);
  if (d.s === 'anim') {
    vicAnim = false;
    animPoser(false);
    animDessin();
  }
  lens();
  draw();
  $('leg').querySelector(`[data-s=${d.s}]`).focus({ preventScroll: true });
  montrer(d.s);
});
/* fait défiler le panneau, et lui seul, pour que l'ajout ouvert soit visible en entier si possible */
function montrer(k) {
  const g = $('leg'),
    r = g.querySelector(`[data-s=${k}]`).closest('.aj').getBoundingClientRect(),
    q = g.getBoundingClientRect(),
    h = g.querySelector('.lt').offsetHeight + 4; /* le titre et « Masquer » restent en haut */
  if (r.top < q.top + h) g.scrollTop += r.top - q.top - h;
  else if (r.bottom > q.bottom - 8) g.scrollTop += Math.min(r.bottom - q.bottom + 12, r.top - q.top - h);
}
$('pop').onclick = e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.dataset.v) {
    const [, c, s] = VUES[b.dataset.v];
    S.sur = { ...Object.fromEntries(s.map(k => [k, true])), anim: S.sur.anim };
    couleur(c === 'delta' && !changed() ? 'trafic' : c);
  } else couleur(b.dataset.k);
  if (PETIT.matches) panneau(false); /* téléphone : on voit la carte tout de suite */
  $(PETIT.matches ? 'lb' : 'lh').querySelector('button:not([data-f])').focus({ preventScroll: true });
};
document.addEventListener('pointerdown', e => {
  if (!$('pop').hidden && !e.target.closest('#pop,[data-c]')) pop(false);
  if (PETIT.matches && document.body.classList.contains('carte') && !e.target.closest('#leg,[data-p],#toast')) panneau(false);
});
document.addEventListener('keydown', e => {
  if ($('pop').hidden) return;
  if (e.key === 'Escape') {
    pop(false);
    $('leg').querySelector('[data-c]').focus();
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
