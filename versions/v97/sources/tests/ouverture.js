// Ouverture (v77) : la page affiche le résultat préparé par depart.js, et ce résultat est exactement celui que la page calcule elle-même. node ouverture.js <page.html> [donnees_page.json moteur.js]
const fs = require('fs'), os = require('os'), path = require('path'), { chromium } = require('playwright');
(async () => {
  const f = path.join(os.tmpdir(), 'ouv_' + process.pid + '.html'), h = fs.readFileSync(process.argv[2], 'utf8').replace('window.__S = S;', 'window.__S = S;window.__T={RESU,REFS,demande,run};');
  fs.writeFileSync(f, h);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1300, height: 850 } });
  let ko = 0;
  const ok = (t, v, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); };
  p.on('pageerror', e => ok('erreur ' + e.message, false));
  const pret = () => p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 200000 });
  const t = Date.now();
  await p.goto('file://' + f);
  await pret();
  const r = await p.evaluate(() => ({ dem: __T.RESU.has(JSON.stringify(__T.demande(__S))), n: __T.RESU.size, ms: __bundle.elapsedMs }));
  ok('la page se sert du résultat préparé', r.dem && r.n === 1 && r.ms === 0, Date.now() - t + ' ms');
  /* on refait le calcul dans la page et on compare toutes les valeurs. Le 16e chiffre peut changer d'un navigateur à l'autre (Math.pow) : tolérance d'un milliardième. */
  await p.evaluate(() => { window.__A = __bundle; __T.RESU.clear(); __T.REFS.clear(); __bundle = null; __T.run(); });
  await p.waitForTimeout(300);
  await pret();
  const c = await p.evaluate(() => {
    let n = 0, max = 0; const ko = [], q = (x, y, k) => { n++; if (Object.is(x, y)) return; const e = typeof x === 'number' && typeof y === 'number' ? Math.abs(x - y) / Math.max(1e-9, Math.abs(x)) : 1; max = Math.max(max, e); if (!(e < 1e-9)) ko.push(k); };
    const d = (x, y, k) => { if (ArrayBuffer.isView(x)) { q(x.length + x.constructor.name, y?.length + y?.constructor.name, k); x.forEach((v, i) => q(v, y[i], k)); } else if (x && typeof x === 'object') for (const z of new Set([...Object.keys(x), ...Object.keys(y || {})])) { if (z !== 'elapsedMs') d(x[z], y?.[z], k + '.' + z); } else q(x, y, k); };
    d(__A, __bundle, '');
    return { n, max, ko: [...new Set(ko)], ms: __bundle.elapsedMs };
  });
  ok('même résultat que le calcul fait par la page', c.ms > 0 && c.n > 10000 && !c.ko.length, JSON.stringify(c));
  await b.close();
  fs.unlinkSync(f);
  console.log(ko ? ko + ' problème(s)' : 'tout est bon');
  process.exit(ko ? 1 : 0);
})();
