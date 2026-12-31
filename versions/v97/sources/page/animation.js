/* ---------- voitures animées (v74) ----------
   Rien n'est inventé : pour chaque sens de chaque rue, le modèle donne le débit (voitures par heure) et le temps de passage.
   Nombre de voitures présentes = débit x temps de passage. Un point = une voiture. Une rue bouchée a donc plus de points, et plus lents.
   Aux carrefours, les points tournent dans des proportions qui redonnent exactement les débits du modèle (sauf demi-tours et virages interdits).
   Contrôle : sources/tests/animation.js. */
const ANIM = {
  acc: 10 /* le mouvement est montré 10 fois plus vite, le nombre de voitures ne change pas */,
  net: [5, 0.1],
}; /* un changement n'est coloré que s'il dépasse 5 voitures par heure et 10 % */
const AE = (() => {
  const inv = {},
    out = [];
  E0.forEach((e, i) => {
    (inv[e[0] + '_' + e[1]] ??= []).push(i);
  });
  E0.forEach((e, i) => {
    if (!(D.sim.nodes[e[0]][2] || D.sim.nodes[e[1]][2]) || e[11] & 2) return;
    const rv = inv[e[1] + '_' + e[0]] || [];
    let k = e[13];
    if (k < 0) {
      const r = rv.find(j => E0[j][13] >= 0);
      k = r == null ? -1 : E0[r][13];
    }
    const a = D.sim.nodes[e[0]],
      b = D.sim.nodes[e[1]];
    let c = k >= 0 ? C[k].coords : [a, b];
    const d = p => Math.abs(p[0] - a[0]) + Math.abs(p[1] - a[1]);
    if (d(c[0]) > d(c.at(-1))) c = c.slice().reverse();
    const p = c.map(q => L.CRS.EPSG3857.latLngToPoint(L.latLng(q[0], q[1]), 0)),
      X = new Float64Array(p.map(q => q.x)),
      Y = new Float64Array(p.map(q => q.y)),
      R = new Float64Array(p.length);
    for (let j = 1; j < p.length; j++) R[j] = R[j - 1] + Math.hypot(X[j] - X[j - 1], Y[j] - Y[j - 1]);
    const t = R[p.length - 1] || 1;
    for (let j = 1; j < p.length; j++) R[j] /= t;
    out[i] = { X, Y, R, rv, k };
  });
  return out;
})();
const poisson = m => {
  if (m <= 0) return 0;
  if (m > 40) return Math.max(0, Math.round(m + Math.sqrt(m) * Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random())));
  const l = Math.exp(-m);
  let k = 0,
    p = 1;
  do {
    k++;
    p *= Math.random();
  } while (p > l);
  return k - 1;
};
/* débits, temps et choix aux carrefours, pour un résultat du modèle */
function champ(ev, interdits) {
  const M = E0.length,
    f = new Float64Array(M),
    tt = new Float64Array(M),
    n = new Float64Array(M),
    ent = {},
    sor = {},
    bans = new Set((D.sim.forbidden_turns || []).concat(interdits || []).map(x => x[0] + '_' + x[1]));
  AE.forEach((g, e) => {
    const q = ev.usageEdges[e] * ev.scaleMult,
      t = ev.tt[e];
    if (!(q > 0.05) || !(t > 0) || t > 9e3) return;
    f[e] = q / 3600;
    tt[e] = t;
    n[e] = f[e] * t;
    (ent[E0[e][1]] ??= []).push(e);
    (sor[E0[e][0]] ??= []).push(e);
  });
  const suite = [],
    nait = new Float64Array(M);
  for (const v of new Set([...Object.keys(ent), ...Object.keys(sor)])) {
    const I = ent[v] || [],
      O = sor[v] || [],
      A = I.reduce((s, e) => s + f[e], 0),
      Bq = O.reduce((s, e) => s + f[e], 0),
      dem = (i, j) => E0[i][0] === E0[j][1];
    /* départs et arrivées au carrefour : le minimum compatible avec les débits sans demi-tour */
    let s = Math.max(0, Bq - A),
      t = Math.max(0, A - Bq),
      x = 0;
    I.forEach(i => {
      x = Math.max(x, f[i] - O.reduce((z, j) => z + (dem(i, j) ? 0 : f[j]), 0) - t);
    });
    O.forEach(j => {
      x = Math.max(x, f[j] - I.reduce((z, i) => z + (dem(i, j) ? 0 : f[i]), 0) - s);
    });
    s += x;
    t += x;
    const W = I.map(i => [
        ...O.map(j => (dem(i, j) || (bans.has(i + '_' + j) && O.some(q => q !== j && !dem(i, q) && !bans.has(i + '_' + q))) ? 0 : f[j])),
        t,
      ]),
      S_ = [...O.map(j => f[j]), 0].map(z => (s ? z : 0));
    for (let k = 0; k < 60; k++) {
      [...O.map(j => f[j]), t].forEach((m, c) => {
        const z = W.reduce((a, w) => a + w[c], S_[c]);
        if (z > 0) {
          const r = m / z;
          W.forEach(w => (w[c] *= r));
          S_[c] *= r;
        }
      });
      W.forEach((w, a) => {
        const z = w.reduce((p, q) => p + q, 0);
        if (z > 0) {
          const r = f[I[a]] / z;
          for (let c = 0; c < w.length; c++) w[c] *= r;
        }
      });
      const z = S_.reduce((p, q) => p + q, 0);
      if (z > 0) for (let c = 0; c < S_.length; c++) S_[c] *= s / z;
    }
    I.forEach((e, a) => {
      const z = W[a].reduce((p, q) => p + q, 0) || 1;
      let c = 0;
      suite[e] = O.map((j, b) => [j, (c += W[a][b] / z)]);
    });
    O.forEach((j, b) => (nait[j] += S_[b]));
  }
  const src = [];
  let tot = 0;
  nait.forEach((r, e) => {
    if (r > 1e-9) src.push([e, (tot += r)]);
  });
  return { f, tt, n, suite, src, tot, N: n.reduce((a, b) => a + b, 0) };
}
/* Une flotte de voitures : e = brin, p = avancement, m = 0 normale, 1 s'efface, 3 apparaît, u = tirage fixe pour la couleur.
   v86 : la couleur ne dépend plus du moment du changement, elle montre en permanence l'écart avec la situation de départ (R).
   En plus : dans une rue qui passe de 100 à 150 voitures par heure, un tiers des points est rose. En moins (Z) : les voitures qui n'y passent plus tournent en boucle dans leur rue, à leur vitesse de départ. */
