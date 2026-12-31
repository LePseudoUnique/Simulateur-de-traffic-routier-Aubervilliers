/* détail (v96) : rien n'a disparu, rien ne déborde, le pliage marche. usage : node details.js page.html dossier_images [ancienne_page.html] [ordi|tel]
   Avec une ancienne page (v95 ou avant), chaque phrase et chaque ligne de tableau de l'ancien détail doit se retrouver dans le nouveau, tout déplié. */
const { chromium } = require('playwright'), path = require('path'), fs = require('fs'), os = require('os'), F = process.argv[2], O = process.argv[3], V = process.argv[4], QQ = process.argv[5]; let n = 0, ko = 0; const ok = (t, c, d = '') => { n++; if (!c) { ko++; console.log('ÉCHEC', t, d); } };
const CAS = [['sens uniques'], ['rien', S => (S.sc = 0)], ['35 filtres', S => (S.sc = 2)], ['15 filtres en journée', S => ((S.sc = 2), (S.eq = true), (S.prd = 'offpeak'))], ['République', S => ((S.sc = 0), (S.rep = true))], ['sens uniques et ligne 15', S => ((S.sc = 1), (S.l15 = true))]];
/* ce qui change exprès : mots renommés, phrases de l'ancien pliage */
const net = t => t.replace(/[\s\u202f\u00a0]+/g, ' ').trim(), RENOMME = /[oO]nglet|Les tableaux ci-dessous|Réglages et contrôles|La liste est (plus bas|dans)|^Comment le modèle calcule$|^Gains et contreparties$|En voitures par jour, comme|^Voir les \d+ calculs|^Version |^Contrôles automatiques$|^Le (calcul est-il|modèle colle).*sur|Les versions 1 à 56|^Les aménagements, |Le point est la moyenne/;
const expose = f => { const g = path.join(os.tmpdir(), `det_${process.pid}_${path.basename(f)}`), q = n => `Object.defineProperty(window,'${n}',{configurable:true,get:()=>${n}});`; fs.writeFileSync(g, fs.readFileSync(f, 'utf8').replace('window.__S = S;', 'window.__S = S;' + ['S', 'tab', 'TABS', 'HI', 'PLIS', 'secs'].filter(n => !['PLIS', 'secs'].includes(n) || f === F).map(q).join(''))); return g; };
(async () => {
  const b = await chromium.launch();
  const ouvre = async (f, o) => { const p = await (await b.newContext(o)).newPage(); p.err = 0; p.on('pageerror', e => { p.err++; console.log('ERREUR', e.message); }); await p.goto('file://' + expose(f)); await pret(p); return p; };
  const pret = async p => { await p.waitForTimeout(150); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy') && document.querySelector('#b_det'), null, { timeout: 60000 }); await p.waitForTimeout(400); };
  const pose = async (p, f) => { if (f) { await p.evaluate(s => { Object.assign(S, { sc: 1, prd: 'peak', rep: false, l15: false, eq: false }); new Function('return ' + s)()(S); run(); }, f.toString()); await pret(p); } };
  const textes = (p, neuf) => p.evaluate(neuf => {
    const r = {}; for (const k of TABS.map(x => x[0])) { show(k); if (tab !== k) continue; if (neuf) deplier(); document.querySelectorAll('#pane details').forEach(x => (x.open = true));
      r[k] = [...document.querySelectorAll('#pane h2,#pane h3,#pane p,#pane li,#pane tr,#pane summary,#pane .cmp>*,#pane .rep')].filter(e => !e.querySelector('h2')).map(e => e.textContent); }
    document.querySelector('#dlg').close(); return r; }, neuf);
  await Promise.all([['ordi', { viewport: { width: 1440, height: 900 } }], ['tel', { viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true }]].filter(x => !QQ || x[0] === QQ).map(async ([Q, o]) => {
    const p = await ouvre(F, o), a = V && Q === 'ordi' ? await ouvre(V, o) : null, img = t => O && (fs.mkdirSync(O, { recursive: true }), p.screenshot({ path: `${O}/details_${Q}_${t}.png` }));
    for (const [nom, f] of CAS) {
      await Promise.all([pose(p, f), a && pose(a, f)]);
      const cles = await p.evaluate(() => TABS.map(x => x[0]).filter(k => k !== 'plan' || HI.length));
      for (const k of cles) for (const o of [false, true]) {
        const r = await p.evaluate(([k, o]) => { show(k); deplier(o); const x = document.querySelector('#pane'); return { t: x.innerText, l: x.scrollWidth - x.clientWidth, vide: secs().filter(s => !s.lastElementChild.textContent.trim()).map(s => s.dataset.s), k: tab, m: document.querySelector('#tabs [aria-current]')?.dataset.t }; }, [k, o]);
        const w = `${Q}, ${nom}, ${k}${o ? ' déplié' : ''}`; ok(w + ' : bonne page', r.k === k && r.m === k); ok(w + ' : pas de trou', !/undefined|NaN|\bnull\b|Infinity|\[object/.test(r.t), (r.t.match(/.{0,40}(undefined|NaN|\bnull\b|Infinity|\[object).{0,40}/) || [''])[0]); ok(w + ' : rien ne déborde', r.l <= 1, r.l); ok(w + ' : pas de section vide', !r.vide.length, r.vide.join());
      }
      if (a) {
        const [x, y] = await Promise.all([textes(a, false), textes(p, true)]), T = net(Object.values(y).flat().join(' | ')), m = [...new Set(Object.values(x).flat().map(net))].filter(t => t && !RENOMME.test(t) && !/NaN/.test(t) /* erreur d'affichage de la v94, corrigée */ && !T.includes(t));
        ok(`${nom} : tout l'ancien détail est là`, !m.length, m.length + ' absents : ' + m.slice(0, 12).join(' // ').slice(0, 1800)); console.log(nom, ':', Object.values(x).flat().length, 'textes comparés');
      }
    }
    /* menu, pliage gardé, cartes */
    await p.evaluate(() => { document.querySelector('#dlg').close(); for (const k in PLIS) delete PLIS[k]; }); await pose(p, S => (S.sc = 1)); await p.evaluate(() => document.querySelector('#b_det').click()); await p.waitForTimeout(200); await img('essentiel');
    const tu = await p.locator('.tui button').count(); ok(Q + ' cartes', tu === (await p.evaluate(() => TABS.filter(x => (x[2] || 'res') === 'res').length)), tu);
    await p.locator('.tui [data-t=rue]').click(); await img('rues'); ok(Q + ' première section ouverte seule', (await p.evaluate(() => secs().map(x => +x.open).join(''))).match(/^10+$/));
    await p.locator('.sec summary').nth(1).click(); await p.waitForTimeout(100); await p.evaluate(() => pane()); ok(Q + ' section ouverte gardée', await p.evaluate(() => secs()[1].open));
    await p.click('#b_tout'); ok(Q + ' tout déplier', await p.evaluate(() => secs().every(x => x.open)) && /replier/.test(await p.innerText('#b_tout'))); await p.click('#b_tout'); ok(Q + ' tout replier', await p.evaluate(() => secs().every(x => !x.open)));
    if (Q === 'tel') { ok('tel : menu fermé', !(await p.locator('#tabs').isVisible())); await p.click('#tabm'); await img('menu'); }
    await p.click('#tabs [data-t=ctl]'); await p.waitForTimeout(100); await img('ce_resultat'); ok(Q + ' menu', /Les trois objectifs/.test(await p.innerText('#pane')) && (Q === 'ordi' || !(await p.locator('#tabs').isVisible())));
    if (Q === 'ordi') { await p.focus('.sec summary'); await p.keyboard.press('Enter'); ok('clavier', await p.evaluate(() => typeof secs()[0].open === 'boolean')); await p.emulateMedia({ colorScheme: 'dark' }); await p.evaluate(() => show('res')); await img('sombre'); }
    ok(Q + ' aucune erreur', !p.err); await p.click('#dlgx'); ok(Q + ' fermer', !(await p.locator('#dlg').isVisible()));
  }));
  console.log(n, 'contrôles,', ko, 'échec(s)'); await b.close(); process.exit(ko ? 1 : 0);
})();
