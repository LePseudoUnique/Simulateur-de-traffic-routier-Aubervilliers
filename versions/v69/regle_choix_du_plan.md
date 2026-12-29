# Plan intermédiaire : règle fixée avant tout résultat (25 décembre 2026)

1. **On choisit des quartiers, pas des filtres isolés.** Le plan v61 a des filtres dans 23 quartiers. Un quartier est pris en entier (filtres et doubles sens) ou pas du tout. Retirer un seul filtre rouvrirait une traversée ; ici, tout quartier retenu reste sans traversée.
2. **Gain** : baisse en % du transit dans les rues de quartier (indicateur publié, heure de pointe), moyenne des tirages de choix. **Coût** : allongement en % des trajets en voiture dans la ville, sur les mêmes trajets.
3. **Ordre** : à chaque étape, on ajoute le quartier qui a le meilleur rapport gain / coût supplémentaires. Un coût inférieur à 0,1 point compte pour 0,1. On continue jusqu'aux 23 quartiers : cela donne la courbe.
4. **Plans proposés** : le dernier point de la courbe sous +5 %, +10 % et +20 % d'allongement, sur les tirages de choix. Deux plans identiques n'en font qu'un.
5. **Tirages séparés** : 5 tirages servent à choisir, les 5 tirages publiés servent à mesurer. Les chiffres présentés viennent des seconds, même s'ils sont moins bons.
6. **Données** : trafic de la v62. Les essais sur la v61 servent seulement à vérifier le programme.
7. **Hors voiture** : présenté à part. Les filtres laissent passer vélos, piétons et bus ; le modèle ne simule pas leurs temps de trajet.

## Note v67

Les 9 quartiers du plan à 26 filtres ont été choisis avec les trajets de la v62. La v67 mesure ce même plan avec les trajets corrigés, sans refaire le choix.

## Note v68

Le choix est refait avec les trajets corrigés, avec la même méthode : ordre fixé sur les tirages 5 à 9, mesure sur les tirages publiés 0 à 4.

- **Plan affiché à l'ouverture** : le point de la courbe où le transit baisse le plus sur les tirages de choix. Critère demandé : apaiser le trafic avant tout. C'est l'étape 18 : 18 quartiers, 57 filtres, 5 doubles sens.
- **Plan léger** : le dernier point sous +5 % de durée. C'est l'étape 7 : 7 quartiers, 20 filtres, 2 doubles sens.
- **Quartiers laissés de côté** dans le plan à 57 filtres : 21, 14, 53, 5 et 3. Les ajouter réduit la baisse du transit. Le quartier 3 (Paul Bert, Réchossière) fait passer la durée de +45 % à +165 % sur les tirages de choix.

| Étape | Quartier ajouté | Transit (choix) | Durée (choix) |
|---|---|---|---|
| 0 | aucun | +3,4 % | -1,7 % |
| 1 | 6 | -2,1 % | -2,0 % |
| 2 | 9 | -6,8 % | -2,0 % |
| 3 | 8 | -8,9 % | -2,0 % |
| 4 | 43 | -11,2 % | -2,0 % |
| 5 | 10 | -13,5 % | -1,6 % |
| 6 | 1 | -19,8 % | +0,6 % |
| 7 | 15 | -20,6 % | +0,6 % |
| 8 | 7 | -39,6 % | +18,1 % |
| 9 | 20 | -40,7 % | +18,3 % |
| 10 | 41 | -41,5 % | +18,4 % |
| 11 | 4 | -42,2 % | +20,8 % |
| 12 | 19 | -42,4 % | +20,6 % |
| 13 | 45 | -42,7 % | +20,7 % |
| 14 | 11 | -42,8 % | +22,2 % |
| 15 | 17 | -43,2 % | +22,3 % |
| 16 | 46 | -43,6 % | +22,3 % |
| 17 | 2 | -44,7 % | +43,1 % |
| 18 | 40 | -45,1 % | +43,6 % |
| 19 | 21 | -44,7 % | +43,7 % |
| 20 | 14 | -43,9 % | +44,1 % |
| 21 | 53 | -43,6 % | +44,3 % |
| 22 | 5 | -41,6 % | +45,4 % |
| 23 | 3 | -38,2 % | +165,1 % |

Ces valeurs servent à choisir. Elles sont plus favorables que la mesure sur les tirages publiés (57 filtres : -33 %, 20 filtres : -15 %). Les écarts entre étapes voisines sont souvent plus petits que la dispersion entre tirages.

## Note v69

Le choix est refait avec les files d'attente aux feux. La méthode ne change pas : ordre fixé sur les tirages 5 à 9, mesure sur les tirages publiés 0 à 4.

- **Plan affiché à l'ouverture** : étape 18, 18 quartiers, 58 filtres, 6 doubles sens. C'est le point où le transit baisse le plus.
- **Plan léger** : étape 9, 9 quartiers, 20 filtres, 2 doubles sens. C'est le dernier point sous +5 % de durée.
- **Quartiers laissés de côté** dans le plan à 58 filtres : 45, 5, 53, 14, 3. Les ajouter réduit la baisse du transit.

| Étape | Quartier ajouté | Transit (choix) | Durée (choix) |
|---|---|---|---|
| 0 | aucun | +1,8 % | -2,5 % |
| 1 | 6 | -3,8 % | -2,3 % |
| 2 | 20 | -8,5 % | -2,2 % |
| 3 | 17 | -10,1 % | -2,1 % |
| 4 | 9 | -12,7 % | -2,4 % |
| 5 | 8 | -15,5 % | -2,3 % |
| 6 | 43 | -16,5 % | -2,3 % |
| 7 | 46 | -17,1 % | -2,2 % |
| 8 | 1 | -28,5 % | +0,4 % |
| 9 | 15 | -29,4 % | +0,3 % |
| 10 | 7 | -39,2 % | +17,6 % |
| 11 | 41 | -40,6 % | +17,8 % |
| 12 | 40 | -40,7 % | +17,8 % |
| 13 | 4 | -42,0 % | +20,4 % |
| 14 | 10 | -42,7 % | +20,8 % |
| 15 | 11 | -43,2 % | +21,7 % |
| 16 | 21 | -43,2 % | +21,8 % |
| 17 | 19 | -43,6 % | +21,7 % |
| 18 | 2 | -46,5 % | +42,1 % |
| 19 | 45 | -45,7 % | +42,1 % |
| 20 | 5 | -44,8 % | +42,7 % |
| 21 | 53 | -45,2 % | +43,2 % |
| 22 | 14 | -42,7 % | +43,7 % |
| 23 | 3 | -37,6 % | +198,4 % |

Ces valeurs servent à choisir. Elles sont plus favorables que la mesure sur les tirages publiés (58 filtres : -35 %, 20 filtres : -23 %).