function flotte() {
  let F = null,
    V = [],
    pas = null,
    R = null,
    plus = null /* part des points à colorer, par brin */,
    moins = null /* voitures présentes au départ et qui ne passent plus, par brin */,
    Z = [];
  const mettre = (e, p, m, t = 0) => V.push({ e, p, m, t, u: Math.random() }),
    tire = () => {
      const r = Math.random() * F.tot;
      let a = 0,
        b = F.src.length - 1;
      while (a < b) {
        const c = (a + b) >> 1;
        F.src[c][1] < r ? (a = c + 1) : (b = c);
      }
      return F.src[a][0];
    };
  /* on garde les points déjà là quand l'écart ne change pas : un nouveau calcul identique ne fait rien sauter */
  const ecarts = ref => {
    const avant = moins;
    R = ref;
    if (!R) {
      plus = moins = null;
      Z = [];
      return;
    }
    plus = new Float64Array(E0.length);
    moins = new Float64Array(E0.length);
    F.f.forEach((g, e) => {
      const h = R.f[e],
        d = (g - h) * 3600;
      if (Math.abs(d) < ANIM.net[0] || Math.abs(d) < ANIM.net[1] * 3600 * Math.max(g, h)) return;
      if (d > 0) plus[e] = 1 - h / g;
      else moins[e] = R.n[e] * (1 - g / h);
    });
    Z = avant ? Z.filter(z => Math.random() < moins[z.e] / avant[z.e]) : [];
    moins.forEach((n, e) => {
      for (let k = poisson(n - (avant ? avant[e] : 0)); k--;) Z.push({ e, p: Math.random() });
    });
  };
  return {
    get V() {
      return V;
    },
    get F() {
      return F;
    },
    get Z() {
      return Z;
    },
    get R() {
      return R;
    },
    enPlus: v => !!plus && v.m !== 1 && v.u < plus[v.e],
    vider() {
      F = R = plus = moins = null;
      V = [];
      Z = [];
    },
    poser(G, doux, ref) {
      const H = F;
      F = G;
      ecarts(ref || null);
      if (!H || !doux) {
        V = [];
        G.n.forEach((n, e) => {
          for (let k = poisson(n); k--;) mettre(e, Math.random(), 0);
        });
        return;
      }
      V.forEach(v => {
        if (v.m !== 1 && Math.random() > G.n[v.e] / (H.n[v.e] || 1e-9)) {
          v.m = 1;
          v.t = -Math.random() * 0.7;
          v.v = H.tt[v.e];
        }
      });
      G.n.forEach((n, e) => {
        for (let k = poisson(n - H.n[e]); k--;) mettre(e, Math.random(), 3, -Math.random() * 0.9);
      });
    },
    avancer(dt) {
      if (!F) return;
      const a = dt * ANIM.acc;
      for (const z of Z) z.p = (z.p + a / R.tt[z.e]) % 1;
      for (let i = V.length - 1; i >= 0; i--) {
        const v = V[i];
        let mort = false;
        if (v.m) {
          v.t += dt;
          if (v.m === 1) mort = v.t > 1;
          else if (v.t > 0.3) v.m = 0;
        }
        let reste = a;
        for (let g = 0; !mort && g < 20; g++) {
          const t = v.m === 1 ? v.v || F.tt[v.e] : F.tt[v.e];
          if (!(t > 0)) {
            mort = true;
            break;
          }
          const d = (1 - v.p) * t;
          if (reste < d) {
            v.p += reste / t;
            break;
          }
          if (v.m === 1) {
            v.p = 1;
            break;
          }
          reste -= d;
          const s = F.suite[v.e] || [],
            r = Math.random(),
            x = s.find(z => r < z[1]);
          pas && pas(v.e);
          if (!x) {
            mort = true;
            break;
          }
          v.e = x[0];
          v.p = 0;
        }
        if (mort) {
          V[i] = V[V.length - 1];
          V.pop();
        }
      }
      for (let k = poisson(F.tot * a); k--;) {
        const e = tire(),
          t = F.tt[e];
        mettre(e, Math.min(1, (Math.random() * a) / t), 3);
      }
    },
    compter(g) {
      pas = g;
    },
  };
}
const FL = flotte(),
  FR = flotte();
