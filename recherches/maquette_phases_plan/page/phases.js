/* ---------- réaliser le plan en plusieurs phases (aperçu) ----------
   Une phase = des rues modifiées ensemble, avant de passer aux suivantes. La carte montre la ville après chaque phase.
   Ne pas confondre avec les deux parties du bandeau (votre scénario, ce que l'outil suggère).
   PHD = D.phases : ordres conseillés (2, 3 ou 4 phases) et effets de chaque phase sur 5 tirages. Une répartition changée à la main est recalculée dans la page, sur un seul tirage.
   PH = { n: nombre de phases, k: phase affichée (0 = aujourd'hui), rep: { rue: phase } } */
const PHD = D.phases || null;
let PH = null;
const phCleK = k => S.prop.filter(p => PH.rep[p.n] <= k).map(p => p.n).sort().join('|'),
  phRues = k => S.prop.filter(p => PH.rep[p.n] === k),
  phPossible = () => !!PHD && S.sc === 1 && S.sit === 'aujourdhui' && S.prd === 'peak' && !S.rep && !S.l15 && !S.rules.length && S.prop.length === X_.su.length,
  phVu = e => !PH || PH.rep[nomB(e)] <= PH.k,
  phNeuf = e => !!PH && PH.rep[nomB(e)] === PH.k,
  phConseil = () => PHD.ordres[PH.n],
  phModifie = () => phConseil().some((l, i) => l.some(n => PH.rep[n] !== i + 1));
