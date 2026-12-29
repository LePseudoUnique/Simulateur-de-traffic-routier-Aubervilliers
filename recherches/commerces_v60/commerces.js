/* Impact estimé sur les commerces. Entrées : liste des commerces, trafic par tronçon avant / après (véh/h).
   Aucune étude ne donne une loi trafic -> ventes : les bornes viennent d'études, la proportionnalité est une convention. */
var COMMERCE_HYP = {
  bornes: { standard: [-10, 0, 8], automobile: [-10, -4, 0] },   // % : prudent, central, optimiste, pour une rue vidée de son trafic
  auto: ['automobile', 'equipement_lourd'],
  seuilTrafic: 50,      // véh/h : en dessous, la rue est déjà calme
  seuilVariation: 0.2,  // 20 % : en dessous, pas de changement compté
  partInterne: 0.5      // part de l'effet qui ne fait que déplacer des ventes entre rues de la ville
};
function commerceImpact(data, before, after, opt) {
  var H = Object.assign({}, COMMERCE_HYP, opt || {}), r = { rues: {}, total: 0, calmes: 0, charges: 0, brut: [0, 0, 0], net: [0, 0, 0] }, W = 0, s = [0, 0, 0];
  data.commerces.forEach(function (c) {
    var fam = data.familles[c[2]], w = c[3], seg = c[4], b = seg < 0 ? 0 : before[seg] || 0, a = seg < 0 ? 0 : after[seg] || 0;
    W += w; r.total++;
    if (Math.max(a, b) < H.seuilTrafic) return;
    var dv = b > 0 ? (a - b) / b : 1;
    if (Math.abs(dv) < H.seuilVariation) return;
    var x = r.rues[seg] || (r.rues[seg] = { n: 0, w: 0, trafic: dv, s: [0, 0, 0] }); x.n++; x.w += w;
    if (dv > 0) { r.charges++; return; }                          // rue plus chargée : comptée, non chiffrée
    r.calmes++;
    H.bornes[H.auto.indexOf(fam) >= 0 ? 'automobile' : 'standard'].forEach(function (p, k) { var v = -dv * p * w; x.s[k] += v; s[k] += v; });
  });
  for (var k in r.rues) r.rues[k].variation = r.rues[k].trafic < 0 ? r.rues[k].s.map(function (v) { return v / r.rues[k].w; }) : null;
  r.brut = s.map(function (v) { return W ? v / W : 0; });
  r.net = r.brut.map(function (v) { return v * (1 - H.partInterne); });
  return r;
}
if (typeof module !== 'undefined') module.exports = { commerceImpact: commerceImpact, COMMERCE_HYP: COMMERCE_HYP };