/* dessin : une seule toile, entre les rues et les panneaux */
map.createPane('pa').style.cssText += 'z-index:450;pointer-events:none';
const AC = map.getPane('pa').appendChild(document.createElement('canvas')),
  AG = AC.getContext('2d');
AC.style.position = 'absolute';
AC.setAttribute('aria-hidden', 'true');
let AZ = false,
  AT = 0,
  ACOL = null;
/* pas d'écoute de « zoomanim » : Leaflet peut l'envoyer après « zoomend », et les voitures restaient cachées (corrigé en v77) */
map.on('zoomstart', () => {
  AZ = true;
  AC.style.visibility = 'hidden';
});
map.on('zoomend', () => {
  AZ = false;
  AC.style.visibility = '';
});
const animOn = () => on('anim') && !!B;
/* interdits = virages interdits du plan affiché ; doux = passage en douceur, sinon on repart de zéro ; heure = passage d'une heure à l'autre */
/* Le rideau et la journée ont leur propre comparaison : les points y restent d'une seule couleur. */
const animCompare = () => changed() && !S.rid && !JO;
const CHREF = new WeakMap(),
  champRef = () => CHREF.get(B.refS0) || (CHREF.set(B.refS0, champ(B.refS0)), CHREF.get(B.refS0));
function animPoser(doux, heure) {
  if (!animOn()) {
    FL.vider();
    FR.vider();
    return;
  }
  FL.poser(champ(B.ev, S.sc === 1 ? VA().interdits : null), doux, animCompare() ? champRef() : null);
  if (S.rid) FR.poser(champRef(), !!heure);
  else FR.vider();
}
/* v77 : finesse du dessin, en points par pixel. Un dessin normal tombe toutes les 33 ms. Si l'appareil ne suit pas, on dessine un peu moins fin : 2, puis 1,5, puis 1. */
const FINES = [
  [2, 36],
  [1.5, 45],
  [1, Infinity],
]; /* finesse, écart moyen en ms au-delà duquel on passe à la suivante */
let AF = 0,
  AL = 0;
