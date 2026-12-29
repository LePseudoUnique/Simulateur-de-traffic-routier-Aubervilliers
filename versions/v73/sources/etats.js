/* États de la ville (v73). Chaque situation donne deux listes de changements [brin fermé ou -1, brin ouvert ou -1] :
   ref = la ville à laquelle on compare, act = la ville étudiée. Elles viennent de calcul/etat_des_rues.csv (etat73.py).
   poser(edges, sit, rendus) rend une copie des brins ; rendus = brins à rouvrir dans les filtres (plan à 20 filtres). */
const ETAT = {
  brins: l => l.flatMap(([c, o]) => [...c >= 0 ? [c] : [], ...o >= 0 ? [~o] : []]),
  seul: s => JSON.stringify(s.ref) !== JSON.stringify(s.act),
  poser(edges, sit, rendus) {
    const E = edges.map(e => e.slice(0)), x = rendus && new Set(rendus);
    E.forEach((e, i) => { for (const k of [2, 3]) { if (x && x.has(i)) e[k] = (e[k] & ~12) | (e[k] & 1 ? 12 : 0); e[k] |= e[k] & 1 ? 16 : 0; } });
    const f = (l, bits) => l.forEach(([c, o]) => { for (const k of [2, 3]) { const av = c >= 0 ? E[c][k] & bits : bits; if (c >= 0) E[c][k] &= ~bits; if (o >= 0) E[o][k] |= av; } });
    f(sit.ref, 1); f(sit.act, 30); return E;
  },
  sim(S, sit, rendus) { return { ...S, edges: ETAT.poser(S.edges, sit, rendus), params: { ...S.params, etat_seul: ETAT.seul(sit) ? 1 : 0 } }; }
};
if (typeof module !== 'undefined') module.exports = ETAT;
