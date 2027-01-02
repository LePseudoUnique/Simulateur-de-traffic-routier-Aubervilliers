// Projet République combiné à tout le reste (v84) : rien n'est retiré, l'alerte apparaît si et seulement si un choix contredit le projet, avec la bonne cause. node projet.js page.html [dossier_images]
require('./etapes.js');
require('./menus.js');
const { chromium, devices } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path');
const [, , F0, O] = process.argv, F = path.join(os.tmpdir(), 'proj_' + process.pid + '.html');
fs.writeFileSync(F, fs.readFileSync(F0, 'utf8').replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,C,E0,lienCode,lienOuvrir,ecartsProjet,impFaire,idx,upd,multi,cas,effets,show});'));
let ko = 0, n = 0;
const ok = (t, v, d = '') => { n++; if (!v) ko++; if (!v || process.env.TOUT) console.log(v ? 'ok ' : 'KO ', t, d); };
(async () => {
  const b = await chromium.launch();
  const page = async o => {
    const p = await (await b.newContext(o)).newPage(); p.on('pageerror', e => ok('erreur ' + e.message, false));
    p.pret = async () => { await p.waitForTimeout(120); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 120000 }); };
    p.va = async l => { await p.evaluate(l => lienOuvrir('#v=' + D.versions[0].v + '&' + l), l); await p.pret(); };
    p.vu = () => p.evaluate(() => ({ e: ecartsProjet().map(x => x.id + ':' + x.par).sort().join(' '), al: document.querySelector('#al').textContent, ask: document.querySelector('#ask').textContent, sit: __S.sit, rep: __S.rep, code: lienCode(), n: effets().q.n }));
    await p.goto('file://' + F); await p.pret(); return p;
  };
  const ordi = async () => {
    const p = await page({ viewport: { width: 1440, height: 900 } });
    /* choisir le projet puis chaque ville, à la souris : rien n'est retiré */
    const clic = async (m, k) => { await p.click(`[data-m=${m}]`); await p.click(`#menu [data-k="${k}"]`); await p.pret(); await p.keyboard.press('Escape'); };
    await clic('pj', 'rep');
    let x = await p.vu(); ok('le projet garde la ville choisie', x.rep && x.sit === 'aujourdhui' && /chantier/.test(x.al), x.al);
    for (const s of ['definitive', 'rouverte', 'definitive']) { await clic('sit', 'sit:' + s); x = await p.vu(); ok('le projet reste avec ' + s, x.rep && x.sit === s && /République/.test(x.ask)); }
    if (O) await p.screenshot({ path: `${O}/projet_ordi.png` });
    await p.click('[data-al=prj]'); await p.waitForTimeout(400);
    if (O) await p.screenshot({ path: `${O}/projet_ou.png` });
    await p.click('[data-al=rouv]'); await p.pret(); x = await p.vu(); ok('« Rouvrir la traversée » fait tomber l\'alerte', x.rep && x.sit === 'rouverte' && !x.e && !/non respecté|bloqué par/.test(x.al + x.ask));
    await p.close();
  };
  const cas = async (S, P) => {
    const p = await page({ viewport: { width: 1300, height: 850 } });
    for (const s of S) for (const c of P) {
      const l = `ville=${s}&plan=${c}&heure=peak&rep=1`; await p.va(l); const x = await p.vu(), ferme = s !== 'rouverte';
      ok(l + ' : ville', /voie:ville/.test(x.e) === ferme && /detour:ville/.test(x.e) === ferme, x.e);
      ok(l + ' : alerte', /non respecté/.test(x.al) === !!x.e && /bloqué par/.test(x.ask) === !!x.e, x.al);
      if (/^1|^0/.test(c)) ok(l + ' : ce plan ne touche pas le projet', !/plan/.test(x.e), x.e);
      if (c === '2') ok(l + ' : filtres sur un itinéraire de remplacement', /remplacement:plan/.test(x.e) && /rue des Cités/.test(x.al), x.al);
      if (c === '0' || c === '1') ok(l + ' : 5 tirages', x.n === 5, x.n);
      ok(l + ' : lien', x.code.includes('rep=1') && x.code.includes('ville=' + s), x.code);
      if (ferme && c === '1') {
        const t = await p.evaluate(() => { impFaire(); const e = document.getElementById('imp'), t = e.textContent; e.innerHTML = ''; e.hidden = true; return t; });
        ok(l + ' : fiche', /projet avenue de la République \(non respecté\)/.test(t) && /alors que le projet/.test(t));
        await p.evaluate(() => show('res')); ok(l + ' : détail et sources', /ne respecte pas le projet/.test(await p.locator('#pane').innerText()) && (await p.locator('#pane a[href*="ssd.fr"]').count()) > 0); await p.click('#dlgx');
      }
      await p.va(l.replace('&rep=1', '')); const y = await p.vu(); ok(l + ' : sans le projet, pas d\'alerte', !y.e && !/non respecté|bloqué par/.test(y.al + y.ask));
    }
    await p.close();
  };
  const rues = async () => {
    const p = await page({ viewport: { width: 1300, height: 850 } });
    const essai = async (nom, a, veut, dir = '', sc = '') => {
      const k = await p.evaluate(([nom, a]) => { const r = D.projet.regles.flatMap(x => x.brins).find(i => D.sim.names[E0[i][14]] === nom && C[E0[i][13]]?.nom === nom); return r != null ? C[E0[r][13]].id : null; }, [nom, a]);
      await p.va(`ville=rouverte&plan=0&heure=peak&rep=1&rues=${k}.${a}.${dir}.${sc}`); const x = await p.vu(); ok(`${nom}, ${a} ${dir}`, x.e === veut, `${k} ${x.e} | ${x.al}`);
    };
    await essai('Rue des Cités', 'filter', 'remplacement:rue');
    await essai('Rue des Cités', 'calm20', '');
    await essai('Rue Sadi Carnot', 'oneway', 'remplacement:rue', 'we', 'rue');
    await essai('Rue Sadi Carnot', 'oneway', '', 'ew', 'rue');
    await essai('Rue Ferragus (est)', 'ferme', 'detour:rue');
    await essai('Avenue de la République', 'ferme', 'bus:rue voie:rue');
    await p.close();
  };
  const tel = async () => {
    const p = await page(devices['iPhone 13']); await p.va('ville=definitive&plan=1&heure=peak&rep=1');
    ok('téléphone : pas de débordement', (await p.evaluate(() => document.documentElement.scrollWidth - innerWidth)) <= 0);
    ok('téléphone : alerte courte', (await p.locator('#al > div').first().boundingBox()).height < 100);
    if (O) await p.screenshot({ path: `${O}/projet_tel.png` });
    await p.click('[data-al=prjd]'); ok('téléphone : « Pourquoi » ouvre le détail', /ne respecte pas le projet/.test(await p.locator('#pane').innerText()));
    if (O) await p.screenshot({ path: `${O}/projet_tel_detail.png` }); await p.close();
  };
  await Promise.all([ordi(), rues(), tel(), cas(['aujourdhui', 'definitive'], ['0', '1', '1c', '2']), cas(['rouverte'], ['0', '1', '1b', '1c', '2', '4'])]);
  await b.close(); fs.unlinkSync(F); console.log(`projet République : ${n} contrôles, ${ko} erreur(s)`); process.exit(ko ? 1 : 0);
})();
