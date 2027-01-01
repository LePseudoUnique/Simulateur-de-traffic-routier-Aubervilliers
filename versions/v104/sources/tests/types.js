// Types de rue et pourcentages (v82) : grands axes, collectrices, petites rues comparés aux tirages publiés ; une hausse sur les grands axes n'est pas un défaut ; un % partout où une rue passe « de X à Y ». node types.js page.html [images]
require('./etapes.js');
require('./menus.js');
const { chromium } = require('playwright'),
  path = require('path'),
  D = JSON.parse(require('fs').readFileSync(path.join(__dirname, '../donnees_page.json')));
const fs = require('fs'),
  [, , F0, O] = process.argv,
  F = path.join(require('os').tmpdir(), 'types_' + process.pid + '.html');
fs.writeFileSync(F, fs.readFileSync(F0, 'utf8').replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,C,$,TYPES,TYPE_DE,kmType,kmPetites,parType,changed,impFaire,bilan,ruesPane,typesPane,upd,S_:S});Object.defineProperties(window,{B:{get:()=>B}});'));
(async () => {
  const b = await chromium.launch(),
    p = await (await b.newContext({ viewport: { width: 1300, height: 850 } })).newPage();
  let ko = 0,
    n = 0;
  p.on('pageerror', e => (ko++, console.log('ERREUR', e.message)));
  const ok = (t, v, d = '') => (n++, v || (ko++, console.log('KO ', t, d)));
  const w = async () => {
    await p.waitForTimeout(200);
    await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 200000 });
  };
  const clic = async (m, k) => {
    await p.click(`[data-m=${m}]`);
    await p.click(`[data-k="${k}"]`);
    await w();
  };
  await p.goto('file://' + path.resolve(F));
  await w();
  const lire = () =>
    p.evaluate(() => {
      const f = Object.fromEntries(TYPES.map(([t]) => [t, [kmType(B, t, 1), kmType(B, t)]]));
      impFaire();
      const fiche = $('imp').innerText || $('imp').textContent;
      return { f, pet: kmPetites(B), x: changed() ? parType() : null, res: $('res').innerText, fiche, bil: bilan(), rues: changed() ? ruesPane() : '', ty: typesPane(), n: Object.values(TYPE_DE).filter(t => t !== 'auto').length };
    });
  for (const sit of Object.keys(D.sit.sit).filter(k => k !== 'chantier')) {
    await clic('sit', 'sit:' + sit);
    for (const c of Object.keys(D.sit.sit[sit].ind.pk).filter(c => /^[1-5]/.test(c))) {
      await p.click('[data-m=sc]');
      const l = p.locator(/^1/.test(c) ? `[data-k="va:${c}"]` : `[data-k="sc:${c}"]`);
      if (!(await l.count())) {
        await p.keyboard.press('Escape');
        continue;
      }
      await l.first().click();
      await w();
      const r = await lire(),
        I = D.sit.sit[sit].ind.pk[c],
        t = sit + ' ' + c;
      ok(t + ' petites rues : même calcul', Math.abs(r.f.loc[1] - r.pet) < 1e-6);
      for (const k of ['axe', 'coll', 'loc']) {
        ok(`${t} ${k} : tirages publiés`, r.x[k].m === I[k][0] && r.x[k].sd === I[k][1]);
        const v = 100 * (r.f[k][1] / r.f[k][0] - 1);
        ok(`${t} ${k} : tirage affiché proche`, Math.abs(v - I[k][0]) <= 3 * I[k][1] + 0.5, `${v.toFixed(1)} contre ${I[k][0]} ± ${I[k][1]}`);
      }
      ok(t + ' première page', /dans les rues collectrices/.test(r.res) === r.x.coll.s < 0 && !/grands axes/i.test(r.res));
      ok(t + ' tableau et principe', /Le trafic doit d'abord passer par les grands axes/.test(r.ty) && /Petites rues/.test(r.ty));
      ok(t + ' grands axes ni gain ni défaut', !/<span>Voitures sur les grands axes/.test(r.bil) && /ni comme un gain ni comme un défaut/.test(r.bil));
      const de = r.fiche.match(/: de [\d\s\u202f]+ à [\d\s\u202f]+/g) || [],
        pc = r.fiche.match(/([−+][\d\s\u202f,]+ %|0 %|presque vide avant)(?: \*)? [^%:]+ : de [\d\s\u202f]+ à/g) || [];
      ok(t + ' fiche : un % par rue', de.length === pc.length, de.length + ' / ' + pc.length);
      ok(t + ' fiche : trois types', ['Grands axes', 'Rues collectrices', 'Petites rues'].every(x => r.fiche.includes(x)));
      ok(t + ' texte', !/NaN|undefined|Infinity|∞/.test(r.res + r.fiche + r.bil + r.rues + r.ty));
      console.log(t, '|', r.ty.match(/(Ici|Avec la fermeture)[^<]*/)[0], '|', ['axe', 'coll', 'loc'].map(k => k + ' ' + r.x[k].m).join(', '));
      if (O && sit === 'aujourdhui' && c === '1c') {
        await p.screenshot({ path: O + '/types_accueil.png' });
        await p.evaluate(() => { show('rue'); deplier(); });
        await p.waitForTimeout(200);
        await p.screenshot({ path: O + '/types_detail1.png' });
        await p.evaluate(() => [...document.querySelectorAll('#pane h2')].find(h => /Où roulent/.test(h.textContent)).scrollIntoView());
        await p.screenshot({ path: O + '/types_detail2.png' });
        await p.keyboard.press('Escape');
        await p.emulateMedia({ media: 'print' });
        await p.pdf({ path: O + '/fiche_types.pdf', preferCSSPageSize: true, printBackground: true });
        await p.emulateMedia({ media: 'screen' });
      }
    }
  }
  /* un seul tirage : une rue fermée à la main */
  await p.evaluate(() => {
    const i = C.findIndex(c => /Rue des Cités/.test(c.nom));
    S_.rules.push({ key: C[i].id, catIdx: i, nom: C[i].nom, action: 'ferme', direction: 'fwd', scope: 'segment' });
    upd();
  });
  await w();
  const r = await lire();
  ok('rue fermée : marges connues', ['axe', 'coll', 'loc'].every(k => Number.isFinite(r.x[k].m) && r.x[k].sd > 0 && r.x[k].n === 1) && /Un seul tirage/.test(r.ty) && !/NaN|undefined/.test(r.ty + r.fiche + r.res), JSON.stringify(r.x));
  console.log(r.n + ' tronçons classés.', n, 'contrôles,', ko ? ko + ' échec(s)' : 'tout est bon');
  await b.close();
  fs.unlinkSync(F);
  process.exit(ko ? 1 : 0);
})().catch(e => (console.log('ARRÊT', e.message), process.exit(1)));
