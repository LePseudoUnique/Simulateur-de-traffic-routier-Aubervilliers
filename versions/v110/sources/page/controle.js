/* ---------- contrôle sur d'autres tirages (v84) ----------
   Les chiffres publiés sont la moyenne des tirages 0 à 4. controle_tirages.js refait les mêmes cas sur 12 autres tirages (5 à 16). La page le dit quand les deux ne concordent pas.
   Règle prudente : une hausse nette au contrôle l'emporte ; une baisse ou une hausse nette que le contrôle ne retrouve pas devient « non confirmée » ; une baisse trouvée seulement au contrôle est signalée, pas annoncée. */
const CT17 = D.controleTirages || null,
  ECART_CTL = 10; /* points d'écart entre les deux moyennes à partir desquels la page le signale, même si le verdict est le même. Choix. */
function controle(q, moment = per()) {
  const c = cas(),
    a = c && CT17?.sit[S.sit]?.[moment]?.[c]?.[q]?.slice(CT17.premiers);
  if (!a || a.length < 2) return null;
  const m = a.reduce((x, y) => x + y) / a.length,
    sd = Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / (a.length - 1));
  return effet(m, sd, a.filter(x => Math.sign(x) === Math.sign(m)).length / a.length, a.length);
}
/* ajoute à un effet publié : s5 (verdict des tirages publiés), ctl (contrôle), s (verdict retenu), cas (ce que le contrôle change), dit (valeur à écrire dans les phrases), alerte (les deux ne concordent pas) */
function verifier(e, q) {
  const k = controle(q),
    o = { ...e, s5: e.s, ctl: k, dit: e, cas: '', alerte: false };
  if (!k) return o;
  /* cas : 'hausse' = seulement au contrôle, 'infirme' = pas retrouvé, 'baisse' = seulement au contrôle. Moins d'un point d'écart, ou une hausse que le contrôle trouve plus forte mais plus dispersée : rien ne change. */
  const g = Math.abs(k.m - e.m),
    meme = k.s === e.s || g < 1 || (e.s > 0 && !k.s && k.m >= e.m);
  o.cas = meme ? '' : k.s > 0 ? 'hausse' : e.s ? 'infirme' : 'baisse';
  if (o.cas === 'hausse') o.s = 1, (o.dit = k);
  if (o.cas === 'infirme') o.s = 0;
  o.alerte = !!o.cas || (g >= ECART_CTL && g >= Math.min(k.sd, e.sd));
  return o;
}
const verdictEffet = x => (x.cas && x.s !== x.s5 ? (x.s > 0 ? 'Hausse au contrôle' : 'Non confirmé') : x.s < 0 ? 'Baisse nette' : x.s > 0 ? 'Hausse nette' : 'Pas net');
const ctlTxt = x => (x.ctl ? `${x.ctl.n} autres tirages : ${pct(x.ctl.m)} ${mar(x.ctl.sd)}.` : '');
/* effet pas net dans les deux cas : les deux valeurs, pour qu'on ne lise pas « pas net » comme « pas d'effet » */
const nonNet = q => (q.ctl ? ` (${pct(q.m)} ${mar(q.sd)} sur ${q.n} tirages, ${pct(q.ctl.m)} ${mar(q.ctl.sd)} sur ${q.ctl.n} autres)` : '');
/* le transit, quand le contrôle change la conclusion */
function phraseControle(q) {
  if (!q.cas) return '';
  const p = `${pct(q.m)} ${mar(q.sd)} sur ${q.n} tirages`,
    k = `${pct(q.ctl.m)} ${mar(q.ctl.sd)} sur ${q.ctl.n} autres`;
  if (q.cas === 'hausse')
    return `Le transit augmenterait dans les rues de quartier : environ <b>${pcA(q.ctl.m)} %</b> de plus (${mar(q.ctl.sd)}), selon ${q.ctl.n} tirages de contrôle. Les ${q.n} tirages publiés donnent seulement ${pct(q.m)} (${mar(q.sd)}).`;
  if (q.cas === 'infirme') return `${q.s5 < 0 ? 'La baisse' : 'La hausse'} du transit dans les rues de quartier n'est pas confirmée : ${p}, ${k}.`;
  return `L'effet sur le transit des rues de quartier n'est pas net sur les ${q.n} tirages publiés (${pct(q.m)} ${mar(q.sd)}), mais ${q.ctl.n} autres montrent une baisse nette (${pct(q.ctl.m)} ${mar(q.ctl.sd)}).`;
}
/* même conclusion, mais une taille bien différente */
const phraseTaille = q => (q.alerte && !q.cas ? `<span class="hab" id="ctl">Taille incertaine : ${pct(q.m)} sur ${q.n} tirages, ${pct(q.ctl.m)} (${mar(q.ctl.sd)}) sur ${q.ctl.n} autres.</span>` : '');
function controlePane(x) {
  const l = [['q', 'Transit dans les rues de quartier'], ['vcom', 'Voitures dans la ville'], ['loc', 'Voitures dans les petites rues'], ['int', 'Durée des trajets en voiture dans la ville']].filter(([q]) => x[q].ctl);
  if (!l.length) return '';
  const v = s => (s < 0 ? 'baisse nette' : s > 0 ? 'hausse nette' : 'pas net'),
    c = e => `${pct(e.m)} ${mar(e.sd)}<br><small>${v(e.s5 ?? e.s)}</small>`;
  return `${h2t(`Contrôle sur ${x.q.ctl.n} autres tirages`, l.some(([q]) => x[q].alerte) ? 'Ils ne concordent pas tous' : 'Ils concordent', 'h_ctl')}${tb(th('', `${x.q.n} tirages publiés`, `${x.q.ctl.n} autres`), l.map(([q, t]) => tr(t, c(x[q]), c(x[q].ctl))))}<p>Un tirage est une répartition possible des trajets. Si les deux colonnes ne concordent pas, la conclusion est fragile. Une hausse nette au contrôle l'emporte.</p>`;
}
