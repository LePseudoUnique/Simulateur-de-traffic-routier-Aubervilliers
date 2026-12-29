# La note de fiabilité par comptage (v79)

Chaque point de comptage reçoit une note qui compare le trafic du modèle au trafic compté. Elle ne change rien au calcul du trafic.

## Le GEH

GEH = racine carrée de 2 × (M − C)² / (M + C), avec M le trafic du modèle et C le trafic compté, en voitures par heure.

| GEH | Note |
|---|---|
| moins de 5 | Bonne |
| de 5 à 10 | Passable |
| 10 ou plus | Mauvaise |

Le guide britannique TAG Unit M3.1 (tableau 2) demande un GEH sous 5 pour plus de 85 % des points. Systra emploie les mêmes seuils pour Aubervilliers. SUMO retient 5 par défaut. Les mots « bonne », « passable » et « mauvaise » sont de cet outil.

## Résultats

| Points | Total | Bonne | Passable | Mauvaise |
|---|---|---|---|---|
| Comptages réels, tous utilisés pour le réglage | 6 | 3 | 3 | 0 |
| Étude Systra, utilisés pour le réglage | 35 | 18 | 6 | 11 |
| Étude Systra, non utilisés | 43 | 14 | 10 | 19 |

**Test de la route cachée** (on retire au modèle tous les chiffres d'une route, puis il les devine) :

| Points | Total | Bonne | Passable | Mauvaise |
|---|---|---|---|---|
| Comptages réels | 6 | 1 | 4 | 1 |
| Étude Systra | 7 | 5 | 0 | 2 |

Le modèle n'atteint pas le niveau attendu d'une étude professionnelle. L'étude Systra annonce 92 % de GEH sous 5 le matin et 96 % le soir, sur ses 50 comptages.

## D'où viennent les chiffres

- **Comptages réels** : 3 endroits, 2 sens chacun. Avenue de la République (Département, octobre 2022), avenue Jean Jaurès (DRIEAT, 2024), avenue de la Division Leclerc (DRIEAT, 2023, à 250 m de la commune).
- **Étude Systra** : résultats d'un modèle, lus sur ses cartes à 20 % près. Ce ne sont pas des comptages.
- **Modèle** : heure de pointe, avenue de la République rouverte, moyenne de 5 tirages.
- **Route cachée** : prévisions du calcul de la v73 (`calcul/ajustement_comptages_57.csv`), un seul tirage.

## Passer de la journée à l'heure

- **Étude Systra** : aucune conversion. Elle donne le matin et le soir, on prend la moyenne, comme l'heure de pointe du modèle.
- **Comptages réels** : seuls des totaux par jour sont publiés. On prend **7 % de la journée**. Avenue Jean Jaurès, Systra donne 1 335 voitures par heure pour 19 237 par jour comptées par la DRIEAT, soit 6,9 %. Les comptages permanents de Paris à moins de 3 km donnent 6,2 % pour l'heure la plus chargée (médiane de 55 séries).

**Point à corriger dans le modèle.** Il se règle avec 8,5 %, une valeur sans source. Il met donc sans doute trop de voitures à l'heure de pointe. Avec 8,5 %, 5 comptages réels sur 6 auraient une bonne note. La page donne les deux résultats et retient le moins flatteur, car c'est le mieux sourcé.

## Limites

- 6 comptages réels, c'est très peu. Aucun n'est dans une petite rue.
- Une erreur de lecture de 20 % sur les cartes Systra change la note de 59 points sur 78.
- Les volumes Systra non utilisés sont souvent proches d'un point utilisé : ce n'est pas un contrôle indépendant.
- Aucun comptage ne date d'après la fermeture de l'avenue de la République.

## Ajouter ou corriger un comptage

1. Une ligne dans `calcul/points_de_comptage.csv`, par sens. `cap` est la direction en degrés (0 nord, 90 est). Remplir `par_jour`, ou `matin` et `soir` si on a des trafics par heure. `nature` vaut `compte` ou `etude`. `reglage` vaut 0 si le modèle n'a pas vu ce chiffre. `actif` à 0 retire le point.
2. `bash sources/construire.sh sortie.html`. Les notes sont recalculées. Un point sans rue correspondante est signalé et n'est pas noté.

Les seuils et la part de l'heure de pointe sont dans `calcul/reglages_note.csv`. Ajouter un point donne sa note, mais ne règle pas le modèle dessus : pour cela, il faut refaire le calcul Python.

## Sources

- TAG Unit M3.1 : https://www.gov.uk/government/publications/tag-unit-m3-1-highway-assignment-modelling
- SUMO, routeSampler : https://sumo.dlr.de/docs/Tools/Turns.html
- Systra, éléments de diagnostic technique : `sources_rd20/systra_elements_diagnostic_technique.pdf`
- Département, réunion publique du 25/03/2025, p. 7 : `sources_rd20/compte_rendu_reunion_publique_2025-03-25.pdf`
- DRIEAT : https://www.data.gouv.fr/datasets/trafic-routier-moyen-journalier-des-vehicules-legers-et-poids-lourds-en-ile-de-france-2022-2024-1
- Comptages permanents de Paris : https://opendata.paris.fr/explore/dataset/comptages-routiers-permanents/
