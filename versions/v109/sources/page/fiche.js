/* ---------- la rue ---------- */
function pick() {
  selL.clearLayers();
  if (S.sel == null) return;
  const c = C[S.sel],
    r = S.rules.find(x => x.key === c.id || (x.scope === 'street' && x.nom === c.nom));
  (r?.scope === 'street' ? C.filter(x => x.nom === c.nom) : [c]).forEach(x => {
    L.polyline(x.coords, { renderer: rData, interactive: false, color: col('--ink'), weight: 13, opacity: 0.22 }).addTo(selL);
  });
}
function open_(i, fly) {
  shut();
  if (innerWidth <= 640 && TR.ouvert) moiOuvrir(false);
  S.sel = i;
  EC.sel = EC.retour = null;
  tip.remove();
  if (fly) map.setView([C[i].lat, C[i].lon], Math.max(map.getZoom(), 16));
  card();
  pick();
}
/* téléphone : la carte prend tout l'écran, pour voir les voitures réagir */
function grand(o) {
  document.body.classList.toggle('grand', o);
  $('plein').textContent = o ? 'Réduire' : 'Agrandir la carte';
  $('plein').setAttribute('aria-pressed', o);
  const c = map.getCenter();
  map.invalidateSize({ animate: false });
  map.setView(c, map.getZoom(), { animate: false });
}
$('plein').onclick = () => {
  const o = !document.body.classList.contains('grand');
  grand(o);
  if (S.lens !== 'orig') home();
};
const fiche = o => {
  if ($('card').hidden !== o) return;
  $('card').hidden = !o;
  document.body.classList.toggle('fiche', o);
  if (innerWidth <= 640) {
    const c = map.getCenter();
    map.invalidateSize({ animate: false });
    map.setView(c, map.getZoom(), { animate: false });
  }
};
function closeCard() {
  S.sel = null;
  const ec = EC.sel != null;
  EC.sel = EC.retour = null;
  fiche(false);
  pick();
  if (ec) draw();
}
const rule = c => S.rules.find(r => r.key === c.id) || S.rules.find(r => r.scope === 'street' && r.nom === c.nom && c.nom !== '(sans nom)');
const AV = new Set(D.projet.avenue),
  isAv = i => AV.has(i) || C[i].proj;
