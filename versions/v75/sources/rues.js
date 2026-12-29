/* Trafic rue par rue (v74). Le même code sert au calcul sur 5 tirages (situations75.js) et à la page.
   Trafic d'une rue = moyenne de ses tronçons dans la ville, pondérée par la longueur, deux sens additionnés, en voitures par heure. */
const RUES = {
  /* seuils pour dire qu'une rue se charge ou s'allège nettement (choix, pas mesures) */
  S: { mini: 50, ecart: 20, part: .2, long: 80, accord: .8 },
  liste(C, E, N) {
    const o = {}, vu = new Set();
    E.forEach(e => { const i = e[13]; if (i < 0 || vu.has(i) || e[11] & 2 || e[11] & 4096 || !(N[e[0]][2] || N[e[1]][2])) return; vu.add(i); const n = C[i].nom; if (!n || n === '(sans nom)') return; const r = o[n] ??= { nom: n, l: 0, s: [] }; r.l += e[4]; r.s.push([i, e[4]]); });
    return Object.values(o).filter(r => r.l >= RUES.S.long).map(r => ({ ...r, i: r.s.reduce((a, b) => b[1] > a[1] ? b : a)[0] }));
  },
  moyennes: (L, f) => L.map(r => r.s.reduce((a, [i, l]) => a + f(i) * l, 0) / r.l),
  /* T = un élément par tirage : {r: moyennes de référence, a: moyennes étudiées}. Rend {plus, moins} : [nom, avant, après, écart type de l'écart, tronçon] */
  bilan(L, T, max = 8) {
    const S = RUES.S, n = T.length, x = [];
    L.forEach((r, k) => {
      const d = T.map(t => t.a[k] - t.r[k]), m = d.reduce((a, b) => a + b, 0) / n, av = T.reduce((a, t) => a + t.r[k], 0) / n, ap = av + m;
      if (Math.max(av, ap) < S.mini || Math.abs(m) < S.ecart || Math.abs(m) < S.part * av || d.filter(v => Math.sign(v) === Math.sign(m)).length < S.accord * n) return;
      x.push([r.nom, Math.round(av), Math.round(ap), n > 1 ? Math.round(Math.sqrt(d.reduce((a, v) => a + (v - m) ** 2, 0) / (n - 1))) : 0, r.i, m]);
    });
    const f = g => x.filter(v => v[5] * g > 0).sort((a, b) => g * (b[5] - a[5])).slice(0, max).map(v => v.slice(0, 5));
    return { plus: f(1), moins: f(-1) };
  }
};
if (typeof module !== 'undefined') module.exports = RUES;
