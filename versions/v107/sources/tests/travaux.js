// Travaux datés (v105) : brins changés, règle du 15, horaires, calendrier de la ligne 15, dates modifiées, chantier ajouté, lien, journée, téléphone. node travaux.js page.html [dossier_images]
require('./etapes.js');
const { chromium, devices } = require('playwright'), fs = require('fs'), os = require('os'), path = require('path');
const [, , F0, O] = process.argv, F = path.join(os.tmpdir(), 'trv_' + process.pid + '.html');
fs.writeFileSync(F, fs.readFileSync(F0, 'utf8').replace('window.__S = S;', 'window.__S = S;Object.assign(window,{D,C,E0,idx,S_:S,lienCode,lienLire,lienOuvrir,sitM,ruesT,chantiers,compteT,changementsT,ETAT,open_,brou,journee,jMeme,laisseT:ruesT});Object.defineProperties(window,{B:{get:()=>B},JC:{get:()=>JC}});'));
let ko = 0, n = 0;
const ok = (t, v, d = '') => { n++; if (!v) ko++; if (!v || process.env.TOUT) console.log(v ? 'ok ' : 'KO ', t, d); };
const pret = async p => { await p.waitForTimeout(150); await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 240000 }); };
(async () => {
  const b = await chromium.launch();
  const neuf = async (o = { viewport: { width: 1440, height: 900 } }, h = '') => {
    const p = await (await b.newContext(o)).newPage();
    p.on('pageerror', e => ok('erreur ' + e.message + (e.stack || '').split('\n')[1], false));
    await p.goto('file://' + F + h); await pret(p); return p;
  };
  const va = async (p, h) => { await p.evaluate(x => lienOuvrir('#v=0&' + x), h); await pret(p); };
  const q = p => p.evaluate(() => [B.ev.vkmTrQuartiers, B.ev.vehCommuneH, B.ev.times[3]].join());
  const sans = 'travaux=port....1~heurtault-2....1~prevost....1';
  const P = process.env.PARTIE; /* PARTIE=2 : seulement la partie 2 (1 calcul, 2 menu et lien, 3 journée, 4 téléphone) */
  const parties = [
    (async () => {
      const p = await neuf();
      /* 1. brins : la rue du Port ne se prend plus que de la rue du Landy vers la rue Régine Gosset */
      const r = await p.evaluate(() => {
        const s = (m, x = {}) => ({ ...S_, sit: 'date', mois: m, trv: null, prd: 'peak', ...x }), E = (m, x) => ETAT.sim(D.sim, D.sim.situations[sitM(s(m, x))], null).edges,
          i = idx['13572483216_347340308'], h = idx['256242155_256242145'], ouv = (e, i) => e.filter(x => x[13] === i && x[2] & 1).map(x => D.sim.nodes[x[0]][0] < D.sim.nodes[x[1]][0] ? 'nord' : 'sud').sort().join(),
          ouv2 = (e, i) => e.filter(x => x[13] === i && x[2] & 1).map(x => D.sim.nodes[x[0]][1] < D.sim.nodes[x[1]][1] ? 'est' : 'ouest').sort().join() + ';',
          rep = e => e.filter(x => D.sim.names[x[14]] === 'Avenue de la République' && !(x[2] & 1) && !(x[11] & 4096)).length,
          m = l => l.map(x => x.id).sort().join(), eg = (a, b) => JSON.stringify(a) === JSON.stringify(b);
        return { avant: ouv(D.sim.edges, i), jan: ouv(E('2027-01'), i), fev28: ouv(E('2028-02'), i), mars28: ouv(E('2028-03'), i), dec: ouv(E('2026-12'), h), landy: ouv2(E('2026-12'), idx['256242199_256242213']) + ouv2(E('2027-01'), idx['256242199_256242213']), decSoir: ouv(E('2026-12', { prd: 'hps' }), h), janH: ouv(E('2027-01'), h),
          repJan: rep(E('2027-01')), repNov: rep(E('2027-11')), liste: m(compteT(s('2026-12')).filter(x => !x.l15)),
          loin: eg(E('2032-01'), ETAT.sim(D.sim, D.sim.situations.rouverte, null).edges) };
      });
      ok('rue du Port, deux sens sans les travaux', r.avant === 'nord,sud', r.avant);
      ok('rue du Port, vers le nord en janvier 2027', r.jan === 'nord', r.jan);
      ok('rue du Port, encore en février 2028, plus en mars', r.fev28 === 'nord' && r.mars28 === 'nord,sud', r.fev28 + ' / ' + r.mars28);
      ok('rue Heurtault barrée en décembre', r.dec === '', r.dec);
      ok('rue du Landy vers l\'est en décembre, double sens en janvier', r.landy === 'est;est,ouest;', r.landy);
      ok('rue Heurtault ouverte le soir (après 17 h 30)', r.decSoir !== '', r.decSoir);
      ok('rue Heurtault ouverte à la mi-janvier', r.janH !== '', r.janH);
      ok('République fermée en janvier, rouverte en novembre 2027', r.repJan > r.repNov, r.repJan + ' ' + r.repNov);
      ok('décembre 2026 : quatre chantiers', r.liste === 'gardinoux,heurtault-2,landy,port', r.liste);
      ok('tout fini en 2032 : la ville rouverte, brin par brin', r.loin);
      /* 2. sans les chantiers datés, un mois de 2027 rend exactement la ville d'aujourd'hui */
      for (const plan of ['0', '1', '4']) {
        await va(p, `ville=aujourdhui&plan=${plan}&heure=peak`); const a = await q(p);
        await va(p, `ville=date&mois=2027-03&${sans}&plan=${plan}&heure=peak`); const c = await q(p);
        ok(`plan ${plan} : même calcul sans les chantiers`, a === c, a + ' / ' + c);
        if (plan === '1') { await va(p, `ville=date&mois=2027-03&plan=1&heure=peak`); ok('avec la rue du Port, le calcul change', a !== (await q(p))); }
      }
      /* 3. aucun chiffre publié n'est montré comme mesuré pour une ville datée ; aucune rue en travaux n'est suggérée */
      await va(p, 'ville=date&mois=2027-03&plan=1&heure=peak');
      ok('outil : rue du Port exclue des suggestions', (await p.evaluate(() => ruesT().join())) === 'Rue du Port');
      for (const sel of ['#b_det', '#b_com']) if (await p.locator(sel).count()) { await p.click(sel); await p.waitForTimeout(200); const t = await p.locator('#pane').innerText(); ok(sel + ' : texte propre', !/NaN|undefined|\[object|Infinity/.test(t), (t.match(/.{30}(NaN|undefined|\[object|Infinity).{20}/) || [''])[0]); await p.click('#dlgx'); }
    }),
    (async () => {
      const p = await neuf();
      /* 4. menu : mois, dates, retour aux dates d'origine, lien */
      await p.click('[data-m=ctx]'); await p.click('[data-k="dsit:date"]');
      await p.selectOption('[data-tmois]', '2028-02'); ok('mois choisi', /février 2028/.test(await p.locator('#ask').innerText()));
      ok('le bloc des dates reste ouvert si le menu est redessiné aussitôt', await p.evaluate(() => { document.querySelector('#taff summary').click(); rafraichirT(); return document.getElementById('taff').open; }));
      await p.fill('[data-tau=port]', '2027-06-30'); await p.dispatchEvent('[data-tau=port]', 'change');
      ok('fin avancée : plus compté en février 2028', await p.evaluate(() => !ruesT(brou()).includes('Rue du Port')));
      await p.fill('[data-tdu=port]', '2029-01-01'); await p.dispatchEvent('[data-tdu=port]', 'change');
      ok('début après la fin : refusé', await p.evaluate(() => brou().trv.port.du === undefined && brou().trv.port.au === '2027-06-30'));
      await p.click('[data-k="tx:port"]'); ok("dates d'origine remises", await p.evaluate(() => !brou().trv?.port));
      await p.fill('[data-tau="l15-avenue-de-la-republique"]', '2028-12-31'); await p.dispatchEvent('[data-tau="l15-avenue-de-la-republique"]', 'change');
      ok('retard de la ligne 15 possible', /La traversée de l'avenue de la République est fermée/.test(await p.locator('.trv').innerText()));
      await p.click('[data-k=tcmp]'); await p.evaluate(() => document.querySelector('#go').click()); await p.waitForTimeout(300);
      await p.evaluate(() => { if (document.querySelector('.av button, #al progress')) 0; });
      if (O) await p.screenshot({ path: O + '/travaux_ordi.png' });
      const c = await p.evaluate(() => lienCode()), z = await neuf(undefined, '#' + c);
      ok('lien relu tel quel', (await z.evaluate(() => lienCode())).replace(/&plan=.*/, '') === c.replace(/&plan=.*/, '') && /travaux=l15/.test(c) && /sans=1/.test(c), c);
      /* 5. chantier ajouté depuis la carte */
      await z.evaluate(() => open_(C.findIndex(c => c.nom === 'Rue des Cités' && !c.struct))); await z.click('[data-t=add]'); await z.waitForTimeout(100);
      ok('chantier ajouté', await z.evaluate(() => ruesT(brou()).includes('Rue des Cités')));
      await z.click('[data-t="a:ab"]'); ok('sens unique daté', /sens unique/i.test(await z.locator('#card .warn').first().innerText()));
      await z.click('[data-t=x]'); ok('chantier retiré', await z.evaluate(() => !ruesT(brou()).includes('Rue des Cités')));
      /* 6. liens abîmés */
      for (const x of ['mois=2027-13', 'mois=abc&travaux=<b>.x.y.z', 'mois=2027-02&travaux=port..2027-02-31..~n0_0.ferme.2027-01-01.2027-02-01.']) {
        const o = await z.evaluate(x => { const o = lienLire('#v=1&ville=date&plan=0&heure=peak&' + x); return [o.S.mois, Object.keys(o.S.trv).length]; }, x);
        ok('lien abîmé : ' + x, /^\d{4}-(0[1-9]|1[0-2])$/.test(o[0]) && o[1] === 0, o.join());
      }
    }),
    (async () => {
      /* 7. journée : la rue Heurtault rouvre à 17 h 30, les heures de même trafic ne partagent pas un faux résultat */
      const p = await neuf(undefined, '#v=105&ville=date&mois=2026-12&plan=0&heure=17'); await p.waitForFunction(() => JC.m.size >= D.journee.heures.length, null, { timeout: 200000 });
      const r = await p.evaluate(() => { const i = idx['256242155_256242145'], f = h => JC.m.get(h).b.ev.segFlow[i]; return [f(7), f(9), f(14), f(18)]; });
      ok('journée : Heurtault vide de 8 h à 17 h 30, ouverte sinon', r[0] > 0 && r[1] < 0.01 && r[2] < 0.01 && r[3] > 0, r.join(' '));
      ok('journée : texte', !/NaN|undefined/.test(await p.locator('#jour').innerText()));
    }),
    (async () => {
      /* 8. téléphone */
      const p = await neuf({ ...devices['iPhone 13'] });
      await p.click('[data-m=ctx]'); await p.click('[data-k="dsit:date"]'); await p.click('[data-k="tm:1"]'); await p.click('#taff summary'); await p.waitForTimeout(150);
      const d = await p.evaluate(() => { const m = document.querySelector('#menu'); return [document.documentElement.scrollWidth - innerWidth, m.scrollWidth - m.clientWidth]; });
      ok('téléphone : rien ne déborde', d[0] <= 0 && d[1] <= 0, d.join());
      if (O) await p.screenshot({ path: O + '/travaux_tel.png' });
    }),
  ];
  await Promise.all(parties.map((f, i) => (!P || P.includes(i + 1)) && f()));
  await b.close(); fs.unlinkSync(F);
  console.log(`travaux : ${n - ko} sur ${n}`); process.exit(ko ? 1 : 0);
})();
