/* ---------- « Et dans ma rue ? » et « Tester mon trajet » (v75) ----------
   Une seule recherche d'adresse pour les deux, dans la page : la Base Adresse Nationale d'Aubervilliers est embarquée (D.adresses, adresses.py).
   Une adresse est une donnée personnelle : rien n'est envoyé, rien n'est écrit dans le navigateur, et l'adresse n'entre jamais dans S (l'état de la page). */
const MOI = {
    autour: 300 /* mètres autour de l'adresse pour compter commerces et écoles (choix) */,
    accord: 0.8,
  } /* part des tirages qui doivent aller dans le même sens, comme pour les commerces */,
  TR = { ouvert: false, ong: 'rue', a: null, b: null, crit: 's', cadre: false, q: {} };
const RT = TRAJET.preparer(D.sim, C),
  AB = ['a', 'b'],
  tel = () => innerWidth <= 640;
/* ----- recherche ----- */
const ABR = {
  av: 'avenue',
  ave: 'avenue',
  bd: 'boulevard',
  bld: 'boulevard',
  boul: 'boulevard',
  r: 'rue',
  pl: 'place',
  all: 'allee',
  imp: 'impasse',
  pass: 'passage',
  ch: 'chemin',
  st: 'saint',
  ste: 'sainte',
  dr: 'docteur',
  gal: 'general',
  gl: 'general',
};
const mots = s => TRAJET.norme(s).split(' ').filter(Boolean),
  VOIES = (() => {
    const l = D.adresses.rues.map(([nom, n]) => ({ nom, n: n.map(([k, a, o]) => ({ k, la: 48.9 + a / 1e5, lo: 2.36 + o / 1e5 })), m: mots(nom) })),
      vu = new Set(l.map(v => v.m.join(' ')));
    /* rues du modèle sans adresse dans la base */
    names.forEach(([nom, i]) =>
      nom.split(' / ').forEach(x => {
        const m = mots(x);
        if (!vu.has(m.join(' ')) && !/Tunnel|Autoroute|Viaduc/.test(x)) {
          vu.add(m.join(' '));
          l.push({ nom: x, n: [], m, la: C[i].lat, lo: C[i].lon });
        }
      }),
    );
    return l;
  })();
const VILLES = Object.values(D.sim.communes || {})
  .filter(c => c.code !== '93001')
  .map(c => ({ nom: c.nom, la: c.lat, lo: c.lon, m: mots(c.nom), d: TRAJET.dist([c.lat, c.lon], [48.9135, 2.3845]) }))
  .sort((x, y) => x.d - y.d);
