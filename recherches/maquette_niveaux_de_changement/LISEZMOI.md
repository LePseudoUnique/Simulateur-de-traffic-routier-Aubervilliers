# Maquette 3 : à quel point la ville doit changer

27 décembre 2026. Maquette faite sur une copie de la v82, avec ses données. Ce n'est pas une version livrée. La v82 et la maquette 2 (`maquette_liste_de_rues`) ne sont pas modifiées.

## Ce qui change par rapport à la maquette 2

Les trois curseurs sont remplacés par un seul choix. L'outil décide du nombre de sens uniques, des quartiers à filtres et du 20 km/h, puis les met dans la liste, où chacun peut être gardé ou retiré (et inversé pour une rue).

| Niveau | Trajets en ville, au plus | Rues proposées, au plus | Quartiers à filtres, au plus | 20 km/h | Repère mesuré : transit / trajets |
|---|---|---|---|---|---|
| Mes choix seulement | sans limite | 0 | 0 | non | |
| Léger | +1 % | 6 | 0 | non | -8,1 ± 5,7 / -0,2 ± 0,5 % |
| Modéré | +3 % | 12 | 0 | écoles | -17,8 ± 8,5 / +1,7 ± 0,8 % |
| Ambitieux | +8 % | 12 | 1 | toute la zone | -24,1 ± 9,2 / +4,9 ± 0,7 % |
| Très ambitieux | +20 % | 12 | 3 | toute la zone | -38,0 ± 7,3 / +19,6 ± 2,6 % |

Repères : ville d'aujourd'hui, heure de pointe, aucune rue imposée, 10 tirages ± écart type, pour un mélange type du niveau (colonne `repere` de `niveaux.csv`). La limite s'ajoute à ce que coûtent déjà les choix de l'utilisateur. Les anciens curseurs restent sous « Affiner ».

**D'où viennent les limites.** Aucune étude ne fixe ces seuils : ce sont des choix de l'outil, tirés des mesures ci-dessus. Seul repère antérieur : le seuil de 1,5 % déjà utilisé par l'outil. Pour les changer : modifier `sources/niveaux.csv`, lancer `niveaux.py`, puis `assemble.py`.

## Les niveaux se distinguent-ils ?

Oui, dans la ville d'aujourd'hui sans rue imposée. Écart de transit entre deux niveaux voisins, tirage par tirage (`niveaux_mesures.json`) :

- Léger vers Modéré : -9,7 ± 6,5 points, 10 tirages sur 10.
- Modéré vers Ambitieux : -6,3 ± 5,9 points, 8 sur 10. C'est l'écart le plus fragile.
- Ambitieux vers Très ambitieux : -13,9 ± 7,9 points, 10 sur 10.

Avec une rue imposée, les niveaux peuvent se rapprocher.

## Comment l'outil choisit

1. **Le mélange.** Il essaie en direct chaque quartier à filtres seul, puis les meilleurs ensemble, avec et sans 20 km/h, dans les limites du niveau. Les filtres de chaque quartier viennent du plan déjà étudié et sont posés en entier. L'outil choisit donc les quartiers en direct, pas l'emplacement de chaque filtre.
2. **Les sens uniques**, cherchés en direct avec ce mélange (voir la maquette 2).
3. **Le contrôle** sur 6 autres tirages. À niveau égal, la liste ne change que si le gain est net. Si le niveau vient de changer, ou si la liste dépasse la limite, la meilleure réponse en moyenne suffit.

Le quartier de 13 filtres (rues des Cités, Sadi Carnot, André Karman…) n'est dans aucun niveau : à lui seul, il allonge les trajets d'environ 40 %. Il reste dans « Affiner ».

## Essais dans la page (6 tirages de contrôle : transit / trajets)

| Cas | Niveau | Mélange trouvé | Résultat | Durée |
|---|---|---|---|---|
| Aucune rue imposée | Ambitieux | 12 rues, 20 km/h | -25 ± 8,3 / +4,9 ± 0,8 % | 139 s |
| Aucune rue imposée | Très ambitieux | 10 rues, 14 filtres, 20 km/h | -38 ± 5,2 / +20 ± 2,7 % | 104 s |
| Un tronçon de la rue Auvry fermé | Modéré | 11 rues, 20 km/h près des écoles | -22 ± 6,9 / +3,0 ± 0,8 % | 212 s* |
| Rue des Cités, choisi directement | Modéré | 12 rues | -17 ± 5,8 / +3,3 ± 0,5 % | 163 s |
| Rue des Cités, après Léger | Modéré | 6 rues, 20 km/h près des écoles | -13 ± 11,5 / +3,1 ± 0,7 % | 214 s* |
| Rue des Cités, après Modéré | Ambitieux | 9 rues, 20 km/h | -18 ± 11,5 / +6,3 ± 0,9 % | 243 s* |
| Traversée fermée pour toujours, rue Charles Tillon | Très ambitieux | 9 rues, 7 filtres, 20 km/h | -24 ± 6,2 / +26 ± 3,9 % (choix imposé seul : +32 / +5,3 %) | 264 s* |

\* Autres tests lancés en même temps sur la machine (4 cœurs). Durée non mesurée sur un vrai téléphone.

## Limites

- Le résultat dépend un peu du chemin : passer par un niveau plus bas peut donner une autre réponse que choisir le niveau directement (rue des Cités, ci-dessus).
- Un niveau n'est pas une promesse : « Très ambitieux » peut proposer peu de filtres si c'est la meilleure réponse trouvée.
- La limite est contrôlée sur la moyenne des tirages, avec 0,5 point de tolérance. Elle peut être dépassée si rien de mieux n'est trouvé ; la page le dit.
- Les repères affichés dans le menu ne changent pas avec le contexte.
- Autres limites : celles de la maquette 2 (heure de pointe moyenne, données de la v82 à refaire, report vers le vélo supposé).

## Contrôles

Dernière page : `tests/niveaux.js` (rue des Cités, Modéré), `tests/presentation.js`, `tests/hasard.js` (145 gestes), 0 échec.
Page juste avant la dernière correction (règle de la liste qui dépasse la limite) : `tests/liste.js`, `tests/combinaisons.js` (24 lancements), `tests/niveaux.js` sur téléphone simulé, 0 échec. L'essai des 4 niveaux avec la rue des Cités a été coupé par la limite de temps au 4e niveau.
Page précédente : `tests/curseurs.js`, ordinateur et téléphone simulé, 0 échec.
