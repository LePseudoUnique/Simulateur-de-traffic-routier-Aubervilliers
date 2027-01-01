// CO2 absorbé par les arbres possibles (v101) : calcul à la main, totaux refaits hors de la page, réglages, liens, débordements. node carbone.js <page.html> [dossier images]
const { chromium, devices } = require('playwright'), fs = require('fs'), path = require('path'), os = require('os'), C = require('../carbone.js'), H = __dirname + '/../', [, , F0, O] = process.argv;
const P = JSON.parse(fs.readFileSync(H + 'donnees_page.json', 'utf8')), R = P.carbone, F = path.join(os.tmpdir(), 'carb_' + process.pid + '.html'), src = fs.readFileSync(F0, 'utf8');
if (!src.includes('window.__S = S;')) throw Error('repère absent');
fs.writeFileSync(F, src.replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,C,VG,show,draw,run,pane,vgListe,vgRues,vgSom,vgAutres,climat,kgC,deplier});'));
(async () => {
  const b = await chromium.launch(); let ko = 0; const ok = (t, v, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); }, pres = (a, z) => Math.abs(a - z) < 1e-6 * Math.max(1, Math.abs(z));
  /* calcul à la main : 10 arbres de 7 m de houppier */
  const om = 10 * Math.PI * 3.5 ** 2, x = C.bilan(R, 10, om);
  ok('CO2 par an', pres(x.an, om * 0.205 * 3.6667), x.an.toFixed(1)); ok('fourchette à 2 erreurs types', pres(x.bas, om * (0.205 - 0.082) * 3.6667) && pres(x.haut, om * (0.205 + 0.082) * 3.6667));
  ok('bilan sur 50 ans', pres(x.net, x.an * 25 - 1400) && pres(x.netBas, x.bas * 25 - 1730) && pres(x.netHaut, x.haut * 25 - 1200)); ok('aucun arbre : rien', Object.values(C.bilan(R, 0, 0)).every(v => v === 0 || Object.is(v, -0)));
  ok('valeurs datées du fichier de calcul', JSON.stringify(R) === JSON.stringify(JSON.parse(fs.readFileSync(H + '../calcul/carbone_arbres.json', 'utf8'))));
  ok('chaque source a une adresse', [...R.sources, ...R.reperes, R.sol].every(s => /^https:/.test(s.url) && s.titre && s.texte)); ok('fiche de source présente', P.sim.sources_registry.filter(s => s.id_source === 'SRC-V101').length === 1);
  await Promise.all(['ordi', 'tel', 'petit'].map(async Q => {
    const p = await (await b.newContext(Q === 'tel' ? { ...devices['Pixel 7'] } : Q === 'petit' ? { viewport: { width: 360, height: 640 } } : { viewport: { width: 1440, height: 900 } })).newPage();
    p.on('pageerror', e => ok(Q + ' erreur ' + e.message, false));
    const w = () => p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 100000 });
    await p.goto('file://' + path.resolve(F)); await w();
    const lire = () => p.evaluate(() => { show('cli'); deplier(); const e = document.querySelector('#pane'), s = document.querySelector('#h_carb').closest('details'), l = vgListe().libre, v = f => { const r = vgSom(vgRues(l, f)); return [r.n, r.ombre]; }, k = [...s.querySelectorAll('.cat')].some(t => [...t.querySelectorAll('*')].some(z => z.scrollWidth > z.clientWidth + 1 && getComputedStyle(z).overflowX !== 'visible')); return { t: s.innerText, tout: s.textContent, a: v(false), b: v(true), dep: e.scrollWidth - e.clientWidth, coupe: k }; });
    const kg = (x, q = p) => q.evaluate(x => kgC(x), x);
    for (const g of [3, 3.5, 4]) {
      await p.evaluate(g => { VG.garde = g; }, g); const r = await lire(), m = C.bilan(R, ...r.b);
      ok(`${Q} ${g} m : total refait hors de la page`, !r.b[0] || (r.t.includes(await kg(m.an)) && r.t.includes(await kg(m.plante)) && r.t.includes(await kg(m.net))), `${r.b[0]} arbres, ${Math.round(m.an)} kg par an`);
      ok(`${Q} ${g} m : ni trou, ni débordement, ni tableau coupé`, !/undefined|NaN|null|Infinity/.test(r.tout) && r.dep <= 1 && !r.coupe, r.dep);
    }
    await p.evaluate(() => { VG.garde = 3.5; }); let r = await lire();
    ok(Q + ' le texte ne parle pas de compensation', /ne compensent pas le trafic/.test(r.t) && /Comment c'est calculé/.test(r.t)); ok(Q + ' calcul du CO2 du plan inchangé par les arbres', await p.evaluate(() => { const a = JSON.stringify(climat()); VG.file = true; const z = JSON.stringify(climat()); VG.file = false; return a === z; }));
    /* aller et retour entre les deux pages */
    await p.locator('#h_carb').scrollIntoViewIfNeeded(); if (O) await p.screenshot({ path: `${O}/carbone_${Q}.png` });
    await p.locator('.sec:has(#h_carb) [data-det=veg]').click(); ok(Q + ' lien vers « Végétaliser »', await p.evaluate(() => !!document.querySelector('#pane .vgks')));
    await p.evaluate(() => deplier()); await p.locator('#pane [data-det=carb]').click(); await p.waitForTimeout(200);
    ok(Q + ' lien vers le calcul : section ouverte et visible', await p.evaluate(() => { const h = document.querySelector('#h_carb'), a = h.getBoundingClientRect(), z = document.querySelector('#pane').getBoundingClientRect(); return h.closest('details').open && a.top >= z.top - 2 && a.top < z.bottom; }));
    /* filtres seuls : aucune rue ne perd un sens ; puis la ville sans changement */
    for (const [sc, t] of [[4, 'plan avec filtres'], [0, 'ville de départ']]) { await p.evaluate(sc => { __S.sc = sc; __S.prop = []; run(); }, sc); await p.waitForTimeout(200); await w(); r = await lire(); ok(`${Q} ${t} : textes`, !/undefined|NaN|null|Infinity/.test(r.tout) && (r.b[0] === 0 && /Aucun CO2 absorbé n'est compté/.test(r.t)), r.b[0] + ' arbres'); }
  }));
  await b.close(); fs.unlinkSync(F); console.log(ko ? ko + ' KO' : 'tout est bon'); process.exit(ko ? 1 : 0);
})();
