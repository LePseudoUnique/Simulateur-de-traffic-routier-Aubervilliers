# Les bus animés (v97)

Le bouton « Bus en direct » montre les 16 lignes qui s'arrêtent à Aubervilliers : 35, 45, 139, 150, 152, 170, 173, 239, 248, 249, 250, 302, 330, 609, et la nuit N42 et N43. Chaque bus roule sur le tracé publié de sa ligne.

## Pourquoi le bouton semblait ne rien faire

Jusqu'à la v96, il colorait les rues selon le temps perdu par les bus. Sans relevé récent, donc après minuit, la carte restait vide. Cette couleur existe toujours, sous le nom « Bouchons vus par les bus ».

## Deux sortes de bus, toujours distinguées

| À l'écran | Ce que c'est | Quand |
|---|---|---|
| Pastille pleine | **En direct** : heures de départ annoncées en ce moment à chaque arrêt | Relevé de moins de 25 minutes, 11 lignes |
| Pastille vide | **D'après les horaires** : la course prévue ce jour-là | Les autres lignes, la nuit, sans connexion, ou « Rejouer un jour » |

Une ligne suivie en direct n'est jamais complétée par les horaires.

**Ce n'est pas du GPS.** Île-de-France Mobilités ne donne pas la position des bus par ce service. Entre deux arrêts, la place est estimée à vitesse constante.

## Comment un bus en direct est placé

1. Le relais garde les départs annoncés à chaque arrêt de la ville et juste autour.
2. Chaque départ est associé au premier départ plausible de l'arrêt suivant : entre 4 km/h plus une minute et 50 km/h. Le numéro de course de la RATP ne suit pas un vrai bus, il n'est donc pas utilisé.
3. Le premier arrêt où le bus est encore annoncé donne sa place : il est entre cet arrêt et le précédent.
4. Au relevé suivant, le bus garde son numéro et glisse vers sa nouvelle place : c'est le plus proche de la même ligne, dans le même sens, à moins de 700 m. Ce seuil est un choix.
   Le terminus n'annonce aucun départ : le dernier tronçon prend la durée des horaires.
5. La destination vient des trajets publiés qui passent par ces arrêts. S'il y en a plus de deux, la page ne tranche pas.

## Contrôles

- **Tracés** : dans la ville, tous suivent des rues du simulateur, à moins de 25 m.
- **Annonces fabriquées** (horaires du 12 janvier 2027, 8 h 20, 5 lignes, retard de 4 minutes) : 41 bus retrouvés pour 41 attendus. Écart médian de 95 m, 9 sur 10 à moins de 234 m. Ce contrôle valide le calcul, pas la précision réelle.
- **Vraies réponses du 29/12/2026 vers 0 h 17** : 2 bus placés sur la 150 (3 prévus à cette heure un mardi normal) et 4 sur la 173 (4 prévus).
- **Vrais bus, jeudi 31/12/2026, 7 h 20 à 8 h 10** (vacances scolaires) : 34 à 44 bus en direct en même temps. Dix relevés enregistrés de 7 h 37 à 8 h, additionnés :

| Ligne | En direct | Comptés dans les annonces | Prévus aux horaires |
|---|---|---|---|
| 35 | 38 | 44 | 40 |
| 45 | 16 | 14 | 18 |
| 139 | 46 | 48 | 80 |
| 150 | 54 | 50 | 72 |
| 152 | 32 | 34 | 38 |
| 170 | 52 | 56 | 62 |
| 173 | 68 | 62 | 78 |
| 239 | 36 | 36 | 56 |
| 249 | 74 | 66 | 74 |
| 250 | 16 | 16 | 14 |
| 302 | 12 | 12 | 14 |

  « Comptés dans les annonces » : un bus chaque fois qu'un arrêt annonce un départ plus tôt que l'arrêt d'avant. C'est un second calcul, indépendant du placement. Total : 444 bus placés, 438 comptés, 546 prévus au moment des relevés (425 pour 560 au moment où la page les lit). Les bus qui manquent ne sont donc pas annoncés. La cause n'est pas connue : course supprimée ou bus sans annonce.
  D'un relevé au suivant, 150 bus sur 162 gardent leur numéro. Vitesses entre deux relevés : 3 à 47 km/h, médiane 12.
- **Pas encore vérifié** : un jour d'école, et la place exacte d'un bus vu dans la rue.

`node sources/tests/bus.js simulateur_v97.html` refait le contrôle sur annonces fabriquées, avec la nuit, une panne, une date inconnue, un autre fuseau horaire et deux téléphones. `node sources/tests/bus_reel.js simulateur_v97.html <dossier d'images> 12` refait celui des vrais bus, à lancer en journée.

## Limites

- Les heures publiées sont à la minute : elles sont lissées, à 30 secondes près, pour qu'un bus ne saute pas d'un arrêt à l'autre.
- Un bus supprimé ou dévié roule quand même sur la carte s'il est placé d'après les horaires.
- Horaires complets du 30 décembre 2026 au 20 janvier 2027. Après, la page prend le même jour de la semaine du 4 janvier et l'écrit.
- Les bus roulent dans la ville d'aujourd'hui, sans les changements testés.
- **Le calcul du trafic et les résultats des plans n'utilisent pas ces bus.**

## Mettre à jour

Rien n'est écrit à la main : lignes, couleurs, tracés, arrêts et heures viennent du fichier d'Île-de-France Mobilités.

```
curl -LO https://eu.ftp.opendatasoft.com/stif/GTFS/IDFM-gtfs.zip
python3 sources/bus/horaires_bus.py IDFM-gtfs.zip sources/donnees_page.json sources/bus/bus_animes.json relais/lignes.json
python3 relais/faire_code.py
bash sources/construire.sh simulateur_vNN.html
```

Une ligne nouvelle ou déviée apparaît d'elle-même. Pour la suivre en direct, l'ajouter dans `relais/lignes.json`, en surveillant le quota (`relais/INSTALLATION.md`).

## Sources

- Tracés, arrêts, horaires, couleurs : Île-de-France Mobilités, GTFS, fichier téléchargé le 31/12/2026, https://eu.ftp.opendatasoft.com/stif/GTFS/IDFM-gtfs.zip
- Contient des informations de « Réseaux urbains et interurbains d'Île-de-France Mobilités » : https://transport.data.gouv.fr/datasets/reseau-urbain-et-interurbain-dile-de-france-mobilites. `sources/bus/bus_animes.json` en est tiré (extrait et mis en forme) et reste sous la même licence, la Licence Mobilités : https://data.grandlyon.com/portail/fr/assets/licences/Licence_mobilités_V_02_2021.pdf
- Départs annoncés : PRIM, https://prim.iledefrance-mobilites.fr
- Limite de la ville : celle du simulateur (OpenStreetMap)
