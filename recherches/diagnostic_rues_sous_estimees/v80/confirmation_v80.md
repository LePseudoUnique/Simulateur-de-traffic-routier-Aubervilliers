# Correction du quai Adrien Agnés : confirmation sur la v80

27 décembre 2026. Aucune version n'a été modifiée. Avant correction, mes programmes redonnent à l'identique les cinq tirages et les résultats publiés de la v80.

## En bref

1. **La correction tient sur la v80** et elle est plus nette que sur la v79 : tous les groupes de points fiables sont mieux suivis.
2. **Les 13 rues deviennent plus convaincantes** : −18 % ± 7 de transit au lieu de −11 % ± 10. Les 12 rues passent de −17 % ± 8 à −21 % ± 8.
3. **Les 12 rues respectent un peu mieux la priorité aux grands axes** que les 13 rues.
4. **Je n'ai pas trouvé de meilleur plan.** Deux recherches n'ont pas fait mieux que les 12 rues sur des tirages qui n'ont pas servi au choix.

## Accord avec les comptages (cinq tirages)

| Points comparés | Écart médian, v80 | Avec correction | GEH moyen, v80 | Avec correction |
|---|---|---|---|---|
| 6 vrais comptages | 1,6 % | 3,7 % | 1,5 | 1,4 |
| 29 lectures Systra utilisées au réglage | 18,6 % | 15,7 % | 5,1 | 4,1 |
| 39 lectures Systra gardées comme contrôle | 30,4 % | 27,2 % | 7,3 | 6,7 |
| 10 lectures douteuses ou près d'une coupure de la carte | 55,5 % | 60,7 % | 13,0 | 15,0 |

Le GEH mesure l'écart entre simulé et compté : plus il est bas, mieux c'est. Quai Adrien Agnés vers le sud : 1 330 devient 5 097 véhicules par jour, pour 7 142 chez Systra. Restent mal expliquées : la rue Heurtault (980 pour 6 857) et la rue de Crèvecœur.

## Effet sur les plans, à l'heure de pointe (cinq tirages)

| Situation et plan | Transit de quartier, v80 | Avec correction | Durée, v80 | Avec correction |
|---|---|---|---|---|
| Aujourd'hui, 12 rues | −16,7 % ± 8,4 | −21,1 % ± 8,0 | +1,0 % | +0,6 % |
| Aujourd'hui, 13 rues | −10,6 % ± 9,7 | −18,3 % ± 6,7 | −0,4 % | −0,8 % |
| Traversée rouverte, 12 rues | −12,1 % ± 7,0 | −17,6 % ± 7,9 | +1,9 % | +1,1 % |
| Traversée rouverte, 13 rues | −8,2 % ± 6,7 | −14,3 % ± 9,9 | −0,2 % | −0,4 % |
| Chantier seul, sans plan | +39,6 % ± 11,7 | +40,3 % ± 22,3 | +2,6 % | +2,5 % |

L'effet du chantier garde la même moyenne, mais sa marge double. L'écart entre les 12 et les 13 rues est plus petit que l'incertitude. Pour les 12 rues, la baisse du nombre de voitures dans la ville reste sous l'objectif de 2 % (−1,7 %).

## Où va le trafic déplacé (aujourd'hui, voitures × km par heure)

| Plan | Hausses sur les axes | Sur les collectrices | Dans les petites rues | Part des petites rues | Bilan net des petites rues |
|---|---|---|---|---|---|
| 12 rues, v80 | 252 | 56 | 216 | 41 % | −154 |
| 13 rues, v80 | 172 | 55 | 229 | 50 % | −123 |
| 12 rues, avec correction | 244 | 46 | 191 | 40 % | −144 |
| 13 rues, avec correction | 192 | 50 | 210 | 46 % | −119 |

Le trafic total des petites rues baisse dans les deux plans (5 à 6 %). Rues les plus chargées avec la correction, en voitures par heure :
- 12 rues : rue Solférino (12 à 87), rue des Cités (70 à 138), rue Ernest Prévost (143 à 184).
- 13 rues : rue Paul Doumer (39 à 95), rue Charron (27 à 60).

La petite rue la plus chargée est la rue Bernard et Mazoyer : 251 sans plan, 275 avec les 12 rues, soit environ 3 900 véhicules par jour. C'est juste sous le repère de 4 000 du Cerema.

## Recherche d'un plan qui charge moins les petites rues

Règle : garder un gain sur le transit à 2 points près de celui des 12 rues, puis réduire les hausses dans les petites rues, avec une pénalité au-delà de +1 % de durée. Recherche sur les tirages 5 à 8, 700 essais par départ, rues de `rues_hors_plan.csv` exclues. Mesure sur les tirages 0 à 4.

