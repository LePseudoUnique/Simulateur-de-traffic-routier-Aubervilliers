/* ---------- CO2 et accidents (v81) ----------
   Plan publié : moyenne de 5 tirages, de 6 h à 22 h (climat_tirages.js). Rue modifiée ou autre réglage : calcul affiché, un seul tirage, à l'heure affichée, marge habituelle des plans publiés.
   Un gain n'est annoncé en première page que s'il est net ET s'il reste une baisse nette sans aucun trajet supposé supprimé ou reporté (vélo, bus, ligne 15). Le reste est dans le détail.
   Accidents : comptés dans la ville seulement. Si le trafic augmente au total, une partie du risque peut être déplacée chez les voisins : pas d'annonce. */
const CK = D.climat || null,
  CT = CK?.tirages || null;
const moyC = a => a.reduce((x, y) => x + y, 0) / a.length,
  etC = a => (a.length > 1 ? Math.sqrt(a.reduce((x, y) => x + (y - moyC(a)) ** 2, 0) / (a.length - 1)) : 0);
/* écart de CO2 en kg sur tout le réseau calculé, comparé aux émissions des voitures dans la ville */
function ecartCo2(L, nom) {
  const d = L.map(r => r.co2[nom][0] - r.co2.ref[0]),
    m = moyC(d),
    b = moyC(L.map(r => r.co2.ref[1])),
    acc = d.filter(v => Math.sign(v) === Math.sign(m)).length / d.length;
  return { m, sd: etC(d), base: b, s: sens([(100 * m) / b, (100 * etC(d)) / b, acc], 1) };
}
function ecartAcc(L, nom) {
  const x = CLIM.ecartRisque(L.map(r => r.acc[nom]));
  return { ...x, s: sens([(100 * x.m) / x.avant, (100 * x.sd) / x.avant, x.acc], 1) };
}
/* solide : la baisse est nette, et elle le reste sans aucun report (même règle, même marge) */
const solide = (x, v) => x.s < 0 && v?.s < 0,
  deplace = c => c.complet.co2.s > 0 || c.fixe?.co2.s > 0,
  regle = o => {
    o.co2ok = solide(o.complet.co2, o.fixe?.co2);
    o.dep = deplace(o);
    o.accok = solide(o.complet.acc, o.fixe?.acc) && !o.dep;
    return o;
  };
/* calcul affiché, refait sans aucun trajet supposé supprimé ou reporté : le modèle peut retirer des trajets quand la durée augmente. Fait à part, après l'affichage. */
const CN = new Map();
let cOuv = null,
  cAtt = null;
function sansReport() {
  if (JO || PH) return null;
  const d = { ...demande(S), nul: 1 },
    k = JSON.stringify(d);
  if (CN.has(k)) return CN.get(k);
  if (cAtt) return null;
  if (!cOuv) {
    cOuv = ouvrier(false);
    cOuv.onmessage = ({ data: m }) => {
      garder(CN, cAtt, m.err ? 'erreur' : m.b, 6);
      cAtt = null;
      if (JO || busy || !B) return;
      answer();
      if ($('dlg').open && ['res', 'cli'].includes(tab)) pane();
    };
    cOuv.onerror = () => {
      cOuv.terminate();
      cOuv = null;
      if (cAtt) garder(CN, cAtt, 'erreur', 6);
      cAtt = null;
    };
  }
  cAtt = k;
  cOuv.postMessage(avecRef(d));
  return null;
}
function climat() {
  if (!CK || !changed() || !B) return null;
  const c = casPub(),
    L = c && CT?.sit[S.sit]?.[c];
  if (L) {
    const o = { n: L.length, jour: true };
    for (const nom of ['complet', 'velo', 'fixe']) o[nom] = { co2: ecartCo2(L, nom), acc: ecartAcc(L, nom) };
    return regle(o);
  }
  /* calcul affiché : un tirage */
  const P = CK.parametres.co2,
    N = D.sim.nodes,
    tous = CT ? Object.entries(CT.sit).flatMap(([k, x]) => pourMarge(x, k)) : [],
    H = CT ? Object.entries(CT.niveaux).reduce((s, [v, n]) => s + v * n, 0) : 1,
    mc = mediane(tous.map(L => ecartCo2(L, 'complet').sd)) / H,
    ma = mediane(tous.map(L => ecartAcc(L, 'complet').sdT)),
    r = CLIM.co2(E0, N, B.refS0, P),
    seul = b => {
      const f = z => i => z.segFlow[i] * z.scaleMult,
        a = CLIM.co2(E0, N, b.ev, P),
        k = CLIM.ecartRisque([CLIM.risque(CK.risque, f(b.refS0), f(b.ev))], ma),
        m = a[0] - r[0];
      return {
        co2: { m, sd: mc, base: r[1], s: tous.length ? sens([(100 * m) / r[1], (100 * mc) / r[1], 1], 1) : 0 },
        acc: { ...k, s: tous.length ? sens([(100 * k.m) / k.avant, (100 * k.sd) / k.avant, k.acc], 1) : 0 },
      };
    },
    n = sansReport(),
    o = { n: 1, jour: false, complet: seul(B), fixe: n && n !== 'erreur' ? seul(n) : null, attente: !n };
  return regle(o);
}
const kgC = x => {
    const p = 10 ** Math.max(0, Math.floor(Math.log10(Math.abs(x) || 1)) - 1);
    return Math.abs(x) >= 1000 ? nf(Math.abs(x) / 1000, 1) + ' t' : nf(Math.round(Math.abs(x) / p) * p) + ' kg';
  },
  nbA = x => nf(Math.abs(x), Math.abs(x) < 10 ? 1 : 0),
  quandC = c => (c.jour ? 'par jour, de 6 h à 22 h' : "par heure, à l'heure affichée");
