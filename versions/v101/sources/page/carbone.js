/* ---------- CO2 absorbé par les arbres possibles (v101) ----------
   Demande de Léo du 1er janvier 2027 : relier la page « CO2 » à la végétalisation.
   Les arbres viennent de vegetal.js (mêmes réglages que la page « Végétaliser »), le calcul de ../carbone.js, les valeurs de calcul/carbone_arbres.json.
   Ce CO2 n'entre ni dans l'effet du plan, ni dans la règle qui autorise à annoncer un gain. */
const CA = D.carbone,
  caB = x => CARB.bilan(CA, x.n, x.ombre),
  caNet = x => (Math.round(x) < 0 ? '−' : '') + kgC(x),
  caDe = (a, b) => `${caNet(a).split(' ').at(-1) === kgC(b).split(' ').at(-1) ? caNet(a).replace(/ (kg|t)$/, '') : caNet(a)} et ${caNet(b)}`,
  /* CO2 des voitures dans la ville, par jour de 6 h à 22 h : plans publiés, même ville de départ */
  caVille = () => { const L = Object.values(CT?.sit[S.sit] || {})[0]; return L ? moyC(L.map(r => r.co2.ref[1])) : null; };
function carbonePane() {
  if (!CA || SEUL()) return '';
  const { libre } = vgListe(),
    a = vgSom(vgRues(libre, false)),
    b = vgSom(vgRues(libre, true)),
    un = a.n === b.n,
    M = b, /* le plus d'arbres possible : sert d'exemple et de comparaison */
    A = caB(a), B_ = caB(b),
    t = CARB.taux(CA),
    tout = vgSom(vgRues([...new Set([...libre, ...vgAutres(libre)])], true)),
    T = caB(tout),
    km = x => nf(Math.round((1000 * x) / CLIM.gkm(CA.vitesse_repere, CK.parametres.co2) / 10) * 10),
    v = caVille(),
    c = climat(),
    f = c?.jour && c.fixe?.co2.s > 0 ? c.fixe.co2.m : 0,
    moyen = VR.arbres.find(x => x.id === 'moyen'),
    parArbre = h => ((Math.PI * h ** 2) / 4) * t[1],
    lien = s => `<li>${esc(s.texte)}. <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.titre)}</a></li>`,
    lg = (n, g) => tr(n, ...(un ? [g(a, A)] : [g(a, A), g(b, B_)])),
    rep = M.n ? (a.n && !un ? `${caDe(A.an, B_.an)} par an` : `${kgC(B_.an)} par an, ${vgAr(M.n)}`) : libre.length ? 'Aucun arbre possible dans ce plan' : 'Aucune place gagnée dans ce plan',
    jour = B_.an / 365;
  return (
    h2t('CO2 absorbé par les arbres possibles', rep, 'h_carb') +
    `<p>${M.n ? `Dans les rues qui passent à sens unique, il y aurait de la place pour <b>${vgAr(M.n)}</b>${a.n ? '' : ', en remplaçant des places de stationnement'}. Une fois grands, ils absorberaient environ <b>${kgC(B_.an)} de CO2 par an</b> : autant qu'une voiture en émet en ${km(B_.an)} km.` : 'Une rue qui passe de double sens à sens unique peut laisser de la place à des arbres, qui absorbent du CO2 en grandissant.'} <button class="lk" data-det="veg">Voir les rues et les arbres</button></p>` +
    (M.n
      ? `<div class="cat">${tb(
          th('CO2', ...(un ? ['Arbres possibles'] : ['Stationnement gardé', 'Une file remplacée'])),
          [
            lg('Arbres possibles', x => nf(x.n)),
            lg('<b>Absorbé par an, arbres devenus grands</b>', (x, y) => (x.n ? `<b>${kgC(y.an)}</b><br><span class="tag">entre ${caDe(y.bas, y.haut)}</span>` : '0')),
            lg('Émis pour les planter, une seule fois', (x, y) => (x.n ? kgC(y.plante) : '0')),
            lg(`Bilan après ${CA.duree_ans} ans : absorbé, moins la plantation`, (x, y) => (x.n ? `${caNet(y.net)}<br><span class="tag">entre ${caDe(y.netBas, y.netHaut)}</span>` : '0')),
          ],
        )}</div>` +
        `<h3>Est-ce beaucoup ?</h3><p><b>Non. Ces arbres ne compensent pas le trafic.</b></p><ul><li>Les arbres absorberaient <b>${nf(jour, jour < 10 ? 1 : 0)} kg</b> par jour.${v ? ` Les voitures émettent environ <b>${kgC(v)}</b> par jour dans la ville.` : ''}</li>${f ? `<li>Si tout le monde garde sa voiture, le plan ajoute ${kgC(f)} de CO2 par jour, à cause des détours. Il faudrait environ <b>${nf(Math.round((f * 365) / parArbre(moyen.houppier) / 100) * 100)} arbres</b> pour l'absorber.</li>` : ''}</ul><p>Leur intérêt est surtout dans la rue : de l'ombre en été, et de la pluie absorbée par le sol.</p>` +
        `<h3>Comment c'est calculé</h3><ol><li><b>La taille des feuillages.</b> Vus du ciel, les ${M.n > 1 ? `${nf(M.n)} arbres devenus grands couvrent` : "feuillages de l'arbre devenu grand couvrent"} ${nf(M.ombre)} m².</li><li><b>Ce qu'ils absorbent.</b> Chaque m² de feuillage absorbe environ ${nf(t[1], 2)} kg de CO2 par an, d'après des mesures dans 28 villes américaines. ${nf(M.ombre)} × ${nf(t[1], 2)} = <b>${kgC(B_.an)} par an</b>. Un arbre de taille moyenne : environ ${kgC(parArbre(moyen.houppier))}.</li><li><b>Ce que coûte la plantation.</b> Faire pousser, livrer et planter un arbre émet environ ${nf(CA.plantation_kg.central)} kg de CO2. ${nf(M.n)} × ${nf(CA.plantation_kg.central)} = <b>${kgC(B_.plante)}</b>.</li><li><b>Le bilan après ${CA.duree_ans} ans.</b> Un jeune arbre absorbe peu. On compte donc la moitié : ${kgC(B_.an)} × ${CA.duree_ans} ans ÷ 2, moins ${kgC(B_.plante)} = <b>${caNet(B_.net)}</b>.</li></ol><p>« Entre … et … » : c'est la marge d'erreur de la moyenne américaine. À Aubervilliers, l'écart peut être plus grand.</p>`
      : `<p><b>${libre.length ? "La place gagnée dans ce plan ne suffit pas pour un arbre" : 'Aucune rue ne passe de double sens à sens unique dans ce plan'}.</b> Aucun CO2 absorbé n'est compté.</p>`) +
    (tout.n > M.n ? `<p>Pour comparer : si toutes les rues à double sens mesurées passaient à sens unique, avec une file de stationnement remplacée, ${nf(tout.n)} arbres absorberaient environ <b>${kgC(T.an)}</b> par an. L'effet sur le trafic n'est pas calculé.</p>` : '') +
    `<details class="src"><summary>Sources et limites du CO2 absorbé</summary><ul>${CA.sources.map(lien).join('')}${lien(CA.sol)}<li>${esc(CA.plantation_note)}</li><li>${esc(CA.part_houppier_note)}</li><li>Le taux vient de villes américaines : nous n'avons pas trouvé de mesure pour Aubervilliers. La fourchette couvre l'incertitude de cette moyenne, pas le nombre d'arbres.</li><li>Un arbre qui meurt rend son CO2. Le bilan suppose que les arbres vivent ${CA.duree_ans} ans ou sont remplacés. L'entretien n'est pas compté.</li><li>Le nombre d'arbres est un maximum à vérifier sur place : réseaux enterrés et entrées de garage ne sont pas connus.</li></ul><p><b>Pour comparer</b>, avec d'autres méthodes :</p><ul>${CA.reperes.map(lien).join('')}</ul></details>`
  );
}
/* une ligne pour la page « Végétaliser » : a = stationnement gardé, b = une file remplacée */
const carboneLigne = (a, b) => {
  if (!CA || !b.n) return '';
  const x = caB(a).an, y = caB(b).an;
  return `<p>CO2 absorbé par ces arbres, une fois adultes : <b>${x && a.n !== b.n ? `${kgC(x)} à ${kgC(y)}` : kgC(y)}</b> par an${x ? '' : ', en remplaçant une file'}. <button class="lk" data-det="carb">Voir le calcul</button></p>`;
};
