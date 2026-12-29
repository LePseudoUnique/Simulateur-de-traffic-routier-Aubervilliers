/* ---------- où roulent les voitures : grands axes, rues collectrices, petites rues (v82) ----------
   Principe demandé par Léo : le trafic doit aller sur les grands axes avant les rues de quartier, car une avenue supporte bien mieux d'être chargée.
   Mêmes définitions et même calcul (km parcourus par heure) que « loc », « coll » et « axe » dans situations.js. Contrôle : tests/types.js.
   Pour ajouter un type de rue : une ligne dans TYPES et un cas dans TYPE_DE. */
const TYPES = [
  ['axe', 'Grands axes', 'les grands axes'],
  ['coll', 'Rues collectrices', 'les rues collectrices'],
  ['loc', 'Petites rues', 'les petites rues'],
];
const TYPE_DE = (() => {
  const P = new Set(D.petitesRues || []),
    o = {};
  E0.forEach(e => {
    const i = e[13];
    if (i < 0 || !(e[11] & 8)) return;
    if (e[11] & 2) o[i] = 'auto';
    else if (o[i] !== 'auto') o[i] = C[i].struct ? 'axe' : P.has(i) ? 'loc' : 'coll';
  });
  return o;
})();
const kmType = (b, t, ref) => {
  let s = 0;
  for (const i in TYPE_DE) if (TYPE_DE[i] === t) s += (ref ? b.refS0 : b.ev).segFlow[i] * b.ev.scaleMult * LKM[i];
  return s;
};
/* un effet par type de rue : les tirages publiés s'ils existent, sinon le tirage affiché avec la marge habituelle des plans */
function parType() {
  const c = cas(),
    I = c && IN[per()][c];
  return Object.fromEntries(
    TYPES.map(([t]) => [t, I ? effet(...I[t], IN.n) : effet(ecartP(kmType(B, t), kmType(B, t, 1)), mediane(Object.values(IN[per()]).map(x => x[t][1])), 1, 1)]),
  );
}
const motNet = e => (e.s < 0 ? 'baisse nette' : e.s > 0 ? 'hausse nette' : 'pas net');
/* capacité habituelle d'un type de rue dans le modèle : la valeur du milieu, pondérée par la longueur. [à double sens, par sens ; en sens unique] */
const capType = (() => {
  const m = {};
  return t => {
    if (m[t]) return m[t];
    const vu = new Set(),
      l = E0.filter(e => TYPE_DE[e[13]] === t && !vu.has(e[13]) && vu.add(e[13])),
      L = l.reduce((s, e) => s + e[4], 0),
      med = j => {
        let s = 0;
        for (const e of [...l].sort((a, b) => a[j] - b[j])) if ((s += e[4]) >= L / 2) return e[j];
      };
    return (m[t] = [med(15), med(16)]);
  };
})();
/* temps pour rouler dans une rue remplie à 100 %, par rapport à la même rue vide (hors feux) : formules de moteur.js */
const plein = axe => {
  const p = NS,
    [a, b, r0, n] = axe ? [p.str_a, p.str_c, p.str_rho0, 3] : [p.loc_a, p.loc_c, p.loc_rho0, 2];
  return 1 + a + b * Math.max(0, 1 - r0) ** n;
};
const PRINCIPE = "Le trafic doit d'abord passer par les grands axes. Une avenue supporte des bouchons, une petite rue beaucoup moins.";
/* ce que le plan fait de ce principe, sans l'arranger. La fermeture définitive est comparée à la traversée rouverte : on dit que la hausse la comprend. */
const phraseTypes = x => (S.sit === 'definitive' ? phraseTypes_(x).replace(/^Ici/, 'Avec la fermeture définitive') : phraseTypes_(x));
function phraseTypes_(x) {
  const a = x.axe,
    l = x.loc;
  if (l.s < 0 && x.coll.s > 0) return 'Ici, les petites rues se vident, mais les rues collectrices se chargent : le principe n\'est atteint qu\'en partie.';
  if (l.s < 0 && a.s > 0) return 'Ici, les petites rues se vident et les grands axes se chargent : cela va dans le sens de ce principe.';
  if (l.s < 0) return 'Ici, les petites rues se vident, sans hausse nette sur les grands axes : cela va dans le sens de ce principe.';
  if (l.s > 0) return `Ici, les petites rues se chargent${a.s < 0 ? ' et les grands axes se vident' : ''} : c'est contraire à ce principe.`;
  return "Ici, l'effet sur les petites rues n'est pas net : le principe n'est pas atteint.";
}
function typesPane() {
  if (!changed()) return '';
  const x = parType();
  return (
    `<h2>Où roulent les voitures</h2><p>${PRINCIPE} ${phraseTypes(x)}</p>` +
    tb(
      th('Type de rue', RF(), 'Avec', 'Évolution', 'Effet'),
      TYPES.map(([t, n]) => tr(n, nf(kmType(B, t, 1)) + ' km', nf(kmType(B, t)) + ' km', `<b class="${t === 'axe' || !x[t].s ? '' : x[t].s < 0 ? 'dn' : 'up'}">${pct(x[t].m)}</b> ${mar(x[t].sd)}`, motNet(x[t]))),
    ) +
    `<p>Kilomètres parcourus par toutes les voitures en une heure, hors A86, sur le tirage de la carte. ${x.axe.n > 1 ? `L'évolution est la moyenne de ${x.axe.n} tirages : elle peut différer un peu.` : 'Un seul tirage : marge habituelle des plans publiés.'} Une hausse sur les grands axes n'est pas comptée comme un défaut. Elle a quand même un coût pour ceux qui y habitent, et pour les bus s'ils ralentissent. Une rue collectrice relie un quartier à un grand axe.</p>`
  );
}
/* sous la carte « petites rues » de la première page : les deux autres types, côte à côte */
const typesCourt = () => {
  const x = parType();
  return ` <span class="ty">${TYPES.filter(([t]) => t !== 'loc').map(([t, n]) => `<span>${n} <b>${pct(x[t].m)}</b> ${mar(x[t].sd)}</span>`).join('')}</span>`;
};
