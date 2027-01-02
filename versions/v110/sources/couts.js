/* Coût des aménagements (v106) : calcul seul, sans affichage. Le même code sert à la page et aux contrôles (node).
   R = D.couts (calcul/couts_regles.json et couts_prix.csv). Une quantité = [basse, haute] : pour les rues, [nombre de rues, nombre de tronçons]. */
const COUT = {
  unitaire: (R, k) => ['bas', 'haut'].map((b, i) => Object.entries(R.elements[k][b]).reduce((s, [p, n]) => s + n * R.prix[p].p[i], 0)),
  /* Q = { sens: [12, 24], filtre: [3, 3]… } */
  total(R, Q) {
    const l = Object.entries(Q).filter(([, q]) => q[1]).map(([k, q]) => { const u = COUT.unitaire(R, k); return { k, q, u, t: [q[0] * u[0], q[1] * u[1]] }; });
    return { l, t: l.reduce((a, x) => [a[0] + x.t[0], a[1] + x.t[1]], [0, 0]) };
  },
  arbres: (R, a, b) => [a * R.prix[R.arbre.bas].p[0], b * R.prix[R.arbre.haut].p[1]],
  /* deux chiffres qui comptent : 5 184 devient 5 200 */
  arrondi(x) { if (!x) return 0; const p = 10 ** Math.max(0, Math.floor(Math.log10(x)) - 1); return Math.round(x / p) * p; },
};
if (typeof module !== 'undefined') module.exports = COUT;
