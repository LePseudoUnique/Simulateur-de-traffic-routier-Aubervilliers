/* ---------- la liste « X rues modifiées » ----------
   Tout ce qui change dans la ville est dans cette liste, y compris ce que l'outil propose. Il n'y a pas de plan figé : la simulation repart toujours de la liste.
   S.rules  = rues modifiées à la main (carte ou recherche).
   S.prop   = sens uniques proposés par l'outil : { n: rue, l: [[brin fermé, brin ouvert ou -1]], k: true si l'utilisateur la garde }.
   S.laisse = noms des rues retirées : l'outil ne les propose plus.
   S.rules et les rues gardées ne sont jamais changées par la recherche. */
const entrees = su => su.map(r => ({ n: r.n, l: r.l.map(x => [...x]), k: false })),
  deBrins = b => Object.entries(OPT.parRue(D.sim, b)).map(([n, l]) => ({ n, l, k: false }));
S.prop = entrees(X_.su);
S.laisse = [];
/* S.mel = filtres et 20 km/h de la proposition.
   { t: 'f', b: [brins fermés], n: rue, c: position, k: quartier du plan étudié (absent si le filtre est placé par l'outil) } ou { t: 'v', k: 1 écoles, 2 toute la zone }.
   g: true si l'utilisateur le garde : la recherche n'y touche plus. Tout le reste peut être retiré, déplacé ou remplacé. */
S.mel = [];
S.nivF = 2; /* niveau de la dernière recherche */
const melCle = m => (m.t === 'f' ? '#f' + m.b.slice().sort((a, b) => a - b).join('-') : '#v'),
  melF = (M = S.mel) => M.filter(m => m.t === 'f'),
  melV = (M = S.mel) => Math.max(0, ...M.filter(m => m.t === 'v').map(m => m.k)),
  milB = e => {
    const a = D.sim.nodes[E0[e][0]],
      b = D.sim.nodes[E0[e][1]];
    return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  },
  memePaire = (a, b) => (E0[a][0] === E0[b][0] && E0[a][1] === E0[b][1]) || (E0[a][0] === E0[b][1] && E0[a][1] === E0[b][0]);
/* le plan étudié, filtre par filtre : les brins fermés de chaque quartier, regroupés par tronçon, puis rapprochés de la liste des filtres (nom, bus, position) */
const FQ = X_.brinsQ.map((B, k) => {
    const g = [];
    B.filter(e => E0[e][2] & 1 && !(E0[e][2] & 4)).forEach(e => (g.find(b => memePaire(b[0], e)) || (g.push([]), g.at(-1))).push(e));
    const reste = D.plan.filtres.filter(f => f.k === k);
    return g.map(b => {
      const m = milB(b[0]),
        i = reste.map((f, j) => [map0(f.c, m) + (f.rue === nomB(b[0]) ? 0 : 60), j]).sort((x, y) => x[0] - y[0])[0][1],
        f = reste.splice(i, 1)[0];
      return { t: 'f', b, n: f.rue, c: f.c, k, bus: f.bus, subst: f.subst, voisin: f.voisin };
    });
  }),
  OUVQ = X_.brinsQ.map(B => B.filter(e => !(E0[e][2] & 1) && E0[e][2] & 4)),
  filtresQ = k => FQ[k].map(f => ({ ...f, g: false })),
  /* un emplacement du plan étudié garde son étiquette, même si c'est l'outil qui l'essaie */
  neufF = b => ({ ...(FQ.flat().find(f => melCle(f) === melCle({ t: 'f', b })) || { t: 'f', b, n: nomB(b[0]), c: milB(b[0]) }), g: false }),
  nomF = m => 'Filtre, ' + (m.n === '(sans nom)' ? 'voie sans nom' : m.n),
  nomM = m => (m.t === 'f' ? nomF(m) : V20N[m.k]),
  nomL = n => (n[0] !== '#' ? n : n === '#v' ? '20 km/h' : 'Pas de filtre, ' + nomB(+n.slice(2).split('-')[0]));
const libres = () => S.prop.filter(p => !p.k),
  gardees = () => S.prop.filter(p => p.k),
  nListe = () => S.rules.length + S.prop.length,
  brinsL = (l = S.prop) => l.flatMap(p => p.l.flatMap(([c, g]) => (g >= 0 ? [c, ~g] : [c]))),
  listeCle = () => JSON.stringify([S.rules, S.prop, S.laisse, S.mel]);
