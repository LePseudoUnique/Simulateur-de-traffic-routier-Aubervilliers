/* ---------- bruit du trafic ----------
   Demande de Léo du 1er janvier 2027 : estimer le bruit dès maintenant, à partir du trafic du modèle, pour qu'il profite des prochains comptages.
   Calcul : ../bruit.js. Valeurs, niveaux et sources : calcul/bruit_parametres.json. Façades, bus et adresses : ../bruit/rues.json. Comparaison à la carte officielle : ../bruit/controle.js.
   Aucun niveau n'est écrit à la main. bas = avec le trafic du modèle ; haut = si les rues hors grands axes ont autant de trafic en plus que le disent les comptages (BRK). */
const BRU = D.bruit,
  BRP = BRU.P,
  BRN = BRP.niveaux,
  BRT = Object.keys(BRU.rues).map(Number),
  BRK = BRUIT.manque(D.notes.points, C),
  bSrc = BRUIT.source(BRP),
  bG = i => BRU.rues[i]?.g || BRUIT.defaut(BRP, i),
  BRV = C.map(() => [0, 0]); /* vitesse de chaque tronçon : [normale, zone à 20 km/h] */
let bVue = 'niv'; /* ce que montre la carte : le niveau, ou l'évolution */
E0.forEach(e => {
  const v = BRV[e[13]];
  if (v) ((v[0] = Math.max(v[0], e[5])), (v[1] = Math.max(v[1], e[6])));
});
/* mêmes vitesses que le moteur : zones à 20 km/h du plan, rues passées à 20 km/h à la main, projet République */
function bVit() {
  const v = BRV.map(x => x[0]);
  if (S.sc === 3) BRV.forEach((x, i) => (v[i] = x[1]));
  if (S.sc === 6) catsLent().forEach(i => (v[i] = BRV[i][1]));
  if (S.rep) E0.forEach(e => e[13] >= 0 && e[11] & 128 && (v[e[13]] = Math.min(v[e[13]], NS.rep_calm_kmh)));
  S.rules.filter(r => r.action === 'calm20').forEach(r => segDe(r).forEach(i => (v[i] = Math.min(v[i], NS.apaise_kmh))));
  return v;
}
/* le bruit se compte sur 24 heures : le trafic affiché est ramené à la pointe, puis à la journée, avec la même part que les comptages */
const brJour = () => 1 / (JO ? jNiv(JO.h) : S.prd === 'offpeak' ? NS.offpeak_demand_factor / NS.peak_demand_factor : 1) / FI.part_pointe;
/* vitesses et heure du dernier calcul : une rue modifiée à la main n'agit qu'après « Lancer la simulation » (calcul.js) */
let bDem = null,
  bAff = null;
const bruitDemande = () => (bDem = bVit()),
  bruitPret = () => (bAff = { v: bDem, j: brJour(), N: null });
/* niveau de chaque tronçon de la ville : {bas, haut, bas0, haut0}, 0 = situation de départ. Sous le plancher, d'autres bruits couvrent celui du trafic */
function bruits() {
  if (bAff.N) return bAff.N;
  const v0 = BRV.map(x => x[0]),
    niv = (ref, v, k) => {
      const W = C.map((c, i) => (v[i] ? bSrc(flow(i, ref) * bAff.j * (c.struct ? 1 : k), v[i], BRU.bus[i]) : 0)),
        o = {};
      C.forEach((c, i) => c._t && !MW.has(i) && v[i] && (o[i] = Math.max(BRP.plancher_db, BRUIT.niveau(bG(i), W))));
      return o;
    };
  return (bAff.N = { bas: niv(0, bAff.v, 1), haut: niv(0, bAff.v, BRK.k), bas0: niv(1, v0, 1), haut0: niv(1, v0, BRK.k) });
}
const bCl = x => BRUIT.classe(BRP, x),
  bDb = x => (x <= BRP.plancher_db ? 'moins de ' : '') + nf(Math.round(x)) + ' dB',
  bFou = (a, b) => (Math.round(a) === Math.round(b) ? (a > BRP.plancher_db ? 'environ ' : '') + bDb(a) : `de ${nf(Math.round(a))} à ${bDb(b)}`),
  bMot = d => (d < 0 ? 'moins bruyant' : 'plus bruyant'),
  bEvo = d => (Math.abs(d) < BRP.ecart_visible_db ? 'Pas de changement audible' : Math.abs(d) >= BRP.ecart_net_db ? 'Nettement ' + bMot(d) : `Un peu ${bMot(d)}, difficile à entendre`),
  bSg = d => (d < 0 ? '−' : '+') + nf(Math.abs(d), 1) + ' dB',
  bEvolue = () => bVue === 'evo' && changed() && !S.rid;
