/* ---------- gravité des victimes : une forme par gravité (affichage « Chaque victime ») ----------
   La forme et la taille disent la gravité, la couleur dit le mode de déplacement.
   Changer une forme : une ligne de GRAV, dans l'ordre des données (0 tué, 1 hospitalisé, 2 blessé léger).
   pts : sommets autour du centre, pour un rayon de 1 ; null = rond. r : rayon en pixels. bord : couleur et épaisseur du contour. */
const GRAV = [
  { nom: 'Tués', un: 'tué', r: 13, pts: [[0, -1], [1, 0], [0, 1], [-1, 0]], bord: ['--ink', 3] },
  { nom: 'Hospitalisés', un: 'hospitalisé', r: 9, pts: [[0, -1], [0.95, 0.75], [-0.95, 0.75]], bord: ['--paper', 1.5] },
  { nom: 'Blessés légers', un: 'blessé léger', r: 4, pts: null, bord: ['--paper', 1] },
];
const Victime = L.CircleMarker.extend({
  _updatePath() {
    const r = this._renderer,
      { pts } = this.options;
    if (!pts) return r._updateCircle(this);
    if (!r._drawing || this._empty()) return;
    const c = r._ctx,
      { x, y } = this._point;
    c.beginPath();
    pts.forEach(([a, b], i) => c[i ? 'lineTo' : 'moveTo'](x + a * this._radius, y + b * this._radius));
    c.closePath();
    r._fillStroke(c, this);
  },
});
/* un peu plus petit quand on voit toute la ville sur un petit écran */
const gravEch = () => (map.getZoom() < 13.4 ? 0.72 : 1);
map.on('zoomend', () => dat.eachLayer(l => l instanceof Victime && l.setRadius(l.options.r0 * gravEch())));
const victimesVues = () => D.acc.filter(r => A.g[r[4]] && A.m[r[3]] && r[2] >= A.y0 && r[2] <= A.y1);
/* les plus graves sont dessinées en dernier, pour ne jamais être cachées */
function victimesDraw(gl) {
  victimesVues()
    .sort((a, b) => b[4] - a[4])
    .forEach(r => {
      const g = GRAV[r[4]];
      new Victime([r[0], r[1]], {
        renderer: rData,
        r0: g.r,
        radius: g.r * gravEch(),
        pts: g.pts,
        color: col(g.bord[0]),
        weight: g.bord[1],
        lineJoin: 'miter',
        fillColor: MC[r[3]],
        fillOpacity: 0.95,
      })
        .bindTooltip(`<b>${g.un[0].toUpperCase() + g.un.slice(1)}</b>, ${esc(D.modes[r[3]])}, ${r[2]}<br>${esc(D.rues[r[6]])}`)
        .addTo(gl);
    });
}
/* même dessin dans la légende, en gris : la couleur est réservée au mode de déplacement */
const gravSvg = i => {
  const g = GRAV[i],
    s = 30,
    st = `fill="var(--mute)" stroke="var(${g.bord[0]})" stroke-width="${g.bord[1]}"`;
  return `<svg width="${s}" height="${s}" viewBox="${-s / 2} ${-s / 2} ${s} ${s}" aria-hidden="true">${g.pts ? `<polygon points="${g.pts.map(p => p.map(v => v * g.r).join()).join(' ')}" ${st}/>` : `<circle r="${g.r}" ${st}/>`}</svg>`;
};
const gravLeg = n => `<div class="grav">${GRAV.map((g, i) => (A.g[i] ? `<div class="k">${gravSvg(i)} ${g.nom} <b>${nf(n[i])}</b></div>` : '')).join('')}</div>`;
/* Les voitures animées sont aussi des points : elles sont masquées tant que chaque victime est affichée, puis remises.
   Le bouton « Voitures animées » permet de les revoir quand même. */
let vicVues = false,
  vicAnim = false;
function victimesAnim() {
  const v = (on('acc') && A.mode === 'pts') || S.lens === 'busd'; /* v90 : elles roulent avec le plan, pas en direct */
  if (PR || v === vicVues) return;
  vicVues = v;
  if (v ? !S.sur.anim : !vicAnim) return;
  vicAnim = v;
  S.sur.anim = !v;
  animPoser(false);
  animDessin();
  lens();
  if (v) toast(S.lens === 'busd' ? 'Voitures animées masquées : elles ne sont pas en direct.' : 'Voitures animées masquées, pour bien voir les victimes.', false);
}

