/* Ordre des rues quand un plan est réalisé en plusieurs phases. Le même code sert à la page (page/phases.js) et au calcul fait d'avance (phases_calcul.js).
   Un élément = ce qui se pose ensemble (une rue, les filtres d'un quartier, le 20 km/h). Un état = les éléments déjà posés, écrit « 0,3,7 ».
   chercher({ N, n, prio, W, evalue, memo, etape }) :
     N éléments, n phases, prio = 'vois' (ménager les rues voisines) ou 'tot' (baisser le transit plus tôt) ;
     W = poids de chaque rue nommée : sa longueur en km, 0 pour un grand axe ;
     evalue([état | 'ref', ...]) -> [{ q: transit de quartier en % par rapport à aujourd'hui, f: trafic de chaque rue nommée }], moyenne des tirages. 'ref' = la ville d'aujourd'hui ;
     memo = Map des états déjà calculés, gardée d'un appel à l'autre ; etape(part) = avancement, de 0 à 1.
   Méthode : 1. calcul de chaque élément seul, et du plan sans chaque élément ; 2. effet estimé de chaque répartition, en additionnant ces effets ;
   3. vrai calcul des TOP répartitions les mieux estimées ; 4. choix parmi elles. */
const PHASES = (() => {
  const TOP = 12, /* répartitions calculées pour de vrai */
    TOL = 0.1, /* « vois » : gêne acceptée en plus de la plus faible, pour choisir celle où le transit baisse le plus tôt */
    TOLQ = 1.5; /* « tot » : points de transit acceptés en plus du meilleur, en moyenne par phase, pour choisir celle qui gêne le moins */
  const cle = l => l.slice().sort((a, b) => a - b).join();
  /* tailles des phases : égales à un élément près, les plus grandes d'abord */
  const tailles = (N, n) => Array.from({ length: n }, (_, i) => Math.floor(N / n) + (i < N % n ? 1 : 0));
  /* gêne d'un état : voitures en plus dans les rues nommées qui ne sont pas de grands axes, x longueur (voitures.km par heure) */
  const gene = (W, f, r) => W.reduce((s, w, k) => s + (w ? w * Math.max(0, f[k] - r[k]) : 0), 0);
  async function chercher({ N, n, prio, W, evalue, memo = new Map(), etape = () => {} }) {
    const tous = Array.from({ length: N }, (_, i) => i), PLEIN = cle(tous), K = W.map((w, k) => (w ? k : -1)).filter(k => k >= 0);
    let fait = 0, prevu = 2 * N + 3 + TOP * (n - 1);
    const calculer = async l => {
      l = [...new Set(l)].filter(m => !memo.has(m));
      for (let i = 0; i < l.length; i += 2) {
        const p = l.slice(i, i + 2);
        (await evalue(p)).forEach((x, j) => memo.set(p[j], x));
        etape(Math.min(1, (fait += p.length) / prevu));
      }
    };
    const base = ['ref', '', PLEIN, ...tous.map(String), ...tous.map(i => cle(tous.filter(j => j !== i)))];
    prevu = [...new Set(base)].filter(m => !memo.has(m)).length + TOP * (n - 1);
    await calculer(base);
    const r = memo.get('ref').f, z = memo.get(''), P = memo.get(PLEIN),
      un = tous.map(i => memo.get(String(i))), sa = tous.map(i => memo.get(base[3 + N + i])),
      U = un.map(x => Float64Array.from(K, k => x.f[k] - z.f[k])), A = sa.map(x => Float64Array.from(K, k => x.f[k] - P.f[k])),
      E = new Map();
    /* effet estimé : depuis rien (chaque élément ajouté) et depuis le plan complet (chaque élément enlevé), dosés selon la part du plan déjà posée */
    const estime = S => {
      const c = cle(S);
      if (E.has(c)) return E.get(c);
      const w = S.length / N, dans = new Uint8Array(N);
      S.forEach(i => (dans[i] = 1));
      let v = 0;
      if (prio === 'tot') {
        let x = z.q, y = P.q;
        tous.forEach(i => (dans[i] ? (x += un[i].q - z.q) : (y += sa[i].q - P.q)));
        v = (1 - w) * x + w * y;
      } else
        for (let j = 0; j < K.length; j++) {
          const k = K[j];
          let x = z.f[k], y = P.f[k];
          for (let i = 0; i < N; i++) if (dans[i]) x += U[i][j]; else y += A[i][j];
          v += W[k] * Math.max(0, (1 - w) * x + w * y - r[k]);
        }
      E.set(c, v);
      return v;
    };
    const T = tailles(N, n), etats = o => { const l = []; let p = 0; for (let j = 0; j < n - 1; j++) l.push(o.slice(0, (p += T[j]))); return l; },
      fin = T.reduce((a, t) => [...a, a.at(-1) + t], [0]), phaseDe = i => fin.findIndex(f => f > i) - 1,
      vus = new Map(),
      note = o => { const e = etats(o), c = e.map(cle).join('|'); if (!vus.has(c)) vus.set(c, { e, v: e.reduce((s, x) => s + estime(x), 0) }); return vus.get(c).v; };
    /* échanges entre deux phases tant que l'estimation s'améliore, depuis plusieurs départs. Tirage au sort fixe : même demande, même réponse */
    let g = 12345;
    const alea = () => (g = (g * 1103515245 + 12345) % 2147483648) / 2147483648;
    for (let d = 0, D = Math.max(8, Math.round(360 / N)); d < D; d++) {
      const o = tous.slice();
      for (let i = N - 1; i > 0; i--) { const j = Math.floor(alea() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; }
      for (let v = note(o), bouge = true; bouge; ) {
        bouge = false;
        for (let a = 0; a < N; a++) for (let b = a + 1; b < N; b++) {
          if (phaseDe(a) === phaseDe(b)) continue;
          [o[a], o[b]] = [o[b], o[a]];
          const x = note(o);
          if (x < v - 1e-9) { v = x; bouge = true; } else [o[a], o[b]] = [o[b], o[a]];
        }
      }
    }
    const L = [...vus.values()].sort((a, b) => a.v - b.v).slice(0, TOP).map(x => x.e);
    prevu = fait + new Set(L.flat().map(cle).filter(m => !memo.has(m))).size;
    await calculer(L.flat().map(cle));
    const R = L.map(e => ({ e, q: e.reduce((s, x) => s + memo.get(cle(x)).q, 0), g: e.reduce((s, x) => s + gene(W, memo.get(cle(x)).f, r), 0) })),
      mq = Math.min(...R.map(x => x.q)), mg = Math.min(...R.map(x => x.g)),
      b = prio === 'tot' ? R.filter(x => x.q <= mq + TOLQ * (n - 1)).sort((x, y) => x.g - y.g || x.q - y.q)[0] : R.filter(x => x.g <= mg * (1 + TOL) + 1e-9).sort((x, y) => x.q - y.q || x.g - y.g)[0],
      S = [[], ...b.e, tous];
    etape(1);
    return { ordre: S.slice(1).map((x, j) => x.filter(i => !S[j].includes(i)).sort((p, q) => p - q)), gene: b.g, q: b.e.map(x => memo.get(cle(x)).q), vus: vus.size };
  }
  return { chercher, tailles, cle, gene };
})();
if (typeof module !== 'undefined') module.exports = PHASES;
