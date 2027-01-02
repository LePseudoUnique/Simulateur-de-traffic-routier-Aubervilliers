// Téléphone qu'on tourne (v77) : la carte garde une taille utile et la ville entière, les voitures restent visibles, les boutons restent cliquables. node telephone.js page.html dossier_images
require('./etapes.js');
require('./panneau.js');
const { chromium, devices } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path');
(async () => {
  const [, , F, O] = process.argv, f = path.join(os.tmpdir(), 'tel_' + process.pid + '.html'), h = fs.readFileSync(F, 'utf8').replace('window.__S = S;', 'window.__S = S;window.__T={map,box,get AZ(){return AZ},FL,home};');
  fs.writeFileSync(f, h);
  const b = await chromium.launch(), x = await b.newContext({ ...devices['Pixel 7'], deviceScaleFactor: 1 }), p = await x.newPage();
  let ko = 0;
  const ok = (t, v, d = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, d); };
  p.on('pageerror', e => ok('erreur ' + e.message, false));
  await p.goto('file://' + f);
  const w = async () => { await p.waitForTimeout(700); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 200000 }); };
  await w();
  const P = { width: 412, height: 839 };
  for (const [n, v] of [['portrait', P], ['paysage', { width: 892, height: 360 }], ['petit paysage', { width: 667, height: 320 }], ['retour', P], ['petit portrait', { width: 412, height: 450 }], ['retour final', P]]) {
    await p.setViewportSize(v);
    await w();
    const r = await p.evaluate(() => {
      const q = document.querySelector('#map').getBoundingClientRect(), T = window.__T;
      return { l: Math.round(q.width), h: Math.round(q.height), ville: T.map.getBounds().contains(T.box), z: T.map.getZoom(), zb: T.map.getBoundsZoom(T.box), cache: T.AZ, voit: T.FL.V.length, deb: document.documentElement.scrollWidth - innerWidth };
    });
    ok(n, r.h >= 235 && r.l >= 280 && Math.abs(r.z - r.zb) <= 1 && !r.cache && r.voit > 500 && r.deb <= 0, JSON.stringify(r));
    for (const q of ['[data-m=reg]', '[data-c]']) {
      await p.click(q, { timeout: 3000 }).then(() => p.waitForTimeout(150)).catch(() => ok(n + ' : clic sur ' + q, false));
      ok(n + ' : menu ' + q, await p.evaluate(() => [...document.querySelectorAll('#menu,#pop')].some(e => { const r = e.getBoundingClientRect(); return r.width > 100 && r.height > 60 && r.left >= 0 && r.right <= innerWidth + 1 && r.top >= 0 && r.top < innerHeight - 60; })));
      if (O) await p.screenshot({ path: `${O}/tel_${n.replace(' ', '_')}_${/reg/.test(q) ? 'phrase' : 'couleur'}.png` });
      await p.keyboard.press('Escape');
      await p.waitForTimeout(150);
    }
  }
  /* deux recadrages coup sur coup : les voitures disparaissaient */
  await p.evaluate(() => { __T.map.setZoom(14.5, { animate: false }); __T.home(); __T.home(); });
  await p.waitForTimeout(900);
  ok('voitures visibles après deux recadrages', !(await p.evaluate(() => __T.AZ)));
  await b.close();
  fs.unlinkSync(f);
  console.log(ko ? ko + ' problème(s)' : 'tout est bon');
  process.exit(ko ? 1 : 0);
})();
