/* Bus animés (v97). node bus.js page.html [dossier_images]
   Le relais est imité ici : aucun appel réel. L'heure de la page est déplacée. */
const { chromium, devices } = require('playwright'), fs = require('fs'), http = require('http');
(async () => {
  const [, , F, O] = process.argv, H = fs.readFileSync(F, 'utf8').replace('window.__S = S;', 'window.__S = S;window.__B={BU,BM,BP,BXY,bListe,bPrevus,bParis,bPoint,bJour,bDirect,bChaines,dvLire,couleur,get DV(){return DV},map,choisir:(s)=>{S.sc=s}};');
  const B = JSON.parse(H.match(/id="data">([\s\S]*?)<\/script>/)[1]).busAnimes;
  let ko = 0, rep = null;
  const ok = (t, v, d = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, d); };
  const srv = http.createServer((q, r) => {
    if (q.url === '/api/bus') { const j = rep && rep(); r.writeHead(j ? 200 : 503, { 'content-type': 'application/json', 'access-control-allow-origin': '*' }); return r.end(JSON.stringify(j || {})); }
    r.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); r.end(H.replace(/"relais":\s*"[^"]*"/, `"relais":"http://127.0.0.1:${srv.address().port}"`));
  }).listen(0, '127.0.0.1');
  await new Promise(r => srv.on('listening', r));
  const b = await chromium.launch();
  let dec = 0;
  /* départs annoncés, fabriqués avec les horaires et un retard connu */
  const annonces = (t, lignes, retard, complet = true) => {
    const l = {}, q = Math.round((t - Date.parse(B.du + 'T00:00:00+01:00')) / 1000), j = Math.floor(q / 86400), s = q - j * 86400;
    for (const n of lignes) {
      const D = {};
      let nb = 0;
      for (const p of B.trajets) if (p.l === n) for (const [h, r, g] of p.h) {
        if (Math.floor(parseInt(B.jeux[g], 16) / 2 ** j) % 2 === 0) continue;
        let x = h * 60 + retard; p.a.forEach((a, i) => { if (i === p.a.length - 1) return; /* comme en vrai : rien n'est annoncé au terminus */ if (i) x += parseInt(p.p[r][i - 1], 36) * 60; const y = x + i * 7 - s; if (y > -60 && y < 3600) { (D[a] ||= []).push(y); nb++; } });
      }
      l[n] = { t, pass: nb, p: {}, ...(complet ? { d: Object.entries(D).map(([a, v]) => a + ':' + v.sort((a, b) => a - b).join()).join(' ') } : {}) };
    }
    return { format: 1, lignes: l, heures: [7, 24], appels: 1, max: 1960, tomtom: false, maintenant: t };
  };
  const ouvrir = async (heure, o = { viewport: { width: 1470, height: 844 } }) => {
    dec = Date.parse(heure) - Date.now();
    const x = await b.newContext(o), p = await x.newPage();
    p.on('pageerror', e => ok('erreur ' + e.message, false));
    await p.addInitScript(d => { const n = Date.now; Date.now = () => n() + d; }, dec);
    await p.goto(`http://127.0.0.1:${srv.address().port}/`);
    await p.waitForFunction(() => window.__B && !document.body.classList.contains('busy'), null, { timeout: 40000 });
    return p;
  };
  const vue = p => p.evaluate(() => ({ n: __B.BM.v.length, vif: __B.BM.v.filter(v => v.vif).length, l: [...new Set(__B.BM.v.map(v => v.p.l))], dit: document.querySelector('#bdit')?.innerText, note: document.querySelector('#bnote')?.innerText }));
  const image = (p, n) => O && p.screenshot({ path: `${O}/bus_${n}.png` });
  const clic = p => p.evaluate(() => [...document.querySelectorAll('#m_dir,#n_dir')].find(e => e.offsetWidth).click());

  /* 1. le cas signalé : 1 h 14, le relais n'a plus rien */
  rep = () => ({ format: 1, lignes: {}, heures: [7, 24], appels: 0, max: 1960, maintenant: Date.now() + dec });
  let p = await ouvrir('2026-12-31T01:14:00+01:00');
  const say = await p.evaluate(() => document.querySelector('#say').textContent);
  await clic(p); await p.waitForTimeout(1200);
  let v = await vue(p);
  ok('1 h 14 : des bus de nuit roulent', v.n > 0 && !v.vif && v.l.every(l => /^N/.test(l) || v.n), JSON.stringify(v));
  ok('la page dit que le direct est arrêté', /Le direct reprend à 7 h/.test(v.note));
  await image(p, 'nuit');
  await clic(p); await p.waitForTimeout(300);
  ok('second clic : retour à la carte d’avant', await p.evaluate(s => __S.lens !== 'bus' && !document.querySelector('#bus') && !document.body.classList.contains('bus') && document.querySelector('#say').textContent === s, say));
  await p.context().close();

  /* 2. heure de pointe, 5 lignes en direct, le reste d'après les horaires */
  const L5 = ['150', '170', '173', '139', '35'], RET = 240;
  rep = () => annonces(Math.round((Date.now() + dec) / 1000) * 1000, L5, RET);
  p = await ouvrir('2027-01-12T08:20:00+01:00');
  await clic(p); await p.waitForTimeout(1500);
  v = await vue(p);
  ok('8 h 20 : bus en direct et bus d’après les horaires', v.vif > 5 && v.n > v.vif, JSON.stringify(v));
  ok('une ligne en direct n’est jamais complétée par les horaires', await p.evaluate(L => __B.BM.v.every(v => v.vif === L.includes(v.p.l)), L5));
  /* le bus retrouvé doit être là où les horaires le mettaient 4 minutes plus tôt (retard fabriqué) */
  const e = await p.evaluate(([L, R]) => {
    const t = __B.bParis(Date.now()), a = __B.bPrevus(t.j, t.s - R).filter(v => L.includes(v.p.l)), d = __B.bListe().filter(v => v.vif), xy = v => __B.bPoint(v.p.s, v.m), E = [];
    for (const v of a) { const [x, y] = xy(v); E.push(Math.min(...d.filter(w => w.p.l === v.p.l).map(w => { const [X, Y] = xy(w); return Math.hypot(X - x, Y - y) * 40075016 / 256 * Math.cos(48.91 * Math.PI / 180); }))); }
    E.sort((p, q) => p - q); return { attendus: a.length, trouves: d.length, median: Math.round(E[E.length >> 1]), p90: Math.round(E[Math.floor(E.length * .9)]) };
  }, [L5, RET]);
  ok('place retrouvée depuis les annonces', Math.abs(e.attendus - e.trouves) <= Math.max(3, e.attendus * .15) && e.median < 120 && e.p90 < 400, JSON.stringify(e));
  /* les bus avancent dans le bon sens, à une vitesse de bus */
  const m = await p.evaluate(async () => { const a = new Map(__B.BM.v.map(v => [v.id, v.m])); const t = performance.now(); await new Promise(r => setTimeout(r, 4000)); const s = (performance.now() - t) / 1000; const d = __B.BM.v.filter(v => a.has(v.id)).map(v => (v.m - a.get(v.id)) / s * 3.6); return { n: d.length, min: Math.min(...d), max: Math.max(...d), moy: d.reduce((x, y) => x + y, 0) / d.length }; });
  ok('ils avancent, sans saut ni recul', m.min >= -0.1 && m.max < 75 && m.moy > 5, JSON.stringify(m));
  /* nouveau relevé : les bus gardent leur numéro, aucun doublon */
  const g = await p.evaluate(async () => { const c = __B.DV, a = new Set(__B.bListe().filter(v => v.vif).map(v => v.id)); await new Promise(r => setTimeout(r, 1500)); await __B.dvLire(); const v = __B.bListe().filter(v => v.vif).map(v => v.id); return { neuf: __B.DV !== c, avant: a.size, gardes: v.filter(i => a.has(i)).length, doublons: v.length - new Set(v).size }; });
  ok('nouveau relevé : les bus gardent leur numéro', g.neuf && g.gardes >= g.avant * .9 && !g.doublons, JSON.stringify(g));
  await image(p, 'pointe');
  await p.click('#blig [data-l="150"]'); await p.waitForTimeout(400);
  ok('une seule ligne', await p.evaluate(() => __B.BM.ligne === '150' && __B.BM.v.filter(v => v.x != null).every(v => v.p.l === '150')));
  const c = await p.evaluate(() => { const r = document.querySelector('#map').getBoundingClientRect(), v = __B.BM.v.find(v => v.x > 380 && v.x < r.width - 80 && v.y > 160 && v.y < r.height - 40 && v.p.l === '150'); return v && [r.left + v.x, r.top + v.y]; });
  await p.mouse.click(...c); await p.waitForTimeout(500);
  ok('bus touché : sa bulle, pas la fiche de rue', await p.evaluate(() => /Prochain arrêt/.test(document.querySelector('.binfo')?.innerText || '') && document.querySelector('#card').hidden), await p.evaluate(() => document.querySelector('.binfo')?.innerText));
  await image(p, 'ligne');
  await p.click('[data-b=rej]'); await p.waitForTimeout(1500);
  v = await vue(p);
  ok('rejouer : tout vient des horaires, l’heure avance', !v.vif && v.n > 10 && (await p.evaluate(() => __B.BM.s > 7 * 3600 + 30)), v.dit);
  await p.evaluate(() => { const c = document.querySelector('#bcur'); c.value = 18 * 3600; c.dispatchEvent(new Event('input')); }); await p.waitForTimeout(300);
  await image(p, 'rejoue');
  ok('curseur : 18 h', await p.evaluate(() => /^18 h/.test(document.querySelector('#bh').innerText)));
  await p.context().close();

  /* 3. relais d'avant la v97 (sans les départs), relais en panne, date hors horaires */
  rep = () => annonces(Date.now() + dec, L5, 0, false);
  p = await ouvrir('2027-01-12T08:20:00+01:00'); await clic(p); await p.waitForTimeout(800); v = await vue(p);
  ok('ancien relais : tout d’après les horaires, et c’est dit', v.n > 20 && !v.vif && /ne donne pas encore/.test(v.note), JSON.stringify(v)); await p.context().close();
  rep = () => null;
  p = await ouvrir('2027-03-10T17:30:00+01:00'); await clic(p); await p.waitForTimeout(800); v = await vue(p);
  ok('relais en panne et date inconnue : horaires types, et c’est dit', v.n > 20 && /ne répond pas/.test(v.note) && /Horaires types/.test(v.note), JSON.stringify(v)); await p.context().close();
  /* un appareil réglé sur un autre fuseau voit la même chose */
  p = await ouvrir('2027-01-12T08:20:00+01:00', { viewport: { width: 1366, height: 820 }, timezoneId: 'America/New_York' });
  ok('autre fuseau horaire', await p.evaluate(() => { const t = __B.bParis(Date.now()); return Math.floor(t.s / 60) === 500 || Math.floor(t.s / 60) === 501; })); await p.context().close();

  /* 4. téléphones */
  rep = () => annonces(Date.now() + dec, L5, RET);
  for (const [n, o] of [['pixel', devices['Pixel 7']], ['360', { viewport: { width: 360, height: 640 }, isMobile: true, hasTouch: true }]]) {
    p = await ouvrir('2027-01-12T08:20:00+01:00', o); await clic(p); await p.waitForTimeout(900);
    const z = await p.evaluate(() => { const r = document.querySelector('#leg').getBoundingClientRect(), m = document.querySelector('#map').getBoundingClientRect(); return { dedans: r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight + 1, libre: Math.round(r.top - m.top), ville: (() => { const c = document.querySelector('#map').getBoundingClientRect(), q = __B.map.latLngToContainerPoint([48.9005, 2.385]); return c.top + q.y < r.top + 20; })(), l: document.documentElement.scrollWidth - innerWidth, n: __B.BM.v.length }; });
    ok(n + ' : panneau dans l’écran, carte visible', z.dedans && z.ville && z.libre > 220 && z.l <= 0 && z.n > 20, JSON.stringify(z)); await image(p, n);
    await p.click('[data-b=fin]'); await p.waitForTimeout(300);
    ok(n + ' : fermé', await p.evaluate(() => !document.querySelector('#bus') && !document.body.classList.contains('grand'))); await p.context().close();
  }
  p = await ouvrir('2027-01-12T18:10:00+01:00', { viewport: { width: 1470, height: 844 }, colorScheme: 'dark' }); await clic(p); await p.waitForTimeout(900);
  const f = await p.evaluate(() => new Promise(r => { let n = 0, t0 = performance.now(); const g = () => { n++; performance.now() - t0 < 2000 ? requestAnimationFrame(g) : r(n / 2); }; g(); }));
  ok('fluide', f > 25, f + ' images par seconde'); await image(p, 'sombre'); await p.context().close();
  await b.close(); srv.close();
  console.log(ko ? ko + ' problème(s)' : 'tout est bon');
  process.exit(ko ? 1 : 0);
})();
