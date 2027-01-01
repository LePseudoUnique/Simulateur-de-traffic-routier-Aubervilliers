/* ---------- parcours en trois étapes : 1. contexte, 2. réglages par curseurs, 3. lancer la simulation ----------
   S = ce qui est simulé et affiché. DR = brouillon en cours, tant que la simulation n'est pas lancée.
   Curseurs : D.dose (dose.py). Positions mesurées sur 5 tirages : D.dose.grille (grille.js). */
const X_ = D.dose,
  MAXI = { su: X_.su.length, fi: X_.filtres.length - 1, v20: 2 },
  /* niv = niveau de changement (0 : rien de plus que la liste de l'utilisateur, 1 à 4 : D.dose.niveaux). -1 : réglage fin, avec su, fi et v20 */
  NIV = [{ nom: 'Mes choix seulement', texte: "L'outil ne propose rien : seules les rues que vous avez choisies changent.", t: 0, su: 0, q: 0, v: 0 }, ...X_.niveaux],
  ZERO = { niv: 0, su: 0, fi: 0, v20: 0 },
  pcN = n => nf(n.t, n.t % 1 ? 1 : 0),
  auNiv = n => ({ ...ZERO, niv: n, su: NIV[n].su }),
  V20N = ['', '20 km/h près des écoles et crèches', '20 km/h près des écoles, des parcs et sur les raccourcis'],
  cleD = d => [d.su, d.fi, d.v20].join('.');
let DR = null;
/* position des curseurs qui correspond au scénario simulé */
const doseS = () =>
  S.sc === 6 ? S.dose : S.sc === 1 ? auNiv(2) : S.sc >= 2 ? { niv: -1, su: 0, fi: S.eq ? X_.filtres.indexOf(nE) : MAXI.fi, v20: S.sc === 3 ? 2 : 0 } : ZERO;
const doseS3 = () => (({ niv, su, fi, v20 }) => ({ niv, su, fi, v20 }))(doseS());
const simule = () => ({ sit: S.sit, prd: S.prd, l15: S.l15, rep: S.rep, d: { ...doseS3() } }),
  brou = () => DR || simule(),
  reglesAtt = () => !PR && listeCle() !== RS,
  enAttente = () => reglesAtt() || (!!DR && JSON.stringify(DR) !== JSON.stringify(simule()));
