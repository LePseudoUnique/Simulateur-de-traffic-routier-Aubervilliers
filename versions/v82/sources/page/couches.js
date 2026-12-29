let scale = 0,
  cut = 0;
const A = {
    mode: 'grid',
    g: [1, 1, 1],
    m: D.modes.map(() => 1),
    y0: Math.min(...D.acc.map(a => a[2])),
    y1: Math.max(...D.acc.map(a => a[2])),
    min: 15,
  },
  YR = [A.y0, A.y1];
const MC = ['#d6336c', '#1c7ed6', '#15aabf', '#7048e8', '#5c6773', '#98a2ad', '#c3c9d0'];
function zones() {
  const o = {};
  D.acc.forEach(r => {
    if (!A.g[r[4]] || r[2] < A.y0 || r[2] > A.y1) return;
    const k = Math.floor((r[0] - 48.8) / 0.00072) + '_' + Math.floor((r[1] - 2.3) / 0.0011),
      p = [10, 3, 1][r[4]],
      c = o[k] || (o[k] = { s: 0, n: [0, 0, 0], r: {}, a: 0, b: 0 });
    c.s += p;
    c.n[r[4]]++;
    c.a += r[0] * p;
    c.b += r[1] * p;
    c.r[r[6]] = (c.r[r[6]] || 0) + 1;
  });
  return Object.values(o)
    .sort((a, b) => b.s - a.s)
    .map(c => ({ ...c, nom: D.rues[Object.entries(c.r).sort((a, b) => b[1] - a[1])[0][0]], c: [c.a / c.s, c.b / c.s] }));
}
const kill = n => `${plur(n[0], 'tué', 'tués')}, ${plur(n[1], 'hospitalisé', 'hospitalisés')}, ${plur(n[2], 'blessé léger', 'blessés légers')}`;
/* v67 : voitures des ménages par quartier INSEE */
const HQ = D.habitants.quartiers,
  hc_ = v => (v < 1 ? 0 : v < 400 ? 1 : v < 600 ? 2 : v < 800 ? 3 : 4),
  hTip = q =>
    q.menages
      ? `<b>${esc(q.nom)}</b><br>${nf(q.voitures)} voitures pour ${nf(q.menages)} ménages<br>${nf(q.taux)} % des ménages en ont au moins une<br>Emplois : environ ${nf(q.emplois)}<br>${relI(q.f, 13)} ${{ ok: 'Chiffre utilisable seul', mid: 'À regrouper avec ses voisins', ko: 'Quartier atypique, prudence' }[q.f]}`
      : `<b>${esc(q.nom)}</b><br>Aucun habitant recensé`;
const SITE = () => (S.sit === 'chantier' ? 'aujourdhui' : S.sit),
  ETS = () => D.etats.filter(x => x.situations.includes(SITE())),
  jm = d => {
    const p = d.split('-').map(Number);
    return (
      (p[2] ? (p[2] === 1 ? '1er' : p[2]) + ' ' : '') +
      (p[1]
        ? ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'][p[1] - 1] + ' '
        : '') +
      p[0]
    );
  };