const OPP = { we: 'ew', ew: 'we', ns: 'sn', sn: 'ns' };
function card() {
  const i = S.sel,
    c = C[i],
    r = rule(c),
    a = AX?.[i] || { bidir: true, dx: 0, dy: -1, corridorLen: 1 },
    ew = Math.abs(a.dx) > Math.abs(a.dy),
    fw = ew ? (a.dx >= 0 ? 'we' : 'ew') : a.dy >= 0 ? 'sn' : 'ns';
  const q0 = flow(i, 1),
    q1 = flow(i),
    tr = B ? B.refS0.segTrFlow[i] * B.ev.scaleMult : 0,
    mx = Math.max(q0, q1, 1),
    d = q1 - q0;
  const cs = CG.filter(g => c.nom !== '(sans nom)' && g[0].rue.split(' / ').some(n => c.nom.split(' / ').includes(n))).sort(
    (p, q) => (p[0].f === 'ok' ? 0 : 1) - (q[0].f === 'ok' ? 0 : 1) || map.distance(p[0].c, [c.lat, c.lon]) - map.distance(q[0].c, [c.lat, c.lon]),
  )[0];
  const av = isAv(i),
    named = c.nom !== '(sans nom)',
    acts = [
      'none',
      ...(MW.has(i) ? [] : ['ferme']),
      'filter',
      'oneway',
      'calm20',
      ...(!a.bidir || r?.action === 'twoway' ? ['twoway'] : []),
      'reopen',
    ],
    nm = {
      none: 'Ne rien changer',
      ferme: 'Fermer la rue',
      filter: 'Filtre modal',
      oneway: a.bidir ? 'Sens unique' : 'Inverser le sens',
      calm20: '20 km/h',
      twoway: 'Double sens',
      reopen: "État d'origine",
    };
  let mv = '';
  if (B && changed()) {
    const m = {};
    C.forEach((x, j) => {
      const v = flow(j) - flow(j, 1);
      if (Math.abs(v) < 0.3) return;
      const n = x.nom === '(sans nom)' ? null : x.nom;
      if (n && (!m[n] || Math.abs(v) > Math.abs(m[n][0]))) m[n] = [v, j];
    });
    const L_ = Object.entries(m).map(([n, v]) => [n, ...v]),
      row = (x, k) =>
        `<button class="go" data-go="${x[2]}"><span>${esc(x[0])}</span><span class="ev"><b class="${k}">${(z => (z.peu ? z.v + ' véh/h' : z.v))(evo(flow(x[2], 1), flow(x[2])))}</b><small>${vh(flow(x[2], 1))} → ${vh(flow(x[2]))}${flow(x[2], 1) >= 5 && flow(x[2], 1) < PEU ? `, ${pct(100 * (flow(x[2]) / flow(x[2], 1) - 1))}` : ''}</small></span></button>`;
    const dn = L_.filter(x => x[1] < 0)
        .sort((p, q) => p[1] - q[1])
        .slice(0, 3),
      up = L_.filter(x => x[1] > 0)
        .sort((p, q) => q[1] - p[1])
        .slice(0, 3);
    if (dn.length || up.length)
      mv = `<h3>Où va le trafic</h3><p class="meta" style="margin:0 0 4px">Les plus gros écarts, avec les voitures par heure avant et après.</p>${dn.map(x => row(x, 'dn')).join('')}${up.map(x => row(x, 'up')).join('')}`;
  }
  const more = $('card').querySelector('details.more')?.open,
    st = $('card').scrollTop,
    bl = r && B?.blockedRules?.[r.key];
  $('card').innerHTML =
    `<button class="x" aria-label="Fermer">×</button>${EC.retour != null ? `<button class="lk ecr" data-ecret>‹ ${esc(D.ecoles.liste[EC.retour].nom)}</button>` : ''}<h2>${esc(named ? c.nom : 'Voie sans nom')}</h2><p class="meta">${c.struct ? 'Grand axe' : 'Rue locale'}, ${c.spd0} km/h, ${av && S.rep && !C[i].proj ? 'sens unique vers les Quatre-Chemins' : sensT(i) ? sensT(i) : a.bidir ? 'double sens' : 'sens unique ' + DIR[fw]}</p>${etatCard(i)}
 ${changed() ? (x => `<div class="now"><b class="${x.k}">${x.v}</b><span>${x.s}</span></div>`)(evo(q0, q1)) : `<div class="now"><b>${vh(q1)}</b><span>voitures par heure</span></div>`}
 ${changed() ? `<p class="meta" style="margin:0 0 4px">Voitures par heure</p><div class="bars"><div><span>${RF()}</span><i style="width:${Math.max(1, (100 * q0) / mx)}%"></i><span>${vh(q0)}</span></div><div><span>Avec</span><i style="width:${Math.max(1, (100 * q1) / mx)}%"></i><span>${vh(q1)}</span></div></div>` : `<p class="meta">dont ${vh(tr)} en transit</p>`}
 <div class="rel">${relI(cs ? cs[0].f : 'ko', 20)}<span>${cs ? `<b>${REL[cs[0].f][1]}</b> sur cet axe${cs[0].f === 'ok' ? ', en ' + cs[0].an : ' (étude Systra)'}.` : '<b>Simple estimation</b> du modèle. Aucun comptage sur cette rue.'}</span></div>
 ${noteRue(i)}
 ${busdCard(i)}
 ${S.lens === 'vert' ? vgFiche(i) : ''}${S.lens === 'com' ? comCard(i) : ''}${B ? bouCard(i) : ''}${bruitCard(i)}${oCard(i)}
 ${
   av
     ? `<h3>Projet avenue de la République</h3><p style="margin:0 0 10px;font-size:15px">Ce projet est défini : il s'active en entier, sans réglage.</p>${(l => (l.length ? `<div class="warn" style="margin:0 0 10px">Projet non respecté. ${motifsProjet(l).join(' ')}</div>` : ''))(ecartsProjet())}<button class="btn" data-p="1">${brou().rep ? 'Retirer le projet' : 'Activer le projet'}</button><h3>Travaux ou événement</h3><div class="acts">${['none', 'ferme'].map(k => `<button data-a="${k}" aria-pressed="${(r?.action || 'none') === k}">${sign(k, 30)}${nm[k]}</button>`).join('')}</div>
 <details class="stu"><summary>Ce qu'il change</summary><dl><dt>Voitures</dt><dd>Sens unique de la Mairie vers les Quatre-Chemins</dd><dt>Bus</dt><dd>Couloir réservé dans l'autre sens</dd><dt>Vélos</dt><dd>Piste à double sens</dd><dt>Centre-ville</dt><dd>Avenue piétonne entre le carrefour Victor Hugo et la rue Ferragus, détour par la rue Ferragus</dd></dl></details>
 <details class="stu"><summary>Ce que le calcul ne voit pas</summary><p style="font-size:14.5px;margin:6px 0">Les sens inversés prévus à l'ouest du centre (rues Heurtault, du Goulet et Villebois-Mareuil) ne sont pas inclus.</p></details>
 <details class="stu"><summary>Ce qu'annonce l'étude Systra</summary><p style="font-size:14.5px;margin:6px 0">Scénario 2, nord vers sud, sur l'avenue. Temps de parcours.</p><table><tr><th></th><th class="n">Référence</th><th class="n">Projet</th></tr>${[
   ['Vers le sud, matin', '6 min 53', '6 min 43'],
   ['Vers le sud, soir', '6 min 21', '6 min 35'],
   ['Vers le nord par un détour, matin', '6 min 37', '7 min 33'],
   ['Vers le nord par un détour, soir', '6 min 49', '8 min 45'],
 ]
   .map(x => `<tr><td>${x[0]}</td><td class="n">${x[1]}</td><td class="n">${x[2]}</td></tr>`)
   .join('')}</table></details>`
     : `<h3>Tester un changement</h3><div class="acts">${acts.map(k => `<button data-a="${k}" aria-pressed="${(r?.action || (S.prop.some(p => p.n === c.nom) ? 'oneway' : 'none')) === k}">${sign(k, 30, k === 'oneway' ? { direction: a.bidir ? r?.direction || fw : OPP[fw] } : null).replace('#ffcf00', '#fff')}${nm[k]}</button>`).join('')}</div>
 ${r?.action === 'oneway' ? `<div class="seg">${[fw, OPP[fw]].map(k => `<button data-d="${k}" aria-pressed="${r.direction === k}">${DIR[k][0].toUpperCase() + DIR[k].slice(1)}</button>`).join('')}</div>` : ''}
 ${r && named ? `<div class="seg"><button data-s="segment" aria-pressed="${r.scope === 'segment'}">Ce tronçon</button><button data-s="street" aria-pressed="${r.scope === 'street'}">Toute la rue</button></div>` : ''}`
 }
 ${ajoutT(i)}${propCard(c)}${bl ? `<div class="warn">${esc(bl)}</div>` : ''}${r ? busCard(r) : ''}${S.lens === 'com' ? '' : comCard(i)}${S.lens === 'vert' ? '' : vgFiche(i)}${mv}
 <details class="more" ${more ? 'open' : ''}><summary>En savoir plus sur cette rue</summary><dl><dt>Enjeu</dt><dd>${nf(c.enjeu, 1)} sur 100</dd><dt>Accidents à moins de 110 m</dt><dd>${plur(c.n_acc, 'victime', 'victimes')}</dd>${c.pois.length ? `<dt>Écoles et parcs à moins de 120 m</dt><dd>${esc(c.pois.join(', '))}</dd>` : ''}${c.bus_lines.length ? `<dt>Bus</dt><dd>${esc(c.bus_lines.join(', '))}</dd>` : ''}<dt>Quartier</dt><dd>${esc(c.block_label)}</dd><dt>Diagnostic</dt><dd>${esc(c.motif)}</dd><dt>Piste</dt><dd>${esc(c.reco)}</dd><dt>Source de la vitesse et des voies</dt><dd>${esc(c.spd_src)}, ${esc(c.lanes_src)}</dd></dl></details>`;
  fiche(true);
  $('card').scrollTop = st;
  $('card')._fw = a.bidir ? fw : OPP[fw];
}
$('card').onclick = e => {
  const t = e.target.closest('button');
  if (!t) return;
  if (t.className === 'x' || S.sel == null) return closeCard();
  if (vgClic(t)) return;
  if (clicCarteT(t)) return;
  if (t.dataset.go) return open_(+t.dataset.go, true);
  const c = C[S.sel],
    r = rule(c);
  if (t.dataset.p) {
    basculerProjet();
    card();
    toast((brou().rep ? 'Projet avenue de la République ajouté à votre scénario.' : 'Projet retiré de votre scénario.') + ' Lancez le calcul.', false);
    return;
  }
  if (t.dataset.a) {
    const a = t.dataset.a;
    const ip = r ? -1 : S.prop.findIndex(p => p.n === c.nom);
    if (ip >= 0 && a === 'none') return retirerP(ip);
    if ((r?.action || 'none') === a) return;
    save();
    S.rules = S.rules.filter(x => x !== r);
    if (a !== 'none') prendreMain(c.nom);
    if (a !== 'none')
      S.rules.push({
        key: c.id,
        catIdx: S.sel,
        nom: c.nom,
        action: a,
        direction: r?.direction && a === 'oneway' ? r.direction : $('card')._fw,
        scope: a === 'filter' || a === 'ferme' || a === 'reopen' || c.nom === '(sans nom)' ? 'segment' : 'street',
      });
    if (!S.rid && (S.lens === 'fond' || S.lens === 'trafic')) S.lens = 'delta';
    upd();
    if (innerWidth <= 640) {
      closeCard();
      grand(true);
      map.setView([c.lat, c.lon], Math.max(15.5, Math.min(16.5, map.getZoom())), { animate: false });
    } else {
      card();
      pick();
    }
    const bl_ = a === 'ferme' ? busDe(S.rules.at(-1)).ici : [];
    toast(a === 'none' ? 'Changement retiré.' : ACT[a] + ' : ' + c.nom + (bl_.length ? '. Bus à dévier : ' + bl_.join(', ') : ''));
  }
  if (t.dataset.d && r) {
    save();
    r.direction = t.dataset.d;
    upd();
    card();
  }
  if (t.dataset.s && r) {
    save();
    r.scope = t.dataset.s;
    upd();
    card();
    pick();
  }
};
