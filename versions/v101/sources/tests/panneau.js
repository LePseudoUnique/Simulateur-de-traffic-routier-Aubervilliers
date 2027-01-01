/* Panneau « Sur la carte » (v96). Sur téléphone il est fermé : ce fichier l'ouvre avant un clic sur une couleur ou un ajout, et le ferme avant un clic ailleurs. Sur grand écran, il ne change rien.
   require('./panneau.js') en tête du contrôle. */
const { chromium } = require('playwright'), lancer = chromium.launch.bind(chromium);
const dedans = s => typeof s === 'string' && !/#card/.test(s) && /\[data-(c|raz)\]|\[data-s=|\[data-o=|#pop |#leg /.test(s);
const suivre = p => {
  const clic = p.click.bind(p), loc = p.locator.bind(p);
  const pose = async s => {
    const e = await p.evaluate(() => { const g = document.querySelector('#leg'); return !matchMedia('(max-width: 640px), (max-height: 500px)').matches || document.body.classList.contains('pres') ? '' : document.body.classList.contains('carte') ? 'ouvert' : 'ferme'; }).catch(() => '');
    if (e === 'ferme' && dedans(s)) await p.evaluate(() => document.querySelector('[data-p]').click());
    if (e === 'ouvert' && !dedans(s) && !/data-p\]/.test(s)) await p.evaluate(() => document.querySelector('[data-f]').click());
    if (e) await p.waitForTimeout(60);
  };
  p.click = async (s, o) => { await pose(s); return clic(s, o); };
  p.locator = (s, o) => { const l = loc(s, o); if (typeof s === 'string') { const c = l.click?.bind(l); if (c) l.click = async x => { await pose(s); return c(x); }; } return l; };
  return p;
};
chromium.launch = async o => { const b = await lancer(o), nc = b.newContext.bind(b); b.newContext = async x => { const c = await nc(x), np = c.newPage.bind(c); c.newPage = async () => suivre(await np()); return c; }; return b; };
