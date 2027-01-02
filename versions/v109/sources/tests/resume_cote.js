// Résumé à droite de la carte (v87) : ville entière et plus grande, colonne lisible jusqu'en bas, menus, fiche, journée, présentation, retour en bas, téléphone inchangé. node resume_cote.js page.html [dossier_images]
require('./etapes.js');
const { chromium, devices } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path');
(async () => {
  const [, , F, O] = process.argv, f = path.join(os.tmpdir(), 'cote_' + process.pid + '.html');
  fs.writeFileSync(f, fs.readFileSync(F, 'utf8').replace('window.__S = S;', 'window.__S = S;window.__T={map,box,vueVille};'));
  const b = await chromium.launch();
  let ko = 0;
  const essai = async ([l, h, tel]) => {
    const n = l + 'x' + h, ok = (t, v, d = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', n, t, d); };
    const x = await b.newContext(tel ? { ...devices['Pixel 7'], viewport: { width: l, height: h }, deviceScaleFactor: 1 } : { viewport: { width: l, height: h } }), p = await x.newPage();
    p.setDefaultTimeout(15000);
    p.on('pageerror', e => ok('erreur ' + e.message, false));
    const w = async () => { await p.waitForTimeout(600); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 120000 }); };
    const vue = () => p.evaluate(() => {
      const T = __T, r = e => { const q = document.querySelector(e).getBoundingClientRect(); return { g: q.left, d: q.right, h: q.top, b: q.bottom, l: q.width }; }, a = T.map.latLngToContainerPoint(T.box.getNorthWest()), c = T.map.latLngToContainerPoint(T.box.getSouthEast()), t = T.map.getSize();
      return { map: r('#map'), pied: r('footer'), leg: r('#leg'), entiere: a.x >= 0 && a.y >= 0 && c.x <= t.x && c.y <= t.y, ouest: a.x, large: c.x - a.x, vv: T.vueVille(), deb: document.documentElement.scrollWidth - innerWidth };
    });
    const img = t => O && p.screenshot({ path: `${O}/cote_${n}_${t}.png` });
    await p.goto('file://' + f);
    await w();
    const menu = async m => { await p.click(`[data-m=${m}]`); const r = await p.evaluate(() => { const r = document.querySelector('#menu').getBoundingClientRect(); return { l: r.width, g: r.left, d: r.right, b: r.bottom }; }); await p.keyboard.press('Escape'); return r; };
    const visible = () => p.locator('#b_cote').isVisible();
    if (tel || l < 900 || l < h) {
      ok('bouton caché, résumé en bas', !(await visible()) && (tel && l > h || (await vue()).pied.h >= (await vue()).map.b - 1) && !(await p.evaluate(() => document.body.classList.contains('cote'))));
      await x.close();
      return;
    }
    /* v99 : ouvert à droite ; on le met en bas pour comparer */
    const debut = await vue();
    ok('ouverture à droite', debut.pied.g >= debut.map.d - 1 && debut.entiere && debut.vv && await visible());
    await p.click('#b_cote');
    await w();
    const bas = await vue(), dit = await p.locator('#say').innerText();
    const mb = tel || l < 900 || l < h ? 0 : [await menu('reg'), await menu('ru')];
    ok('mis en bas', bas.pied.h >= bas.map.b - 1 && await visible());
    await p.click('#b_cote');
    await w();
    const d = await vue();
    await img('droite');
    ok('résumé à droite', d.pied.g >= d.map.d - 1 && d.pied.d <= l && d.pied.b <= h + 1);
    ok('ville entière et plus grande', d.entiere && d.vv && (d.large > bas.large || (d.large > bas.large * 0.99 && bas.pied.b - bas.pied.h < h * 0.26)) /* v96 : le résumé du bas, plus court, laisse déjà la même taille à la ville (1000x950 : 642 pixels en bas comme à droite, 454 en bas dans la v95) */, `x ${(d.large / bas.large).toFixed(2)}`);
    ok('même résumé', (await p.locator('#say').innerText()) === dit);
    ok('pas de débordement', d.deb <= 0 && await p.evaluate(() => { const e = document.querySelector('footer'); return e.scrollWidth <= e.clientWidth; }));
    if (d.map.l > 900) ok('légende à côté de la ville', d.leg.d - d.map.g <= d.ouest + 1);
    await p.locator('#b_com').scrollIntoViewIfNeeded();
    ok('bas de la colonne accessible', await p.evaluate(() => { const r = document.querySelector('#b_com').getBoundingClientRect(); return r.bottom <= innerHeight + 1 && document.elementFromPoint(r.left + 5, r.top + r.height / 2)?.id === 'b_com'; }));
    await p.click('#b_det');
    ok('détail', await p.locator('#dlg').isVisible());
    await p.click('#dlgx');
    /* les menus sont dans l'en-tête : même place qu'avec le résumé en bas */
    for (const [i, m] of ['reg', 'ru'].entries()) { const r = await menu(m); ok('menu ' + m, r.l > 100 && r.g >= 0 && r.d <= l && JSON.stringify(r) === JSON.stringify(mb[i]), `bas du menu ${Math.round(r.b)} sur ${h}`); }
    await p.click('#m_jour');
    await w();
    await img('journee');
    ok('journée', await p.evaluate(() => { const j = document.querySelector('#jour').getBoundingClientRect(), f = document.querySelector('footer').getBoundingClientRect(), m = document.querySelector('#map').getBoundingClientRect(); return j.right <= f.left + 1 && j.bottom <= innerHeight + 1 && j.top >= m.bottom - 1 && m.height > 150; }), JSON.stringify((await vue()).map));
    await p.click('#jx');
    await w();
    await p.click('#b_pres');
    await w();
    await img('presentation');
    ok('présentation', await p.evaluate(() => { const m = document.querySelector('#map').getBoundingClientRect(), q = document.querySelector('#pres').getBoundingClientRect(); return Math.abs(m.width - innerWidth) < 2 && q.width >= innerWidth - 2 && q.bottom <= innerHeight + 1 && m.height > 150 && document.querySelector('footer').getBoundingClientRect().width === 0; }));
    await p.click('#pquit');
    await w();
    ok('résumé toujours à droite après la présentation', (await vue()).pied.g > 100);
    /* une rue regardée de près reste au centre quand on déplace le résumé */
    const c = () => p.evaluate(() => { const v = __T.map.getCenter(); return [v.lat, v.lng, __T.map.getZoom()]; });
    await p.evaluate(() => { __T.map.setView([48.914, 2.383], 16, { animate: false }); });
    const c0 = await c();
    await p.click('#b_cote');
    await w();
    const c1 = await c(), v = await vue();
    ok('retour en bas', v.pied.h >= v.map.b - 1 && Math.abs(v.map.l - l) < 2);
    ok('vue de près gardée', c1[2] === c0[2] && Math.hypot(c1[0] - c0[0], c1[1] - c0[1]) < 1e-4);
    await p.click('#b_cote');
    await p.setViewportSize({ width: 800, height: 900 });
    await w();
    const e = await vue();
    ok('fenêtre rétrécie : résumé en bas', e.pied.h >= e.map.b - 1 && e.deb <= 0 && !(await visible()));
    await p.setViewportSize({ width: l, height: h });
    await w();
    const el = await vue();
    ok('fenêtre élargie : résumé de nouveau à droite', el.pied.g >= el.map.d - 1 && el.pied.d <= l && el.deb <= 0 && await visible());
    ok('rien dans le navigateur', await p.evaluate(() => localStorage.length + sessionStorage.length === 0));
    await x.close();
  };
  const T = [[1440, 900], [1920, 1080], [1280, 640], [1024, 768], [1000, 950], [900, 1100], [820, 1180], [412, 839, 1], [892, 360, 1]];
  for (let i = 0; i < T.length; i += 4) await Promise.all(T.slice(i, i + 4).map(t => essai(t).catch(e => { ko++; console.log('KO ', t.join('x'), e.message.slice(0, 300)); })));
  await b.close();
  fs.unlinkSync(f);
  console.log(ko ? ko + ' problème(s)' : 'tout est bon');
  process.exit(ko ? 1 : 0);
})();
