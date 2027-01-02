# Influence de chaque source (v94)

Question posée : à quel point chaque source influence-t-elle le calcul ? La réponse vient d'essais, pas d'une estimation : le calcul est refait en retirant une source, ou en changeant une valeur, et on regarde ce qui bouge.

## Conditions

Ville d'aujourd'hui, heure de pointe moyenne, 5 tirages de trajets par essai, 30 essais. Les essais « réglage refait » recommencent tout : trajets, réglage sur les comptages, trafic, plans. Les autres gardent les trajets publiés et changent seulement le calcul du trafic.

Contrôle : sans rien changer, le programme redonne les 5 fichiers de trajets publiés, à l'octet près.

## Ce qui est mesuré

- **Trafic qui change** : pour chaque rue de la ville (hors A86), écart entre le trafic de l'essai et le trafic publié, multiplié par la longueur. Le total est divisé par le trafic publié. Aucun plan.
- **Part répétée** : 1 si les mêmes rues changent à chaque tirage, 0 si c'est le hasard. À partir de 0,5, l'effet est dit net. En comparant entre eux des groupes de tirages publiés, sans rien changer, on trouve 7,6 % de trafic qui change au plus, avec une part répétée de 0,26 au plus.
- **Écart aux comptages** : écart médian sur les 6 comptages réels. Publié : 3 %. Ces comptages servent au réglage, ce n'est donc pas une preuve de justesse.
- **Effet des plans** : transit de quartier et durée des trajets en ville, pour cinq plans et le projet République. Un écart est net s'il dépasse la marge entre tirages. Cette marge est élargie, car 12 résultats sont regardés à la fois (Student à 4 degrés de liberté avec correction de Bonferroni : 5,89 erreurs types).

## Étiquettes

Le plus haut de deux niveaux. **Ces seuils sont des choix**, à changer dans `sources/influence_bilan.js`.

| Étiquette | Trafic des rues, si net | Plan le plus touché, si net |
|---|---|---|
| Faible | moins de 5 % | moins de 2 points |
| Moyenne | 5 à 10 % | 2 à 10 points |
| Forte | plus de 10 % | plus de 10 points |

Une source testée plusieurs fois garde son niveau le plus haut.

## Résultats

| Essai | Sources | Trafic qui change | Part répétée | Écart aux comptages | Plan le plus touché | Influence |
|---|---|---|---|---|---|---|
| Sans le trafic régional de fond | SRC-28 | 25,6 % | 0,98 | 15 % | 35 filtres, durée en ville : 31,7 % au lieu de 47,5 % | forte |
| Sans les trajets entre communes | SRC-27 | 17,6 % | 0,88 | 12 % | – | forte |
| Sans aucun réglage sur des chiffres de trafic | SRC-11 | 16 % | 0,96 | 30 % | – | forte |
| Heure de pointe : 8,5 % de la journée au lieu de 7 % | SRC-PTE | 15,7 % | 0,95 | 18 % | – | forte |
| Sans les voitures et les emplois par quartier | SRC-29 | 13,2 % | 0,72 | 7 % | 35 filtres + 20 km/h, durée en ville : 38,4 % au lieu de 50,4 % | forte |
| Sans les 30 volumes de l'étude Systra | SRC-11 | 10,9 % | 0,95 | 4 % | – | forte |
| Heure de pointe : 6 % de la journée au lieu de 7 % | SRC-PTE | 10,7 % | 0,97 | 15 % | projet République, transit : -1,5 % au lieu de -6,8 % | forte |
| Sans les 6 comptages réels | SRC-18, SRC-11 | 7,5 % | 0,94 | 21 % | – | moyenne |
| 15 % de trajets locaux en moins | SRC-27, SRC-21 | 6,4 % | 0,93 | 6 % | 35 filtres + 20 km/h, durée en ville : 46,6 % au lieu de 50,4 % | moyenne |
| 15 % de trajets locaux en plus | SRC-27, SRC-21 | 6,4 % | 0,87 | 5 % | – | moyenne |
| Rues et feux : 20 % de capacité en moins | SRC-12 | 6,3 % | 0,94 | 7 % | 35 filtres + 20 km/h, durée en ville : 54,9 % au lieu de 50,4 % | moyenne |
| Autre estimation du trafic régional (v72) | SRC-28 | 5,7 % | 0,91 | 9 % | 35 filtres, durée en ville : 44,8 % au lieu de 47,5 % | moyenne |
| Rues et feux : 20 % de capacité en plus | SRC-12 | 3,5 % | 0,88 | 1 % | 35 filtres, durée en ville : 45,4 % au lieu de 47,5 % | moyenne |
| Sans la répartition des trajets dans toutes les petites rues | SRC-23 | 3,3 % | 0,82 | 4 % | 35 filtres + 20 km/h, durée en ville : 46,1 % au lieu de 50,4 % | moyenne |
| Sans le retard tiré des horaires de bus | SRC-F1 | 0 % | – | 3 % | 35 filtres, durée en ville : 38,2 % au lieu de 47,5 % | moyenne |
| Aucun trajet ne disparaît ni ne change de mode | SRC-15, SRC-19, SRC-20 | 0 % | – | 3 % | 35 filtres + 20 km/h, durée en ville : 59,1 % au lieu de 50,4 % | moyenne |
| Beaucoup de trajets disparaissent | SRC-19 | 0 % | – | 3 % | 35 filtres + 20 km/h, durée en ville : 42,6 % au lieu de 50,4 % | moyenne |
| Report vers le vélo optimiste | SRC-20, SRC-15 | 0 % | – | 3 % | 35 filtres + 20 km/h, durée en ville : 48,3 % au lieu de 50,4 % | moyenne |
| Bouchons 30 % moins pénalisants | SRC-12 | 3,4 % | 0,9 | 7 % | – | faible |
| Bouchons 30 % plus pénalisants | SRC-12 | 2,4 % | 0,86 | 4 % | – | faible |
| Tout le transit guidé par GPS | SRC-13 | 0,9 % | 0,74 | 4 % | – | faible |
| Sans les interdictions de tourner | SRC-26 | 0,6 % | 0,53 | 4 % | – | faible |
| Aucun transit guidé par GPS | SRC-13 | 0,6 % | 0,68 | 4 % | – | faible |
| Sans la part de livraisons qui ne peut pas changer de mode | SRC-04 | 0 % | – | 3 % | 35 filtres + 20 km/h, durée en ville : 49,3 % au lieu de 50,4 % | faible |
| Report vers le vélo prudent | SRC-20, SRC-15 | 0 % | – | 3 % | 35 filtres, durée en ville : 48,4 % au lieu de 47,5 % | faible |
| Sans la préférence des trajets locaux pour les grands axes | SRC-22 | 7,1 % | -0,06 | 7 % | – | pas d'effet net |
| Sans la population par carré de 200 m | SRC-25 | 6,3 % | -0,21 | 3 % | – | pas d'effet net |
| Sans les écoles, crèches et parcs dans le choix des destinations | SRC-10 | 4,8 % | 0,11 | 6 % | – | pas d'effet net |
| Périphérique à 70 km/h au lieu de 50 | SRC-07 | 3 % | 0,36 | 6 % | – | pas d'effet net |
| Sans la direction des navettes domicile-travail | SRC-24 | 0 % | – | 3 % | – | pas d'effet net |

