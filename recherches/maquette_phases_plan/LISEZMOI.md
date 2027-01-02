# Aperçu : réaliser un plan en plusieurs phases

Ce n'est pas une version de l'outil. Base : v103 et bandeau de la v104 (`preparation_v104/patch104.py`).

- `apercu_phases.html` : la page, à ouvrir dans un navigateur. Bouton « Réaliser en plusieurs phases » dans le résumé.
- `apercu_phases.png` : les vues principales.
- `page/phases.js` et `page/modifications.diff` : le code ajouté et les retouches, à reporter dans `sources/page/`. Les données sont dans `resultats/phases.json` (clé `phases` des données de la page).

## Comment l'ordre est choisi

- **Note d'un ordre** : après chaque phase intermédiaire, on additionne les voitures par heure en plus par rapport à aujourd'hui, rue par rue, multipliées par la longueur de la rue (véhicules.km par heure). Grands axes exclus. 162 rues comptées.
- **Méthode rapide** (`scripts/ordre.js`) : calcul de chaque rue seule et du plan sans chaque rue, estimation de toutes les répartitions par addition, puis vrai calcul des 12 meilleures. 4 tirages. Parmi les ordres à moins de 10 % du meilleur, celui dont le transit baisse le plus tôt.
- **Contrôle** (`scripts/exh.js`, `ana.js`) : calcul des 990 états intermédiaires possibles en 3 phases de 4 rues, donc des 34 650 ordres. La méthode rapide retrouve le meilleur. Corrélation entre estimation et calcul : 0,98.
- **Solidité** : un ordre choisi sur 2 tirages se classe parmi les 6 % meilleurs sur les 2 autres (3 essais : 1,3 %, 5,5 %, 0,1 %).

| Ordre en 3 phases | Note | Transit de quartier après les phases 1, 2, 3 |
|---|---|---|
| Conseillé | 85 | −3,8 %, −6,7 %, −20 % |
| Médian | 220 | |
| Baisse du transit plus tôt (c'est aussi le plus mauvais pour les rues voisines) | 358 | −11 %, −15 %, −20 % |

Effets : 5 tirages, même calcul que les résultats publiés (`scripts/mes.js`). Le plan complet redonne exactement le résultat de la v103 (−20,49 %).

## Temps

Mesuré sur 4 cœurs, hors navigateur : 38 s pour 2 et 3 phases, 44 s avec 4 phases. Une rue déplacée à la main : 3 à 4 s dans la page. Pas mesuré sur un vrai téléphone.

## Limites

- Aperçu limité au plan de 12 rues affiché à l'ouverture. Les ordres sont calculés d'avance.
- Les travaux eux-mêmes (rues barrées, durée, coût) ne sont pas comptés.
- Phases de même taille. Une rue déplacée à la main : un seul tirage.

## À faire à l'intégration

Recherche de l'ordre dans la page pour tout plan (sens uniques, filtres posés par quartier, rues choisies par l'utilisateur, projets, autres heures), recherche par étapes quand il y a trop de répartitions, lien de partage, impression, présentation, méthode, contrôles.

Dans ce dépôt, la page d'aperçu et son image (13 Mo) ne sont pas reprises : la version 110 les remplace.
