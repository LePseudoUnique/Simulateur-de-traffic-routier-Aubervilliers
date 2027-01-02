# Aperçu de la fiche par école (base : v103 + bandeau de la v104)

Livrée dans la v108 : voir `versions/v108/methode_ecoles.md`. Ce dossier garde la préparation.

- `apercu_ecoles.png` : les images.
- `ecoles.csv` : 54 établissements. Source : Annuaire de l'éducation, ministère de l'Éducation nationale, Licence Ouverte 2.0, lignes mises à jour le 23/12/2026 (https://data.education.gouv.fr/explore/dataset/fr-en-annuaire-education/). La colonne `rue_entree` remplace la rue de l'adresse quand l'entrée des élèves est ailleurs. `actif` à 0 retire une ligne.
- `controle` : écart entre la position de l'annuaire et la Base Adresse Nationale.
- `prepare_ecoles.py` : refait ce tableau. `ecoles.js`, `patch_ecoles.py` : le code à poser sur `sources/page`, après `patch104.py`. `construire_apercu.sh` : construction de l'aperçu.

## Choix, pas mesures
150 m autour de l'école, 3 rues montrées d'abord (`EC` dans `ecoles.js`). Ordre des rues : note d'enjeu de l'outil (accidents 45, transit 25, écoles et parcs 30). Une victime près d'un carrefour peut compter dans plusieurs rues.

## Reste à faire
- Le résumé (« écoles et crèches ») vient d'OpenStreetMap, crèches comprises, et compte les rues à moins de 120 m. Le calque vient de l'annuaire et regarde la rue de l'adresse. À aligner si possible.
