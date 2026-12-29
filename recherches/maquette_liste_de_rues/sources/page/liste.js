/* ---------- la liste « X rues modifiées » (maquette) ----------
   Tout ce qui change dans la ville est dans cette liste, y compris ce que l'outil propose. Il n'y a pas de plan figé : la simulation repart toujours de la liste.
   S.rules  = rues modifiées à la main (carte ou recherche).
   S.prop   = sens uniques proposés par l'outil : { n: rue, l: [[brin fermé, brin ouvert ou -1]], k: true si l'utilisateur la garde }.
   S.laisse = noms des rues retirées : l'outil ne les propose plus.
   S.rules et les rues gardées ne sont jamais changées par la recherche. */
const entrees = su => su.map(r => ({ n: r.n, l: r.l.map(x => [...x]), k: false })),
  deBrins = b => Object.entries(OPT.parRue(D.sim, b)).map(([n, l]) => ({ n, l, k: false }));
S.prop = entrees(X_.su);
S.laisse = [];
const libres = () => S.prop.filter(p => !p.k),
  gardees = () => S.prop.filter(p => p.k),
  nListe = () => S.rules.length + S.prop.length,
  brinsL = (l = S.prop) => l.flatMap(p => p.l.flatMap(([c, g]) => (g >= 0 ? [c, ~g] : [c]))),
  listeCle = () => JSON.stringify([S.rules, S.prop, S.laisse]);
RS = listeCle();
const dirB = e => Object.keys(DIR).find(k => DIR[k] === cap(e)),
  dirsP = p => [...new Set(p.l.map(([c]) => dirB(c)))],
  sensP = p => dirsP(p).map(d => DIR[d]).join(' puis ');
/* sens possibles de chaque rue dans la ville de départ : OPT.rues (ni bus, ni grand axe, ni impasse) */
const RUV = new Map();
function variantes(n) {
  const s = brou().sit;
  if (!RESO.has(s)) RESO.set(s, ETAT.sim(D.sim, D.sim.situations[s], null));
  if (!RUV.has(s)) RUV.set(s, OPT.rues(RESO.get(s), null));
  return RUV.get(s)[n] || [];
}
function inverse(p) {
  const V = variantes(p.n),
    com = v => v.l.filter(([c]) => p.l.some(x => x[0] === c)).length / Math.max(v.l.length, p.l.length),
    v = V.slice().sort((a, b) => com(b) - com(a))[0];
  if (!v || !com(v)) return null;
  const w = { A: 'B', B: 'A', AB: 'BA', BA: 'AB' }[v.v];
  return V.find(x => x.v === w)?.l || null;
}
/* une rue imposée en sens unique, sur toute sa longueur, peut être rendue à l'outil */
const rendable = r => {
  if (r.action !== 'oneway' || r.scope !== 'street') return null;
  return variantes(r.nom).find(v => v.v === (['sn', 'we'].includes(r.direction) ? 'A' : 'B'))?.l || null;
};
/* ----- plan envoyé au moteur : filtres et 20 km/h des curseurs, plus les sens uniques de la liste ----- */
function planListe(sit, d) {
  const n = S.prop.length,
    x = planDose(sit, { ...d, su: n }, { ...X_, su: S.prop.map(p => ({ n: p.n, l: p.l })) });
  x.parts[0] = Math.min(1, n / X_.su.length); /* report vers le vélo : proportionnel, comme avec les curseurs */
  return x;
}
/* ----- changements faits par l'utilisateur ----- */
const majListe = () => {
  upd();
  if (mopen === 'ru' || mopen === 'reg') {
    const y = $('menu').scrollTop;
    menu(mopen);
    $('menu').scrollTop = y;
  }
  if (S.sel != null) card();
};
function garder_(i) {
  save();
  S.prop[i].k = !S.prop[i].k;
  majListe();
}
function inverser(i) {
  const l = inverse(S.prop[i]);
  if (!l) return;
  save();
  S.prop[i] = { n: S.prop[i].n, l: l.map(x => [...x]), k: true };
  majListe();
}
function retirerP(i) {
  save();
  const n = S.prop[i].n;
  S.prop.splice(i, 1);
  if (!S.laisse.includes(n)) S.laisse.push(n);
  majListe();
  toast(`${n} : l'outil n'y touchera plus.`);
}
function rendre(i) {
  const r = S.rules[i],
    l = rendable(r);
  if (!l) return;
  save();
  S.rules.splice(i, 1);
  S.prop.push({ n: r.nom, l: l.map(x => [...x]), k: false });
  if (libres().length > brou().d.su) reglage(x => (x.d.su = Math.min(MAXI.su, libres().length)));
  majListe();
}
/* une rue modifiée à la main remplace ce que l'outil y proposait */
function prendreMain(n) {
  if (n === '(sans nom)') return;
  S.prop = S.prop.filter(p => p.n !== n);
  S.laisse = S.laisse.filter(x => x !== n);
}
/* ----- affichage ----- */
const ligneP = (p, i) =>
  `<div class="rule rp"><span class="sg">${sign('oneway', 24, p.k ? { direction: dirsP(p)[0] } : { direction: dirsP(p)[0] }).replace('#ffcf00', p.k ? '#ffcf00' : '#fff')}</span><button data-k="psee:${i}">${esc(p.n)}<small>Sens unique ${esc(sensP(p))}</small></button><span class="gestes"><button class="txt" data-k="pk:${i}" aria-pressed="${p.k}">${p.k ? 'Laisser à l\'outil' : 'Garder'}</button>${inverse(p) ? `<button class="txt" data-k="pinv:${i}">Inverser</button>` : ''}<button class="txt" data-k="pdel:${i}">Retirer</button></span></div>`;
