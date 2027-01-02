/* ---------- travaux datés (v105) ----------
   Choisir un mois et voir les travaux en place à ce moment-là, avec des dates faciles à modifier.
   Deux listes, toutes deux dans calcul/ : travaux.csv (chantiers datés, posés par travaux.py dans D.travaux) et etat_des_rues.csv (chantier de la ligne 15, D.etats).
   Ville « date » : S.mois = 'AAAA-MM' ; S.trv = ce que l'utilisateur change, { id: { du, au, off } } ou { 'n' + tronçon: { a, du, au } } pour un chantier ajouté ;
   S.cmpT = comparer à la même ville sans les chantiers de travaux.csv.
   Règle : un chantier compte dans le calcul s'il est en place le 15 du mois. Un chantier qui a des horaires ne compte que pendant ces heures.
   Les chiffres publiés (plusieurs tirages) ne valent pas pour ces villes : tout y est calculé en direct, sur un tirage. */
const TMOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'],
  T2 = n => String(n).padStart(2, '0'),
  tIso = t => new Date(t).toISOString().slice(0, 10),
  /* une date peut être un jour, un mois ou une année : premier et dernier jour */
  tDebut = d => { const [a, m, j] = d.split('-').map(Number); return Date.UTC(a, (m || 1) - 1, j || 1); },
  tFin = d => { const [a, m, j] = d.split('-').map(Number); return j ? Date.UTC(a, m - 1, j) : m ? Date.UTC(a, m, 0) : Date.UTC(a, 11, 31); },
  tDate = d => /^\d{4}(-\d\d(-\d\d)?)?$/.test(d || '') && !isNaN(tDebut(d)) && !isNaN(tFin(d)) && (d.length < 10 || tIso(tDebut(d)) === d),
  tMois = m => /^\d{4}-(0[1-9]|1[0-2])$/.test(m || ''),
  nomMois = m => TMOIS[m.slice(5) - 1] + ' ' + m.slice(0, 4),
  enMois = m => 'en ' + nomMois(m),
  decaler = (m, n) => { const d = new Date(Date.UTC(+m.slice(0, 4), m.slice(5) - 1 + n, 1)); return d.getUTCFullYear() + '-' + T2(d.getUTCMonth() + 1); },
  slug = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-');
/* brins changés sur un tronçon de la carte. ab = sens unique du premier point du tracé vers le dernier */
function brinsT(i, a) {
  const l = E0.flatMap((e, k) => (e[13] === i ? [k] : []));
  if (a === 'ferme') return l.map(k => [k, -1]);
  const p = C[i].coords[0], q = C[i].coords.at(-1), N = D.sim.nodes,
    d = (n, c) => Math.abs(N[n][0] - c[0]) + Math.abs(N[n][1] - c[1]),
    dr = k => d(E0[k][0], p) + d(E0[k][1], q) <= d(E0[k][0], q) + d(E0[k][1], p),
    oui = l.filter(k => dr(k) === (a === 'ab')),
    vrai = k => !(E0[k][11] & 4096);
  return l.filter(k => !oui.includes(k)).map(k => [k, oui.some(vrai) ? -1 : (oui[0] ?? -1)]);
}
/* angle du sens autorisé, pour le panneau */
const angT = (i, a) => {
  const c = C[i].coords, [p, q] = a === 'ab' ? [c[0], c.at(-1)] : [c.at(-1), c[0]];
  return (Math.atan2((q[1] - p[1]) * 0.657, q[0] - p[0]) * 180) / Math.PI;
};
const dirT = (i, a) => DIR[['sn', 'we', 'ns', 'ew'][Math.round(((angT(i, a) + 360) % 360) / 90) % 4]];
/* les chantiers connus : travaux.csv, puis la ligne 15 regroupée par rue. inv = le tableau décrit l'état d'avant le chantier, à remettre quand il est fini */
const TRV0 = [
  ...D.travaux.map(x => ({ ...x, seg: x.seg.map(([k, a]) => [idx[k], a]), b: x.seg.flatMap(([k, a]) => brinsT(idx[k], a)) })),
  ...Object.values(
    D.etats.reduce((o, x) => {
      const id = 'l15-' + slug(x.rue), inv = !x.situations.includes('aujourdhui');
      (o[id] ??= { id, rue: x.rue, a: x.action, du: x.du, au: x.au, source: x.source, note: x.note, l15: true, inv, quoi: 'Chantier de la ligne 15', b: [] }).b.push(...x.b);
      return o;
    }, {}),
  ).map(x => ({ ...x, seg: [...new Set(x.b.map(([c, o]) => E0[c < 0 ? o : c][13]).filter(i => i >= 0))].map(i => [i, x.a]) })),
];
const TCH = new Map();
/* la liste avec les changements de l'utilisateur */
function chantiers(s = S) {
  const k = JSON.stringify(s.trv || {});
  if (!TCH.has(k)) {
    if (TCH.size > 40) TCH.clear();
    TCH.set(k, [
      ...TRV0.map(x => (s.trv?.[x.id] ? { ...x, ...s.trv[x.id], mod: true } : x)),
      ...Object.entries(s.trv || {}).filter(([id]) => id[0] === 'n' && idx[id.slice(1)] != null).map(([id, x]) => {
        const i = idx[id.slice(1)];
        return { id, rue: C[i].nom === '(sans nom)' ? 'Voie sans nom' : C[i].nom, ...x, seg: [[i, x.a]], b: brinsT(i, x.a), ajout: true, quoi: 'Ajouté par vous' };
      }),
    ]);
  }
  return TCH.get(k);
}
/* heure représentative du moment choisi ; l'heure de pointe moyenne compte tous les chantiers */
const heureT = prd => ({ hpm: 8.5, hps: 18, offpeak: 13 })[prd] ?? (/^h\d+$/.test(prd) ? +prd.slice(1) + 0.5 : null),
  enPlace = (x, m) => !x.off && tDebut(x.du) <= Date.UTC(+m.slice(0, 4), m.slice(5) - 1, 15) && tFin(x.au) >= Date.UTC(+m.slice(0, 4), m.slice(5) - 1, 15),
  aHeure = (x, prd) => { const h = heureT(prd); return !x.h || h == null || (h >= x.h[0] && h < x.h[1]); },
  /* au moins un jour dans le mois */
  touche = (x, m) => tDebut(x.du) <= tFin(m) && tFin(x.au) >= tDebut(m),
  compteT = (s = S, prd = s.prd) => chantiers(s).filter(x => enPlace(x, s.mois) && aHeure(x, prd));
