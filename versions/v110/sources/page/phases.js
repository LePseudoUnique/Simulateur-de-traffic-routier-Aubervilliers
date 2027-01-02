/* ---------- réaliser le plan en plusieurs phases (v110) ----------
   Une phase = des changements posés ensemble, avant de passer aux suivants. La carte montre la ville après chaque phase.
   Ne pas confondre avec les deux parties du bandeau (votre scénario, ce que l'outil suggère).
   Un élément = ce qui se pose ensemble : une rue, les filtres d'un même quartier, le 20 km/h, une rue modifiée à la main. Ajouter un type d'élément : une ligne dans phEls() et une dans phS().
   Les projets (République, ligne 15) et les travaux ne sont pas des phases : ils comptent dès la phase 1.
   PHD = D.phases (phases_calcul.js) : ordres et effets sur 5 tirages des 12 rues du plan, à l'heure de pointe. Pour tout autre plan, l'outil cherche l'ordre dans la page (../phases_ordre.js).
   PH = { n: nombre de phases, k: phase affichée (0 = avant), prio, els, rep: { élément: phase } ou null pendant la recherche, S0: le plan entier, fin: ses effets }.
   Pendant les phases, S contient les changements déjà posés : carte, légende, fiches et impression suivent sans code à part. Le plan entier revient à la fermeture. */
const PHD = D.phases || null,
  PHC = ['sc', 'eq', 'dose', 'rules', 'prop', 'mel', 'plan', 'rep', 'l15'],
  PRIO = {
    vois: ['Ménager les rues voisines', "C'est l'ordre qui charge le moins les autres rues entre deux phases, parmi ceux que l'outil a comparés.", 'Rues voisines'],
    tot: ['Baisser le transit plus tôt', "C'est un ordre où le transit baisse dès les premières phases. Parmi les ordres qui font presque aussi bien, l'outil garde celui qui charge le moins les autres rues. En échange, elles sont souvent plus chargées entre deux phases qu'avec l'autre priorité.", 'Transit'],
  };
let PH = null,
  PHL = null; /* phases demandées par un lien, ouvertes après le premier calcul */
const PHM = { cle: '', memo: new Map(), o: {} }; /* ce qui est déjà cherché pour le même plan */
const phPick = o => Object.fromEntries(PHC.map(k => [k, o[k]]));
function phEls(s = S) {
  const q = {};
  melF(s.mel).forEach(f => (q[f.k != null ? 'q' + f.k : melCle(f)] ??= []).push(f));
  return [
    ...s.prop.map(p => ({ id: 'p' + p.n, nom: p.n, quoi: 'Sens unique ' + sensP(p), sg: () => sign('oneway', 24, { direction: dirsP(p)[0] }) })),
    ...Object.entries(q).map(([id, l]) => ({ id, nom: l.length > 1 ? `${l.length} filtres modaux` : nomF(l[0]), quoi: l.length > 1 ? 'À poser ensemble : ' + tri(l.map(f => f.n.replace('(sans nom)', 'voie sans nom'))).join(', ') : 'Filtre modal', sg: () => sign('filter', 24, {}) })),
    ...(melV(s.mel) ? [{ id: 'v', nom: '20 km/h', quoi: V20N[melV(s.mel)].replace('20 km/h ', '').replace(/^p/, 'P'), sg: () => sign('calm20', 24, {}) }] : []),
    ...s.rules.map(r => ({ id: 'r' + r.key, nom: r.nom === '(sans nom)' ? 'Voie sans nom' : r.nom, quoi: ACT[r.action] + (r.action === 'oneway' ? ' ' + DIR[r.direction] : ''), sg: () => sign(r.action, 24, r) })),
  ];
}
/* un plan d'au moins deux éléments, calculé et affiché. Les anciens plans à filtres et les carrefours à tourner obligatoire ne se découpent pas */
const phPossible = () =>
  !!B && !busy && !PR && !JO && !RC && !enAttente() && (S.sc === 6 || (S.sc === 1 && !VA().interdits?.length) || (!S.sc && !S.prop.length)) && S.sit !== 'chantier' && phEls().length > 1;