const ligneR = (r, i) =>
  `<div class="rule rp"><span class="sg">${sign(r.action, 24, r)}</span><button data-k="see:${i}">${esc(r.nom)}<small>${esc(ACT[r.action])}${r.action === 'oneway' ? ' ' + DIR[r.direction] : ''}, ${r.scope === 'street' ? 'toute la rue' : 'un tronçon'}</small></button><span class="gestes">${rendable(r) ? `<button class="txt" data-k="rend:${i}">Laisser à l'outil</button>` : ''}<button class="txt" data-k="del:${i}">Retirer</button></span></div>`;
function menuListe(el) {
  const P = S.prop.map((p, i) => [p, i]),
    g = P.filter(([p]) => p.k),
    o = P.filter(([p]) => !p.k),
    nv = S.rules.length + g.length;
  el.innerHTML =
    `<div style="padding:8px 10px 4px"><input type="search" id="find" placeholder="Modifier une rue : Rue du Landy" aria-label="Chercher une rue à modifier"></div><div id="hits"></div>` +
    (nv ? `<h3>Choisies par vous (${nv})</h3><p>L'outil n'y touche jamais.</p>` + S.rules.map(ligneR).join('') + g.map(x => ligneP(...x)).join('') : '') +
    (o.length ? `<h3>Proposées par l'outil (${o.length})</h3><p>La prochaine simulation repart d'elles et peut les changer. Gardez celles qui vous vont.</p>` + o.map(x => ligneP(...x)).join('') : '') +
    (S.laisse.length ? `<h3>À laisser telles quelles (${S.laisse.length})</h3>` + S.laisse.map((n, i) => `<div class="rule rp"><button>${esc(n)}</button><span class="gestes"><button class="txt" data-k="lib:${i}">Autoriser à nouveau</button></span></div>`).join('') : '') +
    (nListe() ? '' : '<p>Aucune rue modifiée. Cherchez une rue ici, ou cliquez dessus sur la carte.</p>') +
    `<div class="pied"><div class="rule">${o.length ? '<button class="txt" data-k="ptout">Tout garder</button>' : ''}${nListe() ? '<button class="txt" data-k="csv">Exporter en CSV</button><button class="txt" data-k="clr">Tout retirer</button>' : ''}${HI.length > 1 ? '<button class="txt" data-k="hist">Revenir en arrière ou comparer</button>' : ''}</div><button class="btn" data-k="dgo" ${boutonGo()[1] ? '' : 'disabled'}>${boutonGo()[0]}</button>${enAttente() && brou().d.su ? '<div class="rule"><button class="txt" data-k="sans">Voir l\'effet de cette liste, sans rien chercher d\'autre</button></div>' : ''}</div>`;
}
$('menu').addEventListener('click', e => {
  const b = e.target.closest('[data-k]');
  if (!b) return;
  const [k, v] = b.dataset.k.split(':');
  if (k === 'psee') {
    const i = catB(S.prop[v].l[0][0]);
    shut();
    if (i >= 0) open_(i, true);
  }
  if (k === 'pk') garder_(+v);
  if (k === 'pinv') inverser(+v);
  if (k === 'pdel') retirerP(+v);
  if (k === 'rend') rendre(+v);
  if (k === 'ptout') {
    save();
    S.prop.forEach(p => (p.k = true));
    majListe();
  }
  if (k === 'lib') {
    save();
    S.laisse.splice(+v, 1);
    majListe();
  }
  if (k === 'hist') {
    shut();
    show('plan');
  }
  if (k === 'sans') simuler(true);
});
/* dans la fiche d'une rue : ce que l'outil y propose */
function propCard(c) {
  const i = S.prop.findIndex(p => p.n === c.nom);
  if (i < 0) return '';
  const p = S.prop[i];
  return `<div class="warn">${p.k ? 'Rue gardée' : "Proposition de l'outil"} : sens unique ${esc(sensP(p))}.<br><button class="txt" data-pp="k:${i}">${p.k ? "Laisser à l'outil" : 'Garder'}</button> ${inverse(p) ? `<button class="txt" data-pp="inv:${i}">Inverser</button> ` : ''}<button class="txt" data-pp="del:${i}">Retirer</button></div>`;
}
$('card').addEventListener('click', e => {
  const b = e.target.closest('[data-pp]');
  if (!b) return;
  const [k, i] = b.dataset.pp.split(':');
  ({ k: garder_, inv: inverser, del: retirerP })[k](+i);
});
/* ---------- étapes : chaque simulation est gardée, pour revenir en arrière et comparer ---------- */
const HI = [],
  CHAMPS = ['sit', 'prd', 'l15', 'rep', 'sc', 'eq', 'va', 'dose', 'rules', 'prop', 'laisse', 'plan', 'niv', 'wm'];
