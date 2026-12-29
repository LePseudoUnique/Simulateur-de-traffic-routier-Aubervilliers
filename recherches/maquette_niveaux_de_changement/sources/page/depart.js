/* ---------- départ ---------- */
const theme = () => {
  ACOL = null;
  CSS_.clear();
  drawBase();
  draw();
};
new MutationObserver(theme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
matchMedia('(prefers-color-scheme:dark)').addEventListener('change', theme);
/* la carte suit la taille de la page. Si la vue n'a pas bougé depuis home(), ou si la carte était presque invisible, on recadre la ville (v77 : téléphone qu'on tourne). */
const sz = new ResizeObserver(() => {
  const avant = map.getSize(),
    ville = vueVille();
  map.invalidateSize({ animate: false });
  const n = map.getSize();
  if (S.lens === 'orig' || PR?.pret || n.y < 80) return;
  if (avant.y < 80 || avant.x < 80 || (ville && Math.abs(n.x - avant.x) > 60)) home();
});
sz.observe($('map'));
const start = d => {
  if (d && d.S) {
    Object.assign(S, d.S, { sel: null });
    situation(S.sit);
  }
  const lien = lienLire(location.hash);
  if (lien) lienPoser(lien);
  ask();
  lens();
  drawBase();
  draw();
  labels();
  depart();
  run();
  requestAnimationFrame(() => {
    map.invalidateSize();
    home();
    if (lien) lienSuite(lien);
  });
};
const hot = window.claude?.hot;
hot?.snapshot?.(() => ({ S: PR ? JSON.parse(PR.av) : { ...S, sel: null, prd: JO ? JO.prd : S.prd } }));
hot?.ready ? hot.ready(start) : start(hot?.data);
window.__S = S;
$('b_ver').textContent = 'Maquette 3, données de la v82';