| Plan | Transit | Durée | Hausses dans les petites rues | Part |
|---|---|---|---|---|
| 12 rues | −21,1 % | +0,6 % | 191 | 40 % |
| 29 rues, départ des 12 rues | −21,1 % | +1,5 % | 205 | 42 % |
| 16 rues, départ des 13 rues | −18,5 % | +1,6 % | 198 | 31 % |

Le plan à 16 rues a une part plus basse, mais parce qu'il ajoute du trafic sur les axes et les collectrices : les hausses dans les petites rues ne baissent pas, et les trajets s'allongent plus que l'objectif de +1,5 %. Sur les tirages de recherche ces plans semblaient meilleurs ; l'avantage disparaît sur les autres tirages. Un meilleur plan peut exister : la recherche n'a pas tout essayé.

Un premier essai (`s1` à `s4`) donnait trop de poids aux petites rues : le meilleur plan devenait de ne presque rien faire. Il est écarté.

## Solidité : 11 jeux d'hypothèses, avec la correction

Transit de quartier, aujourd'hui, heure de pointe, cinq tirages. Le réglage a été refait pour les jeux à 6 % et 8,5 %.

| Jeu d'hypothèses | 12 rues, v80 | 12 rues, corrigé | 13 rues, corrigé |
|---|---|---|---|
| Réglage retenu (40 % du transit guidé par GPS) | −16,7 % ± 8,4 | −21,1 % ± 8,0 | −18,3 % ± 6,7 |
| Trafic régional : autre estimation (celle de la v72) | −16,2 % ± 8,8 | −18,7 % ± 6,4 | −19,0 % ± 8,1 |
| Aucun transit guidé par GPS | −14,6 % ± 9,2 | −19,6 % ± 8,1 | −22,2 % ± 10,4 |
| Tout le transit guidé par GPS | −19,6 % ± 7,0 | −20,4 % ± 9,3 | −17,4 % ± 5,1 |
| Rues et feux : 20 % de capacité en moins | −19,6 % ± 8,8 | −17,2 % ± 6,3 | −15,4 % ± 4,6 |
| Rues et feux : 20 % de capacité en plus | −17,1 % ± 7,9 | −21,4 % ± 9,8 | −21,0 % ± 13,0 |
| Sans le retard relevé sur les bus | −16,5 % ± 8,5 | −21,1 % ± 8,1 | −18,3 % ± 6,7 |
| Retard des bus compté en partie dans le choix de la route | −13,0 % ± 10,7 | −12,3 % ± 3,8 | −13,8 % ± 5,7 |
| Petites rues parcourues à la vitesse limite | −19,1 % ± 1,8 | −22,6 % ± 7,9 | −18,0 % ± 6,8 |
| Heure de pointe : 6 % de la journée au lieu de 7 %, réglage refait | −13,0 % ± 9,4 | −19,9 % ± 8,7 | −17,1 % ± 8,4 |
| Heure de pointe : 8,5 % de la journée, comme jusqu'à la v79 | −15,6 % ± 8,1 | −21,2 % ± 7,5 | −20,0 % ± 6,1 |

Le transit baisse dans les 11 jeux pour les deux plans. L'objectif de 15 % de baisse est atteint dans 10 jeux sur 11 pour chacun (8 sur 11 pour les 12 rues en v80). Les durées sont tenues dans 10 jeux sur 11 avec les 12 rues et dans les 11 avec les 13 rues. **Le troisième objectif, moins de voitures ou de transit dans toute la ville, n'est atteint dans aucun jeu.** La page afficherait donc toujours « Résultat fragile ».

## Fermeture définitive, comparée à la traversée rouverte

| Plan | Transit, v80 | Avec correction | Durée, v80 | Avec correction |
|---|---|---|---|---|
| Aucun | +42,0 % ± 9,9 | +37,8 % ± 23,4 | +4,4 % | +4,1 % |
| 12 rues | +12,9 % ± 7,9 | +9,6 % ± 15,4 | +5,4 % | +5,1 % |
| 13 rues | +19,4 % ± 9,7 | +14,9 % ± 11,6 | +3,6 % | +3,5 % |

Aucun des deux plans ne compense la fermeture en moyenne. Avec la correction, les marges sont plus larges : la hausse restante avec les 12 rues n'est plus nette.

## Accord avec les horaires de bus

Corrélation 0,96 et 11,6 secondes par kilomètre d'écart (12,1 en v80). Le retard des bus n'a pas besoin d'être recalé.

## Pour la nouvelle version

La v81 utilise les mêmes tirages et les mêmes données de rues que la v80 : ces résultats y restent valables. Même vérification à faire sur la v82 avant d'assembler.
