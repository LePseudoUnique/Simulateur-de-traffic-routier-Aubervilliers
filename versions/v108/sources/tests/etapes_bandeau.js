// Le bandeau en deux parties (v104) : votre scénario d'un côté, ce que l'outil suggère de l'autre, et l'état des rues suggérées. node etapes_bandeau.js page.html images [court]
require('./etapes.js');
const { chromium, devices } = require('playwright'), path = require('path');
(async () => {
  const [, , F, O, COURT] = process.argv, b = await chromium.launch(); let ko = 0, n = 0;
  const ok = (t, v, d = '') => { n++; if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, v ? '' : d); };
  const page = async o => {
    const p = await (await b.newContext(o)).newPage(); p.on('pageerror', e => ok('erreur ' + e.message, false));
    p.w = async () => { await p.waitForTimeout(250); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 120000 }); };
    p.t = async s => (await p.locator(s).first().textContent()).replace(/\s+/g, ' ').trim();
    p.S = () => p.evaluate(() => JSON.parse(JSON.stringify({ r: __S.rules, p: __S.prop, l: __S.laisse, m: __S.mel, plan: __S.plan })));
    p.im = k => O && p.screenshot({ path: `${O}/bandeau2_${k}.png` });
    await p.goto('file://' + path.resolve(F)); await p.w(); return p;
  };
  const ordi = async () => {
    const p = await page({ viewport: { width: 1440, height: 900 } }), et = () => p.t('#ask [data-m=sug] .et');
    ok('deux parties', await p.locator('#ask .gr').count() === 2 && /Votre scénario/.test(await p.t('#ask .gr')) && /Ce que l'outil suggère/.test(await p.t('#ask .gr.out')));
    ok('ouverture : pré-suggestion', await et() === 'pré-suggestion' && /12 rues/.test(await p.t('#ask [data-m=sug]')) && /Aucun/.test(await p.t('#ask [data-m=ru]')), await p.t('#ask'));
    await p.im('ouverture'); await p.click('#ask [data-m=sug]');
    ok('menu : la pré-suggestion est expliquée', /préparée à l'avance/.test(await p.t('#menu')) && await p.locator('#menu #find').count() === 0);
    await p.click('#menu [data-k="pk:0"]'); await p.click('#menu [data-k="pk:1"]'); await p.keyboard.press('Escape');
    ok('deux rues gardées passent dans le scénario', /2 rues/.test(await p.t('#ask [data-m=ru]')) && /10 rues/.test(await p.t('#ask [data-m=sug]')), await p.t('#ask'));
    ok('à repenser, bouton en évidence', await et() === 'à repenser' && await p.locator('#go.pret').count() === 1 && /Repenser les rues/.test(await p.t('#go')));
    await p.click('#ask [data-m=ru]'); ok('menu de vos rues : seulement les vôtres', await p.locator('#menu [data-k^="psee:"]').count() === 2 && await p.locator('#find').count() === 1);
    await p.click('#menu [data-k=clr]'); let s = await p.S(); ok('« Tout retirer » ne touche que vos rues', s.p.length === 10 && !s.p.some(q => q.k)); await p.keyboard.press('Control+z');
    s = await p.S(); ok('annuler remet vos deux rues', s.p.length === 12 && s.p.filter(q => q.k).length === 2);
    await p.click('#ask [data-m=sug]'); await p.click('#menu [data-k=clr]'); s = await p.S(); ok('« Tout retirer » ne touche que les suggestions', s.p.length === 2 && s.p.every(q => q.k)); await p.keyboard.press('Control+z');
    await p.click('#ask [data-m=proj]'); await p.click('#menu [data-k=drep]'); ok('projet choisi, menu resté ouvert', await p.locator('#menu [data-k=drep][aria-checked=true]').count() === 1); await p.keyboard.press('Escape');
    ok('le projet est dans le scénario', /République/.test(await p.t('#ask [data-m=proj]')));
    await p.click('#go'); await p.w(); await p.waitForTimeout(600);
    ok('pendant le calcul', /en cours, \d+ %/.test(await et()) && await p.locator('#go').isDisabled(), await p.t('#ask'));
    ok('le bandeau dit ce qui bloque le projet', /bloqué par les travaux/.test(await p.t('#ask [data-m=proj]')), await p.t('#ask')); await p.im('calcul');
    await p.click('[data-al=stop]'); await p.waitForTimeout(200); ok('arrêté : la liste est dite non repensée', await et() === 'non repensées' && await p.locator('#go').isEnabled(), await p.t('#ask'));
    await p.click('#b_part'); ok('partage : le scénario en une phrase', /Votre scénario : .*République.*Ce que l'outil suggère : Niveau modéré, 10 rues/.test(await p.t('#part .q')), await p.t('#part .q')); await p.click('#p_x');
    await p.click('#ask [data-m=reg]'); await p.click('[data-k="dniv:0"]'); ok('sans suggestion : « Lancer le calcul »', /Lancer le calcul/.test(await p.t('#go'))); await p.click('#menu [data-k=dgo]'); await p.w(); await p.waitForTimeout(300);
    ok('niveau zéro : aucune étiquette, aucune recherche', await p.locator('#ask .et').count() === 0 && await p.locator('.av').count() === 0 && /Demander des suggestions/.test(await p.t('#go')), await p.t('#ask'));
    await p.close();
  };
  /* deux vrais calculs : ce qui est annoncé correspond à ce qui a changé */
  const calcul = async niv => {
    const p = await page({ viewport: { width: 1440, height: 900 } }), av = (await p.S()).p;
    if (niv) { await p.click('#ask [data-m=reg]'); await p.click(`[data-k="dniv:${niv}"]`); await p.keyboard.press('Escape'); } else { await p.click('#ask [data-m=proj]'); await p.click('#menu [data-k=drep]'); await p.keyboard.press('Escape'); }
    await p.click('#go'); await p.w(); await p.waitForFunction(() => !document.querySelector('.av'), null, { timeout: 900000 }); await p.w(); await p.waitForTimeout(300);
    const s = await p.S(), c = s.plan.chg, e = await p.t('#ask [data-m=sug] .et'), ap = s.p, no = l => l.map(q => q.n), id = q => JSON.stringify(q.l);
    console.log('  ', niv ? 'niveau ' + niv : 'projet République', ':', e, '|', c.t.join(', '));
    ok('rues nouvelles et retirées exactes', c.plus.slice().sort().join() === no(ap).filter(x => !no(av).includes(x)).sort().join() && c.moins.slice().sort().join() === no(av).filter(x => !no(ap).includes(x)).sort().join());
    ok('sens changés exacts', c.autre.every(x => id(ap.find(q => q.n === x)) !== id(av.find(q => q.n === x))));
    ok("l'étiquette dit ce qui s'est passé", !s.plan.bon ? e === 'rien trouvé' : c.n ? e === `repensées : ${c.n} changement${c.n > 1 ? 's' : ''}` : e === 'confirmées', e);
    await p.click('#ask [data-m=sug]'); await p.waitForTimeout(200); const exp = await p.t('#menu .exp');
    ok('menu : rues marquées et rues retirées nommées', await p.locator('#menu .neu').count() === c.plus.length + c.autre.length && c.moins.every(x => exp.includes(x)), exp);
    await p.im('apres_' + (niv || 'projet')); await p.close();
  };
  const etroit = async (nom, o) => {
    const p = await page(o), h = () => p.evaluate(() => document.querySelector('#map').getBoundingClientRect().height);
    ok(nom + ' : deux lignes repliées', await p.locator('#ask [data-pli][aria-expanded=false]').count() === 2 && !await p.locator('#ask [data-m=ctx]').isVisible() && await p.locator('#go').isVisible());
    ok(nom + ' : la carte reste visible', await h() >= 150, await h()); await p.im(nom);
    for (const m of ['ctx', 'proj', 'ru', 'reg', 'sug']) {
      await p.click(`#ask [data-m=${m}]`); await p.waitForTimeout(150); const r = await p.evaluate(() => { const r = document.querySelector('#menu').getBoundingClientRect(); return [r.left, r.right - innerWidth, r.top, r.bottom - innerHeight, r.height, document.documentElement.scrollWidth - innerWidth]; });
      ok(`${nom} : menu ${m} dans l'écran`, r[0] >= 0 && r[1] <= 1 && r[2] >= 0 && r[3] <= 1 && r[4] > 80 && r[5] <= 0, r.join()); await p.keyboard.press('Escape'); await p.waitForTimeout(60);
      ok(`${nom} : Échap rend la main au bandeau`, await p.evaluate(() => !!document.activeElement.closest('#ask')));
    }
    await p.focus('#ask [data-pli="1"]'); await p.keyboard.press('Enter'); ok(nom + ' : se replie au clavier', await p.evaluate(() => document.activeElement.dataset.pli === '1' && document.activeElement.getAttribute('aria-expanded') === 'false'));
    await p.close();
  };
  const large = async () => { const p = await page({ viewport: { width: 1181, height: 800 } }); for (const w of [1920, 1440, 1280, 1181]) { await p.setViewportSize({ width: w, height: 800 }); await p.waitForTimeout(200); ok(w + ' px : rien ne dépasse', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('#ask button')].every(b => b.scrollWidth <= b.clientWidth + 1 && b.getBoundingClientRect().right <= innerWidth))); } await p.close(); };
  const { defaultBrowserType: _, ...tel } = devices['iPhone 13'];
  await Promise.all([ordi(), large(), etroit('tel', tel), etroit('petit', { viewport: { width: 320, height: 640 } }), etroit('tablette', { viewport: { width: 820, height: 1100 } }), etroit('couche', { viewport: { width: 844, height: 390 } })]);
  if (!COURT) { await calcul(0); await calcul(1); }
  console.log(n + ' contrôles, ' + ko + ' échec(s)'); await b.close(); process.exit(ko ? 1 : 0);
})().catch(e => { console.log('ARRÊT', e.message.slice(0, 900)); process.exit(1); });
