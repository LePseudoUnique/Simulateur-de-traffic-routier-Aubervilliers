// Note de fiabilité (v79) : notes recalculées ici, onglet Comptages, fiche des rues, carte. node fiabilite.js <page.html> [dossier images]
const { chromium, devices } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path'), [, , F0, O] = process.argv;
const F = path.join(os.tmpdir(), 'fia_' + process.pid + '.html');
fs.writeFileSync(F, fs.readFileSync(F0, 'utf8').replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,C,show,noteRue,pick,carte:map});'));
(async () => {
  const b = await chromium.launch(); let ko = 0;
  const ok = (t, v, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); };
  await Promise.all(['ordi', 'tel'].map(async Q => {
    const c = await b.newContext(Q === 'tel' ? { ...devices['Pixel 7'] } : { viewport: { width: 1440, height: 900 } }), p = await c.newPage();
    p.on('pageerror', e => ok(Q + ' erreur ' + e.message, false)); p.on('request', r => /^https?:/.test(r.url()) && !require('./relais_ok.js')(r) && ok(Q + ' requête ' + r.url(), false));
    const pret = () => p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 40000 });
    const img = n => O && p.screenshot({ path: `${O}/${Q}_${n}.png` });
    await p.goto('file://' + path.resolve(F)); await pret();
    const r = await p.evaluate(() => { const N = D.notes, g = (m, c) => Math.sqrt((2 * (m - c) ** 2) / (m + c)); return { n: N.points.length, sans: N.sans, faux: N.points.filter(x => Math.abs(g(x.mod, x.obs) - x.geh) > 0.12 || x.niv !== (x.geh < N.seuil_bonne ? 0 : x.geh < N.seuil_mauvaise ? 1 : 2) && Math.abs(x.geh - 5) > 0.06 && Math.abs(x.geh - 10) > 0.06).map(x => x.id), noms: N.points.filter(x => !C[x.cat].nom.split(' / ').some(n => x.rue.split(' / ').includes(n))).map(x => x.id + ' ' + C[x.cat].nom) }; });
    ok(Q + ' notes recalculées', r.n > 0 && !r.faux.length, r.n + ' points ' + r.faux); ok(Q + ' chaque point est sur sa rue', !r.noms.length && !r.sans.length, r.noms.join(', ') + r.sans);
    await p.evaluate(() => { show('cnt'); deplier(); }); await p.waitForTimeout(200);
    const t = await p.locator('#pane').innerText();
    ok(Q + ' onglet complet', (await p.locator('#pane .note').count()) >= r.n, (await p.locator('#pane .note').count()) + ' notes affichées'); ok(Q + ' texte sans trou', !/undefined|NaN|null/.test(t));
    const l = await p.evaluate(() => { const x = document.querySelector('#pane'); return [x.scrollWidth, x.clientWidth]; }); ok(Q + ' rien ne déborde', l[0] <= l[1] + 1, l.join(' / '));
    await img('onglet'); for (const [i, y] of [900, 2600].entries()) { await p.evaluate(y => (document.querySelector('#pane').scrollTop = y), y); await img('onglet' + (i + 2)); }
    await p.evaluate(() => document.querySelector('#dlg').close());
    const f = await p.evaluate(() => ['Avenue Jean Jaurès', 'Rue Heurtault', 'Rue des Cités'].map(n => noteRue(C.findIndex(c => c.nom === n && (n !== 'Avenue Jean Jaurès' || c.coords.some(x => Math.hypot((x[0] - 48.90865) * 111195, (x[1] - 2.39756) * 73100) < 60)))).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ')));
    ok(Q + ' fiche, comptage réel', /comptage de 2024/.test(f[0]), f[0]); ok(Q + ' fiche, étude', /étude Systra/.test(f[1]), f[1]); ok(Q + ' fiche, rue sans point', f[2] === '');
  }));
  await b.close(); fs.unlinkSync(F); console.log(ko ? ko + ' KO' : 'tout est bon'); process.exit(ko ? 1 : 0);
})();