let hNo = 0,
  CMP = null;
function noterEtape() {
  if (JO || PR || !B || enAttente()) return;
  const s = JSON.parse(JSON.stringify(Object.fromEntries(CHAMPS.map(k => [k, S[k]])))),
    cle = JSON.stringify({ ...s, plan: 0 }),
    x = changed() ? effets() : null,
    e = { s, cle, m: x && { q: x.q, int: x.int, vcom: x.vcom } },
    i = HI.findIndex(h => h.cle === cle);
  if (i >= 0) {
    /* la même proposition, déjà gardée : on garde la mesure la plus sûre */
    if (!(HI[i].m?.q.n > (e.m?.q.n || 0))) HI[i] = { ...e, no: HI[i].no };
    HI.cur = HI[i].no;
  } else {
    HI.push({ ...e, no: ++hNo });
    HI.cur = hNo;
    if (HI.length > 12) HI.splice(1, 1);
  }
  CMP = null;
}
function reprendre(no) {
  const h = HI.find(x => x.no === no);
  if (!h) return;
  if (RC) {
    RC.fin();
    RC = null;
  }
  save();
  const s = JSON.parse(JSON.stringify(h.s));
  situation(s.sit);
  Object.assign(S, s);
  DR = null;
  RCE = null;
  closeCard();
  upd(true);
  toast(`Retour à la proposition ${no}.`, false);
}
const ctxTxt = s => [PRD[s.prd][1], SITS[s.sit][0], s.l15 && 'ligne 15', s.rep && 'projet République'].filter(Boolean).join(', '),
  /* rue -> ce qui y change, pour comparer deux listes */
  contenu = s =>
    Object.fromEntries([
      ...s.prop.map(p => [p.n, 'sens unique ' + sensP(p)]),
      ...s.rules.map(r => [r.nom, ACT[r.action].toLowerCase() + (r.action === 'oneway' ? ' ' + DIR[r.direction] : '') + (r.scope === 'street' ? '' : ', un tronçon')]),
    ]);
