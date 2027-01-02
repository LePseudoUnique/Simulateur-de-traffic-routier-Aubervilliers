/* ---------- état ---------- */
/* plan de sens uniques publié : e = brin fermé, ~e = brin virtuel ouvert (rue déjà à sens unique, inversée) */
const E0 = D.sim.edges,
  PUB = E0.flatMap((e, i) => (e[2] & 1 && !(e[2] & 2) ? [i] : !(e[2] & 1) && e[2] & 2 ? [~i] : [])),
  OUVR = new Set(E0.flatMap(e => (e[2] & 1 ? [e[0] + '_' + e[1]] : []))),
  INV = e => !OUVR.has(E0[e][1] + '_' + E0[e][0]);
/* situations de la ville : la liste des rues vient de D.etats, les changements de brins de D.sim.situations */
const NS_Q = () => -D.sim.params.bilan_min_quartiers_drop_pct;
const SITS = {
  aujourdhui: [
    'avec les travaux',
    "La ville aujourd'hui, avec les travaux",
    "La traversée de l'avenue de la République est fermée pour le chantier de la ligne 15. Aucun comptage n'a été fait depuis : c'est une prévision.",
    "Aujourd'hui",
  ],
  date: {} /* v105 : textes selon le mois, écrits par travaux.js */,
  rouverte: [
    'avec la traversée rouverte',
    'Traversée rouverte, dans les deux sens',
    "La ville comme avant le chantier, seule situation comparée aux comptages. Le Département prévoit plutôt un sens unique vers les Quatre-Chemins en 2027 : c'est « ajouter un projet ».",
    'Traversée rouverte',
  ],
  chantier: ['depuis le chantier', "La ville aujourd'hui, comparée à l'avant-chantier", 'Sert à la présentation.', 'Avant le chantier', 1],
  definitive: [
    'avec la traversée fermée pour toujours',
    'Fermeture définitive de la traversée',
    "Hypothèse à tester, pas un projet annoncé. Les sens de circulation d'avant le chantier sont rétablis. Tout est comparé à la traversée rouverte.",
    'Traversée rouverte',
  ],
};
D.sit.sit.date = { ...D.sit.sit.aujourdhui, rues: null, transit: null }; /* aucun résultat publié pour une ville datée : marges habituelles seulement */
const RF = () => SITS[S.sit][3],
  DEF = () => S.sit === 'definitive',
  SEUL = () => DEF() || S.sit === 'chantier' || (S.sit === 'date' && S.cmpT); /* SEUL : la situation est elle-même comparée à une autre */
/* variantes du plan de sens uniques : calcul/variantes_sens_uniques.json */
const VL = D.variantes.liste,
  VA = () => VL.find(v => v.id === S.va) || VL[0],
  PB = () => (S.sc === 6 ? S.dose.bSu : VA().brins || PUB),
  cid = () => (S.sc === 1 ? VA().id : S.sc === 6 ? (S.dose.niv >= 0 ? 'n' + S.dose.niv : 'd' + [S.dose.su, S.dose.fi, S.dose.v20].join('-')) : String(cs_()));
const PRD = {
  hpm: ['le matin', 'Heure de pointe du matin', 'Même nombre de voitures qu\'en pointe moyenne : aucun comptage ne permet de mieux séparer matin et soir. Seul le sens du transit change.'],
  hps: ['le soir', 'Heure de pointe du soir', 'Même nombre de voitures qu\'en pointe moyenne. Le transit va surtout dans le sens inverse du matin.'],
  peak: ["à l'heure de pointe", 'Heure de pointe moyenne', 'Trafic équilibré dans les deux sens. Seul réglage de pointe testé sur 5 tirages.'],
  offpeak: ['en journée', 'En journée, de 11 h à 15 h', "Un peu moins de voitures qu'en pointe : les bouchons durent presque toute la journée."],
};
const nb = (i, f) => f(D.mod[i]);
const nF = D.plan.filtres.length,
  nD = D.plan.double_sens.length,
  nE = D.plan.filtres.filter(x => x.e).length,
  nDE = D.plan.double_sens.filter(x => x.e).length,
  QE = D.plan.quartiers,
  rueB = b => new Set(b.filter(e => e >= 0).map(e => D.sim.names[E0[e][14]])).size,
  nO = rueB(PUB);
