# Superblocs : résultats avec le modèle de la v73 (essai 3, 27 décembre 2026)

**Correction de l'essai 2.** Deux trafics de rue y étaient faux, car des tronçons étaient oubliés et des sens vides comptés dans la moyenne :

| Voitures par heure, sans plan puis avec les 12 rues | Essai 2 (faux) | Corrigé |
|---|---|---|
| Rue des Cités | 33 puis 91 | **88 puis 195** |
| Rue André Karman | environ 60, stable | **124, stable** |

Le trafic rue des Cités double donc, comme l'annonce la v73 (90 puis 180). La différence restante vient de la seconde estimation du trafic régional : avec celle de la v73 seule, on trouve 88 puis 183. Les plans, le transit, les durées et la conclusion ne changent pas.

Remplace aussi les chiffres de l'essai 1, calculés avec la v72. Aucune version du simulateur n'est modifiée. Ce sont des estimations du modèle, à l'heure de pointe.

## Réponse courte

- **Un vrai superbloc n'est pas possible sans fermer de rue.** Avec les seuls carrefours où l'on peut obliger à tourner, la part des rues de quartier impossibles à traverser passe de 13 % à 17 % au mieux.
- **Les boucles ne battent pas les 12 sens uniques de la v73 sur le transit.** Aucun écart sûr.
- **Une seule boucle change vraiment une rue : André Karman / Écoles.** Ajoutée aux 12 rues, elle retire environ 60 % des voitures de la rue André Karman. Elle allonge les trajets en ville d'environ 1,3 point de plus.
- **À surveiller dans le plan de la v73 : la rue des Cités** y passe de 88 à 195 voitures par heure en moyenne, donc un peu plus du double.

## Les plans comparés, dans la ville d'aujourd'hui

Écart avec la situation sans plan.

| Plan | Transit de quartier | Voitures dans les rues de quartier | Rue André Karman | Durée des trajets en ville | Rues de quartier non traversables |
|---|---|---|---|---|---|
| Sans plan | - | - | - | - | 13 % |
| 12 rues (v73) | -16 % | -8 % | stable | +2,1 % | 13 % |
| **12 rues + boucle Karman / Écoles** | -17 % | -12 % | **-60 %** | +3,4 % | 14 % |
| 11 autres rues + 4 boucles | -19 % | -5 % | -5 % | +1,9 % | 15 % |
| 12 rues + 7 boucles | -18 % | -13 % | -60 % | +7,4 % | 17 % |
| 7 à 8 boucles, sans sens unique | -2 % | non mesuré | non mesuré | +4,8 % | 17 % |

- Moyenne de 10 calculs : 5 tirages de trajets, avec deux estimations du trafic régional. Sur le transit, l'écart type d'un calcul à l'autre va de 5 à 14 points.
- La baisse rue André Karman se retrouve dans les 10 calculs, de -47 % à -74 % avec cette boucle.
- Ces durées ne se comparent pas au +1,0 % publié dans la v73, qui vient du calcul complet. Seuls les écarts entre lignes comptent.
- « 11 rues + 4 boucles » fait 3 points de mieux que les 12 rues sur ces 5 tirages, mais 1 point de moins bien sur 8 autres. C'est donc une égalité.

## Si l'avenue de la République change

Transit de quartier, puis durée des trajets.

| Plan | Aujourd'hui | Traversée rouverte | Fermée définitivement |
|---|---|---|---|
| 12 rues | -16 % ; +2,1 % | -17 % ; +2,3 % | -20 % ; +2,7 % |
| 12 rues + boucle Karman / Écoles | -17 % ; +3,4 % | -19 % ; +3,2 % | -24 % ; +4,1 % |
| 11 rues + 4 boucles | -19 % ; +1,9 % | -15 % ; +2,3 % | -22 % ; +2,2 % |
| 12 rues + 7 boucles | -18 % ; +7,4 % | -19 % ; +7,9 % | -23 % ; +9,5 % |