const colle = (q, m) => q.every(t => m.some(w => w.startsWith(t)));
function chercher(txt, villes) {
  const x = TRAJET.norme(txt),
    h = x.match(/^(\d+)(?: ?(bis|ter|quater|[a-f])(?= |$))? ?(.*)$/),
    num = h ? +h[1] : null,
    rep = h?.[2] || '',
    q = (h ? h[3] : x)
      .split(' ')
      .filter(Boolean)
      .map(t => (ABR[t] && (h ? h[3] : x).split(' ').length > 1 ? ABR[t] : t)),
    o = [];
  if (q.length && q.join('').length > 1) {
    const V = VOIES.filter(v => colle(q, v.m)).sort(
      (a, b) => b.m.at(-1).startsWith(q.at(-1)) - a.m.at(-1).startsWith(q.at(-1)) || a.m.length - b.m.length || a.nom.localeCompare(b.nom, 'fr'),
    );
    V.slice(0, 6).forEach(v => {
      if (num != null && v.n.length) {
        const k = num + (rep ? ' ' + rep : ''),
          e = v.n.find(n => n.k === k);
        if (e) {
          o.push({ t: `${k} ${v.nom}`, la: e.la, lo: e.lo, nom: v.nom, exact: 1 });
          if (!rep)
            v.n
              .filter(n => n.k.startsWith(num + ' '))
              .slice(0, 2)
              .forEach(n => o.push({ t: `${n.k} ${v.nom}`, la: n.la, lo: n.lo, nom: v.nom }));
          return;
        }
        const p = v.n.slice().sort((a, b) => Math.abs(parseInt(a.k) - num) - Math.abs(parseInt(b.k) - num))[0];
        o.push({ t: `${p.k} ${v.nom}`, d: `Le ${k} n'est pas dans la base : numéro le plus proche`, la: p.la, lo: p.lo, nom: v.nom });
        return;
      }
      const p = v.n.length ? v.n[v.n.length >> 1] : v;
      o.push({
        t: v.nom,
        d: v.n.length ? 'Milieu de la rue. Ajoutez un numéro pour être précis' : 'Rue sans numéro dans la base',
        la: p.la,
        lo: p.lo,
        nom: v.nom,
      });
    });
  }
  o.sort((a, b) => (b.exact || 0) - (a.exact || 0));
  o.splice(7);
  if (!villes) return o;
  if (q.length && num == null)
    VILLES.filter(c => colle(q, c.m))
      .slice(0, o.length > 4 ? 2 : 4)
      .forEach(c => o.push({ t: c.nom.replace(' Arrondissement', ''), d: 'Hors de la ville', hors: 1, la: c.la, lo: c.lo }));
  o.push({ t: 'Autre lieu, hors de la ville', d: 'Vous choisirez par où passer', hors: 1 });
  return o;
}
/* ----- sorties de ville : elles viennent du réseau du modèle, comme portes_frontieres.csv ----- */
const PORTES = (() => {
  const com = new Map(D.adresses.portes),
    l = [];
  D.sim.border_gates.forEach((g, gi) => {
    const G = D.gates.find(x => x.g === gi)?.nom,
      nomE = e => {
        const n = E0[e][13] >= 0 ? C[E0[e][13]].nom : '(sans nom)';
        return E0[e][11] & 2 ? 'Autoroute A86' : n !== '(sans nom)' ? n.split(' / ')[0] : null;
      },
      sec = [...g.out_e, ...g.in_e].map(nomE).find(Boolean) || G?.split(' / ')[0] || 'Voie sans nom';
    for (const k of ['out', 'in'])
      g[k + '_e'].forEach(e => {
        const nom = nomE(e) || sec,
          c = com.get(e) || '',
          cs = TRAJET.trace(RT, [e, 0, 1]),
          n = 40;
        let t = 0.5;
        for (let i = 0; i <= n; i++) {
          const p = TRAJET.trace(RT, [e, 0, Math.max(0.001, i / n)]).at(-1);
          if (inTown(p[0], p[1]) !== (k === 'out')) {
            t = i / n;
            break;
          }
        }
        let P = l.find(p => p.nom === nom && p.com === c);
        if (!P) l.push((P = { nom, com: c, out: [], in: [], big: 0 }));
        P[k].push({ e, t: Math.min(1, Math.max(0.02, t)) });
        if (E0[e][11] & 4) P.big = 1;
      });
  });
  l.forEach(p => {
    p.k = p.nom + '|' + p.com;
    p.t = p.nom + (p.com ? ', vers ' + (/^La /.test(p.com) ? p.com.replace(/^La/, 'La') : p.com) : '');
  });
  return l.sort((a, b) => b.big - a.big || a.nom.localeCompare(b.nom, 'fr'));
})();
/* sortie conseillée selon la direction : durée du modèle jusqu'à la sortie, puis ligne droite vers la commune (détour de 30 %, 25 km/h), 1 minute de plus pour une petite rue. Hypothèses, qui ne servent qu'à conseiller. */
const SORTIE = { detour: 1.3, kmh: 25, petite: 60 };
function conseil(z, autre, sort) {
  if (z.la == null || !autre || autre.hors || !B) return null;
  const tt = B.ev.tt,
    ici = TRAJET.pose(RT, autre.r),
    k = sort ? 'out' : 'in',
    ac = TRAJET.acces(RT, autre.r.i, tt, grp_, pied_);
  let m = 1e9,
    r = null;
  PORTES.forEach(p => {
    if (!p[k].length) return;
    const x = TRAJET.trouver(RT, { tt, bans: banS(), dep: sort ? ici : p[k], arr: sort ? p[k] : ici, crit: 's' }, ac, [new Map()]);
    if (!x) return;
    const e = E0[p[k][0].e],
      d = TRAJET.dist(D.sim.nodes[e[sort ? 1 : 0]], [z.la, z.lo]),
      c = x.s + (d * SORTIE.detour) / (SORTIE.kmh / 3.6) + (p.big ? 0 : SORTIE.petite);
    if (c < m) {
      m = c;
      r = p.k;
    }
  });
  return r;
}
const banS = () => (S.sc === 1 ? VA().interdits : null),
  grp_ = i => AX?.[i]?.grp || [i];
/* vraiment fermée aux voitures (travaux, événement, zone piétonne) ; sinon c'est un filtre, et on peut entrer par un bout */
let PIED = new Set();
const pied_ = i => PIED.has(i);
function piedMaj() {
  PIED = new Set([
    ...ETS()
      .filter(x => x.action === 'ferme')
      .flatMap(catE),
    ...S.rules.filter(r => r.action === 'ferme').flatMap(segDe),
  ]);
  if (S.rep)
    E0.forEach((e, i) => {
      if (e[11] & 512 && RT.cat[i] >= 0) PIED.add(RT.cat[i]);
    });
}
/* ----- mots ----- */
const avant = () => (S.sit === 'aujourdhui' ? "aujourd'hui" : S.sit === 'chantier' ? 'avant le chantier' : S.sit === 'date' ? (S.cmpT ? 'sans ces travaux' : sitNom(S)) : 'avec la traversée rouverte'),
  Maj = s => s[0].toUpperCase() + s.slice(1);
const quand = () =>
  ({ hpm: "à l'heure de pointe du matin", hps: "à l'heure de pointe du soir", peak: "à l'heure de pointe", offpeak: 'en journée' })[S.prd] ||
  PRD[S.prd][0];
