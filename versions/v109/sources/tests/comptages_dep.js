// Vérification avec la carte du Département (v109) : valeurs et notes refaites hors de la page, réglage inchangé, affichage. node comptages_dep.js <page.html> [dossier images]
const { chromium, devices } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path'), H = __dirname + '/../', [, , F0, O] = process.argv;
const P = JSON.parse(fs.readFileSync(H + 'donnees_page.json', 'utf8')), V = P.verif, F = path.join(os.tmpdir(), 'dep_' + process.pid + '.html');
fs.writeFileSync(F, fs.readFileSync(F0, 'utf8').replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,show});'));
(async () => {
  const b = await chromium.launch(); let ko = 0; const ok = (t, v, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); };
  const csv = fs.readFileSync(H + '../calcul/verification_departement.csv', 'utf8').replace(/^\uFEFF/, '').replace(/\r/g, '').split('\n').filter(Boolean).slice(1).map(l => l.split(';')).filter(l => l[0] !== '0');
  const ids = [...new Set(csv.map(l => l[1]))];
  ok('toutes les portions présentes', V.points.length === ids.length, V.points.length + ' / ' + ids.length);
  ok('chaque sens est sur le réseau', V.points.every(p => p.sens === csv.filter(l => l[1] === p.id).length), V.points.filter(p => p.sens !== csv.filter(l => l[1] === p.id).length).map(p => p.id).join(' '));
  ok('valeurs de la carte reprises', V.points.every(p => p.j === +csv.find(l => l[1] === p.id)[3] && p.obs === Math.round(p.j * V.part_pointe)));
  ok('aucun point de la carte dans le réglage', P.notes.points.every(p => !/^D\d/.test(p.id)) && !P.notes.points.some(p => /carte 2024/.test(p.src)));
  ok('fiche de source présente', P.sim.sources_registry.filter(s => s.id_source === 'SRC-V109').length === 1);
  const g = p => Math.sqrt((2 * (p.mod - p.obs) ** 2) / (p.mod + p.obs)), bonnes = V.points.filter(p => g(p) < P.notes.seuil_bonne).length;
  await Promise.all(['ordi', 'tel', 'petit'].map(async Q => {
    const p = await (await b.newContext(Q === 'tel' ? { ...devices['Pixel 7'] } : Q === 'petit' ? { viewport: { width: 360, height: 640 } } : { viewport: { width: 1440, height: 900 } })).newPage();
    p.on('pageerror', e => ok(Q + ' erreur ' + e.message, false));
    await p.goto('file://' + path.resolve(F)); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 100000 });
    await p.evaluate(() => { show('cnt'); deplier(); }); await p.waitForTimeout(300);
    const t = (await p.locator('#pane').innerText()).replace(/[\u202f\u00a0]/g, ' ');
    ok(Q + ' bloc affiché, bon compte', t.includes(`${bonnes} portions de rue sur ${V.points.length} bien reproduites`), bonnes);
    ok(Q + ' dit que rien ne sert au réglage', /n'ont pas servi au réglage/.test(t));
    ok(Q + ' années et écarts visibles', V.points.every(x => t.includes(x.lieu)) && /en 2021/.test(t) && /Écart non expliqué : le comptage de 2024/.test(t));
    ok(Q + ' ni trou, ni débordement', !/undefined|NaN|null|Infinity/.test(t) && (await p.evaluate(() => { const x = document.querySelector('#pane'); return x.scrollWidth - x.clientWidth; })) <= 1);
    if (O) { fs.mkdirSync(O, { recursive: true }); await p.locator('h2, summary, h3').filter({ hasText: 'carte du Département' }).first().evaluate(x => x.scrollIntoView()); await p.screenshot({ path: `${O}/dep_${Q}.png` }); }
  }));
  await b.close(); fs.unlinkSync(F); console.log(ko ? ko + ' KO' : 'tout est bon'); process.exit(ko ? 1 : 0);
})();
