/* ---------- bus animés (v97) ----------
   Chaque bus roule sur le tracé publié de sa ligne. Lignes, tracés, arrêts, couleurs et heures viennent de sources/bus/bus_animes.json, écrit par sources/bus/horaires_bus.py : rien n'est écrit à la main ici.
   Deux sortes de bus, jamais confondues à l'écran :
   - en direct : heures de départ annoncées en ce moment à chaque arrêt, lues par le relais (relais/). Pas une position GPS : entre deux arrêts, la place est estimée.
   - d'après les horaires : la course prévue ce jour-là. Pour les lignes sans relevé, la nuit, ou sans connexion.
   Contrôle : sources/tests/bus.js. */
const BU = D.busAnimes,
  BR = {
    vite: 60 /* « Rejouer » : une heure en une minute */,
    age: 25 /* minutes : au-delà, un relevé n'est plus montré comme du direct */,
    suite: 700 /* mètres : au-delà, un bus du nouveau relevé est un autre bus */,
    repli: 240 /* minutes après minuit où la journée de la veille compte encore */,
  };
let BM = { rejoue: false, s: 0, pause: false, ligne: null, suivi: null, v: [], cle: '', t0: 0, txt: 0 };
const busOn = () => S.lens === 'bus';

/* --- lignes et tracés --- */
const BXY = (() => {
  const O = L.CRS.EPSG3857.latLngToPoint(L.latLng(48.91, 2.385), 0);
  const T = BU.traces.map(d => {
    const n = d.length / 2,
      X = new Float64Array(n),
      Y = new Float64Array(n),
      R = new Float64Array(n);
    let a = 0,
      b = 0,
      pa = 0,
      pb = 0;
    for (let i = 0; i < n; i++) {
      a += d[2 * i];
      b += d[2 * i + 1];
      const p = L.CRS.EPSG3857.latLngToPoint(L.latLng(a / 1e5, b / 1e5), 0);
      X[i] = p.x - O.x; /* repère local : sinon la toile perd en précision quand on zoome */
      Y[i] = p.y - O.y;
      if (i) R[i] = R[i - 1] + Math.hypot(((a - pa) / 1e5) * 111195, ((b - pb) / 1e5) * 73100); /* mêmes mètres que horaires_bus.py */
      pa = a;
      pb = b;
    }
    return { X, Y, R };
  });
  return { O, T };
})();
const BL = Object.keys(BU.lignes).sort((a, b) => /^N/.test(a) - /^N/.test(b) || parseInt(a.replace('N', '')) - parseInt(b.replace('N', ''))),
  BJ = BU.jeux.map(h => parseInt(h, 16));
BU.trajets.forEach((p, i) => {
  p.i = i;
  p.pr = p.p.map(c => {
    /* les horaires sont à la minute : on lisse à 30 s près pour qu'un bus ne saute pas d'un arrêt à l'autre */
    const t = [0];
    for (const x of c) t.push(t.at(-1) + parseInt(x, 36) * 60);
    const o = t.slice(),
      n = t.length - 1;
    for (let k = 0; k < 40; k++)
      for (let j = 1; j < n; j++) {
        const u = (p.d[j] - p.d[j - 1]) / (p.d[j + 1] - p.d[j - 1] || 1);
        o[j] = Math.max(t[j] - 30, Math.min(t[j] + 30, o[j - 1] + u * (o[j + 1] - o[j - 1])));
      }
    return o;
  });
  p.nb = p.h.length;
});
const BP = Object.fromEntries(BL.map(l => [l, BU.trajets.filter(p => p.l === l).sort((a, b) => b.nb - a.nb)]));
/* décalage de quelques pixels, pour voir les lignes qui partagent une rue */
const BDX = Object.fromEntries(BL.map((l, i) => [l, ((i % 5) - 2) * 2.4]));
/* pour les points qui défilent : le trajet le plus fréquent de chaque sens */
const BFL = Object.fromEntries(
  BL.map(l => {
    const a = BP[l][0],
      sens = p => {
        const T = BXY.T[p.s],
          n = T.X.length - 1;
        return [T.X[n] - T.X[0], T.Y[n] - T.Y[0]];
      },
      [x, y] = sens(a),
      b = BP[l].find(p => {
        const [u, v] = sens(p);
        return u * x + v * y < 0;
      });
    return [l, b ? [a.s, b.s] : [a.s]];
  }),
);
const bPath = l => {
  const p = new Path2D();
  new Set(l).forEach(s => {
    const T = BXY.T[s];
    T.X.forEach((x, i) => (i ? p.lineTo(x, T.Y[i]) : p.moveTo(x, T.Y[i])));
  });
  return p;
};
const BT_ = Object.fromEntries(BL.map(l => [l, { tout: bPath(BP[l].map(p => p.s)), flux: BFL[l].map(s => bPath([s])) }]));

