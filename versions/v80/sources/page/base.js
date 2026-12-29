const $ = i => document.getElementById(i),
  D = JSON.parse($('data').textContent),
  C = D.cat,
  NS = D.sim.params;
/* textes partagés entre les rues (donnees.py) */
C.forEach(c => ['cat', 'block_label', 'spd_src', 'lanes_src', 'reco'].forEach(k => (c[k] = D.textes[c[k]])));
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const nf = (x, d = 0) => (+x).toLocaleString('fr-FR', { maximumFractionDigits: d, minimumFractionDigits: d }).replace('-', '−');
const sg = (x, d = 0) => {
  const r = +(+x).toFixed(d);
  return (r > 0 ? '+' : '') + nf(r, d);
};
const pct = x => (Math.abs(x) < 0.05 ? '0 %' : sg(x, Math.abs(x) < 10 ? 1 : 0) + ' %');
const vh = x => (Math.abs(x) < 0.05 ? '0' : Math.abs(x) < 10 ? nf(x, 1) : nf(x));
/* couleurs du style : lues une fois par thème, car chaque lecture oblige le navigateur à recalculer la page (v77). theme() vide cette mémoire. */
const CSS_ = new Map();
const css = n => {
  if (CSS_.has(n)) return CSS_.get(n);
  const e = css.e || (css.e = document.body.appendChild(Object.assign(document.createElement('i'), { hidden: true })));
  e.style.color = `var(${n})`;
  const m = getComputedStyle(e)
    .color.match(/[\d.]+/g)
    .map(Number);
  CSS_.set(n, m);
  return m;
};
const col = (n, a = 1) => {
  const m = css(n);
  return `rgba(${m[0]},${m[1]},${m[2]},${a})`;
};
const mix = (a, b, t) => {
  const x = css(a),
    y = css(b);
  return `rgb(${[0, 1, 2].map(i => Math.round(x[i] + (y[i] - x[i]) * t))})`;
};
const idx = {};
C.forEach((c, i) => (idx[c.id] = i));