function drawBruit(ref, g = dat) {
  const N = bruits(),
    L_ = [];
  if (bEvolue()) {
    for (const i in N.bas) {
      const d = N.bas[i] - N.bas0[i];
      if (Math.abs(d) >= BRP.ecart_visible_db) L_.push([Math.abs(d), i, d]);
    }
    L_.sort((p, q) => p[0] - q[0]).forEach(([a, i, d]) => line(C[i].coords, { color: col(d < 0 ? '--less' : '--more'), weight: a >= BRP.ecart_net_db ? 7 : 3, opacity: etatRue(+i).st === 'flou' ? 0.4 : 0.9 }, g));
    return;
  }
  const a = ref ? N.bas0 : N.bas,
    h = ref ? N.haut0 : N.haut;
  for (const i in a) L_.push([a[i], i]);
  L_.sort((p, q) => p[0] - q[0]).forEach(([x, i]) => {
    const n = BRN[bCl(x)],
      net = bCl(h[i]) === bCl(x);
    line(C[i].coords, { color: col(n.couleur), weight: net ? n.trait : n.trait * 0.55, opacity: net ? 0.95 : 0.6 }, g);
  });
}
const bLigne = (c, h, t, q = '', o = 1) => `<div class="k"><svg width="34" height="12"><path d="M2 6h30" stroke="var(${c})" stroke-width="${h}" stroke-linecap="round" opacity="${o}"/></svg> ${t}${q ? ` <span class="tag">${q}</span>` : ''}</div>`;
function bruitLeg() {
  const e = bEvolue();
  return (
    `<h2>${e ? 'Bruit en plus ou en moins' : 'Bruit devant les façades'}</h2>` +
    (changed() && !S.rid ? `<div class="seg bvue">${[['niv', 'Niveau'], ['evo', 'Évolution']].map(([k, t]) => `<button data-bv="${k}" aria-pressed="${bVue === k}">${t}</button>`).join('')}</div>` : '') +
    (e
      ? bLigne('--less', 7, 'Nettement moins de bruit', `${BRP.ecart_net_db} dB ou plus`) + bLigne('--less', 3, 'Un peu moins') + bLigne('--more', 3, 'Un peu plus') + bLigne('--more', 7, 'Nettement plus de bruit', `${BRP.ecart_net_db} dB ou plus`) + bLigne('--more', 7, 'Pâle : incertain', '', 0.4) + `<p>Il faut environ ${BRP.ecart_net_db} dB pour entendre la différence. Sous ${BRP.ecart_visible_db} dB, l'écart est masqué.</p>`
      : BRN.map(n => bLigne(n.couleur, n.trait, n.nom, n.court)).join('') + bLigne('--b2', 3, 'Trait fin et pâle : peut-être un niveau au-dessus', '', 0.6)) +
    `<p>Estimation sur 24 heures, calculée à partir du trafic du modèle, pas mesurée. <button class="lk" data-bdet>Comprendre</button></p>`
  );
}
/* d'où vient la fourchette */
const bPale = () => `Hors des grands axes, les comptages donnent environ ${nf(BRK.k, 1)} fois plus de voitures que le modèle (${BRK.n} points)`;
function bruitTip(i) {
  const N = bruits(),
    a = N.bas[i];
  if (a == null) return '<br>Hors du calcul du bruit';
  const d = a - N.bas0[i];
  return `<br><b>${BRN[bCl(a)].nom}</b> : ${bFou(a, N.haut[i])}` + (changed() ? `<br>${bEvo(d)}${Math.abs(d) >= BRP.ecart_visible_db ? ` (${bSg(d)})` : ''}` : '');
}
const bOff = o => { const a = 5 * Math.round((o - 2.5) / 5); return a < 45 ? 'moins de 45 dB' : a >= 75 ? '75 dB ou plus' : `de ${a} à ${a + 5} dB`; };
function bruitCard(i) {
  if (!B) return '';
  const N = bruits(),
    a = N.bas[i],
    o = BRU.rues[i]?.o;
  if (a == null) return '';
  const d = a - N.bas0[i],
    n = bCl(a),
    m = bCl(N.haut[i]);
  return (
    `<h3>Bruit du trafic</h3><p style="margin:0;font-size:15px"><b>${BRN[n].nom}${m > n ? `, peut-être ${BRN[m].nom.toLowerCase()}` : ''}</b> : ${bFou(a, N.haut[i])} devant les façades, en moyenne sur 24 heures.${changed() ? ` ${bEvo(d)}${Math.abs(d) >= BRP.ecart_visible_db ? ` : ${bSg(d)}` : ''}.` : ''}</p>` +
    `<p class="meta" style="margin:4px 0 0">${o != null ? `Carte officielle de 2022 : ${bOff(o)}. ` : ''}Estimation, pas une mesure. <button class="lien" data-bdet>Comprendre</button></p>`
  );
}
/* adresses par niveau : t = niveaux des tronçons */
const bAdr = t => BRT.reduce((s, i) => (t[i] != null && (s[bCl(t[i])] += BRU.rues[i].a), s), BRN.map(() => 0)),
  bSur = (t, seuil) => BRT.reduce((s, i) => s + (t[i] >= seuil ? BRU.rues[i].a : 0), 0),
  bR10 = x => (x < 20 ? x : Math.round(x / 10) * 10),
  bRond = x => nf(bR10(x)),
  bEc = (a, b) => (bR10(a) === bR10(b) ? '0' : sg(bR10(b) - bR10(a), 0)),
  bDix = x => { const n = Math.round(10 * x); return n === 0 ? "moins d'une adresse sur 10" : n === 10 ? 'presque toutes les adresses' : n === 1 ? 'environ 1 adresse sur 10' : `environ ${n} adresses sur 10`; };