/* plan envoyé au moteur, dans la situation choisie */
const RESO = new Map();
function planDose(sit, d, X = X_) {
  if (!RESO.has(sit)) RESO.set(sit, ETAT.sim(D.sim, D.sim.situations[sit], null));
  return DOSE.plan(RESO.get(sit), X, OPT, d);
}
/* d = réglage demandé, av = réglage simulé juste avant */
function poserReglage(d, av) {
  S.eq = false;
  S.dose = null;
  /* ce que le niveau n'autorise plus sort ; ce que l'utilisateur garde reste toujours */
  let n = d.su;
  S.prop = S.prop.filter(p => p.k || n-- > 0);
  if (d.niv < 0) {
    /* un curseur bougé repart du plan étudié ; sinon la liste reste telle que la recherche l'a laissée */
    const de = (t, neufs) => {
      const g = S.mel.filter(m => m.t === t && m.g);
      S.mel = [...S.mel.filter(m => m.t !== t), ...g, ...neufs.filter(m => !S.laisse.includes(melCle(m)) && !g.some(x => melCle(x) === melCle(m)))];
    };
    if (d.fi !== av.fi) de('f', Array.from({ length: d.fi }, (_, k) => filtresQ(k)).flat());
    if (d.v20 !== av.v20) de('v', d.v20 ? [{ t: 'v', k: d.v20, g: false }] : []);
  } else {
    let q = NIV[d.niv].f;
    S.mel = S.mel.filter(m => m.g || (m.t === 'f' ? q-- > 0 : m.k <= NIV[d.niv].v));
  }
  if (cleD(d) === cleD(ZERO) && d.niv < 1 && !S.prop.length && !S.mel.length) S.sc = 0;
  else {
    S.sc = 6;
    S.dose = { ...d, ...planListe(S.sit) };
  }
}
function absorber() {
  const x = brou(),
    av = versFin(doseS3());
  DR = null;
  S.prd = x.prd;
  S.l15 = x.l15;
  S.rep = x.rep;
  situation(x.sit);
  poserReglage(x.d, av);
}
/* un seul bouton, toujours utile : lancer ce qui a changé, ou continuer à chercher à partir de la liste */
/* avec le réglage fin, on peut aussi chercher mieux avec des filtres ou du 20 km/h seulement */
const cherchable = d => d.su > 0 || (d.niv < 0 && (d.fi || d.v20));
const boutonGo = () => (enAttente() ? ['Lancer la simulation', 1] : RC ? ['Recherche en cours', 0] : cherchable(brou().d) ? ['Chercher encore mieux', 1] : ["Chercher une réponse pour toute la ville", 1]);
function simuler(sans) {
  sans = sans === true;
  let force = false;
  if (!enAttente() && !sans) {
    if (RC) return;
    if (!cherchable(brou().d)) reglage(x => (x.d = auNiv(2)));
    else if (!brou().d.su) force = true;
  }
  if (JO) journee(false);
  shut();
  if (RC) {
    RC.fin();
    RC = null;
  }
  RCE = null;
  absorber();
  S.plan = null;
  upd(true);
  if (S.sc === 6 && (S.dose.su || force) && !sans) recalcul();
}
/* ----- textes ----- */
const resume = d => {
  if (d.niv > 0) return `${NIV[d.niv].nom}, trajets jusqu'à environ +${pcN(NIV[d.niv])} %`;
  if (!d.niv) return NIV[0].nom;
  const a = [
    d.su && `jusqu'à ${plur(d.su, 'sens unique', 'sens uniques')}`,
    d.fi && plur(X_.filtres[d.fi], 'filtre', 'filtres'),
    d.v20 && (d.v20 === 1 ? '20 km/h près des écoles' : '20 km/h'),
  ].filter(Boolean);
  return a.length ? Maj(a.join(', ')) : 'Aucun aménagement';
};
function ask() {
  const b = brou(),
    pj = [b.l15 && 'ligne 15', b.rep && 'projet République'].filter(Boolean),
    n = nListe(),
    att = enAttente(),
    [gt, go] = boutonGo();
  $('ask').className = 'pas';
  $('ask').innerHTML =
    `<button data-m="ctx" aria-haspopup="true"><i>1</i><span><small>Contexte</small>${esc([Maj(PRD[b.prd][0]), SITS[b.sit][0], ...pj].join(', '))}</span></button>` +
    `<button data-m="reg" aria-haspopup="true"><i>2</i><span><small>${b.d.niv < 0 ? 'Réglage fin' : 'À quel point changer ?'}</small>${esc(resume(b.d))}</span></button>` +
    `<button data-m="ru" aria-haspopup="true"><span><small>Votre liste</small>${[n && plur(n, 'rue modifiée', 'rues modifiées'), melF().length && plur(melF().length, 'filtre', 'filtres'), melV() && '20 km/h'].filter(Boolean).join(', ') || 'Modifier une rue'}</span></button>` +
    `<button id="go" class="${att ? 'pret' : ''}" ${go ? '' : 'disabled'}><i>3</i><span>${gt}</span></button>`;
  document.body.classList.toggle('brouillon', att);
}
const mesure = (b = brou()) => (b.sit === 'aujourdhui' && b.prd === 'peak' && !b.l15 && !b.rep && !S.rules.length && !gardees().length && !S.mel.some(m => m.g) && !S.laisse.length && b.d.niv < 0 && !b.d.su ? X_.grille?.[cleD(b.d)] : null);
const IN_ = c => D.sit.sit.aujourdhui.ind.pk[c];
const MOTS = {
  su: ['Sens uniques proposés par l\'outil', "L'outil choisit lui-même les rues, dans toute la ville, selon vos changements. Elles entrent dans votre liste, où vous pouvez les garder, les inverser ou les retirer. L'outil ne touche ni aux rues que vous avez choisies, ni aux rues de bus, ni aux grands axes."],
  fi: ['Filtres modaux', "Des plots coupent les traversées en voiture. Vélos, piétons, bus et secours passent. L'outil part du plan étudié, puis peut retirer ou déplacer des filtres."],
  v20: ['20 km/h', 'Rues locales ralenties près des écoles, des parcs et sur les raccourcis.'],
};
const valeur = (k, v) =>
  k === 'su'
    ? v ? `${plur(v, 'rue', 'rues')} au plus` : 'Aucun'
    : k === 'fi'
      ? v ? `${plur(X_.filtres[v], 'filtre', 'filtres')} au plus` : 'Aucun filtre'
      : ['Nulle part', 'Écoles et crèches', 'Écoles, parcs et raccourcis'][v];
const curseur = (k, v) =>
  `<div class="cur"><label for="c_${k}"><b>${MOTS[k][0]}</b><output id="o_${k}">${esc(valeur(k, v))}</output></label><input type="range" id="c_${k}" data-cur="${k}" min="0" max="${MAXI[k]}" step="1" value="${v}" aria-valuetext="${esc(valeur(k, v))}"><p>${MOTS[k][1]}</p></div>`;
