# Maquette 4 : les filtres sont remis en question

27 décembre 2026. Maquette faite sur une copie de la v82, avec ses données. Ce n'est pas une version livrée. La v82 et les maquettes précédentes ne sont pas modifiées.

## Le problème signalé

Reproduit dans la maquette 3 avec « Affiner », 15 filtres : trois recherches de suite, dont une avec une rue imposée, laissaient les 15 mêmes filtres. Trois causes :

1. avec « Affiner », les filtres étaient fixes pendant la recherche ;
2. avec les niveaux, un quartier était posé ou retiré en entier, jamais un filtre seul ;
3. relancer refaisait exactement les mêmes essais.

## Ce qui change

- Chaque filtre est une ligne de la liste, à garder ou à retirer.
- La recherche part du plan étudié, essaie de retirer chaque filtre proposé, puis d'en placer jusqu'à 8 ailleurs : sur les petites rues où passe le plus de transit, hors bus, grands axes et impasses, sans isoler de carrefour. Le 20 km/h est aussi remis en question.
- **Ne bougent jamais** : les filtres mis à la main, et tout ce qui est gardé.
- « Chercher encore mieux » saute ce qui a déjà été essayé sans succès dans le même cas, et essaie autre chose.
- À résultat proche, moins d'aménagements est mieux : 0,25 point de transit par filtre ou par rue (choix de l'outil, déjà utilisé pour les rues).
- Dans « Affiner », les curseurs sont des maximums. La limite d'allongement des trajets est alors celle de la liste actuelle.
- Les limites des niveaux sont en nombre de filtres : 8 pour Ambitieux, 20 pour Très ambitieux.
- La page dit combien de retraits et d'emplacements ont été essayés, même quand rien ne change.

## Essais (6 tirages de contrôle : transit / trajets)

| Cas | Avant | Après |
|---|---|---|
| Affiner, 15 filtres et 12 rues | 15 filtres : -24 ± 7,1 / +4,3 ± 0,7 % | 9 filtres : -26 ± 7,0 / +3,5 ± 0,8 % |
| Ambitieux, aucune rue imposée | 12 rues : -19 ± 9,1 / +1,5 ± 1,0 % | 20 km/h et 1 filtre placé par l'outil, rue Sadi Carnot : -26 ± 7,2 / +6,9 ± 0,9 % |
| Très ambitieux, aucune rue imposée | 12 rues : idem | 12 des 14 filtres étudiés, 20 km/h : -39 ± 5,1 / +18 ± 2,3 % |
| Très ambitieux, filtre mis à la main rue Sadi Carnot | 12 rues : -22 ± 9,0 / +2,9 ± 0,8 % | 11 filtres proposés, 20 km/h : -40 ± 5,7 / +20 ± 1,3 % |

Dans le premier cas, l'écart de transit est petit : le gain vient surtout du nombre de filtres.

## Limites

- Le point de départ reste le plan étudié. Les nouveaux emplacements sont essayés un par un, puis 3 au plus ensemble : un ensemble tout neuf de filtres qui ne marche qu'à plusieurs peut échapper à la recherche.
- Un filtre placé par l'outil n'a pas été étudié sur place : secours et accès à vérifier. La liste le signale.
- Une relance peut ne rien changer : la liste ne bouge que si le gain est net.
- Durée : 123 à 238 s par recherche sur 4 cœurs, selon le cas et avec d'autres tests en cours ; jusqu'à 532 s quand trois tests tournaient ensemble. Pas mesurée sur un vrai téléphone.
- Données de la v82, à refaire avec les suivantes. Autres limites : maquettes 2 et 3.

## Contrôles

0 échec : `filtres_fixes.js` (ordinateur et téléphone simulé), `liste.js`, `combinaisons.js` (24 lancements), `curseurs.js` (ordinateur), `hasard.js` (270 gestes), `presentation.js`. Après ces contrôles, seul le texte sur la durée a changé, et la présentation a été relancée.