Chaque situation est comparée à elle-même sans plan. « Rouverte » veut dire à double sens ; le sens unique prévu par le Département n'est pas testé ici. Avec 7 boucles, 8 tronçons deviennent inaccessibles si l'avenue rouvre ou reste fermée après les travaux : ce plan est écarté.

## La boucle André Karman / Écoles

- Lieu : carrefour des rues André Karman et des Écoles (48.9061, 2.3842).
- En venant du nord par la rue André Karman, on doit tourner dans la rue des Écoles vers le sud-est. En venant de la rue des Écoles, au nord-ouest, on doit prendre la rue André Karman vers le sud.
- Aucune rue n'est fermée. Tous les tronçons du modèle restent accessibles, dans les trois situations. Les entrées de parking elles-mêmes sont à vérifier sur place.
- Report : +2 % de voitures sur les grands axes (contre +1 % avec les 12 rues seules) et +3 % sur les rues de bus (contre +2 %). La durée des bus n'a pas été calculée.
- À vérifier sur place : largeur pour les camions, bennes et secours, vélos, école éventuelle à proximité.

## La charge des grands carrefours

Voitures à l'entrée la plus chargée, rapportées à ce que le feu laisse passer. Au-dessus de 1, la file grandit.

| Carrefour | Sans plan | 12 rues | 12 rues + boucle |
|---|---|---|---|
| Crèvecœur / Pasteur | 0,9 | 0,9 | 0,9 |
| Victor Hugo / Félix Faure | 0,7 | 0,7 | 0,8 |
| Quatre-Chemins | 0,7 | 0,7 | 0,7 |
| Pont du Landy | 0,5 | 0,6 | 0,6 |

Aucun plan ne sature ces carrefours dans le modèle. Le pont du Landy y est toutefois moins chargé que dans l'étude Systra (essai 1), donc son résultat est trop optimiste.

## Ce que le modèle ne voit pas bien

- **La rue André Karman.** Il y compte environ 124 voitures par heure en moyenne, alors que Léo la voit saturée depuis les travaux. Aucun comptage n'existe depuis la fermeture. Le sens de l'effet est plus solide que son ampleur.
- **Rue des Cités.** Aucun comptage ne permet de vérifier la hausse. C'est aussi un itinéraire de report lu sur le plan schématique du Département.
- Les feux sont supposés (cycle de 80 s).

## Méthode

1. Boucles possibles : carrefours de quartier à quatre branches, hors bus et grands axes, avec deux façons de relier les branches (60 cas). On garde celles qui laissent chaque tronçon accessible.
2. Chaque boucle est essayée seule, puis avec les 12 rues (tirages 5 à 8). Les 11 meilleures sont recontrôlées sur les tirages 5 à 16 : aucune n’améliore la note de choix.
3. Recherche conjointe rues et boucles : deux recherches de 20 minutes (tirages 5 à 8), contrôlées sur les tirages 9 à 16. Une recherche plus longue peut trouver un peu mieux.
4. Plan « superbloc d'abord » : on ajoute les boucles qui rendent le plus de rues impossibles à traverser. Les boucles autour de la rue André Karman viennent de là, puis ont été triées une par une sur les tirages 5 à 10.
5. Mesure sur les tirages 0 à 4, 50 passages. Trafic par rue : moyenne pondérée par la longueur, deux sens additionnés (`sources/rues73.js`).

La note de choix est celle de la v73 : transit, plus 4 points par % de durée au-delà de +1 %, plus 0,25 point par rue ou par boucle. Selon cette note, la boucle Karman n'est pas retenue : son intérêt est de soulager une rue précise.

## Fichiers

- `plans/plans.csv` : rues et carrefours de chaque plan. `plans/*.json` : les plans prêts à être lus par le moteur de la v73.
- `sources/` : programmes et mesures. Ils attendent dans `v73/` une copie de `preparation_v73/moteur/`, plus `tirages/`, `sources/plan2/`, `sources/optim.js` et `calcul/plan_sens_uniques_73.json` de la v73.
- Sources sur Barcelone, Londres, Gand et les débits de feux : `../essai_v1/note_superblocs.md`.
