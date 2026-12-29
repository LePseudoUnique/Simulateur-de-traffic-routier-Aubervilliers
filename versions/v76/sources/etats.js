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
  sim(S, sit, rendus) { return { ...S, edges: ETAT.poser(S.edges, sit, rendus), params: { ...S.params, etat_seul: ETAT.seul(sit) ? 1 : 0 } }; },
  /* v76 : le même réseau à une autre heure. k = trafic de l'heure / trafic de l'heure de pointe moyenne (calcul/profil_journee.csv).
     Les trajets sont multipliés par k. Le trafic de fond passe par les deux valeurs déjà réglées, pointe et journée : k = 1 redonne exactement l'heure de pointe,
     k = 0,875 exactement le réglage « En journée ». La page n'utilise pas le calcul annexe de la journée fait en pointe : une seule itération, pour aller plus vite. */
  heure(R, k) {
    const P = R.params, J = P.offpeak_demand_factor / P.peak_demand_factor;
    return { ...R, params: { ...P, peak_demand_factor: P.peak_demand_factor * k, offpeak_iters: 1 }, edges: R.edges.map(e => { e = e.slice(0); const a = e[17], b = e[18]; e[18] = k >= J ? a + (b - a) * (k - J) / (1 - J) : a * k / J; return e; }) };
  }
};
if (typeof module !== 'undefined') module.exports = ETAT;
