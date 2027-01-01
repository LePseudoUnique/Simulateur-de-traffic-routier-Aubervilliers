/* ---------- place à végétaliser (v95) ----------
   Demande de Léo du 30 décembre 2026 : une rue qui passe de double sens à sens unique laisse de la place. Combien, et pour combien d'arbres ?
   Le calcul est dans ../vegetal.js, les règles dans calcul/regles_plantation.json, les largeurs dans calcul/largeurs_rues.csv. Rien n'agit sur le trafic. */
const VD = D.vegetal,
  VR = VD.regles,
  VG = { garde: VR.voie_gardee.defaut, file: false, coupe: null },
  vgT = i => VD.troncons[i],
  vgLu = i => !!vgT(i)?.m.length;
/* sens ouverts dans la ville étudiée, avant les changements : { 'a_b' } */
const VGO = new Map();
const vgOuverts = () => {
  if (!VGO.has(S.sit)) VGO.set(S.sit, new Set(ETAT.sim(D.sim, D.sim.situations[S.sit], null).edges.flatMap(e => (e[2] & 16 ? [e[0] + '_' + e[1]] : []))));
  return VGO.get(S.sit);
};
const VGE = {}; /* tronçon -> un de ses brins */
E0.forEach((e, i) => { if (e[13] >= 0) VGE[e[13]] ??= i; });
const vgDouble = i => {
  const e = E0[VGE[i]], o = vgOuverts();
  return !!e && o.has(e[0] + '_' + e[1]) && o.has(e[1] + '_' + e[0]);
};
/* rues de la liste : libre = passe de double sens à sens unique, inverse = déjà à sens unique */
function vgListe() {
  const libre = new Set(),
    inverse = new Set(),
    pose = i => i >= 0 && (vgDouble(i) ? libre : inverse).add(i),
    regle = new Set();
  S.rules.forEach(r => {
    const l = r.scope === 'street' ? C.flatMap((c, i) => (c.nom === r.nom ? [i] : [])) : [idx[r.key]];
    l.forEach(i => { regle.add(i); if (r.action === 'oneway') pose(i); });
  });
  (S.sc === 1 || S.sc === 6 || S.prop.length ? brinsL() : []).forEach(e => { if (e >= 0 && !regle.has(catB(e))) pose(catB(e)); });
  return { libre: [...libre], inverse: [...inverse] };
}
const vgBus = i => { const e = E0[VGE[i]], b = D.sim.plan.bus; return E0.some((x, j) => b[j] && ((x[0] === e[0] && x[1] === e[1]) || (x[0] === e[1] && x[1] === e[0]))); };
const vgGarde = i => (vgBus(i) ? Math.max(4, VG.garde) : VG.garde);
const VGC = new Map();
function vgCalc(i, file = VG.file) {
  const garde = vgGarde(i), k = [i, garde, file].join('_');
  if (!VGC.has(k)) {
    const o = { garde, file }, [m, bas] = VEG.fourchette(VR, VD.pas, vgT(i), o);
    VGC.set(k, { ...m, bas: bas.arbres.length, max: Math.max(m.arbres.length, VEG.troncon(VR, VD.pas, vgT(i), { ...o, serre: true }).arbres.length), garde });
  }
  return VGC.get(k);
}
/* une ligne par rue */
function vgRues(l, file = VG.file) {
  const o = {};
  l.forEach(i => {
    const r = (o[C[i].nom] ??= { nom: C[i].nom === '(sans nom)' ? 'Voie sans nom' : C[i].nom, i, l: 0, lu: 0, larg: 0, m2: 0, long: 0, n: 0, bas: 0, max: 0, ombre: 0, places: 0, deja: 0, sur: 1, segs: [] }),
      L_ = E0[VGE[i]][4];
    r.l += L_;
    r.segs.push(i);
    if (!vgLu(i)) return;
    const x = vgCalc(i, file);
    if (!r.lu || x.arbres.length > vgCalc(r.i, file).arbres.length) r.i = i;
    r.lu += L_;
    r.larg += x.larg * L_;
    r.n += x.arbres.length;
    r.deja += vgT(i).a.length;
    if (!vgT(i).m.every(q => q[6])) r.sur = 0;
    for (const k of ['m2', 'long', 'bas', 'max', 'ombre', 'places']) r[k] += x[k];
  });
  return Object.values(o).map(r => ({ ...r, larg: r.lu ? r.larg / r.lu : null })).sort((a, b) => b.n - a.n || b.m2 - a.m2 || b.l - a.l);
}
const vgSom = l => l.reduce((a, r) => { for (const k of ['l', 'lu', 'm2', 'long', 'n', 'bas', 'max', 'ombre', 'places']) a[k] += r[k]; return a; }, { l: 0, lu: 0, m2: 0, long: 0, n: 0, bas: 0, max: 0, ombre: 0, places: 0 });
const vgAr = n => (n ? plur(n, 'arbre', 'arbres') : 'aucun arbre'),
  vg10 = x => nf(Math.round(x / 10) * 10),
  VERT = () => col('--vert');
