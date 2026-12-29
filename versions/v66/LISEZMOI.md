# Simulateur d'Aubervilliers, version 66

La v65, avec un second plan de filtres. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v66.html` dans un navigateur. Le fichier est autonome.

## Ce qui change

- **Deux plans de filtres au choix**, avec ou sans zones à 20 km/h. Le plan complet (74 filtres) reste affiché à l'ouverture : c'est celui qui réduit le plus le transit. Le plan équilibré (26 filtres, 9 quartiers sur 23) est le second choix.
- **Les habitants dans le résultat principal** : la part de ceux qui auraient plus, ou moins, de trafic autour de chez eux s'affiche sous la phrase de résultat.
- **Onglet Comparer** : les deux plans côte à côte, avec tous les indicateurs.
- **Accord des communes voisines** : 10 filtres du plan complet sont sur la limite communale ou au-delà, dont 7 dans le plan équilibré. Les versions 61 à 65 n'en signalaient que 4.

## Résultats à l'heure de pointe

Estimations du modèle, moyenne de 5 tirages ± écart type.

| | Plan complet | Plan équilibré |
|---|---|---|
| Transit dans les rues de quartier | -41 % ± 5 | -29 % ± 7 |
| Durée des trajets en voiture dans la ville | +51 % ± 4 | +9,6 % ± 2 |
| Voitures dans la ville | -5,6 % ± 0,8 | -2,0 % ± 0,6 |
| Habitants avec au moins 10 % de trafic en plus autour de chez eux | 41 % | 17 % |
| Habitants avec au moins 10 % de trafic en moins | 31 % | 11 % |

## Limites

- Le plan équilibré laisse des raccourcis dans les 14 quartiers qu'il ne traite pas.
- Sa solidité face aux autres hypothèses n'a pas été testée. Celle du plan complet l'a été : résultat fragile.
- Les zones à 20 km/h sont les mêmes pour les deux plans. Elles avaient été placées pour le plan complet.
- Avec la ligne 15, le projet République ou une rue modifiée, le résultat vient d'un seul tirage.
- L'emplacement des filtres est à vérifier sur place : secours, livraisons, accès des riverains.

## Vérifications

- Le calcul des moyennes et des verdicts redonne tous les chiffres publiés du plan complet, pour les trois niveaux de report vers le vélo, en pointe et en heure creuse.
- Le moteur accéléré de la v65 donne les mêmes résultats que l'ancien sur le plan équilibré.
- La page donne les mêmes trafics, rue par rue, qu'un calcul séparé.
- Page parcourue sur un écran d'ordinateur et un écran de téléphone simulé, sans erreur. Pas de test sur un vrai téléphone.

## Fichiers

- `simulateur_v66.html` : la page
- `plan_par_rue.csv` : les filtres, avec le ou les plans auxquels ils appartiennent
- `regle_choix_du_plan.md` : la règle suivie pour choisir les 9 quartiers, fixée avant de voir les résultats
- `sources/` : `bash construire66.sh <sortie.html>` reconstruit la page. `sources/plan2/` contient les calculs du plan équilibré.
- `methode_recalcul.md`, `methode_indicateurs.md`, `origines_par_commune.csv` : repris de la v65
- Le script de calcul reste celui de la v65 (dossier `calcul/` de la v65).