/* première page : seulement les gains nets qui ne reposent pas sur une hypothèse. Calcul affiché : un seul tirage ne montre pas si le gain tient dans 4 tirages sur 5, donc aucun chiffre, seulement « fragile » */
function phraseClimat(c) {
  if (!c) return '';
  if (!c.jour && (c.co2ok || c.accok))
    return `<span class="hab" id="clim">${c.co2ok && c.accok ? 'CO2 et accidents : baisse possible, mais fragile' : c.co2ok ? 'CO2 : baisse possible, mais fragile' : 'Accidents : baisse possible, mais fragile. CO2 : pas de gain certain'}${c.co2ok && !c.accok ? '. Accidents : pas de gain certain' : ''}. Calculé une seule fois. <button class="lk" data-det="clim">Voir l'estimation</button></span>`;
  const a = c.complet.acc,
    x = c.complet.co2,
    t = [];
  if (c.co2ok) t.push(`environ <b>${kgC(x.m)}</b> de CO2 en moins ${quandC(c)} (± ${kgC(x.sd)}, ${kgC(c.fixe.co2.m)} sans aucun report)`);
  if (c.accok) t.push(`environ <b>${nbA(a.m)}</b> accidents corporels évités par an, sur ${nf(a.avant)} (± ${nbA(a.sd)}, ${nbA(c.fixe.acc.m)} sans aucun report)`);
  return t.length ? `<span class="hab" id="clim">Potentiellement, ${t.join(', et ')}. <button class="lk" data-det="clim">Comment c'est estimé</button></span>` : c.attente ? '' : `<span class="hab" id="clim">CO2 et accidents : pas de gain certain. <button class="lk" data-det="clim">Voir l'estimation</button></span>`;
}
/* contreparties : une hausse nette est dite comme une baisse nette */
function contreClimat(c) {
  if (!c) return [];
  const x = c.complet.co2,
    a = c.complet.acc,
    l = [];
  if (x.s > 0) l.push([`CO2 +${kgC(x.m)}`, `Les voitures émettraient environ ${kgC(x.m)} de CO2 de plus ${quandC(c)} (± ${kgC(x.sd)}).`]);
  if (a.s > 0) l.push([`accidents +${nbA(a.m)} par an`, `Il y aurait environ ${nbA(a.m)} accidents corporels de plus par an (± ${nbA(a.sd)}).`]);
  return l;
}
const motC = (s, ok, att, dep, un) => (s < 0 ? (att ? 'Baisse à vérifier' : ok ? (un ? 'Baisse possible, mais fragile : calculée sur un seul tirage' : 'Baisse nette') : dep ? 'Baisse nette dans la ville, mais les voitures roulent plus au total : une partie du risque peut être déplacée hors de la ville' : 'Baisse nette, mais seulement grâce à des trajets supposés supprimés ou reportés') : s > 0 ? 'Hausse nette' : 'Pas net');
/* réponse courte, aussi prudente que la première page : une baisse due aux seuls trajets supposés supprimés n'est pas un gain */
const motCourt = (s, ok, att) => (s > 0 ? 'hausse nette' : s < 0 && att ? 'à vérifier' : s < 0 && ok ? 'baisse possible' : 'pas de gain certain');
function climatPane() {
  const c = climat();
  if (!c) return '';
  const x = c.complet.co2,
    a = c.complet.acc,
    se = (v, f) => (v < 0 ? '−' : '+') + f(v),
    lg = (l, q) => tr(l, `${se(q.co2.m, kgC)} ± ${kgC(q.co2.sd)}`, `${se(q.acc.m, nbA)} ± ${nbA(q.acc.sd)}`),
    P = CK.risque.niv,
    pl = rues().plus,
    rq = (v, b) => 100 * ((Math.max(v[2], CK.risque.mini) / Math.max(v[1], CK.risque.mini)) ** b - 1),
    lien = (u, t) => `<a href="${u}" target="_blank" rel="noopener">${t}</a>`;
  return `${h2t('CO2 et accidents', `CO2 : ${motCourt(x.s, c.co2ok, c.attente)}. Accidents : ${motCourt(a.s, c.accok, c.attente)}.`, 'h_clim')}<p>${relI('ko', 14)} Simples estimations, ${c.n > 1 ? `moyenne de ${c.n} tirages ± marge` : "un seul tirage ; la marge est celle des plans publiés"}.</p>
 ${tb(th('', c.jour ? 'CO2 par jour' : 'CO2 par heure', 'Accidents par an'), [
   ...(c.velo
     ? [
         lg('<b>Effet total</b>', c.complet),
         lg('Sans report vers le vélo', c.velo),
         lg('Sans aucun report', c.fixe),
         tr('Part due au vélo', se(x.m - c.velo.co2.m, kgC), se(a.m - c.velo.acc.m, nbA)),
       ]
     : [lg('<b>Effet total</b>', c.complet), ...(c.fixe ? [lg('Sans aucun report', c.fixe)] : [])]),
 ])}
 <p><b>CO2 : ${motC(x.s, c.co2ok, c.attente, false, !c.jour).toLowerCase()}.</b> Tout le réseau calculé, ${quandC(c)}. Repère : les voitures émettent environ ${kgC(x.base)} dans la ville.</p>
 <p><b>Accidents corporels : ${motC(a.s, c.accok, c.attente, c.fixe && solide(a, c.fixe.acc) && c.dep, !c.jour).toLowerCase()}.</b> Repère : environ ${nf(a.avant)} par an dans la ville.</p>
 ${c.velo ? "<p>« Sans report vers le vélo » : sans les trajets supposés passer au vélo. « Sans aucun report » : sans aucun trajet supposé supprimé ou reporté, vers le vélo, le bus ou le métro.</p>" : ''}
 ${c.velo ? '' : c.fixe ? "<p>« Sans aucun report » : sans aucun trajet supposé supprimé ou reporté vers un autre mode.</p>" : `<p>${c.attente ? 'Calcul sans aucun report en cours. ' : ''}Aucun gain n'est annoncé en première page sans ce contrôle.</p>`}
 <h3>Rues où le risque pourrait augmenter</h3>${
   pl.length
     ? tb(
         th('Rue', RF(), 'Avec', "Risque d'accident"),
         pl.map(v => tr(`<button class="lk" data-rue="${v[4]}">${esc(v[0])}</button>`, nf(v[1]), nf(v[2]), `+${nf(rq(v, P.bas.b))} à +${nf(rq(v, P.haut.b))} %`)),
       ) + `<p>Voitures par heure. Le risque suit la hausse du trafic, pas les travaux ou la forme de la rue. Dans une rue presque vide aujourd'hui, un grand pourcentage représente peu d'accidents.</p>`
     : '<p>Aucune rue ne se charge nettement.</p>'
 }
 <details class="src"><summary>Méthode, sources et limites</summary><ul>
 <li><b>CO2.</b> Kilomètres de chaque rue du réseau calculé, détours hors de la ville compris, multipliés par la consommation à la vitesse de la rue (${lien('https://www.ecologie.gouv.fr/sites/default/files/documents/V.3.pdf', 'courbes du ministère des Transports, 2019')}), le parc roulant de 2024 (${lien('https://ccfa.fr/wp-content/uploads/2026/05/CCFA-2025-FR-53-54.pdf', 'SDES')}) et les facteurs de l'ADEME (${lien('https://data.ademe.fr/datasets/base-carboner', 'Base Carbone')}), production du carburant comprise.</li>
 <li>Toutes les voitures sont comptées comme des voitures particulières. Camionnettes, camions et démarrages à froid émettent plus. Sous ${CK.parametres.co2.vmin} km/h, la consommation est celle de ${CK.parametres.co2.vmin} km/h.</li>
 <li><b>Accidents.</b> ${nf(CK.risque.accidents)} accidents corporels de ${CK.risque.annees[0]} à ${CK.risque.annees[1]} placés sur les rues. Le nombre attendu dans une rue combine ses accidents passés et ceux des rues semblables.</li>
 <li>Quand le trafic double, le risque ne double pas : exposant ${nf(P.central.b, 2)}, de ${nf(P.bas.b, 2)} à ${nf(P.haut.b, 2)} (${lien('https://doi.org/10.1016/j.aap.2020.105668', 'Høye et Hesjevoll 2020')}, ${lien('https://doi.org/10.1016/j.ssci.2015.07.017', 'Elvik et Bjørnskau 2017')}, et données de la ville). La marge en tient compte.</li>
 <li>Seul l'effet du trafic est compté. La baisse de la vitesse, les trajets à vélo en plus et les changements de rue ne le sont pas.</li>
 <li>Net : même règle que les autres chiffres, et même sens pour les trois exposants.</li></ul></details>`;
}
