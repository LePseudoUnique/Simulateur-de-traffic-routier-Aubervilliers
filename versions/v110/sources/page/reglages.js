/* ---------- bandeau en deux parties (v104) : 1. votre scénario (ville, projets, vos rues), 2. ce que l'outil suggère (niveau, rues suggérées, bouton) ----------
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
const simule = () => ({ sit: S.sit, mois: S.mois, trv: S.trv, cmpT: S.cmpT, prd: S.prd, l15: S.l15, rep: S.rep, d: { ...doseS3() } }),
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
    S.dose = { ...d, ...planListe(sitM()) };
  }
}
function absorber() {
  const x = brou(),
    av = versFin(doseS3());
  DR = null;
  S.prd = x.prd;
  S.l15 = x.l15;
  S.rep = x.rep;
  S.mois = x.mois;
  S.trv = x.trv && Object.keys(x.trv).length ? x.trv : null;
  S.cmpT = !!x.cmpT;
  situation(x.sit);
  /* une rue en travaux ce mois-là sort des suggestions ; celles que l'utilisateur garde restent */
  if (x.sit === 'date') S.prop = (T => S.prop.filter(p => p.k || !T.has(p.n)))(new Set(ruesT()));
  poserReglage(x.d, av);
}
/* un seul bouton, toujours utile : lancer ce qui a changé, ou continuer à chercher à partir de la liste */
/* avec le réglage fin, on peut aussi chercher mieux avec des filtres ou du 20 km/h seulement */
const cherchable = d => d.su > 0 || (d.niv < 0 && (d.fi || d.v20));
/* [texte, actif, précision]. « Repenser les rues » seulement quand une recherche partira vraiment */
const boutonGo = () =>
  enAttente()
    ? [brou().d.su > 0 ? 'Repenser les rues' : 'Lancer le calcul', 1, 'Votre scénario a changé']
    : RC
      ? ['Calcul en cours', 0, '']
      : cherchable(brou().d)
        ? ['Repenser les rues', 1, "L'outil cherche mieux"]
        : ['Demander des suggestions', 1, ''];
