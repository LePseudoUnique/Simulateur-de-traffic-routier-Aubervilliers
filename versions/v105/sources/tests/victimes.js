// Accidents, « Chaque victime » : formes, comptes, ordre de dessin, filtres. node victimes.js page.html images ordi|tel [sombre]
require('./panneau.js');
const { chromium, devices } = require('playwright');
(async () => {
  const [, , F, O, Q = 'ordi', N] = process.argv, b = await chromium.launch(), cs = N ? 'dark' : 'light';
  const x = await b.newContext(Q === 'tel' ? { ...devices['iPhone 13'], colorScheme: cs } : { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, colorScheme: cs }), p = await x.newPage();
  let ko = 0, n = 0; const ok = (t, c, d = '') => { n++; if (!c) { ko++; console.log('ÉCHEC', t, d); } };
  p.on('pageerror', e => ok('erreur de page', 0, e.message));
  /* le code de la page est dans un bloc : on expose les objets à contrôler dans une copie de la page */
  const fs = require('fs'), f = `${require('os').tmpdir()}/victimes_${process.pid}.html`, h = fs.readFileSync(F, 'utf8').replace('window.__S = S;', () => 'window.__S=S;Object.assign(window,{dat,map,D,GRAV,Victime,victimesVues});');
  fs.writeFileSync(f, h); await p.goto('file://' + f);
  await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 200000 });
  if (Q === 'tel') await p.click('#plein');
  await p.click('[data-c]'); await p.click('#pop [data-k=fond]'); await p.click('[data-s=acc]', { force: true });
  const zone = await p.innerText('#leg');
  ok('par zone : phrase inchangée', /tués, .*hospitalisés, .*blessés légers/.test(zone));
  await p.click('#leg details.ac summary'); await p.check('#leg [name=am][value=pts]');
  const lit = () => p.evaluate(() => {
    const v = []; dat.eachLayer(l => l instanceof Victime && v.push(l));
    const id = v.map(l => GRAV.findIndex(g => g.pts === l.options.pts));
    return { id, n: [0, 1, 2].map(i => id.filter(k => k === i).length), att: [0, 1, 2].map(i => victimesVues().filter(r => r[4] === i).length), tout: [0, 1, 2].map(i => D.acc.filter(r => r[4] === i).length),
      ecran: [...document.querySelectorAll('#leg .grav b')].map(e => +e.textContent.replace(/\D/g, '')), deb: document.documentElement.scrollWidth - innerWidth };
  });
  const anim = () => p.getAttribute('[data-s=anim]', 'aria-pressed'), bouton = s => p.click(`[data-s=${s}]`, { force: true });
  ok('voitures animées masquées', await anim() === 'false');
  await bouton('acc'); ok('remises sans les accidents', await anim() === 'true'); await bouton('acc'); ok('masquées à nouveau', await anim() === 'false');
  await bouton('anim'); ok('bouton toujours utilisable', await anim() === 'true'); await bouton('anim');
  await bouton('acc'); ok('coupées à la main : elles le restent', await anim() === 'false'); await bouton('anim'); await bouton('acc');
  if (!await p.isVisible('#leg [name=am][value=pts]')) await p.click('#leg details.ac summary');
  let r = await lit();
  ok('toutes les victimes dessinées', '' + r.n === '' + r.tout, JSON.stringify([r.n, r.tout])); ok('légende = carte', '' + r.ecran === '' + r.n, JSON.stringify(r.ecran));
  ok('les plus graves au-dessus', r.id.every((k, i) => !i || k <= r.id[i - 1])); ok('pas de débordement', r.deb <= 0);
  console.log('tués, hospitalisés, légers :', r.n.join(', '));
  ok('formes dans les cases à cocher', await p.locator('#leg details.ac label svg[viewBox]').count() === 3);
  if (O) { /* les voitures animées sont masquées d'office */
    await p.waitForTimeout(300);
    await p.evaluate(() => { document.getElementById('leg').scrollTop = 0; }); await p.screenshot({ path: `${O}/victimes_${Q}${N ? '_sombre' : ''}.png` });
  }
  // une victime à la fois : l'infobulle et la forme disent la même gravité
  const bulles = await p.evaluate(() => { let m = 0; dat.eachLayer(l => { if (l instanceof Victime && !l.getTooltip().getContent().toLowerCase().includes(`<b>${GRAV.find(g => g.pts === l.options.pts).un}</b>`)) m++; }); return m; });
  ok('infobulles justes', !bulles, bulles);
  await p.uncheck('#leg [data-g="2"]'); r = await lit(); ok('sans blessés légers', r.n[2] === 0 && r.n[0] === r.tout[0] && r.ecran.length === 2, JSON.stringify(r));
  await p.uncheck('#leg [data-md="0"]'); r = await lit(); ok('sans piétons', '' + r.n === '' + r.att && '' + r.ecran === '' + r.n.slice(0, 2), JSON.stringify(r));
  await p.check('#leg [data-md="0"]'); await p.check('#leg [data-g="2"]');
  await p.evaluate(() => { const t = D.acc.find(r => r[4] === 0); map.setView([t[0], t[1]], 16.5, { animate: false }); }); await p.waitForTimeout(500);
  ok('taille normale de près', await p.evaluate(() => { let m = 1; dat.eachLayer(l => { if (l instanceof Victime && l.getRadius() !== l.options.r0) m = 0; }); return m; }));
  await p.evaluate(() => { document.getElementById('leg').scrollTop = 0; });
  if (O) await p.screenshot({ path: `${O}/victimes_${Q}${N ? '_sombre' : ''}_pres.png` });
  await p.check('#leg [name=am][value=grid]'); ok('retour par zone', !(await lit()).id.length && (await p.innerText('#leg')).includes(zone.split('\n').find(t => /victimes de/.test(t))));
  ok('voitures remises par zone', await anim() === 'true');
  console.log(Q, N || 'clair', `${n} contrôles, ${ko} échec(s)`); await b.close(); fs.unlinkSync(f); process.exit(ko ? 1 : 0);
})();
