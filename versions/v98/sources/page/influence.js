/* ---------- influence de chaque source (v94) ----------
   Essais calculés d'avance par sources/influence.js et influence_bilan.js : D.influence. Une source sans essai a un rôle écrit dans calcul/influence_roles.csv. */
const INF = D.influence || null,
  INM = { tr: ['Trafic des rues', 'aujourd\'hui, sans plan'], q: ['Transit de quartier', 'effet du plan'], int: ['Durée en ville', 'effet du plan'] },
  NIVI = ['Pas d\'effet net', 'Influence faible', 'Influence moyenne', 'Influence forte'],
  ROLE = { base: 'Indispensable', mesure: '', plans: 'Choix des plans', option: 'Seulement en option', repere: 'Repère', aucune: 'Hors calcul du trafic' };
let inm = 'tr';
const Mi = t => t[0].toLowerCase() + t.slice(1);
/* plan affiché s'il a été testé, sinon les sens uniques publiés */
const infCas = () => { const c = S.sit === 'aujourdhui' && S.prd === 'peak' ? cas() : null; return INF && c && INF.essais[0].c[c] ? c : '1'; };
const infVal = (z, m, c) => (m === 'tr' ? { v: z.tr, net: !!z.net } : { v: Math.abs(z.c[c][m][1]), net: !!z.c[c][m][3] });
const infTxt = (z, m, c) => {
  if (m === 'tr') return nf(z.tr, z.tr < 10 ? 1 : 0) + ' %';
  const [a, e] = z.c[c][m];
  return `${pct(a)}<br><span class="tag">${e >= 0 ? '+' : '−'}${nf(Math.abs(e), 1)} point${Math.abs(e) >= 2 ? 's' : ''}</span>`;
};
/* niveau d'un essai, 0 à 3 : seuils dans influence_bilan.js */
const infNiv = z => z.niv;
const infSrc = id => (INF ? INF.essais.filter(z => z.src.includes(id)).sort((a, b) => infNiv(b) - infNiv(a) || b.tr - a.tr) : []);
const infRang = id => { const r = INF.roles[id].role; return r === 'base' ? 4 : r === 'mesure' ? infNiv(infSrc(id)[0]) : -1; };
const infTag = id => {
  if (!INF) return '';
  const r = INF.roles[id].role;
  return r === 'mesure' ? `<span class="infl i${infRang(id)}">${NIVI[infRang(id)]}</span>` : `<span class="infl ${r === 'base' ? 'i3' : 'ix'}">${ROLE[r]}</span>`;
};
/* dans la fiche d'une source */
function infFiche(id) {
  if (!INF) return '';
  const r = INF.roles[id],
    l = infSrc(id);
  return (
    `<p><b>Influence.</b> ${esc(r.texte)}</p>` +
    (l.length
      ? '<div class="infs">' + tb(th('Essai', 'Trafic qui change', 'Plan le plus touché'), l.map(z => tr(esc(z.nom) + (z.detail ? `<br><span class="tag">${esc(z.detail)}</span>` : ''), z.plan ? 'aucun' : infTxt(z, 'tr') + (z.net || !z.tr ? '' : '<br><span class="tag">surtout du hasard</span>') + (Math.abs(z.reel - INF.pub.reel) >= 5 ? `<br><span class="tag">écart aux comptages : ${nf(z.reel)} % au lieu de ${nf(INF.pub.reel)} %</span>` : ''), z.pl ? `${NOMC[z.pl[0]]}<br><span class="tag">${INM[z.pl[1]][0].toLowerCase()} : ${pct(z.c[z.pl[0]][z.pl[1]][0])} au lieu de ${pct(INF.pub.c[z.pl[0]][z.pl[1]])}</span>` : 'pas d\'effet net'))) + '</div>'
      : '')
  );
}
/* en tête de l'onglet « Sources » */
function infPane() {
  if (!INF) return '';
  const c = infCas(),
    val = z => infVal(z, inm, c),
    vus = new Set(),
    l = INF.essais.filter(z => inm !== 'tr' || !z.plan).sort((a, b) => val(b).v - val(a).v).filter(z => !vus.has(z.g || z.id) && vus.add(z.g || z.id)),
    max = Math.max(...l.map(z => val(z).v), 0.1),
    W = x => (100 * x) / max,
    ligne = z => `<b>${esc(z.nom)}</b><div class="t"><span class="b${val(z).net ? '' : ' flou'}" style="width:${W(val(z).v)}%"></span></div><span><b>${infTxt(z, inm, c)}</b></span>`;
  return (
    h2t('Ce qui pèse le plus dans le calcul', 'D\'abord : ' + esc(Mi(l[0].nom))) +
    `<p>Chaque ligne refait le calcul en retirant une source, ou en changeant une valeur. <b>Plus la barre est longue, plus le résultat en dépend.</b></p>` +
    `<div class="pick" role="group" aria-label="Résultat observé">${Object.entries(INM).map(([k, [t]]) => `<button data-im="${k}" aria-pressed="${inm === k}">${t}</button>`).join('')}</div>` +
    `<p>${
      inm === 'tr'
        ? `Part du trafic de la ville qui change de rue, ou apparaît, ou disparaît. Aucun plan. Barre pâle : les rues touchées ne sont pas les mêmes d'un tirage à l'autre, c'est surtout du hasard.`
        : `Effet du plan « ${NOMC[c]} » sur ${inm === 'q' ? 'le transit dans les rues de quartier' : 'la durée des trajets dans la ville'}, et écart avec le résultat publié (${pct(INF.pub.c[c][inm])}). Barre pâle : l'écart varie trop d'un tirage à l'autre pour conclure.`
    }</p>` +
    `<div class="cmp infb">${l.slice(0, 10).map(ligne).join('')}</div>` +
    `<details class="src"><summary>Les ${l.length - 10} suivants</summary><div class="cmp infb">${l.slice(10).map(ligne).join('')}</div></details>` +
    `<p class="tag">Ville d'aujourd'hui, heure de pointe, 5 tirages. Les influences ne s'additionnent pas : les sources agissent ensemble. Retirer une source et changer une valeur de 15 % ne sont pas des essais de même force.</p>`
  );
}
/* dans l'onglet « Résultats », pour les plans testés */
function infRes() {
  const c = S.sit === 'aujourdhui' && S.prd === 'peak' ? cas() : null;
  if (!INF || !c || !INF.essais[0].c[c]) return '';
  const bloc = m => {
    const vus = new Set(),
      tri = INF.essais.slice().sort((a, b) => Math.abs(b.c[c][m][1]) - Math.abs(a.c[c][m][1])).filter(z => !vus.has(z.g || z.id) && vus.add(z.g || z.id)),
      net = tri.filter(z => z.c[c][m][3]).slice(0, 3),
      l = net.length ? net : tri.slice(0, 2);
    return `<p><b>${INM[m][0]}, publié : ${pct(INF.pub.c[c][m])}.</b> ${net.length ? 'Ce qui le change le plus :' : 'Aucun essai ne le change nettement. Les plus grands écarts, trop variables d\'un tirage à l\'autre pour conclure :'}</p><ul>${l.map(z => `<li>${esc(z.nom)} : ${pct(z.c[c][m][0])}</li>`).join('')}</ul>`;
  };
  const un = INF.essais.filter(z => z.c[c].q[3]).sort((a, b) => Math.abs(b.c[c].q[1]) - Math.abs(a.c[c].q[1]))[0];
  return `${h2t('De quoi dépend ce résultat', un ? `Surtout : ${esc(Mi(un.nom))}` : 'Aucun essai ne le change nettement')}${bloc('q')}${bloc('int')}<p><button class="lien" data-t="src">Voir l'influence de chaque source</button></p>`;
}
/* fiches rangées par rôle, de la plus influente à la moins influente */
function infGroupes(R, fiche) {
  if (!INF) return R.map(fiche).join('');
  const G = [['Dans tous les calculs', ['base', 'mesure']], ['Pour choisir les rues des plans', ['plans']], ['Seulement si une option est activée', ['option']], ['Repères et affichage, sans effet sur le trafic', ['repere', 'aucune']]];
  return G.map(([t, r]) => { const l = R.filter(x => r.includes(INF.roles[x.id_source].role)).sort((a, b) => infRang(b.id_source) - infRang(a.id_source) || (infSrc(b.id_source)[0]?.tr || 0) - (infSrc(a.id_source)[0]?.tr || 0)); return l.length ? `<h3>${t}</h3>` + l.map(fiche).join('') : ''; }).join('');
}
