# Audit critique de la v92

Fait le 29 décembre 2026, en réponse à une relecture demandée à une autre IA. Chaque reproche a été vérifié dans le code ou par un calcul, sans être supposé vrai. Les nombres viennent du moteur de la v92, ville d'aujourd'hui, heure de pointe, tirage 0, sauf indication contraire.

## En bref

- Le calcul est stable et ses résultats se reproduisent. La baisse du transit annoncée ne vient pas de trajets supposés disparus.
- Le point le plus faible n'est pas le calcul, ce sont les **données** : six comptages réels, sur trois avenues, tous d'avant la fermeture de l'avenue de la République.
- Les pourcentages publiés pour les 12 rues sont **plutôt hauts**. Avec d'autres hypothèses plausibles, la baisse du transit va le plus souvent de 6 à 17 %, au lieu de 20 %.
- Une phrase de la page peut tromper. « 20 % de transit en moins dans les rues de quartier » est exact dans le modèle, mais le transit n'y fait que **5 % des kilomètres**. Toutes voitures confondues, ces rues n'ont qu'environ 3 % de trafic en moins, dont une partie tient à l'hypothèse de report vers le vélo.

## Problèmes réels

| N° | Constat | Preuve | Effet sur les résultats publiés | Suite en v93 |
|---|---|---|---|---|
| 1 | L'évaporation de Cairns ne se déclenche jamais. Elle demande +15 % sur la durée moyenne de trajets régionaux de 45 minutes ; les plans donnent 0 à +6 %. | Taux égal à 0 dans tous les cas publiés | Aucun sur les chiffres. Les textes annonçaient pourtant 17,5 % | Mécanisme retiré, remplacé par trois hypothèses au choix |
| 2 | Le trafic de fond régional était recalculé avec la capacité du scénario. Mettre une rue à sens unique changeait le nombre de voitures de fond. | Lecture de `computeTimes` | Aucun : les plans publiés ne touchent pas ces rues | Corrigé : nombre fixe |
| 3 | La congestion pouvait être comptée deux fois dans le renoncement : par la durée et par le taux de remplissage. | Lecture de `computeEndogenousPushes` | Aucun : seuil jamais franchi dans les cas vérifiés | Second effet retiré |
| 4 | Le taux de remplissage moyen comptait chaque tronçon une fois, quelle que soit sa longueur. Une rue découpée en dix comptait dix fois. | 0,51 par tronçon, 0,65 par kilomètre | Aucun, à cause du seuil du point 3 | Pondéré par la longueur |
| 5 | Matin et soir ajoutaient des trajets locaux sans source : +19 % le matin, +7 % le soir. | 8 179 et 7 349 trajets par heure au lieu de 6 888 | Seulement si l'on choisit « matin » ou « soir » | Même nombre qu'en pointe moyenne |
| 6 | 8 couples de trajets sur 1 498 n'ont pas de route dans la ville d'aujourd'hui et disparaissaient en silence. Le contrôle affiché annonçait 100 %. | 25 trajets par heure sur 6 888 (0,4 %) | Presque nul : les mêmes manquent avant et après | Compté et affiché |
| 7 | La stabilité du calcul n'était ni mesurée ni affichée. | Écart relatif mesuré : 0,06 % au plus après 50 étapes, sur 17 tirages et 6 plans, sous les 0,1 % demandés par le guide TAG M3.1 | Le calcul était bon, sans que personne ne puisse le savoir | Mesurée à chaque calcul, alerte dans la page |
| 8 | Trois causes étaient mélangées dans la baisse du nombre de voitures : contourner, changer de mode, renoncer. | Avec 12 rues : -1,3 % de voitures ; sans aucun trajet retiré : +0,2 % | La baisse des **voitures dans la ville** dépend entièrement de l'hypothèse vélo et renoncement | Causes séparées dans « Où vont les trajets » |
| 9 | Les rues hors grands axes sont très sous-estimées. | 6 points Systra : le modèle met 0,4 fois leur volume au total. Rue Heurtault : 77 au lieu de 480 | Les nombres de voitures y sont trop bas. Rue André Karman, environ 90 par heure, sans doute aussi | Affiché. Non corrigé : il faut des comptages |
| 10 | Le bord de la carte est mal connu. Les entrées de ville du modèle sont environ 15 % sous les volumes estimés, avec de gros écarts par porte. | Boulevard Félix Faure : 807 au lieu de 7 643 par jour | Le trafic d'une porte n'est pas fiable | Affiché comme limite |

## Reproches vérifiés et non retenus

- **« L'évaporation explique la baisse du transit. »** Non. Sans aucun trajet retiré, les 12 rues donnent -23,7 % au lieu de -22,9 %, et les 35 filtres -46,8 % au lieu de -41,7 %.
- **« Le calcul ne converge pas. »** Si. Entre 50 et 200 étapes, sur 5 tirages et 6 plans, le transit bouge de 2,1 points au plus et de 0,6 point en médiane, la durée de 0,2 point au plus. En partant d'autres routes, l'écart est de 0,2 point sur le tirage 0.
- **« Le flux n'est pas conservé. »** Il l'est à chaque carrefour quand la traversée est rouverte. L'écart de la ville d'aujourd'hui vient du point 6.
- **« `solveEquilibriumWithWardrop` est faux. »** C'est une approximation en une étape, pas un équilibre complet entre durée et demande. Un calcul complet donne le même résultat à 0,3 point près.
- **« Observations et études sont mélangées. »** Non : la v92 séparait déjà les 6 comptages réels et les 78 volumes lus dans l'étude Systra. Il faut rappeler que ces 78 volumes sont le résultat d'un autre modèle, lus à 20 % près.

## Ce qui reste fragile

- Le total des trajets locaux (98 400 par jour) vient du recensement et de l'enquête régionale, pas d'un comptage. Il fixe à lui seul la part de transit, environ 21 % des voitures.
- Les comptages réels ont tous servi au réglage. Aucun ne reste pour vérifier de façon indépendante.
- Le test « route cachée » date de la v83, sur un seul tirage : écart médian de 33 %.
- Les trois objectifs de la page ne sont atteints ensemble dans aucun des 11 jeux d'hypothèses de la v80, et dans 8 % au plus des 48 combinaisons de la v93.

## Sources

- Department for Transport, [TAG Unit M3.1](https://www.gov.uk/government/publications/tag-unit-m3-1-highway-assignment-modelling) : écart relatif, GEH, séparation du réglage et de la vérification.
- Cairns, Atkins et Goodwin, 2002, résumé par l'[University of the West of England](https://uwe-repository.worktribe.com/OutputFile/7520718) : médiane de 11 % de trafic en moins sur 63 cas, avec une très forte dispersion.
- De Jong et Gunn, 2001, [élasticités de l'usage de la voiture](https://eprints.whiterose.ac.uk/2014/2/ITS199_Recent_evidence_on_car_cost_UPLOADABLE.pdf).
- INSEE, recensement 2023 ; OMNIL, [enquête H2020, Seine-Saint-Denis](https://www.omnil.fr/medias/omnil/609d19f9-87d3-4f73-a214-1bf23438a175__93_seine-saint-denis_egt_h2020.pdf).
