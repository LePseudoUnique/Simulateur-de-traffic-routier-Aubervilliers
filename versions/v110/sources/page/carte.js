/* ---------- carte ---------- */
const map = L.map('map', { preferCanvas: true, zoomControl: false, zoomSnap: 0.25, minZoom: 8, maxZoom: 18 });
map.attributionControl.setPrefix('Leaflet').addAttribution('© contributeurs OpenStreetMap');
L.control.zoom({ position: 'bottomright', zoomInTitle: 'Zoomer', zoomOutTitle: 'Dézoomer' }).addTo(map);
const box = L.latLngBounds(D.comm);
let HV = null; /* dernière vue de toute la ville */
function home() {
  const l = map.getSize().x,
    cl = document.body.classList,
    g = l > 900 ? (cl.contains('carte') || cl.contains('moi') || HV === null ? (cl.contains('cote') ? 324 : 170) : 60) : 8 /* panneau masqué (v96) : la ville reprend sa place ; résumé à droite : la ville s'arrête au bord de la légende */,
    o = { paddingTopLeft: [g, l > 640 ? 56 : 52], paddingBottomRight: [l > 900 ? 60 : 8, l > 640 ? 8 : 16 + (cl.contains('bus') ? $('leg').offsetHeight : 0)] } /* v97 : sur téléphone, le panneau des bus ne cache pas la ville */,
    v = map._getBoundsCenterZoom(box, o); /* même calcul que fitBounds. La vue visée est notée ici : pendant le mouvement, getZoom() donne encore l'ancienne (v87) */
  map.setView(v.center, v.zoom, o);
  HV = { z: v.zoom, c: v.center };
}
const vueVille = () => !!HV && map.getZoom() === HV.z && map.distance(map.getCenter(), HV.c) < 30;
home();
const PN = (n, z) => {
  map.createPane(n).style.zIndex = z;
  return L.canvas({ pane: n, padding: 0.3 });
};
map.createPane('pn').style.cssText += 'z-index:610;pointer-events:none';
const rBase = PN('pb', 300),
  rData = PN('pd', 400);
const base = L.layerGroup().addTo(map),
  dat = L.layerGroup().addTo(map),
  mk = L.layerGroup().addTo(map),
  labs = L.layerGroup().addTo(map),
  selL = L.layerGroup().addTo(map);
const line = (c, o, g) =>
  L.polyline(c, { renderer: g === gau ? rGau : rData, interactive: false, lineCap: 'round', lineJoin: 'round', ...o }).addTo(g);
