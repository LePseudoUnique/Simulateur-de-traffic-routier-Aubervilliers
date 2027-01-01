/* CO2 absorbé par des arbres (v101) : calcul seul, sans affichage. Le même code sert à la page et aux contrôles (node).
   R = calcul/carbone_arbres.json. ombre = surface des houppiers adultes en m², n = nombre d'arbres. Tout est en kg de CO2. */
const CARB = {
  /* kg de CO2 par m² de houppier et par an : [bas, central, haut] */
  taux(R) {
    const { central: c, erreur_type: e } = R.carbone_m2_an;
    return [c - 2 * e, c, c + 2 * e].map(x => x * R.co2_par_carbone);
  },
  bilan(R, n, ombre) {
    const [b, c, h] = CARB.taux(R).map(t => t * ombre), vie = x => x * R.part_houppier_moyenne * R.duree_ans, P = R.plantation_kg;
    return { an: c, bas: b, haut: h, plante: n * P.central, net: vie(c) - n * P.central, netBas: vie(b) - n * P.haut, netHaut: vie(h) - n * P.bas };
  },
};
if (typeof module !== 'undefined') module.exports = CARB;
