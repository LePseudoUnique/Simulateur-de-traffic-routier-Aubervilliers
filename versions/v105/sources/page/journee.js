/* ---------- la journée en accéléré (v76, chiffres mis en avant : v78) ----------
   Un curseur fait défiler les heures. Pour chaque heure, le même modèle est calculé avec le niveau de trafic de l'heure (D.journee, calcul/profil_journee.csv).
   C'est un état moyen par heure. Ce n'est pas du temps réel, et on ne voit pas un bouchon se former minute par minute : l'essai n'était pas fiable à l'échelle de la ville (methode_journee.md).
   Les heures sont calculées hors du fil d'affichage, avec les rues modifiées, le plan et la situation choisis. Contrôles : sources/tests/journee.js et heures.js. */
const JR = {
  pas: 2.4 /* secondes par heure pendant la lecture */,
  ouvriers: Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 2) - 1, innerWidth <= 640 ? 3 : 4)) /* calculs en parallèle */,
  debut: 8,
}; /* heure montrée si les animations sont coupées */
const JH = D.journee.heures,
  JN = JH.map(x => x.h),
  jk = h => 'h' + h,
  jT = h => `de ${h} h à ${h + 1} h`,
  JC = { cle: null, m: new Map() };
JN.forEach(h => Object.defineProperty(PRD, jk(h), { value: [jT(h), Maj(jT(h)), ''] })); /* non énumérable : absent du menu des heures */
let JO = null;
/* deux heures de même niveau de trafic donnent le même résultat : un seul calcul */
const jNiv = h => JH.find(x => x.h === h).k,
  jMeme = h => JN.filter(x => jNiv(x) === jNiv(h) && sitM(S, jk(x)) === sitM(S, jk(h)));
const jCle = () => JSON.stringify({ ...demande(S), prd: 0, ...(S.sit === 'date' ? { sit: [S.mois, S.trv, S.cmpT], etat: 0 } : {}) }),
  jRep = () => matchMedia('(prefers-reduced-motion:reduce)').matches;
const jDuree = s => {
  s = Math.round(s / 5) * 5;
  return s < 60 ? s + ' s' : Math.floor(s / 60) + ' min' + (s % 60 ? ' ' + String(s % 60).padStart(2, '0') : '');
};
/* ----- effet heure par heure (v78) -----
   Plan publié : 5 tirages calculés d'avance (heures_tirages.js). Sinon : l'heure calculée en direct, un seul tirage.
   Une ligne par tirage : [transit de quartier km/h, voitures dans la ville /h, petites rues km/h, durée d'un trajet s, dont temps perdu s] */
