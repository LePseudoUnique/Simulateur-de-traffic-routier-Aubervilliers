# Données qui manquent

Classées par effet attendu sur la fiabilité. Aucune ne peut être remplacée par un meilleur calcul.

| Priorité | Donnée | Ce qu'elle réglerait | Qui peut la fournir | Où |
|---|---|---|---|---|
| 1 | Comptages par heure et par sens, **depuis la fermeture** de l'avenue de la République | Première vérification de la ville d'aujourd'hui | Ville, Département, une semaine de tubes ou de radars | Rues André Karman, Heurtault, Charles Tillon, Raspail, Solférino, des Cités, Henri Barbusse |
| 2 | Part de transit : relevé de plaques anonymisé ou données de téléphones, entrées et sorties de la ville | La plus grosse inconnue : 20, 30 ou 50 % | Département, DRIEAT, fournisseur de données | 8 à 10 portes principales, dont Félix Faure, Division Leclerc, Jean Jaurès, Victor Hugo |
| 3 | Comptages séparés matin, midi et soir | Trajets du matin et du soir différents | Mêmes relevés que 1, gardés heure par heure | Mêmes rues et grands axes |
| 4 | Quatre comptages ou plus gardés pour la vérification seule | Une vraie validation indépendante | Mêmes relevés | Rues différentes de celles du réglage |
| 5 | Données horaires brutes de l'étude Systra (50 comptages) | Remplacer des volumes lus sur une carte à 20 % près | Ville d'Aubervilliers | Toute la ville |
| 6 | Temps de parcours mesurés sur les axes | Réglage des bouchons | Relevé des bus déjà commencé, à utiliser hors vacances ; accord écrit pour TomTom | Axes de bus |
| 7 | Évolution avant et après des quartiers apaisés voisins | Trajets qui disparaissent, au lieu d'une moyenne d'études étrangères | Paris, Plaine Commune, Département | Quartiers comparables |
| 8 | Prix payés pour les panneaux, potelets et bornes, et nombre posé par rue | Page « Coût » : remplacer des prix nationaux et des quantités supposées. Sans effet sur le trafic | Ville, Plaine Commune (bordereau de prix, marchés de voirie) | Toute la ville |
| 9 | Mesures de bruit de quelques jours devant des façades, et part des camions et deux-roues par rue | Page « Bruit » : vérifier les niveaux calculés. Sans effet sur le trafic | Bruitparif, Ville, Département | Une petite rue, une rue de bus, un grand axe |
| 10 | Rue d'entrée des élèves de chaque école | Page « Écoles » : regarder la bonne rue. Sans effet sur le trafic | Ville, écoles | 54 établissements, d'abord les 20 dont la position est approximative |

Toutes ces données doivent rester des totaux par rue et par heure. Aucune plaque, aucun trajet individuel n'est nécessaire dans le projet.

**Vérification seule, ajoutée en v109** : la carte 2024 du Département (18 portions de rue, moyennes de 2021 à 2023, `calcul/verification_departement.csv`). Elle ne donne ni le sens, ni l'heure, ni la situation depuis le chantier.

**Pour les ajouter** : une ligne par point et par sens dans `calcul/points_de_comptage.csv`, avec `reglage` à 0 pour les garder en vérification. Puis `sources/construire.sh` et `sources/robustesse.sh`.
