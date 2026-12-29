/* ---------- bus en direct (v90) ----------
   La page ne contient aucune clé et n'appelle jamais IDFM : elle lit un relais (dossier relais/), qui relève les bus une fois pour tous les visiteurs.
   Adresse du relais : sources/relais.json, terminée par /exec pour Apps Script. Vide : rien ne s'affiche et la page marche comme la v87. */
const RELAIS = D.relais,
  BD = D.busDirect,
  DVR = { age: 25, metres: 0.6, retard: 40, max: 3 }; /* relevé trop vieux après 25 min ; part de la ligne à mesurer ; retard habituel minimal, en s par km, pour comparer ; coefficient maximal */
let DV = null, /* dernier relevé lu */
  DF = null, /* ce qu'on en tire pour le moment affiché */
  dvErr = false,
  dvDec = 0; /* décalage entre l'horloge du relais et celle de l'appareil */
const dvAge = t => (Date.now() + dvDec - t) / 60000,
  /* les vrais bus roulent dans la ville d'aujourd'hui */
  dvBon = () => S.sit === 'aujourdhui' && !S.l15 && !S.rep && BD.lignes[Object.keys(BD.lignes)[0]][S.prd] != null; /* pas pendant la journée en accéléré */

/* Pour chaque ligne et sens : temps de maintenant moins temps de nuit, comparé au retard habituel de ce moment dans les horaires.
   C'est la même définition que pour le réglage du modèle (preparation/files_attente_v69/obs.py), donc le rapport s'applique à son attente. */
function dvCalcul() {
  DF = null;
  if (!DV || !dvBon()) return;
  const G = {},
    q = S.prd;
  let M = 0,
    T = 0,
    vieux = 0;
  for (const [g, x, y, m] of BD.paires) {
    const l = DV.lignes[g.split('/')[0]],
      v = l && dvAge(l.t) < DVR.age && l.p[x + '-' + y];
    if (!v) continue;
    const o = (G[g] ||= { m: 0, t: 0 });
    o.m += m;
    o.t += v[0];
    M += m;
    T += v[0];
    vieux = Math.max(vieux, dvAge(l.t));
  }
  let ex = 0,
    re = 0;
  for (const g in G) {
    const r = BD.lignes[g],
      o = G[g],
      k = o.m / r.m;
    o.ok = k >= DVR.metres && (1000 * r[q]) / r.m >= DVR.retard;
    if (!o.ok) continue;
    const e = o.t / k - r.nuit - 5 * r.k; /* 5 s de montée par arrêt, comme dans obs.py */
    o.f = Math.max(0, Math.min(DVR.max, e / r[q]));
    ex += Math.max(0, e);
    re += r[q];
  }
  const n = Object.values(G).filter(o => o.ok).length;
  if (M < 5000 || n < 4) return; /* trop peu de bus, la nuit par exemple */
  const B1 = {};
  for (const [g, , , m, b] of BD.paires) if (G[g]?.ok) b.forEach(e => ((B1[e] ||= [0, 0])[0] += G[g].f * m, (B1[e][1] += m)));
  const f = new Map(Object.entries(B1).map(([e, [a, b]]) => [+e, a / b]));
  DF = { v: (M / T) * 3.6, part: ex / re, f, G, n, vieux: Math.round(vieux), q };
}
/* tronçon : temps du modèle dans la ville d'aujourd'hui, attente corrigée par les bus. Seulement là où un bus passe. */
const dvRue = i => {
  if (!DF || !B || !dvBon()) return null;
  const x = bt(i, 1),
    f = x && DF.f.get(B.refS0.segSens[i]);
  return f == null ? null : { f, v: x.v, l: x.l, t0: x.t, t: x.v + (x.t - x.v) * f, r: 1 + (x.r - 1) * f };
};
const dvTT = tt => tt.map((t, e) => (DF.f.has(e) && t < 1e8 ? TRAJET.vide(E0[e]) + Math.max(0, t - TRAJET.vide(E0[e])) * DF.f.get(e) : t));
const dvMoment = () => ({ peak: "d'une heure de pointe", offpeak: "d'une journée ordinaire", hpm: 'du matin', hps: 'du soir' })[S.prd] || "d'une heure de pointe";
const dvPart = () => {
  const p = Math.round(DF.part * 20) * 5;
  return p > 110 ? `Les bus perdent environ ${nf(p)} % du temps perdu habituel ${dvMoment()} : c'est plus chargé.` : p >= 90 ? `Les bus perdent autant de temps qu'au cours ${dvMoment()}.` : `Les bus perdent environ ${nf(p)} % du temps perdu habituel ${dvMoment()}.`;
};
const dvQuand = () => (DF.vieux <= 1 ? "Relevé il y a moins d'une minute" : `Relevés de moins de ${nf(DF.vieux)} min`);
const dvVide = () =>
  !DV
    ? dvErr
      ? 'Les bus en direct ne répondent pas. Le reste de la page marche normalement.'
      : 'Lecture des bus en cours.'
    : !dvBon()
      ? "Les vrais bus roulent dans la ville d'aujourd'hui. Choisissez « Aujourd'hui, avec les travaux » dans le contexte, sans autre projet et hors de la journée en accéléré."
      : !DF
        ? `Pas assez de bus en ce moment. Relevés de ${DV.heures[0]} h à ${DV.heures[1]} h.`
        : '';