/* ---------- affichage « Par zone » : chaque victime est dans une seule zone ----------
   1. zones() : on prend le point le plus grave de la ville et tout ce qui est à moins de ZONE.rayon mètres, on le retire, on recommence.
      Un grand carrefour tient ainsi dans une zone, au lieu d'être coupé par un quadrillage.
   2. zonesEcran() : au zoom affiché, deux cercles qui se toucheraient sont réunis en un seul. */
const ZONE = { rayon: 70, poids: [10, 3, 1] /* tué, hospitalisé, blessé léger */ };
let zCle = '',
  zVal = [];
function zones() {
  const cle = [A.g, A.y0, A.y1].join();
  if (cle === zCle) return zVal;
  const kx = 111320 * Math.cos((48.91 * Math.PI) / 180),
    P = D.acc.filter(r => A.g[r[4]] && r[2] >= A.y0 && r[2] <= A.y1).map(r => ({ r, x: r[1] * kx, y: r[0] * 111320, p: ZONE.poids[r[4]] })),
    V = P.map(() => []);
  P.forEach((a, i) => P.forEach((b, j) => Math.hypot(a.x - b.x, a.y - b.y) <= ZONE.rayon && V[i].push(j)));
  const s = V.map(v => v.reduce((t, j) => t + P[j].p, 0)),
    libre = P.map(() => true),
    out = [];
  for (let reste = P.length; reste; ) {
    let m = -1;
    for (let i = 0; i < P.length; i++) if (libre[i] && (m < 0 || s[i] > s[m])) m = i;
    const g = V[m].filter(j => libre[j]),
      z = { s: 0, n: [0, 0, 0], c: [0, 0], k: 1 },
      rue = {};
    g.forEach(j => {
      const { r, p } = P[j];
      libre[j] = false;
      V[j].forEach(k => (s[k] -= p));
      z.s += p;
      z.n[r[4]]++;
      z.c[0] += r[0] * p;
      z.c[1] += r[1] * p;
      rue[r[6]] = (rue[r[6]] || 0) + 1;
    });
    reste -= g.length;
    z.c = z.c.map(v => v / z.s);
    z.nom = D.rues[Object.entries(rue).sort((a, b) => b[1] - a[1])[0][0]];
    out.push(z);
  }
  zCle = cle;
  return (zVal = out.sort((a, b) => b.s - a.s));
}
function zonesEcran() {
  const z = zones(),
    e = gravEch(),
    fin = o => {
      o.t = Math.min(1, Math.sqrt(o.s / z[0].s));
      o.r = (9 + 17 * o.t) * e;
      o.p = map.latLngToLayerPoint(o.c);
      return o;
    },
    l = z.filter(o => o.s >= A.min).map(o => fin({ ...o }));
  for (let i = 0; i < l.length; i++)
    for (let j = i + 1; j < l.length; j++) {
      const a = l[i],
        b = l[j];
      if (a.p.distanceTo(b.p) >= a.r + b.r + 2) continue;
      const s = a.s + b.s;
      l[i] = fin({ s, n: a.n.map((v, k) => v + b.n[k]), c: a.c.map((v, k) => (v * a.s + b.c[k] * b.s) / s), k: a.k + b.k, nom: a.s >= b.s ? a.nom : b.nom });
      l.splice(j, 1);
      i = -1; /* le cercle a grandi : on revérifie tout */
      break;
    }
  return l;
}
const Zone = L.CircleMarker.extend({});
function zonesDraw(gl) {
  zonesEcran().forEach(o =>
    new Zone(o.c, { renderer: rData, radius: o.r, color: col('--paper'), weight: 1.5, fillColor: col('--plum'), fillOpacity: 0.35 + 0.5 * o.t, z: o })
      .bindTooltip(`<b>${esc(o.nom)}${o.k > 1 ? ' et alentours' : ''}</b><br>${kill(o.n)}${o.k > 1 ? `<br>${o.k} zones réunies, zoomez pour les séparer` : ''}`)
      .addTo(gl),
  );
}
