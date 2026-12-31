/* bandeau de la carte, panneau « Sur la carte » et résumé court (v96) : rien n'est coupé, la légende d'un ajout est sous sa case, une seule contrepartie. node bandeau.js page.html [dossier images] */
const { chromium } = require('playwright'), path = require('path'), fs = require('fs'), os = require('os'), [, , F0, O] = process.argv; let n = 0, ko = 0; const ok = (t, c, d = '') => { n++; if (!c) { ko++; console.log('ÉCHEC', t, d); } };
const F = path.join(os.tmpdir(), 'ban_' + process.pid + '.html'); fs.writeFileSync(F, fs.readFileSync(F0, 'utf8').replace('window.__S = S;', "window.__S = S;window.__map = map;window.__box = box;Object.defineProperty(window,'__B',{get:()=>({SUR,COUL,bloc,on,contreparties,contreClimat,climat,effets})});"));
(async () => {
  const b = await chromium.launch();
  const ouvre = async (l, h, o = {}) => { const p = await (await b.newContext({ viewport: { width: l, height: h }, ...o })).newPage(); p.on('pageerror', e => ok('erreur ' + e.message, false)); await p.goto('file://' + F); await w(p); return p; };
  const w = async p => { await p.waitForTimeout(250); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 60000 }); };
  const barre = p => p.evaluate(() => {
    const r = e => e.getBoundingClientRect(), m = r(document.querySelector('#map')), g = document.querySelector('#leg'), lg = r(g), petit = matchMedia('(max-width: 640px), (max-height: 500px)').matches;
    return [...document.querySelectorAll('#lens button')].filter(e => e.offsetWidth).filter(e => { const q = r(e); return q.left < m.left - 1 || q.right > m.right + 1 || q.bottom > m.bottom || e.scrollWidth > e.clientWidth + 1 || (!petit && g.offsetWidth && q.left < lg.right && q.top < lg.bottom) || !e.contains(document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2)); }).map(e => e.textContent).concat(document.documentElement.scrollWidth > innerWidth ? ['débordement'] : []);
  });
  await Promise.all([[1600, 900], [1470, 709], [1280, 720], [1024, 768], [800, 700], [360, 740], [412, 839], [740, 360]].map(async ([l, h]) => {
    const p = await ouvre(l, h), t = l + '×' + h, petit = l <= 640 || h <= 500; let x = await barre(p); ok(t + ' : bandeau entier', !x.length, x.join());
    if (await p.locator('#b_cote').isVisible()) { await p.click('#b_cote'); await w(p); x = await barre(p); ok(t + ' : bandeau entier, résumé à droite', !x.length, x.join()); if (O) await p.screenshot({ path: `${O}/bandeau_${l}_droite.png` }); }
    if (petit) { ok(t + ' : panneau fermé', !(await p.evaluate(() => document.body.classList.contains('carte')))); await p.click('[data-p]'); ok(t + ' : panneau ouvert', await p.locator('#leg [data-c]').isVisible()); }
    else { await p.click('[data-f]'); ok(t + ' : panneau masqué', !(await p.locator('#leg').isVisible())); if (l >= 1280) { await p.waitForTimeout(500); ok(t + ' : ville recentrée', await p.evaluate(() => { const a = __map.latLngToContainerPoint(__box.getSouthWest()), c = __map.latLngToContainerPoint(__box.getNorthEast()), l = document.querySelector('#map').clientWidth; return a.x >= 0 && c.x <= l && Math.abs((a.x + c.x) / 2 - l / 2) < 12; })); } x = await barre(p); ok(t + ' : bandeau entier, panneau masqué', !x.length, x.join()); await p.click('[data-p]'); }
    /* chaque ajout : la case, puis sa légende juste dessous et visible */
    for (const k of await p.evaluate(() => __B.SUR.map(s => s[0]))) {
      if (await p.evaluate(k => __B.on(k), k)) await p.click(`[data-s=${k}]`);
      await p.click(`[data-s=${k}]`); await p.waitForTimeout(150);
      const r = await p.evaluate(k => { const a = document.querySelector(`[data-s=${k}]`), j = a.closest('.aj'), o = j.querySelector('.ov'), g = document.querySelector('#leg').getBoundingClientRect(), q = o?.getBoundingClientRect(), c = a.getBoundingClientRect(); return { on: __B.on(k), o: !!o && o.innerText.trim().length > 5, dessous: q && q.top >= c.bottom - 1 && q.top - c.bottom < 12, vu: a.contains(document.elementFromPoint(c.left + 12, c.top + c.height / 2)) && (m => m.contains(document.elementFromPoint(m.getBoundingClientRect().left + 20, m.getBoundingClientRect().top + 12)))(document.querySelector('[data-f]')) && q && q.top < g.bottom - 20, seul: document.querySelectorAll('#la .ov').length === 1 }; }, k);
      ok(`${t} : ${k}, légende sous la case`, r.on && r.o && r.dessous && r.vu && r.seul, JSON.stringify(r)); if (O && k === 'acc') await p.screenshot({ path: `${O}/bandeau_${l}_accidents.png` });
    }
    await p.click('[data-c]'); ok(t + ' : couleurs', (await p.locator('#pop [data-k]').count()) === (await p.evaluate(() => __B.COUL.length))); await p.click('#pop [data-k=trafic]'); await w(p); ok(t + ' : couleur changée', await p.evaluate(() => __S.lens === 'trafic') && (await p.evaluate(() => document.body.classList.contains('carte'))) === !petit);
    if (petit) { await p.click('[data-p]'); await p.mouse.click(l - 8, 4); ok(t + ' : toucher ailleurs ferme', !(await p.evaluate(() => document.body.classList.contains('carte')))); }
    ok(t + ' : rien ne sort du résumé', await p.evaluate(() => { const f = document.querySelector('footer').getBoundingClientRect(); return [...document.querySelectorAll('#res *')].every(e => { const r = e.getBoundingClientRect(); return !r.width || (r.right <= f.right + 1 && r.left >= f.left - 1); }); }));
    /* masquer le résumé, puis le rouvrir : la carte gagne la place, le bouton reste entier et visible, rien n'est perdu */
    for (const c of (await p.locator('#b_cote').isVisible()) ? [0, 1] : [0]) {
      if (c) { await p.click('#b_cote'); await w(p); }
      const m = () => p.evaluate(() => { const r = document.querySelector('#map').getBoundingClientRect(), q = document.querySelector('#b_mas').getBoundingClientRect(), v = q.top >= 0 && q.bottom <= innerHeight + 1 && q.right <= innerWidth + 1 && q.left >= 0; return { s: Math.round(r.width * r.height), v, d: Math.min(q.width, q.height), vu: v && document.querySelector('#b_mas').contains(document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2)), t: document.querySelector('#res').offsetHeight, o: document.documentElement.scrollWidth > innerWidth }; });
      const a = await m(), x = await p.innerHTML('#res'), nom = t + (c ? ' (autre côté)' : ''); ok(nom + ' : « Masquer » visible', a.v && a.vu && a.t > 0 && (!petit || a.d >= 34), JSON.stringify(a)); if (O) await p.screenshot({ path: `${O}/volets_${l}_${c}.png` });
      await p.click('#b_mas'); await w(p); const z = await m(); ok(nom + ' : résumé masqué, carte plus grande', z.t === 0 && z.s > a.s * 1.05 && z.v && z.vu && !z.o && /Voir le résumé/.test(await p.innerText('#b_mas')), JSON.stringify([a, z])); if (O) await p.screenshot({ path: `${O}/volets_${l}_${c}_masque.png` });
      await p.click('#b_mas'); await w(p); const y = await m(); ok(nom + ' : résumé rouvert', y.t > 0 && y.s === a.s && (await p.innerHTML('#res')) === x, JSON.stringify(y));
    }
    /* résumé : que des gains, au plus une contrepartie, tout le reste dans le détail */
    const r = await p.evaluate(() => ({ g: [...document.querySelectorAll('.gains li b')].map(e => e.textContent), cp: [...document.querySelectorAll('.cp')].filter(e => /^Contrepartie/.test(e.textContent)).length, t: document.querySelector('footer').innerText, nc: [...__B.contreparties(__B.effets()), ...__B.contreClimat(__B.climat())].length }));
    ok(t + ' : résumé', r.g.length > 1 && r.g.every(v => !/^\+/.test(v)) && r.cp === Math.min(1, r.nc) && !/tirages|±|NaN|undefined/.test(r.t), JSON.stringify(r));
    await p.evaluate(() => document.querySelector('#b_det').click()); const d = await p.innerText('#pane'); ok(t + ' : le détail garde le reste', /± /.test(d) && /Résultat fragile|Solidité non testée|Résultat (assez )?solide/.test(d) && /Avec d'autres hypothèses/.test(d) && (await p.locator('#pane h2:has-text("Contreparties") + ul li').count()) === r.nc, d.slice(0, 300));
  }));
  console.log(n, 'contrôles,', ko, 'échec(s)'); await b.close(); fs.unlinkSync(F); process.exit(ko ? 1 : 0);
})().catch(e => { console.log('ARRÊT', e.message.slice(0, 500)); process.exit(1); });