/* --- heure et jour de Paris, quel que soit le réglage de l'appareil --- */
const bFmt = new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Paris', hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' });
const bParis = t => {
  const o = Object.fromEntries(bFmt.formatToParts(t).map(p => [p.type, +p.value]));
  return { j: Math.round((Date.UTC(o.year, o.month - 1, o.day) - Date.parse(BU.du)) / 864e5), s: o.hour * 3600 + o.minute * 60 + o.second + (((t % 1000) + 1000) % 1000) / 1000 };
};
/* date non couverte par les horaires publiés : même jour de la semaine de référence */
const bJour = j => (j >= BU.valable[0] && j <= BU.valable[1] ? j : BU.semaine + ((((j - BU.semaine) % 7) + 7) % 7));
const bType = j => bJour(j) !== j;
const bHeure = s => `${Math.floor(s / 3600) % 24} h ${String(Math.floor(s / 60) % 60).padStart(2, '0')}`;

/* --- bus présents --- */
/* place le long du tracé ; o = secondes à chaque arrêt, x = secondes écoulées */
const bPlace = (p, o, x) => {
  let k = 1;
  while (k < o.length - 1 && o[k] <= x) k++;
  const a = o[k - 1],
    b = o[k];
  return { m: p.d[k - 1] + (p.d[k] - p.d[k - 1]) * (b > a ? Math.max(0, Math.min(1, (x - a) / (b - a))) : 1), k, reste: b - x };
};
function bPrevus(j, s, sauf) {
  const v = [];
  for (const [dj, ds] of [[0, 0], [-1, 86400]]) {
    if (dj && s > BR.repli * 60) continue;
    const q = bJour(j + dj),
      x = s + ds;
    for (const p of BU.trajets) {
      if (sauf?.has(p.l)) continue;
      for (const [h, r, g] of p.h) {
        const e = x - h * 60;
        if (e < 0) break;
        const o = p.pr[r],
          f = o.at(-1);
        /* un entier JavaScript ne garde que 32 bits dans un « et » : on passe par une division */
        if (e > f || Math.floor(BJ[g] / 2 ** q) % 2 === 0) continue;
        v.push({ id: `${p.i}/${q}/${h}/${r}`, p, ...bPlace(p, o, e), a: Math.min(1, e / 15, (f - e) / 15), vif: false, dest: p.v });
      }
    }
  }
  return v;
}
/* Départs annoncés -> bus. Le numéro de course de la RATP ne suit pas un vrai bus : chaque départ est associé au premier départ plausible de l'arrêt suivant, comme dans relais/temps.js. */
function bChaines(l, d, t) {
  const N = new Map(
    d.split(' ').filter(Boolean).map(x => {
      const [a, b] = x.split(':');
      return [a, b.split(',').map(s => ({ t: t + s * 1000, pris: false }))];
    }),
  );
  const o = [];
  for (const p of BP[l]) {
    const type = p.pr[0],
      n = p.a.length,
      fin = p.a.findLastIndex(a => N.has(a)); /* au terminus, aucun départ n'est annoncé : le dernier arrêt connu est souvent l'avant-dernier */
    for (let i = 0; i < n; i++)
      for (const x of N.get(p.a[i]) || []) {
        if (x.pris) continue;
        const c = [[i, x]];
        for (let k = i + 1, y = x, der = i; k < n; k++) {
          const m = p.d[k] - p.d[der],
            z = (N.get(p.a[k]) || []).find(z => !z.pris && z.t >= y.t + (m / 50) * 3600 && z.t <= y.t + (m / 4) * 3600 + 60000);
          if (z) {
            c.push([k, z]);
            y = z;
            der = k;
          } else if (k - der > 1) break; /* un seul arrêt sans annonce est accepté */
        }
        if (c.length < 2 && i !== fin) continue;
        c.forEach(q => (q[1].pris = true));
        const I = c.map(q => q[0]),
          T = c.map(q => q[1].t);
        if (i > 0) {
          /* Le bus a déjà quitté l'arrêt d'avant : il n'y est plus annoncé. Durée du tronçon : celle des horaires.
             S'il devrait encore y être annoncé, il vient d'en partir et il est ralenti ; au-delà d'une durée plausible, l'annonce manque et on n'invente rien. */
          const h = T[0] - 1000 * Math.max(20, type[i] - type[i - 1]),
            m = p.d[i] - p.d[i - 1];
          if (h <= t || T[0] - t <= (m / 4) * 3600 + 60000) {
            I.unshift(i - 1);
            T.unshift(Math.min(h, t - 1000));
          }
        }
        const bout = I.at(-1) === n - 2 && fin === n - 2; /* du dernier départ annoncé au terminus : durée des horaires */
        if (bout) {
          I.push(n - 1);
          T.push(T.at(-1) + 1000 * Math.max(20, type[n - 1] - type[n - 2]));
        }
        if (I.length < 2) continue;
        /* destination : celle de tous les trajets qui passent par ces arrêts ; s'il y en a trop, on ne tranche pas */
        const V = new Set(BP[l].filter(q => c.every(([k]) => q.a.includes(p.a[k])) && (I.length < 2 || q.a.indexOf(p.a[I[0]]) < q.a.indexOf(p.a[I[1]]))).map(q => q.v)),
          dest = V.size && V.size < 3 ? [...V].join(' ou ') : '';
        o.push({ id: `${p.i}/${o.length}`, p: { ...p, a: I.map(k => p.a[k]), d: I.map(k => p.d[k]) }, o: T, dest, bout });
      }
  }
  return o;
}
/* place d'un bus reportée sur une autre variante du trajet ; rien si elle ne passe pas là dans le même sens */
function bProjette(v, s, m) {
  const T = BXY.T[s],
    [x, y, g] = bPoint(v.p.s, v.m),
    a = Math.cos(g),
    b = Math.sin(g),
    K = (40075016 / 256) * Math.cos((48.91 * Math.PI) / 180); /* mètres par unité de la carte, à cette latitude */
  let r = null;
  for (let i = 1; i < T.X.length; i++) {
    const c = T.X[i] - T.X[i - 1],
      d = T.Y[i] - T.Y[i - 1],
      u = Math.max(0, Math.min(1, ((x - T.X[i - 1]) * c + (y - T.Y[i - 1]) * d) / (c * c + d * d || 1)));
    if (c * a + d * b <= 0 || Math.hypot(T.X[i - 1] + c * u - x, T.Y[i - 1] + d * u - y) * K > 40) continue;
    const q = T.R[i - 1] + (T.R[i] - T.R[i - 1]) * u;
    if (r == null || Math.abs(q - m) < Math.abs(r - m)) r = q;
  }
  return r;
}
let BN = 0;
let BV = { cle: '', lignes: new Map() };
function bDirect() {
  const c = DV ? DV.maintenant : 0;
  if (BV.cle === c) return BV.lignes;
  const avant = BM.v.filter(v => v.vif);
  BV = { cle: c, lignes: new Map() };
  for (const l of BL) {
    const r = DV?.lignes[l];
    if (!r?.d) continue;
    const ch = bChaines(l, r.d, r.t - dvDec); /* heure de cet appareil */
    BV.lignes.set(l, { t: r.t, ch });
    for (const x of ch) x.id = ++BN;
    /* nouveau relevé : le bus déjà affiché garde son numéro et glisse vers sa nouvelle place au lieu de sauter */
    const n = Date.now(),
      C = [];
    for (const x of ch) {
      if (n < x.o[0] || n > x.o.at(-1)) continue;
      const m = bPlace(x.p, x.o, n).m;
      for (const v of avant) {
        if (v.p.l !== l) continue;
        const w = v.p.s === x.p.s ? v.m : bProjette(v, x.p.s, m);
        if (w != null && Math.abs(w - m) < BR.suite) C.push([Math.abs(w - m), x, v, w - m]);
      }
    }
    C.sort((a, b) => a[0] - b[0]);
    const pris = new Set();
    for (const [, x, v, saut] of C) {
      if (pris.has(x) || pris.has(v)) continue;
      pris.add(x).add(v);
      x.id = v.ch.id;
      x.saut = saut;
      x.quand = n;
    }
    /* parti du dernier arrêt annoncé, il n'est plus dans les relevés : il finit sa route jusqu'au terminus */
    for (const v of avant) if (v.p.l === l && !pris.has(v) && v.ch.bout && v.k === v.p.a.length - 1) ch.push(v.ch);
  }
  return BV.lignes;
}
const bVives = () => new Set([...bDirect()].filter(([, x]) => dvAge(x.t) < BR.age).map(([l]) => l));
function bListe() {
  if (BM.rejoue) return bPrevus(BM.j, BM.s);
  const n = Date.now(),
    { j, s } = bParis(n + dvDec),
    vif = bVives(),
    v = bPrevus(j, s, vif);
  for (const l of vif)
    for (const x of bDirect().get(l).ch) {
      if (n < x.o[0] || n > x.o.at(-1)) continue;
      const q = bPlace(x.p, x.o, n);
      if (x.saut) q.m += x.saut * Math.max(0, 1 - (n - x.quand) / 2500);
      v.push({ id: 'd' + x.id, p: x.p, ...q, reste: q.reste / 1000, a: 1, vif: true, dest: x.dest, ch: x });
    }
  return v;
}
/* premier départ après cette heure, quand rien ne roule */
function bSuivant(j, s) {
  let m = null;
  for (const dj of [0, 1])
    for (const p of BU.trajets)
      for (const [h, , g] of p.h) {
        const t = h * 60 + dj * 86400;
        if (t >= s && (!m || t < m.t) && Math.floor(BJ[g] / 2 ** bJour(j + dj)) % 2) m = { t, p };
      }
  return m;
}

