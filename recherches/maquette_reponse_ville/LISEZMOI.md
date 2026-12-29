# Maquette : un changement imposé, une réponse pour toute la ville

27 décembre 2026. Maquette faite sur une copie de la v82, avec ses données. Ce n'est pas une version livrée, et la v82 n'est pas modifiée. L'intégration est prévue après la v84.

## Parcours

1. **Contexte** : ville de départ, moment, projets.
2. **Réglages** : les rues imposées à la main, puis trois curseurs (nombre maximal de sens uniques proposés par l'outil, filtres par quartier, 20 km/h).
3. **Lancer la simulation** : seul bouton de calcul. Rien ne se calcule avant ce clic, y compris pour une rue modifiée sur la carte.

La page s'ouvre sur le résultat des 12 rues. S'il y a des sens uniques à chercher, un premier résultat s'affiche, puis la réponse trouvée le remplace.

## La recherche (`sources/optim.js`, fonction `chercher`)

- Elle part de plans déjà étudiés (12 rues, 13 rues) ou de rien, garde le meilleur dans la situation choisie, puis essaie d'ajouter, d'inverser et de retirer des rues dans toute la ville. Deux passages.
- Elle choisit sur 4 tirages de trajets et contrôle sur 6 autres. Les chiffres affichés pour le transit et la durée viennent des 6 autres. Le plan final est toutefois choisi entre deux candidats sur ces mêmes 6 tirages : un léger optimisme est possible.
- Jamais touchés : les rues imposées, les rues de bus, les grands axes, les impasses, les rues trop circulées selon les comptages. Aucun carrefour isolé.
- Si la réponse ne bat pas nettement le changement seul, la page n'en propose pas. Si elle fait mieux mais laisse un défaut, la page écrit « Réponse partielle » ou « la hausse est seulement limitée ».

## Mesures (ville d'aujourd'hui, heure de pointe, 6 tirages de contrôle ± écart type)

« 12 rues » : plan publié, sans les tronçons de la rue imposée. Résultat brut de la recherche, avant le choix final : `sources/mesures_recherche.json`.

| Rue imposée (toute la rue, un seul sens) | Changement seul : transit / trajets | 12 rues : transit / trajets | Recherche : transit / trajets | Durée |
|---|---|---|---|---|
| Rue des Cités, vers le sud | +1,2 ± 7,9 / +2,2 % | -20,4 ± 11,8 / +7,2 % | -18,2 ± 11,4 / +1,4 % | 95 s |
| Rue Charles Tillon, vers le nord | -5,8 ± 9,1 / +1,1 % | -19,1 ± 8,8 / +3,9 % | -18,4 ± 4,8 / +1,4 % | 122 s |
| Rue Danielle Casanova (bus), vers l'est | +6,7 ± 13 / +7,0 % | -11,7 ± 13,9 / +11,0 % | -3,7 ± 14,4 / +7,3 % | 92 s |
| Avenue Jean Jaurès, vers le sud | +69,3 ± 16,2 / +6,2 % | +54,2 ± 21,5 / +8,4 % | +44,9 ± 19,4 / +10,4 % | 103 s |

Durées sur une machine à 4 cœurs. Pas mesuré sur un vrai téléphone : ce sera plus long.

**Sans point de départ étudié**, la recherche fait moins bien : -7,9 % ± 9,3 de transit, contre -19,1 % ± 9,1 pour les 12 rues sur les mêmes tirages (144 s, 5 passages, aucune rue imposée).

## Filtres et 20 km/h

Chaque position a été mesurée sur 5 tirages, sans sens unique ni rue imposée (`sources/grille.json`). Un quartier est toujours posé en entier : retirer un seul filtre rouvrirait un raccourci. Les filtres ne s'adaptent pas tout seuls à une rue imposée.

Hypothèse : le report vers le vélo des plans publiés est pris en proportion de ce qui est posé. Aux positions extrêmes, le moteur redonne exactement les résultats publiés (12 rues, 35 filtres, 35 filtres et 20 km/h), contrôlé par `sources/verif_dose.js`.

## Limites de la maquette

- Le code de partage contient la demande, pas encore la réponse trouvée : il faut relancer.
- La recherche optimise l'heure de pointe moyenne, même si un autre moment est affiché.
- La présentation n'a pas changé. La fiche imprimée n'a pas été vérifiée avec une réponse calculée.
- Chiffres à refaire avec les données de la v83.

## Contrôles

`tests/curseurs.js` (13 contrôles, ordinateur et téléphone simulé, 0 échec), `tests/impose.js` (rue des Cités sur ordinateur, avenue Jean Jaurès sur téléphone simulé, 0 échec), `tests/hasard.js` (275 gestes, 0 problème), présentation parcourue sans erreur. Les autres contrôles de la v82 n'ont pas été relancés.
