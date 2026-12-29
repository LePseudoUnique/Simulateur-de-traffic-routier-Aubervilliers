# Les bus en direct (v90)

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

## Pourquoi pas le flux global d'IDFM

Il contient toute la région en une demande, mais pèse environ 77 Mo une fois ouvert (mesuré le 29/12/2026). Apps Script refuse les réponses de plus de 50 Mo.

## Faire évoluer

- Lignes ou arrêts : `relais/lignes.json` et `relais/paires.json`, puis `python3 relais/faire_code.py`.
- Réseau de rues modifié : `sources/bus/paires_bus.py`.
- Adresse du relais : `sources/relais.json`, puis `sources/construire.sh`.