/* 10 secondes près sous 10 minutes, à la minute au-delà : le modèle ne permet pas mieux */
const mn = s => {
    if (s >= 600) return nf(Math.round(s / 60)) + ' min';
    const r = Math.max(10, Math.round(s / 10) * 10);
    return r < 60 ? r + ' s' : Math.floor(r / 60) + ' min' + (r % 60 ? ' ' + String(r % 60).padStart(2, '0') : '');
  },
  mt = m => nf(Math.round(m / 10) * 10) + '\u00a0m',
  ecS = (a, b) =>
    Math.max(a, b) >= 600
      ? Math.max(1, Math.abs(Math.round(b / 60) - Math.round(a / 60))) + ' min'
      : mn(Math.abs(Math.round(b / 10) - Math.round(a / 10)) * 10);
const vph = x => (x < 10 ? 'moins de 10' : nf(x < 100 ? Math.round(x / 5) * 5 : Math.round(x / 10) * 10));
/* ----- et dans ma rue ? ----- */
const RI = new Map(D.ruesTirages.segs.map((s, i) => [s, i]));
/* rend {b, a, st, n} pour un tronçon : 5 tirages si le cas est publié, sinon le calcul affiché. Mêmes règles que les commerces (CH) */
function etatRue(i) {
  const k = RI.get(i),
    per = S.prd === 'offpeak' ? 'off' : 'pk',
    X = D.ruesTirages.sit[S.sit]?.[per],
    pub = X && k != null && ['peak', 'offpeak'].includes(S.prd),
    c = changed() ? cas() : null;
  if (pub && !changed()) return { b: X.ref[k], a: X.ref[k], st: 'stable', n: D.ruesTirages.n };
  if (pub && c && X.cas[c]) {
    const n = D.ruesTirages.n,
      z = X.cas[c],
      dn = z[1][k],
      up = z[2][k];
    return {
      b: X.ref[k],
      a: z[0][k],
      n,
      st: dn >= MOI.accord * n ? 'calme' : up >= MOI.accord * n ? 'charge' : dn + up <= (1 - MOI.accord) * n + 1e-9 ? 'stable' : 'flou',
    };
  }
  const b = flow(i, 1),
    a = flow(i),
    v = comVar(b, a);
  return { b, a, n: 1, st: v == null ? 'stable' : v > 0 ? 'charge' : 'calme' };
}
/* écoles et crèches d'OpenStreetMap : chacune est rattachée à la rue la plus proche d'elle */
const ECOLES = (() => {
  const o = {},
    sn = [];
  C.forEach((c, i) => {
    if (!RI.has(i)) return;
    c.pois.forEach(p => {
      const m = p.match(/^(.*) \((school|kindergarten), (\d+) m\)$/);
      if (!m) return;
      const x = { nom: m[1], i, d: +m[3], p: [c.lat, c.lon] };
      if (/^(school|kindergarten|cr[eéè]che)$/i.test(m[1])) sn.push(x);
      else if (!o[m[1]] || x.d < o[m[1]].d) o[m[1]] = x;
    });
  });
  const l = Object.values(o);
  sn.sort((a, b) => a.d - b.d).forEach(x => {
    if (!l.some(y => y.sn && TRAJET.dist(x.p, y.p) < 250)) l.push({ ...x, sn: 1 });
  });
  return l;
})();
function autour(z) {
  const o = { calme: [0, 0], charge: [0, 0], flou: [0, 0], stable: [0, 0] },
    P = [z.la, z.lo];
  K.commerces.forEach(c => {
    if (c[4] >= 0 && TRAJET.dist(P, c) <= MOI.autour) o[etatRue(c[4]).st][0]++;
  });
  ECOLES.forEach(e => {
    if (C[e.i].coords.some(p => TRAJET.dist(P, p) <= MOI.autour)) o[etatRue(e.i).st][1]++;
  });
  return o;
}
const ce = ([c, e]) =>
  [c ? plur(c, 'commerce', 'commerces') : '', e ? plur(e, 'école ou crèche', 'écoles ou crèches') : ''].filter(Boolean).join(' et ');
