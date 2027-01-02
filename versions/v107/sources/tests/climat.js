// CO2 et accidents (v81) : règle d'annonce refaite sans la page, une rue modifiée, aucun texte vide de sens. node climat.js page.html [dossier_images]
require('./etapes.js');
require('./menus.js');
const { chromium } = require('playwright'), path = require('path'), fs = require('fs'), C = require('../climat.js');
const [, , F, O] = process.argv;
(async () => {
  const b = await chromium.launch(), p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
  let ko = 0, n = 0;
  const ok = (t, v, d = '') => (n++, v || ko++, console.log(v ? 'ok ' : 'KO ', t, d)),
    w = async () => { await p.waitForTimeout(200); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 100000 }); };
  p.on('pageerror', e => ok('erreur de page', false, e.message));
  await p.goto('file://' + path.resolve(F)); await w();
  const K = JSON.parse(fs.readFileSync(process.env.DONNEES || path.join(__dirname, '../donnees_page.json'))).climat, D = { t: K.tirages, par: K.parametres.co2 };
  /* consommation : valeurs calculées à la main depuis la fiche du ministère */
  const c50 = C.conso(50); ok('formule à 50 km/h', Math.abs(c50.ess - 28.3 / 4.225) < 1e-9 && Math.abs(c50.die - 26.8 / 4.675) < 1e-9);
  ok('émission de 100 à 400 g/km de 10 à 130 km/h', [10, 30, 50, 90, 130].every(v => C.gkm(v, D.par) > 100 && C.gkm(v, D.par) < 400));
  /* deux tirages identiques : aucun écart */
  const R = { mini: 5, troncons: [0], niv: { bas: { b: .25, w: [1], e: [.5] }, central: { b: .5, w: [1], e: [.5] }, haut: { b: .8, w: [1], e: [.5] } } };
  ok('aucun écart sans changement', C.ecartRisque([C.risque(R, () => 100, () => 100)]).m === 0);
  ok('quatre fois moins de trafic = risque divisé par deux', Math.abs(C.risque(R, () => 100, () => 25).central.apres / 10 - .5) < 1e-9);
  const moy = a => a.reduce((x, y) => x + y, 0) / a.length, net = (a, base) => { const m = moy(a), s = Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / (a.length - 1)); return Math.abs(m) >= s && Math.abs(100 * m / base) >= 1 && a.filter(v => Math.sign(v) === Math.sign(m)).length / a.length >= .8 ? Math.sign(m) : 0; };
  /* depuis la v96, le résumé ne donne que les gains sûrs ; les phrases sont en tête du détail */
  const dit = async () => await p.evaluate(() => { const o = document.querySelector('#dlg').open; show('res'); const t = [...document.querySelectorAll('#pane > .tete, #pane > .hab')].map(e => e.innerText).join('\n'), c = document.querySelector('#pane').innerText; if (!o) document.querySelector('#dlg').close(); return t; });
  const lit = async () => { await w(); return { say: await dit(), res: await p.innerText('#res'), nan: await p.evaluate(() => /NaN|undefined|Infinity/.test(document.body.innerText)) }; };
  const pane = async () => { await p.evaluate(() => { show('cli'); deplier(); }); await p.waitForSelector('#h_clim'); const t = await p.locator('#dlg').innerText(); if (O) await p.locator('#h_clim').scrollIntoViewIfNeeded(); return t; };
  if (D.t) for (const sit of Object.keys(D.t.sit).filter(k => k !== 'chantier')) {
    if (await p.locator(`[data-m=sit]`).count()) { await p.click('[data-m=sit]'); const l = p.locator(`[data-k="sit:${sit}"]`); if (!(await l.count())) { await p.keyboard.press('Escape'); continue; } await l.click(); await w(); }
    for (const c of Object.keys(D.t.sit[sit]).sort((a, b) => (a === 'r') - (b === 'r'))) {
      if (c === 'r') { await p.click('[data-m=sc]'); await p.click('[data-k="sc:0"]'); await w(); }
      await p.click(c === 'r' ? '[data-m=pj]' : '[data-m=sc]'); const l = p.locator(c === 'r' ? '[data-k=rep]' : /^1/.test(c) ? `[data-k="va:${c}"]` : `[data-k="sc:${c}"]`); if (!(await l.count())) { await p.keyboard.press('Escape'); continue; } await l.click();
      const x = D.t.sit[sit][c], d = k => x.map(r => r.co2[k][0] - r.co2.ref[0]), ba = moy(x.map(r => r.co2.ref[1])), nc = net(d('complet'), ba), nf = net(d('fixe'), ba), att = nc < 0 && nf < 0, ra = k => C.ecartRisque(x.map(r => r.acc[k])), bn = A => A.m < 0 && -A.m >= A.sd && -100 * A.m / A.avant >= 1 && A.acc >= .8,
        attA = bn(ra('complet')) && bn(ra('fixe')) && nc <= 0 && nf <= 0, e = await lit();
      ok(`${sit} ${c} : CO2 annoncé seulement si net et sans aucun report`, /de CO2 en moins/.test(e.say) === att, `(attendu ${att})`); ok(`${sit} ${c} : accidents annoncés seulement si net, sans aucun report et sans trafic déplacé`, /accidents corporels évités/.test(e.say) === attA, `(attendu ${attA})`); ok(`${sit} ${c} : résumé, gains sûrs seulement`, /de CO2 par jour/.test(e.res) === att && /accidents corporels par an/.test(e.res) === attA); ok(`${sit} ${c} : la page le dit sinon`, att || attA || /pas de gain certain/.test(e.say)); ok(`${sit} ${c} : textes`, !e.nan);
      const t = await pane(); ok(`${sit} ${c} : détail`, /Part due au vélo/.test(t) && /Sans aucun report/.test(t) && /Méthode, sources et limites/.test(t)); if (O && c === '1') { fs.mkdirSync(O, { recursive: true }); await p.screenshot({ path: O + `/detail_${sit}.png` }); } await p.keyboard.press('Escape');
      if (c === 'r') { await p.click('[data-m=pj]'); await p.click('[data-k=rep]'); await w(); await p.keyboard.press('Escape'); }
    }
  }
  /* une petite rue fermée à la main : le modèle retire des trajets partout, ce n'est pas un gain */
  await p.click('[data-m=sc]'); await p.click('[data-k="sc:0"]'); await w(); await p.click('[data-m=ru]'); await p.fill('#find', 'cites'); await p.click('.hit >> nth=0'); await p.waitForTimeout(300); await p.click('[data-a=ferme]'); await w(); await p.click('#go'); await w();
  ok('rue modifiée : rien annoncé avant le contrôle', !/CO2 en moins/.test(await dit())); await p.evaluate(() => { show('cli'); deplier(); }); await p.waitForFunction(() => /Sans aucun report/.test(document.querySelector('#pane').innerText), null, { timeout: 60000 });
  const tx = (await p.innerText('#pane')).split('CO2 et accidents').at(-1).slice(0, 700), li = tx.match(/Sans aucun report\s+([−+])/); await p.keyboard.press('Escape');
  ok('rue modifiée : annonce conforme au contrôle', li && (li[1] === '−' || !/CO2 en moins/.test(await dit())), tx.replace(/\s+/g, ' ').slice(0, 330));
  /* combinaison calculée en direct, 15 filtres + ligne 15 + République : la baisse sans aucun report doit elle aussi dépasser la marge et 1 % */
  await p.click('[data-m=sc]'); await p.click('[data-k="sc:4"]'); await w(); await p.click('[data-m=pj]'); await p.click('[data-k=l15]'); await w();
  if (!(await p.locator('[data-k=rep]').isVisible())) await p.click('[data-m=pj]'); await p.click('[data-k=rep]'); await w(); await p.keyboard.press('Escape');
  await p.evaluate(() => { show('cli'); deplier(); }); await p.waitForFunction(() => /Sans aucun report/.test(document.querySelector('#pane').innerText), null, { timeout: 60000 });
  const kg = s => { const m = s.match(/([−+]?)([\d\s,]+?)\s*(t|kg)$/); return (m[1] === '−' ? -1 : 1) * parseFloat(m[2].replace(/\s/g, '').replace(',', '.')) * (m[3] === 't' ? 1000 : 1); },
    cel = await p.evaluate(() => [...document.querySelectorAll('#pane tr')].find(r => r.innerText.startsWith('Sans aucun report')).cells[1].innerText.trim()), ba = kg((await p.innerText('#pane')).match(/émettent environ ([\d\s,]+ (?:t|kg)) dans/)[1]),
    [mf, sf] = cel.split('±').map(v => kg(v.trim())); await p.keyboard.press('Escape');
  const say = await dit(); if (O) await p.screenshot({ path: O + '/combinaison.png' });
  ok('combinaison : pas de CO2 annoncé si la baisse sans report est dans la marge', !(mf >= 0 || -mf < sf || -100 * mf / ba < 1) || !/CO2 en moins/.test(say), cel + ' | ' + say.replace(/\s+/g, ' ').slice(0, 330));
  ok('combinaison : aucun chiffre de gain en première page avec un seul tirage', !/CO2 en moins|corporels évités/.test(say) && /baisse possible, mais fragile|pas de gain certain/.test(say));
  if (O) await p.screenshot({ path: O + '/accueil.png' });
  console.log(ko ? `${ko} problème(s)` : 'tout est bon', 'sur', n); await b.close(); process.exit(ko ? 1 : 0);
})().catch(e => { console.log('ARRÊT', e.message.slice(0, 600)); process.exit(1); });