function animRythme(ecart) {
  AL = AL * 0.95 + ecart * 0.05;
  if (AL > FINES[AF][1]) {
    AF++;
    AL = 0;
  }
}
function animDessin() {
  const s = map.getSize(),
    r = Math.min(FINES[AF][0], devicePixelRatio || 1),
    w = Math.round(s.x * r),
    h = Math.round(s.y * r);
  if (AC.width !== w || AC.height !== h) {
    AC.width = w;
    AC.height = h;
    AC.style.width = s.x + 'px';
    AC.style.height = s.y + 'px';
  }
  L.DomUtil.setPosition(AC, map.containerPointToLayerPoint([0, 0]));
  AG.setTransform(r, 0, 0, r, 0, 0);
  AG.clearRect(0, 0, s.x, s.y);
  if (!animOn()) return;
  if (!ACOL) ACOL = [col('--ink'), col('--less'), col('--more'), col('--paper', 0.9)];
  const z = map.getZoom(),
    k = 2 ** z,
    o = map.containerPointToLayerPoint([0, 0]).add(map.getPixelOrigin()),
    R = Math.max(1.5, Math.min(5, 1.7 + (z - 13.5) * 0.85)),
    dc = Math.max(1.2, R * 0.95);
  const jeu = (fl, x0, x1) => {
    if (x1 <= x0 || !fl.F) return;
    AG.save();
    AG.beginPath();
    AG.rect(x0, 0, x1 - x0, s.y);
    AG.clip();
    const P = [[], [], []];
    /* c = couleur (0 normale, 1 en moins, 2 en plus), f = débits qui disent si la rue est à double sens */
    const place = (v, c, q, f) => {
      const g = AE[v.e],
        A = g.R;
      let j = 1;
      while (j < A.length - 1 && A[j] < v.p) j++;
      const u = (v.p - A[j - 1]) / (A[j] - A[j - 1] || 1),
        dx = g.X[j] - g.X[j - 1],
        dy = g.Y[j] - g.Y[j - 1];
      let x = (g.X[j - 1] + u * dx) * k - o.x,
        y = (g.Y[j - 1] + u * dy) * k - o.y;
      if (x < x0 - 9 || x > x1 + 9 || y < -9 || y > s.y + 9) return;
      if (g.rv.some(q => f[q] > 0)) {
        const l = Math.hypot(dx, dy) || 1;
        x -= (dy / l) * dc;
        y += (dx / l) * dc;
      } /* on roule à droite */
      P[c].push(x, y, R * Math.max(0.05, q) * (c ? 1.25 : 1));
    };
    for (const v of fl.V) if (v.m !== 3 || v.t >= 0) place(v, fl.enPlus(v) ? 2 : 0, v.m === 1 ? 1 - Math.max(0, v.t) : v.m === 3 ? Math.min(1, v.t / 0.3) : 1, fl.F.f);
    for (const z of fl.Z) place(z, 1, 1, fl.R.f);
    /* un seul tracé par couleur. Une petite image par voiture a été essayée en v77 : pas plus rapide. */
    const peint = (p, c, b) => {
      AG.fillStyle = c;
      AG.beginPath();
      for (let i = 0; i < p.length; i += 3) {
        const q = p[i + 2] + b;
        AG.moveTo(p[i] + q, p[i + 1]);
        AG.arc(p[i], p[i + 1], q, 0, 7);
      }
      AG.fill();
    };
    P.forEach((p, i) => {
      peint(p, ACOL[3], 1);
      peint(p, ACOL[i], 0);
    });
    AG.restore();
  };
  const c = S.rid ? ridX() : 0;
  if (S.rid) jeu(FR, 0, c);
  jeu(FL, c, s.x);
}
function animBoucle(t) {
  requestAnimationFrame(animBoucle);
  if (t - AT < 22) return;
  const ecart = t - AT,
    dt = Math.min(0.1, ecart / 1000);
  AT = t;
  if (!animOn() || AZ || $('dlg').open) return;
  if (ecart < 500 && !busy) animRythme(ecart); /* pas pendant un calcul, ni au retour d'une autre application */
  FL.avancer(dt);
  if (S.rid) FR.avancer(dt);
  animDessin();
}
requestAnimationFrame(animBoucle);
const point = c => `<svg width="34" height="12"><circle cx="17" cy="6" r="4.5" fill="var(${c})"/></svg>`;
const animLeg = () =>
  `<h2>Voitures animées</h2><div class="k">${point('--ink')} 1 point = 1 voiture du modèle</div>${animCompare() ? `<div class="k">${point('--more')} Voiture en plus</div><div class="k">${point('--less')} Voiture en moins, n'y passe plus</div><p style="display:block">Par rapport à « ${RF()} », rue par rue.</p>` : ''}<p>${FL.F ? `Environ ${nf(Math.round(FL.F.N / 50) * 50)} voitures en même temps dans la ville, hors A86${animCompare() ? ', sans compter celles en moins' : ''}. ` : ''}Débits et temps de passage du modèle, sur un tirage.</p>`;
/* Appelé à chaque dessin de la carte. Certaines couleurs masquent les voitures (NON, dans calques.js) : on efface alors la toile, sinon les derniers points y restent figés.
   Au retour, la flotte est refaite si le plan ou l'heure a changé entre-temps. Contrôle : sources/tests/animation_couleurs.js. */
let AVUE = false;
function animSuivre() {
  if (!B) return;
  const o = animOn();
  if (o === AVUE) return;
  AVUE = o;
  if (o && !FL.F) animPoser(false);
  animDessin();
}
function animNote() {
  animSuivre();
  const h = !animOn();
  $('anote').hidden = h;
  if (!h) $('anote').textContent = `Illustration, pas du temps réel. Accéléré ${ANIM.acc} fois.`;
}
