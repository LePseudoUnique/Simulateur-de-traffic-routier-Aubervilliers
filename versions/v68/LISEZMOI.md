# Simulateur d'Aubervilliers, version 68

La v67, avec deux nouveaux plans de filtres choisis sur les trajets corrigés. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v68.html` dans un navigateur. Le fichier est autonome.

## Ce qui change

- **Plan affiché à l'ouverture : 57 filtres** dans 18 quartiers sur 23, et 5 rues à double sens. C'est le plan qui baisse le plus le transit parmi ceux étudiés. Il remplace celui à 74 filtres.
- **Plan léger : 20 filtres** dans 7 quartiers, et 2 rues à double sens. Il remplace celui à 26 filtres.
- **20 km/h** : disponible avec les deux plans.
- **Solidité** : le plan léger est lui aussi testé sur 9 jeux d'hypothèses.
- **Onglet « Comparer »** : les quatre plans, avec et sans 20 km/h, sur les mêmes trajets.

## Résultats à l'heure de pointe

Estimations du modèle, moyenne de 5 tirages ± écart type. Habitants : au moins 10 % de trafic en plus ou en moins autour de chez eux.

| Plan | Transit de quartier | Durée des trajets en ville | Habitants : plus de trafic | Habitants : moins de trafic |
|---|---|---|---|---|
| 74 filtres (v67) | -28 % ± 3,8 | +186 % ± 33 | 44 % | 32 % |
| **57 filtres** | -33 % ± 5,0 | +46 % ± 6,5 | 39 % | 25 % |
| 26 filtres (v67) | -24 % ± 4,2 | +14 % ± 2,5 | 21 % | 9 % |
| **20 filtres** | -15 % ± 9,6 | 0 % ± 0,9 | 6 % | 7 % |
| 74 filtres et 20 km/h (v67) | -25 % ± 3,3 | +232 % ± 42 | 42 % | 34 % |
| **57 filtres et 20 km/h** | -31 % ± 4,5 | +54 % ± 8,3 | 37 % | 30 % |
| 26 filtres et 20 km/h (v67) | -28 % ± 3,7 | +19 % ± 2,7 | 21 % | 19 % |
| **20 filtres et 20 km/h** | -22 % ± 8,0 | +4,4 % ± 0,6 | 6 % | 27 % |

En heure creuse : 57 filtres, transit -40 % ± 8 et durée +24 % ± 2 ; 20 filtres, transit -19 % ± 14 et durée +0,8 % ± 0,4.

## Limites

- **Aucun plan n'atteint les trois objectifs.** Le plan à 57 filtres allonge trop les trajets des habitants. Celui à 20 filtres n'a pas d'effet assez net sur le transit.
- **Tous les résultats sont fragiles.** Les trois objectifs tiennent ensemble dans 0 % des 9 jeux d'hypothèses avec 57 filtres, 44 % avec 20 filtres, 0 % avec le 20 km/h.
- **Des quartiers gardent des traversées** : 5 sur 23 avec 57 filtres, 16 sur 23 avec 20 filtres.
- Avec 57 filtres, plus d'habitants voient le trafic augmenter autour de chez eux que baisser.
- Les écarts de transit entre 57, 74 et 26 filtres sont proches de la dispersion entre tirages. L'écart de durée, lui, est net.
- Les plans à 74 et 26 filtres sont repris de la v67. Les zones à 20 km/h diffèrent de la v67 sur 8 tronçons.
- Avec un projet ajouté ou une rue modifiée, la page calcule sur un seul tirage.
- Quand une rue dépasse largement sa capacité, la formule d'encombrement s'emballe : la durée n'est pas à lire au point près.
- Filtres sur la limite communale, à voir avec la ville voisine : colonne `limite_communale_a_verifier` de `plan_par_rue.csv`. Les secours, livraisons et accès des riverains sont à vérifier sur place.

## Vérifications

- Calcul complet refait avec 57 filtres, puis avec 20 : aucune traversée dans les quartiers traités, aucun carrefour inaccessible en voiture.
- Le plan à 20 filtres donne la même chose dans la page et dans un calcul séparé.
- Chaque filtre rouvert seul déclenche bien l'alerte de raccourci : 57 sur 57, et 20 sur 20.
- Page parcourue sur écran d'ordinateur et de téléphone simulé, sans erreur. Pas de test sur un vrai téléphone.

## Fichiers

- `plan_par_rue.csv` : les filtres et doubles sens des deux plans, rue par rue
- `regle_choix_du_plan.md` : comment les deux plans ont été choisis
- `voitures_par_quartier.csv`, `origines_par_commune.csv`, `methode_*.md`, `preparation/`, `tirages/` : repris de la v67. L'étude du bouton « Recalculer le plan » (`methode_recalcul.md`) porte sur les sens uniques et n'a pas été refaite.
- `calcul/` : script (`python3 etude_circulation_aubervilliers_68.py`), données et résultats
- `sources/` : `bash construire68.sh sortie.html` reconstruit la page ; `refaire_donnees.sh` refait d'abord les données si le calcul change
