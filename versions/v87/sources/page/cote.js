/* ---------- résumé en bas ou à droite (v87) ----------
   La ville est presque carrée : sur un écran large, le résumé à droite laisse plus de hauteur à la carte.
   Un bouton dans le résumé le déplace. Le bas reste la place d'ouverture. L'apparence est dans style.css (body.cote), à partir de 900 pixels de large et si la fenêtre est plus large que haute ; sinon, le bouton est caché, car la ville serait plus petite.
   Rien n'est écrit dans le navigateur : le choix dure tant que la page est ouverte. */
const coteIcone = d =>
  `<svg width="18" height="14" viewBox="0 0 18 14" aria-hidden="true"><rect x="1" y="1" width="16" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="${d ? 'M11.5 1h5.5v12h-5.5z' : 'M1 8.5h16V13H1z'}" fill="currentColor"/></svg>`;
function cote(d) {
  document.body.classList.toggle('cote', d);
  $('b_cote').innerHTML = coteIcone(!d) + (d ? 'Résumé en bas' : 'Résumé à droite');
  document.querySelector('footer').scrollTop = 0;
  /* la carte change de taille : l'observateur de depart.js recadre la ville si la vue n'a pas bougé. Une rue regardée de près reste au centre. */
}
$('b_cote').onclick = () => cote(!document.body.classList.contains('cote'));
cote(false);