/* autres rues mesurées, encore à double sens dans la ville étudiée */
const vgAutres = libre => Object.keys(VD.troncons).map(Number).filter(i => vgLu(i) && vgDouble(i) && !libre.includes(i));
/* ----- coupe de la rue, à l'échelle, avant et après ----- */
function vgCoupe(i, file = VG.file) {
  const t = vgT(i), x = vgCalc(i, file), q = VEG.lecture(t, 0.5), P = VR.file_stationnement, w0 = q[2] - q[1],
    med = k => { const l = t.s.map(s => s[k]).filter(v => v > 0).sort((a, b) => a - b); return l.length ? l[l.length >> 1] : 99; },
    fd = q[3] * P - q[1], fg = q[4] * P + q[2],
    td = Math.max(1, Math.min(4, Math.min(med(0), med(2)) - fd)), tg = Math.max(1, Math.min(4, Math.min(med(1), med(3)) - fg)),
    g = x.places > 0, bande = Math.max(0, w0 - x.garde) + (g ? P : 0), E_ = 22, H = x.arbres.length ? 78 : 42,
    nd = q[3] && !(g && (x.s < 0 || !q[4])), ng = q[4] && !(g && !(x.s < 0 || !q[4])) ,
    voie = g ? Math.min(w0, x.garde) : w0 - bande,
    libre = g ? w0 + P - voie : bande;
  const dessin = (l, titre) => {
    let u = 0;
    const tot = l.reduce((a, z) => a + z[1], 0), W = tot * E_;
    return `<figure class="vgc"><figcaption>${titre}</figcaption><svg viewBox="0 0 ${W.toFixed(0)} ${H + 34}" role="img" aria-label="${titre} : ${l.map(z => z[2] + ' ' + nf(z[1], 1) + ' m').join(', ')}">${l
      .map(([k, w, n]) => {
        const a = u * E_, b = w * E_, m = a + b / 2;
        u += w;
        const fond = { t: 'var(--vgt)', p: 'var(--vgp)', v: 'var(--vgv)', c: 'var(--vgp)', b: 'var(--vert)' }[k],
          sol = `<rect x="${a.toFixed(1)}" y="${H - (k === 't' || k === 'b' ? 9 : 5)}" width="${b.toFixed(1)}" height="${k === 't' || k === 'b' ? 9 : 5}" fill="${fond}"/>`,
          auto = d => `<g fill="var(--mute)" transform="translate(${(m + d).toFixed(1)} ${H - 5})"><rect x="-17" y="-20" width="34" height="16" rx="4"/><path d="M-13-20l4-11h18l4 11z"/><rect x="-15" y="-5" width="7" height="5"/><rect x="8" y="-5" width="7" height="5"/></g>`,
          arbre = `<g transform="translate(${m.toFixed(1)} ${H - 9})"><path d="M0 0V-26" stroke="var(--mute)" stroke-width="4"/><circle cy="-42" r="${b >= 32 ? 23 : 18}" fill="var(--vert)"/></g>`;
        return sol + (k === 'p' ? auto(0) : '') + (k === 'v' && n[0] === '2' ? auto(-b / 4) + auto(b / 4) : k === 'v' ? auto(0) : '') + (k === 'b' && x.arbres.length ? arbre : '') + `<text x="${m.toFixed(1)}" y="${H + 16}" text-anchor="middle" font-size="13" font-weight="700" fill="var(--ink)">${nf(w, 1)}</text>`;
      })
      .join('')}</svg></figure>`;
  };
  const av = [['t', td, 'trottoir'], ...(q[3] ? [['p', P, 'stationnement']] : []), ['v', w0, '2 sens'], ...(q[4] ? [['p', P, 'stationnement']] : []), ['t', tg, 'trottoir']],
    b = libre >= 0.1 ? [['b', libre, libre >= VR.bande_mini ? 'place à planter' : 'place gagnée']] : [],
    ap = [['t', td, 'trottoir'], ...(x.s < 0 ? b : []), ...(nd ? [['p', P, 'stationnement']] : []), ['v', voie, '1 sens'], ...(ng ? [['p', P, 'stationnement']] : []), ...(x.s > 0 ? b : []), ['t', tg, 'trottoir']];
  return `<div class="vgcs">${dessin(av, 'Avant, double sens')}${dessin(ap, 'Après, sens unique')}</div><p class="vgl"><span><i style="background:var(--vgt)"></i>Trottoir</span><span><i style="background:var(--vgp)"></i>Stationnement</span><span><i style="background:var(--vgv)"></i>Voitures</span><span><i style="background:var(--vert)"></i>Place gagnée</span></p><p class="tag">Largeurs en mètres, lues au milieu du tronçon sur la photo aérienne, à ${nf(VR.marge_lecture[q[6] ? 'nette' : 'incertaine'], 1)} m près. Trottoirs approximatifs.</p>`;
}
/* ----- textes ----- */
const vgPourquoi = r =>
  r.lu ? (r.n ? (r.bas < r.n / 2 ? 'À mesurer : si la rue est un peu plus étroite, ' + (r.bas ? 'plutôt ' + vgAr(r.bas) : 'aucun arbre ne tient') : r.lu < r.l * 0.9 ? 'Une partie de la rue n\'est pas mesurée' : r.sur ? '' : 'Largeur peu lisible sur la photo') : r.larg < VR.bande_mini ? `Trop étroit : ${nf(r.larg, 1)} m gagné en moyenne, il faut ${nf(VR.bande_mini, 1)} m` : r.deja ? 'Déjà plantée, ou façades trop proches' : 'Façades trop proches') : 'Largeur non mesurée';
