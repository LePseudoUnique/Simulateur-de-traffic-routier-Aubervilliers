/* ---------- la phrase ---------- */
const plur = (n, a, b) => n + ' ' + (n > 1 ? b : a);
function ask() {
  const p = [S.l15 && 'la ligne 15', S.rep && 'le projet République'].filter(Boolean);
  const pj = p.length ? 'avec ' + (p.length > 1 ? p.slice(0, -1).join(', ') + ' et ' + p.at(-1) : p[0]) : 'ajouter un projet';
  const n = S.rules.length;
  $('ask').innerHTML =
    `Et si, <button data-m="prd" aria-haspopup="true">${esc(PRD[S.prd][0])}</button>, <button data-m="sit" aria-haspopup="true">${esc(SITS[S.sit][0])}</button>, <button data-m="sc" aria-haspopup="true">${esc((S.sc === 1 ? VA().phrase : SCN[cs_()][0]) + (recal() ? ' (plan actualisé)' : ''))}</button> <button data-m="pj" aria-haspopup="true" class="${p.length ? '' : 'off'}">${esc(pj)}</button> <button data-m="ru" aria-haspopup="true" class="${n ? '' : 'off'}">${n ? 'et ' + plur(n, 'rue modifiée', 'rues modifiées') : 'modifier une rue'}</button> ?`;
}
let mopen = null;
const opt = (on, t, d, k, cl = '') =>
  `<button class="opt ${cl}" role="${cl.includes('box') ? 'menuitemcheckbox' : 'menuitemradio'}" aria-checked="${on}" data-k="${k}"><i></i><span><b>${esc(t)}</b><span>${esc(d)}</span></span></button>`;
const ACT = { ferme: 'Rue fermée', filter: 'Filtre modal', oneway: 'Sens unique', calm20: '20 km/h', twoway: 'Double sens', reopen: 'Rouvrir' };
const DIR = { ns: 'vers le sud', sn: 'vers le nord', we: "vers l'est", ew: "vers l'ouest" };
function menu(m) {
  const el = $('menu');
  mopen = m;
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
        "Suppose la traversée rouverte, mais en sens unique : c'est ce que prévoit le Département pour 2027. Le centre piéton vient de l'étude Systra, pas du Département. Sens unique vers les Quatre-Chemins, couloir bus en face, piste cyclable, centre piéton et détour par la rue Ferragus.",
        'rep',
        'box',
      );
  if (m === 'ru')
    el.innerHTML =
      (S.rules.length
        ? S.rules
            .map(
              (r, i) =>
                `<div class="rule">${sign(r.action, 24, r)}<button data-k="see:${i}">${esc(r.nom)}<small>${esc(ACT[r.action])}${r.action === 'oneway' ? ' ' + DIR[r.direction] : ''}, ${r.scope === 'street' ? 'toute la rue' : 'un tronçon'}</small></button><button class="txt" data-k="del:${i}">Retirer</button></div>`,
            )
            .join('') +
          `<div class="rule"><button class="txt" data-k="csv">Exporter en CSV</button><button class="txt" data-k="clr">Tout retirer</button></div>`
        : '') +
      '<p>Cliquez une rue sur la carte, ou cherchez-la ici. Travaux, marché, accident : choisissez « Fermer la rue ».</p><div style="padding:0 10px 8px"><input type="search" id="find" placeholder="Rue du Landy" aria-label="Chercher une rue"></div><div id="hits"></div>';
  el.hidden = false;
  const b = document.querySelector(`[data-m=${m}]`).getBoundingClientRect(),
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
      document.querySelector(`[data-m=${m}]`).focus();
    } else if (!$('card').hidden) closeCard();
  }
  if ((e.ctrlKey || e.metaKey) && e.key === 'z' && !/INPUT/.test(e.target.tagName) && past.length) {
    e.preventDefault();
    undo();
  }
  if (mopen && /Arrow(Up|Down)/.test(e.key)) {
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
    else if (projet()) toast('Le projet suppose la traversée rouverte : la situation de départ a changé.', false);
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
    S.rules = [];
    shut();
    upd();
    toast("Toutes les rues sont revenues à leur état d'origine.");
  }
  if (k === 'csv') csv();
};
function save() {
  past.push(JSON.stringify(S.rules));
}
function propre() {
  if (!S.rules.length && !S.rep && !S.l15) S.plan = null;
}
function undo() {
  S.rules = JSON.parse(past.pop());
  $('toast').hidden = true;
  upd();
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
function upd() {
  propre();
  lienVieux();
  ask();
  CTL = null;
  alertes();
  if (!changed()) S.rid = false;
  if (changed() && !was && S.lens === 'trafic' && !S.rid) S.lens = 'delta';
  was = changed();
  if (!changed() && S.lens === 'delta') S.lens = 'trafic';
  lens();
  run();
}
