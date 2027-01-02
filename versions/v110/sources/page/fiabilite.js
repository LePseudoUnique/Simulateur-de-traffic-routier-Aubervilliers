/* ---------- note de fiabilité de chaque point de comptage (v79) ----------
   Les notes sont calculées à la construction par sources/fiabilite.js, à partir de calcul/points_de_comptage.csv et calcul/reglages_note.csv. */
const FI = D.notes,
  NOTES = ['Bonne', 'Passable', 'Mauvaise'];
const lienS = (u, t) => `<a href="${u}" target="_blank" rel="noopener" style="color:var(--link)">${t}</a>`;
const dec1 = x => x.toFixed(1).replace('.', ',');
const noteI = n => `<span class="note n${n}">${NOTES[n]}</span>`;
const versFi = p => (/^[aeo]/.test(p.vers) ? "vers l'" : 'vers le ') + p.vers;
const FG = [
  ['Comptages réels', p => p.nat === 'compte'],
  ["Étude Systra, volumes utilisés pour régler le modèle", p => p.nat === 'etude' && p.reg],
  ["Étude Systra, volumes non utilisés", p => p.nat === 'etude' && !p.reg],
].map(([t, f]) => ({ t, l: FI.points.filter(f) }));
const nbNote = (l, n, k = 'niv') => l.filter(p => p[k] === n).length;
/* une ligne par point de la rue cliquée : les deux sens au point le plus proche (800 m au plus), un vrai comptage d'abord */
function noteRue(i) {
  const c = C[i],
    noms = c.nom.split(' / ');
  if (c.nom === '(sans nom)') return '';
  const l = FI.points
    .filter(p => p.rue.split(' / ').some(n => noms.includes(n)))
    .map(p => ({ p, d: Math.min(...c.coords.map(x => map0(p.c, x))) }))
    .filter(x => x.d < 800)
    .sort((a, b) => (a.p.nat === 'etude') - (b.p.nat === 'etude') || a.d - b.d);
  if (!l.length) return '';
  const loin = l[0].d > 150 ? `Point le plus proche : à ${Math.round(l[0].d / 50) * 50} m. ` : '';
  const r = l.filter(x => x.p.nat === l[0].p.nat && map0(x.p.c, l[0].p.c) < 40).map(x => x.p);
  return `<div class="fia"><h3>Fiabilité du modèle dans cette rue</h3>${r
    .map(
      p =>
        `<p>${noteI(p.niv)} ${versFi(p)} : ${nf(p.mod)} voitures par heure dans le modèle, ${nf(p.obs)} ${p.nat === 'compte' ? 'selon le comptage de ' + p.an : "selon l'étude Systra"}.</p>`,
    )
    .join('')}<p class="meta">${loin}À l'heure de pointe, avant le chantier. <button class="lien" data-fia="1">Comprendre la note</button></p></div>`;
}
/* ---------- vérification avec la carte du Département ----------
   Chiffres : calcul/verification_departement.csv, calculés à la construction par sources/verification.js. Aucun ne sert au réglage. */
