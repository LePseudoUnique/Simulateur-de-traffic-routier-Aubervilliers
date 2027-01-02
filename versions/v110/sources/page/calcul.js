/* ---------- calcul, hors du fil d'affichage ----------
   Le moteur tourne dans des fils à part (ouvriers). Un ouvrier reçoit une demande (demande(S)) et rend {b, ctl} : b = résultat du moteur, ctl = contrôles des rues modifiées.
   v77 : un résultat déjà calculé est gardé (RESU), comme la situation de départ de chaque réseau (REFS), que l'ouvrier n'a donc plus à recalculer. */
const wsrc =
  $('engine').textContent +
  `
let I0 = null, M0 = null;
const MOTEURS = new Map();
/* v81 : nul = sans aucun trajet supposé supprimé ou reporté, vers le vélo, le bus ou la ligne 15 (climat.js) */
const NUL = { modal_shift_elasticity: 0, modal_shift_max: 0, l15_max_capture: [0, 0, 0, 0], rep_corridor_max_capture: [0, 0, 0, 0] };
function moteur(sit, eq, k, nul, tr) {
  if (k === 1) k = 0; /* niveau 1 = l'heure de pointe elle-même */
  const cle = sit + (eq ? 1 : 0) + '_' + (k || '') + (nul ? 'n' : '') + (tr || '');
  let e = MOTEURS.get(cle);
  if (e) MOTEURS.delete(cle);
  else {
    const R0 = ETAT.sim(I0.init, I0.init.situations[sit], eq ? I0.rendus : null), z = [0, 0, 0, 0], R = nul ? { ...R0, params: { ...R0.params, ...NUL, edp_lambda_levels: { ...R0.params.edp_lambda_levels, aucun: [z, z, z, z] } } } : R0;
    /* v93 : autre part de transit au départ (recalage.js) : poids des trajets de transit, nombre de trajets de transit et locaux */
    const T = tr && I0.parts[tr], X = T ? { ...R, od: { ...R.od, transit_pur: R.od.transit_pur.map((x, i) => { x = x.slice(); x[6] = T.w[i]; return x; }) }, params: { ...R.params, transit_equiv_units: T.units, local_ref_equiv_units: R.params.local_ref_equiv_units * T.loc } } : R;
    e = createTrafficEngine(k ? ETAT.heure(X, k) : X, I0.n, { page: true });
  }
  MOTEURS.set(cle, e);
  if (MOTEURS.size > 3) MOTEURS.delete(MOTEURS.keys().next().value);
  return e;
}
/* on n'envoie à la page que ce qu'elle lit */
const leger = ({ catEdges, usageTransit, segPerte, ...r }) => r;
function controle(E, m, rl) {
  const k = E.controle(m.sc, rl, m.rep, m.par);
  let rc = k.raccourcis;
  if (rc) {
    const a = E.etat(m.sc, rl, m.rep, m.par).openEval, b0 = E.etat(m.sc, [], m.rep, m.par).openEval;
    rc = rc.filter(x => x.brins.some(i => a[i] && !b0[i]));
  }
  return { perdus: k.perdus.length, rac: rc && rc.map(x => ({ de: x.de, vers: x.vers, b: x.brins })) };
}
/* v84 : ce que le projet République demande et que le réseau calculé ferme, avec la cause (projet.js) */
function horsProjet(E, m, rl) {
  const o = (sc, r) => E.etat(sc, r, true, true).openEval, c = o(m.sc, rl), a = o(0, []), b = o(m.sc, []), l = [];
  I0.regles.forEach((x, r) => {
    const q = {};
    x.brins.forEach(i => { if (!c[i]) { const p = !a[i] ? 'ville' : !b[i] ? 'plan' : 'rue'; (q[p] = q[p] || []).push(i); } });
    for (const par in q) l.push({ r, par, b: q[par] });
  });
  return l;
}
self.onmessage = ({ data: m }) => {
  try {
    if (m.init) {
      I0 = m;
      if (m.axes) { const E = moteur(m.sit, false), ax = []; for (let i = 0; i < I0.n; i++) ax.push(E.getSegmentAxisInfo(i)); self.postMessage({ ax }); }
      return;
    }
    if (m.etat) I0.init.situations[m.sit] = m.etat;
    const E = moteur(m.sit, m.eq, m.k, m.nul, m.tr), rl = m.rules.map(r => ({ ...r, nameIdx: E.findNameIndex(r.nom) }));
    if (m.ref) E.amorcer(m.prd, m.ref);
    E.poserDose(1, m.dose || null);
    if (!m.dose) E.poserPlan(1, m.plan, m.bans);
    const b = E.simulate(m.sc, m.prd, rl, m.l15, m.rep, m.par, m.wm, m.nul ? 'aucun' : m.niv || undefined, m.dem);
    b.dec = E.decomposer(b.ev, b.refS0);
    self.postMessage({ b: { ...b, ev: leger(b.ev), refS0: leger(b.refS0) }, ctl: rl.length ? controle(E, m, rl) : null, prj: m.rep ? horsProjet(E, m, rl) : null });
  } catch (e) { self.postMessage({ err: String(e && e.message || e) }); }
}`;
const jUrl = URL.createObjectURL(new Blob([wsrc], { type: 'text/javascript' }));
/* la partie des données que lit le moteur */
const SIMC = (({ nodes, names, edges, od, params, forbidden_turns, border_gates, plan, situations }) => ({
  nodes,
  names,
  edges,
  od,
  params,
  forbidden_turns,
  border_gates,
  plan,
  situations,
}))(D.sim);
function ouvrier(axes) {
  const w = new Worker(jUrl);
  w.postMessage({ init: SIMC, n: C.length, parts: D.partTransit ? D.partTransit.jeux : {}, rendus: D.plan.rendus, sit: sitM(), axes, regles: D.projet.regles });
  return w;
}
/* mémoire bornée : on oublie le plus ancien */
const garder = (m, k, v, max) => {
  m.delete(k);
  m.set(k, v);
  if (m.size > max) m.delete(m.keys().next().value);
};
const RESU = new Map(),
  REFS = new Map();
