// Accidents, « Par zone » : chaque victime dans une seule zone, aucun cercle ne se chevauche à aucun zoom. node zones.js page.html images ordi|tel
require('./panneau.js');
const { chromium, devices } = require('playwright'), fs = require('fs');
(async () => {
  const [, , F, O, Q = 'ordi'] = process.argv, b = await chromium.launch();
  const x = await b.newContext(Q === 'tel' ? { ...devices['iPhone 13'] } : { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 }), p = await x.newPage();
  let ko = 0, n = 0; const ok = (t, c, d = '') => { n++; if (!c) { ko++; console.log('ÉCHEC', t, d); } };
  p.on('pageerror', e => ok('erreur de page', 0, e.message));
  const f = `${require('os').tmpdir()}/zones_${process.pid}.html`;
  fs.writeFileSync(f, fs.readFileSync(F, 'utf8').replace('window.__S = S;', () => 'window.__S=S;Object.assign(window,{dat,map,D,A,Zone,ZONE,zones,draw});')); await p.goto('file://' + f);
  await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 200000 });
  if (Q === 'tel') await p.click('#plein');
  await p.click('[data-c]'); await p.click('#pop [data-k=fond]'); await p.click('[data-s=anim]', { force: true }); await p.click('[data-s=acc]', { force: true });
  const lire = () => p.evaluate(() => {
    const l = []; dat.eachLayer(o => o instanceof Zone && l.push(o)); let ch = 0;
    l.forEach((a, i) => l.slice(0, i).forEach(c => { if (map.latLngToLayerPoint(a.getLatLng()).distanceTo(map.latLngToLayerPoint(c.getLatLng())) < a.getRadius() + c.getRadius()) ch++; }));
    const som = v => [0, 1, 2].map(i => v.reduce((t, o) => t + o.n[i], 0)), z = zones();
    return { ch, nb: l.length, carte: som(l.map(o => o.options.z)), retenu: som(z.filter(o => o.s >= A.min)), tout: som(z), vrai: [0, 1, 2].map(i => D.acc.filter(r => A.g[i] && r[4] === i && r[2] >= A.y0 && r[2] <= A.y1).length) };
  });
  const suivi = [];
  for (const [y0, y1, min] of [[2017, 2025, 20], [2017, 2025, 1], [2017, 2025, 30], [2020, 2022, 5]]) {
    await p.evaluate(([a, c, m]) => { A.y0 = a; A.y1 = c; A.min = m; }, [y0, y1, min]);
    for (const zo of [12.5, 13, 13.5, 14, 15, 16, 17, 18]) {
      await p.evaluate(z => { map.setView([48.9135, 2.3835], z, { animate: false }); draw(); }, zo);
      const r = await lire(), q = `${y0}-${y1} min ${min} zoom ${zo}`;
      ok('aucun chevauchement ' + q, r.ch === 0, r.ch); ok('chaque victime une fois ' + q, '' + r.tout === '' + r.vrai, JSON.stringify(r)); ok('aucune victime perdue en réunissant ' + q, '' + r.carte === '' + r.retenu, JSON.stringify(r));
      if (min === 20) suivi.push(`${zo}:${r.nb}`);
    }
  }
  await p.evaluate(() => { A.y0 = 2017; A.y1 = 2025; A.min = 20; });
  const q4 = await p.evaluate(() => { const z = zones()[0], d = D.acc.filter(r => !r[4] && map.distance([r[0], r[1]], z.c) < 150); return { n: z.n, nom: z.nom, autour: d.length }; });
  ok('zone la plus grave : tous les tués proches sont dedans', q4.n[0] === q4.autour, JSON.stringify(q4)); console.log('zone la plus grave', JSON.stringify(q4), '; cercles par zoom', suivi.join(' '));
  for (const [nom, la, lo, zo] of [['ville', 48.9135, 2.3835, Q === 'tel' ? 12.75 : 13.5], ['quatre_chemins', 48.904, 2.3915, 16]]) {
    await p.evaluate(v => { map.setView([v[1], v[2]], v[3], { animate: false }); draw(); }, [nom, la, lo, zo]); await p.waitForTimeout(400);
    if (O) await p.screenshot({ path: `${O}/zones_${Q}_${nom}.png` });
  }
  console.log(Q, `${n} contrôles, ${ko} échec(s)`); await b.close(); fs.unlinkSync(f); process.exit(ko ? 1 : 0);
})();