/* demande au moteur pour la ville après la phase k */
function phDemande(k, base) {
  const P = S.prop.filter(p => PH.rep[p.n] <= k);
  if (P.length === S.prop.length) return base;
  if (!P.length) return { ...base, sc: 0, plan: null, bans: null };
  const x = planListe(S.sit, P, S.mel);
  return { ...base, sc: 1, plan: null, bans: null, dose: { brins: x.brins, lent: x.lent, parts: x.parts } };
}
/* effets de la phase k : 5 tirages calculés d'avance, sinon le calcul de la page, sinon null */
function phEtat(k) {
  const x = PHD.etats[phCleK(k)];
  if (x) return { ...Object.fromEntries(['q', 'loc', 'vcom', 'int'].map(q => [q, effet(...x[q], PHD.n)])), plus: x.plus, moins: x.moins, n: PHD.n };
  const m = RESU.get(JSON.stringify(phDemande(k, demandeBase(S))));
  if (!m || m.err) return null;
  const c = calc(m.b),
    g = (q, v) => effet(v, mediane(pourMarge(IN.pk).map(z => z[q][1])), 1, 1),
    f = ref => i => (ref ? m.b.refS0 : m.b.ev).segFlow[i] * m.b.ev.scaleMult;
  return { q: g('q', c.dQ), vcom: g('vcom', c.dV), loc: g('loc', ecartP(kmPetites(m.b), kmPetites(m.b, 1))), int: g('int', c.dT[3]), ...RUES.bilan(LR, [{ r: RUES.moyennes(LR, f(1)), a: RUES.moyennes(LR, f(0)) }]), n: 1 };
}
/* rues chargées pendant la phase k mais plus dans le plan complet */
function phPassage(k) {
  const x = phEtat(k),
    f = phEtat(PH.n);
  if (!x || !f || !k || k === PH.n) return [];
  return x.plus.filter(r => !f.plus.some(z => z[0] === r[0]));
}
/* à surveiller : une gêne de passage, ou un transit qui augmente */
const phRisque = k => phPassage(k).length > 0 || phEtat(k)?.q.s > 0;
const phPct = e => `<b class="${e.s < 0 ? 'dn' : e.s > 0 ? 'up' : ''}">${e.s ? pct(e.m) : 'pas net'}</b>`;
function phBarre() {
  if (!PH) return;
  const mod = phModifie();
  $('phh').innerHTML = `<b>Nombre de phases</b> <span class="pick" role="group" aria-label="Nombre de phases">${Object.keys(PHD.ordres).map(n => `<button data-pn="${n}" aria-pressed="${+n === PH.n}">${n}</button>`).join('')}</span><span class="phe">${mod ? 'Ordre modifié par vous. <button class="lk" data-praz>Revenir à l\'ordre conseillé</button>' : "Ordre conseillé par l'outil"}</span>`;
  $('phf').innerHTML = Array.from({ length: PH.n + 1 }, (_, k) => {
    const x = k ? phEtat(k) : null,
      r = k && phRisque(k),
      nb = phRues(k).length;
    return `<button data-ph="${k}" aria-current="${k === PH.k ? 'step' : 'false'}" class="${k < PH.k ? 'fait' : ''}"><i>${k || ''}</i><span><b>${k ? `Phase ${k}${k === PH.n ? '<em>, plan complet</em>' : ''}` : "Aujourd'hui"}</b>${k ? `<small class="nbr">${plur(nb, 'rue à modifier', 'rues à modifier')}</small>` : ''}<small>${k ? (x ? `Transit ${phPct(x.q)}` : 'Calcul en cours…') : 'Point de comparaison'}</small>${r ? '<small class="ris">À surveiller</small>' : ''}</span></button>`;
  }).join('');
  const un = Array.from({ length: PH.n }, (_, i) => phEtat(i + 1)).some(x => x?.n === 1);
  $('phn').innerHTML = `Transit dans les rues de quartier, comparé à aujourd'hui, à l'heure de pointe. ${un ? 'Ordre modifié : les nouvelles phases sont calculées sur un seul tirage, donc moins sûres.' : `Moyenne de ${PHD.n} tirages.`} Les travaux eux-mêmes (rues barrées, durée) ne sont pas comptés.`;
}
/* colonne de droite : la phase affichée */
function phReponse() {
  const k = PH.k,
    x = k ? phEtat(k) : null,
    f = phEtat(PH.n),
    sel = p => `<select data-pr="${esc(p.n)}" aria-label="Phase de ${esc(p.n)}">${Array.from({ length: PH.n }, (_, i) => `<option value="${i + 1}" ${PH.rep[p.n] === i + 1 ? 'selected' : ''}>Phase ${i + 1}</option>`).join('')}</select>`,
    lg = p => `<li><span class="sg">${sign('oneway', 24, { direction: dirsP(p)[0] })}</span><span>${esc(p.n)}<small>Sens unique ${esc(sensP(p))}</small></span>${sel(p)}</li>`;
  if (!k) {
    const c = PHD.choix[PH.n];
    $('say').innerHTML = `Avant la première phase <small>aucune rue modifiée</small>`;
    $('res').innerHTML = `<div class="phr"><h3>Pourquoi cet ordre ?</h3><p>${c.texte}</p><p>Chaque phase compte à peu près le même nombre de rues. Vous pouvez déplacer une rue d'une phase à l'autre : l'outil refait le calcul.</p></div><div class="phr">${Array.from({ length: PH.n }, (_, i) => `<h3>Phase ${i + 1}</h3><p>${phRues(i + 1).map(p => esc(p.n)).join(', ') || 'Aucune rue.'}</p>`).join('')}</div>`;
    return;
  }
  $('say').innerHTML = `Après la phase ${k} <small>${k === PH.n ? 'le plan est complet' : `${S.prop.filter(p => PH.rep[p.n] <= k).length} rues modifiées sur ${S.prop.length}`}</small>`;
  const rues = `<div class="phr"><h3>Rues à modifier pendant cette phase</h3>${phRues(k).length ? `<ul class="phl">${phRues(k).map(lg).join('')}</ul>` : '<p>Aucune rue dans cette phase.</p>'}</div>`;
  if (!x || !f) {
    $('res').innerHTML = rues + '<div class="phr"><p>Calcul de la ville en cours…</p></div>';
    return;
  }
  const g = [
      [x.q, 'transit dans les rues de quartier'],
      [x.loc, 'voitures dans les petites rues'],
      [x.vcom, 'voitures dans la ville'],
      [x.int, 'durée des trajets en voiture dans la ville'],
    ],
    bon = g.filter(([e]) => e.s < 0).map(([e, t]) => [pct(e.m), t]),
    mau = g.filter(([e]) => e.s > 0),
    fini = n => Array.from({ length: PH.n - k }, (_, i) => k + 1 + i).find(j => !phEtat(j)?.plus.some(z => z[0] === n)),
    pas = phPassage(k),
    reste = x.plus.filter(r => !pas.includes(r)),
    lr = (r, t) => `<li><button class="lk" data-rue="${r[4]}">${esc(r[0])}</button><span>de ${nf(r[1])} à ${nf(r[2])} voitures par heure</span><em>${t}</em></li>`;
  $('res').innerHTML =
    rues +
    `<div class="phr">${gainsHtml(bon, true)}${x.moins.length ? `<p class="phm">${x.moins.length > 1 ? 'Rues nettement plus calmes' : 'Rue nettement plus calme'} : ${x.moins.map(r => esc(r[0])).join(', ')}.</p>` : ''}</div>` +
    `<div class="phr deg"><h3>Ce qui se dégrade</h3>${mau.length ? `<ul class="phd">${mau.map(([e, t]) => `<li><b class="up">${pct(e.m)}</b> ${t}</li>`).join('')}</ul>` : ''}${
      x.plus.length
        ? `<ul class="phd">${pas.map(r => lr(r, fini(r[0]) ? `Gêne de passage : se calme à la phase ${fini(r[0])}` : 'Gêne de passage')).join('')}${reste.map(r => lr(r, k === PH.n ? '' : `Reste plus chargée dans le plan complet : ${nf(f.plus.find(z => z[0] === r[0])[2])} voitures par heure`)).join('')}</ul>`
        : mau.length ? '' : '<p>Aucune dégradation nette.</p>'
    }</div>`;
}
/* la phase k à l'écran, les autres calculées ensuite sans attendre */
function phAller(k) {
  PH.k = k;
  phBarre();
  phReponse();
  run();
  prevus = Array.from({ length: PH.n }, (_, i) => phDemande(i + 1, demandeBase(S)));
  lancer();
}
function phOrdre(n) {
  PH.n = n;
  PH.rep = Object.fromEntries(phConseil().flatMap((l, i) => l.map(x => [x, i + 1])));
}
function phases(o, k = 1) {
  if (!!o === !!PH) return;
  if (o) {
    if (PR || RC || !phPossible()) return;
    if (JO) journee(false);
    shut();
    closeCard();
    PH = { n: 3, k, rep: {}, lens: S.lens };
    phOrdre(3);
    S.lens = 'delta';
    S.rid = false;
  } else {
    S.lens = PH.lens;
    PH = null;
    prevus = [];
  }
  document.body.classList.toggle('phases', !!o);
  $('phases').hidden = !o;
  lens();
  phBarre(); /* la frise prend sa hauteur avant de recadrer la ville */
  map.invalidateSize({ animate: false });
  home();
  o ? phAller(k) : run();
  document.querySelector('footer').scrollTop = 0;
  (o ? $('phf').querySelector(`[data-ph="${k}"]`) : $('b_ph'))?.focus({ preventScroll: true });
}
$('phx').onclick = () => phases(false);
$('phases').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.dataset.ph != null) {
    phAller(+b.dataset.ph);
    $('phf').querySelector(`[data-ph="${PH.k}"]`).focus({ preventScroll: true });
    document.querySelector('footer').scrollTop = 0;
  }
  if (b.dataset.pn || 'praz' in b.dataset) {
    phOrdre(+(b.dataset.pn || PH.n));
    phAller(Math.min(PH.k, PH.n));
  }
});
document.querySelector('footer').addEventListener('change', e => {
  const n = e.target.dataset.pr;
  if (!PH || !n) return;
  PH.rep[n] = +e.target.value;
  phAller(PH.k);
  toast(`${n} : déplacée en phase ${PH.rep[n]}.`, false);
});
document.querySelector('footer').addEventListener('click', e => {
  if (e.target.id === 'b_ph') phases(true);
});
/* le bandeau parle du plan entier : l'ouvrir referme les phases */
$('ask').addEventListener('click', () => PH && phases(false), true);
['m_jour', 'n_jour', 'm_rue', 'n_rue', 'm_traj', 'n_traj', 'm_dir', 'n_dir', 'b_pres'].forEach(i => $(i)?.addEventListener('click', () => PH && phases(false), true));