function simuler(sans) {
  sans = sans === true;
  let force = false;
  if (!enAttente() && !sans) {
    if (RC) return;
    if (!cherchable(brou().d)) reglage(x => (x.d = auNiv(2)));
    else if (!brou().d.su) force = true;
  }
  if (JO) journee(false);
  if (PH) phases(false);
  shut();
  if (RC) {
    RC.fin();
    RC = null;
  }
  RCE = null;
  PLI = null;
  notePre();
  absorber();
  S.plan = null;
  upd(true);
  if (S.sc === 6 && (S.dose.su || force) && !sans) recalcul();
}
/* ----- ce que la recherche a changé dans la liste ----- */
let PRE_ = null;
const notePre = () => (PRE_ = { p: S.prop.map(p => ({ ...p })), m: S.mel.map(m => ({ ...m })) });
function ecartListe() {
  const ob = l => Object.fromEntries(l.map(p => [p.n, sensP(p)])),
    a = ob(PRE_?.p || S.prop),
    b = ob(S.prop),
    M = PRE_?.m || S.mel,
    fa = melF(M).map(melCle),
    fb = melF(S.mel).map(melCle),
    p = fb.filter(k => !fa.includes(k)).length,
    m = fa.filter(k => !fb.includes(k)).length,
    va = melV(M),
    vb = melV(S.mel);
  const plus = Object.keys(b).filter(n => !(n in a)),
    moins = Object.keys(a).filter(n => !(n in b)),
    autre = Object.keys(b).filter(n => n in a && a[n] !== b[n]),
    v = va !== vb ? (!vb ? '20 km/h retiré' : va ? '20 km/h modifié' : '20 km/h ajouté') : '';
  return {
    plus,
    moins,
    autre,
    n: plus.length + moins.length + autre.length + p + m + (v ? 1 : 0),
    t: [
      plus.length && plur(plus.length, 'nouvelle rue', 'nouvelles rues'),
      autre.length && plur(autre.length, 'sens changé', 'sens changés'),
      moins.length && plur(moins.length, 'rue retirée', 'rues retirées'),
      p && plur(p, 'filtre ajouté', 'filtres ajoutés'),
      m && plur(m, 'filtre retiré', 'filtres retirés'),
      v,
    ].filter(Boolean),
  };
}
/* état de la liste suggérée : [style, étiquette, explication du menu], ou null si l'outil ne suggère rien */
function etatSug() {
  const d = brou().d,
    p = S.plan,
    c = p?.chg;
  if (RC) return ['cours', `en cours, ${Math.floor(RC.p * 100)} %`, "L'outil repense ces rues pour votre scénario. La liste changera s'il trouve mieux."];
  if (!d.niv || (d.niv < 0 && cleD(d) === cleD(ZERO))) return null;
  if (enAttente())
    return d.su > 0
      ? ['att', 'à repenser', "Votre scénario a changé depuis cette liste. Lancez le calcul : l'outil cherchera de nouveau dans toute la ville."]
      : ['att', 'à recalculer', 'Votre scénario a changé. Lancez le calcul pour voir son effet.'];
  if (p && !p.bon) return ['dep', 'rien trouvé', "L'outil a cherché pour votre scénario. Aucun des changements essayés n'apporte un gain net."];
  if (p && !c?.n) return ['ok', 'confirmées', "L'outil a cherché d'autres rues pour votre scénario et n'a rien trouvé de nettement mieux. Cette liste reste la meilleure trouvée."];
  if (p) return ['ok', `repensées : ${plur(c.n, 'changement', 'changements')}`, `L'outil a repensé cette liste pour votre scénario : ${c.t.join(', ')}.${c.moins.length ? ` Retirées : ${esc(tri(c.moins).join(', '))}.` : ''}`];
  if (S.sc >= 1 && S.sc <= 5) return ['dep', 'pré-suggestion', "C'est une pré-suggestion, préparée à l'avance pour la ville d'aujourd'hui, à l'heure de pointe. Ajoutez un projet ou une rue, puis lancez le calcul : l'outil cherchera de nouveau dans toute la ville et changera la liste s'il trouve mieux."];
  return d.su > 0 ? ['dep', 'non repensées', "Cette liste n'a pas été repensée ici pour votre scénario. Lancez le calcul : l'outil cherchera de nouveau dans toute la ville."] : null;
}
/* ----- textes ----- */
const combien = (r, M) => [r && plur(r, 'rue', 'rues'), melF(M).length && plur(melF(M).length, 'filtre', 'filtres'), melV(M) && '20 km/h'].filter(Boolean).join(', ');
/* les deux parties, en mots : bandeau, téléphone et fenêtre « Partager » */
function dires() {
  const b = brou(),
    d = b.d,
    q = b.rep && S.rep ? bloque() : '',
    fin = d.niv < 0 && cleD(d) !== cleD(ZERO),
    /* réglage fin : les curseurs sont des maximums */
    maxi = [d.su && plur(d.su, 'sens unique', 'sens uniques'), d.fi && plur(X_.filtres[d.fi], 'filtre', 'filtres'), d.v20 && '20 km/h'].filter(Boolean).join(', ');
  return {
    ville: [Maj(PRD[b.prd][0]).replace("À l'heure", 'Heure'), sitNom(b)].join(', '),
    proj: [b.rep && `République${q ? ` (bloqué par ${q})` : ''}`, b.l15 && 'Ligne 15'].filter(Boolean).join(', '),
    vous: combien(S.rules.length + gardees().length, S.mel.filter(m => m.g)),
    niv: d.niv > 0 ? `${NIV[d.niv].nom} (+${pcN(NIV[d.niv])} % de trajet au plus)` : fin ? `${maxi} au plus` : 'Aucune suggestion',
    fin,
    nivC: d.niv > 0 ? 'Niveau ' + NIV[d.niv].nom.toLowerCase() : fin ? 'Réglage fin' : 'Aucune suggestion',
    /* anciens plans à filtres, ouverts par un lien : leur contenu n'est pas dans la liste */
    sug: S.sc >= 2 && S.sc <= 5 && !DR ? maxi : combien(libres().length, S.mel.filter(m => !m.g)),
  };
}
/* fenêtre étroite ou basse : chaque partie se replie en une ligne. PLI = partie ouverte */
const ETR = matchMedia('(max-width: 1180px), (max-height: 500px)');
let PLI = null;
/* écran tourné ou fenêtre élargie : tout se replie, la carte retrouve sa place */
[ETR, matchMedia('(orientation: portrait)'), matchMedia('(max-height: 500px)')].forEach(m =>
  m.addEventListener('change', () => {
    PLI = null;
    ask();
  }),
);
function ask() {
  if (PH && !PH.entier) return phEntier(ask);
  const t = dires(),
    att = enAttente(),
    [gt, go, gs] = boutonGo(),
    e = etatSug(),
    et = e ? ` <span class="et ${e[0]}">${e[1]}</span>` : '',
    bl = (m, a, v) => `<button data-m="${m}" aria-haspopup="true"><span><small>${a}</small>${v}</span></button>`,
    titre = (i, a, em, court) =>
      ETR.matches
        ? `<button class="gt" data-pli="${i}" aria-expanded="${PLI === i}"><i>${i + 1}</i><span>${a}<u>${court}</u></span></button>`
        : `<b class="gt"><i>${i + 1}</i>${a} <em>${em}</em></b>`,
    gr = (i, a, em, court, h, f = '') => `<span class="gr${i ? ' out' : ''}${PLI === i ? ' ouv' : ''}" role="group" aria-label="${a}">${titre(i, a, em, court)}<span class="gb">${h}${f}</span></span>`;
  $('ask').className = 'pas';
  $('ask').innerHTML =
    gr(
      0,
      'Votre scénario',
      'ce que vous décidez',
      esc([t.ville, t.proj, t.vous].filter(Boolean).join(', ')),
      bl('ctx', 'Ville et heure', esc(t.ville)) + bl('proj', 'Projets', esc(t.proj || 'Aucun')) + bl('ru', 'Vos changements de rues', t.vous || 'Aucun'),
    ) +
    gr(
      1,
      "Ce que l'outil suggère",
      'repensé à chaque calcul, pour votre scénario',
      `${t.nivC}${t.sug ? ', ' + t.sug : ''}${et}`,
      bl('reg', t.fin ? 'Réglage fin' : 'Niveau de changement', esc(t.niv)) + bl('sug', 'Rues suggérées', `${t.sug || 'Aucune'}${et}`),
      `<button id="go" class="${att ? 'pret' : ''}" ${go ? '' : 'disabled'}><span>${gt}${gs ? `<small>${gs}</small>` : ''}</span></button>`,
    );
  $('ask').dataset.q = S.rep && brou().rep ? bloque() : '';
  document.body.classList.toggle('brouillon', att);
}
const mesure = (b = brou()) => (b.sit === 'aujourdhui' && b.prd === 'peak' && !b.l15 && !b.rep && !S.rules.length && !gardees().length && !S.mel.some(m => m.g) && !S.laisse.length && b.d.niv < 0 && !b.d.su ? X_.grille?.[cleD(b.d)] : null);
const IN_ = c => D.sit.sit.aujourdhui.ind.pk[c];
const MOTS = {
  su: ['Sens uniques proposés par l\'outil', "L'outil choisit lui-même les rues, dans toute la ville, selon vos changements. Elles entrent dans « Rues suggérées », où vous pouvez les garder, les inverser ou les retirer. L'outil ne touche ni aux rues que vous avez choisies, ni aux rues de bus, ni aux grands axes."],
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
    return `${d.niv > 0 ? cout(NIV[d.niv]) : ''}<p>${d.niv > 0 ? "L'outil choisit lui-même le mélange et les rues, puis affiche ce qu'il a retenu dans « Rues suggérées ». " : ''}De 2 à 5 min sur un ordinateur, plus sur un téléphone.</p>`;
  if (d.niv === 0 || cleD(d) === cleD(ZERO)) return '<p>Seuls vos changements de rues sont simulés. Le résultat arrive en quelques secondes.</p>';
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
  if (!g) return "<p><b>Pas encore mesuré dans ce contexte.</b> Lancez le calcul : il donnera un premier chiffre, sur un seul tirage.</p>";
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
    Object.keys(SITS).filter(k => !SITS[k][4]).map(k => k === 'date' ? opt(b.sit === k, 'La ville à un mois précis', 'Les rues en travaux ce mois-là, selon leurs dates. Le chantier de la ligne 15 suit aussi son calendrier.', 'dsit:date') + (b.sit === 'date' ? menuMois(b) : '') : opt(b.sit === k, SITS[k][1], SITS[k][2], 'dsit:' + k)).join('') +
    '<h3>À quel moment ?</h3><div class="pick">' +
    Object.keys(PRD).map(k => `<button data-k="dprd:${k}" aria-pressed="${b.prd === k}">${PRD[k][1]}</button>`).join('') +
    '</div><div class="pied"><button class="btn" data-k="vproj">Suite : les projets</button></div>';
}
function menuProj(el) {
  const b = brou();
  el.innerHTML =
    '<h3>Avec quels projets ?</h3><p>Ils font partie de votre scénario : l\'outil en tient compte pour ses suggestions.</p>' +
    opt(b.l15, 'Métro ligne 15', 'Horizon 2031. Une partie des trajets est-ouest quitte la voiture (hypothèse du modèle).', 'dl15', 'box') +
    opt(b.rep, 'Avenue de la République', 'Une voie pour les voitures vers les Quatre-Chemins, couloir bus, piste cyclable et centre piéton. Si un autre choix contredit le projet, une alerte le dit.', 'drep', 'box') +
    '<div class="pied"><button class="btn" data-k="vru">Suite : vos changements de rues</button></div>';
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
  if (clicT(k, v)) return $('menu').querySelector(`[data-k="${b.dataset.k}"]`)?.focus({ preventScroll: true });
  if (k === 'dsit') {
    reglage(x => {
      x.sit = v;
      if (v === 'date') x.mois ??= TAUJ;
    });
    draw();
  }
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
  else if (k === 'vproj') return menu('proj');
  else if (k === 'vru') return menu('ru');
  else return;
  const y = $('menu').scrollTop;
  menu(k === 'dniv' ? 'reg' : k === 'dl15' || k === 'drep' ? 'proj' : 'ctx');
  $('menu').scrollTop = y;
  $('menu').querySelector(`[data-k="${b.dataset.k}"]`)?.focus({ preventScroll: true });
});
$('ask').addEventListener('click', e => {
  if (e.target.closest('#go')) return simuler();
  const p = e.target.closest('[data-pli]');
  if (!p) return;
  const i = +p.dataset.pli;
  shut();
  PLI = PLI === i ? null : i;
  ask();
  $('ask').querySelector(`[data-pli="${i}"]`).focus({ preventScroll: true });
});
/* ----- sous le résultat : pousser à ajuster puis relancer ----- */
function pistes() {
  if (JO || PR || enAttente() || RC) return '';
  return `<span class="hab pst"><b>Et ensuite ?</b> <button class="lk" data-piste="${libres().length || S.mel.some(m => !m.g) ? 'sug' : 'ru'}">${libres().length || S.mel.some(m => !m.g) ? 'Garder, inverser ou retirer des rues suggérées' : "Modifier une rue : l'outil adapte toute la ville"}</button> · <button class="lk" data-piste="reg">Changer de niveau</button>${HI.length > 1 ? ' · <button class="lk" data-piste="hist">Comparer vos propositions</button>' : ''}</span>`;
}
document.querySelector('footer').addEventListener('click', e => {
  const b = e.target.closest('[data-piste]');
  if (b) b.dataset.piste === 'hist' ? show('plan') : menu(b.dataset.piste);
});