function rueHtml() {
  const z = TR.a;
  if (!z || z.hors) return '<p class="aide">Tapez votre adresse à Aubervilliers. La carte y va et vous dit ce qui change dans votre rue.</p>';
  if (!B) return '<p>Calcul en cours.</p>';
  const i = z.r.i,
    x = etatRue(i),
    nom = C[i].nom === '(sans nom)' ? 'Votre rue' : C[i].nom.split(' / ')[0],
    on = changed(),
    ferme = RT.par[i].every(e => !(B.ev.tt[e] < 1e8)),
    av = avant();
  piedMaj();
  let t;
  if (ferme)
    t = pied_(i)
      ? `<b>${esc(nom)} est fermée aux voitures à votre hauteur.</b>`
      : `<b>${esc(nom)} n'est plus un passage : un filtre l'interrompt à votre hauteur.</b> Votre adresse reste accessible par un bout de la rue.`;
  else if (!on) t = `<b>${esc(nom)} : environ ${vph(x.a)} voitures par heure à votre hauteur, ${quand()}.</b>`;
  else if (x.st === 'stable')
    t = `<b>${esc(nom)} change peu à votre hauteur</b> : environ ${vph(x.a)} voitures par heure${vph(x.a) === vph(x.b) ? `, comme ${av}` : `, au lieu de ${vph(x.b)} ${av}`}.`;
  else
    t = `<b>${esc(nom)} ${{ calme: 'devient plus calme', charge: 'se charge', flou: ": l'effet est incertain" }[x.st]} à votre hauteur</b>${x.st === 'flou' ? ', les tirages ne vont pas tous dans le même sens' : ''} : environ ${vph(x.a)} voitures par heure, au lieu de ${vph(x.b)} ${av}${x.b >= 10 && x.st !== 'flou' ? ` (${pct(100 * (x.a / x.b - 1))})` : ''}.`;
  if (on) {
    const o = autour(z),
      c = ce(o.calme),
      h = ce(o.charge),
      n = [0, 1].map(k => o.calme[k] + o.charge[k] + o.flou[k] + o.stable[k]);
    t +=
      n[0] + n[1]
        ? ` À moins de ${MOI.autour}\u00a0m, ${c || h ? [c && c + (o.calme[0] + o.calme[1] > 1 ? ' sont dans une rue plus calme' : ' est dans une rue plus calme'), h && h + (o.charge[0] + o.charge[1] > 1 ? ' sont dans une rue plus chargée' : ' est dans une rue plus chargée')].filter(Boolean).join(', et ') : `aucun commerce ni aucune école ne change nettement de situation`}.`
        : ` Aucun commerce ni école repéré à moins de ${MOI.autour} m.`;
  }
  /* la rue entière peut changer autrement que le tronçon de l'adresse */
  const L_ = on ? rues() : null,
    q = L_ && [...L_.plus, ...L_.moins].find(v => v[0] === C[i].nom),
    ens = q && !ferme ? `Sur toute la rue, en moyenne : de ${nf(q[1])} à ${nf(q[2])} voitures par heure (${evoR(q[1], q[2]).replace(' *', '')}).` : '';
  return `<p class="rep">${t}</p>${ens ? `<p class="nota">${ens}</p>` : ''}${z.r.sa ? '' : `<p class="nota">${esc(z.nom)} n'est pas dans le modèle. La réponse porte sur la rue la plus proche, à ${nf(z.r.d)} m.</p>`}<p class="nota">Estimation du modèle, ${x.n > 1 ? `moyenne de ${x.n} tirages` : 'sur un seul tirage'}. Pour une rue précise, c'est un ordre de grandeur${on ? '' : '. Choisissez un aménagement pour voir ce qui change'}.</p>
 <div class="mbt"><button class="btn" data-m2="traj">Tester un trajet d'ici</button><button class="txt" data-m2="fiche">Changer cette rue</button></div>`;
}
/* ----- mon trajet ----- */
let TJ = null;
/* un calcul par situation (avant, après) et par choix (durée, distance) */
function calculer() {
  TJ = null;
  const { a, b } = TR;
  if (!B || !a || !b) return;
  const cote = (z, k) => (z.hors ? PORTES.find(p => p.k === z.porte)?.[k] : TRAJET.pose(RT, z.r)),
    dep = cote(a, 'in'),
    arr = cote(b, 'out');
  if ((a.hors && b.hors) || !dep?.length || !arr?.length) return;
  piedMaj();
  const un = (ev, bans) => {
    const A = a.hors ? [new Map()] : TRAJET.acces(RT, a.r.i, ev.tt, grp_, pied_),
      Z = b.hors ? [new Map()] : TRAJET.acces(RT, b.r.i, ev.tt, grp_, pied_);
    return Object.fromEntries(['s', 'm'].map(crit => [crit, TRAJET.trouver(RT, { tt: ev.tt, bans, dep, arr, crit }, A, Z)]));
  };
  TJ = { ap: un(B.ev, banS()), av: changed() ? un(B.refS0, null) : null };
}
const pareil = (x, y) => x && y && x.brins.map(b => b[0]).join() === y.brins.map(b => b[0]).join();
function trajHtml() {
  const { a, b } = TR;
  if (!a || !b) return '<p class="aide">Indiquez un départ et une arrivée. Le trajet se recalcule à chaque rue que vous changez.</p>';
  if (a.hors && b.hors)
    return '<p class="aide">Le départ ou l\'arrivée doit être à Aubervilliers : le modèle ne détaille que la ville et ses abords.</p>';
  if ((a.hors && !a.porte) || (b.hors && !b.porte)) return `<p class="aide">Choisissez par où ${b.hors ? 'sortir de' : 'entrer dans'} la ville.</p>`;
  if (!TJ) return '<p>Calcul en cours.</p>';
  const P = TJ.ap,
    A = TJ.av,
    av = avant(),
    x = P[TR.crit],
    y = A?.[TR.crit],
    mm = pareil(P.s, P.m);
  if (!x)
    return `<p class="rep"><b>Avec ${A && A.s ? 'ces changements' : 'cette situation'}, ce trajet n'est plus possible en voiture.</b></p>${A?.s ? `<p class="nota">${Maj(av)} : ${mn(A.s.s)}, ${mt(A.s.m)}.</p>` : ''}`;
  let t = '';
  if (y) {
    const n = TRAJET.net(y.s, x.s),
      d = x.m - y.m,
      mL = Math.abs(d) >= 50 ? `${mt(Math.abs(d))} de ${d > 0 ? 'plus' : 'moins'}` : '';
    t = n
      ? `<b>Ce trajet prend environ ${ecS(y.s, x.s)} de ${n > 0 ? 'plus' : 'moins'}</b> : ${mn(x.s)} au lieu de ${mn(y.s)} ${av}.${mL ? ` Il fait ${mL}.` : ''}`
      : `<b>La durée change peu</b> : environ ${mn(x.s)}, ${quand()}.${mL ? ` Le trajet fait ${mL}.` : pareil(x, y) ? ' Les rues suivies sont les mêmes.' : ' Une partie des rues suivies change.'}`;
  } else t = `<b>Environ ${mn(x.s)} en voiture</b>, ${quand()}, pour ${mt(x.m)}.`;
  const dir = busdTraj();
  const op = (k, l) => {
    const p = P[k],
      q = A?.[k];
    return p
      ? `<button class="cho" role="radio" data-crit="${k}" aria-checked="${TR.crit === k || mm}"><i></i><span class="l">${l}</span><span class="v2"><b>${mn(p.s)}</b>, ${mt(p.m)}</span>${A ? `<span class="a2">${esc(Maj(av))}</span><span class="v2 a2">${q ? mn(q.s) + ', ' + mt(q.m) : 'impossible'}</span>` : ''}</button>`
      : '';
  };
  const rs = TRAJET.rues(RT, x.brins).filter(r => r[0] !== '(sans nom)'),
    h = [a, b].find(z => z.hors),
    n = [];
  if (h)
    n.push(`La durée ne compte que la partie simulée, ${b.hors ? "jusqu'à" : 'depuis'} la limite de la ville. Le reste du trajet n'est pas compté.`);
  [a, b].forEach(z => {
    if (!z.hors && !z.r.sa) n.push(`${esc(z.nom)} n'est pas dans le modèle : on part de la rue la plus proche, à ${nf(z.r.d)} m.`);
  });
  return `<p class="rep">${t}${x.pied >= 5 ? ` La rue est fermée aux voitures à une adresse : le trajet s'arrête au bord de la fermeture, et il reste environ ${mt(x.pied)} à pied.` : ''}</p><div role="radiogroup" aria-label="Choix du trajet">${mm ? op('s', 'Le plus rapide et le plus court') : op('s', 'Le plus rapide') + op('m', 'Le plus court')}</div>${n.map(q => `<p class="nota">${q}</p>`).join('')}
 ${dir}<div class="lg">${y && !pareil(x, y) ? `<span><svg width="30" height="10"><path d="M2 5h26" stroke="var(--traj)" stroke-width="6" stroke-linecap="round"/></svg> Avec les changements</span><span><svg width="30" height="10"><path d="M2 5h26" stroke="var(--mute)" stroke-width="4" stroke-dasharray="5 4"/></svg> ${esc(Maj(av))}</span>` : ''}</div>
 <details ${TR.det ? 'open' : ''}><summary>Rues suivies</summary><ol>${rs.map(r => `<li>${esc(r[0])} <span class="tag">${mt(Math.max(10, r[1]))}</span></li>`).join('')}</ol></details><p class="nota">Estimation du modèle, pas un guidage en temps réel. Bouchons compris, sur un seul tirage.</p>`;
}
/* ----- panneau ----- */
const txtDe = z => (!z ? '' : z.t),
  champ_ = (k, l, v) => {
    const z = TR[k];
    return `<div class="ch"><label for="ad_${k}">${l}</label><input id="ad_${k}" data-k="${k}" type="text" role="combobox" aria-expanded="false" aria-autocomplete="list" aria-controls="adl_${k}" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="${v}" value="${esc(TR.q[k] ?? txtDe(z))}">${z ? `<button class="ef" data-ef="${k}" aria-label="Effacer">×</button>` : ''}<div class="adl" id="adl_${k}" role="listbox" hidden></div></div>${z?.hors ? porteHtml(k) : ''}`;
  };
function porteHtml(k) {
  const z = TR[k],
    s = k === 'b' ? 'out' : 'in',
    l = PORTES.filter(p => p[s].length),
    g = [...new Set(l.map(p => p.com))].sort((x, y) => l.filter(p => p.com === y).length - l.filter(p => p.com === x).length),
    v = s === 'out' ? 'Sortie de la ville par' : 'Entrée dans la ville par';
  return `<div class="ch po"><label for="po_${k}">${v}</label><select id="po_${k}" data-porte="${k}"><option value="" ${z.porte ? '' : 'selected'}>Choisir une rue</option>${g
    .map(
      c =>
        `<optgroup label="${esc(c ? (s === 'out' ? 'Vers ' : 'Depuis ') + c : 'Autres')}">${l
          .filter(p => p.com === c)
          .map(p => `<option value="${esc(p.k)}" ${p.k === z.porte ? 'selected' : ''}>${esc(p.nom)}${p.k === z.cons ? ' (conseillée)' : ''}</option>`)
          .join('')}</optgroup>`,
    )
    .join('')}</select></div>`;
}
function moiHtml() {
  if (!TR.ouvert) return;
  const h = $('moi'),
    sc = h.scrollTop;
  TR.det = h.querySelector('details')?.open;
  h.innerHTML =
    `<div class="ot" role="tablist"><button role="tab" data-ong="rue" aria-selected="${TR.ong === 'rue'}">Et dans ma rue ?</button><button role="tab" data-ong="traj" aria-selected="${TR.ong === 'traj'}">Mon trajet</button><button class="x" data-m2="x" aria-label="Fermer">×</button></div>` +
    (TR.ong === 'rue'
      ? champ_('a', 'Votre adresse', '12 rue du Landy')
      : `<div class="ab">${champ_('a', 'Départ', 'Adresse ou ville')}${champ_('b', 'Arrivée', 'Adresse ou ville')}<button class="sw" data-m2="sw" aria-label="Échanger départ et arrivée">Inverser</button></div>`) +
    `<div id="mrep" aria-live="polite"></div><p class="nota pv">Vos adresses restent dans cette page. Rien n'est envoyé ni enregistré.</p>`;
  h.scrollTop = sc;
  repHtml();
}
function repHtml() {
  const r = $('mrep');
  if (!r) return;
  TR.det = r.querySelector('details')?.open ?? TR.det;
  r.innerHTML = TR.ong === 'rue' ? rueHtml() : trajHtml();
  r.classList.toggle('att', busy);
}
/* appelé après chaque calcul du modèle : c'est ce qui fait suivre les rues modifiées */
function moiMaj() {
  AB.forEach(k => {
    const z = TR[k];
    if (z?.hors && z.auto) conseiller(k);
  });
  calculer();
  puce();
  if (TR.ouvert) repHtml();
}
function conseiller(k) {
  const z = TR[k],
    p = conseil(z, TR[k === 'a' ? 'b' : 'a'], k === 'b');
  z.cons = p;
  if (p && !z.porte) z.porte = p;
}
function puce() {
  const x = TJ?.ap[TR.crit];
  $('m_traj').textContent = x ? 'Mon trajet : ' + mn(x.s) : TR.a && TR.b && TJ ? 'Mon trajet : impossible' : 'Mon trajet';
}
/* ----- dessin ----- */
map.createPane('pt').style.cssText += 'z-index:455;pointer-events:none';
const rTr = L.svg({ pane: 'pt', padding: 0.5 }),
  trL = L.layerGroup().addTo(map);
