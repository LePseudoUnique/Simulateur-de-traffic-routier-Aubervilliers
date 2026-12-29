# Simulateur d'Aubervilliers, version 73

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v73.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## À retenir

**Les sens uniques restent la meilleure piste, mais leur effet est plus faible qu'annoncé avant.** Ils retirent environ 17 % du transit dans les rues de quartier, presque sans allonger les trajets. Le grand plan de filtres en retire deux fois plus, mais les trajets en ville durent moitié plus longtemps et 43 % des habitants auraient plus de trafic autour de chez eux.

**Les baisses des versions précédentes étaient trop optimistes.** Le modèle laissait passer trop de voitures dans les petites rues.

## Résultats à l'heure de pointe, ville d'aujourd'hui

Estimations du modèle, moyenne de 5 tirages ± écart type.

| Plan | Transit de quartier | Durée des trajets en ville | Voitures en ville | Temps perdu aux feux | Durée des bus | Habitants : plus / moins de trafic |
|---|---|---|---|---|---|---|
| **Sens uniques, 12 rues** | -17 % ± 7 | +1,0 % ± 0,5 | -1,8 % | +1 % ± 2 | +0,6 % | 12 % / 17 % |
| 15 filtres | -8 % ± 8 | +1,1 % ± 0,5 | -2,0 % | -0,4 % ± 1 | -0,9 % | 5 % / 7 % |
| 35 filtres | -34 % ± 23 | +46 % ± 3 | -6,9 % | +74 % ± 7 | -5,3 % | 43 % / 32 % |

Avec les sens uniques, les petites rues perdent 6 % de leurs voitures et les grands axes n'en gagnent presque pas (+0,2 %). En journée, la baisse du transit n'est que de 4 % ± 7 : elle n'est pas sûre.

**Dans les deux autres situations**, à l'heure de pointe :

| Situation | Sans aménagement | Sens uniques | 15 filtres | 35 filtres |
|---|---|---|---|---|
| Traversée rouverte | référence | -19 % ± 10 | -7 % ± 3 | -17 % ± 15 |
| Fermeture définitive, comparée à la traversée rouverte | +18 % ± 9 | -1 % ± 7 | +9 % ± 6 | -19 % ± 25 |

**Une fermeture définitive de la traversée** ajouterait donc environ 18 % de transit dans les rues de quartier et 5 % de durée. Les sens uniques effacent la hausse du transit, pas celle de la durée. C'est une hypothèse : aucune annonce trouvée au 26 décembre 2026.

## Les effets moins agréables du plan de sens uniques

- **Rue des Cités : le trafic double**, d'environ 90 à 180 voitures par heure. C'est une rue de déviation prévue par le Département.
- **Rue Solférino** : de 10 à 80 voitures par heure. **Rue Ernest Prévost** : de 195 à 236.
- **Rue Henri Barbusse** : le plan inverse le sens de cette rue, elle aussi prévue comme déviation. À discuter avec le Département.
- 7 des 12 rues sont déjà à sens unique et changeraient de sens. Stationnement, garages, livraisons et panneaux sont à vérifier sur place.
- 23 commerces auraient une rue plus calme, 41 une rue plus chargée.

**Une variante évite toutes les rues de déviation** : 13 rues, -13 % ± 5 de transit, aucun allongement des trajets (-0,3 %). L'écart avec le plan retenu n'est pas sûr. Détails dans `regle_choix_du_plan.md`.

## Ce qui change

- **Feux** : un vert par rue, calculé selon le trafic (`methode_feux.md`).
- **Trois situations de départ** : avec les travaux, traversée rouverte, fermeture définitive (`methode_etat_des_rues.md`). Changer l'état d'une rue = une ligne dans un tableau.
- **Plans recalculés** avec ce trafic, sans aucune rue de bus dans les sens uniques.
- **Temps perdu et durée des bus** affichés pour chaque plan.
- **Commerces** : plus aucun pourcentage de ventes (`methode_commerces.md`).
- **Journal des versions** dans la page.