function attendu() {
  const b = brou(),
    d = b.d;
  if (d.su)
    return `${d.niv > 0 ? cout(NIV[d.niv]) : ''}<p>${d.niv > 0 ? "L'outil choisit lui-même le mélange et les rues, puis affiche ce qu'il a retenu dans votre liste. " : ''}De 2 à 5 min sur un ordinateur, plus sur un téléphone.</p>`;
  if (d.niv === 0 || cleD(d) === cleD(ZERO)) return '<p>Seule votre liste est simulée. Le résultat arrive en quelques secondes.</p>';
  return effetPrevu(b);
}
/* temps moyen d'un trajet en voiture dans la ville : pour traduire un pourcentage en secondes */
const enSec = p => {
  const t = B?.refS0?.times?.[3];
  if (!t) return '';
  const s = Math.round((t * p) / 100);
  return s < 60 ? `${s} s` : `${Math.floor(s / 60)} min${s % 60 ? ` ${s % 60} s` : ''}`;
};
/* ce que le niveau coûte aux habitants, dit avant de lancer la recherche */
const cout = n => `<p class="cout${n.t >= 10 ? ' fort' : ''}">Trajets en voiture dans la ville : <b>jusqu'à environ +${pcN(n)} %</b>${enSec(n.t) ? `, soit ${enSec(n.t)} de plus en moyenne` : ''}${S.rules.length || gardees().length || S.mel.some(m => m.g) ? ', en plus de ce que coûtent déjà vos choix' : ''}.</p>`;
const pmN = x => `${pct(x[0])} ± ${nf(x[1], 1)}`;
/* un choix par niveau : ce qu'on accepte, puis ce qu'il a donné dans les mesures */
const optNiv = (n, i, on) =>
  `<button class="opt niv" role="menuitemradio" aria-checked="${on}" data-k="dniv:${i}"><i></i><span><b>${esc(n.nom)}</b><span>${esc(n.texte)}</span>${i ? `<span class="acc${n.t >= 10 ? ' fort' : ''}">Trajets en ville : <b>jusqu'à environ +${pcN(n)} %</b>${enSec(n.t) ? ` (${enSec(n.t)})` : ''}</span><span class="acc">Repère : transit ${pmN(n.m.q).replace(/ /g, '\u00a0')}</span>` : ''}</span></button>`;
