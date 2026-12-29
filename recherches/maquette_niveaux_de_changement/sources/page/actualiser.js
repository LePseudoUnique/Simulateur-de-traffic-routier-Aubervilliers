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
  if (m.k === 'eval') { const c = rg(m.ctx); o = A.map(E => { const z = E.z[m.it] ??= E.evalPlan([], REF, m.it); return m.b.map((b, i) => { const x = E.evalPlan(b, m.mel ? { ...c, ...m.mel[i] } : c, m.it); return { q: pct(x.q, z.q), t: pct(x.t, z.t), tr: Float64Array.from(x.tr) }; }); }); }
  if (m.k === 'chef') { const c = rg(m.ctx), st = M0.etat(0, c.regles, !!c.rep, !!c.parvis), fixe = new Set(Object.keys(M0.brinsRegles(c.regles)).map(Number));
    c.filtres.forEach(e => { const x = e < 0 ? ~e : e; st.openLoc[x] = e < 0 ? 1 : 0; fixe.add(x); });
    o = await OPT.chercher({ S: S0, open0: st.openLoc, fixe, departs: m.departs, laisse: m.laisse, lim: m.lim, max: m.max, evalue: demander, etape: (...e) => self.postMessage({ etape: e }) }); }
  if (m.k === 'cmp') { const c = rg(m.ctx); o = T.map(t => { const E = eng(t), z = E.evalPlan([], REF), r = m.plans.map(p => { const x = E.evalPlan(p.b, { ...c, ...p.mel }); self.postMessage({ av: 1 }); return { q: pct(x.q, z.q), int: pct(x.t, z.t), vcom: pct(x.v, z.v) }; }); return r; }); }
  self.postMessage({ o });
} catch (e) { self.postMessage({ err: String(e && e.message || e) }); } }`;
/* points de départ : la liste actuelle, puis des plans déjà étudiés. La recherche garde le meilleur et l'améliore. */
const departs = cur => [...(cur.length ? [OPT.parRue(D.sim, cur)] : []), Object.fromEntries(X_.su.map(r => [r.n, r.l])), ...VL.filter(v => v.brins && !v.interdits.length).map(v => OPT.parRue(D.sim, v.brins))];
async function recalcul() {
  if (RC) return;
  RCE = null;
  const d = doseS3(),
    N = d.niv > 0 ? NIV[d.niv] : null;
  /* rues gardées : posées d'office. Les autres rues de la liste : point de départ de la recherche. */
  const nk = new Set(gardees().map(p => p.n)),
    garde = e => nk.has(nomB(e < 0 ? ~e : e)),
    cur = S.dose.bSu.filter(e => !garde(e)),
    laisse = S.laisse.filter(n => n[0] !== '#'),
    non = new Set(S.laisse),
    mel0 = S.mel.map(m => ({ ...m })),
    melG = mel0.filter(m => m.g),
    prop0 = S.prop.map(p => ({ ...p })),
    sg0 = sig(),
    max = S.dose.su,
    ctx = { regles: rmap(), rep: S.rep, parvis: S.rep, l15: S.l15, interdits: [], filtres: [], lent: [] },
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
      part(k === 'depart' ? p0 + 0.03 : p0 + 0.05 + ((0.63 - p0) * (i - 1 + (k === 'essai' ? x * 0.7 : 0.7))) / n);
    };
  let fait = 0,
    p0 = 0.03;
  const dem = (w, m, ask) =>
    Promise.race([
      stop,
      new Promise((ok, ko) => {
        w.onmessage = ({ data: d }) => {
          if (d.etape) return suivre(d.etape);
          if (d.ask) return ask(d).then(r => w.postMessage({ rep: d.ask, r }), ko);
          if (d.av) return part(0.68 + (0.3 * ++fait) / (D.tir.test.length * 4));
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
    /* ----- 1. le mélange : quartiers à filtres et 20 km/h, choisis par essais dans les limites du niveau ----- */
    const reglees = new Set([...S.rules.map(q => q.nom), ...laisse]),
      seules = prop0.filter(p => p.k),
      /* deux bases de rues : la liste actuelle, et les rues déjà étudiées (pour ne pas rester bloqué sur une petite liste quand le niveau monte) */
      etudiees = [...seules, ...entrees(X_.su).filter(p => !nk.has(p.n) && !reglees.has(p.n)).slice(0, max)];
    let base = prop0.length > nk.size ? prop0 : etudiees;
    const
      /* un plan complet : rues + mélange, prêt pour le moteur */
      compo = (prop, M) => {
        const c = planListe(S.sit, prop, M);
        return { M, b: c.bSu, mel: { filtres: c.bFi, lent: c.lent } };
      },
      moy = (R, i) => ({ q: R.reduce((s, r) => s + r[i].q, 0) / R.length, t: R.reduce((s, r) => s + r[i].t, 0) / R.length }),
      essaiM = async (l, it) => {
        const o = [];
        for (let i = 0; i < l.length; i += 3) {
          const p = l.slice(i, i + 3),
            R = ordre(await tous(() => ({ k: 'eval', ctx, b: p.map(c => c.b), mel: p.map(c => c.mel), it })));
          p.forEach((c, j) => o.push({ ...c, ...moy(R, j) }));
          part(Math.min(p0 - 0.01, me.p + (0.02 * p.length) / 3));
        }
        return o;
      };
    let M = mel0,
      lim;
    if (N) {
      p0 = N.q || N.v ? 0.2 : 0.05;
      me.t = 'Choix du mélange';
      const [z] = await essaiM([compo(seules, melG)], 25);
      /* la limite du niveau s'ajoute à ce que coûtent déjà les choix de l'utilisateur */
      lim = N.t + Math.max(0, z.t);
      const J = c => OPT.note(c.q, c.t, 0, lim) + c.M.length,
        libreQ = melQ(melG).length,
        Q = X_.quartiers.map((_, k) => k).filter(k => N.q > libreQ && !X_.horsNiveaux.includes(k) && !non.has('#q' + k) && !melG.some(m => m.t === 'q' && m.k === k)),
        v0 = melV(melG),
        VV = v0 || non.has('#v') ? [] : [1, 2].filter(v => v <= N.v),
        q_ = k => ({ t: 'q', k, g: false }),
        v_ = v => ({ t: 'v', k: v, g: false }),
        un = await essaiM([compo(base, melG), ...Q.map(k => compo(base, [...melG, q_(k)]))], 12),
        /* les quartiers les plus utiles d'abord, sans juger encore l'allongement : il est jugé sur l'ensemble */
        bons = un.slice(1).map((c, i) => ({ k: Q[i], g: c.q - un[0].q })).filter(c => c.g < -0.5).sort((a, b) => a.g - b.g).slice(0, N.q - libreQ),
        ens = [melG, ...bons.map((_, i) => [...melG, ...bons.slice(0, i + 1).map(c => q_(c.k))])],
        tousM = ens.flatMap(e => [e, ...VV.map(v => [...e, v_(v)])]),
        cles = new Set(),
        fin = [mel0.filter(m => m.g || N), ...tousM].filter(m => !cles.has(m.map(x => melCle(x) + x.k).sort().join()) && cles.add(m.map(x => melCle(x) + x.k).sort().join()));
      if (fin.length > 1) M = (await essaiM(fin.map(m => compo(base, m)), 20)).sort((a, b) => J(a) - J(b))[0].M;
      else M = melG;
      if (base !== etudiees) {
        const l = [melG, M].filter((m, i) => !i || m !== melG),
          r = await essaiM([compo(base, M), ...l.map(m => compo(etudiees, m))], 20),
          b = r.slice(1).sort((u, v) => J(u) - J(v))[0];
        if (J(b) < J(r[0]) - 0.5) {
          base = etudiees;
          M = b.M;
        }
      }
    }
    /* ----- 2. les sens uniques, avec ce mélange ----- */
    const socle = compo(seules, M),
      CB = compo(base, M),
      ctx2 = { ...ctx, filtres: [...socle.mel.filtres, ...socle.b], lent: socle.mel.lent };
    const x = await dem(chef, { k: 'chef', ctx: ctx2, max, lim, departs: departs(CB.b.filter(e => !garde(e))), laisse }, async ({ b, it }) => {
      const R = ordre(await tous(() => ({ k: 'eval', ctx: ctx2, b, it })));
      return b.map((_, i) => {
        const tr = new Float64Array(E0.length);
        R.forEach(r => r[i].tr.forEach((v, j) => (tr[j] += v / R.length)));
        return { q: R.reduce((s, r) => s + r[i].q, 0) / R.length, t: R.reduce((s, r) => s + r[i].t, 0) / R.length, tr };
      });
    });
    me.t = 'Contrôle sur 6 autres tirages';
    const meme = (a, b) => a.slice().sort().join() === b.slice().sort().join(),
      memeM = (a, b) => meme(a.map(m => melCle(m) + m.k), b.map(m => melCle(m) + m.k)),
      avec = (b, m) => ({ b: [...socle.b, ...b], u: b, M: m, mel: m === M ? socle.mel : compo(seules, m).mel }),
      /* plans contrôlés : vos choix seuls, votre liste actuelle, le point de départ, la proposition */
      P = [{ ...avec([], melG) }, { ...compo(prop0, mel0), u: cur }, avec(x.origine.brins, M), avec(x.brins, M)].filter((p, i, l) => l.findIndex(y => meme(y.u, p.u) && memeM(y.M, p.M)) === i);
    fait = (4 - P.length) * D.tir.test.length;
    const V = ordre(await tous(() => ({ k: 'cmp', ctx, plans: P.map(({ b, mel }) => ({ b, mel })) }))),
      st = f => {
        const a = V.map(f),
          m = a.reduce((p, q) => p + q, 0) / a.length;
        return [m, Math.sqrt(a.reduce((p, q) => p + (q - m) ** 2, 0) / (a.length - 1)), a.filter(y => Math.sign(y) === Math.sign(m)).length / a.length];
      },
      mes = i => Object.fromEntries(['q', 'int', 'vcom'].map(k => [k, st(v => v[i][k])])),
      tS = mes(0).int[0],
      limC = N ? N.t + Math.max(0, tS) : undefined,
      note = i => OPT.note(mes(i).q[0], mes(i).int[0], 0, limC),
      jv = i => v => OPT.note(v[i].q, v[i].int, 0, limC),
      /* la liste actuelle ne change que pour une autre nettement meilleure sur les tirages de contrôle (transit et durée des trajets ensemble).
         Une liste qui ne fait pas mieux que les choix de l'utilisateur seuls n'est pas proposée. */
      ic = P.findIndex(p => meme(p.u, cur) && memeM(p.M, mel0)),
      gagne = (i, r) => sens(st(v => jv(i)(v) - jv(r)(v)), 1) < 0,
      ordreN = P.map((_, i) => i).filter(i => i && i !== ic).sort((a, b) => note(a) - note(b)),
      /* si le niveau vient de changer, l'utilisateur demande une autre réponse : la meilleure en moyenne suffit */
      /* pareil si la liste actuelle dépasse la limite du niveau : elle n'est gardée que si rien d'autre ne convient */
      autreNiv = N && (S.nivF !== d.niv || (ic >= 0 && mes(ic).int[0] > limC + 0.5)),
      mieux = ordreN.find(i => (autreNiv ? note(i) < note(ic) : gagne(i, ic)) && gagne(i, 0)) ?? (!ic || gagne(ic, 0) || sens(st(v => v[ic].q - v[0].q), 1) < 0 ? ic : 0),
      garde0 = mieux === ic,
      bon = mieux > 0,
      /* au moins une rue différente ? sert au texte */
      avant = parRue(cur),
      apres = parRue(P[mieux].u),
      noms = [...new Set([...Object.keys(avant), ...Object.keys(apres)])],
      diff = {
        plus: noms.filter(n => !avant[n]),
        moins: noms.filter(n => !apres[n]),
        autre: noms.filter(n => avant[n] && apres[n] && avant[n].slice().sort().join() !== apres[n].slice().sort().join()),
      };
    RC_S = (performance.now() - t0) / 1000;
    me.fin();
    RC = null;
    /* la proposition entre dans la liste : c'est elle qui est simulée, et la prochaine recherche repart d'elle */
    if (!garde0) {
      S.prop = [...gardees(), ...deBrins(P[mieux].u)];
      S.mel = P[mieux].M.map(m => ({ ...m }));
      S.dose = { ...d, ...planListe(S.sit) };
      const lus = S.dose.bSu;
      if (!meme(lus, P[mieux].b)) {
        S.dose.bSu = P[mieux].b;
        S.dose.brins = [...S.dose.bFi, ...S.dose.bSu];
      }
    }
    const mm = P[mieux].M;
    diff.mel = memeM(mm, mel0) ? '' : [melQ(mm).join() !== melQ(mel0).join() && (melQ(mm).length ? `${plur(nbF(melQ(mm)), 'filtre', 'filtres')} (${plur(melQ(mm).length, 'quartier', 'quartiers')})` : 'filtres retirés'), melV(mm) !== melV(mel0) && (melV(mm) ? V20N[melV(mm)] : '20 km/h retiré')].filter(Boolean).join(', ');
    S.nivF = d.niv;
    S.plan = { bon, garde: garde0, diff, lim: N ? limC : null, seul: mes(0), avant: ic > 0 ? mes(ic) : null, ms: mes(mieux), n: V.length, app: tir.length, sig: sg0, s: Math.round(RC_S) };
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
