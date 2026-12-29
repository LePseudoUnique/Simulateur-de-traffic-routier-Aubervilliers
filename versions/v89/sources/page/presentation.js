/* ---------- mode présentation (v74) ----------
   Une visite d'environ une minute. Ajouter une étape : une ligne dans ETAPES. Tous les chiffres sont lus dans les résultats sur plusieurs tirages.
   s = secondes, e = état de la page, vue = tronçons à cadrer (sinon toute la ville), t = titre, x = texte. */
const SR = (k, c) => D.sit.sit[k].rues.pk[c],
  SM = (k, c) => D.sit.sit[k].ms[NV.actif].pk[c],
  ent = x => nf(Math.abs(x)),
  noms = a => (a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' et ' + a.at(-1)),
  minus = n => n.replace(/^(Rue|Avenue|Boulevard|Quai|Cours|Allée|Place)/, m => m.toLowerCase()),
  la = n => (/^(Avenue|Allée)/.test(n) ? "l'" : /^(Boulevard|Quai|Cours)/.test(n) ? 'le ' : 'la ') + minus(n);
const FERM = () => D.etats.filter(x => x.action === 'ferme' && x.situations.includes('aujourdhui'));
const ETAPES = [
  {
    s: 10,
    e: { sit: 'rouverte', sc: 0, lens: 'trafic' },
    t: 'Une ville traversée',
    x: () =>
      `Environ <b>${nf(Math.round(D.sim.origines.source.traversants_jour / 1000) * 1000)} voitures par jour</b> traversent Aubervilliers sans s'y arrêter. Une partie coupe par les rues de quartier. L'objectif : réduire ce trafic de passage, pour la sécurité de tous et pour l'écologie.`,
  },
  {
    s: 10,
    e: { sit: 'chantier', sc: 0, lens: 'fond' },
    vue: () => FERM().flatMap(catE),
    t: "L'avenue de la République ferme",
    x: () => {
      const f = FERM()[0];
      return `Depuis ${/^\d+(er)? \D/.test(jm(f.du)) ? 'le ' : ''}${jm(f.du)}, les voitures ne passent plus, pour le chantier de la ligne 15. Fin annoncée : ${jm(f.au)}.`;
    },
  },
  {
    s: 13,
    e: { sit: 'chantier', sc: 0, lens: 'delta' },
    t: 'Les voitures se reportent',
    x: () => {
      const m = SM('chantier', '0'),
        r = SR('chantier', '0').plus.slice(0, 3),
        net = Math.abs(m.q_m) > m.q_sd;
      return (
        (net
          ? `Le transit dans les rues de quartier ${m.q_m > 0 ? 'augmente' : 'baisse'} d'environ <b>${ent(m.q_m)} %</b> (± ${nf(m.q_sd)}).`
          : "Dans les rues de quartier, l'effet moyen n'est pas net.") +
        (r.length ? ` Les rues qui se chargent le plus : ${noms(r.map(x => esc(minus(x[0]))))}.` : '')
      );
    },
  },
  {
    s: 13,
    e: { sit: 'aujourdhui', sc: 1, lens: 'delta' },
    t: 'Une piste : changer des sens uniques',
    x: () => {
      const c = S.va,
        m = SM('aujourdhui', c),
        v = D.sit.sit.aujourdhui.ind.pk[c].vcom;
      return `${rueB(PB())} rues locales changent de sens ou passent en sens unique. Le transit dans les rues de quartier ${m.q_m < 0 ? 'baisse' : 'augmente'} d'environ <b>${ent(m.q_m)} %</b> (± ${nf(m.q_sd)}). ${sens(v, 1) < 0 ? `Il y a aussi environ <b>${pcA(v[0])} %</b> de voitures en moins dans la ville (± ${nf(v[1], 1)}).` : ''}${VA().boucles.length ? ' À un carrefour, il devient obligatoire de tourner.' : ''}`;
    },
  },
  {
    s: 9,
    e: { sit: 'aujourdhui', sc: 1, lens: 'delta' },
    vue: () => {
      const r = SR('aujourdhui', S.va).plus[0];
      return r ? C.map((c, i) => (c.nom === r[0] ? i : -1)).filter(i => i >= 0) : [];
    },
    t: 'Un point à discuter',
    x: () => {
      const r = SR('aujourdhui', S.va).plus,
        d = ` Les trajets en voiture dans la ville changent de ${pct(SM('aujourdhui', S.va).int_m)}.`;
      return r.length
        ? `Sur ${esc(la(r[0][0]))}, on passe d'environ <b>${nf(r[0][1])} à ${nf(r[0][2])} voitures par heure</b> (${evoR(r[0][1], r[0][2]).replace(' *', '')}).${r[1] ? ` ${esc(la(r[1][0])[0].toUpperCase() + la(r[1][0]).slice(1))} se charge aussi.` : ''}${d} C'est à discuter avec les habitants.`
        : 'Aucune rue ne se charge nettement dans le modèle.' + d;
    },
  },
  {
    s: 9,
    e: { sit: 'aujourdhui', sc: 1, lens: 'trafic', rid: true },
    t: 'À vous de comparer',
    x: () => "À gauche, la ville aujourd'hui. À droite, avec le plan. Cliquez ensuite sur votre rue pour la fermer ou changer son sens.",
  },
];
let PR = null;
function presVoir() {
  const n = ETAPES.length,
    p = PR,
    e = ETAPES[p.i];
  $('ptx').innerHTML = p.pret
    ? `<h2>${e.t}</h2><p>${e.x()}</p>`
    : `<h2>${p.vu ? ETAPES[p.vu - 1].t : 'Préparation'}</h2><p>Le modèle calcule l'étape suivante…</p>`;
  $('pbar').innerHTML = ETAPES.map(
    (_, i) =>
      `<button data-i="${i}" aria-label="Étape ${i + 1} sur ${n}" ${i === p.i ? 'aria-current="step"' : ''}><i style="width:${i < p.i ? 100 : 0}%"></i></button>`,
  ).join('');
  presBtn();
}
function presBtn() {
  $('ppl').textContent = PR.fin ? 'Revoir' : PR.pause ? 'Lire' : 'Pause';
  $('pprev').disabled = !PR.i;
  $('pnext').textContent = PR.i === ETAPES.length - 1 ? 'Essayer moi-même' : 'Suivant';
}
function presAller(i) {
  const e = ETAPES[i],
    p = PR;
  closeCard(); /* v77 : une fiche ouverte pendant l'étape restait à l'écran sans rue, et ses boutons plantaient */
  p.i = i;
  p.t = 0;
  p.pret = false;
  p.fin = false;
  p.auto = true;
  Object.assign(
    S,
    {
      sc: 0,
      eq: false,
      prd: 'peak',
      l15: false,
      rep: false,
      rules: [],
      sel: null,
      plan: null,
      niv: NV.actif,
      wm: 'symetrique',
      rid: false,
      sur: { amen: true, anim: p.anim },
    },
    e.e,
  );
  situation(S.sit);
  if (!p.vu) presVoir();
  ask();
  lens();
  was = changed();
  run();
}
/* appelé quand le résultat de l'étape est affiché */
function presPret() {
  const p = PR;
  if (!p || p.pret) return;
  p.pret = true;
  p.vu = p.i + 1;
  const e = ETAPES[p.i],
    v = e.vue ? e.vue() : [];
  presVoir();
  RX = 0.5;
  ridClip();
  if (v.length) map.flyToBounds(L.latLngBounds(v.flatMap(i => C[i].coords)).pad(0.45), { maxZoom: 16.5, duration: 1.2 });
  else {
    const b = map.getBoundsZoom(box);
    Math.abs(map.getZoom() - b) > 0.6 ? map.flyToBounds(box, { padding: [20, 20], duration: 1.2 }) : home();
  }
}
let PT = 0;
function presTemps(t) {
  if (!PR) return;
  requestAnimationFrame(presTemps);
  const p = PR,
    dt = Math.min(0.1, (t - PT) / 1000);
  PT = t;
  if (!p.pret || p.pause || p.fin || document.hidden) return;
  const e = ETAPES[p.i];
  p.t += dt;
  const b = $('pbar').children[p.i]?.firstChild;
  if (b) b.style.width = Math.min(100, (100 * p.t) / e.s) + '%';
  if (S.rid && p.auto && window.__ridAuto !== 0) ridPlace(0.5 + 0.32 * Math.sin((p.t * 2 * Math.PI) / e.s));
  if (p.t >= e.s) {
    if (p.i < ETAPES.length - 1) presAller(p.i + 1);
    else {
      p.fin = true;
      presBtn();
    }
  }
}
function presDebut() {
  DR = null;
  if (PR) return;
  journee(false);
  if (RC) {
    RC.fin();
    RC = null;
  }
  shut();
  pop(false);
  closeCard();
  moiOuvrir(false);
  grand(false);
  PR = {
    i: 0,
    t: 0,
    vu: 0,
    pause: matchMedia('(prefers-reduced-motion:reduce)').matches,
    anim: !matchMedia('(prefers-reduced-motion:reduce)').matches,
    av: JSON.stringify({ ...S, sel: null }),
  };
  window.__ridAuto = 1;
  document.body.classList.add('pres');
  moiDessin();
  $('pres').hidden = false;
  map.invalidateSize({ animate: false });
  home();
  presAller(0);
  /* les étapes suivantes sont calculées d'avance, sauf si l'habitant demande autre chose entre-temps */
  prevus = ETAPES.slice(1).map(x => demande({ ...S, ...x.e }));
  lancer();
  $('pnext').focus({ preventScroll: true });
  PT = performance.now();
  requestAnimationFrame(presTemps);
}
function presFin(garder) {
  if (!PR) return;
  const av = JSON.parse(PR.av);
  PR = null;
  prevus = [];
  closeCard();
  document.body.classList.remove('pres');
  $('pres').hidden = true;
  if (garder) Object.assign(S, { lens: 'delta', rid: false, sel: null, sur: { amen: true, anim: av.sur.anim } });
  else Object.assign(S, av);
  situation(S.sit);
  map.invalidateSize({ animate: false });
  home();
  ask();
  lens();
  was = changed();
  run();
  $('b_pres').focus({ preventScroll: true });
}
$('b_pres').onclick = presDebut;
$('pquit').onclick = () => presFin(false);
$('pprev').onclick = () => presAller(Math.max(0, PR.i - 1));
$('pnext').onclick = () => (PR.i === ETAPES.length - 1 ? presFin(true) : presAller(PR.i + 1));
$('ppl').onclick = () => {
  if (PR.fin) {
    presAller(0);
    return;
  }
  PR.pause = !PR.pause;
  presBtn();
};
$('pbar').onclick = e => {
  const b = e.target.closest('[data-i]');
  if (b) presAller(+b.dataset.i);
};
document.addEventListener(
  'keydown',
  e => {
    if (!PR || $('dlg').open) return;
    if (e.key === 'Escape') {
      e.stopImmediatePropagation();
      presFin(false);
    } else if (document.activeElement !== $('rid') && /Arrow(Left|Right)/.test(e.key)) {
      e.preventDefault();
      e.key === 'ArrowRight' ? PR.i < ETAPES.length - 1 && presAller(PR.i + 1) : presAller(Math.max(0, PR.i - 1));
    }
  },
  true,
);
