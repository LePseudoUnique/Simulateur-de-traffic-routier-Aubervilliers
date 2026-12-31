/* CO2 et accidents (v81). Le même code sert au calcul sur 5 tirages (climat_tirages.js) et à la page.
   Paramètres et sources : calcul/parametres_co2_accidents.json. Méthode : methode_co2_accidents.md. */
const CLIM = {
  /* consommation aux 100 km (litres, ou kWh pour ele) selon la vitesse moyenne */
  conso: v => ({
    ess: (24.5 - 0.019 * v + 0.0019 * v * v) / (1 + 0.077 * v - 2.5e-4 * v * v),
    die: (19.5 + 0.187 * v - 8.2e-4 * v * v) / (1 + 0.105 * v - 6.3e-4 * v * v),
    ele: (6.43 + 0.0326 * v) / (1 - 0.0046 * v),
  }),
  /* grammes de CO2e par km pour la voiture moyenne du parc */
  gkm(v, p) {
    const c = CLIM.conso(Math.min(p.vmax, Math.max(p.vmin, v))), k = p.milliards_km_2024, h = p.hybrides, g = p.kg_par_unite, x = p.evolution_2015_2024;
    const e = c.ess * x.ess * g.ess, d = c.die * x.die * g.die, el = c.ele * g.ele;
    return (10 * (e * (k.ess + h.hnr * k.hnr + h.hr * k.hr) + d * k.die + el * k.ele)) / (k.ess + k.die + k.hnr + k.hr + k.ele);
  },
  /* kg de CO2e par heure : [tout le réseau calculé, dont la ville hors autoroutes] */
  co2(E, N, z, p) {
    let tot = 0, ville = 0;
    E.forEach((e, i) => {
      const q = z.usageEdges[i] * z.scaleMult;
      if (!(q > 0) || !(z.tt[i] > 0 && z.tt[i] < 1e8)) return;
      const x = ((q * e[4]) / 1e6) * CLIM.gkm((3.6 * e[4]) / z.tt[i], p);
      tot += x;
      if (N[e[0]][2] && N[e[1]][2] && !(e[11] & 2048)) ville += x;
    });
    return [tot, ville];
  },
  /* accidents corporels attendus par an, pour chaque exposant : {avant, apres, v : variance de l'écart due au petit nombre d'accidents par rue}
     f0, f1 : trafic par tronçon ramené à l'heure de pointe */
  risque(R, f0, f1) {
    const o = {};
    for (const n in R.niv) {
      const r = R.niv[n], s = f => (f > 0 ? Math.max(f, R.mini) ** r.b : 0);
      let a = 0, b = 0, v = 0;
      R.troncons.forEach((i, k) => { const x = r.w[k] * s(f0(i)), y = r.w[k] * s(f1(i)); a += x; b += y; v += ((y - x) * r.e[k]) ** 2; });
      o[n] = { avant: a, apres: b, v };
    }
    return o;
  },
  /* écart moyen en accidents par an et sa marge : tirages, exposant et petit nombre d'accidents. T = un résultat de risque() par tirage */
  ecartRisque(T, sdSeul = 0) {
    const n = T.length, moy = a => a.reduce((x, y) => x + y, 0) / a.length, d = k => T.map(t => t[k].apres - t[k].avant), c = d('central'), m = moy(c), l = moy(d('bas')), h = moy(d('haut'));
    const s1 = n > 1 ? Math.sqrt(c.reduce((x, y) => x + (y - m) ** 2, 0) / (n - 1)) : sdSeul, sd = Math.sqrt(s1 ** 2 + moy(T.map(t => t.central.v)) + ((h - l) / 2) ** 2);
    const acc = Math.sign(l) === Math.sign(m) && Math.sign(h) === Math.sign(m) ? c.filter(v => Math.sign(v) === Math.sign(m)).length / n : 0;
    return { m, sd, sdT: s1, acc, avant: moy(T.map(t => t.central.avant)) };
  },
};
if (typeof module !== 'undefined') module.exports = CLIM;
