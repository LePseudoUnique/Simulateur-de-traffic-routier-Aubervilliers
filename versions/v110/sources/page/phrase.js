/* ---------- la phrase ---------- */
const plur = (n, a, b) => n + ' ' + (n > 1 ? b : a);
let mopen = null;
const opt = (on, t, d, k, cl = '') =>
  `<button class="opt ${cl}" role="${cl.includes('box') ? 'menuitemcheckbox' : 'menuitemradio'}" aria-checked="${on}" data-k="${k}"><i></i><span><b>${esc(t)}</b><span>${esc(d)}</span></span></button>`;
const ACT = { ferme: 'Rue fermée', filter: 'Filtre modal', oneway: 'Sens unique', calm20: '20 km/h', twoway: 'Double sens', reopen: 'Rouvrir' };
const DIR = { ns: 'vers le sud', sn: 'vers le nord', we: "vers l'est", ew: "vers l'ouest" };
function menu(m) {
  const el = $('menu');
  mopen = m;
  el.classList.toggle('large', ['ctx', 'proj', 'reg', 'ru', 'sug'].includes(m));
  if (m === 'ctx') menuCtx(el);
  if (m === 'proj') menuProj(el);
  if (m === 'reg') menuReg(el);
  if (m === 'prd')
    el.innerHTML =
      Object.keys(PRD)
        .map(k => opt(S.prd === k, PRD[k][1], PRD[k][2], 'prd:' + k))
        .join('') + opt(!!JO, 'La journée en accéléré', 'Un curseur fait défiler les heures, de 6 h à 22 h.', 'prd:jour');
  if (m === 'sit')
    el.innerHTML =
      '<p>De quelle ville part-on ?</p>' +
      Object.keys(SITS)
        .filter(k => !SITS[k][4])
        .map(k => opt(S.sit === k, SITS[k][1], SITS[k][2], 'sit:' + k))
        .join('');
  if (m === 'sc')
    el.innerHTML = [0, 1, 2, 4, 3, 5]
      .map(i =>
        i === 1
          ? VL.map(v =>
              opt(
                S.sc === 1 && VA().id === v.id,
                'Sens uniques, ' + v.nom,
                v.desc +
                  (z =>
                    z ? ` Transit de quartier ${pct(z.q_m)} ± ${nf(z.q_sd)}, durée des trajets en ville ${pct(z.int_m)}, à l'heure de pointe.` : '')(
                    D.sit.sit[S.sit].ms[NV.actif].pk[v.id],
                  ),
                'va:' + v.id,
              ),
            ).join('') +
            `<p>Sens uniques : aucune adresse ni aucun parking connu n'est coupé. Pas de rue de bus. Les vélos gardent le double sens.</p>`
          : opt(cs_() === i, SCN[i][1], SCN[i][2], 'sc:' + i),
      )
      .join('');
  if (m === 'pj')
    el.innerHTML =
      opt(S.l15, 'Métro ligne 15', 'Horizon 2031. Une partie des trajets est-ouest quitte la voiture (hypothèse du modèle).', 'l15', 'box') +
      opt(
        S.rep,
        'Avenue de la République',
        "Le Département prévoit de rouvrir la traversée en sens unique en 2027. Si un autre choix contredit le projet, une alerte le dit. Le centre piéton vient de l'étude Systra, pas du Département. Sens unique vers les Quatre-Chemins, couloir bus en face, piste cyclable, centre piéton et détour par la rue Ferragus.",
        'rep',
        'box',
      );
  if (m === 'ru' || m === 'sug') menuListe(el, m === 'sug');
  el.hidden = false;
  /* partie repliée : on l'ouvre pour placer le menu sous son bouton. Sur téléphone, le menu occupe le bas de l'écran */
  const g = m === 'reg' || m === 'sug' ? 1 : 0;
  if (ETR.matches && innerWidth > 640 && PLI !== g) {
    PLI = g;
    ask();
  }
  const b = (document.querySelector(`[data-m=${m}]`) || document.querySelector('[data-m=reg]')).getBoundingClientRect(),
    h = document.querySelector('header').getBoundingClientRect();
  el.style.left = Math.max(12, Math.min(b.left, innerWidth - el.offsetWidth - 12)) - h.left + 'px';
  el.style.top = b.bottom - h.top + 6 + 'px';
  (el.querySelector('[aria-checked=true]') || el.querySelector('button,input')).focus({ preventScroll: true });
}
const shut = () => {
  $('menu').hidden = true;
  mopen = null;
};
$('ask').onclick = e => {
  const b = e.target.closest('[data-m]');
  if (b) mopen === b.dataset.m ? shut() : menu(b.dataset.m);
};
document.addEventListener('pointerdown', e => {
  if (mopen && !e.target.closest('#menu,#ask')) shut();
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    if (mopen) {
      const m = mopen;
      shut();
      [...document.querySelectorAll(`#ask [data-m=${m}], #ask [data-pli='${m === 'reg' || m === 'sug' ? 1 : 0}']`)].filter(x => x.offsetParent).at(-1)?.focus();
    } else if (!$('card').hidden) closeCard();
  }
  if ((e.ctrlKey || e.metaKey) && e.key === 'z' && !/INPUT/.test(e.target.tagName) && past.length) {
    e.preventDefault();
    undo();
  }
  if (mopen && /Arrow(Up|Down)/.test(e.key) && !/^(range|date|select-one)$/.test(e.target.type)) {
    const f = [...$('menu').querySelectorAll('button,input')],
      i = f.indexOf(document.activeElement);
    e.preventDefault();
    f[(i + (e.key === 'ArrowDown' ? 1 : -1) + f.length) % f.length].focus();
  }
});
const norm = s =>
  s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase();
