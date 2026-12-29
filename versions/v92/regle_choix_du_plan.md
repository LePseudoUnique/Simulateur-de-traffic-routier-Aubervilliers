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

## Note v70 : le plan de sens uniques

Les deux plans de filtres ne changent pas. Le plan de sens uniques est entièrement nouveau.

**Rues possibles** : rues locales de la ville, sans bus, hors grands axes et impasses. Une rue déjà à sens unique peut être inversée. Toute la ville doit rester accessible en voiture.

**Note d'un plan** : transit de quartier (en %), plus 4 points par % de durée au-delà de +1 %, plus 0,25 point par rue. On cherche la note la plus basse.

1. **Recherche** par essais au hasard dirigés (recuit simulé), sur les tirages 5 à 8 : 27 rues.
2. **Retrait** de la rue la moins utile, une par une, sur les tirages 5 à 16. Neuf rues ne servaient à rien.
3. **Retouche** : la rue Paul Bert revient, car elle améliore le résultat. Plan retenu : 19 rues.
4. **Mesure** sur les tirages publiés 0 à 4, qui n'ont pas servi au choix.

| Rues | Transit (choix) | Durée (choix) |
|---|---|---|
| 27 | -33,8 % | +0,4 % |
| 18 | -34,0 % | +1,0 % |
| **19, avec la rue Paul Bert** | -35,2 % | +1,0 % |
| 12 | -29,4 % | +0,6 % |
| 9 | -26,8 % | +1,1 % |
| 6 | -20,9 % | +0,8 % |

Sur les tirages publiés, le plan retenu donne -29 % ± 10. Sans inverser de rue existante, la baisse n'était que de -15 % ± 8. La retouche a été arrêtée après un premier passage, car les derniers gains étaient inférieurs à 1 point : un plan légèrement meilleur peut exister.

## Note v71 : correction du plan de sens uniques

Le plan de la v70 posait des sens opposés sur le quai Adrien Agnés, un axe très circulé, et inversait la rue Paul Bert, en partie piétonne depuis mars 2026. Les deux sont retirés. Il reste 17 rues.

Une nouvelle recherche a été faite avec la même méthode, en interdisant les rues trop circulées (`calcul/rues_hors_plan.csv`). Comparaison sur les tirages 0 à 4 de la v70, qui n'ont pas servi au choix, rue Paul Bert fermée :

| Plan | Transit | Durée |
|---|---|---|
| **17 rues, plan v70 corrigé** | -21,9 % ± 9,2 | +1,0 % ± 0,7 |
| 22 rues, nouvelle recherche | -21,9 % ± 6,5 | +1,8 % ± 1,8 |
| 24 rues, avec retouche | -25,1 % ± 9,7 | +1,6 % ± 2,1 |

Les plans à 22 et 24 rues dépassent l'objectif de +1,5 % de durée, sans gain sûr sur le transit. Le plan à 17 rues est gardé, car il est plus simple. Avec les tirages refaits de la v71, il donne -25,0 % ± 5,7 et +0,7 % ± 1,0.

## Note v73 : tout est refait, avec des feux plus réalistes

**Les baisses annoncées avant la v73 étaient trop optimistes.** Les petites rues laissaient passer trop de voitures dans le modèle. Les plans ont donc été cherchés de nouveau, dans la ville d'aujourd'hui, travaux compris.

### Sens uniques

Même note qu'en v70 : transit de quartier en %, plus 4 points par % de durée au-delà de +1 %, plus 0,25 point par rue.

- **Un premier plan a été écarté.** Il donnait -41 % sur les tirages de choix, mais -14 % quand on changeait l'estimation du trafic régional sur les avenues autour de la ville. Il s'était trop adapté à une seule hypothèse.
- **Nouvelle recherche** : chaque plan est noté avec deux estimations du trafic régional. Trois recherches de 18 minutes (tirages 5 à 9), puis retrait des rues inutiles et retouche (tirages 5 à 16, 50 passages).
- **Plan retenu** : 12 rues.
- **Variante sans rue du Département** : 13 rues, dont aucune n'est un itinéraire de substitution de l'avenue de la République.

| Plan | Transit, choix | Durée, choix | Transit, tirages publiés | Durée, tirages publiés |
|---|---|---|---|---|
| **12 rues, retenu** | -20,4 % | +1,6 % | **-16,9 % ± 7,3** | **+1,0 % ± 0,5** |
| 13 rues, sans itinéraire de substitution | -17,6 % | +0,6 % | -13,2 % ± 5,3 | -0,3 % ± 0,4 |
| Plan de la v71 (17 rues) | presque aucun effet | +3 % | non mesuré | non mesuré |