/* une ligne par rue : moyenne de ses tronçons, selon leur longueur. Une rue au trafic incertain n'est pas citée */
function bRues(N) {
  const m = new Map();
  let flou = 0;
  for (const i in N.bas) {
    if (C[i].nom === '(sans nom)') continue;
    const x = m.get(C[i].nom) || { nom: C[i].nom, i: +i, l: 0, a: 0, b: 0, f: 0, mx: 0 },
      l = LKM[i],
      d = Math.abs(N.bas[i] - N.bas0[i]);
    x.l += l;
    x.a += l * N.bas0[i];
    x.b += l * N.bas[i];
    if (etatRue(+i).st === 'flou') x.f += l;
    if (d > x.mx) ((x.mx = d), (x.i = +i));
    m.set(C[i].nom, x);
  }
  const t = [...m.values()].map(x => ({ nom: x.nom, i: x.i, a: x.a / x.l, b: x.b / x.l, d: (x.b - x.a) / x.l, flou: x.f > x.l / 2 })).filter(x => Math.abs(x.d) >= BRP.ecart_visible_db);
  flou = t.filter(x => x.flou).length;
  const s = t.filter(x => !x.flou).sort((p, q) => Math.abs(q.d) - Math.abs(p.d));
  return { moins: s.filter(x => x.d < 0), plus: s.filter(x => x.d > 0), flou };
}
function bruitPage() {
  if (!B) return '<p>Calcul en cours.</p>';
  const N = bruits(),
    on = changed(),
    tot = bAdr(N.bas).reduce((a, b) => a + b, 0),
    a0 = bAdr(N.bas0),
    a1 = bAdr(N.bas),
    c = [bSur(N.bas, BRP.seuil_conseil), bSur(N.haut, BRP.seuil_conseil)],
    l = [bSur(N.bas, BRP.seuil_limite), bSur(N.haut, BRP.seuil_limite)],
    c0 = bSur(N.bas0, BRP.seuil_conseil),
    l0 = bSur(N.bas0, BRP.seuil_limite),
    R = on ? bRues(N) : null,
    K = BRU.controle,
    O = BRP.population_officielle,
    ent = (x, y) => (bRond(x) === bRond(y) ? bRond(x) : `${bRond(x)} à ${bRond(y)}`),
    liste = (t, x) =>
      h2t(t, x.length ? `${plur(x.length, 'rue', 'rues')}, dont ${nf(x.filter(r => Math.abs(r.d) >= BRP.ecart_net_db).length)} nettement` : 'Aucune') +
      (x.length
        ? tb(
            th('Rue', RF(), 'Avec', 'Écart', 'Différence'),
            x.slice(0, 15).map(r => tr(`<button class="lk" data-rue="${r.i}">${esc(r.nom)}</button>`, bDb(r.a), bDb(r.b), `<b>${bSg(r.d)}</b>`, bEvo(r.d))),
          ) + (x.length > 15 ? `<p>Et ${x.length - 15} de plus, à voir sur la carte.</p>` : '')
        : '<p>Aucune.</p>'),
    lien = s => `<li>${esc(s.texte)}. <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.titre)}</a></li>`,
    lc = (n, k) => tr(n, ...k.map(x => `${x.med > 0 ? '+' : x.med < 0 ? '−' : ''}${nf(Math.abs(x.med), 1)} dB<br><span class="tag">${x.p5} % des portions de rue à 5 dB près</span>`));
  return (
    h2t('Le bruit devant les façades', on ? `Adresses au-dessus du niveau conseillé : ${bEc(c0, c[0])}. Au-dessus de la limite : ${bEc(l0, l[0])}` : `${Maj(bDix(c[0] / tot))} au-dessus du niveau conseillé`, 'h_bruit') +
    `<p>${Maj(bDix(c[0] / tot))} ${c[0] / tot < 0.15 && c[0] / tot >= 0.05 ? 'dépasse' : 'dépassent'} <b>${BRP.seuil_conseil} dB</b>, le niveau que l'Organisation mondiale de la santé conseille de ne pas dépasser. Entre <b>${ent(...l)}</b> adresses dépassent <b>${BRP.seuil_limite} dB</b>, la valeur limite française.</p>`.replace(/Entre <b>([^<]*)<\/b> adresses/, (x, y) => (/ à /.test(y) ? `De <b>${y}</b> adresses` : `Environ <b>${y}</b> adresses`)) +
    tb(
      th('Niveau', ...(on ? [RF(), 'Avec', 'Écart'] : ['Adresses'])),
      BRN.map((n, k) => tr(`<svg width="26" height="10"><path d="M2 5h22" stroke="var(${n.couleur})" stroke-width="${n.trait}" stroke-linecap="round"/></svg> ${n.nom}<br><span class="tag">${n.court}</span>`, ...(on ? [bRond(a0[k]), bRond(a1[k]), bEc(a0[k], a1[k])] : [bRond(a1[k])]))),
    ) +
    (on ? "<p>Une rue proche d'un seuil change de niveau pour un tout petit écart. Les rues où le bruit change vraiment sont citées plus bas.</p>" : '') +
    `<p>${relI('ko', 14)} Estimation pour ${nf(tot)} adresses, avec le bruit de la rue et des rues voisines. ${BRK.k > 1.05 ? `${bPale()}. Avec autant de voitures, ${bRond(c[1])} adresses dépasseraient ${BRP.seuil_conseil} dB, au lieu de ${bRond(c[0])}.` : ''} <button class="lk" data-bcarte>Voir sur la carte</button></p>` +
    (on
      ? liste('Rues moins bruyantes', R.moins) + liste('Rues plus bruyantes', R.plus) + `<p>Moyenne de chaque rue, comptée à partir de ${BRP.ecart_visible_db} dB d'écart. Un seul tirage.${R.flou ? ` ${plur(R.flou, "autre rue n'est pas citée", 'autres rues ne sont pas citées')} : leur trafic monte ou baisse selon le tirage.` : ''}</p>`
      : '') +
    h2t('Pourquoi le bruit change si peu', 'Deux fois moins de voitures : 3 dB de moins') +
    `<p><b>Les décibels ne s'additionnent pas.</b> Deux fois moins de voitures, à la même vitesse, font baisser le bruit de 3 dB : c'est le plus petit écart que l'oreille perçoit. Pour que la rue paraisse deux fois plus calme, il faudrait dix fois moins de voitures.</p><ul><li>10 % de voitures en moins : environ 0,5 dB de moins. Cela ne s'entend pas.</li><li>Passer de 30 à 20 km/h change très peu le bruit dans ce calcul : environ ${nf(10 * Math.log10(BRUIT.melange(BRP, 30) / BRUIT.melange(BRP, 20)), 1)} dB. À cette vitesse, on entend surtout les moteurs.</li><li>Une rue calme reste marquée par l'avenue voisine, si aucun bâtiment ne les sépare.</li></ul>` +
    h2t('Face à la carte officielle', `${K.tout[0].p5} % des portions de rue à 5 dB près`) +
    `<p>La carte du bruit routier de Bruitparif date de ${O.annee}. Elle est calculée, elle aussi. Nous la comparons à notre calcul avec le trafic d'avant le chantier. <b>Elle ne sert pas à régler le nôtre.</b></p>` +
    tb(th('Écart médian', 'Trafic du modèle', BRK.k > 1.05 ? `Trafic × ${nf(BRK.k, 1)} hors grands axes` : 'Trafic corrigé'), [lc(`Toutes les rues (${K.tout[0].n} portions)`, K.tout), lc('Grands axes', K.axes), lc('Autres rues', K.petites)]) +
    `<p>${K.tout[0].med < -1 ? `<b>Notre calcul donne plutôt moins de bruit que la carte officielle.</b> ` : ''}Selon Bruitparif, ${nf((100 * O.au_dessus_conseil) / O.habitants)} % des habitants dépassent ${BRP.seuil_conseil} dB et ${nf((100 * O.au_dessus_limite) / O.habitants)} % dépassent ${BRP.seuil_limite} dB. Nous trouvons ${nf(K.part.conseil[0])} à ${nf(K.part.conseil[1])} % et ${nf(K.part.limite[0])}${nf(K.part.limite[0]) === nf(K.part.limite[1]) ? '' : ` à ${nf(K.part.limite[1])}`} % des adresses. Une adresse peut compter un ou cent habitants : ces parts ne se comparent qu'en gros.</p>` +
    h2t("Comment c'est calculé", 'À partir du trafic affiché, sans valeur figée') +
    `<ol><li><b>Le trafic.</b> Les voitures de l'heure affichée sont ramenées à une journée : l'heure de pointe en fait ${nf(100 * FI.part_pointe)} %. Les bus viennent des horaires.</li><li><b>Ce que chaque véhicule émet.</b> C'est la méthode européenne, selon la vitesse et le type de véhicule : ${nf(100 * BRP.composition[1], 1)} % de voitures et camionnettes, ${nf(100 * BRP.composition['4b'], 1)} % de motos et scooters, ${nf(100 * BRP.composition[2], 1)} % de camions.</li><li><b>Ce qui arrive aux façades.</b> À ${BRP.propagation.hauteur_m} m de haut, avec l'écho de la façade d'en face et le bruit des rues voisines visibles.</li><li><b>La moyenne sur 24 heures.</b> Le bruit du soir compte ${BRP.periodes[1].penalite} dB de plus et celui de la nuit ${BRP.periodes[2].penalite} dB de plus, car il gêne davantage. C'est l'indicateur européen, appelé Lden.</li></ol><p><b>De meilleurs comptages amélioreront le bruit sans rien changer ici</b> : il suit le trafic du modèle, et la marge se réduit d'elle-même.</p>` +
    `<details class="src"><summary>Sources et limites du bruit</summary><ul>${BRP.sources.map(lien).join('')}</ul><p><b>Ce qui n'est pas compté</b></p><ul><li>Trains, avions, chantiers, klaxons, sirènes et autoroutes lointaines.</li><li>Les autres bruits de la ville. Ils couvrent celui du trafic quand il est faible : sous ${BRP.plancher_db} dB, le calcul s'arrête.</li><li>La météo, l'état de la chaussée, les pentes, les démarrages aux feux.</li><li>Les voitures sont supposées rouler à la vitesse autorisée, même dans les bouchons.</li><li>Les bus gardent leurs horaires et leurs rues du ${new Date(BRU.jour_bus + 'T12:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' })}, quel que soit le plan.</li><li>Le mélange de véhicules vient d'un boulevard parisien proche, faute de comptage à Aubervilliers.</li><li>Le soir et la nuit, la part du trafic vient de rues de Paris : ${nf(100 * BRP.periodes[2].part)} % la nuit. La carte officielle semble en compter moins la nuit.</li></ul></details>`
  );
}
document.addEventListener('click', e => {
  const b = e.target.closest?.('[data-bv],[data-bdet],[data-bcarte]');
  if (!b) return;
  if (b.dataset.bv) {
    bVue = b.dataset.bv;
    draw();
    legend();
    $('leg').querySelector(`[data-bv=${bVue}]`)?.focus({ preventScroll: true });
  } else if ('bdet' in b.dataset) show('bru');
  else {
    $('dlg').close();
    bVue = changed() ? 'evo' : 'niv';
    couleur('bruit');
  }
});
