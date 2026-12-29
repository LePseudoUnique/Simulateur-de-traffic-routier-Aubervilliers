# Simulateur d'Aubervilliers, version 69

La v68, avec de vraies files d'attente aux feux. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v69.html` dans un navigateur. Le fichier est autonome.

## Ce qui change

- **Files d'attente aux feux** : l'attente augmente avec le trafic, et une file trop longue bloque le carrefour précédent. Avant, un feu coûtait toujours 12 secondes.
- **Réglage sur les horaires de bus** : ils sont plus longs aux heures chargées, ce qui donne le retard rue par rue. Voir `methode_files_attente.md`.
- **Minutes perdues** : la page indique la durée d'un trajet et la part passée dans les bouchons. Aujourd'hui, un trajet en voiture dans la ville dure en moyenne 6 min 57 en pointe, dont environ la moitié d'attente.
- **« En journée » remplace « heure creuse »** : il y a presque autant de bouchons entre 11 h et 15 h qu'en pointe.
- **Deux plans choisis à nouveau** : 58 filtres, affiché à l'ouverture, et 20 filtres.

## Résultats à l'heure de pointe

Estimations du modèle, moyenne de 5 tirages ± écart type. Habitants : au moins 10 % de trafic en plus ou en moins autour de chez eux.

| Plan | Transit de quartier | Durée des trajets en ville | Habitants : plus de trafic | Habitants : moins de trafic |
|---|---|---|---|---|
| 74 filtres (v67) | -28 % ± 5,3 | +227 % ± 44 | 37 % | 34 % |
| **58 filtres** | -35 % ± 4,6 | +46 % ± 5,4 | 33 % | 27 % |
| 26 filtres (v67) | -26 % ± 4,7 | +14 % ± 3,0 | 20 % | 10 % |
| **20 filtres** | -23 % ± 11 | -0,3 % ± 0,6 | 5 % | 10 % |
| 74 filtres et 20 km/h (v67) | -26 % ± 4,1 | +250 % ± 50 | 36 % | 35 % |
| **58 filtres et 20 km/h** | -35 % ± 4,5 | +52 % ± 7,1 | 32 % | 33 % |
| 26 filtres et 20 km/h (v67) | -27 % ± 4,7 | +17 % ± 3,5 | 19 % | 22 % |
| **20 filtres et 20 km/h** | -28 % ± 9,4 | +2,6 % ± 0,9 | 6 % | 28 % |

En journée : 58 filtres, transit -32 % et durée +39 % ; 20 filtres, transit -18 % ± 9 et durée -0,2 %.

**Solidité** : les trois objectifs tiennent ensemble dans 89 % des 9 jeux d'hypothèses avec 20 filtres, 11 % avec 20 filtres et 20 km/h, 0 % avec 58 filtres. Sur les 5 tirages publiés, l'objectif « transit découragé » du plan à 20 filtres reste non concluant, car les tirages sont trop dispersés.

## Limites

- **Le modèle est juste en moyenne, pas à chaque feu.** Là où aucun bus ne passe, la rue reçoit le retard moyen. C'est le cas de l'arrivée de la rue Sadi Carnot sur le boulevard Félix Faure : le modèle y compte environ une minute, donc pas les 10 à 15 feux observés sur place.
- **Les horaires de bus sont prévus, pas mesurés.** Les jours de blocage n'y figurent pas. Certains bus ont une voie réservée : le retard des voitures peut être plus fort.
- **Aucune donnée GPS n'est utilisée.** Les conditions de TomTom interdisent de conserver ses résultats ou d'en tirer un outil sans accord écrit.
- Le trafic du RD 20 reste sous-estimé : 8 559 véhicules par jour contre 11 900 comptés.
- **Avec 58 filtres**, les trajets des habitants s'allongent de presque moitié, et plus d'habitants voient le trafic augmenter autour de chez eux que baisser. 5 quartiers sur 23 gardent des traversées.
- **Avec 20 filtres**, la baisse du transit varie beaucoup d'un tirage à l'autre. 14 quartiers sur 23 gardent des traversées.
- Le gain des bus avec le projet République (-60 % des Quatre-Chemins à la Mairie) suppose une voie entièrement libre. À lire comme un maximum.
- Avec un projet ajouté ou une rue modifiée, la page calcule sur un seul tirage.
- Filtres sur la limite communale, à voir avec la ville voisine : colonne `limite_communale_a_verifier` de `plan_par_rue.csv`. Les secours, livraisons et accès des riverains sont à vérifier sur place.

## Vérifications

- Calcul complet refait avec 58 filtres, puis avec 20 : aucune traversée dans les quartiers traités, aucun carrefour inaccessible en voiture.
- Le plan à 20 filtres donne la même chose dans la page et dans un calcul séparé.
- Chaque filtre rouvert seul déclenche bien l'alerte de raccourci : 58 sur 58, et 20 sur 20.
- Page parcourue sur écran d'ordinateur et de téléphone simulé, sans erreur. Pas de test sur un vrai téléphone.

## Fichiers

- `plan_par_rue.csv` : les filtres et doubles sens des deux plans, rue par rue
- `methode_files_attente.md` : les files d'attente, leur réglage et leurs limites
- `regle_choix_du_plan.md` : comment les deux plans ont été choisis
- `voitures_par_quartier.csv`, `origines_par_commune.csv` et les autres `methode_*.md` : repris de la v67. L'étude du bouton « Recalculer le plan » (`methode_recalcul.md`) et le plan République n'ont pas été refaits.
- `calcul/` : script (`python3 etude_circulation_aubervilliers_69.py`), données, résultats, et `retards_rues_69.json`, le retard par rue
- `tirages/` : les 17 tirages de trajets, recalculés
- `sources/` : `bash construire69.sh sortie.html` reconstruit la page ; `refaire_donnees.sh` refait d'abord les données si le calcul change