L'écart entre les deux premiers plans est plus petit que la variation d'un tirage à l'autre. La variante est un choix défendable si l'accord avec le Département compte plus que quelques points de transit. Sa liste de rues : Écoles, Auvry, Hémet, La Courneuve, Anna Coleman Ladd, Cours du Fort, Colette, Alexandre Dumas, Buisson, Long Sentier, Alfred Jarry, Lécuyer, Jane Evrard / Rosa Bonheur. Les sens sont dans `preparation/sens_uniques_v73/elag_s6.json`.

### Filtres

Même méthode : un quartier à la fois, tirages 5 à 9, ville d'aujourd'hui.

**La règle d'arrêt change.** Les anciennes règles (« dernier point sous +5 % » et « baisse maximale du transit ») menaient à des trajets plus que doublés. Chaque plan s'arrête maintenant juste avant un saut de la durée :

- **Plan léger** : étape 5, avant le premier saut. 15 filtres, 1 passage à double sens.
- **Grand plan** : étape 7, avant que les trajets en ville ne doublent. 35 filtres, 3 passages à double sens.

Le quartier 3 (Paul Bert, Réchossière) fait passer la durée de +46 % à +134 %. Les avenues voisines n'ont plus assez de vert pour absorber les voitures.

| Étape | Quartier ajouté | Transit (choix) | Durée (choix) |
|---|---|---|---|
| 0 | aucun | +2,4 % | -1,7 % |
| 1 | 6 | -0,0 % | -1,7 % |
| 2 | 41 | -1,0 % | -1,7 % |
| 3 | 19 | -1,8 % | -1,5 % |
| 4 | 1 | -9,7 % | +0,7 % |
| 5 | 45 | -10,2 % | +0,8 % |
| 6 | 7 | -25,8 % | +10,7 % |
| 7 | 2 | -36,1 % | +45,5 % |
| 8 | 3 | -48,0 % | +134,3 % |
| 9 | 46 | -48,4 % | +134,3 % |
| 10 | 40 | -48,5 % | +134,4 % |
| 11 | 20 | -48,6 % | +134,5 % |
| 12 | 10 | -48,7 % | +135,5 % |
| 13 | 5 | -49,0 % | +136,3 % |
| 14 | 43 | -49,4 % | +136,3 % |
| 15 | 15 | -49,5 % | +136,3 % |
| 16 | 9 | -49,6 % | +137,0 % |
| 17 | 17 | -50,0 % | +138,2 % |
| 18 | 21 | -49,3 % | +138,2 % |
| 19 | 53 | -49,3 % | +138,3 % |
| 20 | 11 | -48,7 % | +138,3 % |
| 21 | 8 | -46,8 % | +139,3 % |
| 22 | 14 | -45,0 % | +139,7 % |
| 23 | 4 | -42,7 % | +143,2 % |

L'étape 0 contient déjà le report vers le vélo supposé avec les filtres (niveau central), d'où un écart avec zéro.

## Note v74 : deux variantes du plan de sens uniques

Le plan retenu ne change pas. Deux variantes sont ajoutées dans la page et mesurées avec le calcul complet : 5 tirages, 50 passages, heure de pointe. Durée = trajets en voiture dans la ville.

| Situation | 12 rues | 12 rues + boucle Karman / Écoles | 13 rues, sans rue de déviation |
|---|---|---|---|
| Aujourd'hui : transit | -16,9 % ± 7,3 | -17,5 % ± 8,3 | -13,2 % ± 5,3 |
| Aujourd'hui : durée | +1,0 % ± 0,5 | +2,3 % ± 1,0 | -0,3 % ± 0,4 |
| Aujourd'hui : bus | +0,6 % ± 0,4 | +2,1 % ± 0,6 | +0,2 % ± 0,3 |
| Traversée rouverte : transit | -19,0 % ± 10,4 | -21,4 % ± 8,3 | -16,2 % ± 7,8 |
| Traversée rouverte : durée | +1,3 % ± 0,5 | +2,2 % ± 0,7 | -0,2 % ± 0,5 |
| Fermeture définitive : transit | -0,9 % ± 6,6 | -7,7 % ± 9,2 | +2,9 % ± 4,3 |
| Fermeture définitive : durée | +6,2 % ± 1,3 | +7,6 % ± 1,4 | +4,5 % ± 1,0 |

La fermeture définitive est comparée à la traversée rouverte, les deux autres situations à elles-mêmes sans plan.

