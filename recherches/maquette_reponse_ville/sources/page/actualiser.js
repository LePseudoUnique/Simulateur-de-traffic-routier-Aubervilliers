/* Recherche en direct des sens uniques (maquette). L'habitant ou l'élu impose des rues et un contexte ; l'outil cherche les sens uniques du reste de la ville.
   Choix sur 4 tirages de trajets (OPT.chercher), contrôle sur 6 autres : votre changement seul, le meilleur point de départ, le plan trouvé.
   Le calcul tourne dans des fils à part. Il part seulement de « Lancer la simulation ». */
const psrc =
  $('engine').textContent +
  $('optim').textContent +
  `
let S0, n, A, T, M0, cid = 0; const att = {}, pct = (a, b) => 100 * (a / b - 1), REF = { reference: 1 };
const eng = t => createTrafficEngine(t.od ? { ...S0, od: t.od, params: { ...S0.params, transit_equiv_units: t.units } } : S0, n, { page: true });
const rg = c => ({ ...c, regles: c.regles.map(r => ({ ...r, nameIdx: M0.findNameIndex(r.nom) })) });
const demander = (b, it) => new Promise(ok => { att[++cid] = ok; self.postMessage({ ask: cid, b, it }); });
self.onmessage = async ({ data: m }) => { try { let o;
  if (m.rep) { att[m.rep](m.r); delete att[m.rep]; return; }
  if (m.k === 'init') { S0 = ETAT.sim(m.sim, m.sim.situations[m.sit]); n = m.n; A = m.app.map(eng); A.forEach(E => (E.z = {})); M0 = A[0] || eng({}); T = m.test; }
  if (m.k === 'eval') { const c = rg(m.ctx); o = A.map(E => { const z = E.z[m.it] ??= E.evalPlan([], REF, m.it); return m.b.map(b => { const x = E.evalPlan(b, c, m.it); return { q: pct(x.q, z.q), t: pct(x.t, z.t), tr: Float64Array.from(x.tr) }; }); }); }
  if (m.k === 'chef') { const c = rg(m.ctx), st = M0.etat(0, c.regles, !!c.rep, !!c.parvis), fixe = new Set(Object.keys(M0.brinsRegles(c.regles)).map(Number));
    c.filtres.forEach(e => { const x = e < 0 ? ~e : e; st.openLoc[x] = e < 0 ? 1 : 0; fixe.add(x); });
    o = await OPT.chercher({ S: S0, open0: st.openLoc, fixe, departs: m.departs, max: m.max, evalue: demander, etape: (...e) => self.postMessage({ etape: e }) }); }
  if (m.k === 'cmp') { const c = rg(m.ctx); o = T.map(t => { const E = eng(t), z = E.evalPlan([], REF), r = m.plans.map(b => { const x = E.evalPlan(b, c); self.postMessage({ av: 1 }); return { q: pct(x.q, z.q), int: pct(x.t, z.t), vcom: pct(x.v, z.v) }; }); return r; }); }
  self.postMessage({ o });
} catch (e) { self.postMessage({ err: String(e && e.message || e) }); } }`;
/* plans déjà étudiés, proposés comme points de départ */
const departs = () => [Object.fromEntries(X_.su.map(r => [r.n, r.l])), ...VL.filter(v => v.brins && !v.interdits.length).map(v => OPT.parRue(D.sim, v.brins))];
async function recalcul() {
  if (RC) return;
  RCE = null;
  const sg0 = sig(),
    max = S.dose.su,
    ctx = { regles: rmap(), rep: S.rep, parvis: S.rep, l15: S.l15, interdits: [], filtres: S.dose.bFi, lent: S.dose.lent },
    tir = [{}, ...D.tir.app].slice(0, 4),
    W = Math.max(1, Math.min(4, navigator.hardwareConcurrency || 4)),
    url = URL.createObjectURL(new Blob([psrc], { type: 'text/javascript' })),
    ws = Array.from({ length: W + 1 }, () => new Worker(url)),
    chef = ws[W];
  let rej0;
  const me = (RC = {
    p: 0,
    t: 'Préparation',
    fin() {
      clearInterval(hor);
      ws.forEach(w => w.terminate());
      URL.revokeObjectURL(url);
      rej0?.('stop');
    },
  });
  hor = setInterval(avance, 1000);
  alertes();
  const t0 = performance.now(),
    stop = new Promise((_, j) => (rej0 = j));
  stop.catch(() => {});
  /* part de chaque phase dans la durée totale, mesurée par mesure_recherche.js */
  const part = p => {
      me.p = Math.max(me.p, Math.min(0.99, p));
      if (me.p > 0.12) me.finA = performance.now() + ((performance.now() - t0) / me.p) * (1 - me.p);
      avance();
    },
    suivre = ([k, i, n, x]) => {
      me.t = k === 'depart' ? 'Points de départ' : k === 'essai' ? `Essai de rues, passage ${i} sur ${n}` : `Mise ensemble, passage ${i} sur ${n}`;
      part(k === 'depart' ? 0.03 : 0.08 + (0.6 * (i - 1 + (k === 'essai' ? x * 0.7 : 0.7))) / n);
    };
  let fait = 0;
  const dem = (w, m, ask) =>
    Promise.race([
      stop,
      new Promise((ok, ko) => {
        w.onmessage = ({ data: d }) => {
          if (d.etape) return suivre(d.etape);
          if (d.ask) return ask(d).then(r => w.postMessage({ rep: d.ask, r }), ko);
          if (d.av) return part(0.68 + (0.3 * ++fait) / (D.tir.test.length * 3));
          d.err ? ko(d.err) : ok(d.o);
        };
        w.onerror = e => ko(e.message || 'erreur');
        w.postMessage(m);
      }),
    ]);
  const tous = f => Promise.all(ws.slice(0, W).map((w, i) => dem(w, f(i)))),
    /* remis dans l'ordre des tirages : le résultat ne dépend pas du nombre de fils */
    ordre = l => l[0].flatMap((_, j) => l.map(x => x[j])).filter(x => x !== undefined);
  try {
    const ini = (a, t) => ({ k: 'init', sim: SIMC, sit: S.sit, n: C.length, app: a, test: t });
    await Promise.all([tous(i => ini(tir.filter((_, j) => j % W === i), D.tir.test.filter((_, j) => j % W === i))), dem(chef, ini([], []))]);
    const x = await dem(chef, { k: 'chef', ctx, max, departs: departs() }, async ({ b, it }) => {
      const R = ordre(await tous(() => ({ k: 'eval', ctx, b, it })));
      return b.map((_, i) => {
        const tr = new Float64Array(E0.length);
        R.forEach(r => r[i].tr.forEach((v, j) => (tr[j] += v / R.length)));
        return { q: R.reduce((s, r) => s + r[i].q, 0) / R.length, t: R.reduce((s, r) => s + r[i].t, 0) / R.length, tr };
      });
    });
    me.t = 'Contrôle sur 6 autres tirages';
    const meme = (a, b) => a.slice().sort().join() === b.slice().sort().join(),
      P = [[], x.origine.brins, x.brins].filter((b, i, l) => l.findIndex(y => meme(y, b)) === i);
    fait = (3 - P.length) * D.tir.test.length;
    const V = ordre(await tous(() => ({ k: 'cmp', ctx, plans: P }))),
      st = f => {
        const a = V.map(f),
          m = a.reduce((p, q) => p + q, 0) / a.length;
        return [m, Math.sqrt(a.reduce((p, q) => p + (q - m) ** 2, 0) / (a.length - 1)), a.filter(y => Math.sign(y) === Math.sign(m)).length / a.length];
      },
      mes = i => Object.fromEntries(['q', 'int', 'vcom'].map(k => [k, st(v => v[i][k])])),
      note = i => OPT.note(mes(i).q[0], mes(i).int[0], 0),
      /* meilleur sur les tirages de contrôle ; il doit battre « votre changement seul » nettement, sinon rien n'est proposé */
      mieux = P.map((_, i) => i).slice(1).sort((a, b) => note(a) - note(b))[0],
      gain = mieux ? st(v => v[mieux].q - v[0].q) : [0, 0, 1],
      bon = !!mieux && sens(gain, 1) < 0 && note(mieux) < note(0);
    RC_S = (performance.now() - t0) / 1000;
    me.fin();
    RC = null;
    S.plan = { brins: bon ? P[mieux] : [], bon, seul: mes(0), ms: mes(bon ? mieux : 0), gain, n: V.length, app: tir.length, sig: sg0, s: Math.round(RC_S) };
    upd(true);
    if ($('dlg').open) pane();
  } catch (e) {
    if (RC !== me) return;
    me.fin();
    RC = null;
    RCE = String(e);
    alertes();
  }
}
let RC_S = 0,
  hor = 0;
/* texte et barre d'avancement, mis à jour sans redessiner le bandeau */
const resteTxt = () => {
  if (!RC?.finA) return 'estimation du temps…';
  const s = Math.ceil((RC.finA - performance.now()) / 5e3) * 5;
  return s <= 5 ? 'presque fini' : s < 90 ? `encore environ ${s} s` : `encore environ ${Math.round(s / 60)} min`;
};
function avance() {
  const z = $('al').querySelector('.av');
  if (!z || !RC) return;
  z.querySelector('progress').value = RC.p;
  z.querySelector('.avp').textContent = Math.floor(RC.p * 100) + ' %';
  z.querySelector('.avt').textContent = RC.t;
  z.querySelector('.avr').textContent = resteTxt();
}
