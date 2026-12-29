// Chiffres mis en avant (v78) : pour chaque situation, plan et moment, une baisse n'est annoncée que si elle est nette, la marge est écrite, et les contreparties mènent au détail complet.
require('./menus.js');
// Le contrôle refait la règle à partir des tirages, sans passer par la page. node effets.js page.html dossier_images
const { chromium } = require('playwright'),
  path = require('path'),
  D = JSON.parse(require('fs').readFileSync(path.join(__dirname, '../donnees_page.json')));
const [, , F, O] = process.argv;
const net = a => {
  const r = x => +x.toFixed(2),
    m0 = a.reduce((x, y) => x + y, 0) / a.length,
    m = r(m0),
    s = r(Math.sqrt(a.reduce((x, y) => x + (y - m0) ** 2, 0) / (a.length - 1))),
    k = a.filter(v => Math.sign(v) === Math.sign(m)).length / a.length;
  return { m, sd: s, s: k < 0.8 || Math.abs(m) < 1 || Math.abs(m) < s ? 0 : Math.sign(m) };
};
/* v84 : verdict attendu après le contrôle sur les 12 autres tirages, refait à partir des 17 valeurs */
const retenu = (sit, p, c, q) => {
  const v = D.controleTirages.sit[sit][p][c][q],
    a = net(v.slice(0, 5)),
    k = net(v.slice(5)),
    g = Math.abs(a.m - k.m);
  const meme = a.s === k.s || g < 1 || (a.s > 0 && !k.s && k.m >= a.m);
  return { a, k, change: !meme, s: meme ? a.s : k.s > 0 ? 1 : 0, taille: meme && g >= 10 && g >= Math.min(a.sd, k.sd) };
};
(async () => {
  const b = await chromium.launch(),
    p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
  let ko = 0,
    n = 0;
  p.on('pageerror', e => (ko++, console.log('ERREUR', e.message)));
  const ok = (t, v, d = '') => (n++, v || ko++, console.log(v ? 'ok ' : 'KO ', t, d)),
    w = async () => {
      await p.waitForTimeout(200);
      await p.waitForFunction(() => window.__bundle && !document.body.classList.contains('busy'), null, { timeout: 200000 });
    },
    txt = i => p.locator(i).innerText(),
    clic = async (m, k) => {
      await p.click(`[data-m=${m}]`);
      await p.click(`[data-k="${k}"]`);
      await w();
    },
    lu = t => +t.match(/([−+]?)([\d\s\u202f,]+) %/).slice(1).join('').replace(/[\s\u202f]/g, '').replace('−', '-').replace(',', '.');
  /* un texte et un effet attendu : le mot dépend du sens, jamais de baisse annoncée sans baisse nette */
  const mots = (t, s) => (s < 0 ? /en moins/.test(t) && !/pas net/.test(t) : s > 0 ? /augmente/.test(t) : /pas net/.test(t));
  await p.goto('file://' + path.resolve(F));
  await w();
  const H = D.heuresTirages;
  ok('effets heure par heure présents', !!H);
  const vus = new Set();
  for (const sit of Object.keys(D.sit.sit).filter(k => k !== 'chantier')) {
    await clic('sit', 'sit:' + sit);
    for (const c of Object.keys(H.sit[sit].cas).filter(c => /^[1-5]/.test(c))) {
      await p.click('[data-m=sc]');
      const l = p.locator(/^1/.test(c) ? `[data-k="va:${c}"]` : `[data-k="sc:${c}"]`);
      if (!(await l.count())) {
        await p.keyboard.press('Escape');
        console.log('   absent du menu', sit, c);
        continue;
      }
      await l.first().click();
      await w();
      for (const prd of ['peak', 'offpeak']) {
        await clic('prd', 'prd:' + prd);
        const I = D.sit.sit[sit].ind[prd === 'peak' ? 'pk' : 'off'][c],
          V = q => retenu(sit, prd === 'peak' ? 'pk' : 'off', c, q),
          Q = V('q'),
          s = x => (x[2] < 0.8 || Math.abs(x[0]) < 1 || Math.abs(x[0]) < x[1] ? 0 : Math.sign(x[0])),
          say = await txt('#say'),
          res = await txt('#res'),
          cartes = await p.locator('#res .m').allInnerTexts(),
          t = [sit, c, prd].join(' ');
        vus.add('q' + s(I.q) + (Q.change ? '>' + Q.k.s : ''));
        ok(t + ' : verdict des 5 tirages', Q.a.s === s(I.q));
        ok(t + ' : phrase', (Q.change && !Q.s ? (Q.a.s ? /n'est pas confirmée/ : /pas net sur les 5 .*baisse nette/).test(say) && !/^Environ/.test(say) : mots(say, Q.s) && (Q.s >= 0 || /^Environ/.test(say))) && (!Q.change || (say.match(/[\d,]+ %/g) || []).some(x => Math.abs(parseFloat(x.replace(',', '.')) - Math.abs(Q.k.m)) <= (Math.abs(Q.k.m) < 10 ? 0.06 : 0.51))) && /Taille incertaine/.test(say) === Q.taille, say.split('\n')[0]);
        ok(t + ' : cartes', ['q', 'vcom', 'loc'].every((q, i) => Math.abs(lu(cartes[i]) - I[q][0]) <= 0.51 && /± \d/.test(cartes[i]) && cartes[i].includes(V(q).change && V(q).s !== s(I[q]) ? (V(q).s > 0 ? 'Hausse au contrôle' : 'Non confirmé') : s(I[q]) < 0 ? 'Baisse nette' : s(I[q]) > 0 ? 'Hausse nette' : 'Pas net') && cartes[i].includes('12 autres tirages : ') === (V(q).change || V(q).taille)));
        ok(t + ' : durée allongée dite', V('int').s <= 0 || (/Contreparties/.test(say) && /trajets en voiture/.test(say)));
        ok(t + ' : texte', !/NaN|undefined|∞|perdu/.test(say + res));
      }
      await clic('prd', 'prd:peak');
      /* la journée : une heure de pointe, une heure creuse et le total */
      const L = D.journee.heures,
        R = H.sit[sit].ref,
        A = H.sit[sit].cas[c],
        ec = ks => R[ks[0]].map((_, t) => 100 * (ks.reduce((s, k) => s + A[k][t][0], 0) / ks.reduce((s, k) => s + R[k][t][0], 0) - 1));
      await p.click('#m_jour');
      await p.waitForTimeout(150);
      if (/Pause/.test(await txt('#jlec'))) await p.click('#jlec');
      for (const h of [8, 12, 21]) {
        await p.locator('#jcur').fill(String(h - L[0].h));
        await p.waitForTimeout(120);
        const e = net(ec([L.find(x => x.h === h).k])),
          v = await txt('#jv');
        ok(`${sit} ${c} ${h} h`, Math.abs(lu(v) - e.m) <= 0.51 && /pas net/.test(v) === !e.s && /± \d/.test(v), v);
      }
      const e = net(ec(L.map(x => x.k))),
        v = await txt('#say');
      vus.add('j' + e.s);
      ok(`${sit} ${c} journée`, (e.s < 0 ? /évités/.test(v) : e.s > 0 ? /augmente/.test(v) : /pas net/.test(v)) && !/NaN|undefined|∞|perdu/.test(v), v);
      await p.click('#jx');
      await w();
    }
  }
  /* le projet République seul fait monter le transit : aucune formule favorable sur le transit */
  await clic('sit', 'sit:rouverte');
  await clic('sc', 'sc:0');
  await clic('pj', 'rep');
  await p.click('[data-m=pj]');
  {
    const say = await txt('#say');
    ok('projet République : hausse dite', /^Le transit augmente/.test(say) && /Contreparties/.test(say), say.split('\n')[0]);
    if (O) await p.screenshot({ path: O + '/effets_hausse.png' });
    await p.click('#m_jour');
    await p.waitForTimeout(300);
    const j = await txt('#say');
    ok('projet République : journée', /augmente/.test(j) && !/évités/.test(j), j);
    if (O) await p.screenshot({ path: O + '/effets_hausse_jour.png' });
    await p.click('#jx');
    await w();
  }
  console.log('sens rencontrés :', [...vus].sort().join(' '));
  if (await p.locator('#say [data-det=res]').count()) {
    await p.click('#say [data-det=res]');
    const t = await txt('#pane');
    ok('détail complet', /Contreparties et points à vérifier/.test(t) && /objectifs/.test(t) && /Temps perdu/i.test(t) && /Durée/.test(t));
    if (O) await p.screenshot({ path: O + '/effets_detail.png' });
  }
  console.log(n, 'contrôles,', ko, 'échec(s)');
  await b.close();
  process.exit(ko ? 1 : 0);
})().catch(e => (console.log('ARRÊT', e.message), process.exit(1)));