/* une phrase sous le résultat */
function phraseVegetal() {
  const { libre } = vgListe();
  if (!libre.length || SEUL()) return '';
  const a = vgSom(vgRues(libre, false)), b = vgSom(vgRues(libre, true));
  return `<span class="hab">Place pour des arbres : ${a.n === b.n ? `<b>${vgAr(a.n)}</b>` : `<b>${vgAr(a.n)}</b> en gardant tout le stationnement, <b>${nf(b.n)}</b> en remplaçant une file`}. <button class="lk" data-det="veg">Végétaliser</button></span>`;
}
/* la même chose en une ligne, pour le résumé (v96) */
function courtVegetal() {
  const { libre } = vgListe();
  if (!libre.length || SEUL()) return '';
  const a = vgSom(vgRues(libre, false)).n, b = vgSom(vgRues(libre, true)).n;
  return b ? `<p class="cp" id="veg">Place pour <b>${a && a < b ? `${nf(a)} à ${plur(b, 'arbre', 'arbres')}` : vgAr(b)}</b>${a ? '' : ', en remplaçant du stationnement'}. <button class="lk" data-det="veg">Végétaliser</button></p>` : '';
}
function vgFiche(i) {
  if (!C[i]) return '';
  const { libre, inverse } = vgListe();
  if (inverse.includes(i) && !libre.includes(i)) return `<h3>Végétaliser</h3><p class="vgp">Cette rue est déjà à sens unique. Inverser le sens ne libère pas de place.</p>`;
  if (!vgLu(i) || !vgDouble(i)) return libre.includes(i) ? '<h3>Végétaliser</h3><p class="vgp">Le sens unique libère une voie, mais la largeur de cette rue n\'est pas mesurée.</p>' : '';
  const a = vgCalc(i, false), b = vgCalc(i, true), z = b.arbres.length > a.arbres.length;
  return `<h3>Végétaliser</h3><p class="vgp">${libre.includes(i) ? 'Le sens unique libère' : 'Un sens unique libérerait'} environ <b>${nf(a.larg, 1)} m</b> de large sur ce tronçon : <b>${vgAr(a.arbres.length)}</b>.${z ? ` En remplaçant une file de stationnement : <b>${vgAr(b.arbres.length)}</b>, environ ${plur(b.places, 'place', 'places')} en moins.` : ''}</p>${vgCoupe(i, z && !a.arbres.length ? true : VG.file)}<button class="lk" data-vgo>Voir toutes les rues</button>`;
}
/* ----- carte ----- */
const vgPoint = (i, p, o) => {
  const c = C[i].coords, k = Math.cos((c[0][0] * Math.PI) / 180) * 111195, q = c.map(([a, b]) => [b * k, a * 111195]);
  let d = 0;
  for (let j = 1; j < q.length; j++) {
    const x = q[j][0] - q[j - 1][0], y = q[j][1] - q[j - 1][1], l = Math.hypot(x, y);
    if (l && (d + l >= p || j === q.length - 1)) {
      const t = Math.min(1, (p - d) / l);
      return [(q[j - 1][1] + y * t + (x / l) * o) / 111195, (q[j - 1][0] + x * t - (y / l) * o) / k];
    }
    d += l;
  }
};
function drawVegetal() {
  const { libre, inverse } = vgListe(), z = map.getZoom(), pts = z >= 15.5, autres = vgAutres(libre);
  inverse.forEach(i => line(C[i].coords, { color: col('--mute'), weight: 3, opacity: 0.6, dashArray: '2 6' }, dat));
  const arbres = (i, c) => vgCalc(i).arbres.forEach(q => { const m = vgPoint(i, q.p, q.o); if (m) L.circle(m, { renderer: rData, interactive: false, radius: q.a.houppier / 2, color: col('--paper'), weight: 1, fillColor: c, fillOpacity: 0.9 }).addTo(dat); });
  autres.forEach(i => { const n = vgCalc(i).arbres.length; if (n) line(C[i].coords, { color: VERT(), weight: pts ? 3 : 4, opacity: 0.45 }, dat); });
  libre.forEach(i => { const n = vgLu(i) && vgCalc(i).arbres.length; line(C[i].coords, n ? { color: VERT(), weight: pts ? 4 : 8, opacity: 0.95 } : { color: col('--ink'), weight: 5, opacity: 0.8, dashArray: '6 7' }, dat); });
  if (pts) [...autres, ...libre].forEach(i => vgLu(i) && arbres(i, VERT()));
}
const vgTip = i => {
  const { libre, inverse } = vgListe();
  if (libre.includes(i)) return '<br>Passe à sens unique<br>' + (vgLu(i) ? `${vgAr(vgCalc(i).arbres.length)} sur ce tronçon` : 'Largeur non mesurée');
  if (inverse.includes(i)) return '<br>Déjà à sens unique : pas de place gagnée';
  return vgLu(i) && vgDouble(i) ? `<br>Si elle passait à sens unique : ${vgAr(vgCalc(i).arbres.length)} sur ce tronçon` : '';
};
function vgLeg() {
  const { libre, inverse } = vgListe(), T = vgSom(vgRues(libre)), tr_ = (c, w, o, d) => `<svg width="34" height="12"><path d="M2 6h30" stroke="var(${c})" stroke-width="${w}" opacity="${o}" ${d ? `stroke-dasharray="${d}"` : ''}/></svg>`;
  return `<h2>Place pour des arbres</h2>${libre.length ? `<p style="display:block"><b>${vgAr(T.n)}</b> dans les rues qui passent à sens unique.</p>` : ''}<div class="pick">${[[0, 'Garder le stationnement'], [1, 'Remplacer une file']].map(([k, t]) => `<button data-vf="${k}" aria-pressed="${+VG.file === k}">${t}</button>`).join('')}</div>${libre.length ? `<div class="k">${tr_('--vert', 8, 0.95)} Passe à sens unique, arbres possibles</div><div class="k">${tr_('--ink', 5, 0.8, '6 5')} Passe à sens unique, pas d'arbre</div>` : ''}${inverse.length ? `<div class="k">${tr_('--mute', 3, 0.8, '2 5')} Sens inversé : rien de gagné</div>` : ''}<div class="k">${tr_('--vert', 4, 0.45)} Double sens aujourd'hui, à étudier</div><p>Zoomez pour voir les arbres. Emplacements indicatifs. <button class="lk" data-vgo>Voir le détail</button></p>`;
}
/* ----- onglet ----- */
const vgTab = (h, l) => `<div class="vgt">${tb(h, l)}</div>`;
function vgPane() {
  const { libre, inverse } = vgListe(), A = vgRues(libre, false), B_ = vgRues(libre, true), a = vgSom(A), b = vgSom(B_), R = VG.file ? B_ : A, T = VG.file ? b : a, inv = [...new Set(inverse.filter(i => !libre.includes(i)).map(i => C[i].nom))],
    P = vgRues(vgAutres(libre)).filter(r => r.n), i0 = VG.coupe != null && vgLu(VG.coupe) && vgDouble(VG.coupe) ? VG.coupe : (R.find(r => r.lu) || P[0])?.i,
    carte = (k, t, x) => `<button class="vgk" data-vf="${k}" aria-pressed="${+VG.file === k}"><span>${t}</span><b>${nf(x.n)}</b><span>${x.n > 1 ? 'arbres possibles' : 'arbre possible'}</span><small>${x.places ? `Environ ${plur(x.places, 'place', 'places')} en moins` : 'Aucune place supprimée'}</small></button>`,
    rue = r => `<button class="lk" data-vc="${r.i}">${esc(r.nom)}</button>${vgPourquoi(r) ? `<br><span class="tag">${vgPourquoi(r)}</span>` : ''}`,
    lien = s => `<li>${esc(s.texte)}. <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.titre)}</a></li>`,
    nLu = Object.values(VD.troncons).filter(t => t.m.length).length;
  return (
    h2t('De la place pour des arbres', libre.length ? (a.n === b.n ? vgAr(a.n) : `${nf(a.n)} à ${plur(b.n, 'arbre', 'arbres')}`) : 'Aucune rue ne perd un sens dans ce plan') + `<p>Une rue qui passe de double sens à sens unique n'a plus besoin de deux voies. La largeur en trop peut être plantée, si elle suffit.</p>` +
    (libre.length
      ? `<div class="vgks">${carte(0, 'En gardant tout le stationnement', a)}${carte(1, 'En remplaçant une file, là où cela sert', b)}</div>` +
        `<dl class="vgd"><div><dt>Rues qui perdent un sens</dt><dd>${nf(R.length)}, soit ${vg10(T.l)} m</dd></div>${!T.n ? '' : `<div><dt>Longueur à planter</dt><dd>${vg10(T.long)} m</dd></div><div><dt>Sol à planter</dt><dd>${vg10(T.m2)} m²</dd></div><div><dt>Ombre, arbres adultes</dt><dd>${vg10(T.ombre)} m²</dd></div><div><dt>Pluie qui tombe sur ce sol</dt><dd>${vg10((T.m2 * VR.pluie_mm_an) / 1000)} m³ par an</dd></div>`}</dl>` +
        (T.n ? '' : `<p>La place gagnée est trop étroite : il faut une bande d'au moins ${nf(VR.bande_mini, 1)} m, et assez loin des façades.${b.n && !VG.file ? ' Elle peut suffire si elle remplace aussi une file de stationnement.' : ''}</p>`) +
        (T.lu < T.l - 1 ? `<p class="tag">${vg10(T.l - T.lu)} m de rues ne sont pas mesurés et ne sont pas comptés.</p>` : '') +
        carboneLigne(a, b)
      : `<p><b>Aucune rue ne passe de double sens à sens unique dans ce plan.</b> ${S.sc >= 2 && S.sc !== 6 ? 'Un filtre garde la rue à double sens.' : ''} Voyez plus bas les rues où ce serait intéressant.</p>`) +
    `<h3>Largeur gardée pour rouler</h3><div class="pick" role="group" aria-label="Largeur gardée pour rouler">${VR.voie_gardee.valeurs.map(v => `<button data-vg="${v}" aria-pressed="${VG.garde === v}">${nf(v, v % 1 ? 1 : 0)} m</button>`).join('')}</div><p>3 m est le minimum pour les pompiers. 3,5 m laisse mieux passer un vélo en face. 4 m est plus confortable, et toujours gardé si un bus passe.</p>` +
    (i0 != null ? h2t('La rue en coupe', `${esc(C[i0].nom)} : ${vgAr(vgCalc(i0).arbres.length)} sur ce tronçon`, 'vg_c') + `${vgCoupe(i0)}<p>Sur ce tronçon : <b>${vgAr(vgCalc(i0).arbres.length)}</b>. <button class="lk" data-rue="${i0}">Voir sur la carte</button></p>` : '') +
    (libre.length ? h2t('Rues de votre liste', `${plur(R.length, 'rue perd', 'rues perdent')} un sens, ${nf(R.filter(r => r.n).length)} avec place pour des arbres`) + vgTab(th('Rue', 'Longueur', 'Largeur gagnée', 'Sol à planter', 'Arbres'), R.map(r => tr(rue(r), nf(r.l) + ' m', r.lu ? nf(r.larg, 1) + ' m' : 'inconnue', r.lu ? nf(r.m2) + ' m²' : '', r.lu ? `<b>${nf(r.n)}</b>` : ''))) : '') +
    (inv.length ? `<p><b>Rien à gagner dans ${plur(inv.length, 'rue', 'rues')}.</b> Déjà à sens unique, elles changent seulement de sens : ${esc(inv.join(', '))}.</p>` : '') +
    (S.rep ? "<p>Avenue de la République : la voie libérée par le projet va aux bus et aux vélos. Elle n'est pas comptée.</p>" : '') +
    h2t('Où un sens unique ferait le plus de place', P.length ? `${esc(P[0].nom)} : ${vgAr(P[0].n)}` : 'Aucune autre rue mesurée') + `<p>Rues encore à double sens, avec les mêmes réglages. <b>L'effet sur le trafic n'est pas calculé ici</b> : ouvrez la rue, choisissez « Sens unique », puis lancez la simulation.</p>` +
    vgTab(th('Rue', 'Longueur', 'Largeur gagnée', 'Arbres', ''), P.slice(0, 12).map(r => tr(rue(r), nf(r.l) + ' m', nf(r.larg, 1) + ' m', `<b>${nf(r.n)}</b>`, `<button class="lk" data-rue="${r.i}" aria-label="Ouvrir ${esc(r.nom)} sur la carte">Ouvrir</button>`))) +
    `<p><button class="lien" data-vcsv>Télécharger toutes les rues (CSV)</button></p>` +
    h2t('Ce que ce chiffre vaut', 'Simple estimation, à vérifier sur place') + `<p>${relI('ko', 14)} <b>Simple estimation, à vérifier sur place.</b> C'est un nombre d'emplacements possibles, pas un projet.</p><ul><li><b>Non connus, donc non déduits :</b> réseaux enterrés, entrées de garage, éclairage, livraisons. Ils peuvent supprimer une bonne part des emplacements.</li><li><b>Largeurs lues à l'œil</b> sur la photo aérienne de l'IGN du 27 août 2024 : ${nf(nLu)} tronçons, à 0,5 m près, 1 m quand la photo est peu lisible. Les rues du Fort d'Aubervilliers étaient en travaux.</li><li><b>Arbres déjà là :</b> pas de nouvel arbre trop près.</li></ul>` +
    `<details class="src"><summary>Règles de plantation et sources</summary>${tb(th('Arbre', 'Bande', 'Façade à', 'Écart', 'Houppier adulte'), VR.arbres.map(x => tr(x.nom[0].toUpperCase() + x.nom.slice(1), nf(x.bande, 1) + ' m', nf(x.facade) + ' m', nf(Math.max(x.ecart, VR.ecart_constate)) + ' m', nf(x.houppier) + ' m')))}<ul>${[...VR.arbres_sources, ...VR.voie_gardee.sources].map(lien).join('')}${lien({ texte: `${nf(VR.pluie_mm_an)} mm de pluie par an`, ...VR.pluie_source })}<li>${esc(VR.ecart_constate_note)}</li><li>${esc(VR.carrefour_note)}</li><li>${esc(VR.gain_mini_note)}</li><li>Bâtiments : IGN, BD TOPO. Limites de propriété : cadastre. Arbres existants : Plaine Commune et OpenStreetMap.</li></ul><p>En serrant les arbres au minimum permis (5 à 10 m), on en compterait jusqu'à ${nf(T.max)} dans les rues de la liste.</p></details>`
  );
}
function vgCsv() {
  const { libre } = vgListe(), n = (x, d = 0) => (x == null ? '' : x.toFixed(d).replace('.', ',')),
    l = [...vgRues(libre).map(r => ['oui', r]), ...vgRues(vgAutres(libre)).map(r => ['non', r])],
    t = '\uFEFFdans_la_liste;rue;longueur_m;longueur_mesuree_m;largeur_gagnee_m;longueur_plantable_m;sol_plantable_m2;arbres;arbres_si_rue_plus_etroite;arbres_au_plus_serre;ombre_adulte_m2;co2_absorbe_adulte_kg_an;places_remplacees;arbres_existants_a_12_m;largeur_gardee_m;file_remplacee;remarque\n' +
      l.map(([d, r]) => [d, r.nom.replace(/;/g, ' '), n(r.l), n(r.lu), n(r.larg, 1), n(r.long), n(r.m2), r.lu ? r.n : '', r.lu ? r.bas : '', r.lu ? r.max : '', n(r.ombre), r.lu ? n(caB(r).an) : '', r.places, r.deja, n(VG.garde, 1), VG.file ? 'oui' : 'non', vgPourquoi(r).replace(/;/g, ',')].join(';')).join('\n') + '\n',
    a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([t], { type: 'text/csv;charset=utf-8' }));
  a.download = 'rues_a_vegetaliser.csv';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