/* les 12 rues publiées, dans la situation où les 5 tirages ont été calculés */
const phPublie = () => !!PHD && S.sc === 1 && cas() === '1' && S.sit === 'aujourdhui' && S.prd === 'peak' && !S.rules.length && !S.mel.length && !S.laisse.length;
const phIds = k => PH.els.filter(e => PH.rep && PH.rep[e.id] <= k).map(e => e.id),
  phDe = k => PH.els.filter(e => PH.rep?.[e.id] === k);
/* les changements en place après la phase k. dans(id) = l'élément est posé, neuf(id) = posé pendant cette phase */
function phEtatS(dans, neuf = () => false, rien = false) {
  const s = PH.S0,
    fid = f => (f.k != null ? 'q' + f.k : melCle(f)),
    prop = s.prop.filter(p => dans('p' + p.n)).map(p => ({ ...p, k: neuf('p' + p.n) })),
    mel = s.mel.filter(m => dans(m.t === 'f' ? fid(m) : 'v')).map(m => ({ ...m, g: neuf(m.t === 'f' ? fid(m) : 'v') })),
    rules = s.rules.filter(r => dans('r' + r.key)),
    tout = prop.length === s.prop.length && mel.length === s.mel.length && rules.length === s.rules.length;
  if (tout) return { ...s, prop, mel };
  const o = { ...s, eq: false, plan: null, prop, mel, rules, ...(rien ? { rep: false, l15: false } : {}) };
  if (!prop.length && !mel.length) return { ...o, sc: 0, dose: null };
  const x = planListe(sitM(), prop, mel);
  return { ...o, sc: 6, dose: { niv: -1, su: prop.length, fi: 0, v20: x.v, ...x } };
}
function phS(k) {
  const c = k + '|' + PH.els.map(e => PH.rep[e.id]).join('');
  if (!PH.c.has(c)) {
    const s = phEtatS(id => PH.rep[id] <= k, id => PH.rep[id] === k, !k);
    PH.c.set(c, { s, d: demande({ ...S, ...s }) });
  }
  return PH.c.get(c);
}
/* f() avec le plan entier à la place de la phase affichée */
function phEntier(f) {
  if (!PH || PH.entier) return f();
  const a = phPick(S);
  Object.assign(S, PH.S0);
  PH.entier = true;
  try {
    return f();
  } finally {
    Object.assign(S, a);
    if (PH) PH.entier = false;
  }
}
/* effets de la phase k : ceux du résumé pour le plan entier, sinon 5 tirages calculés d'avance, sinon un calcul de la page, sinon null */
function phEtat(k) {
  if (k === PH.n || phIds(k).length === PH.els.length) return PH.fin;
  const x = PH.pub && PHD.etats[phIds(k).map(i => i.slice(1)).sort().join('|')];
  if (x) return { ...Object.fromEntries(['q', 'loc', 'vcom', 'int'].map(q => [q, effet(...x[q], PHD.n)])), plus: x.plus, moins: x.moins, n: PHD.n };
  const m = RESU.get(JSON.stringify(phS(k).d));
  if (!m || m.err) return null;
  const c = calc(m.b),
    g = (q, v) => effet(v, mediane(pourMarge(IN[per()]).map(z => z[q][1])), 1, 1),
    f = ref => i => (ref ? m.b.refS0 : m.b.ev).segFlow[i] * m.b.ev.scaleMult;
  return { q: g('q', c.dQ), vcom: g('vcom', c.dV), loc: g('loc', ecartP(kmPetites(m.b), kmPetites(m.b, 1))), int: g('int', c.dT[3]), ...RUES.bilan(LR, [{ r: RUES.moyennes(LR, f(1)), a: RUES.moyennes(LR, f(0)) }]), n: 1 };
}
/* rues chargées après la phase k, mais plus dans le plan complet */
function phPassage(k) {
  const x = phEtat(k);
  return !x || !k || x === PH.fin ? [] : x.plus.filter(r => !PH.fin.plus.some(z => z[0] === r[0]));
}
/* à surveiller : une gêne de passage, ou un transit qui augmente */
const phRisque = k => phPassage(k).length > 0 || phEtat(k)?.q.s > 0;
const phPct = e => `<b class="${e.s < 0 ? 'dn' : e.s > 0 ? 'up' : ''}">${e.s ? pct(e.m) : 'pas net'}</b>`;
const phOrd = () => (PH.pub ? PHD.ordres[PH.prio][PH.n].map(l => l.map(n => 'p' + n)) : PHM.cle === PH.cle ? PHM.o[PH.prio + PH.n] : null) || null,
  phModifie = () => !phOrd()?.every((l, i) => l.every(id => PH.rep[id] === i + 1));
