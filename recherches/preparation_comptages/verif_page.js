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
