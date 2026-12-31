// Place à végétaliser (v95) : listes, totaux recalculés hors de la page, réglages, carte, fiche, débordements. node vegetal.js <page.html> [dossier images]
const { chromium, devices } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path'), vm = require('vm'), [, , F0, O] = process.argv, H = __dirname + '/../';
const F = path.join(os.tmpdir(), 'veg_' + process.pid + '.html'), src = fs.readFileSync(F0, 'utf8');
if (!src.includes('window.__S = S;')) throw Error('repère absent');
fs.writeFileSync(F, src.replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,C,E0,VG,VGE,VEG,show,draw,vgListe,vgRues,vgSom,vgAutres,vgCalc,vgBus,vgDouble,vgPoint,open_});'));
const VEG = vm.runInNewContext(fs.readFileSync(H + 'vegetal.js', 'utf8') + ';VEG'), P = JSON.parse(fs.readFileSync(H + 'donnees_page.json', 'utf8')), X = P.vegetal, R = X.regles;
(async () => {
  const b = await chromium.launch(); let ko = 0; const ok = (t, v, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); };
  /* calcul seul */
  const tous = Object.entries(X.troncons).filter(([, t]) => t.m.length), n = (o, k = 'm2') => tous.reduce((s, [, t]) => { const x = VEG.troncon(R, X.pas, t, o); return s + (k === 'n' ? x.arbres.length : x[k]); }, 0);
  const m = [3, 3.5, 4].map(g => n({ garde: g, file: false })); ok('plus on garde pour rouler, moins on plante', m[0] >= m[1] && m[1] >= m[2], m.map(Math.round).join(' / '));
  ok('remplacer une file ne fait jamais perdre d\'arbre', tous.every(([, t]) => VEG.troncon(R, X.pas, t, { garde: 3.5, file: true }).arbres.length >= VEG.troncon(R, X.pas, t, { garde: 3.5, file: false }).arbres.length), n({ garde: 3.5, file: false }, 'n') + ' puis ' + n({ garde: 3.5, file: true }, 'n'));
  ok('écart entre arbres et distance aux carrefours respectés', tous.every(([, t]) => [false, true].every(file => { const a = VEG.troncon(R, X.pas, t, { garde: 3.5, file }).arbres; return a.every((q, i) => q.p >= R.carrefour - 0.01 && q.p <= t.l - R.carrefour + 0.01 && (!i || q.p - a[i - 1].p >= Math.max(R.ecart_constate, 0) - 0.01)); })));
  ok('au moins un arbre gagné pour gain_mini places', tous.every(([, t]) => { const a = VEG.troncon(R, X.pas, t, { garde: 3.5, file: true }), z = VEG.troncon(R, X.pas, t, { garde: 3.5, file: false }); return !a.places || (a.arbres.length - z.arbres.length) * R.gain_mini >= a.places; }));
  await Promise.all(['ordi', 'tel', 'petit', 'sombre'].map(async Q => {
    const c = await b.newContext(Q === 'tel' ? { ...devices['Pixel 7'] } : Q === 'petit' ? { viewport: { width: 360, height: 640 } } : { viewport: { width: 1440, height: 900 }, colorScheme: Q === 'sombre' ? 'dark' : 'light' }), p = await c.newPage();
    p.on('pageerror', e => ok(Q + ' erreur ' + e.message, false)); p.on('request', r => /^https?:/.test(r.url()) && !require('./relais_ok.js')(r) && ok(Q + ' requête ' + r.url(), false));
    await p.goto('file://' + path.resolve(F)); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 90000 });
    const img = k => O && p.screenshot({ path: `${O}/veg_${Q}_${k}.png` });
    await p.locator('[data-det=veg]').first().click(); await p.waitForTimeout(200); await img('replie'); ok(Q + ' : mise en forme', await p.evaluate(() => getComputedStyle(document.querySelector('.vgks')).display === 'grid' && getComputedStyle(document.querySelector('.vgk')).display === 'grid')); await p.evaluate(() => deplier());
    for (const f of [0, 1]) for (const g of [3, 3.5, 4]) {
      await p.click(`#pane [data-vf="${f}"]`); await p.click(`#pane [data-vg="${g}"]`);
      const r = await p.evaluate(() => { const x = document.querySelector('#pane'), l = vgListe(), T = vgSom(vgRues(l.libre)); return { sw: x.scrollWidth, cw: x.clientWidth, t: x.textContent, l, T, gros: [...x.querySelectorAll('.vgk b')].map(e => +e.textContent.replace(/\D/g, '')), bus: l.libre.map(vgBus) }; });
      const s = r.l.libre.reduce((a, i, k) => { const t = X.troncons[i]; if (!t?.m.length) return a; const x = VEG.troncon(R, X.pas, t, { garde: r.bus[k] ? Math.max(4, g) : g, file: !!f }); return [a[0] + x.arbres.length, a[1] + x.m2]; }, [0, 0]);
      ok(`${Q} file ${f}, ${g} m : total refait hors de la page`, s[0] === r.T.n && Math.abs(s[1] - r.T.m2) < 0.01 && r.gros[f] === s[0], s[0] + ' arbres');
      ok(`${Q} file ${f}, ${g} m : ni trou ni débordement`, !/undefined|NaN|null|Infinity/.test(r.t) && r.sw <= r.cw + 1, r.sw + ' / ' + r.cw);
    }
    await p.click('#pane [data-vg="3.5"]'); await img('onglet');
    const d = await p.evaluate(() => { const { libre, inverse } = vgListe(), dir = i => new Set(E0.flatMap(e => (e[13] === i && !(e[11] & 4096) ? [e[0] + '_' + e[1]] : []))).size; return { a: libre.map(i => [C[i].nom, dir(i)]), b: inverse.map(i => [C[i].nom, dir(i)]) }; });
    ok(Q + ' rues libérées : deux sens dans le réseau d\'origine', d.a.length > 0 && d.a.every(x => x[1] === 2), [...new Set(d.a.map(x => x[0]))].join(', '));
    ok(Q + ' rues inversées : un seul sens', d.b.every(x => x[1] === 1), [...new Set(d.b.map(x => x[0]))].join(', '));
    /* règle posée à la main */
    const q = await p.evaluate(() => { const k0 = __S.rules, i = vgAutres(vgListe().libre)[0], r = (action, scope) => ({ key: C[i].key ?? C[i].id, catIdx: i, nom: C[i].nom, action, direction: 'uv', scope }); __S.rules = [r('oneway', 'street')]; const u = vgListe().libre.includes(i); __S.rules = [r('filter', 'street')]; const v = vgListe().libre.includes(i); __S.rules = k0; return [u, v, C[i].nom]; });
    ok(Q + ' sens unique ajouté à la main : compté. Filtre : non', q[0] && !q[1], q[2]);
    /* arbres dessinés près de leur rue */
    ok(Q + ' arbres placés à moins de 12 m de l\'axe, dans la ville', await p.evaluate(() => Object.keys(D.vegetal.troncons).map(Number).filter(i => D.vegetal.troncons[i].m.length).every(i => vgCalc(i).arbres.every(a => { const m = vgPoint(i, a.p, a.o); return m && Math.abs(a.o) < 12 && C[i].coords.some(z => Math.hypot((z[0] - m[0]) * 111195, (z[1] - m[1]) * 73000) < 300); }))));
    const [dl] = await Promise.all([p.waitForEvent('download'), p.locator('#pane [data-vcsv]').click()]), csv = fs.readFileSync(await dl.path(), 'utf8').trim().split('\n');
    ok(Q + ' CSV : colonnes régulières, sans trou', csv.length > 20 && csv.every(l => l.split(';').length === csv[0].split(';').length) && !/undefined|NaN|null/.test(csv.join()), csv.length - 1 + ' rues');
    await p.evaluate(() => document.querySelectorAll('#pane details').forEach(x => (x.open = true))); ok(Q + ' sources ouvertes : rien ne déborde', await p.evaluate(() => { const x = document.querySelector('#pane'); return x.scrollWidth <= x.clientWidth + 1; }));
    await p.locator('#pane [data-rue]').nth(1).click(); await p.waitForTimeout(900);
    const t = await p.evaluate(() => { const x = [...document.querySelectorAll('h3')].find(e => e.textContent === 'Végétaliser'); x?.scrollIntoView(); return x?.parentElement.innerText || ''; }); ok(Q + ' fiche de rue', /m de large/.test(t) && !/undefined|NaN/.test(t)); await img('fiche');
    await p.evaluate(() => { __S.lens = 'vert'; draw(); }); await p.waitForTimeout(300); await img('carte');
  }));
  await b.close(); fs.unlinkSync(F); console.log(ko ? ko + ' KO' : 'tout est bon'); process.exit(ko ? 1 : 0);
})();
