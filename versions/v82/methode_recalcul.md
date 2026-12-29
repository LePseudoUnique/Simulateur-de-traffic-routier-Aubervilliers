# Le bouton « Actualiser »

Après chaque changement de rue ou projet ajouté, la page signale que le plan de sens uniques n'est plus à jour. Le calcul ne part qu'au clic. Il a pris environ 2 minutes sur notre machine à 4 cœurs ; il sera plus long sur un téléphone. C'est trois fois plus qu'en v72, car le trafic est calculé plus finement.

## Ce que fait le calcul

1. Il part du plan de départ et des changements faits à la main. Une rue modifiée à la main n'est jamais touchée.
2. Il essaie de retirer, d'inverser ou d'ajouter des sens uniques, surtout à moins de 700 m des changements.
3. Il garde un essai s'il fait baisser le transit de quartier sans allonger les trajets des habitants. Chaque essai est mesuré sur 4 tirages de trajets.
4. Il compare le résultat au plan de départ sur 6 autres tirages. S'il est moins bon, le plan de départ reste en place.

Ne sont jamais proposés : une rue de bus, un grand axe, une rue trop circulée selon les comptages, une impasse, un sens unique qui isolerait un carrefour.

Pendant le calcul, la barre avance à chaque plan essayé. Le temps restant est estimé d'après la vitesse des essais déjà faits. « Arrêter » garde le plan en place.

## Ce qu'il ne fait pas

C'est une adaptation rapide, pas une nouvelle recherche complète. Elle peut manquer un meilleur plan. Le bouton n'agit que sur les sens uniques, pas sur les filtres.

## Essais

| Situation et changement | Durée | Résultat |
|---|---|---|
| Aujourd'hui, un tronçon de l'avenue Jean Jaurès fermé | 118 s | transit -4,5 % ± 1,1 par rapport au plan de départ |
| Aujourd'hui, un tronçon de la rue Danielle Casanova fermé | 97 s | le plan de départ reste le meilleur trouvé |
| Fermeture définitive, un tronçon de l'avenue Jean Jaurès fermé | 124 s | transit -8,7 % ± 2,6 par rapport au plan de départ |
| Traversée rouverte, projet République | 120 s | le plan de départ reste le meilleur trouvé |

± : erreur type de la moyenne. Le programme est dans `sources/optim.js` (choix des rues) et `sources/page/actualiser.js` (page).