const fil = x => {
  const p = [];
  x.brins.forEach(b => TRAJET.trace(RT, b).forEach(q => p.push(q)));
  return p;
};
function moiDessin() {
  trL.clearLayers();
  if (PR || (!TR.ouvert && !TJ) || S.lens === 'orig') return;
  const li = (p, o) => L.polyline(p, { renderer: rTr, interactive: false, lineCap: 'round', lineJoin: 'round', ...o }).addTo(trL),
    pt = (p, t, c) =>
      L.marker(p, {
        interactive: false,
        keyboard: false,
        zIndexOffset: 900,
        icon: L.divIcon({ className: '', iconSize: [0, 0], html: `<div class="epi ${c || ''}">${t}</div>` }),
      }).addTo(trL);
  if (TR.ouvert && TR.ong === 'rue') {
    if (TR.a && !TR.a.hors) {
      li(C[TR.a.r.i].coords, { color: col('--traj'), weight: 9, opacity: 0.55 });
      pt([TR.a.la, TR.a.lo], '', 'seul');
    }
    return;
  }
  if (TJ) {
    const x = TJ.ap[TR.crit],
      y = TJ.av?.[TR.crit];
    if (y && !pareil(x, y)) {
      const p = fil(y);
      li(p, { color: col('--paper'), weight: 7, opacity: 0.9 });
      li(p, { color: col('--mute'), weight: 4, dashArray: '7 7' });
    }
    if (x) {
      const p = fil(x);
      li(p, { color: col('--paper'), weight: 10, opacity: 0.95 });
      li(p, { color: col('--traj'), weight: 6 });
    }
  }
  const f = TJ && (TJ.ap[TR.crit] || TJ.av?.[TR.crit]),
    bt = f ? fil(f) : null;
  [
    ['a', 'A', 0],
    ['b', 'B', -1],
  ].forEach(([k, t, i]) => {
    const z = TR[k];
    if (!z) return;
    if (!z.hors) pt([z.la, z.lo], t);
    else if (bt) pt(bt.at(i), t);
  });
}
/* cadre la carte sur le résultat, sans le cacher sous le panneau */
function cadrer() {
  if (PR || !TR.ouvert) return;
  const p = [];
  if (TR.ong === 'rue') {
    if (TR.a && !TR.a.hors) p.push([TR.a.la, TR.a.lo], ...C[TR.a.r.i].coords);
  } else if (TJ) {
    for (const x of [TJ.ap[TR.crit], TJ.av?.[TR.crit]]) if (x) p.push(...fil(x));
  }
  if (!p.length) {
    if (!tel()) return;
    p.push(...D.comm);
  }
  const h = $('moi'),
    T = tel();
  map.fitBounds(L.latLngBounds(p), {
    paddingTopLeft: T ? [24, 70] : [h.offsetWidth + 40, 80],
    paddingBottomRight: T ? [24, h.offsetHeight + 16] : [$('card').hidden ? 50 : 390, 40],
    maxZoom: TR.ong === 'rue' ? 16.5 : 17,
    animate: false,
  });
}
/* ----- gestes ----- */
function moiOuvrir(o, ong) {
  if (ong) TR.ong = ong;
  const change = TR.ouvert !== o;
  TR.ouvert = o;
  $('moi').hidden = !o;
  document.body.classList.toggle('moi', o);
  if (o) {
    shut();
    if (tel()) {
      S.sel = null;
      fiche(false);
      pick();
      document.body.classList.remove('grand');
      grand(false);
    }
    TR.q = {};
    moiHtml();
  }
  if (change) map.invalidateSize({ animate: false });
  moiDessin();
}
function choisir(k, z) {
  const o = k === 'a' ? 'b' : 'a';
  if (!z.hors) z.r = TRAJET.accroche(RT, z.la, z.lo, z.nom);
  else z.auto = true;
  TR[k] = z;
  TR.q = {};
  AB.forEach(j => {
    if (TR[j]?.hors && (j === k || TR[j].auto)) {
      TR[j].porte = null;
      conseiller(j);
    }
  });
  calculer();
  puce();
  moiHtml();
  moiDessin();
  cadrer();
  const vide = TR.ong === 'traj' && !TR[o];
  if (z.hors && !z.porte && !vide) $('po_' + k)?.focus();
  else if (vide) $('ad_' + o)?.focus();
  else if (tel()) document.activeElement?.blur();
}
let LH = [],
  LA = -1;
