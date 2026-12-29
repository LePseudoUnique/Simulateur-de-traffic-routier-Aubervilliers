# Indicateurs candidats pour la v62

Valeurs calculées sur la v60, heure de pointe, moyenne de 5 tirages ± écart type. À refaire sur la v61, dont les plans de filtres changent.
Contrôle : le script retrouve les 18 moyennes de trafic publiées. Seuils fixés avant lecture des résultats : ±10 % pour les habitants, ±20 % pour les rues et les écoles.

## Retenus

| Indicateur | Sens uniques | Filtres | Filtres + 20 km/h | Projet République seul | Fiabilité |
|---|---|---|---|---|---|
| Km de voitures dans les rues locales | +0,5 ± 3,1 % | -3,4 ± 0,8 % | -16,5 ± 1,6 % | +7,7 ± 3,5 % | rouge (modèle) |
| Km de voitures sur les grands axes | +0,3 ± 3,5 % | +0,5 ± 2,3 % | +4,2 ± 2,1 % | -5,8 ± 3,0 % | rouge (modèle) |
| Habitants dont le voisinage a 10 % de trafic en moins | 9 ± 5 % | 16 ± 3 % | 38 ± 4 % | 21 ± 6 % | rouge (modèle), population Insee |
| Habitants dont le voisinage a 10 % de trafic en plus | 9 ± 4 % | 9 ± 2 % | 9 ± 4 % | 37 ± 8 % | rouge (modèle), population Insee |
| Écoles et crèches, trafic autour -20 % (sur 72) | 4 ± 2 | 6 ± 2 | 21 ± 2 | 11 ± 3 | rouge (modèle), lieux OpenStreetMap |
| Écoles et crèches, trafic autour +20 % (sur 72) | 5 ± 2 | 3 ± 2 | 3 ± 2 | 17 ± 5 | idem |
| Bus des Quatre-Chemins à la Mairie | -0,2 ± 0,4 % | -1,9 ± 0,7 % | -4,8 ± 1,2 % | -39 ± 1 % (7 min 53 à 4 min 49) | rouge |
| Victimes 2018-2025 dans les rues passées à 20 km/h | sans objet | sans objet | 183 sur 1 199 | sans objet | vert (constat) |

En heure creuse, l'ordre est le même : rues locales -2,5 / -5,1 / -21,8 %, habitants plus calmes 12 / 19 / 40 %, plus chargés 11 / 8 / 8 %.
Avec un seuil de 20 % au lieu de 10 % pour les habitants, en pointe : plus calmes 4 / 8 / 23 %, plus chargés 5 / 4 / 3 %. La conclusion ne dépend pas du seuil.

Définitions : rues de la commune hors autoroute (71 km, dont 54 km de rues locales). « Trafic » = tout le trafic, pas seulement le transit. Voisinage = rues à moins de 140 m du centre d'un carreau Insee de 200 m. Une rue compte à partir de 50 véh/h. Les 72 lieux viennent d'OpenStreetMap, avec crèches et doublons possibles. Victimes : base des accidents, rattachées à la rue la plus proche à moins de 40 m. 15 des 244 tronçons à 20 km/h n'ont pas été rattachés, donc 183 est un minimum.

Le gain du bus dépend surtout d'hypothèses du modèle (priorité aux feux, vitesse en couloir), pas d'une mesure.

## À citer comme étude, sans l'appliquer à Aubervilliers

Quartiers à trafic limité de Londres, 2012-2024 : -35 % de blessés à l'intérieur (IC 95 % : 29 à 40 %), pas d'effet net sur les rues limitrophes (-2 %, IC -5 à +2 %). Source : https://researchonline.lshtm.ac.uk/id/eprint/4676732 (résumé lu, pas l'article entier). Fiabilité orange. Ces quartiers suppriment les traversées, ce que les filtres de la v60 ne garantissent pas. À réexaminer avec la v61.

## Écartés

- **CO2** : les km de voitures dans la ville varient de -0,5 ± 1,6 % avec les filtres et -0,8 ± 1,5 % avec le 20 km/h en pointe. L'effet ne se distingue pas de zéro.
- **Bruit** : diviser le trafic par deux fait baisser le bruit d'environ 3 dB (parallèle donné par Bruitparif, 2022). Cela ne concerne que 2 km de rues avec les filtres, 5 km avec le 20 km/h.
- **Trajets passés au vélo** : 6, 10 ou 14 % sont des hypothèses mises dans le modèle, pas un résultat.
- **Accidents évités** : aucun calcul local. Avec le 20 km/h, le trafic augmente de 4 % dans les rues où ont lieu les accidents passés.
- **Temps gagné** : les trajets dans la ville s'allongent.
