/* Les cas publiés, au même endroit pour les quatre programmes de résultats (v84) : situations.js, tirages_rues.js, heures_tirages.js, climat_tirages.js.
   0 = fermeture définitive seule, 1 = sens uniques, 1b 1c... = variantes, 2-3 = grand plan de filtres sans et avec 20 km/h, 4-5 = plan léger sans et avec 20 km/h.
   r = projet avenue de la République seul, r1 = projet et 12 sens uniques. Pour publier une autre combinaison : l'ajouter à PROJET, puis « bash projet.sh ».
   Variable PROJET=1 : ne calculer que les cas du projet et les ajouter au fichier existant, sans toucher aux autres. */
const fs = require('fs'), PROJET = ['r', 'r1'], SEUL = !!process.env.PROJET;
const lire = (d, c) => {
  const rep = c[0] === 'r', b = rep ? c.slice(1) || '0' : c, va = d.variantes.liste.find(v => v.id === b && v.brins);
  return { rep, va, eq: b === '4' || b === '5', sc: va ? 1 : b === '4' ? 2 : b === '5' ? 3 : +b };
};
const liste = (d, k) =>
  k === 'chantier' ? (SEUL ? [] : ['0']) : SEUL ? PROJET : [...(k === 'definitive' ? ['0'] : []), '1', '2', '3', '4', '5', ...PROJET, ...d.variantes.liste.filter(v => v.brins).map(v => v.id)];
/* réseaux à calculer pour une situation : 0 = plans ordinaires, 1 = plan léger de filtres */
const reseaux = (d, k) => [0, 1].filter(e => liste(d, k).some(c => lire(d, c).eq === !!e));
/* écrit le résultat ; avec PROJET=1, ajoute les cas à ceux du fichier si la ville de départ est exactement la même */
function ecrire(out, o, joindre) {
  if (!SEUL) return fs.writeFileSync(out, JSON.stringify(o));
  const a = JSON.parse(fs.readFileSync(out));
  if (a.n !== o.n) throw new Error('nombre de tirages différent de ' + out);
  for (const k in o.sit) joindre(a.sit[k], o.sit[k], (x, y) => { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error('la ville de départ a changé, tout refaire : ' + k); });
  fs.writeFileSync(out, JSON.stringify(a));
}
module.exports = { PROJET, SEUL, lire, liste, reseaux, ecrire };