function liste(inp) {
  const k = inp.dataset.k,
    l = $('adl_' + k);
  LH = inp.value.trim().length > 1 ? chercher(inp.value, TR.ong === 'traj') : [];
  LA = -1;
  l.hidden = inp.value.trim().length < 2;
  inp.setAttribute('aria-expanded', !l.hidden);
  inp.removeAttribute('aria-activedescendant');
  l.innerHTML =
    LH.map(
      (h, i) => `<div role="option" id="ado_${i}" data-i="${i}" aria-selected="false">${esc(h.t)}${h.d ? `<small>${esc(h.d)}</small>` : ''}</div>`,
    ).join('') || '<p>Aucune adresse trouvée à Aubervilliers.</p>';
}
function actif(inp, d) {
  if (!LH.length) return;
  LA = (LA + d + LH.length) % LH.length;
  const l = $('adl_' + inp.dataset.k);
  [...l.querySelectorAll('[role=option]')].forEach((o, i) => {
    o.setAttribute('aria-selected', i === LA);
    if (i === LA) o.scrollIntoView({ block: 'nearest' });
  });
  inp.setAttribute('aria-activedescendant', 'ado_' + LA);
}
const fermeListes = () =>
  AB.forEach(k => {
    const l = $('adl_' + k);
    if (l) {
      l.hidden = true;
      $('ad_' + k).setAttribute('aria-expanded', false);
    }
  });
{
  const h = $('moi');
  h.addEventListener('input', e => {
    if (e.target.dataset.k) {
      TR.q[e.target.dataset.k] = e.target.value;
      liste(e.target);
    }
  });
  h.addEventListener('focusin', e => {
    if (e.target.dataset.k) {
      fermeListes();
      e.target.select();
    }
  });
  h.addEventListener('focusout', e => {
    if (e.target.dataset.k && !h.contains(e.relatedTarget))
      setTimeout(() => {
        if (!h.contains(document.activeElement)) fermeListes();
      }, 150);
  });
  /* pointerdown garderait le clavier ouvert et ferait perdre le champ : on choisit au clic, sans quitter le champ */
  h.addEventListener('pointerdown', e => {
    if (e.target.closest('[role=option]')) e.preventDefault();
  });
  h.addEventListener('mousedown', e => {
    if (e.target.closest('[role=option]')) e.preventDefault();
  });
  h.addEventListener('change', e => {
    const k = e.target.dataset.porte;
    if (!k) return;
    TR[k].porte = e.target.value || null;
    TR[k].auto = !TR[k].porte;
    calculer();
    puce();
    repHtml();
    moiDessin();
    cadrer();
  });
  h.addEventListener('keydown', e => {
    const i = e.target;
    e.stopPropagation();
    if (i.dataset.k) {
      const l = $('adl_' + i.dataset.k);
      if (/Arrow(Up|Down)/.test(e.key)) {
        e.preventDefault();
        if (l.hidden) liste(i);
        actif(i, e.key === 'ArrowDown' ? 1 : -1);
        return;
      }
      if (e.key === 'Enter') {
        e.preventDefault();
        if (!l.hidden && LH.length) choisir(i.dataset.k, { ...LH[Math.max(0, LA)] });
        return;
      }
      if (e.key === 'Escape' && !l.hidden) {
        fermeListes();
        return;
      }
    }
    if (e.key === 'Escape') {
      moiOuvrir(false);
      $('m_' + (TR.ong === 'rue' ? 'rue' : 'traj')).focus({ preventScroll: true });
    }
  });
  h.addEventListener('click', e => {
    const o = e.target.closest('[role=option]');
    if (o) {
      choisir(o.closest('.ch').querySelector('input').dataset.k, { ...LH[+o.dataset.i] });
      return;
    }
    const b = e.target.closest('button');
    if (!b) return;
    const d = b.dataset;
    if (d.ong) {
      TR.ong = d.ong;
      TR.q = {};
      moiHtml();
      moiDessin();
      cadrer();
    }
    if (d.ef) {
      TR[d.ef] = null;
      TR.q = {};
      TJ = null;
      calculer();
      puce();
      moiHtml();
      moiDessin();
      $('ad_' + d.ef).focus();
    }
    if (d.crit) {
      TR.crit = d.crit;
      puce();
      repHtml();
      moiDessin();
      $('mrep').querySelector(`[data-crit=${d.crit}]`)?.focus({ preventScroll: true });
    }
    if (d.m2 === 'x') {
      moiOuvrir(false);
    }
    if (d.m2 === 'sw') {
      [TR.a, TR.b] = [TR.b, TR.a];
      TR.q = {};
      AB.forEach(k => {
        if (TR[k]?.hors) {
          TR[k].porte = null;
          TR[k].auto = true;
          conseiller(k);
        }
      });
      calculer();
      puce();
      moiHtml();
      moiDessin();
      cadrer();
    }
    if (d.m2 === 'traj') {
      TR.ong = 'traj';
      moiHtml();
      moiDessin();
      cadrer();
      if (!TR.b) $('ad_b').focus();
    }
    if (d.m2 === 'fiche') {
      const i = TR.a.r.i;
      if (tel()) moiOuvrir(false);
      open_(i, false);
    }
  });
}
for (const [i, o] of [
  ['m_rue', 'rue'],
  ['m_traj', 'traj'],
  ['n_rue', 'rue'],
  ['n_traj', 'traj'],
])
  $(i).onclick = () => {
    moiOuvrir(true, o);
    cadrer();
    const v = o === 'rue' ? (!TR.a || TR.a.hors ? 'a' : null) : !TR.a ? 'a' : !TR.b ? 'b' : null;
    if (v) $('ad_' + v).focus();
  };
