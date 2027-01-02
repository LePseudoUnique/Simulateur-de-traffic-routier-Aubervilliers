/* Bus en direct (v90). node direct.js page.html [dossier_images]
   Le relais est imité ici : aucun appel réel. */
const { chromium, devices } = require('playwright'), fs = require('fs'), http = require('http');
(async () => {
  const [, , F, O] = process.argv, H = fs.readFileSync(F, 'utf8').replace('window.__S = S;', 'window.__S = S;window.__D={get DF(){return DF},get DV(){return DV},dvRue,dvTT,TR,E0,C,couleur,B:()=>B,BD,choose:i=>{S.sel=i;card()},trajet:(a,b)=>{TR.ouvert=true;TR.ong="traj";TR.a=a;TR.b=b;repHtml()}};');
  const avec = a => H.replace(/"relais":\s*"[^"]*"/, `"relais":"${a}"`);
  const D = JSON.parse(H.match(/id="data">([\s\S]*?)<\/script>/)[1]), BD = D.busDirect;
  let ko = 0, mode = 'ok', n = 0;
  const ok = (t, v, d = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, d); };
  /* bus : temps de nuit + 5 s par arrêt + k fois le retard habituel de pointe, réparti selon la longueur */
  const faux = (k, age = 60000) => {
    const l = {}, t = Date.now() - age;
    for (const [g, x, y, m] of BD.paires) { const r = BD.lignes[g], q = g.split('/')[0]; ((l[q] ||= { t, pass: 50, p: {} }).p)[x + '-' + y] = [((r.nuit + 5 * r.k + k * r.peak) * m) / r.m, 2]; }
    return { format: 1, lignes: l, heures: [6, 22], appels: 5, max: 980, tomtom: false, maintenant: Date.now() };
  };
  const url0 = () => `http://127.0.0.1:${srv.address().port}/macros/s/x/exec`;
  const srv = http.createServer((q, r) => {
    /* comme Apps Script : une redirection vers une adresse à usage unique, lisible depuis n'importe quelle page */
    if (q.url === '/macros/s/x/exec') return r.writeHead(302, { location: `http://localhost:${srv.address().port}/api/bus`, 'access-control-allow-origin': '*' }).end();
    if (q.url === '/api/bus') { n++; if (mode === 'panne') return r.writeHead(503).end('{}'); r.writeHead(200, { 'content-type': 'application/json', 'access-control-allow-origin': '*' }); return r.end(JSON.stringify(mode === 'nuit' ? { ...faux(1), lignes: {} } : faux(+mode || 1, mode === 'vieux' ? 40 * 60000 : 60000))); }
    r.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); r.end(avec(url0()));
  }).listen(0, '127.0.0.1');
  await new Promise(r => srv.on('listening', r));
  const url = `http://127.0.0.1:${srv.address().port}/`, b = await chromium.launch();
  const ouvrir = async (u, o) => {
    const x = await b.newContext(o), p = await x.newPage(), ext = [];
    p.on('pageerror', e => ok('erreur ' + e.message, false));
    p.on('request', q => /^http/.test(q.url()) && !q.url().startsWith(url) && !/api\/bus$/.test(q.url()) && ext.push(q.url()));
    await p.goto(u);
    await p.waitForTimeout(500);
    await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 200000 });
    await p.waitForTimeout(400);
    return Object.assign(p, { ext });
  };
  const un = async (m, f, o = { viewport: { width: 1366, height: 820 } }) => { mode = m; const p = await ouvrir(url, o); await f(p); await p.context().close(); };

  fs.writeFileSync('/tmp/direct_' + process.pid + '.html', avec(''));
  const p0 = await ouvrir('file:///tmp/direct_' + process.pid + '.html', { viewport: { width: 1366, height: 820 } });
  ok('sans relais : le bouton reste, rien ne sort', (await p0.evaluate(() => !m_dir.hidden && !__D.DF)) && !p0.ext.length && n === 0);
  await p0.context().close();
  fs.writeFileSync('/tmp/direct_' + process.pid + '.html', avec(url0()));
  const p1 = await ouvrir('file:///tmp/direct_' + process.pid + '.html', { viewport: { width: 1366, height: 820 } });
  ok('fichier ouvert depuis l’appareil : le relais est lu', await p1.evaluate(() => !!__D.DF && !m_dir.hidden));
  await p1.context().close(); fs.unlinkSync('/tmp/direct_' + process.pid + '.html');

  await un('1', async p => {
    const r = await p.evaluate(() => { const i = [...__D.DF.f.keys()][0]; return { part: __D.DF.part, n: __D.DF.n, t: m_dir.textContent, f: [...__D.DF.f.values()].map(v => +v.toFixed(3)) }; });
    ok('bus comme d’habitude : coefficient 1', Math.abs(r.part - 1) < 0.01 && r.f.every(v => Math.abs(v - 1) < 0.02), JSON.stringify({ ...r, f: r.f.length }));
    ok('le modèle ne change pas', await p.evaluate(() => __D.dvTT(Array.from(__D.B().refS0.tt)).every((t, e) => Math.abs(t - __D.B().refS0.tt[e]) < 0.02 * Math.max(1, Math.min(t, 1e4)))));
  });
  await un('0.5', async p => {
    const avant = await p.evaluate(() => say.textContent);
    const r = await p.evaluate(() => { const i = __D.C.findIndex((c, i) => c._t && __D.dvRue(i) && __D.dvRue(i).t0 - __D.dvRue(i).v > 5), x = __D.dvRue(i); __D.choose(i); return { i, d: Math.abs(x.t - (x.v + (x.t0 - x.v) * 0.5)), carte: !!document.querySelector('.dirb') }; });
    ok('moitié du retard : moitié de l’attente', r.d < 0.3, JSON.stringify(r));
    ok('fiche de rue', r.carte);
    await p.evaluate(() => __D.couleur('busd')); await p.waitForTimeout(500);
    const l = await p.evaluate(() => ({ lens: __S.lens, leg: document.body.innerText.includes('vus par les bus'), n: document.querySelectorAll('#map path').length, say: say.textContent }));
    ok('voitures animées masquées puis remises', await p.evaluate(async () => { const a = !__S.sur.anim; __D.couleur('fond'); await new Promise(r => setTimeout(r, 300)); const b = __S.sur.anim; __D.couleur('busd'); await new Promise(r => setTimeout(r, 300)); return a && b && !__S.sur.anim; }));
    ok('carte et légende', l.lens === 'busd' && l.leg, JSON.stringify({ ...l, say: 0 }));
    ok('le résultat du plan n’a pas bougé', l.say === avant);
    if (O) await p.screenshot({ path: O + '/direct_ordi.png' });
  });
  for (const m of ['panne', 'nuit', 'vieux']) await un(m, async p => {
    await p.evaluate(() => __D.couleur('busd')); await p.waitForTimeout(300);
    const t = await p.evaluate(() => document.body.innerText);
    ok(m, m === 'panne' ? t.includes('ne répondent pas') : t.includes('Pas assez de bus'), (await p.evaluate(() => !__D.DF)) + '');
  });
  for (const [nom, o] of [['Pixel 7', devices['Pixel 7']], ['360 px', { viewport: { width: 360, height: 640 }, isMobile: true, hasTouch: true }]]) await un('0.5', async p => {
    const v = await p.evaluate(() => [...document.querySelectorAll('#m_dir,#n_dir')].filter(e => e.offsetWidth).map(e => { const r = e.getBoundingClientRect(); return [e.id, r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight, document.documentElement.scrollWidth - innerWidth]; }));
    ok(nom + ' : un bouton visible, rien ne dépasse', v.length === 1 && v[0][1] && v[0][2] <= 0, JSON.stringify(v));
    if (O) await p.screenshot({ path: `${O}/direct_${nom.replace(' ', '')}_a.png` });
    if (v[0]) await p.click('#' + v[0][0]); await p.waitForTimeout(500);
    ok(nom + ' : bus sur la carte', await p.evaluate(() => __S.lens === 'bus'));
    if (O) await p.screenshot({ path: `${O}/direct_${nom.replace(' ', '')}_b.png` });
  }, o);
  await b.close(); srv.close();
  console.log(ko ? ko + ' problème(s)' : 'tout est bon');
  process.exit(ko ? 1 : 0);
})();
