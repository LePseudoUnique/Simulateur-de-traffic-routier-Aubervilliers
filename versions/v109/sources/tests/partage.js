// Partage et fiche imprimable (v82) : aller-retour du lien, aucune adresse dans le lien ni la fiche, liens abîmés refusés, une seule page A4 pour chaque plan, aucun bilan des commerces en première page. node partage.js page.html [dossier_images]
require('./etapes.js');
require('./menus.js');
const { chromium, devices } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path');
const [, , F0, O] = process.argv, F = path.join(os.tmpdir(), 'part_' + process.pid + '.html');
fs.writeFileSync(F, fs.readFileSync(F0, 'utf8').replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,C,VL,ORDV,lienCode,lienLire,lienOuvrir,lienPoser,upd,show,impFaire,recevoir,closeCard,S_:S});Object.defineProperties(window,{JO:{get:()=>JO},B:{get:()=>B}});'));
let ko = 0, n = 0;
const ok = (t, v, d = '') => { n++; if (!v) ko++; if (!v || process.env.TOUT) console.log(v ? 'ok ' : 'KO ', t, d); };
const pret = async p => { await p.waitForTimeout(150); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 90000 }); };
const pages = b => (b.toString('latin1').match(/\/Type\s*\/Page\b(?!s)/g) || []).length;
(async () => {
  const b = await chromium.launch(), u = 'file://' + F;
  const neuf = async (o = { viewport: { width: 1300, height: 850 } }, h = '') => {
    const p = await (await b.newContext(o)).newPage();
    p.on('pageerror', e => ok('erreur ' + e.message + (e.stack || '').split('\n')[1], false));
    p.on('request', r => /^https?:/.test(r.url()) && !require('./relais_ok.js')(r) && ok('requête ' + r.url(), false));
    await p.goto(u + h); await pret(p);
    return p;
  };
  const fiche = async (p, t) => {
    const d = await p.pdf({ preferCSSPageSize: true, printBackground: true });
    const x = await p.evaluate(() => { impFaire(); const e = document.querySelector('#imp'), r = { t: e.textContent, z: +e.style.zoom || 1, svg: !!e.querySelector('svg') }; e.hidden = true; return r; });
    ok(t + ' : une page', pages(d) === 1, pages(d) + ' pages');
    ok(t + ' : lisible', x.z >= 0.8, 'réduction ' + x.z);
    ok(t + ' : texte', x.svg && /À quel point s'y fier/.test(x.t) && !/NaN|undefined|null|Infinity|\[object|&#/.test(x.t), (x.t.match(/.{30}(NaN|undefined|null|Infinity|\[object|&#).{20}/) || [''])[0]);
    if (O) fs.writeFileSync(`${O}/fiche_${t.replace(/\W+/g, '_')}.pdf`, d);
    return x.t;
  };
  const taches = [], P = process.env.PARTIE ? process.env.PARTIE.split('') : null; /* PARTIE=34 : seulement les parties 3 et 4 */
  /* 1. toutes les situations et tous les plans : fiche d'une page, première page sans bilan des commerces */
  for (const [k, sits] of [['a', ['aujourdhui']], ['b', ['rouverte', 'definitive']]])
    taches.push((!P || P.includes('1')) && (async () => {
      const p = await neuf();
      for (const sit of sits)
        for (const pl of ['0', ...(await p.evaluate(() => ORDV))]) {
          await p.evaluate(h => lienOuvrir(h), `#v=0&ville=${sit}&plan=${pl}&heure=peak`); await pret(p);
          const t = await p.locator('#res').innerText(), on = await p.locator('#b_com').count();
          ok(`${sit} ${pl} : pas de bilan des commerces`, !/commerces dont/.test(t) && !/\d+\s*commerces/.test(t));
          ok(`${sit} ${pl} : lien commerces`, (pl === '0' && sit === 'aujourdhui') || (pl === '0' && sit === 'rouverte') ? on === 0 : on === 1);
          await fiche(p, `${sit} ${pl}`);
          if (k === 'a' && pl === '1') { await p.click('#b_com'); ok('tableau complet', /dans une rue plus calme, \d+ dans une rue plus chargée/.test(await p.locator('#pane').innerText())); await p.click('#dlgx'); }
        }
    })());
  /* 2. aller-retour : l'autre page retrouve le même état et le même résultat */
  taches.push((!P || P.includes('2')) && (async () => {
    const p = await neuf(), q = await neuf();
    const R = await p.evaluate(() => { const v = C.map((c, i) => [c, i]).filter(([c]) => c._t && !c.struct && c.nom !== '(sans nom)'); return ['Rue des Cités', 'Rue Heurtault', 'Rue Paul Doumer'].map(n => v.find(([c]) => c.nom === n)[0].id); });
    const cas = {
      'une rue fermée': `ville=aujourdhui&plan=1c&heure=offpeak&rues=${R[0]}.ferme..`,
      'trois rues': `ville=rouverte&plan=1&heure=hpm&l15=1&rues=${R[0]}.oneway.sn.rue~${R[1]}.calm20..rue~${R[2]}.filter..`,
      'projet et vélo': 'ville=rouverte&plan=4&heure=peak&rep=1&velo=prudent&amorti=off',
      'heure de la journée': 'ville=aujourdhui&plan=1&heure=17',
    };
    for (const [t, c] of Object.entries(cas)) {
      await p.evaluate(h => lienOuvrir('#v=' + D.versions[0].v + '&' + h), c); await pret(p);
      const etat = () => ({ code: lienCode(), s: JSON.stringify({ ...S_, lens: 0, sel: 0, sur: 0, rid: 0 }), q: B.ev.vkmTrQuartiers, h: JO?.h });
      const a = await p.evaluate(etat);
      ok(t + ' : code relu tel quel', a.code.replace(/^v=[\d.]+&/, '') === new URLSearchParams(c).toString(), a.code);
      await q.goto('about:blank'); await q.goto(u + '#' + a.code); await pret(q);
      const z = await q.evaluate(etat);
      ok(t + ' : même scénario', z.code === a.code && z.s === a.s && z.h === a.h, z.s + '\n' + a.s);
      ok(t + ' : même résultat', Math.abs(z.q - a.q) < 1e-6 * Math.max(1, a.q), z.q + ' ' + a.q);
      await fiche(p, t);
    }
    /* clic réel : le menu change le plan, l'ancien lien quitte la barre d'adresse */
    await q.goto('about:blank'); await q.goto(u + '#' + (await p.evaluate(() => 'v=' + D.versions[0].v + '&ville=aujourdhui&plan=1c&heure=peak'))); await pret(q);
    ok('lien gardé à l\'ouverture', (await q.evaluate(() => location.hash)).includes('plan=1c'));
    await q.click('#ask [data-m=reg]'); await q.click('[data-k="dniv:0"]'); await q.click('#menu [data-k=dgo]'); await pret(q);
    ok('ancien lien retiré', !(await q.evaluate(() => location.hash)));
    await q.click('#b_part'); const v = await q.inputValue('#p_url'); ok('code du niveau choisi', /plan=(n0|0)&/.test(v), v);
    if (O) await q.screenshot({ path: O + '/partage_ordi.png' });
    await q.fill('#p_lu', 'https://exemple.fr/#' + (await p.evaluate(() => lienCode()))); await q.click('#p_ouv'); await pret(q);
    ok('scénario reçu ouvert', !(await q.locator('#part').isVisible()) && (await q.evaluate(() => lienCode())) === (await p.evaluate(() => lienCode())));
    /* beaucoup de rues modifiées : toujours une page */
    const l = await p.evaluate(() => C.filter(c => c._t && !c.struct && c.nom !== '(sans nom)').filter((c, i) => i % 40 === 0).slice(0, 18).map(c => c.id + '.calm20..').join('~'));
    await p.evaluate(l => lienOuvrir('#v=0&ville=aujourdhui&plan=2&heure=peak&rues=' + l), l); await pret(p); await fiche(p, 'dix-huit rues et 35 filtres');
  })());
  /* 3. vie privée et liens abîmés */
  taches.push((!P || P.includes('3')) && (async () => {
    const p = await neuf(), avant = await p.evaluate(() => lienCode()), f0 = await fiche(p, 'sans trajet');
    await p.click('#m_traj'); await p.waitForTimeout(200);
    for (const [i, v] of [['a', '12 rue du landy'], ['b', '30 rue danielle casanova']]) { await p.fill('#ad_' + i, v); await p.waitForTimeout(150); await p.locator(`#adl_${i} [role=option]`).first().click(); await p.waitForTimeout(150); }
    ok('trajet affiché', /min/.test(await p.locator('#moi').innerText()));
    ok('adresses absentes du lien', (await p.evaluate(() => lienCode())) === avant);
    const t = await fiche(p, 'avec un trajet saisi');
    ok('adresses absentes de la fiche', t === f0 && !/\b(12|30) rue/i.test(t));
    await p.evaluate(() => document.querySelector('#b_part').click());
    ok('adresses absentes de la fenêtre', !/casanova|\b12 rue\b/i.test(await p.evaluate(() => document.querySelector('#part').innerHTML)));
    await p.click('#p_x');
    const r = await p.evaluate(() => {
      const base = '#v=0&ville=aujourdhui&plan=1&heure=peak', id = C[0].id;
      return {
        nuls: ['', '#', 'bonjour', '#ville=__proto__&plan=1', '#ville=chantier&plan=0', '#ville=aujourdhui'].map(x => lienLire(x) === null),
        rues: ['constructor.ferme..', id + '.toString..', id + '.oneway..', id + '.oneway.<b>.', '<img src=x onerror=alert(1)>.ferme..', '~~~...'].map(x => lienLire(base + '&rues=' + encodeURIComponent(x)).S.rules.length),
        actu: lienLire(base + '&actu=9999999~a_b~1~1~0~1~0~1').actu === undefined, h: lienLire(base.replace('peak', '99')).S.prd, plan: lienLire(base.replace('plan=1', 'plan=zz')).notes.length,
      };
    });
    ok('textes étrangers refusés', r.nuls.every(Boolean), JSON.stringify(r.nuls)); ok('rues fausses ignorées', r.rues.every(x => !x), JSON.stringify(r.rues)); ok('valeurs inconnues ramenées au réglage normal', r.actu && r.h === 'peak' && r.plan === 2, JSON.stringify(r));
    /* textes de la page */
    const T = await p.evaluate(() => Object.fromEntries(['gui', 'src', 'aud', 'cmp'].map(t => (show(t), deplier(), document.querySelectorAll('#pane details').forEach(x => (x.open = true)), [t, document.querySelector('#pane').innerText]))));
    ok('guide', T.gui.length > 2500 && !/NaN|undefined|27,6|MSA|Wardrop|BPR/.test(T.gui), (T.gui.match(/.{20}(NaN|undefined|27,6|MSA|Wardrop|BPR).{20}/) || [''])[0]);
    ok('sources', !/−10 %|\+8 %|27,6/.test(T.src) && /Commerces : rue plus calme/.test(T.src));
    ok('contrôles', !/30 blocs/.test(T.aud) && /Échoué/.test(T.aud));
    ok('solidité expliquée', /Quel objectif échoue/.test(T.cmp) && /Pourquoi les filtres échouent/.test(T.cmp) && !/NaN|undefined/.test(T.cmp));
    if (O) for (const t of ['gui', 'aud', 'cmp']) { await p.evaluate(t => show(t), t); if (t === 'cmp') await p.evaluate(() => [...document.querySelectorAll('#pane h2')].find(h => /solidité/i.test(h.textContent)).scrollIntoView()); await p.screenshot({ path: `${O}/onglet_${t}.png` }); }
  })());
  /* 4. téléphone */
  taches.push((!P || P.includes('4')) && (async () => {
    const p = await neuf(devices['Pixel 7']);
    if (O) await p.screenshot({ path: O + '/tel_accueil.png' });
    await p.click('#b_part'); await p.waitForTimeout(200);
    const r = await p.evaluate(() => { const q = document.querySelector('#part').getBoundingClientRect(); return [q.left, q.right, q.top, q.bottom, innerWidth, innerHeight, document.documentElement.scrollWidth]; });
    ok('téléphone : fenêtre entière', r[0] >= 0 && r[1] <= r[4] && r[2] >= 0 && r[3] <= r[5] && r[6] <= r[4], r.join(' '));
    if (O) await p.screenshot({ path: O + '/tel_partage.png' });
    await p.click('#p_x'); await fiche(p, 'depuis un téléphone');
    await p.setViewportSize({ width: 892, height: 360 }); await pret(p);
    ok('à l\'horizontale : bouton visible', await p.locator('#b_part').isVisible() && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    if (O) await p.screenshot({ path: O + '/tel_paysage.png' });
  })());
  const res = await Promise.allSettled(taches.filter(Boolean));
  res.forEach(r => r.status === 'rejected' && ok('ARRÊT ' + r.reason.message.slice(0, 600), false));
  await b.close(); fs.unlinkSync(F);
  console.log(n + ' contrôles, ' + (ko ? ko + ' échec(s)' : 'tout est bon')); process.exit(ko ? 1 : 0);
})();