Tous les plans et toutes les marges : `influence_sources.csv`.

## Ce qu'il faut retenir

- **Le trafic régional de fond pèse le plus**, et c'est une hypothèse de l'outil. Le retirer est un essai extrême : l'A1 et le périphérique deviennent vides. Une autre estimation, celle de la v72, change 5,7 % du trafic.
- **Les 6 comptages réels tiennent le calcul.** Sans eux, l'écart à ces mêmes comptages passe de 3 à 21 %.
- **La source SRC-24 (navettes domicile-travail) n'a plus aucun effet** depuis la v62. Vérifié sur 5 tirages : trajets identiques. Sa fiche le dit maintenant.
- **Les écoles, la population par carré de 200 m et la préférence pour les grands axes** changent les trajets tirés, mais pas dans le même sens à chaque tirage. On ne peut pas dire qu'elles déplacent le trafic d'une rue précise.
- **Aucun essai ne change nettement la baisse du transit des 12 sens uniques.** Cela ne veut pas dire qu'elle est sûre : la marge entre tirages est grande. Sans trafic régional, la moyenne tombe à -3 %, avec 19 points de marge.

## Limites

1. Les influences ne s'additionnent pas. Les sources agissent ensemble.
2. Les essais ne sont pas de même force. Retirer une source est plus dur que changer une valeur de 15 ou 20 %.
3. Le réglage sur les comptages corrige une partie de ce qu'on enlève. L'influence d'une source avant réglage serait plus grande.
4. Cinq tirages seulement. Un effet faible peut passer inaperçu.
5. Un seul contexte est testé. Le chantier, la journée et le métro 15 ne le sont pas.
6. OpenStreetMap donne les rues : sans lui, pas de calcul. Son influence est dite « indispensable » et n'est pas chiffrée.
7. Une influence forte ne dit pas que la source est bonne ou mauvaise. Elle dit où une erreur coûterait le plus cher.
8. Les sources sans essai portent leur rôle : choix des plans, seulement en option, repère, hors calcul. La liste est dans `calcul/influence_roles.csv`.

## Refaire ou compléter

- Tout refaire : `bash sources/influence.sh dossier_de_travail` (environ 2 heures sur 4 cœurs), puis `construire.sh`.
- Ajouter un essai : une ligne dans `sources/influence_essais.json`. S'il change les trajets, ajouter aussi son cas dans `influence_tirages.sh` ou dans `ESSAI_SOURCE` du script de `calcul/`.
- Ajouter une source : une ligne dans `calcul/influence_roles.csv`. `construire.sh` s'arrête si une source n'a pas de rôle.
- **À relancer si les rues, les trajets, les plans ou le moteur changent.** Effacer d'abord `sources/influence/essais.json`.
