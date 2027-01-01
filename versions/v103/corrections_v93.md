# Ce que la v93 corrige, et ce qu'elle ne peut pas corriger

## Erreurs de programme corrigées

| Correction | Fichier | Pourquoi | Effet sur les résultats publiés |
|---|---|---|---|
| Trafic de fond fixe, calé sur la ville de référence | `moteur.js`, `capFond` | Il changeait quand une rue changeait de sens | Aucun |
| Congestion retirée du renoncement | `computeEndogenousPushes` | Elle est déjà dans la durée du trajet | Aucun |
| Taux de remplissage pondéré par la longueur | `evaluateCore`, `meanRhoTransit` | Une rue très découpée comptait plusieurs fois | Aucun |
| Évaporation qui ne se déclenchait jamais : retirée, textes et sources corrigés | `moteur.js`, `v93.py` | Les textes annonçaient un effet absent | Aucun |
| Trajets sans route : comptés et affichés | `vehNonServisH`, contrôle I93 | Ils disparaissaient en silence | Aucun |

« Aucun » a été vérifié : pour quatre plans et trois situations, en pointe et en journée, le trafic de chaque tronçon est identique au bit près entre v92 et v93 (`sources/tests/moteur_v93.js`).

## Améliorations de méthode

| Amélioration | Où la voir |
|---|---|
| Stabilité du calcul mesurée à chaque fois, avec alerte | Sous le résultat et onglet « Solidité » |
| Contourner, changer de rue, passer au vélo, renoncer : séparés sans double compte | Résultats, « Où vont les trajets » |
| 25 hypothèses testées une par une, puis 48 combinaisons, sur les mêmes 5 tirages | Onglet « Solidité » |
| Hasard séparé des hypothèses, et 3, 5, 8, 12 puis 17 tirages | Onglet « Solidité » |
| Un plan est « premier » seulement si l'écart dépasse la marge | Onglet « Solidité » |
| Temps d'entrée, de sortie et en ville, distances, quartiers pénalisés, communes voisines | Résultats, « Accès à la ville en voiture » |
| Rapport écrit par un programme, pas à la main | `rapport_validation_et_robustesse.md` |

## Nouvelles hypothèses

| Hypothèse | Valeur | Statut |
|---|---|---|
| Part de transit de 30, 50 ou 70 % | Transit réglé à nouveau sur les mêmes chiffres | Exploration. Aucune étude publique trouvée pour Aubervilliers |
| Beaucoup de trajets disparaissent | Au moins 22 % des trajets qui passaient par une rue fermée ou inversée | Double de la médiane publiée (11 %, Cairns 2002). Jamais utilisé par défaut |
| Matin et soir | Même nombre de voitures qu'en pointe moyenne. Seul le sens du transit change | Remplace un ajout sans source. Les volumes Systra du matin et du soir ne permettent pas de départager plusieurs répartitions |
| Bornes de l'onglet « Solidité » | Voir `PLAGES` dans `sources/robustesse.js` | Choix |
| Seuils de stabilité | 0,1 % (TAG M3.1), 1 % et 0,2 % sur les dix dernières étapes | Le premier est sourcé, les deux autres sont des choix |

Le détail et les limites : `hypotheses_et_limites.md`.

## Ce qui ne peut pas être corrigé sans données

Voir `donnees_manquantes.md`. Les principales : la vraie part de transit, les volumes des petites rues, la situation depuis la fermeture de l'avenue, et un matin différent du soir.

## Demandé mais non fait

- **Test « axe caché » refait sur la v93.** Il faut relancer le réglage complet en Python pour chaque axe. Le test de la v83 est repris tel quel et signalé comme tel. Le refaire à partir des trajets publiés aurait donné un résultat trop flatteur, car ils sont déjà réglés sur ces axes.
- **Motifs de déplacement séparés** (travail, école, achats). Les comptages ne les distinguent pas : cela ajouterait des réglages impossibles à vérifier.
- **Calcul TomTom et relevés de bus.** Accord écrit de TomTom non reçu ; relevés commencés pendant les vacances.