/* --- lecture : à l'ouverture, puis toutes les 2 minutes tant que la page est visible --- */
async function dvLire() {
  if (!RELAIS || document.hidden) return;
  try {
    const r = await fetch(RELAIS.endsWith('/exec') ? RELAIS : RELAIS + '/api/bus', { credentials: 'omit', signal: AbortSignal.timeout(25000) }),
      j = r.ok && (await r.json());
    if (!j || j.format !== 1 || !j.lignes) throw 0;
    DV = j;
    dvDec = j.maintenant - Date.now();
    dvErr = false;
  } catch (_) {
    dvErr = true;
  }
  dvMaj();
}
function dvMaj(dessin = true) {
  dvCalcul();
  if (!RELAIS) return;
  const t = DF && dvBon() ? `Bus en direct : ${nf(DF.v)} km/h` : 'Bus en direct';
  $('m_dir').hidden = $('n_dir').hidden = false;
  $('m_dir').textContent = t;
  if (!dessin) return;
  if (S.lens === 'busd') draw();
  legend();
  if (S.sel != null) card();
  if (TR.ouvert) repHtml();
}
if (RELAIS) {
  COUL.splice(3, 0, ['busd', 'Bouchons en direct, vus par les bus', 'Le modèle, ajusté avec les bus de maintenant.']);
  $('m_dir').onclick = $('n_dir').onclick = () => couleur(S.lens === 'busd' ? (changed() ? 'delta' : 'trafic') : 'busd');
  dvLire();
  setInterval(dvLire, 120000);
  document.addEventListener('visibilitychange', () => !document.hidden && (!DV || dvAge(DV.maintenant) > 2) && dvLire());
}

/* --- carte, légende, fiche, trajet --- */
function drawBusd() {
  if (dvVide() || !B) return;
  const a = [];
  C.forEach((c, i) => {
    if (!c._t) return;
    const x = dvRue(i);
    x ? a.push([x.r, i]) : line(c.coords, { color: col('--stbig'), weight: 1.2, opacity: 0.5 }, dat);
  });
  a.sort((p, q) => p[0] - q[0]).forEach(([r, i]) => {
    const b = BC[bcl(r)];
    line(C[i].coords, { color: col(b[1]), weight: b[2], opacity: 0.95 }, dat);
  });
}
const busdTip = i => {
  const x = dvRue(i);
  return x ? `<br>${dur(x.t)} pour ${nf(x.l)} m maintenant<br>${dur(x.t0)} dans le modèle` : '<br>Pas de bus mesuré ici';
};
const busdLeg = () =>
  `<h2>Bouchons en direct, vus par les bus</h2>${
    dvVide()
      ? `<p style="display:block">${dvVide()}</p>`
      : `<p style="display:block"><b>${nf(DF.v)} km/h</b> en moyenne, arrêts compris. ${dvPart()} ${dvQuand()}.</p>${BC.map(b => `<div class="k">${sw(b[1], b[2])} ${b[3]} <span class="tag">${b[4]}</span></div>`).join('')}<p>Durée comparée à une rue vide. Trait gris et fin : aucun bus mesuré. C'est la ville d'aujourd'hui, sans vos changements. <b>Les résultats des plans n'utilisent pas ces relevés.</b> Source : Île-de-France Mobilités.</p>`
  }`;
const busdCard = i => {
  const x = RELAIS && dvRue(i);
  return x
    ? `<div class="dirb"><h3>En ce moment, d'après les bus</h3><p><b>${dur(x.t)}</b> en voiture pour ces ${nf(x.l)} m, au lieu de ${dur(x.t0)} dans le modèle ${dvMoment().replace(/^d'/, "pour ").replace(/^du/, 'pour le')}.</p><p class="meta">Estimation : l'attente du modèle, ajustée par le temps que perdent les bus de ces lignes. ${dvQuand()}.</p></div>`
    : '';
};
/* même itinéraire que celui du modèle dans la ville d'aujourd'hui, avec l'attente du moment */
const busdTraj = () => {
  const y = RELAIS && DF && dvBon() && B && TJ && (TJ.av || TJ.ap)[TR.crit];
  if (!y) return '';
  const tt = dvTT(Array.from(B.refS0.tt)),
    s = y.brins.reduce((a, [e, p, q]) => (B.refS0.tt[e] >= 1e8 ? a : a + (tt[e] - B.refS0.tt[e]) * (q >= 1 ? 1 : 0)), y.s),
    m = y.brins.reduce((a, [e, p, q]) => a + (DF.f.has(e) ? E0[e][4] * (q - p) : 0), 0) / Math.max(1, y.m);
  return m < 0.25 ? '' : `<p class="dirb"><b>En ce moment, d'après les bus : environ ${mn(Math.max(30, s))}</b>, dans la ville d'aujourd'hui. Des bus passent sur ${nf(100 * Math.min(1, m))} % du trajet. ${dvQuand()}.</p>`;
};