function changementsT(s, prd, sans) {
  const ouv = [], fer = [];
  chantiers(s).forEach(x => {
    const on = enPlace(x, s.mois) && aHeure(x, prd);
    if (x.inv ? !on : on && !(sans && !x.l15)) (x.a === 'ferme' ? fer : ouv).push(...x.b);
  });
  return [...ouv, ...fer]; /* les fermetures en dernier : elles l'emportent */
}
/* nom de la ville pour le moteur. Une ville datée est ajoutée à D.sim.situations quand on en a besoin */
const TSIT = new Map();
function sitM(s = S, prd = s.prd) {
  if (s.sit !== 'date') return s.sit;
  const act = changementsT(s, prd), ref = s.cmpT ? changementsT(s, prd, true) : act, k = JSON.stringify([ref, act]);
  if (!TSIT.has(k)) TSIT.set(k, 'date' + TSIT.size);
  const n = TSIT.get(k);
  D.sim.situations[n] ??= { ref, act };
  return n;
}
/* rues en travaux le mois choisi : l'outil n'y propose rien */
const ruesT = (s = S) => (s.sit === 'date' ? [...new Set(chantiers(s).filter(x => !x.l15 && enPlace(x, s.mois)).map(x => x.rue))] : []);
/* ----- mois proposés : de la première à la dernière date connue ----- */
function listeMois(s = S) {
  const l = chantiers(s).filter(x => !x.l15),
    d = D.travauxDepuis,
    fins = [...l.map(x => tIso(tFin(x.au)).slice(0, 7)), ...chantiers(s).filter(x => x.l15 && x.rue === 'Avenue de la République').map(x => tIso(tFin(x.au)).slice(0, 7)), TAUJ].sort(),
    o = [];
  const f = decaler(fins.at(-1), 1);
  for (let m = d < TAUJ ? d : TAUJ; m <= f && o.length < 120; m = decaler(m, 1)) o.push(m);
  if (s.mois && !o.includes(s.mois)) o.push(s.mois);
  return o.sort();
}
const TAUJ = (d => d.getFullYear() + '-' + T2(d.getMonth() + 1))(new Date());
/* ----- mots ----- */
const sitNom = (s, i = 0) => (s.sit !== 'date' ? SITS[s.sit][i] : [enMois(s.mois), 'La ville ' + enMois(s.mois), 'Travaux en place ce mois-là, selon leurs dates.', s.cmpT ? 'Sans ces travaux' : Maj(enMois(s.mois))][i]),
  quoiT = x => (x.a === 'ferme' ? 'Fermée aux voitures' : x.a === 'ab' || x.a === 'ba' ? 'Sens unique ' + dirT(...x.seg[0]) : x.a === 'sens' ? 'Sens inversé' : 'En impasse'),
  hT = h => Math.floor(h) + ' h' + (h % 1 ? ' ' + T2(Math.round((h % 1) * 60)) : ''),
  heuresT = x => (x.h ? `, de ${hT(x.h[0])} à ${hT(x.h[1])} les jours ouvrés` : ''),
  /* « du 19 octobre 2026 au 25 février 2028 », « d'octobre 2026 à décembre 2026 » */
  periodeT = x => (x.du.length === 10 ? 'du ' : /^(avril|août|octobre)/.test(jm(x.du)) ? "d'" : 'de ') + jm(x.du) + (x.au.length === 10 ? ' au ' : ' à ') + jm(x.au);
