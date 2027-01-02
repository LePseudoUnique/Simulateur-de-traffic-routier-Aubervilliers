// Coût des aménagements (v106) : prix refaits à la main, totaux de chaque plan, changements à la main, limites visibles, débordements. node couts.js <page.html> [dossier images]
const { chromium, devices } = require('playwright'), fs = require('fs'), path = require('path'), os = require('os'), C = require('../couts.js'), H = __dirname + '/../', [, , F0, O] = process.argv;
const P = JSON.parse(fs.readFileSync(H + 'donnees_page.json', 'utf8')), R = P.couts, F = path.join(os.tmpdir(), 'cout_' + process.pid + '.html'), src = fs.readFileSync(F0, 'utf8');
if (!src.includes('window.__S = S;')) throw Error('repère absent');
fs.writeFileSync(F, src.replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,C,E0,idx,COUT,coListe,coE,show,run,VA});'));
(async () => {
  const b = await chromium.launch(); let ko = 0; const ok = (t, v, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); }, u = k => C.unitaire(R, k).map(Math.round).join();
  /* à la main : 4 × 99 + 2 × 18 ; 8 × 410 + 6 × 90 + 6 × 30… */
  ok('changement de sens', u('sens') === '432,4000', u('sens')); ok('filtre fixe', u('filtre') === '757,4960', u('filtre')); ok('filtre bus', u('filtre_bus') === '6846,10960', u('filtre_bus')); ok('rue à 20 km/h', u('lent') === '198,2320', u('lent'));
  ok('rien à payer', C.total(R, { sens: [0, 0] }).t.join() === '0,0'); ok('arrondi à deux chiffres', [5184, 96000, 90400, 757].map(C.arrondi).join() === '5200,96000,90000,760');
  ok('chaque prix a une source et une adresse', Object.values(R.prix).every(x => x.s && x.d && /^https:/.test(x.url))); ok('fiche de source présente', P.sim.sources_registry.filter(s => s.id_source === 'SRC-V106').length === 1);
  await Promise.all(['ordi', 'tel', 'petit'].map(async Q => {
    const p = await (await b.newContext(Q === 'tel' ? { ...devices['Pixel 7'] } : Q === 'petit' ? { viewport: { width: 360, height: 640 } } : { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 })).newPage();
    p.on('pageerror', e => ok(Q + ' erreur ' + e.message, false));
    const w = () => p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 100000 });
    await p.goto('file://' + path.resolve(F)); await w();
    const pose = async o => { await p.evaluate(o => { Object.assign(__S, { sc: 1, rep: false, l15: false, eq: false, rules: [], prd: 'peak' }, o); run(); }, o); await p.waitForTimeout(250); await w(); };
    const lire = () => p.evaluate(() => { show('cout'); const e = document.querySelector('#pane'); return { t: e.innerText.replace(/[\u202f\u00a0]/g, ' '), tout: e.textContent, dep: e.scrollWidth - e.clientWidth, L: coListe(), coupe: [...e.querySelectorAll('.cod *,.coc *,.cofi *,.cot *')].filter(z => z.scrollWidth > z.clientWidth + 1 && getComputedStyle(z).display !== 'inline' && !z.matches('.cob,i')).length }; });
    const photo = async n => { if (!O) return; fs.mkdirSync(O, { recursive: true }); await p.evaluate(() => { document.querySelector('#pane').scrollTop = 0; }); await p.screenshot({ path: `${O}/couts_${Q}_${n}.png` }); };
    for (const [nom, o, att] of [['sens uniques', {}, null], ['35 filtres', { sc: 2 }, { filtre: [31, 31], filtre_bus: [4, 4], double: [3, 3] }], ['15 filtres', { sc: 2, eq: true }, { filtre: [13, 13], filtre_bus: [2, 2], double: [1, 1] }], ['filtres et 20 km/h', { sc: 3 }, null], ['projet République et ligne 15', { rep: true, l15: true }, null]]) {
      await pose(o); const r = await lire(), m = C.total(R, r.L.Q), e = await p.evaluate(x => x.map(coE), m.t), n = s => s.replace(/[\u202f\u00a0]/g, ' ');
      ok(`${Q} ${nom} : total affiché`, r.t.includes(`${n(e[0])} à ${n(e[1])} €`), `${e.join(' à ')} ${JSON.stringify(r.L.Q)}`);
      if (att) ok(`${Q} ${nom} : aménagements du plan`, Object.entries(att).every(([k, v]) => r.L.Q[k].join() === v.join()));
      if (nom === 'sens uniques') ok(`${Q} ${nom} : rues du plan`, r.L.Q.sens[0] >= 12 && r.L.Q.sens[0] <= r.L.Q.sens[1]);
      if (o.rep) ok(Q + ' projet République : dit non chiffré', /avenue de la République. Son coût n'a pas été trouvé/.test(r.t) && /ligne 15/.test(r.t));
      ok(`${Q} ${nom} : limites visibles sans rien ouvrir`, /pas un devis/.test(r.t) && /Ce qu'il ne comprend pas/.test(r.t) && /Les limites à connaître/.test(r.t) && /Le bas est sans doute trop optimiste/.test(r.t));
      ok(`${Q} ${nom} : ni trou, ni débordement`, !/undefined|NaN|null|Infinity/.test(r.tout) && r.dep <= 1 && !r.coupe, `${r.dep} ${r.coupe}`);
      await photo(nom.replace(/\W+/g, '_'));
    }
    if (src.includes('SITS.date')) { const s0 = await p.evaluate(() => [__S.sit, __S.mois]); await pose({ sit: 'date', mois: '2027-02' }); const r = await lire(); ok(Q + ' travaux datés : dits hors du total', /Les travaux datés\. Ces chantiers ont leur propre budget/.test(r.t) && r.L.Q.sens[0] > 0); await pose({ sit: s0[0], mois: s0[1] }); }
    await pose({ sc: 0 }); let r = await lire(); ok(Q + ' ville de départ : rien à payer', /Aucun aménagement à payer/.test(r.t) && !/devis/.test(r.t));
    /* une seule rue changée à la main */
    for (const [a, k] of [['oneway', 'sens'], ['calm20', 'lent'], ['filter', 'filtre'], ['ferme', null]]) {
      await p.evaluate(a => { const i = C.findIndex((c, i) => E0.some(e => e[13] === i) && c.nom), c = C[i]; __S.rules = [{ key: Object.keys(idx).find(k => idx[k] === i), nom: c.nom, scope: 'street', action: a }]; __S.sc = 0; }, a);
      r = await lire(); ok(`${Q} rue ${a}`, k ? (k === 'filtre' ? r.L.Q.filtre[1] + r.L.Q.filtre_bus[1] === 1 : r.L.Q[k][0] === 1) : r.L.ferme === 1 && /fermée/.test(r.t), JSON.stringify(r.L));
    }
  }));
  await b.close(); fs.unlinkSync(F); console.log(ko ? ko + ' KO' : 'tout est bon'); process.exit(ko ? 1 : 0);
})();
