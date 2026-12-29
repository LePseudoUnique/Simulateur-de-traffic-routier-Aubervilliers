# Recalculer les sens uniques selon le contexte : essai 1

Essai sur une copie de la v60. Aucune version n'a été modifiée. Tous les effets viennent du modèle : ce sont de simples estimations (rouge).

## Réponse courte

- Le recalcul est faisable dans la page : environ 2 s par tirage sur ordinateur, 8 s avec un processeur ralenti 4 fois. Avec 8 tirages : environ 15 s et 1 min.
- Avec ou sans le projet avenue de la République, le plan de sens uniques est presque le même : 9 rues sur 10 dans un premier essai, 10 sur 10 dans le second.
- Après une fermeture de rue, recalculer ne fait pas mieux que garder le plan (7 fermetures testées).
- Ce qui améliore le plan : le calculer sur 8 tirages au lieu d'un seul, sans toucher aux rues de bus.

## Méthode

1. La règle « sens uniques » de la v58 (`scenario1`) est réécrite dans le moteur de la page. Contrôle : elle redonne les 22 tronçons et les 10 rues publiés.
2. 16 tirages de trafic en plus des 5 existants, avec le script de la v58. Contrôle : le tirage 1 refait est identique au fichier de la v60.
3. Rues de bus interdites aux changements : lignes de bus OpenStreetMap, lues le 25/12/2026, cars longue distance exclus.
4. Le plan est calculé sur 8 tirages, puis jugé sur 13 autres. Le test est refait en échangeant les tirages (essai B ; 5 des 13 tirages de contrôle sont communs aux deux essais).
5. Heure de pointe, report vélo central. Écarts par rapport à la situation actuelle. ± = erreur type.

## Résultats

Transit dans les rues de quartier / temps des trajets internes.

| Contexte et plan | Essai A | Essai B |
|---|---|---|
| Sans projet, plan v58 | 0,0 ± 3,4 % / +4,3 ± 1,0 % | +6,6 ± 5,8 % / +3,3 ± 0,5 % |
| Sans projet, plan sur 8 tirages, bus protégés | -12,9 ± 4,2 % / +2,4 ± 0,3 % | -5,5 ± 4,9 % / +1,8 ± 0,3 % |
| République seule | -2,7 ± 4,6 % / +9,1 ± 0,7 % | +4,6 ± 4,9 % / +9,7 ± 0,7 % |
| République, plan v58 | -12,9 ± 4,2 % / +12,8 ± 1,1 % | -1,5 ± 3,5 % / +11,9 ± 0,8 % |
| République, plan calculé sans le projet | -9,7 ± 3,8 % / +10,7 ± 0,6 % | -3,7 ± 4,4 % / +10,6 ± 0,7 % |
| République, plan recalculé avec le projet | -11,4 ± 4,1 % / +9,3 ± 0,6 % | identique à la ligne du dessus |
| Chantier ligne 15 seul | +24,0 ± 6,0 % / +5,9 ± 0,5 % | +38,6 ± 7,4 % / +6,0 ± 0,4 % |
| Chantier ligne 15, plan recalculé | +10,3 ± 3,7 % / +8,6 ± 0,6 % | +30,4 ± 6,5 % / +8,1 ± 0,4 % |

La rue qui change dans l'essai A : le quai Adrien Agnès est remplacé par le passage Meyniel.

Fermetures (le tronçon le plus chargé de 6 rues, choisies avant les résultats), écart entre plan recalculé et plan gardé :

| Rue fermée | Transit quartiers | Temps interne |
|---|---|---|
| Avenue Jean Jaurès | -1,7 ± 1,3 | +0,2 ± 0,2 |
| Rue de Saint-Denis | +4,8 ± 1,9 | -0,4 ± 0,3 |
| Rue du Landy / Pont du Landy | -0,3 ± 0,5 | 0,0 |
| Avenue du Président Roosevelt | 0,0 | 0,0 |
| Rue Danielle Casanova | +1,7 ± 1,6 | -0,2 ± 0,5 |
| Rue du Landy | -0,2 ± 0,1 | 0,0 |

Une recherche plus large (124 options, une rue à la fois, score = transit / 15 % + temps interne / 1,5 %, seuils du bilan de la v58) a été arrêtée après 2 rues : le meilleur gain de la première étape restait dans la marge d'erreur (-0,29 ± 0,32 avec le projet, -0,16 ± 0,24 sans). Ces plans n'ont pas été vérifiés sur d'autres tirages.

## Défaut trouvé dans la v58

Le plan publié met en sens unique la rue Charles Tillon, empruntée par les bus 249 et 250 (OpenStreetMap). Les lignes de bus n'étaient pas chargées.

## Limites

- C'est la règle de la v58, pas une preuve que ces plans sont les meilleurs possibles.
- La règle ne touche que les rues à double sens. Elle n'inverse pas un sens unique existant.
- Le report vélo de S1 (6,4 %) est compris dans l'effet des plans, pas dans les lignes « seule ».
- Les volumes changeront avec la version qui intègre les villes voisines : tout est à recalculer.
- Le temps sur téléphone est simulé (Chromium, processeur ralenti 4 et 6 fois), pas mesuré sur un vrai appareil.

## Fichiers

`sources/` (moteur modifié, règle, tests ; chemins du dossier d'essai à adapter), `resultats/` (chaque tirage), `tirages/` (tirages 5 à 20).