/* sens imposé par des travaux en place, pour la fiche de la rue */
const sensT = i => { const x = S.sit === 'date' && compteT().find(x => (x.a === 'ab' || x.a === 'ba') && x.seg.some(([j]) => j === i)); return x ? quoiT(x).toLowerCase() + ' pendant les travaux' : ''; };
Object.defineProperties(SITS.date, Object.fromEntries([0, 1, 2, 3].map(i => [i, { get: () => sitNom({ ...S, sit: 'date', mois: S.mois || TAUJ }, i) }])));
/* la ville montrée sur la carte : celle qu'on prépare, pour voir les travaux dès qu'on change de mois */
const vueT = () => { const b = brou(); return b.sit === 'date' ? b : S; };
/* ----- menu « Ville et heure » ----- */
let TAFF = false;
const ligneT = (x, m) => {
  const c = enPlace(x, m), f = tFin(x.au) < Date.UTC(+m.slice(0, 4), m.slice(5) - 1, 15);
  return `<li><button class="lk" data-k="tgo:${x.id}">${esc(x.rue)}</button> ${esc(quoiT(x).toLowerCase() + heuresT(x))}, ${esc(periodeT(x))}.${x.off ? ' <b>Non compté.</b>' : c ? '' : ` <b>Pas compté ce mois-ci</b> : ${f ? 'fini avant le 15' : 'commence après le 15'}.`}</li>`;
};
const champT = x =>
  `<fieldset class="tch${x.off ? ' non' : ''}"><legend>${esc(x.rue)}</legend><p>${esc(quoiT(x) + heuresT(x))}. ${esc(x.quoi)}.${x.source ? ` <a href="${esc(x.source)}" target="_blank" rel="noopener">Source</a>` : ''}</p>${x.note && !x.l15 ? `<p>${esc(x.note)}</p>` : ''}
 <label>Début <input type="date" data-tdu="${x.id}" value="${tIso(tDebut(x.du))}"></label><label>Fin <input type="date" data-tau="${x.id}" value="${tIso(tFin(x.au))}"></label>
 <span class="tb">${x.ajout ? `<button class="lk" data-k="tx:${x.id}">Retirer ce chantier</button>` : `<button class="lk" data-k="toff:${x.id}">${x.off ? 'Compter ce chantier' : 'Ne pas compter'}</button>${x.mod ? ` <button class="lk" data-k="tx:${x.id}">Remettre les dates d'origine</button>` : ''}`}</span></fieldset>`;