/* situation de départ : même ville, même moment, même niveau de trafic. Elle ne dépend ni du plan ni des rues modifiées. */
const refCle = d => [d.sit, d.prd, d.k || 1, d.tr || ''].join('|'),
  avecRef = d => ({ ...d, ref: REFS.get(refCle(d)) }),
  noterRef = (d, m) => garder(REFS, refCle(d), m.b.refS0, 40);
function noter(d, m) {
  garder(RESU, JSON.stringify(d), m, 24);
  noterRef(d, m);
}
const demande = S => ({
  sit: sitM(S),
  ...(S.sit === 'date' ? { etat: D.sim.situations[sitM(S)] } : {}),
  sc: S.sc === 6 ? 1 : S.sc,
  eq: S.eq && S.sc >= 2,
  prd: S.prd,
  l15: S.l15,
  rep: S.rep,
  par: S.rep,
  wm: S.wm,
  niv: S.niv,
  rules: rmap(S.rules),
  plan: S.sc === 1 ? VA().brins : null,
  bans: S.sc === 1 ? VA().interdits : null,
  /* v93 : présents seulement si ce n'est pas le réglage publié */
  ...(S.dem ? { dem: S.dem } : {}),
  ...(S.tr ? { tr: S.tr } : {}),
  ...(S.sc === 6 ? { dose: { brins: S.dose.brins, lent: S.dose.lent, parts: S.dose.parts } } : {}),
});
/* une rue fermée (travaux, événement) bloque tout le monde ; pour le trafic auto, c'est la même coupure qu'un filtre */
const rmap = (l = S.rules) =>
  l.map(({ key, catIdx, nom, action, direction, scope }) => ({ key, catIdx, nom, action: action === 'ferme' ? 'filter' : action, direction, scope }));
