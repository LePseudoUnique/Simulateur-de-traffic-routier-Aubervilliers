// Écoles (v108) : calque, fiche de chaque école, page « Écoles » des détails. Les chiffres sont refaits hors de la page. usage : node ecoles.js page.html [dossier_images]
require('./etapes.js');
const { chromium, devices } = require('playwright'), path = require('path'), fs = require('fs'), os = require('os'), F = process.argv[2], O = process.argv[3];
let n = 0, ko = 0; const ok = (t, c, d = '') => { n++; if (!c) { ko++; console.log('ÉCHEC', t, d); } };
const src = fs.readFileSync(F, 'utf8'), G = path.join(os.tmpdir(), `eco_${process.pid}.html`);
fs.writeFileSync(G, src.replace('window.__S = S;', () => "window.__S = S;['ESITES','EC','D','C','etatRue','show','deplier','map','draw','ecoleOuvrir','upd'].forEach(k=>Object.defineProperty(window,'$'+k,{get:()=>eval(k)}));"));
const d = JSON.parse(src.match(/<script type="application\/json" id="data">([\s\S]*?)<\/script>/)[1]), dist = (a, b) => Math.hypot((a[0] - b[0]) * 111195, (a[1] - b[1]) * 73100);
const vic = e => d.acc.filter(a => dist(a, [e.la, e.lo]) <= 150), num = s => +s.replace(/\D/g, '');
(async () => {
  const b = await chromium.launch();
  const un = async (q, o) => {
    const p = await (await b.newContext(o)).newPage(), T = q === 'tel'; let err = 0; p.on('pageerror', e => { err++; console.log(q, 'ERREUR', e.message); });
    const pret = async () => { await p.waitForTimeout(150); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy') && document.querySelector('#b_eco'), null, { timeout: 90000 }); await p.waitForTimeout(300); };
    const photo = async t => O && (fs.mkdirSync(O, { recursive: true }), await p.screenshot({ path: `${O}/ecoles_${q}_${t}.png` }));
    const deb = async t => ok(`${q} ${t} : rien ne déborde`, (await p.evaluate(() => document.documentElement.scrollWidth - innerWidth)) <= 0);
    await p.goto('file://' + G); await pret();
    ok(q + ' : pas de repère avant de cocher', !(await p.locator('#map .leaflet-marker-icon path[d^="M13 6.2"]').count()));
    await p.click('#b_eco'); await p.waitForTimeout(400); await photo('calque'); await deb('calque');
    const N = await p.evaluate(() => $ESITES.length); ok(q + ' : un repère par adresse', (await p.locator('#map .leaflet-marker-icon path[d^="M13 6.2"]').count()) === N, N);
    ok(q + ' : toutes les écoles dans la liste', (await p.locator('#ecsel option').count()) === d.ecoles.liste.length + 1);
    const leg = (await p.locator('#la .ov .k b').allInnerTexts()).map(Number); ok(q + ' : la légende fait le total', leg.length === 3 && leg.reduce((a, c) => a + c, 0) === N, leg);
    /* chaque fiche */
    const X = await p.evaluate(() => $D.ecoles.liste.map((e, k) => { $ecoleOuvrir(k); const h = document.querySelector('#card'); return { t: h.innerText, st: $etatRue(e.s.r.i).st, l: h.scrollWidth - h.clientWidth }; }));
    X.forEach((x, k) => {
      const e = d.ecoles.liste[k], V = vic(e), site = X[k];
      ok(`${q} ${e.nom} : nom et adresse`, x.t.includes(e.nom) && x.t.includes(e.adr)); ok(`${q} ${e.nom} : pas de trou`, !/undefined|NaN|\bnull\b|Infinity/.test(x.t)); ok(`${q} ${e.nom} : ne déborde pas`, x.l <= 1, x.l);
      ok(`${q} ${e.nom} : effet dit`, x.t.includes({ calme: 'Moins de trafic', charge: 'Plus de trafic', flou: 'Effet incertain', stable: 'Peu de changement' }[x.st]));
      const m = x.t.match(/(\d+) victimes? d'accidents/); ok(`${q} ${e.nom} : victimes à moins de 150 m`, Math.abs((m ? +m[1] : 0) - V.length) <= (x.t.includes('Au même endroit') ? 6 : 0), `${m && m[1]} / ${V.length}`);
      ok(`${q} ${e.nom} : prudence écrite`, /Nombre à ne pas citer|ordre de grandeur|estimation du modèle/.test(x.t));
    });
    /* choisir, voir une rue, revenir, fermer */
    const k = d.ecoles.liste.findIndex(e => /Eugène Varlin/.test(e.nom)); await p.evaluate(k => $ecoleOuvrir(k), k); await p.waitForTimeout(500); await photo('fiche');
    const vu = await p.evaluate(() => { const m = [...document.querySelectorAll('#map .leaflet-marker-icon svg[width="36"]')][0].getBoundingClientRect(), x = m.x + m.width / 2, y = m.y + m.height / 2, z = document.elementFromPoint(x, y); return !!z && !!z.closest('.leaflet-marker-icon'); }); ok(q + " : le repère de l'école choisie est visible", vu);
    await p.locator('#card .eca .go').first().click(); await p.waitForTimeout(300); const rue = await p.locator('#card h2').innerText(); ok(q + ' : une rue ouvre la fiche de la rue', !/Varlin/.test(rue) && (await p.locator('#card [data-a=ferme]').count()) === 1, rue);
    await p.click('#card [data-ecret]'); await p.waitForTimeout(300); ok(q + ' : retour à la fiche', /Varlin/.test(await p.locator('#card h2').innerText()));
    await p.click('#card .x'); ok(q + ' : fermée', await p.locator('#card').isHidden()); await p.evaluate(() => $draw()); ok(q + ' : reste fermée après un dessin', await p.locator('#card').isHidden());
    /* la page des détails : par plan */
    for (const [nom, etat] of [['12 rues', { sc: 1, prd: 'peak', eq: false }], ['35 filtres', { sc: 2, eq: false }], ['15 filtres en journée', { sc: 2, eq: true, prd: 'offpeak' }], ['ville de départ', { sc: 0, eq: false, prd: 'peak' }]]) {
      await p.evaluate(e => { document.querySelector('#dlg').close(); Object.assign(window.__S, e); if (e.sc !== 1) window.__S.prop = []; $upd(); }, etat); await pret();
      await p.evaluate(() => { $show('eco'); document.querySelector('#pane').scrollTop = 0; }); await p.waitForTimeout(200); await photo('details_' + nom.replace(/\W+/g, '_'));
      const r = await p.evaluate(() => { const x = document.querySelector('#pane'); [...x.querySelectorAll('details')].forEach(z => (z.open = true)); return { tot: +x.querySelector('.ctot b').textContent, parts: [...x.querySelectorAll('.ccases li b')].map(z => +z.textContent), t: x.innerText, noms: new Set([...x.querySelectorAll('table')][0].querySelectorAll('[data-ecf]').length ? [...[...x.querySelectorAll('table')][0].querySelectorAll('[data-ecf]')].map(z => z.textContent) : []).size, l: x.scrollWidth - x.clientWidth, att: $ESITES.map(s => $etatRue(s.r.i).st) }; }), w = `${q} détails, ${nom}`;
      ok(w + ' : les parts font le total', r.parts.reduce((a, c) => a + c, 0) === r.tot, r.parts + ' / ' + r.tot); ok(w + ' : toutes les écoles y sont', r.noms === d.ecoles.liste.length, r.noms); ok(w + ' : pas de trou', !/undefined|NaN|\bnull\b|Infinity/.test(r.t)); ok(w + ' : ne déborde pas', r.l <= 1, r.l);
      if (etat.sc) ok(w + ' : mêmes effets que la carte', ['calme', 'charge', 'flou', 'stable'].every((s, i) => r.att.filter(a => a === s).length === r.parts[i]), r.parts); else ok(w + ' : par niveau au départ', r.parts.length === 3 && r.tot === d.ecoles.liste.length);
    }
    await p.evaluate(() => $show('eco')); await p.evaluate(() => [...document.querySelectorAll('#pane details')].forEach(z => (z.open = true))); const b1 = p.locator('#pane [data-ecf]').first(), nm = await b1.innerText(); await b1.click(); await p.waitForTimeout(400); ok(q + ' : un nom dans les détails ouvre la fiche', !(await p.evaluate(() => document.querySelector('#dlg').open)) && (await p.locator('#card h2').innerText()) === nm, nm);
    await p.evaluate(() => $show('res')); ok(q + " : carte dans L'essentiel", (await p.locator('.tui [data-t=eco]').count()) === 1); ok(q + ' : aucune erreur', !err);
  };
  await Promise.all([un('ordi', { viewport: { width: 1440, height: 900 } }), un('tel', devices['iPhone 13'])]);
  fs.unlinkSync(G); console.log(n, 'contrôles,', ko, 'échec(s)'); await b.close(); process.exit(ko ? 1 : 0);
})().catch(e => { console.log('ARRÊT', e.message); process.exit(1); });
