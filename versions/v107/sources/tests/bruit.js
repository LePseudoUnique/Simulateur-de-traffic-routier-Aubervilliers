// Bruit du trafic : émission et niveaux refaits hors de la page, le bruit suit le trafic et rien d'autre, vitesses du moteur, textes, débordements. node bruit.js <page.html> [dossier images]
const { chromium, devices } = require('playwright'), fs = require('fs'), path = require('path'), os = require('os'), N = require('../bruit.js'), H = __dirname + '/../', [, , F0, O] = process.argv;
const d = JSON.parse(fs.readFileSync(H + 'donnees_page.json', 'utf8')), R = d.bruit, P = R.P, F = path.join(os.tmpdir(), 'bruit_' + process.pid + '.html'), src = fs.readFileSync(F0, 'utf8');
if (!src.includes('window.__S = S;')) throw Error('repère absent');
fs.writeFileSync(F, src.replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,C,show,draw,run,upd,pane,deplier,bruits,bVit,brJour,bRues,bruitCard,bruitTip,flow,couleur,open_,changed,rideau,E0,BRK,BRV,MW,lens,segDe,map,legend});Object.defineProperty(window,"B",{get:()=>B});'));
(async () => {
  const b = await chromium.launch(); let ko = 0; const ok = (t, v, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); }, pres = (a, z, e = 1e-6) => Math.abs(a - z) < e;
  /* émission : calcul à la main à 70 km/h, où les termes de vitesse s'annulent */
  const main = c => 10 * Math.log10(P.ponderation_A.reduce((s, a, i) => s + ((c.AR ? 10 ** (c.AR[i] / 10) : 0) + 10 ** (c.AP[i] / 10)) * 10 ** (a / 10), 0));
  for (const c in P.emission) ok(`émission « ${P.emission[c].nom} » à 70 km/h`, pres(N.vehicule(P, c, 70), main(P.emission[c])), N.vehicule(P, c, 70).toFixed(1) + ' dB');
  const s = N.source(P), g = [[0, 0.03]], L = (q, v, bus) => N.niveau(g, [s(q, v, bus)]);
  ok('deux fois plus de trafic : 3 dB', pres(L(2000, 30) - L(1000, 30), 10 * Math.log10(2))); ok('10 % de moins : 0,5 dB, comme Bruitparif', pres(L(900, 30) - L(1000, 30), -0.46, 0.01));
  ok('plus vite : plus de bruit', [20, 30, 50, 70].every((v, i, a) => !i || L(1000, v) > L(1000, a[i - 1]))); ok('un bus compte', L(1000, 30, [60, 10, 5]) > L(1000, 30)); ok('sans trafic : pas de bruit', L(0, 30) === 0);
  ok('ordre de grandeur : 10 000 véhicules par jour à 30 km/h, rue de 20 m', (x => x > 62 && x < 70)(N.niveau([[0, 1 / (2 * Math.hypot(8, 4)) + 0.8 / (2 * Math.hypot(28, 4))]], [s(1e4, 30)])));
  ok('parts : total 1', pres(Object.values(P.composition).reduce((a, x) => a + x, 0), 1, 1e-3) && pres(P.periodes.reduce((a, x) => a + x.part, 0), 1, 1e-3));
  ok('paramètres de la page = fichier de calcul', JSON.stringify(P) === JSON.stringify(JSON.parse(fs.readFileSync(H + '../calcul/bruit_parametres.json', 'utf8')))); ok('chaque source a une adresse', P.sources.every(x => /^https:/.test(x.url) && x.titre && x.texte)); ok('deux fiches de sources', d.sim.sources_registry.filter(x => x.id_source.startsWith('SRC-BR')).length === 2);
  ok('carte officielle : plus de deux tronçons sur trois à 5 dB près', R.controle.tout[0].p5 >= 67, JSON.stringify(R.controle.tout)); ok('toutes les rues ont un facteur', Object.values(R.rues).every(x => x.g.length && x.g.every(y => y[1] > 0)));
  const PLANS = [['12 sens uniques', { sc: 1 }], ['filtres et 20 km/h', { sc: 3 }], ['ville de départ', { sc: 0 }], ['projet République', { sc: 0, rep: true }], ['en journée', { sc: 1, rep: false, prd: 'offpeak' }], ['mois précis', { sc: 1, prd: 'peak', sit: 'date', mois: '2027-03', trv: null }]];
  await Promise.all(['ordi', 'tel', 'petit'].map(async Q => {
    const p = await (await b.newContext(Q === 'tel' ? { ...devices['Pixel 7'] } : Q === 'petit' ? { viewport: { width: 360, height: 640 } } : { viewport: { width: 1440, height: 900 } })).newPage(); p.on('pageerror', e => ok(Q + ' erreur ' + e.message, false));
    const w = () => p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 100000 }), img = n => O && p.screenshot({ path: `${O}/bruit_${Q}_${n}.png` });
    await p.goto('file://' + path.resolve(F)); await w();
    for (const [t, x] of PLANS) {
      await p.evaluate(x => { Object.assign(__S, x); run(); }, x); await p.waitForTimeout(200); await w();
      /* niveaux refaits dans node avec le trafic et les vitesses lus dans la page */
      const r = await p.evaluate(() => { const n = bruits(); return { n, q: C.map((c, i) => flow(i)), q0: C.map((c, i) => flow(i, 1)), v: bVit(), v0: BRV.map(x => x[0]), j: brJour(), k: BRK.k, on: changed() }; });
      const refait = (q, v, k) => { const W = q.map((f, i) => (v[i] ? s(f * r.j * (d.cat[i].struct ? 1 : k), v[i], R.bus[i]) : 0)); return Object.keys(r.n.bas).every(i => pres(Math.max(P.plancher_db, N.niveau(R.rues[i]?.g || N.defaut(P, +i), W)), (q === r.q0 ? (k === 1 ? r.n.bas0 : r.n.haut0) : k === 1 ? r.n.bas : r.n.haut)[i])); };
      ok(`${Q} ${t} : niveaux refaits hors de la page`, refait(r.q, r.v, 1) && refait(r.q, r.v, r.k) && refait(r.q0, r.v0, 1), Object.keys(r.n.bas).length + ' tronçons'); ok(`${Q} ${t} : haut jamais sous bas`, Object.keys(r.n.bas).every(i => r.n.haut[i] >= r.n.bas[i] - 1e-9));
      if (!r.on) ok(`${Q} ${t} : aucun changement`, Object.keys(r.n.bas).every(i => pres(r.n.bas[i], r.n.bas0[i])));
      if (x.sc === 3) ok(Q + ' zones à 20 km/h comptées', r.v.some((v, i) => v === 20 && r.v0[i] > 20));
      const z = await p.evaluate(() => { show('bru'); deplier(); const e = document.querySelector('#pane'); return { t: e.textContent, dep: e.scrollWidth - e.clientWidth, th: [...e.querySelectorAll('h1,h2')].map(x => x.textContent) }; });
      ok(`${Q} ${t} : page sans trou ni débordement`, !/undefined|NaN|null|Infinity/.test(z.t) && z.dep <= 1 && z.t.includes('53 dB') && z.t.includes('68 dB'), z.dep); if (r.on) { const A = (k, s) => Object.keys(r.n[k]).reduce((a, i) => a + (r.n[k][i] >= s ? R.rues[i]?.a || 0 : 0), 0), f = s => (x => (x < 20 ? x : Math.round(x / 10) * 10))(A('bas', s)) - (x => (x < 20 ? x : Math.round(x / 10) * 10))(A('bas0', s)), m = z.t.match(/conseillé : ([+−]?[\d\s\u202f]+)\. Au-dessus de la limite : ([+−]?[\d\s\u202f]+)/), v = x => +x.replace(/[\s\u202f]/g, '').replace('−', '-'); ok(`${Q} ${t} : adresses au-dessus des deux seuils, refaites`, m && v(m[1]) === f(P.seuil_conseil) && v(m[2]) === f(P.seuil_limite), m?.[0]); }
      ok(`${Q} ${t} : rues citées seulement s'il y a un changement`, /Rues moins bruyantes/.test(z.t) === r.on);
      await img('page_' + x.sc + (x.rep ? 'r' : '') + (x.prd || '')); await p.evaluate(() => document.querySelector('#dlg').close());
      const c = await p.evaluate(() => Object.keys(bruits().bas).map(i => bruitCard(+i) + bruitTip(+i)).join('')); ok(`${Q} ${t} : fiches et infobulles`, !/undefined|NaN|null|Infinity/.test(c));
    }
    /* deux fois plus de trafic dans toute la ville, hors bus : le bruit suit sans autre réglage */
    ok(Q + ' carte : légende et bascule', await p.evaluate(() => { couleur('bruit'); document.body.classList.add('carte'); lens(); const a = document.querySelector('#leg').innerText; document.querySelector('[data-bv=evo]').click(); const z = document.querySelector('#leg').innerText; return /Très fort/.test(a) && /Nettement/.test(z) && !/Très fort/.test(z); })); await p.waitForTimeout(300); await img('evo');
    await p.evaluate(() => document.querySelector('[data-bv=niv]').click()); await p.waitForTimeout(300); await img('niv'); await p.evaluate(() => rideau(true)); await p.waitForTimeout(300); ok(Q + ' rideau : garde la carte du bruit', await p.evaluate(() => __S.lens === 'bruit' && !document.querySelector('[data-bv]'))); await img('rideau');
    await p.evaluate(() => { rideau(false); document.querySelector('#leg [data-bdet]').click(); }); ok(Q + ' lien vers la page', await p.evaluate(() => document.querySelector('#dlg').open && !!document.querySelector('#h_bruit')));
    await p.evaluate(() => document.querySelector('[data-bcarte]').click()); ok(Q + ' retour à la carte', await p.evaluate(() => !document.querySelector('#dlg').open && __S.lens === 'bruit'));
    /* une rue passée à 20 km/h à la main */
    await p.evaluate(() => { Object.assign(__S, { sc: 0, prd: 'peak', sit: 'aujourdhui' }); run(); }); await p.waitForTimeout(200); await w(); const i = await p.evaluate(() => { const i = Object.keys(bruits().bas).map(Number).find(i => C[i].struct && !E0.some(e => e[13] === i && e[11] & 128) && BRV[i][0] > 30 && C[i].nom !== '(sans nom)'); __S.rules = [{ key: C[i].id, catIdx: i, nom: C[i].nom, action: 'calm20', direction: 'we', scope: 'street' }]; const a = JSON.stringify(bruits()); upd(); window.__attente = JSON.stringify(bruits()) === a; return i; });
    ok(Q + ' changement en attente : bruit inchangé avant la simulation', await p.evaluate(() => window.__attente)); await p.evaluate(() => upd(true)); await p.waitForTimeout(300); await w(); ok(Q + ' rue à 20 km/h : vitesse prise en compte', await p.evaluate(i => bVit()[i] === 20 && bruits().bas[i] < bruits().bas0[i], i)); await p.evaluate(i => { document.body.classList.remove('carte'); open_(i, true); }, i); await p.waitForTimeout(300); ok(Q + ' fiche de la rue', /Bruit du trafic/.test(await p.evaluate(() => document.querySelector('#card').innerText))); await p.evaluate(() => [...document.querySelectorAll('#card h3')].find(x => /Bruit/.test(x.textContent)).scrollIntoView({ block: 'center' })); await img('fiche');
  }));
  await b.close(); fs.unlinkSync(F); console.log(ko ? ko + ' KO' : 'tout est bon'); process.exit(ko ? 1 : 0);
})();