function verifDep() {
  const V = D.verif;
  if (!V) return '';
  const g = p => Math.sqrt((2 * (p.mod - p.obs) ** 2) / (p.mod + p.obs || 1)),
    n = p => (g(p) < FI.seuil_bonne ? 0 : g(p) < FI.seuil_mauvaise ? 1 : 2),
    ok = V.points.filter(p => n(p) === 0).length,
    rem = V.points.filter(p => p.rem);
  return (
    h2t('Autre vérification : la carte du Département', `${ok} portions de rue sur ${V.points.length} bien reproduites`) +
    `<p>Le Département publie le nombre de véhicules par jour sur ses routes. Ces chiffres <b>n'ont pas servi au réglage</b> du modèle. Sur ${V.points.length} portions de rue, ${ok} sont bien reproduites.</p>` +
    `<p class="meta">Source : ${lienS('https://seinesaintdenis.fr/ecologie-et-amenagement/carte-des-trafics-moyens-journaliers/', 'Département de la Seine-Saint-Denis, Comptage de véhicules sur routes départementales, carte 2024')} (${lienS('https://seinesaintdenis.fr/vp/wp-content/uploads/2024/11/tmja2024.pdf', 'PDF')}), lue à l'écran. Trafic moyen journalier annuel, deux sens réunis, hors vacances scolaires. L'année est celle de la mesure. Par heure : ${Math.round(100 * V.part_pointe)} % du total du jour. La moyenne de la carte compte aussi les week-ends, le modèle représente l'heure de pointe : la comparaison est approchée.</p>` +
    tb(
      th('Rue', 'Carte', 'Modèle', 'Note'),
      [...V.points]
        .sort((a, b) => n(b) - n(a) || a.lieu.localeCompare(b.lieu, 'fr'))
        .map(p => tr(`${esc(p.lieu)}<br><small class="tag">${nf(p.j)} véhicules par jour en ${p.an}${p.rem ? ' (voir ci-dessous)' : ''}</small>`, nf(p.obs), nf(p.mod), noteI(n(p)))),
    ) +
    (rem.length ? `<ul class="lfia">${rem.map(p => `<li><b>${esc(p.lieu)}.</b> ${esc(p.rem)}</li>`).join('')}</ul>` : '')
  );
}
function notePane() {
  const re = FG[0].l,
    ca = FI.points.filter(p => p.nivc != null),
    caR = ca.filter(p => p.nat === 'compte'),
    pbas = re.filter(p => p.nivbas != null),
    pc = x => Math.round(100 * x) + ' %',
    et = FI.points.filter(p => p.nat === 'etude'),
    s5 = nf(FI.seuil_bonne),
    s10 = nf(FI.seuil_mauvaise);
  const lignes = l =>
    tb(
      th('Rue', l[0].nat === 'compte' ? 'Compté' : 'Étude', 'Modèle', 'GEH', 'Note'),
      [...l]
        .sort((a, b) => a.rue.localeCompare(b.rue, 'fr') || a.geh - b.geh)
        .map(p =>
          tr(
            `${esc(p.rue)}<br><small class="tag">${versFi(p)}${p.nat === 'compte' ? ', ' + esc(p.an) : ''}</small>`,
            nf(p.obs),
            nf(p.mod),
            dec1(p.geh),
            noteI(p.niv),
          ),
        ),
    );
  return (
    h2t('Le modèle face aux comptages', `${nbNote(re, 0)} comptages réels sur ${re.length} bien reproduits`) + `<p><b>${nbNote(re, 0)} comptages réels sur ${re.length} sont bien reproduits.</b> Le modèle donne des ordres de grandeur. Il n'atteint pas le niveau attendu d'une étude professionnelle, où au moins ${pc(FI.part_attendue)} des points ont une bonne note.</p>` +
    tb(
      th('Points comparés', 'Total', ...NOTES),
      FG.filter(g => g.l.length).map(g => tr(g.t, g.l.length, ...[0, 1, 2].map(n => nbNote(g.l, n)))),
    ) +
    `<p>L'étude Systra annonce 92 % de bonnes notes le matin et 96 % le soir, sur ses propres 50 comptages.</p>` +
    `<h3>Comment lire la note</h3><p>Le GEH compare deux trafics par heure. Il tient compte de l'écart en voitures et de l'écart en pourcentage : 50 voitures de trop comptent peu sur un boulevard, beaucoup dans une petite rue.</p>` +
    `<ul class="lfia"><li>${noteI(0)} GEH sous ${s5}</li><li>${noteI(1)} GEH entre ${s5} et ${s10}</li><li>${noteI(2)} GEH de ${s10} ou plus</li></ul>` +
    `<p>Seuils : ${lienS('https://www.gov.uk/government/publications/tag-unit-m3-1-highway-assignment-modelling', 'guide du ministère britannique des transports')}, repris par l'étude Systra. ${lienS('https://sumo.dlr.de/docs/Tools/Turns.html', 'SUMO')} utilise aussi le seuil de 5.</p>` +
    FG.filter(g => g.l.length)
      .map(
        (g, i) =>
          h2t(g.t, `${nbNote(g.l, 0)} bonnes notes sur ${g.l.length}`) + `<p>${
            [
              `Voitures par heure. Seuls des totaux par jour sont publiés : l'heure de pointe est prise à ${pc(FI.part_pointe)} de la journée. Ces comptages ont servi à régler le modèle.`,
              "Voitures par heure, moyenne du matin et du soir. Ce ne sont pas des comptages : ce sont les résultats d'un autre modèle, lus sur ses cartes à 20 % près.",
              "Même source. Ces volumes n'ont pas servi au réglage, mais beaucoup sont proches d'un point utilisé.",
            ][i]
          }</p>` + lignes(g.l),
      )
      .join('') +
    (ca.length
      ? h2t('Le test le plus sévère', `${nbNote(caR, 0, 'nivc')} bonne note sur ${caR.length} comptages réels`) + `<p>On cache au modèle tous les chiffres d'une route, puis on lui demande de les deviner. C'est ce qui ressemble le plus à une rue sans comptage. <b>Comptages réels : ${nbNote(caR, 0, 'nivc')} bonne note sur ${caR.length}.</b></p>` +
        tb(
          th('Rue', 'Compté ou étude', 'Deviné', 'GEH', 'Note'),
          ca.map(p => tr(`${esc(p.rue)}<br><small class="tag">${versFi(p)}, ${p.nat === 'compte' ? 'comptage réel' : 'étude Systra'}</small>`, nf(p.obs), nf(p.cache), dec1(p.gc), noteI(p.nivc))),
        )
      : '') +
    verifDep() +
    `<h2>Ce qui peut changer ces notes</h2><ul class="lfia">` +
    (pbas.length
      ? `<li><b>La part de l'heure de pointe.</b> Le modèle et la note utilisent la même valeur : ${pc(FI.part_pointe)} de la journée, d'après deux avenues de la ville. Si la vraie part était de ${pc(FI.part_pointe_basse)}, ${nbNote(pbas, 0, 'nivbas')} comptages réels sur ${pbas.length} auraient une bonne note. Jusqu'à la version 79, le modèle utilisait 8,5 %, sans source.</li>`
      : '') +
    `<li><b>La lecture des cartes Systra.</b> Une erreur de 20 % suffit à changer la note de ${et.filter(p => !p.sur).length} points sur ${et.length}.</li>` +
    `<li><b>Le chantier.</b> Tous les chiffres datent d'avant la fermeture de l'avenue de la République. Aucune note ne vaut pour la situation d'aujourd'hui.</li>` +
    `<li><b>Le hasard des trajets.</b> Le modèle est la moyenne de ${FI.tirages} tirages.</li></ul>` +
    (FI.sans.length ? `<p>Points non notés, faute de rue correspondante dans le modèle : ${esc(FI.sans.join(', '))}.</p>` : '')
  );
}
$('card').addEventListener('click', e => e.target.closest('[data-fia]') && show('cnt'));