/* --- dessin --- */
map.createPane('pbus').style.cssText += 'z-index:640;pointer-events:none';
const BC_ = map.getPane('pbus').appendChild(document.createElement('canvas')),
  BG = BC_.getContext('2d');
BC_.style.position = 'absolute';
BC_.setAttribute('aria-hidden', 'true');
let BZ = false;
map.on('zoomstart', () => {
  BZ = true;
  BC_.style.visibility = 'hidden';
});
map.on('zoomend', () => {
  BZ = false;
  BC_.style.visibility = '';
  busDessin();
});
const bOrigine = () => map.latLngToContainerPoint(L.latLng(48.91, 2.385));
const bPoint = (s, m) => {
  const { X, Y, R } = BXY.T[s];
  let a = 0,
    b = R.length - 1;
  while (b - a > 1) {
    const c = (a + b) >> 1;
    R[c] <= m ? (a = c) : (b = c);
  }
  const u = Math.max(0, Math.min(1, (m - R[a]) / (R[b] - R[a] || 1)));
  return [X[a] + u * (X[b] - X[a]), Y[a] + u * (Y[b] - Y[a]), Math.atan2(Y[b] - Y[a], X[b] - X[a])];
};
function busDessin() {
  if (!busOn()) {
    if (BC_.width) BC_.width = BC_.height = 0;
    return;
  }
  const s = map.getSize(),
    r = Math.min(2, devicePixelRatio || 1),
    w = Math.round(s.x * r),
    h = Math.round(s.y * r);
  if (BC_.width !== w || BC_.height !== h) {
    BC_.width = w;
    BC_.height = h;
    BC_.style.width = s.x + 'px';
    BC_.style.height = s.y + 'px';
  }
  L.DomUtil.setPosition(BC_, map.containerPointToLayerPoint([0, 0]));
  const g = BG,
    z = map.getZoom(),
    k = 2 ** z,
    o = bOrigine(),
    paper = col('--paper'),
    ink = col('--ink'),
    gros = Math.max(0, Math.min(1, (z - 13) / 3)),
    calme = jRep(),
    choix = BM.ligne;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.clearRect(0, 0, w, h);
  g.lineCap = g.lineJoin = 'round';
  const actives = new Set(BM.v.map(v => v.p.l)),
    dx = l => (choix ? 0 : BDX[l]);
  /* lignes : pâles si aucun bus n'y roule à ce moment */
  for (const l of [...BL].sort((a, b) => (a === choix) - (b === choix))) {
    const fort = choix ? l === choix : actives.has(l);
    g.setTransform(r * k, 0, 0, r * k, r * (o.x + dx(l)), r * o.y);
    if (fort) {
      g.globalAlpha = 0.85;
      g.strokeStyle = paper;
      g.lineWidth = (4.5 + 2.5 * gros) / k;
      g.stroke(BT_[l].tout);
    }
    g.globalAlpha = fort ? 0.9 : choix ? 0.13 : 0.3;
    g.strokeStyle = BU.lignes[l].c;
    g.lineWidth = (fort ? 2.6 + 2 * gros : 1.5) / k;
    g.stroke(BT_[l].tout);
    if (!fort || calme) continue;
    g.globalAlpha = 0.95;
    g.strokeStyle = paper;
    g.lineWidth = (1.5 + gros) / k;
    g.setLineDash([0.01 / k, 17 / k]);
    g.lineDashOffset = -((performance.now() / 45) % 17) / k;
    BT_[l].flux.forEach(p => g.stroke(p));
    g.setLineDash([]);
  }
  g.setTransform(r, 0, 0, r, 0, 0);
  g.globalAlpha = 1;
  /* arrêts de la ligne choisie */
  if (choix) {
    const vus = [],
      deja = new Set();
    g.font = '600 12.5px Overpass, sans-serif';
    g.textBaseline = 'middle';
    g.textAlign = 'left';
    for (const p of BP[choix])
      p.a.forEach((a, i) => {
        if (deja.has(a)) return;
        deja.add(a);
        const [X, Y] = bPoint(p.s, p.d[i]),
          x = X * k + o.x,
          y = Y * k + o.y,
          n = BU.arrets[a][0];
        if (x < -20 || y < -20 || x > s.x + 20 || y > s.y + 20) return;
        g.beginPath();
        g.arc(x, y, 3.2 + gros, 0, 7);
        g.fillStyle = paper;
        g.fill();
        g.lineWidth = 1.8;
        g.strokeStyle = ink;
        g.stroke();
        const lw = g.measureText(n).width;
        if (z < 13.75 || vus.some(v => v[3] === n || (Math.abs(v[1] - y) < 17 && x < v[0] + v[2] + 10 && v[0] < x + lw + 10))) return;
        vus.push([x, y, lw, n]);
        g.lineWidth = 3.5;
        g.strokeStyle = paper;
        g.strokeText(n, x + 9, y + 1);
        g.fillStyle = ink;
        g.fillText(n, x + 9, y + 1);
      });
  }
  /* bus : pastille pleine = en direct ; pastille vide = d'après les horaires */
  const H = 15 + 5 * gros,
    F = 10 + 3.5 * gros;
  g.font = `800 ${F}px Overpass, sans-serif`;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  BM.v.sort((a, b) => a.vif - b.vif || a.p.i - b.p.i);
  for (const v of BM.v) {
    if (choix && v.p.l !== choix) {
      v.x = null;
      continue;
    }
    const [X, Y, an] = bPoint(v.p.s, v.m),
      e = 3 + 2 * gros,
      x = (v.x = X * k + o.x + dx(v.p.l) - Math.sin(an) * e), /* on roule à droite */
      y = (v.y = Y * k + o.y + Math.cos(an) * e),
      c = BU.lignes[v.p.l],
      W = Math.max(H, g.measureText(v.p.l).width + 9);
    if (x < -30 || y < -30 || x > s.x + 30 || y > s.y + 30) continue;
    g.globalAlpha = Math.max(0, v.a);
    const ca = Math.cos(an),
      sa = Math.sin(an),
      bord = Math.min(W / 2 / (Math.abs(ca) || 1e-6), H / 2 / (Math.abs(sa) || 1e-6)) + 1;
    const forme = () => {
      g.beginPath();
      g.roundRect(x - W / 2, y - H / 2, W, H, H / 2.6);
    };
    const pointe = q => {
      /* sens de marche */
      g.beginPath();
      g.moveTo(x + ca * (bord + 6 + q), y + sa * (bord + 6 + q));
      g.lineTo(x + ca * (bord - 2) - sa * (5 + q), y + sa * (bord - 2) + ca * (5 + q));
      g.lineTo(x + ca * (bord - 2) + sa * (5 + q), y + sa * (bord - 2) - ca * (5 + q));
      g.closePath();
    };
    if (v.vif && !calme) {
      const u = (performance.now() / 1800 + v.p.i * 0.37) % 1;
      g.globalAlpha = 0.45 * (1 - u);
      g.strokeStyle = c.c;
      g.lineWidth = 2;
      g.beginPath();
      g.roundRect(x - W / 2 - 9 * u, y - H / 2 - 9 * u, W + 18 * u, H + 18 * u, H / 2.6 + 9 * u);
      g.stroke();
      g.globalAlpha = 1;
    }
    g.fillStyle = paper;
    pointe(2);
    g.fill();
    g.fillStyle = c.c;
    pointe(0);
    g.fill();
    forme();
    g.lineWidth = v.vif ? 5 : 6;
    g.strokeStyle = v.id === BM.suivi ? ink : paper;
    g.stroke();
    g.fillStyle = v.vif ? c.c : paper;
    g.fill();
    if (!v.vif) {
      g.lineWidth = 2.2;
      g.strokeStyle = c.c;
      g.stroke();
    }
    g.fillStyle = v.vif ? c.t : ink;
    g.fillText(v.p.l, x, y + 1);
  }
  g.globalAlpha = 1;
}
let BA = 0;
function busBoucle(t) {
  requestAnimationFrame(busBoucle);
  if (!busOn() || BZ || $('dlg').open) return;
  if (t - BA < (jRep() ? 1000 : 30)) return;
  const dt = Math.min(0.2, (t - BA) / 1000);
  BA = t;
  if (BM.rejoue && !BM.pause) {
    BM.s += dt * BR.vite;
    if (BM.s >= 86400) BM.s -= 86400;
  }
  BM.v = bListe();
  busDessin();
  if (t - BM.txt > 250) {
    BM.txt = t;
    busTexte();
  }
}
requestAnimationFrame(busBoucle);

