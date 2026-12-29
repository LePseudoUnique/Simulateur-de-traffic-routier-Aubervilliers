// Vérifie la page : parité Python/JS pour les 3 niveaux, sélecteur, capture. usage: node test_page.js page.html capture.png
const { chromium } = require('playwright');
(async () => {
  const [page_, png] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error' && !/net::|Failed to load/.test(m.text())) errs.push(m.text()); });
  await p.goto('file://' + page_, { waitUntil: 'domcontentloaded' });
  await p.waitForSelector('#niveau_velo_sel', { state: 'attached', timeout: 60000 }); await p.waitForTimeout(4000);
  const st = async () => p.evaluate(() => [document.getElementById('sim_status').textContent, document.getElementById('niveau_velo_sel').value]);
  console.log('init', await st());
  const radios = await p.$$eval('#t1 input[type=radio]', r => r.map(x => x.name + '=' + x.value)); console.log(radios.join(' '));
  for (const sc of [1, 2, 3]) for (const n of ['prudent', 'central', 'optimiste']) {
    await p.evaluate(([sc, n, PRD]) => {
document.querySelector('#t1 input[name=prd][value='+PRD+']').checked=true; document.querySelector('#t1 input[name=sc][value="'+sc+'"]').checked = true;
      const s = document.getElementById('niveau_velo_sel'); s.value = n; s.dispatchEvent(new Event('change', { bubbles: true }));
    }, [sc, n, process.argv[4] || 'peak']);
    console.log('S' + sc, n, (await st())[0]);
    if (sc === 2 && n === 'central') { console.log(await p.evaluate(() => document.getElementById('cstats').innerText)); const e = await p.$('#cstats'); await e.scrollIntoViewIfNeeded(); await p.screenshot({ path: png }); }
  }
  console.log('erreurs', errs); await b.close();
})();