function drawBase() {
  base.clearLayers();
  const b = (c, o) => L.polygon(c, { renderer: rBase, interactive: false, stroke: false, fillOpacity: 1, ...o }).addTo(base);
  b(D.comm, { fillColor: col('--town') });
  D.parks.forEach(p => b(p.c, { fillColor: col('--park') }));
  D.water.forEach(p => b(p.c, { fillColor: col('--water') }));
  const w = {};
  C.forEach(c => {
    const t = c._t ?? (c._t = inTown(c.lat, c.lon));
    const k = t ? (c.struct ? 'big' : 'st') : c.struct ? 'ob' : 'out';
    (w[k] = w[k] || []).push(c.coords);
  });
  [
    ['out', '--out', 1],
    ['ob', '--out', 2.6],
    ['st', '--st', 1.8],
    ['big', '--stbig', 3.4],
  ].forEach(([k, c, q]) => w[k] && L.polyline(w[k], { renderer: rBase, interactive: false, color: col(c), weight: q }).addTo(base));
  L.polygon(D.comm, { renderer: rBase, interactive: false, fill: false, color: col('--edge'), weight: 1.5, dashArray: '6 5' }).addTo(base);
}
/* noms : les plus longs axes de la commune, sans chevauchement */
const LN = (() => {
  const m = {};
  C.forEach(c => {
    if (!(c._t = inTown(c.lat, c.lon)) || c.nom === '(sans nom)' || /Tunnel|Autoroute|Viaduc/.test(c.nom)) return;
    const q = m[c.nom] || (m[c.nom] = { n: c.nom.split(' / ')[0], s: c.struct ? 1e4 : 0, l: 0, b: 0, c });
    let l = 0;
    for (let i = 1; i < c.coords.length; i++) l += map.distance(c.coords[i - 1], c.coords[i]);
    q.l += l;
    if (l > q.b) {
      q.b = l;
      q.c = c;
    }
  });
  return Object.values(m).sort((a, b) => b.s + b.l - a.s - a.l);
})();
const CITY = [
  ['La Courneuve', 48.9262, 2.3945],
  ['Saint-Denis', 48.9247, 2.3605],
  ['Pantin', 48.8985, 2.4075],
  ['Paris', 48.8982, 2.3765],
  ['Bobigny', 48.9085, 2.4195],
];
function labels() {
  labs.clearLayers();
  if (S.lens === 'hab') return;
  const oz = S.lens === 'orig';
  const z = map.getZoom(),
    used = [],
    max = z < 14 ? 5 : z < 15 ? 10 : z < 16 ? 26 : 80;
  let k = 0;
  const put = (la, lo, t, cl) => {
    const p = map.latLngToContainerPoint([la, lo]),
      w = oz ? t.length * 3.5 + 2 : t.length * 3.7 + 8,
      h = 11;
    if (used.some(u => Math.abs(u[0] - p.x) < u[2] + w && Math.abs(u[1] - p.y) < u[3] + h)) return 0;
    used.push([p.x, p.y, w, h]);
    L.marker([la, lo], {
      pane: 'pn',
      interactive: false,
      keyboard: false,
      icon: L.divIcon({ className: '', iconSize: [0, 0], html: `<div class="lab ${cl}">${esc(t)}</div>` }),
    }).addTo(labs);
    return 1;
  };
  if (oz) {
    const T = OT.slice(0, 14);
    T.forEach(x => {
      const p = map.latLngToContainerPoint([x.lat, x.lon]);
      used.push([p.x, p.y, 6, -3]);
    });
    T.forEach(x => {
      const p = map.latLngToContainerPoint([x.lat, x.lon]),
        t = x.nom.replace(' Arrondissement', ''),
        w = t.length * 3.7 + 14;
      for (const [a, b] of [
        [0, 17],
        [0, -17],
        [w, 0],
        [-w, 0],
      ]) {
        const q = map.containerPointToLatLng([p.x + a, p.y + b]);
        if (put(q.lat, q.lng, t, '')) break;
      }
    });
    put(...AUB, 'Aubervilliers', 'city');
    return;
  }
  CITY.forEach(c => put(c[1], c[2], c[0], 'city'));
  const bd = map.getBounds();
  for (const q of LN) {
    if (k >= max) break;
    const m = q.c.coords[q.c.coords.length >> 1];
    if (bd.contains(m)) k += put(m[0], m[1], q.n.replace('Avenue', 'Av.').replace('Boulevard', 'Bd'), '');
  }
}
map.on('zoomend moveend', labels);
map.on('zoomend', () => {
  if (S.lens === 'hab' || S.lens === 'com' || S.sur.shop || (on('acc') && A.mode === 'grid') || (S.sc === 1 && S.sur.amen)) draw();
});

/* panneaux */
const nomB = e => D.sim.names[E0[e][14]] || '(sans nom)',
  catB = e => {
    if (E0[e][13] >= 0) return E0[e][13];
    const r = E0.findIndex(x => x[0] === E0[e][1] && x[1] === E0[e][0]);
    return r < 0 ? -1 : E0[r][13];
  };