- **Boucle Karman / Écoles.** Rue André Karman, on passe de 128 à 47 voitures par heure (-63 %). Le transit total ne baisse pas nettement plus. Les trajets s'allongent davantage et l'objectif de durée est manqué. Utile si le but est de soulager cette rue.
- **13 rues.** La rue des Cités ne se charge plus nettement et les trajets ne s'allongent pas. Mais la rue Paul Doumer passe de 57 à 133 voitures par heure.
- La solidité face aux 9 jeux d'hypothèses n'a été testée que pour le plan à 12 rues.
- La boucle vient de `superblocs/essai_v3` (projet), les 13 rues de `preparation/sens_uniques_v73/elag_s6.json`.

## Note v80 : même plan, trafic de pointe corrigé

La part de la journée placée dans l'heure de pointe passe de 8,5 % (sans source) à 7 % (`methode_heure_de_pointe.md`). Le réglage et les 17 tirages sont refaits. **Les plans n'ont pas été cherchés de nouveau** : on mesure les mêmes, sur le nouveau trafic.

| Situation | 12 rues | 12 rues + boucle Karman / Écoles | 13 rues, sans rue de déviation |
|---|---|---|---|
| Aujourd'hui : transit | -16,7 % ± 8,4 | -19,0 % ± 7,7 | -10,6 % ± 9,7 |
| Aujourd'hui : durée | +1,0 % ± 0,3 | +1,9 % ± 0,5 | -0,4 % ± 0,3 |
| Aujourd'hui : bus | +0,7 % ± 0,9 | +1,6 % ± 0,9 | -0,2 % ± 0,4 |
| Traversée rouverte : transit | -12,1 % ± 7,0 | -11,5 % ± 6,5 | -8,2 % ± 6,7 |
| Traversée rouverte : durée | +1,9 % ± 0,5 | +2,4 % ± 0,7 | -0,2 % ± 1,0 |
| Fermeture définitive : transit | +12,9 % ± 7,9 | +11,0 % ± 11,3 | +19,4 % ± 9,7 |
| Fermeture définitive : durée | +5,4 % ± 1,6 | +6,8 % ± 2,0 | +3,6 % ± 1,3 |

Dans les 11 jeux d'hypothèses, les 12 rues font baisser le transit de 13 à 20 %, pour 0,5 à 1,7 % de durée en plus. Avec 6 % de la journée dans l'heure de pointe au lieu de 7 %, la baisse est de 13 % ± 9 ; avec 8,5 %, de 16 % ± 8. Sur 12 autres tirages, qui avaient servi à choisir le plan : -19 % ± 6. La baisse dépasse toujours sa marge, mais parfois de peu. Les plans à filtres sont plus sensibles : les 15 filtres font entre -2 % et -10 %.

**La page affiche pourtant « Résultat fragile, il tient dans 0 % des 11 jeux ».** Ce verdict demande que les trois objectifs du projet soient atteints à la fois : au moins 15 % de transit en moins dans les rues de quartier (atteint dans 8 jeux sur 11), des durées tenues (10 sur 11) et moins de voitures ou de transit dans toute la ville (1 sur 11). C'est ce dernier qui bloque, souvent de peu : -1,9 % de voitures pour -2 % demandés. En v79, les trois étaient atteints dans 1 jeu sur 9. La direction de l'effet est donc solide, l'atteinte de tous les objectifs ne l'est pas.

- **Aujourd'hui** : le plan à 12 rues reste le meilleur compromis. La boucle dépasse l'objectif de +1,5 % de durée sans gain net de plus. Les 13 rues font baisser le transit de moins, et à peine nettement.
- **Traversée rouverte** : les 12 rues dépassent un peu l'objectif de durée (+1,9 %).
- **Fermeture définitive** : Sans plan, le transit monte de 42 % ± 10 (36 % ± 14 sur les 12 autres tirages, en hausse dans les 17). Les 12 rues évitent plus de la moitié de cette hausse, dans 16 tirages sur 17, mais il reste +13 % ± 8. Sur les 12 autres tirages, la moyenne est presque la même (+12 %) avec une marge plus large (± 18) : le sens est probable, le chiffre exact ne l'est pas. Les deux autres plans ne font pas mieux de façon nette (+11 % ± 11 avec la boucle Karman, +19 % ± 10 pour les 13 rues).

## Note v82 : les 12 rues restent à l'ouverture

Le passage aux 13 rues était envisagé si la v80 le confirmait. Elle ne le confirme pas. Face aux mêmes 11 jeux d'hypothèses, les 13 rues font baisser le transit de 10 à 16 %, contre 13 à 20 % pour les 12 rues. L'objectif de 15 % est atteint dans 2 jeux sur 11, contre 8. Elles gardent deux avantages : les trajets ne s'allongent pas, et aucune rue de déviation n'est modifiée. Léo a choisi le 27 décembre 2026 de garder les 12 rues.

Calcul : `sources/plan2/sensibilite_1c.json`, où la colonne « 1 » est celle des 13 rues. Les colonnes 2 à 5 retrouvent exactement celles des 12 rues, ce qui confirme que le modèle est le même.

