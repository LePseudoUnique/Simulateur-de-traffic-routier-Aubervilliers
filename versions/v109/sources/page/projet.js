/* ---------- le projet avenue de la République et les choix qui le contredisent (v84) ----------
   Aucun choix n'est bloqué. La page compare le réseau calculé à ce que demande le projet (calcul/projet_republique_regles.json, posé par projet.py)
   et dit quel choix ferme quoi : la ville de départ, le plan ou une rue modifiée.
   PRJ vient du moteur (calcul.js, horsProjet) : [{ r: élément du projet, par: 'ville' | 'plan' | 'rue', b: tronçons fermés }]. */
let PRJ = null;
const RGP = D.projet.regles;
function ecartsProjet() {
  if (!S.rep || !PRJ) return [];
  const l = PRJ.map(x => ({ ...RGP[x.r], par: x.par, b: x.b })),
    f = S.rules.filter(r => r.action === 'ferme' && AV.has(r.catIdx));
  /* une rue fermée à la main bloque aussi les bus et les vélos */
  if (f.length) l.push({ ...RGP.find(x => x.id === 'bus'), par: 'rue', b: [] });
  return l;
}
const etl = a => (a.length > 1 ? a.slice(0, -1).join(', ') + ' et ' + a.at(-1) : a[0] || ''),
  ruesDe = l => [...new Set(l.flatMap(x => x.b).map(nomB))].map(n => (n[0].toLowerCase() + n.slice(1)).replace(' (est)', ''));
/* une phrase par cause */
function motifsProjet(l = ecartsProjet()) {
  const par = k => l.filter(x => x.par === k),
    v = par('ville'),
    p = par('plan'),
    r = par('rue'),
    o = [];
  if (v.length) {
    const t = v.some(x => x.id === 'voie'),
      d = v.some(x => x.id === 'detour'),
      fin = D.etats.find(x => x.action === 'ferme' && x.rue === 'Avenue de la République')?.au;
    o.push(
      (t
        ? (DEF() ? 'La traversée reste fermée aux voitures pour toujours' : `La traversée est encore fermée pour le chantier${fin ? ` (fin annoncée : ${jm(fin)})` : ''}`) +
          ', alors que le projet y fait passer une voie vers les Quatre-Chemins.'
        : `La ville de départ ferme ${esc(etl(ruesDe(v)))}, dont le projet a besoin.`) + (t && d ? ' Le détour par la rue Ferragus est fermé aussi.' : ''),
    );
  }
  if (p.length) o.push(`${S.sc === 6 ? "La proposition de l'outil" : 'Le plan'} coupe ${etl([...new Set(p.map(x => x.nom))])} : ${esc(etl(ruesDe(p)))}.`);
  if (r.length) {
    const n = ruesDe(r);
    o.push(`Vos rues modifiées coupent ${etl([...new Set(r.map(x => x.nom))])}${n.length ? ` : ${esc(etl(n))}` : ''}.`);
  }
  return o;
}
/* ce qui bloque le projet, en deux mots : écrit dans le bandeau à côté de son nom */
function bloque(l = ecartsProjet()) {
  const par = k => l.some(x => x.par === k);
  return !l.length ? '' : par('ville') ? (['aujourdhui', 'date'].includes(S.sit) ? 'les travaux' : 'la ville de départ') : par('plan') ? 'une suggestion' : 'vos rues';
}
function alerteProjet() {
  const l = ecartsProjet();
  /* l'alerte arrive après le calcul : le bandeau est remis à jour s'il ne dit pas la même chose */
  const q = S.rep && brou().rep ? bloque(l) : '';
  if (q !== ($('ask').dataset.q || '')) ask();
  if (!l.length) return '';
  const bt = (k, t) => `<button data-al="${k}">${t}</button>`;
  return `<span role="status"><b>Projet République non respecté.</b> <span class="lgt">${motifsProjet(l).join(' ')} C'est une hypothèse, pas le projet du Département.</span></span><button data-al="prjd" class="crt">Pourquoi</button>${l.some(x => x.b.length) ? bt('prj', 'Voir où') : ''}${l.some(x => x.par === 'ville') ? bt('rouv', 'Rouvrir la traversée') : ''}`;
}
function voirProjet() {
  const b = ecartsProjet().flatMap(x => x.b);
  if (!b.length) return;
  map.fitBounds(L.latLngBounds(b.flatMap(e => [E0[e][0], E0[e][1]]).map(n => D.sim.nodes[n].slice(0, 2))), innerWidth > 900 ? { paddingTopLeft: [330, 120], paddingBottomRight: [70, 40], maxZoom: 17 } : { padding: [40, 60], maxZoom: 17 });
  selL.clearLayers();
  b.forEach(e => {
    const c = C[catB(e)]?.coords;
    if (c) L.polyline(c, { renderer: rData, interactive: false, color: col('--more'), weight: 13, opacity: 0.35 }).addTo(selL);
  });
}
/* le détail, avec les sources, dans l'onglet Résultats */
function projetPane() {
  const l = ecartsProjet();
  if (!l.length) return '';
  const Q = { ville: 'la ville de départ', plan: S.sc === 6 ? "la proposition de l'outil" : 'le plan', rue: 'vos rues modifiées' },
    lien = t => esc(t).replace(/https?:\/\/[^\s)]+/, u => `<a href="${u}" target="_blank" rel="noopener">${u}</a>`);
  return `<h2>Ce scénario ne respecte pas le projet avenue de la République</h2><p>${motifsProjet(l).join(' ')}</p><ul>${l.map(x => `<li><b>${esc(Maj(x.nom))}</b>. Ce qui coupe : ${Q[x.par]} (${esc(etl(ruesDe([x])) || 'avenue de la République')}). Prévu par : ${esc(x.porteur)}.</li>`).join('')}</ul><p>Les autres éléments du projet restent dans le calcul. ${l.some(x => x.par === 'ville') ? `Il suppose que les bus et les vélos traversent quand même la partie fermée${DEF() ? '' : ", ce qui n'est pas garanti pendant le chantier"} : le résultat est donc plutôt favorable.` : ''}</p><p class="nota">Sources : ${[...new Set(l.map(x => x.source))].map(lien).join(' ; ')}.</p>`;
}