const SCN = [
  ['on ne changeait rien', 'Aucun aménagement', 'Les rues restent comme dans la situation choisie.'],
  [
    'on changeait des sens uniques',
    'Sens uniques optimisés',
    `${nO} rues locales passent en sens unique ou changent de sens, pour gêner le transit. Aucune adresse ni aucun parking connu n'est coupé. Pas de rue de bus. Les vélos gardent le double sens.`,
  ],
  [
    `on posait ${nF} filtres modaux`,
    `Filtres modaux, plan à ${nF} filtres`,
    `Le grand plan : ${QE[1]} quartiers sur ${QE[2]}. Au-delà, les feux des avenues saturent. Les trajets en voiture des habitants s'allongent nettement. Vélos, piétons, bus et secours passent. Accès aux parkings à vérifier sur place. ${nD} rues passent à double sens.`,
  ],
  [`on posait ${nF} filtres et du 20 km/h`, `${nF} filtres et 20 km/h`, 'Les mêmes filtres, avec du 20 km/h près des écoles et des parcs.'],
  [
    `on posait ${nE} filtres modaux`,
    `Filtres modaux, plan à ${nE} filtres`,
    `Le plan léger : ${QE[0]} quartiers sur ${QE[2]}. Le transit baisse moins, et les trajets des habitants s'allongent moins. ${nDE} ${nDE > 1 ? 'rues passent' : 'rue passe'} à double sens.`,
  ],
  [`on posait ${nE} filtres et du 20 km/h`, `${nE} filtres et 20 km/h`, `Les mêmes ${nE} filtres, avec du 20 km/h près des écoles et des parcs.`],
];
/* cas affiché : 0 à 3 comme avant (plan à 57 filtres), 4 et 5 = plan à 20 filtres sans et avec 20 km/h */
const cs_ = () => (S.eq && S.sc >= 2 ? S.sc + 2 : S.sc),
  duPlan = a => (S.sc === 6 ? (a === D.plan.filtres ? melF().map(m => ({ c: m.c, rue: m.n, bus: m.bus || [], subst: m.subst, voisin: m.voisin, k: m.k, neuf: m.g })) : a.filter(x => melF().some(m => m.k === x.k))) : S.eq ? a.filter(x => x.e) : a);
const DOSE_ = () => S.sc === 6 && S.dose; /* réglage par curseurs */
const COURT = ['Fermeture seule', VL[0].court, nF + ' filtres', nF + ' filtres + 20 km/h', nE + ' filtres', nE + ' filtres + 20 km/h'],
  ORD = [1, 2, 4, 3, 5],
  NOMC = { ...COURT, ...Object.fromEntries(VL.map(v => [v.id, v.court])), r: 'République seul', ...Object.fromEntries(VL.map(v => ['r' + v.id, 'République et ' + v.court])) },
  ORDV = [...VL.map(v => v.id), '2', '4', '3', '5'];
const NV = D.sim.niveaux_velo || null;
if (NV) NV.multiseed = D.sit.sit.aujourdhui.ms;
function situation(k) {
  S.sit = k;
  const x = D.sit.sit[k];
  NV.multiseed = x.ms;
  IN = x.ind;
  KT = x.tir;
}
/* v84 : le projet République se combine avec toutes les villes de départ. Ce qui le contredit est signalé (projet.js), jamais bloqué. */
function projet() {
  S.rep = !S.rep;
}
/* nom d'un cas publié : r = projet seul, r1 = projet et 12 sens uniques (sources/cas.js) */
const casProjet = () => 'r' + (S.sc ? cid() : '');
/* marge habituelle des plans publiés : les cas ajoutés avec le projet n'y entrent pas, pour ne pas changer les marges des autres résultats */
const pourMarge = (o, k = S.sit) => Object.entries(o).filter(([c]) => c[0] !== 'r' || (c === 'r' && k === 'rouverte')).map(x => x[1]);
const S = {
  va: D.variantes.defaut,
  rid: false,
  sit: 'aujourdhui',
  mois: null /* v105, ville datée : 'AAAA-MM' */,
  trv: null /* dates changées et chantiers ajoutés (travaux.js) */,
  cmpT: false,
  niv: NV ? NV.actif : null,
  sc: 1,
  eq: false,
  prd: 'peak',
  l15: false,
  rep: false,
  wm: NS.wardrop_mode || 'symetrique',
  dem: null /* v93 : trajets qui disparaissent. null = réglage publié, 'aucune', 'forte' */,
  tr: null /* v93 : part de transit au départ. null = réglage publié, sinon une clé de D.partTransit.jeux */,
  lens: 'delta',
  sur: { amen: true, anim: !matchMedia('(prefers-reduced-motion:reduce)').matches },
  rules: [],
  sel: null,
  plan: null,
};
(D.sim.initial_live_rules || []).forEach(r => S.rules.push({ ...r }));
S.rules = S.rules.filter(r => r.nom !== 'Avenue de la République');
const past = [];
let CTL = null,
  B = null,
  AX = null,
  busy = true;
const changed = () => SEUL() || S.sc > 0 || S.l15 || S.rep || S.rules.length > 0 || (S.sc > 0 && S.prop.length > 0);
/* curseurs : sens uniques réellement posés (hors tronçons des filtres) et rues à 20 km/h */
const brinsSU = () => (S.sc === 6 ? S.dose.bSu : S.sc === 1 ? PB() : []);
const catsLent = () => [...new Set((melV() ? X_.lent[melV() - 1] : []).map(e => E0[e][13]).filter(i => i >= 0))];
