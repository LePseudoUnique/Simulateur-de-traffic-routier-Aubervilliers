# Les écoles (v108)

Un calque « Écoles » sur la carte, une fiche par école et une page « Écoles » dans « Voir les détails ». **Rien n'entre dans le calcul du trafic.**

## La liste
`calcul/ecoles.csv`, une ligne par établissement : 54 écoles, collèges et lycées ouverts. Source : [Annuaire de l'éducation](https://data.education.gouv.fr/explore/dataset/fr-en-annuaire-education/), ministère de l'Éducation nationale, Licence Ouverte 2.0, lignes mises à jour le 23/12/2026. Ni téléphone ni courriel ne sont repris. Les sections rattachées (SEGPA, section professionnelle), les services administratifs et l'institut médico-éducatif n'ont pas de fiche. Les crèches n'y sont pas.

- **Corriger l'entrée des élèves** : écrire le nom de la rue dans `rue_entree` (la rue doit passer à 150 m au plus), ou changer `lat` et `lon`.
- **Retirer une école** : `actif` à 0. **En ajouter une** : une ligne de plus.
- **Refaire la liste** : `sources/ecoles_annuaire.py`, puis `construire.sh`.

`controle` donne l'écart avec la Base Adresse Nationale. Au-delà de 60 m, ou si la position est « rue seulement », la fiche dit que la position est approximative : 20 établissements.

## Le calcul
1. **La rue devant.** La rue qui porte le nom de l'adresse, à 150 m au plus. Sinon la plus proche, et la fiche le dit.
2. **Avant et après.** Mêmes chiffres et mêmes règles que « Ma rue » : moyenne de 5 calculs pour les plans publiés, et 4 sur 5 doivent aller dans le même sens.
3. **Autour.** Rues et victimes d'accidents à moins de 150 m (un choix).
4. **Rues à apaiser.** Rues locales, dans l'ordre de la note d'enjeu de l'outil : accidents (45 points), transit (25), écoles et parcs proches (30).

Réglages : `EC` dans `sources/page/ecoles.js`.

## Limites
- Le modèle sous-estime les petites rues et presque aucune n'est comptée. La fiche écrit « Nombre à ne pas citer ».
- L'adresse n'est pas toujours l'entrée des élèves.
- Une victime près d'un carrefour peut compter dans deux rues, ou pour deux écoles voisines.
- Le résumé (« écoles et crèches ») compte autrement : lieux d'OpenStreetMap, crèches comprises, et toutes les rues à moins de 120 m.

Contrôle : `sources/tests/ecoles.js`.