function sign(a, s = 24, r) {
  if (a === 'ferme')
    return `<svg width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true">${r ? '<circle cx="12" cy="12" r="12" fill="#ffcf00"/>' : ''}<circle cx="12" cy="12" r="${r ? 8 : 9}" fill="#fff" stroke="#e1251b" stroke-width="4"/></svg>`;
  const f = r ? '#ffcf00' : '#fff',
    w = r ? 3 : 2;
  let g = '';
  if (a === 'filter') g = '<path d="M12 20V9" stroke="#fff" stroke-width="4"/><path d="M6 7.5h12" stroke="#e1251b" stroke-width="4.5"/>';
  if (a === 'oneway') {
    const d = { sn: 0, we: 90, ns: 180, ew: 270 }[r?.direction] ?? r?.ang ?? 90;
    g = `<path transform="rotate(${d} 12 12)" d="M12 3.6l6 7h-3.6v9.4H9.6V10.6H6z" fill="#fff"/>`;
  }
  if (a === 'calm20')
    g = '<text x="12" y="16.8" text-anchor="middle" font-family="Overpass,sans-serif" font-weight="800" font-size="13" fill="#fff">20</text>';
  if (a === 'twoway') g = '<path d="M8 4l4 5H9.4v11H6.6V9H4z M16 20l-4-5h2.6V4h2.8v11H20z" fill="#fff"/>';
  if (a === 'pieton')
    g =
      '<circle cx="12" cy="6" r="2.3" fill="#fff"/><path d="M12 8.5v6M12 14l-3 6M12 14l3 6M8.5 13l3.5-3.5 3.5 3.5" fill="none" stroke="#fff" stroke-width="2"/>';
  if (a === 'reopen') g = '<path d="M7 13l3.6 3.6L18 8" fill="none" stroke="#fff" stroke-width="3"/>';
  if (a === 'tourne')
    return `<svg width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#0b4da2" stroke="#fff" stroke-width="1.6"/><path d="M8.4 18v-5.2q0-3 3-3h2.2V6.4l5 5-5 5V13h-2v5z" fill="#fff"/></svg>`;
  if (a === 'none')
    return `<svg width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="3" fill="none" stroke="currentColor" stroke-width="1.6" stroke-dasharray="3 2.4"/></svg>`;
  return `<svg width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><rect x="1" y="1" width="22" height="22" rx="3.5" fill="#0b4da2" stroke="${f}" stroke-width="${w}"/>${g}</svg>`;
}
const mark = (c, h, s, tip, on, g = mk) => {
  const m = L.marker(c, {
    ...(g === gau ? { pane: 'pgm' } : {}),
    icon: L.divIcon({ className: '', iconSize: [s, s], html: h }),
    keyboard: !!on,
    interactive: !!(tip || on),
  });
  if (tip) m.bindTooltip(tip, { direction: 'top', offset: [0, -s / 2] });
  if (on) m.on('click', on);
  return m.addTo(g);
};
const REL = {
  ok: ['--ok', 'Comptage réel', '<circle cx="9" cy="9" r="7"/>'],
  mid: ['--mid', 'Estimation sur sources solides', '<path d="M9 1.5l8 14.5H1z"/>'],
  ko: ['--ko', 'Simple estimation', '<path d="M9 1l8 8-8 8-8-8z"/>'],
};
const relI = (k, s = 18) =>
  `<svg width="${s}" height="${s}" style="flex:none" viewBox="0 0 18 18" fill="var(${REL[k][0]})" stroke="var(--paper)" stroke-width="1.2" aria-hidden="true">${REL[k][2]}</svg>`;
/* v57 : le niveau viendra du fichier de comptages ; ici mesuré = vert, porte déduite de la catégorie de voie = rouge */
D.cnt.forEach(c => (c.f = c.fiab || 'ok'));
D.gpt.forEach(g => (g.f = g.fiab));
const VERS = {
    N: 'vers le nord',
    NE: 'vers le nord-est',
    E: "vers l'est",
    SE: 'vers le sud-est',
    S: 'vers le sud',
    SO: 'vers le sud-ouest',
    O: "vers l'ouest",
    NO: 'vers le nord-ouest',
    '': 'dans les deux sens',
  },
  vu = f => (f === 'ok' ? 'comptés' : 'estimés');
