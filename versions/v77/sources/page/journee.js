/* ---------- la journée en accéléré (v76) ----------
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
  jMeme = h => JN.filter(x => jNiv(x) === jNiv(h));
const jCle = () => JSON.stringify({ ...demande(S), prd: 0 }),
  jPerte = m => Math.max(0, m.b.ev.times[3] - m.b.ev.timesVide[3]),
  jRep = () => matchMedia('(prefers-reduced-motion:reduce)').matches;
const jDuree = s => {
  s = Math.round(s / 5) * 5;
  return s < 60 ? s + ' s' : Math.floor(s / 60) + ' min' + (s % 60 ? ' ' + String(s % 60).padStart(2, '0') : '');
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
    const h = file.find(x => !JC.m.has(x) && !JO.w.some(v => v.h != null && jNiv(v.h) === jNiv(x) && v.cle === JC.cle));
    if (h == null) return;
    w.libre = false;
    w.h = h;
    w.cle = JC.cle;
    w.d = { ...demande(S), prd: 'peak', k: jNiv(h) };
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
    x = JC.m.get(JO.h),
    mx = Math.max(1, ...[...JC.m.values()].map(jPerte)),
    fin = JO.h === JN.at(-1) && !JO.lit;
  $('jbars').innerHTML = JN.map(h => {
    const m = JC.m.get(h);
    return `<span data-h="${h}" class="${h === JO.h ? 'ici' : ''}" title="${jT(h)}${m ? ' : ' + jDuree(jPerte(m)) + ' perdues par trajet' : ''}"><i style="height:${m ? Math.max(4, (100 * jPerte(m)) / mx) : 0}%"></i><small>${h % 3 ? '' : h + ' h'}</small></span>`;
  }).join('');
  const r = $('jcur');
  r.value = JN.indexOf(JO.h);
  r.setAttribute('aria-valuetext', Maj(jT(JO.h)));
  $('jh').textContent = Maj(jT(JO.h));
  $('jv').innerHTML = JO.err
    ? 'Calcul interrompu : ' + esc(JO.err)
    : x
      ? `<b>${jDuree(jPerte(x))}</b> perdues par trajet${tel() ? '' : ' en ville'}`
      : 'Calcul en cours…';
  $('jlec').innerHTML =
    `<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path fill="currentColor" d="${JO.lit ? 'M3 2h4v14H3zM11 2h4v14h-4z' : 'M4 1.5l12 7.5-12 7.5z'}"/></svg><span>${JO.lit ? 'Pause' : fin ? 'Revoir' : 'Lire'}</span>`;
  $('jp').hidden = n === N || !!JO.err;
  $('jp').textContent = `${n} heures calculées sur ${N}.`;
}
/* phrase sous la carte : un constat par heure, sans verdict, car chaque heure n'est calculée que sur un tirage */
function jPhrase(k) {
  const a = jDuree(k.e.times[3] - k.e.timesVide[3]),
    b = jDuree(k.r.times[3] - k.r.timesVide[3]);
  return `${Maj(jT(JO.h))}, un trajet en voiture dans la ville perd environ ${a} aux feux et dans les bouchons${changed() ? (a === b ? `, comme ${avant()}` : `, au lieu de ${b} ${avant()}`) : ''}.`;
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
    JO = { h: doux ? JN[0] : JR.debut, lit: false, t: 0, prd: S.prd, lens: S.lens, rid: S.rid, w: [], err: null };
    /* l'heure de pointe déjà affichée est exactement le niveau 1 (tests/heures.js) : inutile de la recalculer */
    if (S.prd === 'peak' && B && !busy && JC.cle !== jCle()) {
      JC.cle = jCle();
      JC.m = new Map(JN.filter(h => jNiv(h) === 1).map(h => [h, { b: B, ctl: CTL }]));
    }
    S.prd = jk(JO.h);
    document.body.classList.add('jour');
    $('jour').hidden = false;
    if (S.lens !== 'bou') {
      if (S.lens === 'orig') home();
      S.lens = 'bou';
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
    if (S.lens === 'bou' && j.lens !== 'bou' && !(S.rid && !RLENS.includes(j.lens)))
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
function jPane() {
  const J = D.journee,
    c = J.controle,
    A = (u, t) => `<a href="${u}" target="_blank" rel="noopener" style="color:var(--link)">${t}</a>`;
  return (
    `<h2>La journée, heure par heure</h2><p>Pour chaque heure, l'outil refait le calcul complet avec le niveau de trafic de cette heure. Il montre un état moyen par heure, un mardi, mercredi ou jeudi hors vacances. Ce n'est pas du temps réel, et on ne voit pas un bouchon se former minute par minute.</p>
 <h2>Pourquoi pas minute par minute</h2><p>L'essai a été fait sur toute la ville. Il n'est pas assez fiable. Quand on change seulement le décalage entre les feux, à peine plus de la moitié des rues bloquées restent les mêmes (56 %). Avec un autre logiciel, SUMO, c'est 13 %. Il manque les vrais réglages des feux et les files pour tourner. L'outil montre donc une version plus simple.</p>
 <h2>Le trafic de chaque heure</h2><p>100 % est l'heure de pointe moyenne. ${relI('mid', 14)} La forme vient de ${A('https://opendata.paris.fr/explore/dataset/comptages-routiers-permanents/', 'comptages permanents de Paris')}, à moins de 3 km d'Aubervilliers. Le matin et le soir sont mis à égalité, comme dans l'étude Systra. Ce ne sont pas des comptages faits à Aubervilliers.</p>` +
    tb(
      th('Heure', 'Trafic', ...(c ? ['Retard des bus', 'Retard du modèle'] : [])),
      JH.map(x => {
        const y = c && c.find(z => z.h === x.h);
        return tr(Maj(jT(x.h)), nf(100 * x.k) + ' %', ...(y ? [nf(y.bus) + ' s/km', nf(y.modele) + ' s/km'] : []));
      }),
    ) +
    (c
      ? `<p>Retard : secondes perdues par kilomètre par rapport à la nuit, sur 20 lignes de bus dans la ville. Côté bus, il vient des ${A('https://prim.iledefrance-mobilites.fr/', "horaires d'Île-de-France Mobilités")} du mardi 12 janvier 2027. L'écart moyen est de ${nf(c.reduce((s, z) => s + Math.abs(z.bus - z.modele), 0) / c.length)} s/km. Ce contrôle n'est pas tout à fait indépendant : le choix des points de comptage a été fait après cette comparaison.</p>`
      : '') +
    `<h2>Ce que cette vue ne dit pas</h2><ul><li>Les trajets ont les mêmes départs et arrivées à toute heure. En vrai, le matin va plus vers Paris et le soir en revient : le modèle ne reproduit pas assez bien cette différence pour la montrer.</li><li>Chaque heure est calculée sur un seul tirage de trajets.</li><li>Entre 11 h et 15 h, le trafic est ici un peu plus fort (${nf(100 * Math.min(...JH.filter(x => x.h >= 11 && x.h < 15).map(x => x.k)))} %) que dans le réglage « En journée » (${nf((100 * NS.offpeak_demand_factor) / NS.peak_demand_factor, 1)} %), qui reste celui des résultats publiés.</li><li>Après 20 h, le modèle garde trop de retard. C'est le moins sûr.</li></ul>`
  );
}