function menuMois(b) {
  TAFF = $('taff')?.open ?? TAFF; /* le bloc reste ouvert même si le menu est redessiné juste après le clic */
  const L = listeMois(b), i = L.indexOf(b.mois), T = chantiers(b), ici = T.filter(x => !x.l15 && touche(x, b.mois)),
    l15 = T.filter(x => x.l15 && enPlace(x, b.mois)), rep = l15.some(x => x.rue === 'Avenue de la République'),
    n = m => T.filter(x => !x.l15 && enPlace(x, m)).length,
    nc = ici.filter(x => enPlace(x, b.mois) && !aHeure(x, b.prd));
  return `<div class="trv"><div class="tmo"><button data-k="tm:-1" aria-label="Mois précédent" ${i > 0 ? '' : 'disabled'}>‹</button><select data-tmois aria-label="Mois">${L.map(m => `<option value="${m}" ${m === b.mois ? 'selected' : ''}>${Maj(nomMois(m))}${n(m) ? ` (${plur(n(m), 'chantier', 'chantiers')})` : ''}</option>`).join('')}</select><button data-k="tm:1" aria-label="Mois suivant" ${i < L.length - 1 ? '' : 'disabled'}>›</button></div>
 <ul>${ici.map(x => ligneT(x, b.mois)).join('') || '<li>Aucun chantier daté ce mois-là, en dehors de la ligne 15.</li>'}<li>${l15.length ? `Ligne 15 : ${plur(l15.length, 'rue touchée', 'rues touchées')}. ${rep ? "La traversée de l'avenue de la République est fermée." : "La traversée de l'avenue de la République est rouverte, une voie dans chaque sens, comme annoncé pour l'automne 2027."}` : 'Ligne 15 : plus de rue touchée.'}</li></ul>
 ${nc.length ? `<p><b>Ouvertes à l'heure choisie :</b> ${esc(nc.map(x => x.rue).join(', '))}.</p>` : ''}
 <p>Un chantier compte s'il est en place le 15 du mois.</p>
 ${opt(!!b.cmpT, 'Voir ce que ces travaux changent', "Compare à la même ville sans ces chantiers. Celui de la ligne 15 reste des deux côtés.", 'tcmp', 'box')}
 <details class="aff" id="taff" ${TAFF ? 'open' : ''}><summary>Changer les dates, ajouter un chantier</summary><p>Vos changements restent dans votre scénario et dans son lien. Pour ajouter un chantier, touchez une rue sur la carte, puis « Ajouter des travaux datés ».</p>${T.filter(x => !x.l15).sort((p, q) => tFin(q.au) - tFin(p.au)).map(champT).join('')}<h3>Chantier de la ligne 15</h3>${T.filter(x => x.l15).map(champT).join('')}</details></div>`;
}
function rafraichirT() {
  if (mopen === 'ctx') {
    const y = $('menu').scrollTop;
    menu('ctx');
    $('menu').scrollTop = y;
  }
  draw();
  if (S.sel != null) card();
}
const modT = (x, id, o) => {
  x.trv = { ...x.trv };
  const v = { ...x.trv[id], ...o };
  if (id[0] !== 'n') {
    const z = TRV0.find(t => t.id === id);
    if (!v.off) delete v.off;
    if (v.du === z.du || v.du === tIso(tDebut(z.du))) delete v.du;
    if (v.au === z.au || v.au === tIso(tFin(z.au))) delete v.au;
  }
  if (Object.keys(v).length) x.trv[id] = v;
  else delete x.trv[id];
};
/* boutons du menu : rend vrai si c'était pour nous */
function clicT(k, v) {
  if (k === 'tm') reglage(x => { const L = listeMois(x); x.mois = L[Math.max(0, Math.min(L.length - 1, L.indexOf(x.mois) + +v))]; });
  else if (k === 'tcmp') reglage(x => (x.cmpT = !x.cmpT));
  else if (k === 'toff') reglage(x => modT(x, v, { off: !x.trv?.[v]?.off }));
  else if (k === 'tx') reglage(x => { x.trv = { ...x.trv }; delete x.trv[v]; });
  else if (k === 'tgo') {
    const c = chantiers(brou()).find(x => x.id === v);
    shut();
    map.fitBounds(L.latLngBounds(c.seg.flatMap(([i]) => C[i].coords)), { padding: [90, 90], maxZoom: 17 });
    return true;
  } else return false;
  rafraichirT();
  return true;
}
function dateChangee(t) {
  const id = t.dataset.tdu || t.dataset.tau;
  if (!tDate(t.value)) return rafraichirT();
  const c = chantiers(brou()).find(x => x.id === id), du = t.dataset.tdu ? t.value : c.du, au = t.dataset.tau ? t.value : c.au;
  if (tDebut(du) > tFin(au)) {
    toast('La fin doit venir après le début. La date n\'a pas été changée.', false);
    return rafraichirT();
  }
  reglage(x => { modT(x, id, t.dataset.tdu ? { du } : { au }); });
  rafraichirT();
}
$('menu').addEventListener('change', e => {
  const t = e.target;
  if (t.dataset.tmois != null) {
    reglage(x => (x.mois = t.value));
    rafraichirT();
    $('menu').querySelector('[data-tmois]')?.focus({ preventScroll: true });
  } else if (t.dataset.tdu || t.dataset.tau) dateChangee(t);
});
$('menu').addEventListener('toggle', e => { if (e.target.id === 'taff') TAFF = e.target.open; }, true);
/* ----- fiche d'une rue ----- */
function carteT(i) {
  const s = vueT(), d = s.sit === 'date', l = chantiers(s).filter(x => x.seg.some(([j]) => j === i) && (d || !x.l15)),
    b = brou(), id = 'n' + C[i].id, n = b.trv?.[id];
  return (
    l.map(x => {
      const on = d && enPlace(x, s.mois);
      return `<div class="warn"><b>${esc(x.quoi)}.</b> ${esc(quoiT(x) + heuresT(x))}, ${esc(periodeT(x))}.${d ? (on ? (aHeure(x, s.prd) ? '' : " Ouverte à l'heure choisie.") : ` Pas en place ${esc(enMois(s.mois))}.`) : ' Pas compté ici.'}${x.source ? ` <a href="${esc(x.source)}" target="_blank" rel="noopener" style="color:var(--link)">Source</a>` : ''}${d ? '' : ` <button class="lk" data-t="voir:${x.id}">Voir la ville pendant ces travaux</button>`}</div>`;
    }).join('') +
    (n
      ? `<div class="tch"><p><b>Vos travaux datés ici</b></p><div class="seg">${[['ferme', 'Fermée'], ['ab', 'Sens unique ' + dirT(i, 'ab')], ['ba', 'Sens unique ' + dirT(i, 'ba')]].map(([k, t]) => `<button data-t="a:${k}" aria-pressed="${n.a === k}">${t}</button>`).join('')}</div><label>Début <input type="date" data-tdu="${id}" value="${n.du}"></label><label>Fin <input type="date" data-tau="${id}" value="${n.au}"></label><button class="lk" data-t="x">Retirer ces travaux</button></div>`
      : '')
  );
}
const ajoutT = i => (brou().trv?.['n' + C[i].id] ? '' : `<button class="lk tadd" data-t="add">Ajouter des travaux datés</button>`);
function clicCarteT(t) {
  if (!t.dataset.t) return false;
  const [k, v] = t.dataset.t.split(':'), id = 'n' + C[S.sel].id;
  const villeT = x => { x.sit = 'date'; x.mois ??= TAUJ; };
  if (k === 'add') {
    reglage(x => {
      villeT(x);
      x.trv = { ...x.trv, [id]: { a: 'ferme', du: x.mois + '-01', au: tIso(tFin(decaler(x.mois, 2))) } };
    });
    toast('Travaux ajoutés à votre scénario. Réglez les dates, puis lancez le calcul.', false);
  } else if (k === 'a') reglage(x => (x.trv = { ...x.trv, [id]: { ...x.trv[id], a: v } }));
  else if (k === 'x') reglage(x => { x.trv = { ...x.trv }; delete x.trv[id]; });
  else if (k === 'voir') {
    const c = chantiers(brou()).find(x => x.id === v);
    reglage(x => {
      villeT(x);
      if (!enPlace(c, x.mois)) x.mois = listeMois(x).find(m => enPlace(c, m)) || x.mois;
    });
    toast(`Ville de départ : ${enMois(brou().mois)}. Lancez le calcul.`, false);
  }
  rafraichirT();
  return true;
}
$('card').addEventListener('change', e => { if (e.target.dataset.tdu || e.target.dataset.tau) dateChangee(e.target); });
/* ----- lien de partage ----- */
function lienT(p) {
  if (S.sit !== 'date') return;
  p.set('mois', S.mois);
  if (S.cmpT) p.set('sans', 1);
  const l = Object.entries(S.trv || {});
  if (l.length) p.set('travaux', l.map(([id, x]) => [id, x.a || '', x.du || '', x.au || '', x.off ? 1 : ''].join('.')).join('~'));
}
function lireT(g, s) {
  if (s.sit !== 'date') return 0;
  let perdu = 0;
  s.mois = tMois(g('mois')) ? g('mois') : TAUJ;
  s.cmpT = g('sans') === '1';
  s.trv = {};
  for (const x of (g('travaux') || '').split('~').filter(Boolean).slice(0, 100)) {
    const [id, a, du, au, off] = x.split('.'), z = TRV0.find(t => t.id === id), n = id[0] === 'n' && Object.hasOwn(idx, id.slice(1)) && ['ferme', 'ab', 'ba'].includes(a),
      D1 = du || z?.du, D2 = au || z?.au;
    if ((!z && !n) || !tDate(D1) || !tDate(D2) || tDebut(D1) > tFin(D2)) { perdu++; continue; }
    s.trv[id] = { ...(z ? {} : { a }), ...(du ? { du } : {}), ...(au ? { au } : {}), ...(off === '1' ? { off: true } : {}) };
  }
  return perdu;
}