// deux sens au même endroit : un seul repère
const CG = [];
D.notes.points.forEach(c => {
  c.f = c.nat === 'compte' ? 'ok' : 'mid';
  const g = CG.find(g => g[0].rue === c.rue && g[0].f === c.f && map0(g[0].c, c.c) < 40);
  g ? g.push(c) : CG.push([c]);
});
function map0(a, b) {
  return Math.hypot((a[0] - b[0]) * 111195, (a[1] - b[1]) * 73100);
}
const relShow = { ok: true, mid: true, ko: true };
const ang = c => {
  const a = c[0],
    b = c.at(-1);
  return (Math.atan2((b[1] - a[1]) * 0.657, b[0] - a[0]) * 180) / Math.PI;
};
function signs(small) {
  const s = small ? (map.getZoom() < 15 ? 15 : 20) : 26,
    vus = [];
  /* la carte montre la liste en cours, même avant de relancer la simulation */
  const gb = new Set(brinsL(gardees()));
  if (PR ? S.sc === 1 : S.sc === 1 || S.sc === 6 || S.prop.length)
    (PR ? brinsSU() : brinsL())
      .filter(e => e >= 0)
      .forEach(e => {
        const g = E0[e],
          c = C[catB(e)]?.coords;
        if (c) line(c, { color: '#0b4da2', weight: small ? 1.5 : 5, opacity: 0.9, dashArray: small ? '2 5' : null }, dat);
        const a = D.sim.nodes[g[1]],
          b = D.sim.nodes[g[0]],
          m = c && c.length > 2 ? c[c.length >> 1] : [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
        const q = map.latLngToContainerPoint(m);
        if (vus.some(o => Math.hypot(o.x - q.x, o.y - q.y) < s * 1.15)) return;
        vus.push(q);
        mark(
          m,
          sign('oneway', s, gb.has(e) && !PR ? {} : null).replace(/rotate\(\d+/, 'rotate(' + Math.round((ang([a, b]) + 360) % 360)),
          s,
          (INV(e) ? 'Sens unique inversé, ' : 'Sens unique, ') + esc(nomB(e)) + '<br>Les vélos gardent le double sens',
        );
      });
  if (S.sc === 1)
    (VA().boucles || []).forEach(b => {
      const p = (u, t) => [b.c[0] + (u[0] - b.c[0]) * t, b.c[1] + (u[1] - b.c[1]) * t],
        k = u => Math.min(1, 45 / map0(u, b.c));
      b.liens.forEach(([u, v]) =>
        line([p(u, k(u)), p(u, k(u) * 0.35), p(v, k(v) * 0.35), p(v, k(v))], { color: '#0b4da2', weight: small ? 3 : 6, opacity: 0.95 }, dat),
      );
      mark(
        b.c,
        sign('tourne', s + 4),
        s + 4,
        `<b>${esc(b.texte)}</b><br>On ne peut plus continuer tout droit à ce carrefour.<br>Vélos et secours : à prévoir sur place`,
      );
    });
  if (S.sc >= 2) {
    if (S.sc === 6 && !small) catsLent().forEach(i => line(C[i].coords, { color: '#4a86d8', weight: 3.5, opacity: 0.85 }, dat));
    (D.mod[S.sc] || []).forEach(x => {
      if (x.t !== 'pt' && x.col === '#16a34a' && !small) line(x.c, { color: '#4a86d8', weight: 3.5, opacity: 0.85 }, dat);
    });
    duPlan(D.plan.double_sens).forEach(x => {
      line(x.c, { color: '#0b4da2', weight: small ? 2 : 5, opacity: 0.9, dashArray: small ? null : '10 5' }, dat);
      if (!small) mark(x.c[x.c.length >> 1], sign('twoway', s), s, 'Double sens, ' + esc(x.rue) + "<br>Pour garder l'accès aux adresses");
    });
    const f = small ? 13 : 22;
    duPlan(D.plan.filtres).forEach(x =>
      mark(
        x.c,
        sign('filter', f, PH && x.neuf ? {} : null),
        f,
        'Filtre modal, ' +
          esc(x.rue) +
          '<br>Vélos, piétons' +
          (x.bus.length ? ', bus (' + esc(x.bus.join(', ')) + ')' : '') +
          ' et secours passent' +
          (x.subst ? '<br>Attention : itinéraire de substitution prévu par le Département' : '') +
          (x.voisin ? '<br>Sur la limite communale ou au-delà : accord de la commune voisine à vérifier' : ''),
      ),
    );
  }
  if (S.rep)
    D.rep.forEach(x => {
      if (x.t === 'pt') return;
      const bus = x.col === '#0284c7',
        vel = x.col === '#16a34a';
      if (small && !bus) return;
      line(
        x.c,
        {
          color: bus ? '#0b4da2' : vel ? col('--mute') : col('--ink'),
          weight: small ? 1.5 : vel ? 2 : 3.5,
          dashArray: bus ? '7 5' : vel ? '1 5' : null,
        },
        dat,
      );
    });
  if (S.rep) {
    const p = D.projet;
    const barre = ETS().some(x => x.action === 'ferme'); /* v84 : le détour n'est dessiné que s'il est ouvert */
    if (!small && !barre) p.detour.forEach(c => line(c, { color: col('--ink'), weight: 3.5 }, dat));
    line(p.pieton, { color: '#0b4da2', weight: small ? 3 : 8, opacity: 0.45, lineCap: 'butt' }, dat);
    mark(p.pieton[1], sign('pieton', s), s, 'Centre piéton : plus de voitures<br>' + (barre ? 'Détour par la rue Ferragus fermé dans ce scénario' : 'Détour par la rue Ferragus'));
  }
  if (S.l15)
    D.l15.forEach(x => {
      if (x.t === 'line') line(x.c, { color: col('--plum'), weight: 3.5, dashArray: '9 6' }, dat);
      else
        mark(
          x.c,
          `<svg width="26" height="26" viewBox="0 0 26 26"><circle cx="13" cy="13" r="12" fill="var(--plum)" stroke="var(--paper)" stroke-width="2"/><text x="13" y="17.6" text-anchor="middle" font-size="12.5" font-weight="800" fill="var(--paper)" font-family="Overpass">15</text></svg>`,
          26,
          esc(x.tip),
        );
    });
  S.rules.forEach(r => {
    const seg = r.scope === 'street' ? C.filter(c => c.nom === r.nom) : [C[idx[r.key]]].filter(Boolean);
    seg.forEach(c => line(c.coords, { color: '#d9a900', weight: small ? 1.8 : 5, opacity: 0.95, dashArray: small ? '2 5' : '8 5' }, dat));
    const c = C[idx[r.key]];
    if (c)
      mark(c.coords[c.coords.length >> 1], PH?.rep && PH.rep['r' + r.key] !== PH.k ? sign(r.action, s + 4, r).replace('#ffcf00', '#fff') : sign(r.action, s + 4, r), s + 4, esc(r.nom) + '<br>' + ACT[r.action] + ' (votre essai)', () =>
        open_(idx[r.key]),
      );
  });
}
/* évolution d'une rue : en % si au moins 50 voitures par heure y passent aujourd'hui, sinon en voitures, car un % y serait trompeur */
const PEU = 50,
  evo = (a, b) => {
    const d = b - a;
    if (Math.abs(d) < 0.5 || (a >= PEU && Math.abs(d / a) < 0.005)) return { v: '0 %', s: 'trafic inchangé', k: '' };
    const n = Math.abs(d) < 1.5 ? '1' : nf(Math.round(Math.abs(d))),
      k = d < 0 ? 'dn' : 'up',
      u = +n > 1 || Math.abs(d) >= 2;
    return a >= PEU
      ? { v: sg((100 * d) / a, 0) + ' %', s: `de voitures, soit ${n} de ${d < 0 ? 'moins' : 'plus'} par heure`, k }
      : {
          v: sg(d, Math.abs(d) < 10 ? 1 : 0),
          s: `${u ? 'voitures' : 'voiture'} par heure${a >= 5 ? `, soit ${pct((100 * d) / a)}. ${b >= PEU ? 'La rue avait peu de voitures' : 'La rue reste peu circulée'} : le pourcentage est à lire avec prudence.` : '. La rue était presque vide.'}`,
          k,
          peu: 1,
        };
  };
const flow = (i, ref) => (B ? (ref ? B.refS0 : B.ev).segFlow[i] * B.ev.scaleMult : 0);
