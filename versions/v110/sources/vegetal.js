/* Place à végétaliser (v95) : calcul seul, sans affichage. Le même code sert à la page et aux contrôles (node).
   Un tronçon mesuré = { m: lectures sur photo, l: longueur, s: distances tous les « pas » mètres, a: arbres déjà là }.
   Lecture : [position 0 à 1, bord droit, bord gauche, file à droite, file à gauche, bande cyclable, 1 si nette]. Les bords sont en mètres depuis l'axe, la gauche est positive.
   Distances : [façade à droite, façade à gauche, propriété à droite, propriété à gauche]. 99 = rien à moins de 15 m, -1 = l'axe passe dedans (dessin imprécis). */
const VEG = {
  lecture: (t, f) => t.m.reduce((a, b) => (Math.abs(b[0] - f) < Math.abs(a[0] - f) ? b : a)),
  /* o = { garde: largeur laissée aux véhicules, file: une file de stationnement remplacée, ecart: erreur de lecture supposée, serre: arbres aussi serrés que la règle le permet } */
  cote(R, pas, t, o, s) {
    const x = t.l, n = t.s.length, P = [], E = a => (o.serre ? a.ecart : Math.max(a.ecart, R.ecart_constate));
    let m2 = 0, long = 0, larg = 0;
    const bande = f => {
      const q = VEG.lecture(t, f), g = s > 0, w0 = q[2] - q[1] + (o.ecart || 0) * R.marge_lecture[q[6] ? 'nette' : 'incertaine'] - o.garde,
        files = q[3] + q[4], w = Math.max(0, w0) + (o.file && files ? Math.min(R.file_stationnement, R.file_stationnement + Math.min(0, w0)) : 0);
      /* la bande est toujours contre le trottoir. Une file gardée de ce côté se décale vers la chaussée. */
      return { w: Math.max(0, w), bord: (g ? q[2] : -q[1]) + (q[g ? 4 : 3] ? R.file_stationnement : 0) };
    };
    for (let k = 0; k < n; k++) {
      const p = Math.min(x, k * pas), b = bande(p / x);
      larg += b.w / n;
      if (p < R.carrefour || p > x - R.carrefour || b.w < R.bande_mini) continue;
      m2 += b.w * pas; long += pas;
      const c = b.bord - b.w / 2, F = t.s[k][s > 0 ? 1 : 0], L = t.s[k][s > 0 ? 3 : 2];
      if (F < 0 || (L >= 0 && L - c < R.limite_propriete)) continue;
      const A = R.arbres.filter(a => b.w >= a.bande && F - c >= a.facade).at(-1);
      if (!A || t.a.some(([u, v]) => Math.hypot(u - p, v - s * c) < E(A))) continue;
      const d = P.at(-1);
      if (d && p - d.p < Math.max(E(A), E(d.a))) continue;
      P.push({ p, o: s * c, a: A });
    }
    return { s, long, m2, larg, arbres: P, ombre: P.reduce((z, q) => z + (Math.PI * q.a.houppier ** 2) / 4, 0) };
  },
  /* le meilleur côté de la rue. Une file de stationnement n'est remplacée que si elle fait gagner assez d'arbres (gain_mini : un arbre pour tant de places). */
  troncon(R, pas, t, o) {
    const mieux = f => {
        const a = VEG.cote(R, pas, t, { ...o, file: f }, 1), b = VEG.cote(R, pas, t, { ...o, file: f }, -1);
        return b.arbres.length > a.arbres.length || (b.arbres.length === a.arbres.length && b.ombre > a.ombre) ? b : a;
      },
      sans = { ...mieux(false), places: 0 };
    if (!o.file || !t.m.some(q => q[3] + q[4])) return sans;
    const avec = mieux(true), places = Math.round(avec.long / R.place_longueur);
    return (avec.arbres.length - sans.arbres.length) * R.gain_mini >= places && avec.arbres.length > sans.arbres.length ? { ...avec, places } : sans;
  },
  /* valeur centrale, et valeurs avec la rue plus étroite ou plus large que lu sur la photo */
  fourchette: (R, pas, t, o) => [0, -1, 1].map(ecart => VEG.troncon(R, pas, t, { ...o, ecart })),
};
if (typeof module !== 'undefined') module.exports = VEG;
