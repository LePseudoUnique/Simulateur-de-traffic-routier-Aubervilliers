// Phases de réalisation d'un plan (v110). node phases.js page.html dossier_images ordi|tel
// Ordres publiés, carte, retour au plan entier, déplacement, lien, impression, plan quelconque cherché dans la page, arrêt, largeurs d'écran.
const { chromium } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path');
const [, , F0, O, Q = 'ordi'] = process.argv, F = path.join(os.tmpdir(), 'phases_' + process.pid + '.html');
fs.writeFileSync(F, fs.readFileSync(F0, 'utf8').replace('window.__S = S;', 'window.__S = S;Object.assign(window,{S,D,C,E0,PHASES,PHD,phases,phPossible,phEls,phLire,phS,phEtat,phIds,lienCode,lienOuvrir,lienLire,upd,impFaire,filtresQ,planListe,planDose,sitM,auNiv,listeCle,changed,show,open_,closeCard,demande,sign,situation});Object.defineProperties(window,{PH_:{get:()=>PH},PHF_:{get:()=>PHF}});'));
let ko = 0, n = 0;
const ok = (t, v, d = '') => { n++; if (!v) ko++; if (!v || process.env.TOUT) console.log(v ? 'ok ' : 'KO ', t, d); };
(async () => {
  const b = await chromium.launch(), tel = Q === 'tel',
    neuf = async (h = '') => {
      const p = await (await b.newContext(tel ? { viewport: { width: 375, height: 760 }, isMobile: true, hasTouch: true } : { viewport: { width: 1470, height: 900 } })).newPage();
      p.on('pageerror', e => ok('erreur ' + e.message + (e.stack || '').split('\n').slice(1, 3).join(''), false));
      p.on('request', r => /^https?:/.test(r.url()) && !require('./relais_ok.js')(r) && ok('requête ' + r.url(), false));
      await p.goto('file://' + F + h); await pret(p);
      return p;
    },
    pret = async p => { await p.waitForTimeout(150); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy') && !(window.PH_ && (!PH_.rep || /Calcul en cours/.test(document.querySelector('#phf').innerText))), null, { timeout: 400000 }); await p.waitForTimeout(150); },
    clic = async (p, s) => { await p.evaluate(s => document.querySelector(s).click(), s); await pret(p); },
    deborde = p => p.evaluate(() => ['#phases', '#phf', 'footer', 'body'].filter(s => { const x = document.querySelector(s); return x.scrollWidth - x.clientWidth > 1; }).join()),
    texte = p => p.evaluate(() => document.querySelector('#phases').innerText + ' ' + document.querySelector('footer').innerText),
    propre = t => !/NaN|undefined|null|\[object|Infinity/.test(t),
    img = (p, t) => O && p.screenshot({ path: `${O}/phases_${Q}_${t}.png` });

  const publie = async () => {
    const p = await neuf(), av = await p.evaluate(() => ({ s: listeCle() + S.sc + S.va + JSON.stringify(S.dose), say: document.querySelector('#say').innerText, res: document.querySelector('#res').innerText, lens: S.lens, lien: lienCode() }));
    ok('bouton', await p.evaluate(() => !!document.querySelector('#b_ph')));
    await clic(p, '#b_ph');
    for (const prio of ['vois', 'tot']) for (const N of [2, 4, 3]) {
      await clic(p, `[data-pp="${prio}"]`); await clic(p, `[data-pn="${N}"]`);
      const r = await p.evaluate(() => ({ rep: Object.values(PH_.rep), n: PH_.n, prio: PH_.prio, q: Array.from({ length: PH_.n }, (_, i) => phEtat(i + 1)).map(x => [x.q.m, x.n]), fin: PH_.fin.q.m }));
      ok(`${prio} ${N} : phases égales`, r.n === N && r.prio === prio && r.rep.length === 12 && Array.from({ length: N }, (_, i) => r.rep.filter(x => x === i + 1).length).every(x => x === 12 / N), r.rep.join(''));
      ok(`${prio} ${N} : 5 tirages`, r.q.every(x => x[1] === 5) && r.q.at(-1)[0] === r.fin, JSON.stringify(r.q));
      ok(`${prio} ${N} : texte`, propre(await texte(p)) && !(await deborde(p)), await deborde(p));
      r.un = r.q[0][0]; publie[prio + N] = r;
    }
    ok('« plus tôt » baisse bien plus tôt', [2, 3, 4].every(N => publie['tot' + N].un < publie['vois' + N].un - 3));
    for (const k of [1, 2, 3]) {
      await clic(p, `[data-ph="${k}"]`);
      const r = await p.evaluate(() => ({ nb: S.prop.length, neuf: S.prop.filter(x => x.k).length, sel: document.querySelectorAll('[data-pr]').length, dit: document.querySelector('#say').innerText, lens: S.lens, j: [...document.querySelectorAll('.leaflet-marker-icon svg rect[stroke="#ffcf00"]')].length }));
      ok(`phase ${k} : carte et liste`, r.nb === 4 * k && r.neuf === 4 && r.sel === 4 && r.lens === 'delta' && r.j > 0 && r.dit.includes('phase ' + k), JSON.stringify(r));
      await img(p, 'p' + k);
    }
    /* la fiche d'une rue posée avant dit sa phase, sans bouton qui changerait le plan */
    await p.evaluate(() => open_(E0[S.prop[0].l[0][0]][13])); ok('fiche', /Phase \d : sens unique/.test(await p.innerText('#card')) && !(await p.$('#card [data-pp]'))); await p.evaluate(() => closeCard());
    await clic(p, '[data-ph="0"]');
    const z = await p.evaluate(() => ({ c: changed(), l: S.lens, t: document.querySelector('#res').innerText })); ok('avant les phases', !z.c && z.l === 'trafic' && /Pourquoi cet ordre/.test(z.t) && propre(z.t), JSON.stringify(z)); await img(p, 'p0');
    /* déplacer, revenir */
    await clic(p, '[data-ph="1"]');
    const q0 = await p.evaluate(() => phEtat(1).q.m), d = await p.evaluate(() => { const s = document.querySelector('[data-pr]'); s.value = '2'; s.dispatchEvent(new Event('change', { bubbles: true })); return s.dataset.pr; }); await pret(p);
    const r = await p.evaluate(d => ({ r: PH_.rep[d], n: phEtat(1).n, q: phEtat(1).q.m, nb: S.prop.length, t: document.querySelector('#phh').innerText }), d);
    ok('rue déplacée', r.r === 2 && r.n === 1 && r.nb === 3 && Math.abs(r.q - q0) < 15 && /modifié par vous/.test(r.t), JSON.stringify(r)); await img(p, 'deplace');
    const code = await p.evaluate(() => lienCode()); ok('lien', /phases=3t1\.[1-3]{12}/.test(code), code);
    if (!tel) {
      const pdf = (await p.pdf({ preferCSSPageSize: true, printBackground: true })).toString('latin1').match(/\/Type\s*\/Page\b(?!s)/g).length, im = await p.evaluate(() => { impFaire(); const e = document.querySelector('#imp'), r = [e.innerText, +e.style.zoom || 1, e.querySelectorAll('.iph tr').length]; e.hidden = true; return r; });
      ok('fiche imprimée', pdf === 1 && /Phase 1 sur 3/.test(im[0]) && im[2] === 4 && propre(im[0]) && im[1] >= 0.75, [pdf, im[1], im[2]].join()); if (O) fs.writeFileSync(`${O}/phases_fiche.pdf`, await p.pdf({ preferCSSPageSize: true, printBackground: true }));
      for (const w of [1920, 1181, 1024, 900, 640]) { await p.setViewportSize({ width: w, height: 850 }); await p.waitForTimeout(250); ok('largeur ' + w, !(await deborde(p)), await deborde(p)); }
      await p.setViewportSize({ width: 1470, height: 900 });
    } else for (const w of [320, 414]) { await p.setViewportSize({ width: w, height: 700 }); await p.waitForTimeout(250); ok('largeur ' + w, !(await deborde(p)), await deborde(p)); }
    await clic(p, '[data-praz]'); ok('ordre conseillé rétabli', await p.evaluate(d => PH_.rep[d] === 1, d));
    await clic(p, '#phx');
    const ap = await p.evaluate(() => ({ s: listeCle() + S.sc + S.va + JSON.stringify(S.dose), say: document.querySelector('#say').innerText, res: document.querySelector('#res').innerText, lens: S.lens, lien: lienCode() }));
    for (const k in av) ok('fermeture : ' + k, av[k] === ap[k], ap[k].slice(0, 200));
    /* le bandeau, une modification et l'annulation retrouvent le plan entier */
    await clic(p, '#b_ph'); await p.evaluate(() => document.querySelector('#ask button').click()); ok('bandeau referme', await p.evaluate(() => !window.PH_ && S.prop.length === 12)); await p.keyboard.press('Escape'); await pret(p);
    await clic(p, '#b_ph'); await p.evaluate(() => open_(E0[S.prop[0].l[0][0]][13])); await p.evaluate(() => document.querySelector('#card [data-a="filter"]').click()); ok('fiche referme', await p.evaluate(() => !window.PH_ && S.prop.length === 11 && S.rules.length === 1), await p.evaluate(() => S.prop.length + ' ' + S.rules.length));
    await p.context().close();
    /* lien ouvert dans une autre page */
    const p2 = await neuf('#' + code); await p2.waitForFunction(() => window.PH_?.rep, null, { timeout: 90000 }).catch(() => {}); await pret(p2);
    ok('lien rouvert', await p2.evaluate(c => lienCode() === c && !document.querySelector('#phases').hidden && S.prop.length === 3, code));
    ok('liens abîmés', await p2.evaluate(() => ['', '5v1.123', '3x1.123', '3v4.123', '2v1.123', '3v1.', '3v1.<b>'].every(t => !phLire(t))));
    await p2.evaluate(c => lienOuvrir('#' + c.replace(/(phases=3t1\.)\d/, '$1')), code); await pret(p2); await p2.waitForTimeout(600); ok('lien incomplet : plan gardé, phases ignorées', await p2.evaluate(() => !window.PH_ && S.prop.length === 12));
    await p2.evaluate(() => show('pha')); const t = await p2.innerText('#pane'); ok('page Phases', /Ménager les rues voisines/.test(t) && propre(t));
    await p2.context().close();
  };
  /* un plan quelconque : rues, filtres d'un quartier, 20 km/h, rue fermée à la main, projet, en journée */
  const autre = async () => {
    const p = await neuf();
    await p.evaluate(() => {
      const c = C.find(c => c._t && !c.struct && c.nom !== '(sans nom)' && !c.bus_lines.length && !S.prop.some(q => q.n === c.nom) && /Rue/.test(c.nom));
      S.prop = S.prop.slice(0, 4); S.mel = [...filtresQ(0), { t: 'v', k: 1, g: false }]; S.rules = [{ key: c.id, catIdx: C.indexOf(c), nom: c.nom, action: 'ferme', direction: 'ns', scope: 'segment' }];
      S.sc = 6; S.prd = 'offpeak'; S.l15 = true; S.dose = { ...auNiv(3), ...planListe(sitM()) }; upd(true);
    }); await pret(p);
    const av = await p.evaluate(() => listeCle() + S.sc + S.l15);
    /* arrêt pendant la recherche */
    await p.evaluate(() => document.querySelector('#b_ph').click()); await p.waitForFunction(() => PH_ && PH_.p > 0, null, { timeout: 200000 });
    ok('recherche en cours', /compare les ordres/.test(await texte(p)) && !(await deborde(p))); await img(p, 'recherche');
    await p.evaluate(() => document.querySelector('#phx').click()); await pret(p); ok('arrêt', await p.evaluate(a => !window.PH_ && !PHF_ && listeCle() + S.sc + S.l15 === a, av));
    const t0 = Date.now(); await clic(p, '#b_ph'); console.log('recherche', Q, Math.round((Date.now() - t0) / 1000), 's');
    const r = await p.evaluate(() => ({ els: PH_.els.map(e => e.id[0]).join(''), nf: filtresQ(0).length, rep: Object.values(PH_.rep), q: [1, 2, 3].map(i => phEtat(i)?.q.m), d: [1, 2, 3].map(i => { const d = phS(i).d; return [d.sit, d.prd, d.l15, d.rules.length, d.dose?.lent.length > 0].join(); }), pub: PH_.pub, rep1: JSON.stringify(PH_.rep) }));
    const T = [1, 2, 3].map(i => r.rep.filter(x => x === i).length); ok('éléments', r.els === 'ppppqvr' && !r.pub, r.els); ok('phases presque égales', T.join() === '3,2,2', T.join()); ok('effets calculés', r.q.every(Number.isFinite), r.q.join()); ok('moment et projet gardés', r.d.every(x => x.startsWith('aujourdhui,offpeak,true')), r.d.join(' | '));
    for (const k of [1, 2, 3, 0]) { await clic(p, `[data-ph="${k}"]`); ok('autre plan, phase ' + k, propre(await texte(p)) && !(await deborde(p)), await deborde(p)); if (k === 1) await img(p, 'autre'); }
    const t1 = Date.now(); await clic(p, '[data-pp="tot"]'); await clic(p, '[data-pp="vois"]'); ok('déjà cherché : même ordre', await p.evaluate(a => JSON.stringify(PH_.rep) === a, r.rep1));
    await clic(p, '#phx'); ok('autre plan rendu', await p.evaluate(a => listeCle() + S.sc + S.l15 === a, av));
    /* une ville à un mois précis, deux rues seulement : 2 phases au plus */
    if (!tel) { await p.evaluate(() => { S.mel = []; S.rules = []; S.l15 = false; S.prd = 'peak'; S.prop = S.prop.slice(0, 2); S.mois = '2027-03'; situation('date'); S.dose = { ...auNiv(1), ...planListe(sitM()) }; upd(true); }); await pret(p); await clic(p, '#b_ph'); ok('deux rues, ville datée', await p.evaluate(() => PH_.n === 2 && document.querySelectorAll('[data-pn]').length === 1 && phS(1).d.sit.startsWith('date') && !!phS(1).d.etat)); await clic(p, '#phx'); }
    /* pas de phases pour une seule rue, ni sans plan */
    await p.evaluate(() => { S.mel = []; S.rules = []; S.prop = S.prop.slice(0, 1); S.dose = { ...auNiv(1), ...planListe(sitM()) }; upd(true); }); await pret(p); ok('une rue : pas de bouton', !(await p.$('#b_ph')));
    await p.context().close();
  };
  await Promise.all([publie(), autre()]);
  await b.close(); fs.unlinkSync(F); console.log(`${n - ko} contrôles réussis sur ${n}`); process.exit(ko ? 1 : 0);
})().catch(e => { console.log('ÉCHEC', e.message); process.exit(1); });