const catE = x => [...new Set(x.b.map(b => catB(b[0] < 0 ? b[1] : b[0])).filter(i => i >= 0))];
function etatDraw(gm, gl) {
  if (S.lens === 'orig' || S.lens === 'hab') return;
  const vus = [];
  ETS()
    .filter(x => x.action === 'ferme')
    .forEach(x =>
      catE(x).forEach(i => {
        const c = C[i].coords;
        line(c, { color: col('--paper'), weight: 7 }, gl);
        line(c, { color: '#c3161c', weight: 4, dashArray: '2 7', lineCap: 'butt' }, gl);
        const n = c.length >> 1,
          m = c.length > 2 ? c[n] : [(c[0][0] + c[1][0]) / 2, (c[0][1] + c[1][1]) / 2],
          q = map.latLngToContainerPoint(m);
        if (vus.some(o => Math.hypot(o.x - q.x, o.y - q.y) < 26)) return;
        vus.push(q);
        mark(
          m,
          sign('ferme', 22),
          22,
          `<b>${esc(x.rue)}</b><br>${DEF() ? 'Fermée aux voitures, hypothèse testée' : 'Fermée aux voitures depuis ' + jm(x.du) + '<br>Chantier de la ligne 15, fin annoncée : ' + jm(x.au)}`,
          null,
          gm,
        );
      }),
    );
}
/* ce que la fiche dit d'une rue touchée par le chantier */
const etatCard = i => {
  const x = D.etats.find(x => x.action !== 'ajoute' && catE(x).includes(i));
  if (!x) return '';
  const la = x.situations.includes(SITE()),
    src = ` <a href="${esc(x.source)}" target="_blank" rel="noopener" style="color:var(--link)">Source</a>`;
  return `<div class="warn">${x.action === 'ferme' ? (!la ? "Fermée aux voitures aujourd'hui, supposée rouverte dans cette situation." : DEF() ? "Fermée aux voitures : hypothèse d'une fermeture définitive." : `Fermée aux voitures depuis ${jm(x.du)}, pour le chantier de la ligne 15. Fin annoncée : ${jm(x.au)}.`) : la ? "Sens d'avant le chantier." : `Sens inversé pendant le chantier, depuis ${jm(x.du)}.`}${src}</div>`;
};
function drawTrafic(mx, ref, g) {
  const a = C.map((c, i) => [flow(i, ref), i])
      .filter(x => x[0] >= 0.4)
      .sort((p, q) => p[0] - q[0]),
    ramp = Array.from({ length: 21 }, (_, i) => mix('--lo', '--hi', i / 20));
  a.forEach(([v, i]) => {
    const t = Math.min(1, Math.sqrt(v / mx));
    line(C[i].coords, { color: ramp[Math.round(t * 20)], weight: 1.6 + 8 * t, opacity: C[i]._t ? 0.95 : 0.4 }, g);
  });
}
/* échelles de couleur d'un résultat (v76) : pendant la journée, on garde la plus grande des heures calculées, pour pouvoir comparer deux heures */
const fl_ = (b, i, ref) => (ref ? b.refS0 : b.ev).segFlow[i] * b.ev.scaleMult;
const echT = b => Math.max(20, ...C.map((c, i) => (S.rid ? (c._t && !MW.has(i) ? Math.max(fl_(b, i), fl_(b, i, 1)) : 0) : fl_(b, i))));
const echD = b => {
  const a = C.map((c, i) => Math.abs(fl_(b, i) - fl_(b, i, 1))),
    mx = Math.max(...a),
    lo = mx < 35 ? 0.25 : 1,
    k = a.filter(x => x >= lo).sort((p, q) => p - q),
    p95 = k.length ? k[Math.min(k.length - 1, Math.floor(k.length * 0.95))] : mx;
  return Math.max(3, Math.min(Math.max(3, mx), Math.max(p95, 0.6 * mx)));
};
const ech = f => (JO ? Math.max(f(B), ...[...JC.m.values()].map(m => f(m.b))) : f(B));
function draw() {
  dat.clearLayers();
  mk.clearLayers();
  gau.clearLayers();
  const l = S.lens;
  if (l === 'com' && B) drawCom();
  if (l === 'bou' && B) {
    drawBou();
    if (S.rid) drawBou(1, gau);
  }
  if (l === 'trafic' && B) {
    const mx = ech(echT);
    scale = mx;
    drawTrafic(mx, 0, dat);
    if (S.rid) drawTrafic(mx, 1, gau);
  }
  if (l === 'delta' && B && changed()) {
    const a = C.map((c, i) => [flow(i) - flow(i, 1), i]);
    const mx = Math.max(...a.map(x => Math.abs(x[0]))),
      lo = mx < 35 ? 0.25 : 1,
      k = a.filter(x => Math.abs(x[0]) >= lo).sort((p, q) => Math.abs(p[0]) - Math.abs(q[0]));
    scale = ech(echD);
    cut = Math.max(lo, scale * 0.05);
    const cd = col('--less'),
      cu = col('--more');
    k.filter(x => Math.abs(x[0]) >= cut).forEach(([d, i]) => {
      const n = Math.min(1, Math.abs(d) / scale);
      line(C[i].coords, { color: d < 0 ? cd : cu, weight: 1.8 + 8.6 * n ** 0.6, opacity: (0.35 + 0.6 * n ** 0.5) * (C[i]._t ? 1 : 0.6) }, dat);
    });
  }
  if (l === 'enjeu') {
    const ramp = Array.from({ length: 21 }, (_, i) => mix('--st', '--plum', i / 20));
    C.map((c, i) => [c.enjeu, i])
      .sort((a, b) => a[0] - b[0])
      .forEach(([v, i]) => {
        if (!C[i]._t) return;
        const t = Math.min(1, v / 80);
        line(C[i].coords, { color: ramp[Math.round(t * 20)], weight: 1.6 + 7 * t }, dat);
      });
  }
  if (l === 'hab')
    HQ.forEach(q => {
      L.polygon(
        q.contour.map(p => p.map(x => [x[1], x[0]])),
        {
          renderer: rData,
          color: col('--paper'),
          weight: 2,
          fillColor: mix('--lo', '--hi', [0, 0.12, 0.4, 0.7, 1][hc_(q.voitures)]),
          fillOpacity: q.menages ? 0.85 : 0.12,
        },
      )
        .bindTooltip(hTip(q), { sticky: true })
        .addTo(dat);
      if (q.menages && map.getZoom() >= (innerWidth > 640 ? 13.5 : 14.5))
        mark(
          q.c,
          `<div class="lab" style="font-size:14px;text-shadow:none;color:var(${hc_(q.voitures) > 2 ? '--paper' : '--ink'})">${nf(q.voitures)}</div>`,
          0,
          null,
        );
    });
  if (on('mailles'))
    D.sb.forEach(x => {
      if (x.t === 'poly')
        L.polygon(x.c, { renderer: rData, interactive: false, color: col('--link'), weight: 2, fillColor: col('--link'), fillOpacity: 0.1 }).addTo(
          dat,
        );
      else {
        const m = x.lab.match(/#(\d+) · (.*)/);
        mark(x.c, `<div class="lab">${m ? +m[1] : ''}</div>`, 0, null);
        mk.getLayers().at(-1).bindTooltip(esc(x.tip));
      }
    });
  if (on('acc')) {
    const z = zones();
    if (A.mode === 'grid')
      z.filter(c => c.s >= A.min).forEach(c => {
        const t = Math.sqrt(c.s / z[0].s);
        L.circleMarker(c.c, {
          renderer: rData,
          radius: 9 + 17 * t,
          color: col('--paper'),
          weight: 1.5,
          fillColor: col('--plum'),
          fillOpacity: 0.35 + 0.5 * t,
        })
          .bindTooltip(`<b>${esc(c.nom)}</b><br>${kill(c.n)}`)
          .addTo(dat);
      });
    else
      D.acc.forEach(r => {
        if (A.g[r[4]] && A.m[r[3]] && r[2] >= A.y0 && r[2] <= A.y1)
          L.circleMarker([r[0], r[1]], {
            renderer: rData,
            radius: [8, 6, 4][r[4]],
            color: r[4] ? col('--paper') : col('--ink'),
            weight: r[4] ? 1 : 2.5,
            fillColor: MC[r[3]],
            fillOpacity: 0.95,
          })
            .bindTooltip(`${esc(D.modes[r[3]])}, ${['tué', 'hospitalisé', 'blessé léger'][r[4]]}, ${r[2]}<br>${esc(D.rues[r[6]])}`)
            .addTo(dat);
      });
  }
  if (l === 'orig') oDraw();
  if (on('shop')) K.commerces.forEach(c => boutique(c, '--shop').addTo(dat));
  if (on('portes')) {
    if (l === 'fond') D.glin.forEach(c => line(c, { color: col('--link'), weight: 6, opacity: 0.6 }, dat));
    D.gpt.forEach(g => {
      if (!relShow[g.f]) return;
      mark(
        g.c,
        relI(g.f, 20),
        20,
        `<b>${esc(g.nom)}</b>` +
          g.v.map(v => `<br>${v[0] === 'Entrants' ? 'Entrées' : 'Sorties'} : ${nf(v[1])} véh/j, ${REL[v[2]][1].toLowerCase()}`).join(''),
      );
    });
  }
  if (on('fiab')) {
    {
      if (l === 'fond')
        D.cntl.forEach(x => {
          if (relShow[x.f]) line(x.c, { color: col(REL[x.f][0]), weight: 6, opacity: 0.75 }, dat);
        });
      CG.forEach(g => {
        if (relShow[g[0].f])
          mark(
            g[0].c,
            relI(g[0].f, 24),
            24,
            `<b>${esc(g[0].rue)}</b><br>${REL[g[0].f][1]}` +
              g.map(c => `<br>${versFi(c)} : ${nf(c.obs)} véh/h ${vu(c.f)}, ${nf(c.mod)} dans le modèle. Note ${NOTES[c.niv].toLowerCase()}`).join(''),
          ).setZIndexOffset(g[0].f === 'ok' ? 600 : 0);
      });
    }
  }
  if (on('amen') && l !== 'hab') signs(l !== 'fond');
  etatDraw(mk, dat);
  if (S.rid && !SEUL()) etatDraw(gau, gau);
  pick();
  legend();
  ridClip();
  animNote();
  moiDessin();
}
const near = (ll, px) => {
  const p = map.latLngToLayerPoint(ll);
  let b = null,
    bd = px * px;
  for (let i = 0; i < C.length; i++) {
    const c = C[i];
    if (Math.abs(c.lat - ll.lat) > 0.008 || Math.abs(c.lon - ll.lng) > 0.012) continue;
    let q = map.latLngToLayerPoint(c.coords[0]);
    for (let j = 1; j < c.coords.length; j++) {
      const r = map.latLngToLayerPoint(c.coords[j]),
        dx = r.x - q.x,
        dy = r.y - q.y,
        t = Math.max(0, Math.min(1, ((p.x - q.x) * dx + (p.y - q.y) * dy) / (dx * dx + dy * dy || 1))),
        d = (p.x - q.x - t * dx) ** 2 + (p.y - q.y - t * dy) ** 2;
      if (d < bd) {
        bd = d;
        b = i;
      }
      q = r;
    }
  }
  return b;
};
map.on('click', e => {
  const i = near(e.latlng, 22);
  if (i != null) open_(i);
  else closeCard();
});
const tip = L.tooltip({ direction: 'top', offset: [0, -8] });
let mv = 0;
map.on('mousemove', e => {
  if (!matchMedia('(hover:hover)').matches) return;
  const n = performance.now();
  if (n - mv < 60) return;
  mv = n;
  if (!['trafic', 'delta', 'bou', 'fond', 'enjeu', 'com'].includes(S.lens) || e.originalEvent.target.closest('.leaflet-marker-icon')) {
    tip.remove();
    return;
  }
  const i = near(e.latlng, 9);
  map.getContainer().style.cursor = i == null ? '' : 'pointer';
  if (i == null) {
    tip.remove();
    return;
  }
  const c = C[i];
  let t = '<b>' + esc(c.nom === '(sans nom)' ? 'Voie sans nom' : c.nom) + '</b>';
  if (B && S.lens === 'trafic') t += S.rid ? `<br>${vh(flow(i, 1))} → ${vh(flow(i))} véh/h${flow(i, 1) >= 5 ? ` (${pct(100 * (flow(i) / flow(i, 1) - 1))})` : ''}` : `<br>${vh(flow(i))} véh/h`;
  if (B && S.lens === 'delta') {
    const a = flow(i, 1),
      b = flow(i),
      x = evo(a, b);
    t += x.peu ? `<br>${vh(a)} → ${vh(b)} véh/h${a >= 5 ? ` (${pct(100 * (b / a - 1))})` : ''}` : `<br><b>${x.v}</b> de trafic<br>${vh(a)} → ${vh(b)} véh/h`;
  }
  if (B && S.lens === 'bou') t += bouTip(i);
  if (S.lens === 'enjeu') t += `<br>Enjeu ${nf(c.enjeu)}/100`;
  if (S.lens === 'com' && KR) {
    const g = KR.segs[i];
    t += g ? `<br>${plur(g.n, 'commerce', 'commerces')}` + (changed() ? ', ' + KST[g.st][1] : '') : '<br>Aucun commerce repéré';
  }
  tip.setContent(t).setLatLng(e.latlng).addTo(map);
});
map.on('mouseout', () => tip.remove());
