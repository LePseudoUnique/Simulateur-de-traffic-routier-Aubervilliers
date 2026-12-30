/* Curseurs : transforme { su, fi, v20 } (positions) en plan pour le moteur. Partagé par la page et les programmes de mesure.
   su  = nombre de rues en sens unique, dans l'ordre de D.dose.su (la plus utile d'abord) ;
   fi  = nombre de quartiers avec filtres, dans l'ordre de D.dose.quartiers ; un quartier est posé en entier, sinon un raccourci se rouvre ;
   v20 = 0 rien, 1 abords des écoles et crèches, 2 toute la zone 20 km/h du projet. */
const DOSE = (() => {
  /* S = réseau déjà mis dans la situation choisie (ETAT.sim), X = D.dose, acces = OPT.acces(S) */
  /* d.brinsF : filtres donnés un à un (brins fermés, ~brins ouverts), au lieu de quartiers entiers */
  function plan(S, X, OPT, d) {
    const E = S.edges, base = S.params.etat_seul ? 16 : 1, groupes = [];
    if (d.brinsF) groupes.push(d.brinsF);
    else for (let k = 0; k < d.fi; k++) {
      const g = [], pris = new Set();
      X.brinsQ[k].forEach(e => { const a = !!(E[e][2] & base), b = !!(E[e][2] & 4); if (a !== b) g.push(a ? e : ~e); });
      groupes.push(g);
    }
    const ferme = new Set(groupes.flat().filter(e => e >= 0)), ouvre = new Set(groupes.flat().filter(e => e < 0).map(e => ~e));
    const bFi = groupes.flat(), brins = [...bFi], saute = [];
    let bSu = [];
    if (d.su) {
      const op = E.map(e => (E[0], e[3] & base ? 1 : 0)); ferme.forEach(e => (op[e] = 0)); ouvre.forEach(e => (op[e] = 1));
      const A = OPT.acces(S, op);
      X.su.slice(0, d.su).forEach(r => {
        /* un filtre déjà posé sur le tronçon passe avant le sens unique */
        const l = r.l.filter(([c, g]) => op[c] && !ferme.has(g) && !ouvre.has(c));
        r.pose = l;
      });
      const L = X.su.slice(0, d.su).map(r => r.pose), o = A.build([...L, ...L]) /* deux passages : un tronçon refusé au premier peut passer une fois le reste de la rue posé */, mis = new Set(o.filter(e => e >= 0));
      X.su.slice(0, d.su).forEach(r => { if (!r.l.some(([c]) => mis.has(c))) saute.push(r.n); });
      brins.push(...o); bSu = o;
    }
    const lent = d.v20 ? X.lent[d.v20 - 1] : [], tot = X.filtres.at(-1);
    return { brins, bFi, bSu, lent, saute, parts: [d.su / X.su.length, (d.brinsF ? 0 : X.filtres[d.fi] / tot), d.v20 ? X.lent[d.v20 - 1].length / X.lent[1].length : 0] };
  }
  return { plan };
})();
if (typeof module !== 'undefined') module.exports = DOSE;
