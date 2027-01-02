/* page « Solidité des plans » (v103) : lisible sans vocabulaire technique, et les phrases disent les mêmes chiffres que les calculs.
   usage : node solidite.js page.html [dossier_images] */
const { chromium } = require('playwright'), fs = require('fs'), F = process.argv[2], O = process.argv[3]; let n = 0, ko = 0; const ok = (t, c, d = '') => { n++; if (!c) { ko++; console.log('ÉCHEC', t, d); } };
(async () => {
  const b = await chromium.launch();
  await Promise.all([['ordi', { viewport: { width: 1280, height: 900 } }], ['tel', { viewport: { width: 375, height: 760 }, isMobile: true, hasTouch: true }]].map(async ([Q, o]) => {
    const p = await (await b.newContext(o)).newPage(); let err = 0; p.on('pageerror', e => { err++; console.log('ERREUR', e.message); });
    await p.goto('file://' + F); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy') && document.querySelector('#b_det'), null, { timeout: 60000 }); await p.waitForTimeout(400);
    const R = JSON.parse(await p.evaluate(() => document.querySelector('#data').textContent)).robustesse;
    await p.click('#b_det'); const t0 = await p.innerText('#pane'); ok(Q + ' avis de tête en nombre de calculs', new RegExp(`refait ${R.n_combi} fois`).test(t0) && !/combinaisons d'hyp/.test(t0));
    if (Q === 'tel') await p.click('#tabm'); await p.click('#tabs [data-t=sol]'); await p.waitForTimeout(200);
    ok(Q + ' la réponse simple est ouverte', await p.locator('.retenir').isVisible()); if (O) { fs.mkdirSync(O, { recursive: true }); await p.screenshot({ path: `${O}/solidite_${Q}.png` }); }
    await p.click('#b_tout'); await p.waitForTimeout(200); const t = await p.innerText('#pane');
    for (const m of ['combinaison', '8 sur 10', 'Réglage publié', 'jeux d', 'Jamais battu', 'Bonnes notes', 'Extrêmes']) ok(`${Q} sans « ${m} »`, !t.includes(m));
    ok(Q + ' pas de trou', !/undefined|NaN|\bnull\b|Infinity/.test(t)); ok(Q + ' rien ne déborde', await p.evaluate(() => { const x = document.querySelector('#pane'); return x.scrollWidth - x.clientWidth <= 1; }));
    const blocs = await p.locator('.retenir > div').allInnerTexts(); ok(Q + ' un bloc par plan', blocs.length === R.cas.length, blocs.length);
    R.cas.forEach((c, i) => {
      const s = blocs[i].replace(/\u00a0/g, ' ').split('\n').filter(Boolean), k = Math.round((R.combi[c].f.qbas * R.n_combi) / 100);
      ok(`${Q} ${s[0]} : nombre de calculs`, s[2].includes(`${k} calculs sur ${R.n_combi}`), s[2]);
      for (const [q, l] of [['q', s[2]], ['int', s[4]]]) { const [x, , y] = R.combi[c].m[q], g = z => { const a = Math.abs(z); return (a < 1 ? a.toFixed(1) : String(Math.round(a))).replace('.', ',').replace(',0', ''); };
        const a = y <= 0 ? `de ${g(y)} à ${g(x)} % de moins` : x >= 0 ? `de ${g(x)} à ${g(y)} % de plus` : `entre ${g(x)} % de moins et ${g(y)} % de plus`; ok(`${Q} ${s[0]} ${q} : même fourchette`, l.includes(a), l + ' / ' + a); }
    });
    const hors = R.cas.filter(c => R.base[c].q[0] < R.combi[c].m.q[0]); ok(Q + ' un chiffre annoncé trop favorable est signalé', /À savoir\./.test(t) === hors.length > 0);
    ok(Q + ' aucune erreur', !err);
  }));
  console.log(n, 'contrôles,', ko, 'échec(s)'); await b.close(); process.exit(ko ? 1 : 0);
})();