const effT = e => (e ? `${pct(e.m)} ${mar(e.sd)}` : 'Départ');
/* deux étapes sont départagées seulement si l'écart dépasse la marge des deux */
function depart2(a, b, k) {
  const x = a.m?.[k] || { m: 0, sd: 0 },
    y = b.m?.[k] || { m: 0, sd: 0 },
    d = y.m - x.m;
  return Math.abs(d) > Math.hypot(x.sd, y.sd) && Math.abs(d) >= 1 ? `${nf(Math.abs(d), 1)} points de ${d < 0 ? 'moins' : 'plus'} pour la ${b.no}` : 'Écart plus petit que la marge';
}
function etapesPane() {
  if (!HI.length) return '';
  const cur = HI.find(h => h.no === HI.cur) || HI.at(-1);
  CMP ??= [(HI.filter(h => h !== cur).at(-1) || cur).no, cur.no];
  const [a, b] = CMP.map(n => HI.find(h => h.no === n) || cur),
    A = contenu(a.s),
    Z = contenu(b.s),
    li = (t, l) => (l.length ? `<h3>${t}</h3><ul>${l.sort((x, y) => x.localeCompare(y, 'fr')).map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''),
    ch = (id, v) => `<select data-cmp="${id}" aria-label="Proposition à comparer">${HI.map(h => `<option value="${h.no}" ${h.no === v ? 'selected' : ''}>Proposition ${h.no}</option>`).join('')}</select>`;
  return (
    '<h2>Vos propositions</h2><p>Chaque simulation est gardée tant que la page reste ouverte.</p>' +
    tb(
      th('Proposition', 'Rues modifiées', 'Transit de quartier', 'Trajets en ville', 'Tirages', ''),
      HI.map(h =>
        tr(
          `<b>${h.no}</b> ${esc(ctxTxt(h.s))}${h.s.dose?.fi ? ', ' + plur(X_.filtres[h.s.dose.fi], 'filtre', 'filtres') : ''}${h.s.dose?.v20 ? ', 20 km/h' : ''}`,
          h.s.rules.length + h.s.prop.length,
          effT(h.m?.q),
          effT(h.m?.int),
          h.m?.q.n || '',
          h === cur ? 'Affichée' : `<button class="txt" data-rep="${h.no}">Reprendre</button>`,
        ),
      ),
    ) +
    (HI.length > 1
      ? `<h2>Comparer deux propositions</h2><p class="cmp2">${ch(0, a.no)} et ${ch(1, b.no)}</p>` +
        (ctxTxt(a.s) !== ctxTxt(b.s) ? "<p><b>Attention :</b> elles ne partent pas du même contexte. Chaque chiffre est comparé à sa propre ville de départ.</p>" : '') +
        tb(th('', 'Proposition ' + a.no, 'Proposition ' + b.no, 'Écart'), [
          tr('Transit dans les rues de quartier', effT(a.m?.q), effT(b.m?.q), depart2(a, b, 'q')),
          tr('Durée des trajets dans la ville', effT(a.m?.int), effT(b.m?.int), depart2(a, b, 'int')),
        ]) +
        li(`Seulement dans la ${a.no}`, Object.keys(A).filter(n => !Z[n]).map(n => `${n}, ${A[n]}`)) +
        li(`Seulement dans la ${b.no}`, Object.keys(Z).filter(n => !A[n]).map(n => `${n}, ${Z[n]}`)) +
        li('Changées autrement', Object.keys(A).filter(n => Z[n] && Z[n] !== A[n]).map(n => `${n} : ${A[n]}, puis ${Z[n]}`)) +
        `<p>${plur(Object.keys(A).filter(n => Z[n] === A[n]).length, 'rue identique', 'rues identiques')}.</p>`
      : '')
  );
}
$('pane').addEventListener('click', e => {
  const b = e.target.closest('[data-rep]');
  if (!b) return;
  $('dlg').close();
  reprendre(+b.dataset.rep);
});
$('pane').addEventListener('change', e => {
  const i = e.target.dataset.cmp;
  if (i == null) return;
  CMP[i] = +e.target.value;
  pane();
});