/* --- panneau --- */
const BPAN = document.createElement('section');
BPAN.id = 'bus';
BPAN.hidden = true;
BPAN.setAttribute('aria-label', 'Bus en direct');
/* dans le panneau « Sur la carte », à la place de la légende de la couleur */
function busLegende(h) {
  if (BPAN.parentNode !== $('lc')) $('lc').replaceChildren(BPAN, document.createElement('div'));
  $('lc').lastElementChild.innerHTML = h;
}
const bPast = (l, vif, n = l) => {
  const c = BU.lignes[l];
  return `<i class="bp" style="${vif ? `background:${c.c};color:${c.t}` : `box-shadow:inset 0 0 0 2px ${c.c}`}">${n}</i>`;
};
function busPanneau() {
  const o = busOn();
  document.body.classList.toggle('bus', o);
  for (const i of ['m_dir', 'n_dir']) $(i).setAttribute('aria-pressed', o);
  if (BPAN.hidden === !o) return;
  BPAN.hidden = !o;
  if (!o) {
    BM.v = [];
    BM.suivi = null;
    bInfo.remove();
    BPAN.remove();
    busDessin();
    return;
  }
  busLegende('');
  BPAN.innerHTML = `<div class="bh"><h2>Bus en direct</h2><button class="x" data-b="fin" aria-label="Quitter les bus en direct">×</button></div>
<p id="bdit" role="status"></p>
<div class="seg"><button data-b="now">Maintenant</button><button data-b="rej">Rejouer un jour</button></div>
<div id="brej" hidden><button data-b="pause" class="btn"></button><b id="bh"></b><input type="range" id="bcur" min="0" max="86340" step="60" aria-label="Heure de la journée"></div>
<div id="blig" role="group" aria-label="Lignes">${BL.map(l => `<button data-l="${l}" aria-pressed="false">${bPast(l, true)}<small></small></button>`).join('')}</div>
<div id="bcle"></div>
<p class="pn" id="bnote"></p>`;
  BPAN.querySelector('#bcur').oninput = e => {
    BM.s = +e.target.value;
    BM.v = bListe();
    busDessin();
    busTexte();
  };
  BA = BM.txt = 0;
  BM.v = bListe();
  busTexte();
}
const bPose = (e, h) => e && e._h !== h && ((e._h = h), (e.innerHTML = h)); /* on ne récrit que ce qui change : le lecteur d'écran et le focus restent tranquilles */
function busTexte() {
  if (BPAN.hidden) return;
  const q = i => BPAN.querySelector(i),
    r = BM.rejoue,
    { j, s } = r ? BM : bParis(Date.now() + dvDec),
    vif = r ? new Set() : bVives(),
    n = {};
  let nv = 0;
  BM.v.forEach(v => {
    n[v.p.l] = (n[v.p.l] || 0) + 1;
    nv += v.vif;
  });
  const N = BM.v.length,
    rien = N ? null : bSuivant(j, s);
  bPose(
    q('#bdit'),
    N
      ? r
        ? `<b>${plur(N, 'bus', 'bus')}</b> à cette heure, d'après les horaires.`
        : nv === N
          ? `<b>${plur(N, 'bus', 'bus')}</b> en ce moment, suivis en direct.`
          : nv
            ? `<b>${plur(N, 'bus', 'bus')}</b> en ce moment : ${nv} en direct, ${N - nv} d'après les horaires.`
            : `<b>${plur(N, 'bus', 'bus')}</b> en ce moment, d'après les horaires.`
      : `Aucun bus ne roule à cette heure.${rien ? ` Le prochain : ligne ${rien.p.l}, à ${bHeure(rien.t)}.` : ''}`,
  );
  q('[data-b=now]').setAttribute('aria-pressed', !r);
  q('[data-b=rej]').setAttribute('aria-pressed', r);
  q('#brej').hidden = !r;
  if (r) {
    bPose(q('#bh'), bHeure(BM.s));
    bPose(q('[data-b=pause]'), BM.pause ? 'Lire' : 'Pause');
    if (document.activeElement !== q('#bcur') || !BM.pause) q('#bcur').value = BM.s;
    q('#bcur').setAttribute('aria-valuetext', bHeure(BM.s));
  }
  q('#blig').querySelectorAll('button').forEach(b => {
    const l = b.dataset.l;
    b.setAttribute('aria-pressed', BM.ligne === l);
    b.classList.toggle('vide', !n[l]);
    b.setAttribute('aria-label', `Ligne ${l}, ${n[l] ? plur(n[l], 'bus', 'bus') : 'aucun bus'}`);
    bPose(b.lastElementChild, n[l] ? '' + n[l] : '');
  });
  const ex = BM.ligne || BM.v[0]?.p.l || BL[0];
  bPose(
    q('#bcle'),
    r ? '' : `<div class="k">${bPast(ex, true)} <div>En direct<span>, selon les heures annoncées</span></div></div><div class="k">${bPast(ex, false)} <div>D'après les horaires<span> publiés</span></div></div>`,
  );
  const panne = !r && !nv && N;
  bPose(
    q('#bnote'),
    `${r ? 'Une heure passe en une minute. ' : N ? 'Vitesse réelle : les bus avancent lentement à cette échelle. ' : ''}${panne ? `${dvErr || !RELAIS ? 'Le direct ne répond pas.' : DV && Object.values(DV.lignes).some(x => dvAge(x.t) < BR.age) ? "Le direct ne donne pas encore la place des bus." : `Le direct reprend à ${DV ? DV.heures[0] : 7} h.`} ` : ''}Tracés et arrêts publiés. Entre deux arrêts, la place du bus est estimée${bType(j) ? '. Horaires types : ceux de cette date ne sont pas dans la page' : ''}. ${changed() ? "C'est la ville d'aujourd'hui, sans vos changements. " : ''}Source : Île-de-France Mobilités.${RELAIS && !dvVide() && !r ? ' <button class="lk" data-b="bou">Voir les bouchons vus par les bus</button>' : ''}`,
  );
  busInfo();
}
/* bulle du bus suivi */
const bInfo = L.tooltip({ direction: 'top', offset: [0, -14], className: 'binfo' });
function busInfo() {
  const v = BM.suivi && BM.v.find(v => v.id === BM.suivi);
  if (!v || v.x == null) {
    if (BM.suivi && !v) BM.suivi = null;
    bInfo.remove();
    return;
  }
  const a = BU.arrets[v.p.a[v.k]],
    m = Math.round(v.reste / 60);
  bInfo.setContent(`<b>${bPast(v.p.l, true)} ${v.dest ? 'vers ' + esc(v.dest) : 'direction non précisée'}</b><br>Prochain arrêt : ${esc(a[0])}, ${m < 1 ? "dans moins d'une minute" : `dans ${m} min`}<br><small>${v.vif ? 'En direct' : "D'après les horaires"}</small>`);
  bInfo.setLatLng(map.containerPointToLatLng([v.x, v.y]));
  if (!map.hasLayer(bInfo)) bInfo.addTo(map);
}
const bSous = p => {
  let b = null,
    d = matchMedia('(hover:hover)').matches ? 16 : 26;
  for (const v of BM.v) {
    if (v.x == null) continue;
    const e = Math.hypot(v.x - p.x, v.y - p.y);
    if (e < d) {
      d = e;
      b = v;
    }
  }
  return b;
};
/* un bus touché passe avant la rue qui est dessous ; ailleurs, la carte garde son comportement */
map.getContainer().addEventListener(
  'click',
  e => {
    if (!busOn() || e.target.closest('.leaflet-control')) return;
    const v = bSous(map.mouseEventToContainerPoint(e));
    if (!v) {
      if (BM.suivi) {
        BM.suivi = null;
        busInfo();
      }
      return;
    }
    e.stopPropagation();
    BM.suivi = v.id;
    busInfo();
  },
  true,
);
map.on('mousemove', e => busOn() && matchMedia('(hover:hover)').matches && (map.getContainer().style.cursor = bSous(e.containerPoint) ? 'pointer' : ''));
BPAN.onclick = e => {
  const b = e.target.closest('button');
  if (!b) return;
  const d = b.dataset;
  if (d.l) {
    BM.ligne = BM.ligne === d.l ? null : d.l;
    BM.suivi = null;
  }
  if (d.b === 'fin') return busOuvrir(false);
  if (d.b === 'bou') return couleur('busd');
  if (d.b === 'now') BM.rejoue = false;
  if (d.b === 'rej' && !BM.rejoue) {
    const n = bParis(Date.now() + dvDec);
    Object.assign(BM, { rejoue: true, pause: false, j: n.j, s: 7 * 3600 }); /* la journée d'aujourd'hui, à partir de 7 h */
  }
  if (d.b === 'pause') BM.pause = !BM.pause;
  if (d.b) BM.suivi = null;
  BM.v = bListe();
  busDessin();
  busTexte();
};
let bAvant = null;
function busOuvrir(o) {
  if (o === busOn()) return;
  if (o) {
    bAvant = S.lens;
    if (innerWidth <= 640 && !document.body.classList.contains('grand')) grand(true), (BM.agrandi = true);
    BM.rejoue = false;
    BM.ligne = null;
    couleur('bus');
    if (!PETIT.matches && !document.body.classList.contains('carte')) panneau(true);
    home();
  } else {
    const l = bAvant && bAvant !== 'bus' && !(bAvant === 'delta' && !changed()) ? bAvant : changed() ? 'delta' : 'trafic';
    if (BM.agrandi) grand(false), (BM.agrandi = false);
    couleur(l);
    if (l !== 'orig') home();
  }
}
COUL.splice(3, 0, ['bus', 'Bus en direct', 'Les bus sur leur vrai trajet, en ce moment.']);
NON.bus = {
  amen: "Les vrais bus roulent dans la ville d'aujourd'hui, sans vos changements.",
  anim: 'Ces voitures viennent du modèle, pas du direct.',
};
$('m_dir').hidden = $('n_dir').hidden = false;
$('m_dir').onclick = $('n_dir').onclick = () => busOuvrir(!busOn());