const phNb = k => plur(phDe(k).length, 'changement', 'changements');
function phBarre() {
  if (!PH) return;
  const o = phOrd(),
    gr = (t, c, l) => `<b>${t}</b> <span class="pick" role="group" aria-label="${t}">${l.map(([v, x, a, dit]) => `<button data-${c}="${v}" aria-pressed="${a}"${dit && dit !== x ? ` aria-label="${dit}"` : ''}>${x}</button>`).join('')}</span>`;
  $('phh').innerHTML =
    gr('Nombre de phases', 'pn', [2, 3, 4].filter(n => n <= PH.els.length).map(n => [n, n, n === PH.n])) +
    gr('Priorité', 'pp', Object.entries(PRIO).map(([k, x]) => [k, innerWidth > 640 ? x[0] : x[2], k === PH.prio, x[0]])) +
    (PH.rep && phModifie() ? `<span class="phe">${o ? 'Ordre modifié par vous.' : 'Ordre choisi à la main.'} <button class="lk" data-praz>${o ? "Revenir à l'ordre conseillé" : "Chercher l'ordre conseillé"}</button></span>` : '');
  if (!PH.rep) {
    $('phf').innerHTML = PH.ko
      ? `<p class="phc">La recherche a échoué : ${esc(PH.ko)} <button class="lk" data-praz>Réessayer</button></p>`
      : `<div class="phc" role="status"><b>L'outil compare les ordres possibles</b> <span class="pcp">${Math.floor(PH.p * 100)} %</span><progress max="1" value="${PH.p}" aria-label="Avancement"></progress><span>Il recalcule la ville avec chaque changement seul, puis avec les meilleurs ordres.</span></div>`;
    $('phn').textContent = 'En attendant, la carte montre le plan complet.';
    return;
  }
  $('phf').innerHTML = Array.from({ length: PH.n + 1 }, (_, k) => {
    const x = k ? phEtat(k) : null;
    return `<button data-ph="${k}" aria-current="${k === PH.k ? 'step' : 'false'}" class="${k < PH.k ? 'fait' : ''}"><i>${k || ''}</i><span><b>${k ? `Phase ${k}${k === PH.n ? '<em>, plan complet</em>' : ''}` : 'Avant'}</b>${k ? `<small class="nbr">${phNb(k)}</small>` : ''}<small>${k ? (x ? `Transit ${phPct(x.q)}` : 'Calcul en cours…') : 'Point de comparaison'}</small>${k && phRisque(k) ? '<small class="ris">À surveiller</small>' : ''}</span></button>`;
  }).join('');
  const un = Array.from({ length: PH.n - 1 }, (_, i) => phEtat(i + 1)).some(x => x?.n === 1);
  $('phn').textContent = `Transit dans les rues de quartier, comparé à la ville avant le plan, ${PRD[S.prd]?.[0] || ''}. ${PH.fin.n < 2 ? 'Calculs faits sur un seul tirage : ce sont des ordres de grandeur.' : un ? 'Les phases intermédiaires sont calculées sur un seul tirage : elles sont moins sûres que le plan complet.' : `Moyenne de ${PH.fin.n} tirages.`}${PH.S0.rep || PH.S0.l15 ? ' Les projets ajoutés comptent dès la phase 1.' : ''} Les travaux eux-mêmes (rues barrées, durée) ne sont pas comptés.`;
}
/* colonne de droite : la phase affichée */
function phReponse() {
  const k = PH.k,
    say = (a, b) => ($('say').innerHTML = `${a} <small>${b}</small>`),
    nom = e => esc(e.nom) + (e.nom.startsWith('20') ? ' ' + esc(e.quoi.toLowerCase()) : '');
  if (!PH.rep) {
    say('Quel ordre choisir ?', 'calcul en cours');
    $('res').innerHTML = `<div class="phr"><h3>${PRIO[PH.prio][0]}</h3><p>L'outil cherche dans quel ordre poser les ${PH.els.length} changements du plan, en ${PH.n} phases.</p><p>La recherche dure souvent moins d'une minute sur un ordinateur, plus longtemps sur un téléphone.</p></div>`;
    return;
  }
  const x = k ? phEtat(k) : null,
    f = PH.fin,
    sel = e => `<select data-pr="${esc(e.id)}" aria-label="Phase de ${esc(e.nom)}">${Array.from({ length: PH.n }, (_, i) => `<option value="${i + 1}" ${PH.rep[e.id] === i + 1 ? 'selected' : ''}>Phase ${i + 1}</option>`).join('')}</select>`,
    lg = e => `<li><span class="sg">${e.sg()}</span><span>${esc(e.nom)}<small>${esc(e.quoi)}</small></span>${sel(e)}</li>`;
  if (!k) {
    say('Avant la première phase', 'rien n\'est encore modifié');
    $('res').innerHTML = `<div class="phr"><h3>${phModifie() ? 'Votre ordre' : 'Pourquoi cet ordre ?'}</h3><p>${phModifie() ? 'Vous avez choisi cet ordre à la main.' : PRIO[PH.prio][1]}</p><p>${phModifie() ? '' : 'Chaque phase compte à peu près le même nombre de changements. '}Vous pouvez déplacer un changement d'une phase à l'autre : l'outil refait le calcul.</p></div><div class="phr">${Array.from({ length: PH.n }, (_, i) => `<h3>Phase ${i + 1}</h3><p>${phDe(i + 1).map(nom).join(', ') || 'Aucun changement.'}</p>`).join('')}<button class="lk" data-det="pha">Comment l'outil choisit</button></div>`;
    return;
  }
  say(`Après la phase ${k}`, k === PH.n ? 'le plan est complet' : `${phIds(k).length} changements en place sur ${PH.els.length}`);
  const rues = `<div class="phr"><h3>À modifier pendant cette phase</h3>${phDe(k).length ? `<ul class="phl">${phDe(k).map(lg).join('')}</ul>` : '<p>Aucun changement dans cette phase.</p>'}</div>`;
  if (!x) {
    $('res').innerHTML = rues + '<div class="phr"><p>Calcul de la ville en cours…</p></div>';
    return;
  }
  const g = [
      [x.q, 'transit dans les rues de quartier'],
      [x.loc, 'voitures dans les petites rues'],
      [x.vcom, 'voitures dans la ville'],
      [x.int, 'durée des trajets en voiture dans la ville'],
    ],
    bon = g.filter(([e]) => e.s < 0).map(([e, t]) => [pct(e.m), t]),
    mau = g.filter(([e]) => e.s > 0),
    suite = Array.from({ length: PH.n - k }, (_, i) => k + 1 + i),
    fini = n => (suite.every(phEtat) ? suite.find(j => !phEtat(j).plus.some(z => z[0] === n)) : 0),
    pas = phPassage(k),
    reste = x.plus.filter(r => !pas.some(z => z[0] === r[0])),
    lr = (r, t) => `<li><button class="lk" data-rue="${r[4]}">${esc(r[0])}</button><span>de ${nf(r[1])} à ${nf(r[2])} voitures par heure</span><em>${t}</em></li>`;
  $('res').innerHTML =
    rues +
    `<div class="phr">${gainsHtml(bon, true)}${x.moins.length ? `<p class="phm">${x.moins.length > 1 ? 'Rues nettement plus calmes' : 'Rue nettement plus calme'} : ${x.moins.map(r => esc(r[0])).join(', ')}.</p>` : ''}</div>` +
    `<div class="phr deg"><h3>Ce qui se dégrade</h3>${mau.length ? `<ul class="phd">${mau.map(([e, t]) => `<li><b class="up">${pct(e.m)}</b> ${t}</li>`).join('')}</ul>` : ''}${
      x.plus.length
        ? `<ul class="phd">${pas.map(r => lr(r, fini(r[0]) ? `Gêne de passage : se calme à la phase ${fini(r[0])}` : 'Gêne de passage : plus chargée que dans le plan complet')).join('')}${reste.map(r => lr(r, x === f ? '' : `Reste plus chargée dans le plan complet : ${nf(f.plus.find(z => z[0] === r[0])[2])} voitures par heure`)).join('')}</ul>`
        : mau.length
          ? ''
          : '<p>Aucune dégradation nette.</p>'
    }</div>`;
}
/* ----- recherche de l'ordre, dans des fils à part : mêmes tirages et même calcul rapide que « Repenser les rues » ----- */
let PHF = null;
function phStop() {
  PHF?.forEach(w => w.terminate());
  PHF = null;
}
async function phChercher() {
  const moi = PH,
    p = PH.prio,
    n = PH.n,
    o = PHM.cle === PH.cle && PHM.o[p + n];
  phStop();
  PH.ko = '';
  if (PH.pub || o) return phOrdre();
  if (PHM.cle !== PH.cle) Object.assign(PHM, { cle: PH.cle, memo: new Map(), o: {} });
  Object.assign(PH, { rep: null, p: 0, k: n });
  Object.assign(S, PH.S0);
  phVoir();
  const els = PH.els,
    tir = [{}, ...D.tir.app].slice(0, 4),
    W = Math.max(1, Math.min(tir.length, navigator.hardwareConcurrency || 4)),
    url = URL.createObjectURL(new Blob([psrc], { type: 'text/javascript' })),
    ws = (PHF = Array.from({ length: W }, () => new Worker(url))),
    dem = (w, m) =>
      new Promise((ok, ko) => {
        w.onmessage = ({ data: d }) => (d.err ? ko(d.err) : ok(d.o));
        w.onerror = e => ko(e.message || 'erreur');
        w.postMessage(m);
      }),
    etat = m => {
      if (m === 'ref') return { ref: 1 };
      const l = new Set(m ? m.split(',').map(i => els[+i].id) : []),
        s = phEtatS(id => l.has(id)),
        x = planListe(sitM(), s.prop, s.mel);
      return { b: x.bSu, ctx: { regles: rmap(s.rules), rep: s.rep, parvis: s.rep, l15: s.l15, interdits: [], filtres: x.bFi, lent: x.lent } };
    },
    evalue = async l => {
      const R = (await Promise.all(ws.map(w => dem(w, { k: 'phases', l: l.map(etat) })))).flat();
      if (PHF !== ws) throw 0;
      return l.map((_, i) => ({ q: R.reduce((s, r) => s + r[i].q, 0) / R.length, f: LR.map((r, k) => R.reduce((s, x) => s + r.s.reduce((a, [c, g]) => a + x[i].f[c] * g, 0) / r.l, 0) / R.length) }));
    };
  try {
    await Promise.all(ws.map((w, i) => dem(w, { k: 'init', sim: SIMC, sit: sitM(), n: C.length, app: tir.filter((_, j) => j % W === i), test: [] })));
    const r = await PHASES.chercher({
      N: els.length,
      n,
      prio: p,
      W: LR.map(r => (C[r.i].struct ? 0 : r.l / 1000)),
      memo: PHM.memo,
      evalue,
      etape: a => {
        if (PH !== moi || PHF !== ws) return;
        PH.p = a;
        const e = $('phf').querySelector('progress');
        if (e) {
          e.value = a;
          $('phf').querySelector('.pcp').textContent = Math.floor(a * 100) + ' %';
        }
      },
    });
    if (PH !== moi || PHF !== ws) return;
    PHM.o[p + n] = r.ordre.map(l => l.map(i => els[i].id));
    phStop();
    phOrdre();
  } catch (e) {
    if (PH !== moi || PHF !== ws) return;
    phStop();
    PH.ko = String((e && e.message) || e);
    phBarre();
  } finally {
    URL.revokeObjectURL(url);
  }
}
function phOrdre() {
  PH.rep = Object.fromEntries(phOrd().flatMap((l, i) => l.map(x => [x, i + 1])));
  phAller(PH.vers ?? Math.min(PH.k, PH.n));
  PH.vers = null;
}
/* la ville avant les phases n'a rien à comparer : la carte passe au trafic, puis revient aux écarts */
function phVoir() {
  if (!changed() && S.lens === 'delta') {
    S.lens = 'trafic';
    PH.delta = true;
  } else if (changed() && PH.delta) {
    if (S.lens === 'trafic') S.lens = 'delta';
    PH.delta = false;
  }
  lens();
  phBarre();
  phReponse();
  run();
  if (S.sel != null) card();
}
/* la phase k à l'écran, les autres calculées ensuite sans attendre */
function phAller(k) {
  PH.k = k;
  Object.assign(S, phS(k).s);
  lienVieux();
  phVoir();
  prevus = Array.from({ length: PH.n }, (_, i) => phS(i + 1).d);
  lancer();
}
/* o = ouvrir ; l = { n, prio, k, rep } venu d'un lien */
function phases(o, l) {
  if (!!o === !!PH) return;
  if (o) {
    if (!phPossible()) return;
    const els = phEls(),
      x = effets(),
      r = rues();
    shut();
    closeCard();
    PH = { n: Math.min(3, els.length), k: 1, prio: 'vois', els, rep: null, S0: phPick(S), c: new Map(), pub: phPublie(), p: 0, ko: '', fin: { ...x, plus: r.plus, moins: r.moins, n: x.q.n } };
    PH.cle = JSON.stringify([demande(S), els.map(e => e.id)]);
    PH.vers = 1;
    S.rid = false;
  } else {
    phStop();
    if (PH.delta && S.lens === 'trafic') S.lens = 'delta';
    Object.assign(S, PH.S0);
    PH = null;
    prevus = [];
    lienVieux();
  }
  document.body.classList.toggle('phases', !!o);
  $('phases').hidden = !o;
  if (o) {
    if (S.lens !== 'trafic') S.lens = 'delta';
    phBarre(); /* la frise prend sa hauteur avant de recadrer la ville */
  }
  lens();
  map.invalidateSize({ animate: false });
  home();
  if (!o) {
    ask();
    alertes();
    run();
  } else if (l) {
    Object.assign(PH, { n: l.n, prio: l.prio, rep: Object.fromEntries(PH.els.map((e, i) => [e.id, l.rep[i]])), vers: null });
    phAller(l.k);
  } else phChercher();
  document.querySelector('footer').scrollTop = 0;
  (o ? $('phx') : $('b_ph'))?.focus({ preventScroll: true });
}
/* ----- lien de partage : nombre de phases, priorité, phase affichée, puis la phase de chaque élément ----- */
const phCode = () => (PH?.rep ? `${PH.n}${PH.prio[0]}${PH.k}.${PH.els.map(e => PH.rep[e.id]).join('')}` : '');
function phLire(t) {
  const m = /^([2-4])([vt])([0-4])\.([1-4]{2,300})$/.exec(t || '');
  return m && +m[3] <= +m[1] && [...m[4]].every(x => +x <= +m[1]) ? { n: +m[1], prio: m[2] === 't' ? 'tot' : 'vois', k: +m[3], rep: [...m[4]].map(Number) } : null;
}
function phLien() {
  if (!PHL || busy || !B || enAttente()) return;
  const l = PHL;
  PHL = null;
  if (phPossible() && phEls().length === l.rep.length && l.n <= l.rep.length) phases(true, l);
  else toast("Les phases de ce lien n'ont pas pu être reprises.", false);
}
/* ----- commandes ----- */
$('phx').onclick = () => phases(false);
$('phases').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b || !PH) return;
  const d = b.dataset;
  if (d.ph != null) {
    phAller(+d.ph);
    $('phf').querySelector(`[data-ph="${PH.k}"]`).focus({ preventScroll: true });
    document.querySelector('footer').scrollTop = 0;
  }
  if (d.pn || d.pp || 'praz' in d) {
    if ((d.pn && +d.pn === PH.n && PH.rep) || (d.pp && d.pp === PH.prio && PH.rep)) return;
    PH.vers ??= PH.rep ? PH.k : 1;
    if (d.pn) PH.n = +d.pn;
    if (d.pp) PH.prio = d.pp;
    PH.vers = Math.min(PH.vers, PH.n);
    phChercher();
    $('phh').querySelector(d.pn ? `[data-pn="${d.pn}"]` : d.pp ? `[data-pp="${d.pp}"]` : 'button')?.focus({ preventScroll: true });
  }
});
document.querySelector('footer').addEventListener('change', e => {
  const n = e.target.dataset.pr;
  if (!PH?.rep || !n) return;
  PH.rep[n] = +e.target.value;
  phAller(PH.k);
  toast(`${PH.els.find(x => x.id === n).nom} : déplacé en phase ${PH.rep[n]}.`, false);
});
document.querySelector('footer').addEventListener('click', e => {
  if (e.target.id === 'b_ph') phases(true);
});
/* le bandeau, la fiche d'une rue et les autres modes parlent du plan entier : les utiliser referme les phases */
const phFerme = () => PH && phases(false);
$('ask').addEventListener('click', phFerme, true);
$('card').addEventListener('click', e => PH && e.target.closest('[data-a],[data-d],[data-s],[data-p],[data-pp],[data-k]') && phases(false), true);
['m_jour', 'n_jour', 'm_rue', 'n_rue', 'm_traj', 'n_traj', 'm_dir', 'n_dir', 'b_pres'].forEach(i => $(i)?.addEventListener('click', phFerme, true));
/* ----- page « Phases » du détail ----- */
const phPane = () =>
  `<p class="tete">Un plan se pose rarement en une fois. L'outil peut le découper en 2, 3 ou 4 phases et recalculer toute la ville après chacune.</p>` +
  (phPossible() && !PH ? '<p><button class="btn" data-pho>Réaliser ce plan en plusieurs phases</button></p>' : '') +
  `<h2>Comment l'outil choisit l'ordre</h2><ol><li>Il calcule la ville avec chaque changement seul, puis avec le plan complet moins chaque changement.</li><li>En additionnant ces effets, il estime l'effet de très nombreux ordres.</li><li>Il calcule pour de vrai les 12 ordres les mieux estimés, sur 4 tirages.</li><li>Il en choisit un selon votre priorité.</li></ol>` +
  `<p>Pour les 12 rues de la pré-suggestion, nous avons vérifié cette méthode en calculant les 34 650 ordres possibles en 3 phases : pour « ménager les rues voisines », elle trouve bien le meilleur.</p>` +
  `<h2>Les deux priorités</h2><ul><li><b>${PRIO.vois[0]}</b> : on additionne, après chaque phase, les voitures en plus dans chaque rue, multipliées par la longueur de la rue. Les grands axes ne comptent pas, car c'est là que le trafic doit aller. L'ordre choisi est à moins de 10 % du plus faible total.</li><li><b>${PRIO.tot[0]}</b> : on regarde le transit dans les rues de quartier après chaque phase. L'ordre choisi est à moins de 1,5 point du meilleur en moyenne, et c'est celui qui charge le moins les autres rues.</li></ul><p>Ces deux règles et leurs seuils sont des choix de l'outil, pas des normes.</p>` +
  `<h2>« À surveiller »</h2><p>Une phase est signalée si le transit y augmente, ou si une rue y est nettement plus chargée qu'elle ne le sera dans le plan complet. C'est une gêne de passage : elle disparaît avec les phases suivantes.</p>` +
  `<h2>Ce que le calcul ne dit pas</h2><ul><li>La durée de chaque phase, son coût et les rues barrées pendant les travaux.</li><li>Les habitudes : le calcul suppose que les conducteurs ont déjà changé de trajet. Dans les faits, cela prend du temps.</li><li>Les filtres d'un même quartier restent ensemble, sinon un raccourci se rouvre.</li><li>L'ordre est toujours cherché à l'heure de pointe, même si vous regardez un autre moment. Les chiffres affichés, eux, sont ceux du moment choisi.</li></ul>`;
$('pane').addEventListener('click', e => {
  if (!e.target.closest('[data-pho]')) return;
  $('dlg').close();
  phases(true);
});