RS = listeCle();
const dirB = e => Object.keys(DIR).find(k => DIR[k] === cap(e)),
  dirsP = p => [...new Set(p.l.map(([c]) => dirB(c)))],
  sensP = p => dirsP(p).map(d => DIR[d]).join(' puis ');
/* sens possibles de chaque rue dans la ville de départ : OPT.rues (ni bus, ni grand axe, ni impasse) */
const RUV = new Map();
function variantes(n) {
  const s = sitM(brou());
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
function planListe(sit, prop = S.prop, M = S.mel) {
  const n = prop.length,
    F = melF(M),
    v = melV(M),
    ks = [...new Set(F.filter(f => f.k != null).map(f => f.k))],
    x = planDose(sit, { su: n, fi: 0, v20: v, brinsF: [...F.flatMap(f => f.b), ...ks.flatMap(k => OUVQ[k]).map(e => ~e)] }, { ...X_, su: prop.map(p => ({ n: p.n, l: p.l })) });
  /* report vers le vélo : proportionnel à ce qui est posé (hypothèse) */
  x.parts = [Math.min(1, n / X_.su.length), Math.min(1, F.length / X_.filtres.at(-1)), x.parts[2]];
  return { ...x, v, nf: F.length };
}
/* ----- changements faits par l'utilisateur ----- */
const majListe = () => {
  upd();
  if (mopen === 'ru' || mopen === 'sug' || mopen === 'reg') {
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
  if (libres().length > brou().d.su) reglage(x => (x.d = x.d.niv < 0 ? { ...x.d, su: Math.min(MAXI.su, libres().length) } : auNiv(Math.max(1, NIV.findIndex(n => n.su >= libres().length)))));
  majListe();
}
/* une rue modifiée à la main remplace ce que l'outil y proposait */
function prendreMain(n) {
  if (n === '(sans nom)') return;
  S.prop = S.prop.filter(p => p.n !== n);
  S.laisse = S.laisse.filter(x => x !== n);
}
function garderM(i) {
  save();
  S.mel[i].g = !S.mel[i].g;
  majListe();
}
function retirerM(i) {
  save();
  const m = S.mel[i];
  S.mel.splice(i, 1);
  if (!S.laisse.includes(melCle(m))) S.laisse.push(melCle(m));
  majListe();
  toast(`${nomM(m)} : l'outil ne le proposera plus.`);
}
/* ----- affichage ----- */
const ligneM = (m, i) =>
  `<div class="rule rp"><span class="sg">${sign(m.t === 'f' ? 'filter' : 'calm20', 24, m.g ? {} : null)}</span><button data-k="msee:${i}">${esc(nomM(m))}<small>${m.t === 'f' ? (m.k == null ? "Placé par l'outil" : 'Vient du plan étudié') : plur(new Set(X_.lent[m.k - 1].map(e => nomB(e))).size, 'rue ralentie', 'rues ralenties')}</small></button><span class="gestes"><button class="txt" data-k="mk:${i}" aria-pressed="${m.g}">${m.g ? "Laisser à l'outil" : 'Garder'}</button><button class="txt" data-k="mdel:${i}">Retirer</button></span></div>`;
/* ce qui a changé au dernier calcul */
const marque = p => {
  const c = !p.k && !RC && !enAttente() && S.plan?.chg,
    t = c && (c.plus.includes(p.n) ? 'Nouvelle' : c.autre.includes(p.n) ? 'Sens changé' : '');
  return t ? `<span class="neu">${t}</span>` : '';
};
const ligneP = (p, i) =>
  `<div class="rule rp"><span class="sg">${sign('oneway', 24, p.k ? { direction: dirsP(p)[0] } : { direction: dirsP(p)[0] }).replace('#ffcf00', p.k ? '#ffcf00' : '#fff')}</span><button data-k="psee:${i}">${esc(p.n)}${marque(p)}<small>Sens unique ${esc(sensP(p))}</small></button><span class="gestes"><button class="txt" data-k="pk:${i}" aria-pressed="${p.k}">${p.k ? 'Laisser à l\'outil' : 'Garder'}</button>${inverse(p) ? `<button class="txt" data-k="pinv:${i}">Inverser</button>` : ''}<button class="txt" data-k="pdel:${i}">Retirer</button></span></div>`;
const ligneR = (r, i) =>
  `<div class="rule rp"><span class="sg">${sign(r.action, 24, r)}</span><button data-k="see:${i}">${esc(r.nom)}<small>${esc(ACT[r.action])}${r.action === 'oneway' ? ' ' + DIR[r.direction] : ''}, ${r.scope === 'street' ? 'toute la rue' : 'un tronçon'}</small></button><span class="gestes">${rendable(r) ? `<button class="txt" data-k="rend:${i}">Laisser à l'outil</button>` : ''}<button class="txt" data-k="del:${i}">Retirer</button></span></div>`;
let LF = false;
/* deux menus, une seule liste : « Vos changements de rues » (sug = false) et « Rues suggérées » (sug = true) */
function menuListe(el, sug) {
  const P = S.prop.map((p, i) => [p, i]),
    g = P.filter(([p]) => p.k),
    o = P.filter(([p]) => !p.k),
    M = S.mel.map((m, i) => [m, i]),
    gm = M.filter(([m]) => m.g),
    om = M.filter(([m]) => !m.g),
    omF = om.filter(([m]) => m.t === 'f'),
    nv = S.rules.length + g.length + gm.length,
    no = o.length + om.length;
  el.innerHTML =
    (sug
      ? `<h3>Suggérées par l'outil (${no})</h3>` +
        (etatSug() ? `<p class="exp">${etatSug()[2]}</p>` : '') +
        (no
          ? "<p>Gardez celles qui vous vont : elles passent dans votre scénario et l'outil n'y touche plus. Les autres peuvent changer au prochain calcul.</p>" +
            om.filter(([m]) => m.t === 'v').map(x => ligneM(...x)).join('') +
            (omF.length > 4 ? `<details class="aff" ${LF ? 'open' : ''}><summary>${omF.length} filtres modaux</summary>${omF.map(x => ligneM(...x)).join('')}</details>` : omF.map(x => ligneM(...x)).join('')) +
            o.map(x => ligneP(...x)).join('')
          : `<p>Aucune rue suggérée.${brou().d.niv ? '' : ' Choisissez un niveau de changement pour en demander.'}</p>`)
      : `<div style="padding:8px 10px 4px"><input type="search" id="find" placeholder="Modifier une rue : Rue du Landy" aria-label="Chercher une rue à modifier"></div><div id="hits"></div>` +
        (nv ? `<h3>Choisies par vous (${nv})</h3><p>L'outil n'y touche jamais.</p>` + S.rules.map(ligneR).join('') + g.map(x => ligneP(...x)).join('') + gm.map(x => ligneM(...x)).join('') : '<p>Aucune rue choisie. Cherchez une rue ici, ou cliquez dessus sur la carte. Vous pouvez aussi garder des rues suggérées.</p>') +
        (S.laisse.length ? `<h3>À laisser telles quelles (${S.laisse.length})</h3>` + S.laisse.map((n, i) => `<div class="rule rp"><button>${esc(nomL(n))}</button><span class="gestes"><button class="txt" data-k="lib:${i}">Autoriser à nouveau</button></span></div>`).join('') : '')) +
    `<div class="pied"><div class="rule">${sug && no ? '<button class="txt" data-k="ptout">Tout garder</button>' : ''}${nv + no ? '<button class="txt" data-k="csv">Exporter en CSV</button>' : ''}${(sug ? no : nv + S.laisse.length) ? '<button class="txt" data-k="clr">Tout retirer</button>' : ''}${HI.length > 1 ? '<button class="txt" data-k="hist">Revenir en arrière ou comparer</button>' : ''}</div><button class="btn" data-k="dgo" ${boutonGo()[1] ? '' : 'disabled'}>${boutonGo()[0]}</button>${enAttente() && brou().d.su ? '<div class="rule"><button class="txt" data-k="sans">Voir l\'effet de ce scénario, sans repenser les rues</button></div>' : ''}</div>`;
  const df = el.querySelector('.aff');
  if (df) df.ontoggle = () => (LF = df.open);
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
  if (k === 'mk') garderM(+v);
  if (k === 'mdel') retirerM(+v);
  if (k === 'msee') {
    const m = S.mel[v],
      l = m.t === 'f' ? [m.c] : catsLent0(m.k).flatMap(i => C[i].coords);
    shut();
    map.fitBounds(L.latLngBounds(l), { padding: [60, 60], maxZoom: 16 });
  }
  if (k === 'pk') garder_(+v);
  if (k === 'pinv') inverser(+v);
  if (k === 'pdel') retirerP(+v);
  if (k === 'rend') rendre(+v);
  if (k === 'ptout') {
    save();
    S.prop.forEach(p => (p.k = true));
    S.mel.forEach(m => (m.g = true));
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
  if (PH) return `<div class="warn">Phase ${PH.rep?.['p' + p.n] ?? ''} : sens unique ${esc(sensP(p))}.</div>`;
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
  CHAMPS = ['sit', 'prd', 'l15', 'rep', 'sc', 'eq', 'va', 'dose', 'rules', 'prop', 'laisse', 'mel', 'nivF', 'plan', 'niv', 'wm'];
let hNo = 0,
  CMP = null;
function noterEtape() {
  if (JO || PH || PR || !B || enAttente()) return;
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
  if (PH) phases(false);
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
const nivTxt = s => (s.sc === 1 ? NIV[2].nom : s.sc === 6 && s.dose.niv > 0 ? NIV[s.dose.niv].nom : s.sc === 6 && s.dose.niv < 0 ? 'Réglage fin' : NIV[0].nom);
const catsLent0 = v => [...new Set(X_.lent[v - 1].map(e => E0[e][13]).filter(i => i >= 0))];
const ctxTxt = s => [PRD[s.prd][1], sitNom(s), s.l15 && 'ligne 15', s.rep && 'projet République'].filter(Boolean).join(', '),
  /* rue -> ce qui y change, pour comparer deux listes */
  contenu = s =>
    Object.fromEntries([
      ...s.mel.map(m => (m.t === 'f' ? [nomF(m) + (m.b.length ? ' ' : ''), 'filtre modal'] : ['20 km/h', V20N[m.k]])),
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
          `<b>${h.no}</b> ${esc(ctxTxt(h.s))}<br>${esc(nivTxt(h.s))}${h.s.dose?.nf ? ', ' + plur(h.s.dose.nf, 'filtre', 'filtres') : ''}${h.s.dose?.v ? ', 20 km/h' : ''}`,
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
/* onglet : ce que veut dire chaque niveau, et d'où viennent ses limites */
const nivPane = () =>
  '<h2>Les niveaux de changement</h2><p>Un niveau ne promet pas un nombre de rues. Il fixe ce qu\'on accepte : l\'allongement des trajets en voiture dans la ville, et l\'ampleur des changements. L\'outil cherche ensuite la plus forte baisse du transit dans ces limites. La limite s\'ajoute à ce que coûtent déjà vos propres choix.</p>' +
  tb(
    th('Niveau', 'Trajets, au plus', 'Rues proposées, au plus', 'Filtres modaux, au plus', '20 km/h', 'Transit mesuré', 'Trajets mesurés'),
    NIV.slice(1).map(n => tr(esc(n.nom), `+${pcN(n)} %${enSec(n.t) ? ` (${enSec(n.t)})` : ''}`, n.su, n.f || 'Aucun', ['Non', 'Écoles', 'Toute la zone'][n.v], pmN(n.m.q), pmN(n.m.int))),
  ) +
  `<p>${relI('ko', 14)} Mesures : simple estimation du modèle, ville d'aujourd'hui, heure de pointe, aucune rue choisie par vous, moyenne de ${NIV[1].n} tirages ± écart type, pour un mélange type de chaque niveau. L'écart entre deux niveaux voisins est net dans ces mesures. Dans un autre contexte, il peut ne pas l'être.</p><h3>Pourquoi ces limites</h3><ul>${NIV.slice(1).map(n => `<li><b>${esc(n.nom)}</b> : ${esc(n.pourquoi)}</li>`).join('')}</ul><p>Aucune étude ne fixe ces seuils : ils viennent des mesures ci-dessus.</p><h3>Ce que la recherche remet en question</h3><p>Tout ce qui est proposé : chaque sens unique, chaque filtre, le 20 km/h. Seuls vos choix et ce que vous gardez sont fixes. Pour les filtres, l'outil part du plan étudié, qui ferme des quartiers entiers. Il essaie ensuite de retirer chaque filtre, puis d'en placer ailleurs, sur les rues locales où passe le plus de transit. Un filtre placé par l'outil est indiqué dans la liste. Il n'a pas été étudié sur place : bus, secours et accès sont à vérifier.</p><p>L'ensemble de 13 filtres du sud-est (Rue des Cités, Rue Sadi Carnot) n'est jamais posé d'un coup, car il allonge les trajets d'environ 40 % à lui seul. Il reste possible dans « Affiner ».</p>`;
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