/* ---------- symbole des commerces (v75) : une petite boutique carrée avec son store, pour ne pas la confondre avec les voitures (points ronds) ---------- */
const Boutique = L.CircleMarker.extend({
  _updatePath() {
    const r = this._renderer,
      p = this._point;
    if (!r._drawing || this._empty()) return;
    const g = r._ctx,
      s = this._radius,
      o = this.options;
    g.save();
    g.globalAlpha = o.opacity;
    g.fillStyle = col('--paper');
    g.fillRect(p.x - s - 1.2, p.y - s - 1.2, 2 * s + 2.4, 2 * s + 2.4);
    g.fillStyle = o.fillColor;
    g.fillRect(p.x - s, p.y - s, 2 * s, 2 * s);
    if (s >= 5) {
      g.fillStyle = col('--paper');
      g.fillRect(p.x - s * 0.62, p.y - s * 0.05, s * 0.5, s * 1.05);
      g.fillRect(p.x + s * 0.08, p.y - s * 0.05, s * 0.56, s * 0.5);
      for (let i = -1; i < 2; i++) {
        g.beginPath();
        g.arc(p.x + i * s * 0.62, p.y - s * 0.38, s * 0.2, 0, Math.PI);
        g.fill();
      }
    }
    g.restore();
  },
});
const boutR = () => {
    const z = map.getZoom();
    return z < 14.5 ? 3 : z < 15.5 ? 4 : z < 16.5 ? 6 : 8;
  },
  boutique = (c, f, o = 1) =>
    new Boutique([c[0], c[1]], { renderer: rData, interactive: false, radius: boutR(), stroke: false, fill: true, fillColor: col(f), opacity: o });
const boutSvg = c =>
  `<svg width="34" height="18" viewBox="0 0 34 18" aria-hidden="true"><rect x="9" y="1" width="16" height="16" fill="var(${c})"/><path d="M12 9h4v8h-4zM18 9h5v4h-5z" fill="var(--paper)"/><g fill="var(--paper)"><path d="M10.4 5.4a1.7 1.7 0 0 0 3.4 0zM15.3 5.4a1.7 1.7 0 0 0 3.4 0zM20.2 5.4a1.7 1.7 0 0 0 3.4 0z"/></g></svg>`;
