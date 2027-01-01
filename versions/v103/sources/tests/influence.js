// Influence des sources (v94) : classement, fiches, onglet Résultats, chiffres recalculés. node influence.js <page.html> [dossier images]
const { chromium, devices } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path'), [, , F0, O] = process.argv;
const F = path.join(os.tmpdir(), 'inf_' + process.pid + '.html');
fs.writeFileSync(F, fs.readFileSync(F0, 'utf8').replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,show,infSrc,infCas});'));
(async () => {
  const b = await chromium.launch(); let ko = 0;
  const ok = (t, v, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); };
  await Promise.all(['ordi', 'tel', 'petit', 'sombre'].map(async Q => {
    const c = await b.newContext(Q === 'tel' ? { ...devices['Pixel 7'] } : Q === 'petit' ? { viewport: { width: 360, height: 640 } } : { viewport: { width: 1440, height: 900 }, colorScheme: Q === 'sombre' ? 'dark' : 'light' }), p = await c.newPage();
    p.on('pageerror', e => ok(Q + ' erreur ' + e.message, false)); p.on('request', r => /^https?:/.test(r.url()) && !require('./relais_ok.js')(r) && ok(Q + ' requête ' + r.url(), false));
    const pret = () => p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 60000 }), img = n => O && p.screenshot({ path: `${O}/inf_${Q}_${n}.png` });
    await p.goto('file://' + path.resolve(F)); await pret(); await p.click('#b_meth'); await p.evaluate(() => deplier()); await p.waitForTimeout(200);
    const I = await p.evaluate(() => ({ n: D.sim.sources_registry.length, roles: Object.keys(D.influence.roles).length, tr: Math.max(...D.influence.essais.map(z => z.tr)), h: D.influence.hasard }));
    ok(Q + ' une fiche et une étiquette par source', (await p.locator('#pane details[id^=s_]').count()) === I.n && (await p.locator('#pane summary .infl').count()) === I.n && I.roles === I.n, I.n);
    for (const m of ['tr', 'q', 'int']) {
      await p.click(`[data-im=${m}]`);
      const r = await p.evaluate(() => [...document.querySelectorAll('#pane .infb')].flatMap(x => [...x.querySelectorAll('.b')].map(e => parseFloat(e.style.width))));
      ok(`${Q} ${m} : barres triées, la plus longue à 100`, r.length > 10 && Math.abs(r[0] - 100) < 0.01 && r.every((x, i) => !i || x <= r[i - 1] + 1e-9), r.length + ' barres');
      const t = await p.locator('#pane').innerText(); ok(`${Q} ${m} : texte sans trou`, !/undefined|NaN|null|Infinity/.test(t)); await img(m);
      const l = await p.evaluate(() => { const x = document.querySelector('#pane'); return [x.scrollWidth, x.clientWidth]; }); ok(`${Q} ${m} : rien ne déborde`, l[0] <= l[1] + 1, l.join(' / '));
    }
    await p.click('[data-im=tr]'); await p.evaluate(() => { document.querySelectorAll('#pane details').forEach(x => (x.open = true)); });
    const g = await p.evaluate(() => { const x = document.querySelector('#pane'); return [x.scrollWidth, x.clientWidth, x.innerText]; }); ok(Q + ' fiches ouvertes : rien ne déborde, pas de trou', g[0] <= g[1] + 1 && !/undefined|NaN|null/.test(g[2]), g.slice(0, 2).join(' / '));
    ok(Q + ' chaque source testée montre ses essais', await p.evaluate(() => D.sim.sources_registry.every(r => (D.influence.roles[r.id_source].role === 'mesure') === !!document.querySelector('#s_' + r.id_source + ' table'))));
    await p.evaluate(() => document.querySelector('#s_SRC-18').scrollIntoView()); await img('fiche');
    await p.click('[data-f=OFFICIEL_OBSERVE]'); ok(Q + ' filtre', (await p.locator('#pane details[id^=s_]').count()) === (await p.evaluate(() => D.sim.sources_registry.filter(r => r.statut === 'OFFICIEL_OBSERVE').length)));
    await p.evaluate(() => { show('ctl'); deplier(); }); await p.waitForTimeout(200); const cas = await p.evaluate(() => infCas()), h = p.locator('#pane h2', { hasText: 'De quoi dépend ce résultat' });
    ok(Q + ' résultats : ce qui compte pour le plan affiché', (await h.count()) === 1, 'plan ' + cas); await h.scrollIntoViewIfNeeded(); await img('resultats');
    await p.locator('#pane [data-t=src]').click(); ok(Q + ' lien vers les sources', (await p.locator('[data-im=tr]').count()) === 1);
  }));
  await b.close(); fs.unlinkSync(F); console.log(ko ? ko + ' KO' : 'tout est bon'); process.exit(ko ? 1 : 0);
})();
