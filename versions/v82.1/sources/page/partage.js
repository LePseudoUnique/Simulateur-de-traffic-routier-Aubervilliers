/* ---------- partager un scénario (v82) ----------
   Le lien contient seulement les champs écrits par lienCode() : ville de départ, plan, moment, projets, rues modifiées.
   Jamais d'adresse : « Ma rue » et « Mon trajet » (moi.js) gardent leurs textes à part, et ce fichier ne les lit pas. Contrôle : tests/partage.js.
   Ajouter un réglage au lien : une ligne dans lienCode() et une dans lienLire(), qui n'accepte que des valeurs connues. */
const VERSION = D.versions[0].v;
function lienCode() {
  const p = new URLSearchParams(),
    h = JO ? String(JO.h) : S.prd;
  p.set('v', VERSION);
  p.set('ville', S.sit);
  p.set('plan', cid());
  p.set('heure', h);
  if (S.l15) p.set('l15', 1);
  if (S.rep) p.set('rep', 1);
  if (NV && S.niv !== NV.actif) p.set('velo', S.niv);
  if (S.wm !== (NS.wardrop_mode || 'symetrique')) p.set('amorti', S.wm);
  if (S.rules.length) p.set('rues', S.rules.map(r => [r.key, r.action, r.action === 'oneway' ? r.direction : '', r.scope === 'street' ? 'rue' : ''].join('.')).join('~'));
  /* plan adapté par « Actualiser » : les numéros de tronçons ne valent que pour cette version */
  if (recal()) p.set('actu', [S.plan.brins.join('.'), [...S.plan.cmp.q, ...S.plan.cmp.t].map(x => +x.toFixed(3)).join('_'), S.plan.cmp.n, S.plan.cmp.app, +!!S.plan.garde, +(S.plan.sig === sig()), S.plan.regles, S.plan.s].join('~'));
  return p.toString();
}
/* rend un scénario vérifié, ou null si le texte n'est pas un lien de l'outil */
function lienLire(t) {
  const i = String(t || '').indexOf('#'),
    p = new URLSearchParams(String(t || '').slice(i + 1).trim()),
    g = k => p.get(k);
  if (!Object.hasOwn(SITS, g('ville')) || SITS[g('ville')][4] || !p.has('plan')) return null;
  const o = { S: { sit: g('ville'), l15: g('l15') === '1', rep: g('rep') === '1', rules: [], plan: null, sel: null }, notes: [] },
    s = o.S,
    pl = g('plan');
  if (VL.some(v => v.id === pl)) Object.assign(s, { sc: 1, va: pl, eq: false });
  else if (/^[02345]$/.test(pl)) Object.assign(s, { sc: +pl > 3 ? +pl - 2 : +pl, eq: +pl > 3 });
  else {
    Object.assign(s, { sc: 0, eq: false });
    o.notes.push("Le plan de ce lien n'existe plus.");
  }
  if (s.rep && s.sit !== 'rouverte') s.rep = false;
  s.prd = Object.keys(PRD).includes(g('heure')) ? g('heure') : 'peak';
  if (JN.includes(+g('heure'))) o.h = +g('heure');
  s.niv = NV ? (NV.ordre.includes(g('velo')) ? g('velo') : NV.actif) : null;
  s.wm = ['symetrique', 'transit', 'off'].includes(g('amorti')) ? g('amorti') : NS.wardrop_mode || 'symetrique';
  let perdu = 0;
  for (const x of (g('rues') || '').split('~').filter(Boolean).slice(0, 200)) {
    const [k, a, d, sc] = x.split('.'),
      c = Object.hasOwn(idx, k) ? idx[k] : -1;
    if (c < 0 || !Object.hasOwn(ACT, a) || (a === 'oneway' && !Object.hasOwn(DIR, d)) || (a === 'ferme' && MW.has(c)) || (a !== 'ferme' && isAv(c)) || s.rules.some(r => r.key === k)) {
      perdu++;
      continue;
    }
    s.rules.push({ key: k, catIdx: c, nom: C[c].nom, action: a, direction: Object.hasOwn(DIR, d) ? d : 'ns', scope: sc === 'rue' && C[c].nom !== '(sans nom)' ? 'street' : 'segment' });
  }
  if (perdu) o.notes.push(`${plur(perdu, "rue modifiée n'a pas pu être reprise", "rues modifiées n'ont pas pu être reprises")}.`);
  const meme = g('v') === VERSION;
  if (g('actu') && s.sc === 1) {
    const [b, c, n, app, garde, ajour, regles, sec] = g('actu').split('~'),
      br = b.split('.').map(Number),
      q = (c || '').split('_').map(Number);
    if (meme && b && br.every(e => Number.isInteger(e) && E0[e < 0 ? ~e : e]) && q.length === 4 && q.every(Number.isFinite) && [n, app, regles, sec].every(x => /^\d+$/.test(x)))
      o.actu = { brins: br, garde: garde === '1', cmp: { q: q.slice(0, 2), t: q.slice(2), n: +n, app: +app }, regles: +regles, s: +sec, ajour: ajour === '1' };
    else o.notes.push('Le plan actualisé ne peut pas être repris : cliquez sur « Actualiser ».');
  }
  if (!meme) o.notes.unshift('Ce lien vient d\'une autre version : les chiffres peuvent être différents.');
  return o;
}
/* pose le scénario dans l'état de la page, sans lancer le calcul */
function lienPoser(o) {
  Object.assign(S, o.S);
  situation(S.sit);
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
  journee(false);
  if (RC) {
    RC.fin();
    RC = null;
  }
  shut();
  closeCard();
  lienPoser(o);
  upd();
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
  const x = $('ask').cloneNode(true);
  x.querySelectorAll('.off').forEach(b => b.remove());
  return x.textContent.replace(/\s+/g, ' ').replace(' ?', '\u00a0?').trim();
};
function partage() {
  if (JO) jLire(false);
  shut();
  const code = '#' + lienCode(),
    web = enLigne(),
    url = web ? location.origin + location.pathname + code : code;
  $('part').innerHTML = `<button class="x" id="p_x" aria-label="Fermer">×</button><h2>Partager ou imprimer</h2><p class="q">${esc(phraseNue())}</p>
 <label for="p_url">${web ? 'Lien vers ce scénario' : 'Code de ce scénario'}</label><div class="lg"><input id="p_url" readonly value="${esc(url)}"><button class="btn" id="p_cop">Copier</button></div>
 <p>${web ? 'Il contient la situation, le plan, le moment et les rues modifiées.' : "Il contient la situation, le plan, le moment et les rues modifiées. Envoyez-le avec le fichier du simulateur. La personne ouvre le fichier, clique sur « Partager », puis colle le code ci-dessous."} Les adresses tapées dans « Ma rue » et « Mon trajet » n'y sont jamais.</p>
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