function effetPrevu(b) {
  const g = mesure(b);
  if (!g) return "<p><b>Pas encore mesuré dans ce contexte.</b> Lancez la simulation : elle donnera un premier chiffre, sur un seul tirage.</p>";
  const l = (k, t) => {
    const e = effet(...g[k], 5);
    return `<div class="${e.s < 0 ? 'bon' : e.s > 0 ? 'mauv' : 'flou'}"><b>${pct(e.m)}</b> <span>${mar(e.sd)}</span><small>${t}${e.s ? '' : ', pas net'}</small></div>`;
  };
  return `<div class="att3">${l('q', 'transit dans les quartiers')}${l('int', 'durée des trajets en ville')}${l('vcom', 'voitures dans la ville')}</div><p>Moyenne de 5 tirages, à l'heure de pointe.</p>`;
}
function menuCtx(el) {
  const b = brou();
  el.innerHTML =
    '<h3>De quelle ville part-on ?</h3>' +
    Object.keys(SITS).filter(k => !SITS[k][4]).map(k => opt(b.sit === k, SITS[k][1], SITS[k][2], 'dsit:' + k)).join('') +
    '<h3>À quel moment ?</h3><div class="pick">' +
    Object.keys(PRD).map(k => `<button data-k="dprd:${k}" aria-pressed="${b.prd === k}">${PRD[k][1]}</button>`).join('') +
    '</div><h3>Avec quels projets ?</h3>' +
    opt(b.l15, 'Métro ligne 15', 'Horizon 2031. Une partie des trajets est-ouest quitte la voiture (hypothèse du modèle).', 'dl15', 'box') +
    opt(b.rep, 'Avenue de la République', 'Une voie pour les voitures vers les Quatre-Chemins, couloir bus, piste cyclable et centre piéton. Si un autre choix contredit le projet, une alerte le dit.', 'drep', 'box') +
    '<div class="pied"><button class="btn" data-k="vreg">Suite : les réglages</button></div>';
}
let AFF = false;
function menuReg(el) {
  const b = brou(),
    d = b.d,
    f = d.niv < 0;
  if (f) AFF = true;
  el.innerHTML =
    '<h3>À quel point la ville doit-elle changer ?</h3><p>Plus le niveau est haut, moins il y a de transit dans les rues de quartier, et plus les détours des habitants en voiture sont longs.</p>' +
    NIV.map((n, i) => optNiv(n, i, d.niv === i)).join('') +
    `<p class="rep">Repères : ville d'aujourd'hui, heure de pointe, sans rue choisie par vous, moyenne de ${NIV[1].n} tirages ± écart type. Les limites sont des choix de l'outil, pas des normes. <button class="lk" data-k="pourquoi">Voir pourquoi</button></p>` +
    `<details class="aff" ${AFF ? 'open' : ''}><summary>Affiner${f ? ' (utilisé en ce moment)' : ''}</summary><p>Pour fixer vous-même les maximums. Bouger un curseur remplace le niveau.</p>${['su', 'fi', 'v20'].map(k => curseur(k, (f ? d : versFin(d))[k])).join('')}</details>` +
    `<div class="pied"><div id="attd" aria-live="polite">${attendu()}</div><button class="btn" data-k="dgo" ${boutonGo()[1] ? '' : 'disabled'}>${boutonGo()[0]}</button></div>`;
  el.querySelector('.aff').ontoggle = e => (AFF = e.target.open);
}
/* passage d'un niveau au réglage fin : on part de ce qui est dans la liste */
const versFin = d => (d.niv < 0 ? d : { niv: -1, su: d.su, fi: X_.filtres.findIndex(n => n >= melF().length), v20: melV() });
function reglage(f) {
  DR = JSON.parse(JSON.stringify(brou()));
  f(DR);
  if (JSON.stringify(DR) === JSON.stringify(simule())) DR = null;
  if (DR) finRC();
  ask();
}
function basculerProjet() {
  reglage(x => (x.rep = !x.rep));
}
$('menu').addEventListener('input', e => {
  const k = e.target.dataset.cur;
  if (!k) return;
  const av = brou().d.niv;
  reglage(x => {
    if (x.d.niv >= 0) x.d = versFin(x.d);
    x.d[k] = +e.target.value;
  });
  if (av >= 0) $('menu').querySelectorAll('.niv').forEach(b => b.setAttribute('aria-checked', false));
  const t = valeur(k, +e.target.value);
  $('o_' + k).textContent = t;
  e.target.setAttribute('aria-valuetext', t);
  $('attd').innerHTML = attendu();
  const g = $('menu').querySelector('[data-k=dgo]');
  const [t2, ok] = boutonGo();
  g.disabled = !ok;
  g.textContent = t2;
});
$('menu').addEventListener('click', e => {
  const b = e.target.closest('[data-k]');
  if (!b) return;
  const [k, v] = b.dataset.k.split(':');
  if (k === 'dsit')
    reglage(x => (x.sit = v));
  else if (k === 'dprd') reglage(x => (x.prd = v));
  else if (k === 'dl15') reglage(x => (x.l15 = !x.l15));
  else if (k === 'drep') basculerProjet();
  else if (k === 'dniv') {
    AFF = false;
    reglage(x => (x.d = auNiv(+v)));
  } else if (k === 'pourquoi') {
    shut();
    return show('niv');
  }
  else if (k === 'dgo') return simuler();
  else if (k === 'vreg') return menu('reg');
  else if (k === 'vru') return menu('ru');
  else return;
  const y = $('menu').scrollTop;
  menu(k === 'dniv' ? 'reg' : 'ctx');
  $('menu').scrollTop = y;
  $('menu').querySelector(`[data-k="${b.dataset.k}"]`)?.focus({ preventScroll: true });
});
$('ask').addEventListener('click', e => {
  if (e.target.closest('#go')) simuler();
});
/* ----- sous le résultat : pousser à ajuster puis relancer ----- */
function pistes() {
  if (JO || PR || enAttente() || RC) return '';
  return `<span class="hab pst"><b>Et ensuite ?</b> <button class="lk" data-piste="ru">${nListe() || S.mel.length ? 'Garder, inverser ou retirer des rues' : "Modifier une rue : l'outil adapte toute la ville"}</button> · <button class="lk" data-piste="reg">Changer de niveau</button>${HI.length > 1 ? ' · <button class="lk" data-piste="hist">Comparer vos propositions</button>' : ''}</span>`;
}
document.querySelector('footer').addEventListener('click', e => {
  const b = e.target.closest('[data-piste]');
  if (b) b.dataset.piste === 'hist' ? show('plan') : menu(b.dataset.piste);
});
