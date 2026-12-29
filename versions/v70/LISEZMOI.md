# Simulateur d'Aubervilliers, version 70

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v70.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

- **La page s'ouvre sur un plan de sens uniques optimisé** : 19 rues locales, aucune rue de bus. Les filtres modaux restent disponibles dans le même menu.
- **Bouton « Actualiser »** : après un changement de rue, la page signale que le plan n'est plus à jour. Le calcul part au clic et prend environ 40 secondes sur un ordinateur. Voir `methode_recalcul.md`.
- **Carte « Bouchons »** : temps de trajet comparé à la rue vide. Moins de 1,3 fois, fluide ; de 1,3 à 2, ralenti ; de 2 à 3, chargé ; au-delà, saturé.
- **Calques réorganisés** : une seule couleur de carte à la fois, et des informations à cumuler par-dessus. Un cumul inutile est grisé, avec la raison. Trois vues toutes prêtes : Apaiser, Sécurité, Commerces.

## Résultats à l'heure de pointe

Estimations du modèle, moyenne de 5 tirages ± écart type. Habitants : au moins 10 % de trafic en plus ou en moins autour de chez eux.

| Plan | Transit de quartier | Durée des trajets en ville | Voitures en ville | Habitants : plus de trafic | Habitants : moins de trafic | Détour moyen pour accéder à une rue | Solidité |
|---|---|---|---|---|---|---|---|
| **Sens uniques, 19 rues** | -29 % ± 10 | +0,9 % ± 0,7 | -1,3 % | 12 % | 12 % | 37 m | 11 % |
| 58 filtres | -35 % ± 4,6 | +46 % ± 5,4 | -5,7 % | 33 % | 27 % | 267 m | 0 % |
| 20 filtres | -23 % ± 11 | -0,3 % ± 0,6 | -2,3 % | 5 % | 10 % | 95 m | 89 % |

En journée : sens uniques, transit -25 % ± 5,8 et durée +0,5 %.

**Solidité** : part des 9 jeux d'hypothèses où les trois objectifs tiennent ensemble. Les sens uniques atteignent toujours l'objectif de transit de quartier (9 sur 9) et presque toujours celui des habitants (8 sur 9). Ils manquent en général le troisième, « transit découragé » : le transit quitte les petites rues mais reste en partie en ville, sur les grands axes. C'est pourquoi la page affiche « Résultat fragile ».

## À vérifier sur place

- **11 des 19 rues sont déjà à sens unique et changeraient de sens** : stationnement, sorties de garage, livraisons, feux et panneaux.
- **Parkings** : 11 parkings souterrains ou à étages sont connus dans OpenStreetMap. Tous restent accessibles, avec 55 m de détour au plus. La liste est sûrement incomplète : les parkings d'immeubles y figurent rarement.
- Avec 58 filtres, un filtre tombe à côté d'une entrée de parking souterrain, rue de Presles.
- Rues de bus : liste d'OpenStreetMap et d'Île-de-France Mobilités. À confirmer avec la RATP avant toute décision.
- Écoles, secours et vélos à contresens dans les rues étroites.

## Limites

- **La baisse du transit varie de ± 10 points d'un tirage à l'autre.** L'écart entre sens uniques et 20 filtres n'est donc pas certain.
- **La carte « Bouchons » est une estimation**, pas du temps réel. Elle est réglée sur les horaires de bus. Les rues sans bus sont moins fiables : trait plus fin et plus pâle.
- Le modèle est juste en moyenne, pas à chaque feu. Il sous-estime encore la file de la rue Sadi Carnot vers le boulevard Félix Faure.
- Le trafic du RD 20 reste sous-estimé.
- Avec un projet ajouté ou une rue modifiée, les chiffres viennent d'un seul tirage.
- Aucune donnée GPS n'est utilisée. Les conditions de TomTom interdisent d'en tirer un outil sans accord écrit.

## Vérifications

- Calcul complet refait. Tous les carrefours restent accessibles.
- Page et calcul séparé donnent la même chose pour les sens uniques et les 20 filtres. La page et le script Python diffèrent un peu (-29,1 % contre -28,6 % de transit) ; la page affiche les chiffres du script.
- Chaque filtre rouvert seul déclenche l'alerte de raccourci : 58 sur 58, et 20 sur 20.
- 48 combinaisons de calques essayées sur écran d'ordinateur et de téléphone simulé, sans erreur. Pas de test sur un vrai téléphone.

## Fichiers

- `plan_par_rue.csv` : sens uniques (sens de circulation, rues de début et de fin) et filtres, rue par rue
- `regle_choix_du_plan.md`, `methode_recalcul.md`, `methode_files_attente.md` : les méthodes
- `voitures_par_quartier.csv`, `origines_par_commune.csv`, `methode_indicateurs.md`, `methode_voitures_habitants.md` : repris de la v67
- `calcul/` : script (`python3 etude_circulation_aubervilliers_70.py`), données et résultats
- `tirages/` : les 17 tirages de trajets
- `preparation/` : programmes d'étude, gardés à titre de trace

## Faire évoluer l'outil

- **Ajouter un calque** : une ligne dans `sources/calques.js`, tableau `COUL` (couleur) ou `SUR` (information à cumuler). `NON` contient les cumuls interdits et leur raison, `VUES` les vues toutes prêtes.
- **Changer la source des bouchons** : remplacer `calcul/retards_rues_70.json` au même format.
- **Changer le plan de sens uniques** : remplacer `calcul/plan_sens_uniques_70.json`.
- **Reconstruire** : `python3` sur le script de `calcul/`, puis `bash sources/refaire_donnees.sh`, puis `bash sources/construire70.sh sortie.html`. Pour un changement de page seul, la dernière commande suffit.
- **Contrôler** : `sources/tests/page70.js`, `calques70.js`, `filtres70.js` et `actualiser70.js`.
