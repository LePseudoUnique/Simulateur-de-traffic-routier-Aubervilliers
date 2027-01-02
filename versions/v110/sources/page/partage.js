/* ---------- partager un scénario (v82) ----------
   Le lien contient seulement les champs écrits par lienCode() : ville de départ, plan, moment, projets, rues modifiées.
   Jamais d'adresse : « Ma rue » et « Mon trajet » (moi.js) gardent leurs textes à part, et ce fichier ne les lit pas. Contrôle : tests/partage.js.
   Ajouter un réglage au lien : une ligne dans lienCode() et une dans lienLire(), qui n'accepte que des valeurs connues. */
const VERSION = D.versions[0].v;
function lienCode() {
  if (PH && !PH.entier) return phEntier(lienCode);
  const p = new URLSearchParams(),
    h = JO ? String(JO.h) : S.prd;
  p.set('v', VERSION);
  p.set('ville', S.sit);
  lienT(p);
  p.set('plan', cid());
  p.set('heure', h);
  if (S.l15) p.set('l15', 1);
  if (S.rep) p.set('rep', 1);
  if (NV && S.niv !== NV.actif) p.set('velo', S.niv);
  if (S.wm !== (NS.wardrop_mode || 'symetrique')) p.set('amorti', S.wm);
  if (S.dem) p.set('trajets', S.dem);
  if (S.tr) p.set('transit', S.tr);
  /* la liste : nom de la rue, gardée ou non, tronçons [brin fermé, brin ouvert] */
  if (S.sc !== 1 && S.prop.length) p.set('prop', S.prop.map(q => [q.n, q.k ? 'g' : '', q.l.map(([c, g]) => c.toString(36) + (g >= 0 ? '-' + g.toString(36) : '')).join('_')].join('.')).join('~'));
  if (S.mel.length) p.set('mel', S.mel.map(m => (m.t === 'f' ? 'f' + m.b.map(e => e.toString(36)).join('-') : 'v' + m.k) + (m.g ? '.g' : '')).join('~'));
  if (S.laisse.length) p.set('laisser', S.laisse.join('~'));
  if (S.rules.length) p.set('rues', S.rules.map(r => [r.key, r.action, r.action === 'oneway' ? r.direction : '', r.scope === 'street' ? 'rue' : ''].join('.')).join('~'));
  if (phCode()) p.set('phases', phCode());
  return p.toString();
}
/* rend un scénario vérifié, ou null si le texte n'est pas un lien de l'outil */
function lienLire(t) {
  const i = String(t || '').indexOf('#'),
    p = new URLSearchParams(String(t || '').slice(i + 1).trim()),
    g = k => p.get(k);
  if (!Object.hasOwn(SITS, g('ville')) || SITS[g('ville')][4] || !p.has('plan')) return null;
  const o = { S: { sit: g('ville'), l15: g('l15') === '1', rep: g('rep') === '1', rules: [], prop: [], laisse: [], mel: [], plan: null, sel: null }, notes: [] },
    s = o.S,
    pl = g('plan');
  if (VL.some(v => v.id === pl)) Object.assign(s, { sc: 1, va: pl, eq: false, prop: pl === '1' ? entrees(X_.su) : deBrins(VL.find(v => v.id === pl).brins || PUB) });
  else if (/^n[0-4]$/.test(pl)) Object.assign(s, { sc: 6, eq: false, dose: auNiv(+pl[1]) });
  else if (/^d\d+-\d+-\d$/.test(pl) && pl.slice(1).split('-').every((n, i) => +n <= [MAXI.su, MAXI.fi, MAXI.v20][i])) {
    const [su, fi, v20] = pl.slice(1).split('-').map(Number);
    Object.assign(s, { sc: 6, eq: false, dose: { niv: -1, su, fi, v20 } });
  } else if (/^[02345]$/.test(pl)) Object.assign(s, { sc: +pl > 3 ? +pl - 2 : +pl, eq: +pl > 3 });
  else {
    Object.assign(s, { sc: 0, eq: false });
    o.notes.push("Le plan de ce lien n'existe plus.");
  }
  s.prd = Object.keys(PRD).includes(g('heure')) ? g('heure') : 'peak';
  if (JN.includes(+g('heure'))) o.h = +g('heure');
  s.niv = NV ? (NV.ordre.includes(g('velo')) ? g('velo') : NV.actif) : null;
  s.wm = ['symetrique', 'transit', 'off'].includes(g('amorti')) ? g('amorti') : NS.wardrop_mode || 'symetrique';
  s.dem = ['aucune', 'forte'].includes(g('trajets')) ? g('trajets') : null;
  s.tr = Object.hasOwn(D.partTransit?.jeux || {}, g('transit') || '') ? g('transit') : null;
  let perdu = lireT(g, s);
  for (const x of (g('rues') || '').split('~').filter(Boolean).slice(0, 200)) {
    const [k, a, d, sc] = x.split('.'),
      c = Object.hasOwn(idx, k) ? idx[k] : -1;
    if (c < 0 || !Object.hasOwn(ACT, a) || (a === 'oneway' && !Object.hasOwn(DIR, d)) || (a === 'ferme' && MW.has(c)) || (a !== 'ferme' && isAv(c)) || s.rules.some(r => r.key === k)) {
      perdu++;
      continue;
    }
    s.rules.push({ key: k, catIdx: c, nom: C[c].nom, action: a, direction: Object.hasOwn(DIR, d) ? d : 'ns', scope: sc === 'rue' && C[c].nom !== '(sans nom)' ? 'street' : 'segment' });
  }
  /* rues proposées : chaque tronçon doit exister et appartenir à la rue nommée */
  const nomsE = new Set(D.sim.names);
  s.laisse = (g('laisser') || '').split('~').filter(n => nomsE.has(n) || n === '#v' || /^#f\d+(-\d+)?$/.test(n)).slice(0, 200);
  if (s.sc !== 1)
    for (const x of (g('mel') || '').split('~')) {
      const [c, g_] = x.split('.');
      if (/^v[12]$/.test(c) && !s.mel.some(m => m.t === 'v')) s.mel.push({ t: 'v', k: +c[1], g: g_ === 'g' });
      if (c[0] !== 'f') continue;
      /* un filtre du plan étudié, ou un tronçon de petite rue */
      const b = c.slice(1).split('-').map(u => parseInt(u, 36)),
        ok = b.length <= 2 && b.every(e => E0[e] && !D.sim.plan.bus[e]) && memePaire(b[0], b.at(-1)),
        q = FQ.flat().find(f => melCle(f) === melCle({ t: 'f', b })),
        m = q ? { ...q } : ok && b.every(e => D.sim.plan.t[e]) ? neufF(b) : null;
      if (!m) perdu++;
      else if (!s.mel.some(y => melCle(y) === melCle(m))) s.mel.push({ ...m, g: g_ === 'g' });
    }
  if (s.sc !== 1)
    for (const x of (g('prop') || '').split('~').filter(Boolean).slice(0, 200)) {
      const i2 = x.lastIndexOf('.'),
        i1 = x.lastIndexOf('.', i2 - 1),
        n = x.slice(0, i1),
        l = x
          .slice(i2 + 1)
          .split('_')
          .map(t => t.split('-').map(u => parseInt(u, 36)))
          .map(([c, v]) => [c, v ?? -1])
          .filter(([c, v]) => E0[c] && nomB(c) === n && (v < 0 || (E0[v] && E0[v][0] === E0[c][1] && E0[v][1] === E0[c][0])));
      if (i1 < 1 || !l.length || s.prop.some(p => p.n === n)) perdu++;
      else s.prop.push({ n, l, k: x.slice(i1 + 1, i2) === 'g' });
    }
  if (perdu) o.notes.push(`${plur(perdu, "rue modifiée n'a pas pu être reprise", "rues modifiées n'ont pas pu être reprises")}.`);
  o.ph = phLire(g('phases'));
  const meme = g('v') === VERSION;
  if (!meme) o.notes.unshift('Ce lien vient d\'une autre version : les chiffres peuvent être différents.');
  return o;
}
/* pose le scénario dans l'état de la page, sans lancer le calcul */
function lienPoser(o) {
  Object.assign(S, o.S);
  situation(S.sit);
  if (S.sc === 6) S.dose = { ...S.dose, ...planListe(sitM()) };
  RS = listeCle();
  if (o.actu) {
    const { ajour, ...pl } = o.actu;
    S.plan = { ...pl, sig: ajour ? sig() : '' };
  }
  S.rid = false;
  past.length = 0;
  if (S.lens === 'delta' && !changed()) S.lens = 'trafic';
  if (S.lens === 'trafic' && changed()) S.lens = 'delta';
  was = changed();
}
function lienSuite(o) {
  PHL = o.ph || null;
  phLien();
  if (o.h != null) {
    journee(true);
    jLire(false);
    jAller(o.h);
  }
  if (o.notes.length) toast(o.notes.join(' '), false);
}
/* ouvre un lien alors que la page est déjà en service */
function lienOuvrir(t) {
  const o = lienLire(t);
  if (!o) return false;
  if (PR) presFin(false);
  if (PH) phases(false);
  journee(false);
  if (RC) {
    RC.fin();
    RC = null;
  }
  shut();
  closeCard();
  lienPoser(o);
  DR = null;
  upd(true);
  if (!recal() && o.actu) lienPoser(o);
  lienSuite(o);
  return true;
}
/* dès que le scénario change, l'ancien lien ne reste pas dans la barre d'adresse */
function lienVieux() {
  if (!location.hash || location.hash.slice(1) === lienCode()) return;
  try {
    history.replaceState(null, '', location.pathname + location.search);
  } catch {}
}
addEventListener('hashchange', () => lienOuvrir(location.hash));
const enLigne = () => /^https?:$/.test(location.protocol) && window.top === window;
const phraseNue = () => {
  const t = dires();
  return `Votre scénario : ${[t.ville, t.proj && 'projets : ' + t.proj, t.vous && 'vos changements : ' + t.vous].filter(Boolean).join(' ; ')}. Ce que l'outil suggère : ${[t.nivC, t.sug].filter(Boolean).join(', ')}.`;
};
function partage() {
  if (JO) jLire(false);
  shut();
  const code = '#' + lienCode(),
    web = enLigne(),
    url = web ? location.origin + location.pathname + code : code;
  $('part').innerHTML = `<button class="x" id="p_x" aria-label="Fermer">×</button><h2>Partager ou imprimer</h2><p class="q">${esc(phEntier(phraseNue))}${PH?.rep ? ` En ${PH.n} phases, la phase affichée est comprise dans le lien.` : ''}</p>
 <label for="p_url">${web ? 'Lien vers ce scénario' : 'Code de ce scénario'}</label><div class="lg"><input id="p_url" readonly value="${esc(url)}"><button class="btn" id="p_cop">Copier</button></div>
 <p>${web ? 'Il contient la situation, les réglages, le moment et toutes les rues, les vôtres et celles suggérées.' : "Il contient la situation, les réglages, le moment et toutes les rues, les vôtres et celles suggérées. Envoyez-le avec le fichier du simulateur. La personne ouvre le fichier, clique sur « Partager », puis colle le code ci-dessous."} Les adresses tapées dans « Ma rue » et « Mon trajet » n'y sont jamais.</p>
 <h3>Fiche d'une page</h3><p>Le plan, la carte, les chiffres avec leur marge, les rues modifiées et les contreparties.</p><button class="btn" id="p_imp"${busy ? ' disabled' : ''}>Imprimer ou enregistrer en PDF</button>
 <h3>Ouvrir un scénario reçu</h3><div class="lg"><input id="p_lu" placeholder="Coller le lien ou le code" aria-label="Lien ou code reçu" autocomplete="off"><button class="btn" id="p_ouv">Ouvrir</button></div><p id="p_msg" role="status"></p>`;
  if (!$('part').open) $('part').showModal();
}
$('b_part').onclick = partage;
$('part').onclick = async e => {
  const k = e.target.id;
  if (k === 'part' || k === 'p_x') $('part').close();
  if (k === 'p_cop') {
    $('p_url').select();
    let ok = false;
    try {
      await navigator.clipboard.writeText($('p_url').value);
      ok = true;
    } catch {
      try {
        ok = document.execCommand('copy');
      } catch {}
    }
    if ($('p_cop')) $('p_cop').textContent = ok ? 'Copié' : 'Ctrl + C';
  }
  if (k === 'p_imp') {
    $('part').close();
    imprimer();
  }
  if (k === 'p_ouv') {
    if (lienOuvrir($('p_lu').value)) $('part').close();
    else $('p_msg').textContent = "Ce texte n'est pas un scénario du simulateur.";
  }
};
$('part').addEventListener('keydown', e => {
  if (e.key === 'Enter' && e.target.id === 'p_lu') $('p_ouv').click();
});