/* le résultat affiché vient d'une recherche contrôlée sur plusieurs tirages */
const recal = () => S.sc === 6 && !!S.plan;

/* ----- file d'attente : la demande de l'habitant (voulu) passe toujours avant les calculs faits d'avance (prevus) ----- */
const wk = ouvrier(true);
let voulu = null,
  enCours = null,
  prevus = [],
  fit = false;
function lancer() {
  if (!AX || enCours) return;
  const d = voulu || prevus.find(x => !RESU.has(JSON.stringify(x)));
  if (!d) {
    prevus = [];
    return;
  }
  enCours = d;
  wk.postMessage(avecRef(d));
}
function attente(o) {
  busy = o;
  document.body.classList.toggle('busy', o);
  $('wait').hidden = !o;
  $('mrep')?.classList.toggle('att', o);
}
wk.onmessage = ({ data: m }) => {
  if (m.ax) {
    AX = m.ax;
    JO ? jRun() : lancer();
    if (S.sel != null) card();
    return;
  }
  const d = enCours;
  enCours = null;
  if (!m.err) noter(d, m);
  else prevus = prevus.filter(x => x !== d);
  if (PH) {
    phBarre();
    if (d !== voulu) phReponse();
  }
  if (d === voulu) {
    voulu = null;
    if (!JO) recevoir(m); /* v76 : la journée a ses propres calculs */
  }
  lancer();
};
wk.onerror = e => {
  voulu = enCours = null;
  attente(false);
  $('say').textContent = "Le moteur de calcul s'est arrêté : " + (e.message || 'erreur inconnue') + '. Rechargez la page.';
};
/* rues modifiées à la main prises en compte par le dernier calcul */
let RS = '';
function run() {
  RS = listeCle();
  bruitDemande();
  if (JO) {
    AX ? jRun() : attente(true);
    return;
  }
  const d = demande(S),
    c = JSON.stringify(d),
    m = RESU.get(c);
  if (m) {
    voulu = null;
    garder(RESU, c, m, 24);
    recevoir(m);
    return;
  }
  attente(true);
  /* la même demande est déjà en cours de calcul : on l'attend */
  voulu = enCours && JSON.stringify(enCours) === c ? enCours : d;
  lancer();
}
/* affiche un résultat */
function recevoir(m) {
  attente(false);
  if (m.err) {
    $('say').textContent = 'Le calcul a échoué : ' + m.err;
    if (PR) presFin(false);
    return;
  }
  B = m.b;
  bruitPret();
  CTL = m.ctl;
  PRJ = m.prj || null;
  window.__bundle = B;
  const pas = !!JO?.passe;
  if (JO) JO.passe = false;
  dvMaj(false);
  animPoser(true, pas);
  moiMaj();
  draw();
  answer();
  if (!fit) {
    fit = true;
    requestAnimationFrame(() => {
      map.invalidateSize({ animate: false });
      S.lens === 'orig' ? oHome() : home();
      labels();
    });
  }
  if (!RC) noterEtape();
  if (S.sel != null) card();
  if ($('dlg').open && tab !== 'jour') pane();
  presPret();
  phLien();
}
/* v77 : premier résultat calculé à la construction de la page (depart.js), avec le même moteur et les mêmes données. Il ne sert que si la demande est exactement la même. */
function depart() {
  const x = D.depart,
    lire = v =>
      v && v.t
        ? new { f: Float64Array, i: Int32Array }[v.t](Uint8Array.from(atob(v.d), c => c.charCodeAt(0)).buffer)
        : v && typeof v === 'object' && !Array.isArray(v)
          ? Object.fromEntries(Object.entries(v).map(([k, y]) => [k, lire(y)]))
          : v;
  if (x) noter(x.demande, { b: lire(x.b), ctl: null });
}
