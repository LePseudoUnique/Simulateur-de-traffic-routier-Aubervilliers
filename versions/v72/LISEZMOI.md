# Simulateur d'Aubervilliers, version 72

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v72.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

**Suivi du bouton « Actualiser »** : une barre indique le pourcentage, l'étape en cours (« Essai 12 sur 26 ») et le temps restant, estimé d'après la vitesse de l'appareil. Le calcul, le plan et les chiffres sont ceux de la v71.

## Rappel : la correction de la v71

**Le plan de sens uniques de la v70 contenait deux erreurs. Ne pas reprendre son chiffre de -29 %.**

- **Quai Adrien Agnés, retiré du plan.** Le plan coupait la traversée d'un axe où l'étude Systra place environ 11 700 véhicules par jour. Le modèle n'en compte qu'environ 3 000.
- **Rue Paul Bert, fermée dans le modèle.** Une partie est piétonne depuis mi-mars 2026, l'autre ne sert qu'à l'accès au club de tennis ([journal municipal d'avril 2026, p. 18](https://www.aubervilliers.fr/IMG/pdf/lna98-batweb.pdf)). La partie piétonne va de la rue des Cités à la rue Henri Barbusse (précision de Léo Hardi-Bost, 26/12/2026) : c'est le seul tronçon de cette rue dans le modèle, il est fermé en entier.
- **Nouvelle règle** : une rue trop circulée selon les comptages ne peut plus entrer dans le plan, ni par « Actualiser ». Liste : `calcul/rues_hors_plan.csv`.
- Tous les trajets et tous les calculs ont été refaits. Les chiffres des filtres bougent donc un peu.

Le reste de la page est celui de la v70 : ouverture sur les sens uniques, bouton « Actualiser », carte « Bouchons », calques à cumuler.

## Résultats à l'heure de pointe

Estimations du modèle, moyenne de 5 tirages ± écart type. Habitants : au moins 10 % de trafic en plus ou en moins autour de chez eux.

| Plan | Transit de quartier | Durée des trajets en ville | Voitures en ville | Habitants : plus de trafic | Habitants : moins de trafic | Détour moyen pour accéder à une rue | Solidité |
|---|---|---|---|---|---|---|---|
| **Sens uniques, 17 rues** | -25 % ± 5,7 | +0,7 % ± 1,0 | -1,4 % | 9 % | 11 % | 24 m | 0 % |
| 58 filtres | -32 % ± 1,9 | +45 % ± 9,0 | -5,2 % | 33 % | 26 % | 266 m | 0 % |
| 20 filtres | -24 % ± 5,4 | +0,1 % ± 1,0 | -2,0 % | 4 % | 10 % | 95 m | 89 % |

En journée : sens uniques, transit -16 % ± 4,2 ; 58 filtres, -30 % ± 4,1 ; 20 filtres, -18 % ± 8,5.

**Solidité** : part des 9 jeux d'hypothèses où les trois objectifs tiennent ensemble. Les sens uniques atteignent l'objectif de transit de quartier dans 7 cas sur 9 et celui des habitants dans 8 cas sur 9. Ils n'atteignent jamais le troisième, « transit découragé » : le transit quitte les petites rues mais reste en partie en ville, sur les grands axes. C'est pourquoi la page affiche « Résultat fragile ».

## À vérifier sur place

- **10 des 17 rues sont déjà à sens unique et changeraient de sens** : stationnement, sorties de garage, livraisons, feux et panneaux.
- **Parkings** : 11 parkings souterrains ou à étages sont connus dans OpenStreetMap. Tous restent accessibles, avec moins de 40 m de détour en moyenne. La liste est sûrement incomplète : les parkings d'immeubles y figurent rarement.
- Avec 58 filtres, un filtre tombe à côté d'une entrée de parking souterrain, rue de Presles.
- Rues de bus : liste d'OpenStreetMap et d'Île-de-France Mobilités. À confirmer avec la RATP avant toute décision.
- Écoles, secours et vélos à contresens dans les rues étroites.

## Limites

- **Sens uniques et 20 filtres font jeu égal** sur le transit : l'écart est plus petit que la variation d'un tirage à l'autre.
- **Le trafic du quai Adrien Agnés reste très sous-estimé** (environ 3 000 véhicules par jour contre 11 700). Les reports vers cet axe sont incertains.
- **Écart avec les comptages gardés pour contrôle** : 25,9 % en médiane, juste au-dessus du seuil de 25 % fixé (22,8 % en v70).
- **La carte « Bouchons » est une estimation**, pas du temps réel. Elle est réglée sur les horaires de bus. Les rues sans bus sont moins fiables : trait plus fin et plus pâle.
- Le modèle est juste en moyenne, pas à chaque feu. Il sous-estime encore la file de la rue Sadi Carnot vers le boulevard Félix Faure.
- Le trafic du RD 20 reste sous-estimé.
- Avec un projet ajouté ou une rue modifiée, les chiffres viennent d'un seul tirage.
- Aucune donnée GPS n'est utilisée. Les conditions de TomTom interdisent d'en tirer un outil sans accord écrit.

## Vérifications

- Calcul complet refait. Tous les carrefours restent accessibles.
- Page et calcul séparé donnent la même chose pour les sens uniques et les 20 filtres. La page et le script Python diffèrent un peu (-24,8 % contre -25,0 % de transit) ; la page affiche les chiffres du script.
- Chaque filtre rouvert seul déclenche l'alerte de raccourci : 58 sur 58, et 20 sur 20.
- 48 combinaisons de calques essayées sur écran d'ordinateur et de téléphone simulé, sans erreur. Pas de test sur un vrai téléphone.

## Fichiers

- `plan_par_rue.csv` : sens uniques (sens de circulation, rues de début et de fin) et filtres, rue par rue
- `regle_choix_du_plan.md`, `methode_recalcul.md`, `methode_files_attente.md` : les méthodes
- `voitures_par_quartier.csv`, `origines_par_commune.csv`, `methode_indicateurs.md`, `methode_voitures_habitants.md` : repris de la v67
- `calcul/` : script (`python3 etude_circulation_aubervilliers_71.py`), données et résultats
- `tirages/` : les 17 tirages de trajets
- `preparation/` : programmes d'étude, gardés à titre de trace

## Faire évoluer l'outil

- **Ajouter un calque** : une ligne dans `sources/calques.js`, tableau `COUL` (couleur) ou `SUR` (information à cumuler). `NON` contient les cumuls interdits et leur raison, `VUES` les vues toutes prêtes.
- **Changer la source des bouchons** : remplacer `calcul/retards_rues_71.json` au même format.
- **Changer le plan de sens uniques** : remplacer `calcul/plan_sens_uniques_71.json`.
- **Fermer une rue dans le modèle** : une ligne dans `calcul/rues_fermees.csv`. Il faut ensuite refaire les tirages (`--tirages 0-16`) et retirer les tronçons correspondants de `sources/attributs_brins.json`.
- **Interdire une rue au plan** : une ligne dans `calcul/rues_hors_plan.csv`.
- **Reconstruire** : `python3` sur le script de `calcul/`, puis `bash sources/refaire_donnees.sh`, puis `bash sources/construire72.sh sortie.html`. Pour un changement de page seul, la dernière commande suffit.
- **Contrôler** : `sources/tests/page72.js`, `calques72.js`, `filtres72.js` et `actualiser72.js`, `progression72.js`.