const inTown = (la, lo) => {
  let r = false;
  const p = D.comm;
  for (let i = 0, j = p.length - 1; i < p.length; j = i++)
    if (p[i][0] > la !== p[j][0] > la && lo < ((p[j][1] - p[i][1]) * (la - p[i][0])) / (p[j][0] - p[i][0]) + p[i][1]) r = !r;
  return r;
};
const names = (() => {
  const m = {};
  C.forEach((c, i) => {
    if (c.nom === '(sans nom)') return;
    const t = inTown(c.lat, c.lon),
      q = m[c.nom];
    if (!q || (t && !q.t) || (t === q.t && c.coords.length > C[q.i].coords.length)) m[c.nom] = { i, t };
  });
  return Object.entries(m)
    .filter(([, v]) => v.t)
    .map(([n, v]) => [n, v.i])
    .sort((a, b) => a[0].localeCompare(b[0], 'fr'));
})();
$('menu').addEventListener('input', e => {
  if (e.target.id !== 'find') return;
  const q = norm(e.target.value.trim());
  $('hits').innerHTML = q
    ? names
        .filter(n => norm(n[0]).includes(q))
        .slice(0, 7)
        .map(n => `<button class="hit" data-k="go:${n[1]}">${esc(n[0])}</button>`)
        .join('') || '<p>Aucune rue de ce nom à Aubervilliers.</p>'
    : '';
});
$('menu').onclick = e => {
  const b = e.target.closest('[data-k]');
  if (!b) return;
  const [k, v] = b.dataset.k.split(':');
  if (k === 'prd') {
    shut();
    if (v === 'jour') {
      journee(true);
      return;
    }
    if (JO) {
      JO.prd = v;
      journee(false);
      return;
    }
    S.prd = v;
    upd();
  }
  if (k === 'va') {
    if (S.va !== v) {
      S.plan = null;
      if (RC) {
        RC.fin();
        RC = null;
      }
    }
    S.va = v;
    S.eq = false;
    S.sc = 1;
    shut();
    upd();
  }
  if (k === 'sc') {
    S.eq = +v > 3;
    S.sc = S.eq ? +v - 2 : +v;
    shut();
    upd();
  }
  if (k === 'sit') {
    situation(v);
    shut();
    upd();
  }
  if (k === 'l15' || k === 'rep') {
    if (k === 'l15') S.l15 = !S.l15;
    else projet();
    upd();
    menu('pj');
    document.querySelector(`#menu [data-k=${k}]`)?.focus();
  }
  if (k === 'see') {
    shut();
    open_(idx[S.rules[v].key], true);
  }
  if (k === 'go') {
    shut();
    open_(+v, true);
  }
  if (k === 'del') {
    save();
    S.rules.splice(+v, 1);
    upd();
    menu('ru');
  }
  if (k === 'clr') {
    save();
    /* chaque menu ne vide que sa partie */
    const sug = mopen === 'sug';
    if (!sug) {
      S.rules = [];
      S.laisse = [];
    }
    S.prop = S.prop.filter(p => !p.k === !sug);
    S.mel = S.mel.filter(m => !m.g === !sug);
    shut();
    upd();
    toast(sug ? 'Les suggestions sont retirées. Vos changements de rues restent.' : 'Vos changements de rues sont retirés. Les suggestions restent.');
  }
  if (k === 'csv') csv();
};
/* la liste change : une recherche en cours partirait d'une liste dépassée, on l'arrête */
function finRC() {
  if (!RC) return;
  RC.fin();
  RC = null;
  alertes();
}
function save() {
  if (PH) phases(false);
  finRC();
  past.push(listeCle());
}
function undo() {
  if (PH) phases(false);
  [S.rules, S.prop, S.laisse, S.mel] = JSON.parse(past.pop());
  $('toast').hidden = true;
  majListe();
}
let tt;
function toast(t, u = true) {
  $('toast').innerHTML = `<span>${esc(t)}</span>${u && past.length ? '<button>Annuler</button>' : ''}`;
  $('toast').hidden = false;
  const b = $('toast').querySelector('button');
  if (b) b.onclick = undo;
  clearTimeout(tt);
  tt = setTimeout(() => ($('toast').hidden = true), 6000);
}
function csv() {
  const t = [
    'actif;rue_contient;action;direction;note',
    ...S.rules.map(
      r =>
        `1;${r.nom.replace(/;/g, ' ')};${r.action === 'ferme' ? 'filter' : r.action};${r.direction || ''};${r.action === 'ferme' ? 'Fermeture temporaire, bus compris' : 'Exporté depuis carte dynamique'}`,
    ),
    /* filtres et 20 km/h de la proposition */
    ...S.mel.flatMap(m =>
      m.t === 'f'
        ? [`1;${m.n.replace(/;/g, ' ')};filter;;${m.k == null ? 'Filtre modal placé par l outil' : 'Filtre modal du plan étudié'}${m.g ? ', gardé' : ''}, vers ${m.c.map(x => x.toFixed(5)).join(' ')}`]
        : tri(X_.lent[m.k - 1].map(e => nomB(e)).filter(n => n !== '(sans nom)')).map(n => `1;${n.replace(/;/g, ' ')};calm20;;20 km/h, sur une partie de la rue ou toute la rue`),
    ),
    /* sens uniques proposés par l'outil : une ligne par sens, avec le nombre de tronçons si la rue n'a pas un seul sens */
    ...S.prop.flatMap(p =>
      dirsP(p).map((d, _, t) => `1;${p.n.replace(/;/g, ' ')};oneway;${d};${p.k ? 'Proposé par l outil, gardé' : 'Proposé par l outil'}, ${t.length > 1 ? p.l.filter(([c]) => dirB(c) === d).length + ' tronçons sur ' : ''}${plur(p.l.length, 'tronçon', 'tronçons')}`),
    ),
  ].join('\n');
  if (window.top === window) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([t], { type: 'text/csv;charset=utf-8' }));
    a.download = 'amenagements_manuels.csv';
    a.click();
  } else
    navigator.clipboard.writeText(t).then(
      () => toast('Liste copiée, à coller dans amenagements_manuels.csv.', false),
      () => toast('La copie a été refusée par le navigateur.', false),
    );
}
let was = true;
/* une rue modifiée à la main attend, elle aussi, le bouton du bandeau : un seul bouton de calcul */
function upd(lance) {
  if (PH) phases(false);
  if (lance) RS = listeCle();
  if (!lance && !PR && listeCle() !== RS) {
    ask();
    draw();
    alertes();
    if (S.sel != null) card();
    return;
  }
  lienVieux();
  ask();
  CTL = null;
  PRJ = null;
  alertes();
  if (!changed()) S.rid = false;
  if (changed() && !was && S.lens === 'trafic' && !S.rid) S.lens = 'delta';
  was = changed();
  if (!changed() && S.lens === 'delta') S.lens = 'trafic';
  lens();
  run();
}
