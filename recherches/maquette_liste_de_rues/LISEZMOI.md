# Maquette 2 : la liste « X rues modifiées »

27 décembre 2026. Maquette faite sur une copie de la v82, avec ses données. Ce n'est pas une version livrée. La v82 n'est pas modifiée. Elle remplace la première maquette (`maquette_reponse_ville`), jamais présentée, qui reste en place avec les mesures détaillées de la recherche.

## Ce qui change

1. **Contexte** : ville de départ, moment, projets.
2. **Réglages** : trois curseurs (sens uniques que l'outil peut proposer, filtres par quartier, 20 km/h).
3. **Votre liste, « X rues modifiées »** : tout ce qui change de sens y est, les 12 rues de départ comprises.
   - *Choisies par vous* : rues modifiées à la main ou gardées. L'outil n'y touche jamais.
   - *Proposées par l'outil* : la prochaine recherche part d'elles et peut les changer.
   - Chaque rue proposée peut être gardée, inversée ou retirée. Une rue retirée n'est plus proposée, sauf si on l'autorise à nouveau. Une rue gardée peut être rendue à l'outil.
4. **Un seul bouton**, toujours utile : « Lancer la simulation » si quelque chose a changé, « Chercher encore mieux » sinon, « Chercher une réponse pour toute la ville » si l'outil n'a encore rien le droit de proposer. Un lien permet de voir l'effet de la liste sans rien chercher d'autre.
5. **Propositions** (dans le détail) : chaque simulation est gardée tant que la page reste ouverte. On peut y revenir ou en comparer deux.

## Règle de la recherche

- Points de départ : la liste actuelle, les plans déjà étudiés (12 rues, 13 rues), et rien.
- Choix sur 4 tirages de trajets, contrôle sur 6 autres. La liste ne change que si le gain est net sur ces 6 tirages, transit et durée des trajets comptés ensemble. Sinon la page dit qu'elle n'a pas trouvé nettement mieux.
- Le choix final entre quelques listes se fait sur les 6 mêmes tirages : un léger optimisme est possible.
- « 12 au plus » compte les rues proposées, en plus de celles que vous gardez.
- Rues jamais proposées : bus, grands axes, impasses, rues trop circulées selon les comptages.
- Modifier la liste ou un réglage pendant une recherche l'arrête.

## Cas testés (transit de quartier / durée des trajets en ville, 6 tirages ± écart type)

| Cas | Sans proposition de l'outil | Avec la liste | Durée |
|---|---|---|---|
| Un tronçon de la rue Auvry fermé, avec les travaux, aucun plan | -2,2 ± 2,3 / +0,1 ± 0,1 % | -14 ± 7,9 / +0,7 ± 0,7 % | 96 s |
| Le même, une rue gardée, une inversée, une retirée | -3,1 ± 3,5 / +0,2 ± 0,1 % | -12 ± 6,9 / +0,8 ± 0,7 % (pas trouvé nettement mieux) | 91 s |
| Traversée rouverte, ligne 15, projet République, 15 filtres | -8,5 ± 8,7 / +4,2 ± 1,5 % | -24 ± 6,3 / +5,3 ± 1,2 % (pas trouvé nettement mieux que les 12 rues) | non relevée |

Durées sur une machine à 4 cœurs. Pas mesuré sur un vrai téléphone.

## Limites

- Si la liste contient déjà les 12 rues, la recherche trouve rarement nettement mieux : les écarts entre tirages sont grands.
- Partie de rien, sans plan étudié, la recherche fait moins bien que les 12 rues (-7,9 ± 9,3 contre -19,1 ± 9,1 %).
- Elle optimise l'heure de pointe moyenne, même si un autre moment est affiché.
- Les filtres ne s'adaptent pas tout seuls.
- « Voitures dans la ville » et « petites rues » restent calculées sur un seul tirage. Le report vers le vélo est une hypothèse, proportionnelle à ce qui est posé.
- Les propositions gardées disparaissent quand on ferme la page. Le code de partage reprend la liste complète.
- L'export CSV n'indique pas quels tronçons quand une rue change de sens en deux moitiés.
- Chiffres à refaire avec les données de la v83.

## Contrôles

- `tests/liste.js` : ordinateur et téléphone simulé, 0 échec (liste, garder, inverser, retirer, annuler, relancer, export, partage, fiche, retour en arrière).
- `tests/combinaisons.js` : 24 lancements (8 contextes, 3 réglages), 0 échec. Le cas long est allé au bout de la recherche ; la dernière ligne du test, un affichage, était périmée et a été corrigée sans relancer.
- `tests/curseurs.js` : 13 contrôles, ordinateur et téléphone simulé, 0 échec. `tests/hasard.js` : 384 gestes, 0 problème. `tests/presentation.js` : 14 écrans, 0 échec.
- Les autres contrôles de la v82 (climat, journée, types de rues) n'ont pas été relancés.