## Note v83 : mêmes plans, quai Adrien Agnés corrigé

Le réseau est corrigé (`methode_corrections_rues.md`), le réglage et les 17 tirages sont refaits. Les plans gardent les mêmes rues.

| Situation | 12 rues | 12 rues + boucle Karman / Écoles | 13 rues, sans rue de déviation |
|---|---|---|---|
| Aujourd'hui : transit | -20,5 % ± 6,3 | -22,3 % ± 10,1 | -16,2 % ± 5,8 |
| Aujourd'hui : durée | +0,5 % ± 1,1 | +1,6 % ± 0,9 | -0,8 % ± 0,8 |
| Aujourd'hui : bus | +0,7 % ± 0,9 | +2,0 % ± 0,8 | 0,0 % ± 0,6 |
| Traversée rouverte : transit | -17,3 % ± 8,4 | -17,1 % ± 8,2 | -15,1 % ± 9,9 |
| Traversée rouverte : durée | +1,1 % ± 0,9 | +1,8 % ± 1,0 | -0,5 % ± 1,1 |
| Fermeture définitive : transit | +9,4 % ± 14,8 | +8,9 % ± 18,4 | +17,6 % ± 12,4 |
| Fermeture définitive : durée | +5,2 % ± 1,5 | +6,2 % ± 1,4 | +3,6 % ± 1,3 |

**Solidité.** Le transit baisse dans les 11 jeux d'hypothèses : de 12 à 23 % avec les 12 rues, de 13 à 21 % avec les 13 rues. L'objectif de 15 % est atteint dans 10 jeux sur 11 avec les 12 rues et dans 9 avec les 13 rues. Les durées sont tenues dans 10 jeux sur 11 et dans les 11. Le troisième objectif, moins de voitures ou de transit dans toute la ville, n'est atteint dans aucun. La page écrit donc « Résultat fragile » pour les deux plans.

**12 autres tirages (5 à 16), non affichés dans la page :**

| Transit de quartier | 5 tirages affichés | 12 autres tirages |
|---|---|---|
| Aujourd'hui, 12 rues | -20,5 % ± 6,3 | -23,4 % ± 5,2 |
| Aujourd'hui, 12 rues + boucle | -22,3 % ± 10,1 | -25,6 % ± 5,9 |
| Aujourd'hui, 13 rues | -16,2 % ± 5,8 | -19,1 % ± 4,8 |
| Fermeture définitive, sans plan | +40,7 % ± 23,1 | **+64,4 % ± 18,0** |
| Fermeture définitive, 12 rues | +9,4 % ± 14,8 | **+31,2 % ± 18,3** |
| Fermeture définitive, 12 rues + boucle | +8,9 % ± 18,4 | +21,2 % ± 15,0 |
| Fermeture définitive, 13 rues | +17,6 % ± 12,4 | +35,0 % ± 15,7 |

Aujourd'hui, les trois plans font baisser le transit dans les 17 tirages. Pour la fermeture définitive, les 5 tirages affichés sont plutôt optimistes : avec les 12 rues, le transit augmente dans 14 tirages sur 17, même si elles font toujours mieux que rien. Calcul : `preparation/part_pointe/plans.js` et `plans_situation.js`, sorties dans `preparation/tirages_v83/`.

**Ce qui change par rapport à la note v82** : les 13 rues font maintenant baisser le transit nettement, et l'écart avec les 12 rues est plus petit que la marge. Le choix de Léo (12 rues à l'ouverture) n'a pas été modifié.

### Les grands axes d'abord

Critère écrit avant la recherche, à la demande de Léo :

1. Le trafic total des petites rues doit baisser.
2. Aucune petite rue ne doit dépasser 4 000 véhicules par jour à cause du plan. Au-delà, le Cerema déconseille en général de mélanger vélos et voitures (https://www.bourgogne-franche-comte.developpement-durable.gouv.fr/IMG/pdf/ann3_recos_cerema_cle2b36ba.pdf).
3. À gain comparable sur le transit, on garde le plan qui a la plus petite part de hausses dans les petites rues.
4. Chaque petite rue nettement chargée est nommée.

Les deux recherches (700 essais par départ, tirages 5 à 8) ont été faites sur les tirages d'essai de cette correction, presque identiques à ceux de la v83. Mesurés sur les tirages 0 à 4, les plans trouvés ne chargent pas moins les petites rues que les 12 rues, et allongent plus les trajets. Un meilleur plan peut exister : la recherche n'a pas tout essayé. Détail : `diagnostic_rues_sous_estimees/v80/confirmation_v80.md`, dans les fichiers du projet.
