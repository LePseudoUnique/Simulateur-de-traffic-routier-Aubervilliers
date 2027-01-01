/* Bus en direct, avec le vrai relais (v97). node bus_reel.js page.html dossier_images [minutes]
   À lancer en journée. Compare les bus en direct aux horaires, puis suit chaque bus d'un relevé à l'autre. */
const { chromium } = require('playwright'), fs = require('fs'), http = require('http'), { execFile } = require('child_process');
(async () => {
  const [, , F, O, M = 12] = process.argv, H0 = fs.readFileSync(F, 'utf8'), R = H0.match(/"relais":\s*"([^"]*)"/)[1];
  const H = H0.replace(R, 'http://127.0.0.1:@PORT@').replace('window.__S = S;', 'window.__S = S;window.__B={BM,bListe,bPrevus,bParis,bPoint,bDirect,dvLire,get DV(){return DV},get dec(){return dvDec}};');
  const srv = http.createServer((q, r) => {
    if (q.url === '/api/bus') return execFile('curl', ['-sL', '-m', '40', R], { maxBuffer: 1e7 }, (e, j) => { r.writeHead(e ? 503 : 200, { 'content-type': 'application/json', 'access-control-allow-origin': '*' }); r.end(j); });
    r.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); r.end(H.replace('@PORT@', srv.address().port));
  }).listen(0, '127.0.0.1');
  await new Promise(r => srv.on('listening', r));
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1470, height: 844 }, deviceScaleFactor: 2 });
  p.on('pageerror', e => console.log('KO  erreur', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`);
  await p.waitForFunction(() => window.__B && window.__B.DV && !document.body.classList.contains('busy'), null, { timeout: 90000 });
  await p.click('#m_dir'); await p.waitForTimeout(4000);
  const compte = () => p.evaluate(() => {
    const D = __B.DV, n = Date.now() + __B.dec, t = __B.bParis(n), h = __B.bPrevus(t.j, t.s), v = __B.bListe(), o = {};
    for (const l of new Set([...Object.keys(D.lignes), ...h.map(x => x.p.l)])) o[l] = { direct: v.filter(x => x.vif && x.p.l === l).length, horaires: h.filter(x => x.p.l === l).length, age: D.lignes[l] ? Math.round((n - D.lignes[l].t) / 6e4) : null, annonces: D.lignes[l]?.d?.split(' ').filter(Boolean).length ?? 0, sansDest: v.filter(x => x.vif && x.p.l === l && !x.dest).length };
    return { heure: new Date(n).toLocaleTimeString('fr-FR', { timeZone: 'Europe/Paris' }), o, note: document.querySelector('#bdit')?.innerText };
  });
  const dit = c => { const L = Object.values(c.o).filter(x => x.direct); console.log(c.heure, 'direct', L.reduce((a, x) => a + x.direct, 0), 'pour', L.reduce((a, x) => a + x.horaires, 0), 'prévus |', Object.entries(c.o).map(([l, x]) => `${l}: ${x.direct}/${x.horaires} (${x.age} min, ${x.annonces} arrêts${x.sansDest ? `, ${x.sansDest} sans destination` : ''})`).join('  ')); };
  const c0 = await compte(); dit(c0); console.log(c0.note); await p.screenshot({ path: `${O}/bus_reel.png` });
  /* suivi : place de chaque bus toutes les 5 s */
  const T = new Map(), fin = Date.now() + M * 6e4; let vu = '', dernier = Date.now();
  while (Date.now() < fin) {
    await p.waitForTimeout(5000);
    const e = await p.evaluate(() => ({ c: Object.values(__B.DV.lignes).map(x => x.t).join(), n: Date.now(), v: __B.bListe().filter(v => v.vif).map(v => [v.id, v.p.l, v.p.s, v.m, v.p.a[v.k]]) }));
    if (e.c !== vu) { if (vu) { console.log('nouveau relevé'); dit(await compte()); } vu = e.c; }
    for (const [id, l, s, m] of e.v) { const k = id + '|' + l + '|' + s; T.has(k) || T.set(k, []); T.get(k).push([e.n, m, e.c]); }
    dernier = e.n;
  }
  const V = [], G = []; let suivis = 0;
  for (const [k, a] of T) { if (new Set(a.map(x => x[2])).size > 1) suivis++;
    for (let i = 1; i < a.length; i++) { const d = (a[i][0] - a[i - 1][0]) / 1000; if (d > 9 || (i > 1 && a[i - 1][2] !== a[i - 2][2])) continue; /* le glissement de 2,5 s après un relevé n'est pas une vitesse */ const m = a[i][1] - a[i - 1][1]; (a[i][2] === a[i - 1][2] ? V : G).push([m / d * 3.6, m, k]); } }
  const q = (a, x) => a.length ? Math.round(a[Math.min(a.length - 1, Math.floor(a.length * x))]) : null, v = V.map(x => x[0]).sort((x, y) => x - y), g = G.map(x => x[1]).sort((x, y) => x - y);
  console.log('bus suivis', T.size, 'dont sur plusieurs relevés', suivis);
  console.log('entre relevés, km/h : min', q(v, 0), 'médiane', q(v, .5), '9 sur 10 sous', q(v, .9), 'max', q(v, 1));
  console.log('au changement de relevé, mètres en 5 s : min', q(g, 0), '10 %', q(g, .1), 'médiane', q(g, .5), '90 %', q(g, .9), 'max', q(g, 1), 'reculs de plus de 50 m :', g.filter(x => x < -50).length, 'sur', g.length);
  await p.screenshot({ path: `${O}/bus_reel_fin.png` });
  await b.close(); srv.close();
})().catch(e => { console.log('ARRÊT', e.message); process.exit(1); });
