# Le bouton « Actualiser »

Après chaque changement de rue ou projet ajouté, la page signale que le plan de sens uniques n'est plus à jour. Le calcul ne part qu'au clic. Il a pris environ 40 secondes sur notre machine à 4 cœurs ; il sera plus long sur un téléphone.

## Ce que fait le calcul

1. Il part du plan de départ et des changements faits à la main. Une rue modifiée à la main n'est jamais touchée.
2. Il essaie de retirer, d'inverser ou d'ajouter des sens uniques, surtout à moins de 700 m des changements.
3. Il garde un essai s'il fait baisser le transit de quartier sans allonger les trajets des habitants. Chaque essai est mesuré sur 4 tirages de trajets.
4. Il compare le résultat au plan de départ sur 6 autres tirages. S'il est moins bon, le plan de départ reste en place.

Ne sont jamais proposés : une rue de bus, un grand axe, une impasse, un sens unique qui isolerait un carrefour.

## Ce qu'il ne fait pas

C'est une adaptation rapide, pas une nouvelle recherche complète. Elle peut manquer un meilleur plan. Le bouton n'agit que sur les sens uniques, pas sur les filtres.

## Essais

| Changement | Durée | Résultat |
|---|---|---|
| Un tronçon de l'avenue Jean Jaurès fermé | 42 s | transit -9,4 % ± 3,1 par rapport au plan de départ |
| Un tronçon de la rue Danielle Casanova fermé | 40 s | le plan de départ reste le meilleur trouvé |
| Projet République | 36 s | -2,5 % ± 1,5, pas nettement mieux |

± : erreur type de la moyenne. Le programme est dans `sources/optim.js` (choix des rues) et `sources/actualiser.js` (page).
