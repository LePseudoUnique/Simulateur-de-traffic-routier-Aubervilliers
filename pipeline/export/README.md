# Export axes — à brancher dans le simulateur

Fichiers propres issus de l'inventaire mesuré/estimé/manquant
(`../inventaire-mesure-estime-manquant.md`, 1er janvier 2027) et de
l'état des lieux du Landy (`../landy-rd20-etat-des-lieux.md`).
Le fichier principal du simulateur n'est pas touché : ces fichiers se
branchent à côté, lors d'une intégration future.

## Format

`axes.csv` et `axes.json` contiennent les mêmes 11 lignes, une par
axe, avec les colonnes :

| Colonne | Contenu |
|---|---|
| `axe` | Nom de l'axe |
| `statut` | `mesuré`, `estimé` ou `manquant` |
| `valeur_veh_jour` | Véhicules/jour ; **vide (CSV) / `null` (JSON) si manquant ou non relue, jamais zéro** |
| `sens` | Sens compté, ou précision directionnelle |
| `source` | Source exacte de la valeur |
| `date` | Date du comptage ou de l'estimation |
| `methode` | Comptage, capteurs, modèle… |
| `incertitude` | Limites connues, écarts non résolus |
| `prochaine_source` | Où aller chercher la donnée manquante |

## Brancher dans le simulateur

- Lire `axes.json` (ou `axes.csv`) au chargement et indexer par `axe`.
- N'utiliser `valeur_veh_jour` comme calage que si `statut` vaut
  `mesuré` ; afficher `source`, `date` et `incertitude` à côté.
- Si `statut` vaut `estimé`, afficher la valeur comme estimation du
  modèle, jamais comme un comptage.
- Si `statut` vaut `manquant`, ne pas inventer de valeur : afficher
  l'incertitude et, si utile, la `prochaine_source`.

## Règle de mise à jour

**Un axe ne passe à « mesuré » qu'avec un comptage sourcé et daté**
(source, date et méthode renseignées). Une fourchette de presse, une
lecture de carte Systra (±15 %) ou une sortie de modèle restent
`estimé` ou `manquant`. Toute modification se fait d'abord dans
l'inventaire, puis l'export est régénéré pour que CSV et JSON
concordent.
