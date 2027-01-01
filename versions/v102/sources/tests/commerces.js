// En-tête de la page « Commerces » (v100) : les parts additionnent tous les commerces, les chiffres sont ceux du détail, rien ne déborde. usage : node commerces.js page.html [dossier_images]
const { chromium } = require('playwright'), path = require('path'), fs = require('fs'), F = process.argv[2], O = process.argv[3];
let n = 0, ko = 0; const ok = (t, c, d = '') => { n++; if (!c) { ko++; console.log('ÉCHEC', t, d); } };
const CAS = [['sens uniques', { sc: 1 }], ['35 filtres', { sc: 2 }], ['15 filtres en journée', { sc: 2, eq: true, prd: 'offpeak' }], ['ville de départ', { sc: 0 }]];
(async () => {
  const b = await chromium.launch();
  for (const [q, o] of [['ordi', { viewport: { width: 1440, height: 900 } }], ['tel', { viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true }], ['etroit', { viewport: { width: 320, height: 640 }, isMobile: true, hasTouch: true }]]) {
    const p = await (await b.newContext(o)).newPage();
    let err = 0; p.on('pageerror', e => { err++; console.log('ERREUR', e.message); });
    await p.goto('file://' + path.resolve(F));
    const pret = async () => { await p.waitForTimeout(150); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy') && document.querySelector('#b_det'), null, { timeout: 60000 }); await p.waitForTimeout(400); };
    await pret();
    for (const [nom, etat] of CAS) {
      await p.evaluate(() => document.querySelector('#dlg').close());
      await p.evaluate(e => { Object.assign(window.__S, { sc: 1, prd: 'peak', eq: false }, e); }, etat);
      await p.click('#b_meth'); if (q !== 'ordi') await p.click('#tabm'); await p.click('#tabs [data-t=com]'); await p.waitForTimeout(300);
      const r = await p.evaluate(() => { const x = document.querySelector('#pane'), t = x.querySelector('.ctete'); return {
        total: +t.querySelector('.ctot b').textContent, parts: [...t.querySelectorAll('.ccases li')].map(l => +l.querySelector('b').textContent), noms: [...t.querySelectorAll('.ccases span')].map(s => s.textContent),
        etapes: t.querySelectorAll('.cetapes li').length, deborde: x.scrollWidth - x.clientWidth, texte: x.textContent, premier: x.querySelector('.tp').nextElementSibling === t, sections: x.querySelectorAll('.sec').length }; });
      const w = `${q}, ${nom}`;
      ok(w + ' : en-tête en premier', r.premier);
      ok(w + ' : les parts font le total', r.parts.reduce((a, c) => a + c, 0) === r.total, r.parts.join('+') + ' != ' + r.total);
      ok(w + ' : trois temps', r.etapes === 3);
      ok(w + ' : rien ne déborde', r.deborde <= 1, r.deborde);
      ok(w + ' : pas de trou', !/undefined|NaN|\bnull\b|Infinity/.test(r.texte));
      ok(w + ' : le détail reste', r.sections >= 3 && /Pourquoi ne pas chiffrer les ventes/.test(r.texte) && /Quels commerces/.test(r.texte) && /Rue du Moutier/.test(r.texte), r.sections);
      const m = r.texte.match(/(\d+) commerces sur \d+ sont dans une rue plus calme, (\d+) dans une rue plus chargée et (\d+)/);
      if (m) ok(w + ' : mêmes chiffres que le détail', r.parts.slice(0, 3).join() === m.slice(1).join(), r.parts.join() + ' / ' + m.slice(1).join());
      else ok(w + ' : par activité au départ', !r.noms.includes('Rue plus calme'), r.noms.join());
      if (O) { fs.mkdirSync(O, { recursive: true }); await p.screenshot({ path: `${O}/commerces_${q}_${nom.replace(/\W+/g, '_')}.png` }); }
    }
    ok(q + ' : aucune erreur', !err);
  }
  console.log(n, 'contrôles,', ko, 'échec(s)'); await b.close(); process.exit(ko ? 1 : 0);
})();
