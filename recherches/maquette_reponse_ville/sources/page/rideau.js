/* ---------- rideau avant / après (v74) ----------
   À gauche la situation de départ, à droite le plan, avec la même échelle de couleurs des deux côtés. */
let RX = 0.5;
const RLENS = ['trafic', 'bou'],
  ridX = () => Math.round(RX * map.getSize().x);
map.createPane('pg').style.zIndex = 401;
map.createPane('pgm').style.zIndex = 599;
const rGau = L.canvas({ pane: 'pg', padding: 0.3 }),
  gau = L.layerGroup().addTo(map);
function ridClip() {
  const P = n => map.getPane(n).style;
  if (!S.rid) {
    ['pd', 'pg', 'markerPane', 'pgm'].forEach(n => (P(n).clip = ''));
    $('rid').hidden = true;
    return;
  }
  const s = map.getSize(),
    a = map.containerPointToLayerPoint([0, 0]),
    b = map.containerPointToLayerPoint(s),
    x = a.x + ridX(),
    r = (l, d) => `rect(${a.y}px,${d}px,${b.y}px,${l}px)`;
  P('pg').clip = P('pgm').clip = r(a.x, x);
  P('pd').clip = P('markerPane').clip = r(x, b.x);
  const h = $('rid');
  h.hidden = false;
  h.style.left = ridX() + 'px';
  h.setAttribute('aria-valuenow', Math.round(RX * 100));
  $('rav').textContent = RF();
  $('rap').textContent = S.sc ? (recal() ? 'Plan actualisé' : S.sc === 6 ? 'Vos réglages' : NOMC[cid()]) : 'Avec vos changements';
}
map.on('move zoomend resize viewreset', () => {
  if (S.rid) ridClip();
});
const ridPlace = x => {
  RX = Math.max(0.03, Math.min(0.97, x));
  ridClip();
  if (animOn()) animDessin();
};
let ridAvant = 'delta';
function rideau(o) {
  if (o && !changed()) {
    toast("Choisissez d'abord un aménagement : le rideau compare la ville avec et sans lui.", false);
    return;
  }
  if (o === !!S.rid) return;
  S.rid = o;
  if (o) {
    ridAvant = S.lens;
    if (!RLENS.includes(S.lens)) S.lens = 'trafic';
  } else if (changed() && !RLENS.includes(ridAvant)) S.lens = ridAvant;
  lens();
  draw();
  animPoser(false);
}
{
  const h = $('rid');
  h.onpointerdown = e => {
    e.preventDefault();
    h.focus({ preventScroll: true });
    h.setPointerCapture(e.pointerId);
    const m = $('map').getBoundingClientRect();
    window.__ridAuto = 0;
    h.onpointermove = v => ridPlace((v.clientX - m.left) / m.width);
  };
  h.onpointerup = h.onpointercancel = () => (h.onpointermove = null);
  h.onkeydown = e => {
    const d = { ArrowLeft: -0.02, ArrowRight: 0.02, PageDown: -0.1, PageUp: 0.1 }[e.key];
    if (d || e.key === 'Home' || e.key === 'End') {
      e.preventDefault();
      e.stopPropagation();
      ridPlace(d ? RX + d : e.key === 'Home' ? 0 : 1);
    }
  };
}