const JM = { q: 0, vcom: 1, loc: 2, int: 3, att: 4 };
function jLignes(h) {
  const x = HT?.sit[S.sit],
    c = changed() ? casPub() : S.niv === NV?.actif ? 'ref' : null,
    k = jNiv(h);
  if (x && c === 'ref') return { r: x.ref[k], a: x.ref[k] };
  if (x && c && x.cas[c]) return { r: x.ref[k], a: x.cas[c][k] };
  const m = JC.m.get(h);
  if (!m) return null;
  const f = (e, ref) => [e.vkmTrQuartiers, e.vehCommuneH, kmPetites(m.b, ref), e.times[3], Math.max(0, e.times[3] - e.timesVide[3])];
  return { r: [f(m.b.refS0, 1)], a: [f(m.b.ev)] };
}
/* moyenne, marge et sens d'un écart, à partir d'une paire de listes (une valeur par tirage) */
function jEcart(R, A, q, ks) {
  const n = R.length,
    moy = a => a.reduce((s, v) => s + v, 0) / n,
    p = R.map((v, i) => ecartP(A[i], v)),
    m = moy(p),
    sd = n > 1 ? Math.sqrt(p.reduce((s, v) => s + (v - m) ** 2, 0) / (n - 1)) : jMarge(q, ks);
  /* même arrondi que les résultats publiés (situations.js) : au centième */
  return { ...effet(+m.toFixed(2), +sd.toFixed(2), p.filter(v => Math.sign(v) === Math.sign(m)).length / n, n), av: moy(R), ap: moy(A) };
}
/* un seul tirage : marge habituelle des plans publiés, à ce niveau de trafic ou sur la journée */
function jMarge(q, ks) {
  const x = HT?.sit[S.sit];
  if (!x) return q === 'att' ? Infinity : mediane(pourMarge(IN.pk).map(c => c[q]?.[1]));
  const som = (T, t) => ks.reduce((s, k) => s + T[k][t][JM[q]], 0);
  return mediane(
    pourMarge(x.cas).map(c => {
      const p = Array.from({ length: HT.n }, (_, t) => ecartP(som(c, t), som(x.ref, t))),
        m = p.reduce((a, b) => a + b, 0) / HT.n;
      return Math.sqrt(p.reduce((a, b) => a + (b - m) ** 2, 0) / (HT.n - 1));
    }),
  );
}
const jEffet = (h, q) => {
  const l = jLignes(h);
  return l && jEcart(l.r.map(x => x[JM[q]]), l.a.map(x => x[JM[q]]), q, [jNiv(h)]);
};
/* de 6 h à 22 h : somme des heures, tirage par tirage */
function jJour(q) {
  const L = JN.map(jLignes);
  if (L.some(l => !l)) return null;
  const som = c => L[0].r.map((_, t) => L.reduce((s, l) => s + l[c][t][JM[q]], 0));
  return jEcart(som('r'), som('a'), q, JN.map(jNiv));
}
const jRond = x => {
  const p = 10 ** Math.max(0, Math.floor(Math.log10(Math.abs(x) || 1)) - 1);
  return nf(Math.round(Math.abs(x) / p) * p);
};
/* ----- calcul ----- */
function jOuvrier() {
  const w = ouvrier(false);
  w.libre = true;
  w.h = null;
  w.onerror = e => {
    if (JO) ((JO.err = e.message || 'erreur inconnue'), jBarre());
  };
  w.onmessage = ({ data: m }) => {
    w.libre = true;
    if (!m.err) noterRef(w.d, m);
    const h = w.h,
      ok = JO && w.cle === JC.cle;
    w.h = null;
    if (!JO) return;
    if (ok) {
      if (m.err) JO.err = m.err;
      else {
        jMeme(h).forEach(x => JC.m.set(x, m));
        if (jMeme(h).includes(JO.h)) recevoir(m);
        else if (JC.m.has(JO.h) && ((S.lens === 'trafic' && echT(m.b) > scale) || (S.lens === 'delta' && echD(m.b) > scale)))
          draw(); /* nouvelle échelle commune */
      }
      jBarre();
      if (!jLignes(JO.h) || JC.m.size === JN.length) $('say').innerHTML = jPhrase();
    }
    jSuite();
  };
  return w;
}
/* l'heure affichée d'abord, puis la plus chargée (elle fixe l'échelle des couleurs), puis les suivantes dans l'ordre */
function jSuite() {
  if (!JO || !AX || JO.err) return;
  const max = JH.reduce((a, x) => (x.k > a.k ? x : a)).h,
    i = JN.indexOf(JO.h),
    file = [JO.h, max, ...JN.slice(i), ...JN.slice(0, i)];
  for (const w of JO.w) {
    if (!w.libre) continue;
    const h = file.find(x => !JC.m.has(x) && !JO.w.some(v => v.h != null && jMeme(v.h).includes(x) && v.cle === JC.cle));
    if (h == null) return;
    w.libre = false;
    w.h = h;
    w.cle = JC.cle;
    w.d = { ...demande({ ...S, prd: jk(h) }), prd: 'peak', k: jNiv(h) };
    w.postMessage(avecRef(w.d));
  }
}
/* appelé à la place du calcul normal tant que la journée est ouverte */
function jRun() {
  const c = jCle();
  if (c !== JC.cle) {
    JC.cle = c;
    JC.m.clear();
    JO.err = null;
  }
  const m = JC.m.get(JO.h);
  if (m) recevoir(m);
  else attente(true);
  jSuite();
  jBarre();
}
function jAller(h) {
  if (h === JO.h && JC.m.has(h)) return;
  JO.h = h;
  JO.t = 0;
  JO.passe = true;
  S.prd = jk(h);
  ask();
  if (JC.m.has(h)) recevoir(JC.m.get(h));
  else jRun();
  jBarre();
  jSuite();
}
/* ----- barre ----- */
function jBarre() {
  if (!JO) return;
  const n = JC.m.size,
    N = JN.length,
    on = changed(),
    E = JN.map(h => jEffet(h, 'q')),
    x = E[JN.indexOf(JO.h)],
    mx = Math.max(1, ...E.map(e => (e ? Math.max(e.av, e.ap) : 0))),
    fin = JO.h === JN.at(-1) && !JO.lit,
    km = v => nf(v) + ' km';
  /* une barre = le transit dans les rues de quartier. Le haut de la barre, en couleur, est ce qui est évité (ou ajouté) */
  $('jbars').innerHTML = JN.map((h, i) => {
    const e = E[i],
      hi = e ? Math.max(e.av, e.ap) : 0,
      d = e && on ? Math.abs(e.av - e.ap) : 0;
    return `<span data-h="${h}" class="${h === JO.h ? 'ici' : ''}" title="${jT(h)}${e ? ` : ${on ? `${km(e.av)} sans, ${km(e.ap)} avec` : km(e.ap)}` : ''}"><i style="height:${e ? Math.max(4, (100 * hi) / mx) : 0}%">${d ? `<u class="${e.s < 0 ? 'moins' : e.s > 0 ? 'plus' : 'flou'}" style="height:${(100 * d) / hi}%"></u>` : ''}</i><small>${h % 3 ? '' : h + ' h'}</small></span>`;
  }).join('');
  const r = $('jcur');
  r.value = JN.indexOf(JO.h);
  r.setAttribute('aria-valuetext', Maj(jT(JO.h)));
  $('jh').textContent = Maj(jT(JO.h));
  $('jv').innerHTML = JO.err
    ? 'Calcul interrompu : ' + esc(JO.err)
    : !x
      ? 'Calcul en cours…'
      : !on
        ? `<b>${km(x.ap)}</b> de transit par heure dans les rues de quartier`
        : x.s
          ? `<b>${pct(x.m)}</b> de transit dans les rues de quartier <span class="par">(${mar(x.sd)})</span>`
          : `Transit : effet pas net à cette heure <span class="par">(${pct(x.m)} ${mar(x.sd)})</span>`;
  /* téléphone : bilan court */
  const q = jJour('q');
  $('jb').innerHTML = !q
    ? ''
    : !on
      ? `De 6 h à 22 h : environ <b>${jRond(q.ap)} km</b> de transit.`
      : `De 6 h à 22 h : ${q.s ? `environ <b>${jRond(q.av - q.ap)} km</b> de transit ${q.s < 0 ? 'évités' : 'en plus'}` : 'effet pas net'} <span class="par">(${pct(q.m)} ${mar(q.sd)})</span>`;
  $('jleg').innerHTML = on
    ? `Barres : transit dans les rues de quartier. ${E.some(e => e?.s < 0) ? '<u class="moins"></u> évité ' : ''}${E.some(e => e?.s > 0) ? '<u class="plus"></u> ajouté ' : ''}${E.some(e => e && !e.s) ? '<u class="flou"></u> écart pas net ' : ''}`
    : 'Barres : transit dans les rues de quartier.';
  $('jn').textContent = x && x.n > 1 ? `Chiffres : moyenne de ${x.n} tirages. Carte : un tirage.` : 'Un seul tirage.';
  $('jlec').innerHTML =
    `<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path fill="currentColor" d="${JO.lit ? 'M3 2h4v14H3zM11 2h4v14h-4z' : 'M4 1.5l12 7.5-12 7.5z'}"/></svg><span>${JO.lit ? 'Pause' : fin ? 'Revoir' : 'Lire'}</span>`;
  $('jp').hidden = n === N || !!JO.err;
  $('jp').textContent = `${n} heures calculées sur ${N}.`;
}
/* phrase sous la carte : le bilan de la journée entière. Une baisse n'est annoncée que si elle est nette. */
function jPhrase() {
  const q = jJour('q'),
    v = jJour('vcom');
  if (!q) return 'Le bilan de la journée arrive quand toutes les heures sont calculées.';
  if (!changed()) return `De 6 h à 22 h, le transit parcourt environ <b>${jRond(q.ap)} km</b> dans les rues de quartier.`;
  const d = q.av - q.ap,
    vt = v.s < 0 ? `environ <b>${jRond(v.av - v.ap)}</b> trajets en voiture de moins dans la ville (${pct(v.m)} ${mar(v.sd)})` : '',
    t =
      q.s < 0
        ? `De 6 h à 22 h, environ <b>${jRond(d)} km</b> de transit évités dans les rues de quartier (${pct(q.m)} ${mar(q.sd)})${vt ? `, et ${vt}` : ''}.`
        : `${q.s > 0 ? `De 6 h à 22 h, le transit augmente dans les rues de quartier : environ <b>${jRond(d)} km</b> de plus (${pct(q.m)} ${mar(q.sd)}).` : `De 6 h à 22 h, l'effet sur le transit des rues de quartier n'est pas net (${pct(q.m)} ${mar(q.sd)}).`}${vt ? ` Il y aurait ${vt}.` : ''}`;
  const cq = effets().q;
  return `${t}${cq.alerte ? ` À l'heure de pointe, ${cq.ctl.n} autres tirages donnent ${pct(cq.ctl.m)} (${mar(cq.ctl.sd)}).` : ''} <button class="lk" data-det="jour">Heure par heure, avec les durées de trajet</button>`;
}
/* ----- lecture ----- */
function jTemps(t) {
  if (!JO?.lit) return;
  requestAnimationFrame(jTemps);
  const d = Math.min(0.1, (t - JO.pt) / 1000);
  JO.pt = t;
  if (document.hidden || $('dlg').open || !JC.m.has(JO.h) || JO.err) return;
  JO.t += d;
  if (JO.t < JR.pas) return;
  const i = JN.indexOf(JO.h);
  if (i === JN.length - 1) {
    jLire(false);
    return;
  }
  if (JC.m.has(JN[i + 1])) jAller(JN[i + 1]);
}
function jLire(o) {
  if (!JO || JO.lit === o) return;
  JO.lit = o;
  document.querySelector('footer').setAttribute('aria-live', o ? 'off' : 'polite');
  if (o) {
    if (JO.h === JN.at(-1)) jAller(JN[0]);
    JO.t = 0;
    JO.pt = performance.now();
    requestAnimationFrame(jTemps);
  }
  jBarre();
}
function journee(o) {
  if (!!o === !!JO) return;
  if (o) {
    if (PR) return;
    shut();
    pop(false);
    moiOuvrir(false);
    closeCard();
    const doux = !jRep();
    JO = { h: doux ? JN[0] : JR.debut, lit: false, t: 0, prd: S.prd, lens: S.lens, auto: null, rid: S.rid, w: [], err: null };
    /* l'heure de pointe déjà affichée est exactement le niveau 1 (tests/heures.js) : inutile de la recalculer */
    if (S.prd === 'peak' && B && !busy && JC.cle !== jCle()) {
      JC.cle = jCle();
      JC.m = new Map(JN.filter(h => jNiv(h) === 1 && sitM(S, jk(h)) === sitM(S, 'peak')).map(h => [h, { b: B, ctl: CTL, prj: PRJ }]));
    }
    S.prd = jk(JO.h);
    document.body.classList.add('jour');
    $('jour').hidden = false;
    /* v78 : avec un aménagement, la carte montre les rues qui gagnent ou perdent des voitures ; sinon, le trafic */
    if (!['delta', 'trafic', 'bou', 'com'].includes(S.lens)) {
      if (S.lens === 'orig') home();
      S.lens = JO.auto = changed() ? 'delta' : 'trafic';
      lens();
      labels();
      draw();
    }
    if (tel()) grand(true);
    for (let i = 0; i < JR.ouvriers; i++) JO.w.push(jOuvrier());
    map.invalidateSize({ animate: false });
    if (map.getZoom() <= map.getBoundsZoom(box) + 0.8) home();
    ask();
    run();
    jLire(doux);
    $('jlec').focus({ preventScroll: true });
  } else {
    const j = JO;
    JO = null;
    j.w.forEach(w => w.terminate());
    document.querySelector('footer').setAttribute('aria-live', 'polite');
    document.body.classList.remove('jour');
    $('jour').hidden = true;
    S.prd = PRD[j.prd] && !/^h\d/.test(j.prd) ? j.prd : 'peak';
    if (j.auto && S.lens === j.auto && !(S.rid && !RLENS.includes(j.lens)))
      S.lens = j.lens === 'orig' || (j.lens === 'delta' && !changed()) ? (changed() ? 'delta' : 'trafic') : j.lens;
    if (tel()) grand(false);
    map.invalidateSize({ animate: false });
    ask();
    lens();
    labels();
    run();
    $('m_jour').focus({ preventScroll: true });
  }
}
$('m_jour').onclick = $('n_jour').onclick = () => journee(true);
$('jx').onclick = () => journee(false);
$('jlec').onclick = () => jLire(!JO.lit);
$('jcur').max = JN.length - 1;
$('jcur').oninput = e => {
  jLire(false);
  jAller(JN[+e.target.value]);
};
$('jbars').onclick = e => {
  const b = e.target.closest('[data-h]');
  if (b) {
    jLire(false);
    jAller(+b.dataset.h);
  }
};
$('jd').onclick = () => show('jour');
/* ----- onglet « La journée » ----- */
/* tous les effets heure par heure, favorables ou non */
function jTable() {
  if (!changed()) return '';
  const Q = ['q', 'vcom', 'loc', 'int'],
    cel = e => `<span class="${e.s < 0 ? 'dn' : e.s > 0 ? 'up' : 'tag'}">${pct(e.m)} ${mar(e.sd)}</span>`,
    L = JN.map(h => (jLignes(h) ? tr(Maj(jT(h)), ...Q.map(q => cel(jEffet(h, q))), (a => jDuree(a.av) + ' → ' + jDuree(a.ap))(jEffet(h, 'att'))) : null));
  if (L.some(l => !l)) return "<h2>Effet de vos choix, heure par heure</h2><p>Ouvrez « La journée en accéléré » : ce tableau se remplit quand toutes les heures sont calculées.</p>";
  return (
    `<h2>Effet de vos choix, heure par heure</h2><p>Écart avec la situation de départ. En couleur : effet net. En gris : l'effet ne dépasse pas la marge, ou les tirages ne vont pas dans le même sens. ${relI('ko', 14)} Simple estimation, ${jLignes(JN[0]).r.length > 1 ? `moyenne de ${HT.n} tirages ± écart type` : 'un seul tirage ; la marge est celle des plans publiés'}.</p>` +
    tb(th('Heure', 'Transit de quartier', 'Voitures en ville', 'Petites rues', 'Durée des trajets', 'Temps perdu par trajet'), [
      ...L,
      tr('<b>De 6 h à 22 h</b>', ...Q.slice(0, 3).map(q => cel(jJour(q))), '', ''),
    ]) +
    "<p>Durée et temps perdu : trajets en voiture dans la ville. Temps perdu : attente aux feux et dans les bouchons, sans puis avec vos choix." +
    (S.sc ? ' ' + VELO : '') +
    '</p>'
  );
}
/* ----- « Le trafic de chaque heure » : un graphique qui se lit d'un coup d'œil, la comparaison avec les bus repliée ----- */
const jSec = s => (s < 60 ? `${nf(s)} s` : `${Math.floor(Math.round(s) / 60)} min ${String(Math.round(s) % 60).padStart(2, '0')}`);
/* heures à 98 % ou plus de l'heure de pointe moyenne, regroupées en plages */
const jForte = x => x.k >= 0.98;
function jPlages() {
  const l = [];
  for (const x of JH.filter(jForte)) l.length && l.at(-1)[1] === x.h ? l.at(-1)[1]++ : l.push([x.h, x.h + 1]);
  return l.map(([a, b]) => `de ${a} h à ${b} h`).join(' et ');
}
function jHeures(J, A) {
  const c = J.controle,
    de = h => c && c.find(z => z.h === h),
    max = Math.max(...JH.map(x => x.k)),
    min = JH.reduce((a, x) => (x.k < a.k ? x : a)),
    pte = JH.find(x => x.h === 8),
    ex = de(8);
  const lignes = JH.map(x => {
    const y = de(x.h);
    return `<div role="row" class="hl${jForte(x) ? ' fort' : ''}"><span role="rowheader">${x.h} h</span><span role="cell" class="hb"><i style="width:${(100 * x.k) / max}%"></i></span><span role="cell">${nf(100 * x.k)} %</span>${y ? `<span role="cell">+ ${jSec(y.modele)}</span>` : ''}</div>`;
  }).join('');
  let h = `<h2 data-r="Pointes le matin et le soir">Le trafic de chaque heure</h2>
 <p class="tete"><b>Les heures les plus chargées : ${jPlages()}.</b> Le plus calme : de ${min.h} h à ${min.h + 1} h.</p>
 <ul><li><b>Voitures</b> : leur nombre, comparé à l'heure de pointe moyenne (100 %).</li>${c ? `<li><b>Temps en plus pour 1 km</b> : le temps perdu par rapport à la nuit, selon l'outil.${ex ? ` De ${pte.h} h à ${pte.h + 1} h : ${jSec(ex.modele)} de plus.` : ''}</li>` : ''}</ul>
 <div class="heures${c ? '' : ' sans'}" role="table" aria-label="Trafic de chaque heure"><div role="row" class="hl ht"><span role="columnheader">Début</span><span role="columnheader" class="vo">Voitures</span><span role="cell"></span>${c ? '<span role="columnheader">En plus pour 1 km</span>' : ''}</div>${lignes}</div>
 <p class="nota">Chaque ligne dure une heure : « 8 h » va de 8 h à 9 h. En couleur : les heures à 98 % ou plus.</p>
 <p>${relI('mid', 14)} La forme de la journée vient de ${A('https://opendata.paris.fr/explore/dataset/comptages-routiers-permanents/', 'comptages permanents de Paris')}, à moins de 3 km d'Aubervilliers. Le matin et le soir sont mis à égalité, comme dans l'étude de circulation du bureau Systra. Ce ne sont pas des comptages faits à Aubervilliers.</p>`;
  if (!c) return h;
  const ec = c.reduce((s, z) => s + Math.abs(z.bus - z.modele), 0) / c.length,
    pire = c.reduce((a, z) => (Math.abs(z.bus - z.modele) > Math.abs(a.bus - a.modele) ? z : a)),
    moins = pire.modele < pire.bus;
  return (
    h +
    `<details class="src"><summary>Peut-on s'y fier ? Comparer avec les horaires de bus</summary>
 <p>Les horaires prévoient que les bus roulent moins vite aux heures chargées. On compare ce temps perdu avec celui que calcule l'outil, pour 1 km, sur 20 lignes de bus dans la ville.</p>
 <p><b>En moyenne, il y a ${nf(ec)} secondes d'écart par km entre les deux.</b> Le plus grand écart est de ${pire.h} h à ${pire.h + 1} h : l'outil compte ${nf(Math.abs(pire.modele - pire.bus))} secondes de ${moins ? 'moins' : 'plus'} que les horaires.</p>` +
    tb(
      th('Heure', 'Horaires des bus', "Calcul de l'outil"),
      c.map(z => tr(Maj(jT(z.h)), '+ ' + jSec(z.bus), '+ ' + jSec(z.modele))),
    ) +
    `<p>Source : ${A('https://prim.iledefrance-mobilites.fr/', "horaires d'Île-de-France Mobilités")} du mardi 12 janvier 2027. Ce sont des horaires prévus, pas des bus chronométrés. À noter : les points de comptage ont été choisis après avoir regardé cette comparaison. Elle ne suffit donc pas, à elle seule, à prouver que l'outil a raison.</p></details>`
  );
}
function jPane() {
  const J = D.journee,
    c = J.controle,
    A = (u, t) => `<a href="${u}" target="_blank" rel="noopener" style="color:var(--link)">${t}</a>`;
  return (
    jTable() +
    `<h2>La journée, heure par heure</h2><p>Pour chaque heure, l'outil refait le calcul complet avec le niveau de trafic de cette heure. Il montre un état moyen par heure, un mardi, mercredi ou jeudi hors vacances. Ce n'est pas du temps réel, et on ne voit pas un bouchon se former minute par minute.</p>
 <h2>Pourquoi pas minute par minute</h2><p>L'essai a été fait sur toute la ville. Il n'est pas assez fiable. Quand on change seulement le décalage entre les feux, à peine plus de la moitié des rues bloquées restent les mêmes (56 %). Avec un autre logiciel, SUMO, c'est 13 %. Il manque les vrais réglages des feux et les files pour tourner. L'outil montre donc une version plus simple.</p>
`
    + jHeures(J, A) +
    `<h2>Ce que cette vue ne dit pas</h2><ul><li>Les trajets ont les mêmes départs et arrivées à toute heure. En vrai, le matin va plus vers Paris et le soir en revient : le modèle ne reproduit pas assez bien cette différence pour la montrer.</li><li>La carte et les voitures animées montrent un seul tirage de trajets. Les chiffres des plans publiés sont une moyenne de 5 tirages. Avec une rue modifiée, tout vient d'un seul tirage : la marge affichée est alors la marge habituelle des plans publiés.</li><li>Entre 11 h et 15 h, le trafic est ici un peu plus fort (${nf(100 * Math.min(...JH.filter(x => x.h >= 11 && x.h < 15).map(x => x.k)))} %) que dans le réglage « En journée » (${nf((100 * NS.offpeak_demand_factor) / NS.peak_demand_factor, 1)} %), qui reste celui des résultats publiés.</li><li>Après 20 h, le modèle garde trop de retard. C'est le moins sûr.</li></ul>`
  );
}