## Solidité

Les 9 jeux d'hypothèses donnent tous une baisse du transit avec les sens uniques, de -13 % à -20 %. Avec 0 % ou 100 % du transit guidé par GPS : -15 % et -18 %. Le résultat reste noté « fragile », car les trois objectifs fixés au départ ne sont réunis que dans 1 cas sur 9 : le transit quitte les petites rues, mais reste en ville sur les grands axes.

## Limites

- **Comptages** : l'écart est de 3 % en médiane sur les 6 comptages réels qui ont servi au réglage, mais de 35 % sur les 13 repères gardés à part. L'objectif était 25 %. Un chiffre pour une rue précise est donc un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** La situation d'aujourd'hui est une prévision.
- **Rue André Karman** : le modèle n'y voit que 8 % de voitures en plus depuis la fermeture. La déviation ressentie sur place est bien plus forte. Un comptage y serait très utile.
- **Rue Sadi Carnot vers le boulevard Félix Faure** : le modèle en fait le feu le plus chargé de la ville, mais ne retrouve pas les attentes de 10 à 15 feux.
- **Réglage des feux** : valeurs courantes, pas des relevés. À demander à la mairie ou au Département.
- Le trafic régional sur les avenues autour de la ville est une estimation. Un plan qui en dépendait trop a été écarté.
- Avec un projet ajouté ou une rue modifiée, les chiffres viennent d'un seul tirage.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- Calcul complet refait. La page et le calcul séparé donnent exactement les mêmes trafics, rue par rue, pour les plans essayés.
- Chaque filtre rouvert seul déclenche l'alerte de raccourci : 35 sur 35, dans les trois situations.
- « Actualiser » essayé dans les trois situations : environ 2 minutes sur 4 cœurs.
- 48 combinaisons de calques essayées sur écran d'ordinateur et de téléphone simulé, sans erreur. Pas de test sur un vrai téléphone.

## Fichiers

- `plan_par_rue.csv` : sens uniques et filtres, rue par rue
- `regle_choix_du_plan.md`, `methode_feux.md`, `methode_etat_des_rues.md`, `methode_recalcul.md`, `methode_files_attente.md`, `methode_commerces.md`, `methode_indicateurs.md` : les méthodes
- `voitures_par_quartier.csv`, `origines_par_commune.csv`, `methode_voitures_habitants.md` : repris de la v67
- `calcul/` : script (`python3 etude_circulation_aubervilliers_73.py`), données et résultats
- `tirages/` : les 17 tirages de trajets
- `preparation/` : programmes d'étude, gardés à titre de trace

## Faire évoluer l'outil

- **Changer l'état d'une rue** : une ligne dans `calcul/etat_des_rues.csv`, puis `bash sources/situations.sh` et `bash sources/construire73.sh sortie.html`.
- **Changer le plan de sens uniques** : remplacer `calcul/plan_sens_uniques_73.json`.
- **Changer les filtres** : remplacer `calcul/plan_quartiers_73.json`, et `ordre.json` et `etapes.json` dans `sources/plan2/`.
- **Interdire une rue au plan** : une ligne dans `calcul/rues_hors_plan.csv`.
- **Changer la source des bouchons** : remplacer `calcul/retards_rues_73.json` au même format.
- **Ajouter un calque** : une ligne dans `sources/calques.js`.
- **Ajouter une version au journal** : `sources/versions.json`.
- **Tout refaire** : `python3` sur le script de `calcul/`, puis `bash sources/refaire_donnees.sh`, puis `bash sources/construire73.sh sortie.html`. Environ une heure sur 4 cœurs.
- **Tableau de solidité** : `preparation/jeux_sensibilite.py`, puis `sources/sensibilite73.js`.
- **Contrôler** : `page73.js`, `calques73.js`, `filtres73.js`, `actualiser73.js` et `progression73.js` dans `sources/tests/`.
