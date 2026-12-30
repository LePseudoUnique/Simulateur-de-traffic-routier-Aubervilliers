# Les bus en direct (v90, relevés plus serrés en v91)

## Ce que fait la page

1. Elle lit le relais à l'ouverture, puis toutes les 2 minutes.
2. Pour chaque ligne et sens, elle additionne les temps entre arrêts, puis enlève le temps de nuit et 5 s par arrêt. Il reste le temps perdu, défini comme dans le réglage du modèle (`preparation/files_attente_v69/obs.py`).
3. Elle le divise par le temps perdu habituel à ce moment, tiré des horaires. Ce rapport multiplie l'attente du modèle dans les rues où ces bus passent, de 0 à 3 fois.
4. Résultat : une couleur de carte, un encadré dans la fiche d'une rue, une durée dans « Tester mon trajet » si au moins un quart du trajet suit des bus.

**Les résultats des plans n'utilisent pas ces relevés.** Un jour de vacances ne change donc pas le modèle.

## Comment le temps entre deux arrêts est lu

IDFM donne l'heure prévue des prochains départs à chaque arrêt, sans numéro de bus fiable. Chaque départ est associé au premier départ plausible de l'arrêt suivant, entre 4 km/h plus une minute et 50 km/h.

Vérifié le 29/12/2026 vers 9 h, sur 13 relevés en 12 minutes environ et 189 trajets entre deux arrêts : la somme des derniers temps prévus vaut **0,95 fois** celle des temps annoncés environ 5 minutes plus tôt. Sur un seul tronçon, l'écart médian est de 24 s pour 82 s. **C'est fiable pour une ligne entière, pas pour un tronçon seul** : la page raisonne donc par ligne. L'heure « réelle » est la dernière prévision avant le passage, car IDFM ne donne pas l'heure constatée.

## Limites

- Rues avec bus seulement. Un bus dans un couloir réservé perd moins de temps qu'une voiture.
- Une ligne est ignorée si moins de 60 % de sa longueur est mesurée, si son retard habituel est trop faible (moins de 40 s par km), ou si le relevé a plus de 25 min.
- Les vrais bus roulent dans la ville d'aujourd'hui : rien ne s'affiche pour une autre situation.
- Vérifié pendant les vacances, un seul matin. À refaire un jour d'école.
- Licence des données : ODbL ou « Licence Mobilités » selon la page d'IDFM. À trancher avant de publier le tableau.

## TomTom

Absent de cette version. La licence gratuite couvre l'évaluation interne (2.2), interdit de garder les données et de mettre en cache pour servir plusieurs clients (11.4). Il faut leur accord écrit. Source : https://docs.tomtom.com/legal/terms-and-conditions

## La requête globale d'IDFM

Essayée avec la clé le 29/12/2026.

- **Toute la région en une demande : impossible dans Apps Script.** La réponse pèse 74 à 77 Mo une fois ouverte, 9,3 Mo compressée. Google limite une réponse à 50 Mo. Même acceptée, une lecture toutes les 2 minutes ne laisserait que 10 s environ pour chacune dans les 90 minutes de déclencheurs par jour.
- **Aucun filtre par opérateur ni liste de lignes** : IDFM les refuse.
- **Une ligne à la fois : ça marche**, avec les mêmes départs, et un quota séparé. Le relais utilise donc les deux services.

## Temps annoncés et temps réels

IDFM ne donne pas l'heure constatée. Le mieux est la dernière prévision avant le passage. Comparaison sur 13 relevés, le 29/12/2026 vers 9 h :

| Avance de l'annonce | Mesures | Réel / annoncé, au total | Écart médian sur un tronçon |
|---|---|---|---|
| moins de 2 min 30 | 500 | 0,95 | 21 s |
| 2 min 30 à 5 min | 338 | 0,95 | 24 s |
| 5 min à 7 min 30 | 198 | 0,92 | 25 s |
| 7 min 30 à 11 min | 144 | 0,89 | 24 s |

- **Toutes les 5 minutes**, la dernière annonce a au plus 5 minutes d'avance : environ 5 % d'écart au total.
- **Toutes les 10 minutes**, l'écart monte vers 10 % pour les annonces les plus anciennes.
- Cela convient à une moyenne par ligne et par heure. **Cela ne donne pas le temps constaté d'un bus précis sur un tronçon** : il faudrait lire toutes les minutes ou deux.
- Le tableur garde les départs annoncés à chaque arrêt suivi, pour retrouver la dernière prévision avant chaque passage. Ce calcul reste à écrire.

Une même annonce compte plusieurs fois dans ce tableau, à des avances différentes. Un seul matin de vacances : à refaire un jour d'école.

## Faire évoluer

- Lignes ou arrêts : `relais/lignes.json` et `relais/paires.json`, puis `python3 relais/faire_code.py`.
- Réseau de rues modifié : `sources/bus/paires_bus.py`.
- Adresse du relais : `sources/relais.json`, puis `sources/construire.sh`.