/* boutons de l'onglet, de la légende et de la fiche. Rend true si le clic est pour nous. */
function vgClic(b) {
  const d = b.dataset;
  if ('vgo' in d) { show('veg'); $('pane').scrollTop = 0; return true; }
  if ('vcsv' in d) { vgCsv(); return true; }
  if (!('vf' in d || 'vg' in d || 'vc' in d)) return false;
  if ('vf' in d) VG.file = d.vf === '1';
  if ('vg' in d) VG.garde = +d.vg;
  if ('vc' in d) VG.coupe = +d.vc;
  const k = 'vf' in d ? `[data-vf="${d.vf}"]` : 'vg' in d ? `[data-vg="${d.vg}"]` : null;
  if ($('dlg').open) {
    const y = $('pane').scrollTop;
    pane();
    $('pane').scrollTop = y;
    if (!k) $('vg_c').closest('details').open = true;
    if (!k) $('vg_c').scrollIntoView({ block: 'start' });
  }
  if (S.lens === 'vert') draw();
  if (S.sel != null) card();
  if (k) ($('dlg').open ? $('pane') : $('leg')).querySelector(k)?.focus({ preventScroll: true });
  return true;
}
$('leg').addEventListener('click', e => { const b = e.target.closest('button'); if (b) vgClic(b); });
map.on('zoomend', () => { if (S.lens === 'vert') draw(); });
