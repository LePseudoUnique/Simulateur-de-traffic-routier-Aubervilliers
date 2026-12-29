# La journée en accéléré : méthode, sources et limites

## En bref

La vue montre **un état moyen de la ville pour chaque heure**, de 6 h à 22 h. Elle ne montre pas la formation d'un bouchon minute par minute. Cet essai a été fait sur toute la ville et n'est pas assez fiable pour être montré.

## Pourquoi pas minute par minute

L'essai part du moteur de `simulation_dynamique/essai_v2`, étendu à toute la ville : 909 tronçons et 74 carrefours à feux. Tout est dans `simulation_dynamique/essai_v3`.

Sur le petit secteur de l'essai v2, le nouveau moteur redonne les mêmes files (3 cm d'écart moyen). À l'échelle de la ville :

| Contrôle | Résultat |
|---|---|
| Trois heures à trafic de pointe constant | La ville se bloque. 53 à 90 % des voitures arrivent selon les essais, alors qu'aucun feu ne dépasse sa capacité (92 % au plus) |
| Niveau de trafic à partir duquel elle se bloque | Environ 80 % de l'heure de pointe |
| Mêmes données, autres décalages entre les feux | 56 % des rues bloquées dans l'un des deux calculs le sont dans les deux |
| Comparaison avec le logiciel SUMO | 13 % de rues bloquées en commun. SUMO se bloque aussi |

Les décalages de feux sont tirés au hasard, car les vrais ne sont pas connus. Ils suffisent à déplacer les bouchons. Un tel film aurait donc montré un effet inventé.

**Ce qui permettrait de reprendre l'essai** : les plans de feux (durées et décalages) et les files réservées pour tourner, auprès de la Ville ou du Département, puis au moins une journée de comptage par quart d'heure.

## Comment la vue est calculée

Pour chaque heure, la page refait le calcul complet du trafic, avec le même moteur que l'heure de pointe. Une seule chose change : le niveau de trafic.

- Les trajets sont multipliés par le niveau de l'heure.
- Le trafic de fond passe par les deux valeurs déjà réglées, pointe et journée.
- Niveau 1 : exactement le résultat « à l'heure de pointe ». Niveau 0,875 : exactement le résultat « En journée ». C'est vérifié pour les trois situations, écart nul.
- Rues modifiées, plan, situation, projet et rideau sont pris en compte.
- Deux heures de même niveau partagent le même calcul.
- Pour les cartes « Trafic » et « Évolution », l'échelle des couleurs est commune à toute la journée.

## Les chiffres affichés (v78)

- **Transit évité** : kilomètres parcourus par le transit dans les rues de quartier, sans le plan moins avec le plan.
- **Bilan de 6 h à 22 h** : somme des 16 heures, tirage par tirage, puis moyenne et écart type. Les kilomètres sont arrondis à deux chiffres.
- **Plans publiés** : 5 tirages par heure, calculés d'avance par `sources/heures_tirages.js` (moteur et définitions de `situations.js`). À relancer si un plan, une rue ou le profil change. Si le fichier ne correspond plus, la page n'en tient pas compte et calcule un seul tirage.
- **Rue modifiée ou autre réglage** : un seul tirage. La marge est la médiane des marges des plans publiés, même situation et même heure.
- **Effet net** : règle de `methode_indicateurs.md`. Sinon la page écrit « pas net » et la part de la barre est hachurée.
- **Temps perdu** : durée moyenne d'un trajet en voiture dans la ville, moins sa durée sur des rues vides. Il est dans l'onglet « La journée », heure par heure.

## D'où vient le niveau de chaque heure

Fichier modifiable : `calcul/profil_journee.csv`.

| Heure | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Niveau (%) | 59 | 81 | 100 | 98 | 92 | 94 | 94 | 94 | 94 | 95 | 98 | 101 | 100 | 94 | 82 | 71 |

1. **Comptages permanents de la Ville de Paris**, licence ODbL : https://opendata.paris.fr/explore/dataset/comptages-routiers-permanents/. Points pris dans un cercle de 2,2 km autour de la Porte d'Aubervilliers : 55 séries, à 2,6 km au plus de la ville, hors périphérique, mardis à jeudis du 9 novembre au 18 décembre 2026, sans le 11 novembre. Chaque série pèse autant. L'heure indiquée par la Ville est la fin de l'heure de comptage : elle est décalée d'une heure.
2. **Étude Systra** (`calcul/trafics_systra_57.csv`) : le total des points est presque égal matin et soir (+1,4 % le soir). Le profil de Paris, plus fort le soir, est donc corrigé pour que 8 h et 18 h valent 1. C'est une hypothèse.

## Contrôle par les horaires de bus

Horaires d'Île-de-France Mobilités (https://prim.iledefrance-mobilites.fr/) du mardi 12 janvier 2027, 20 sens de lignes, 57 km. Retard en secondes par kilomètre par rapport à la nuit, après 5 secondes retirées par arrêt de 7 h à 20 h.

| Heure | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bus | 27 | 74 | 114 | 118 | 107 | 101 | 103 | 104 | 109 | 120 | 135 | 141 | 135 | 103 | 63 | 35 |
| Modèle (v83) | 38 | 63 | 121 | 111 | 85 | 93 | 93 | 93 | 93 | 97 | 111 | 129 | 121 | 93 | 64 | 51 |

Corrélation 0,96, écart moyen 13 s/km (12 en v80, 14 en v79). Le retard relevé sur les bus a été recalé en v80, voir `methode_files_attente.md`. Le modèle est trop fluide de 10 h à 17 h et trop lent à 6 h et à 21 h. Ligne par ligne, l'accord est moins bon : corrélation médiane 0,78, et une ligne (250, un sens) n'est pas du tout reproduite.

**Ce contrôle n'est pas tout à fait indépendant.** Le modèle était déjà réglé sur la moyenne des bus en pointe et de 11 h à 15 h, et le choix de garder tous ces points (plutôt que les plus proches) a été fait après cette comparaison. Toutes les variantes essayées sont dans `calcul/journee/variantes_du_profil.csv`.

## Limites

- **Le profil vient de Paris, pas d'Aubervilliers.** Un comptage heure par heure dans la ville le remplacerait.
- **Mêmes départs et arrivées à toute heure.** Les réglages « matin » et « soir » du modèle ont été comparés aux 68 points utiles de l'étude Systra : le sens dominant n'est bon que dans 53 % des cas, à peine mieux que le hasard. Ils ne sont donc pas utilisés ici.
- Chaque heure est calculée sur **un seul tirage** de trajets. La page ne donne donc pas de verdict heure par heure.
- De 11 h à 15 h, le niveau est ici de 94 %, contre 87,5 % dans le réglage « En journée » des résultats publiés. Ces résultats n'ont pas été changés.
- Avant 7 h et après 20 h, c'est le moins sûr.
- Aucune donnée TomTom n'est utilisée.

## Modifier

- Changer le niveau d'une heure ou ajouter une heure : `calcul/profil_journee.csv`, puis `bash sources/construire.sh sortie.html`. La comparaison avec les bus disparaît alors de la page, car elle ne vaut que pour les niveaux d'origine.
- Vitesse de lecture et nombre de calculs en parallèle : `JR` au début de `sources/page/journee.js`.
- Scripts du profil et du contrôle : `calcul/journee/scripts/`, et pour la v80 `preparation/part_pointe/`. Ils gardent les chemins du dossier de travail d'origine, à adapter.
- Contrôles : `sources/tests/heures.js` et `sources/tests/journee.js`.
