# Combiner le projet avenue de la République avec tous les autres choix (v84)

Demande de Léo, 27 décembre 2026 : pouvoir choisir le projet **et** la fermeture définitive de la traversée, avec une alerte dès qu'un choix contredit le projet.

## Ce qui change

- Le projet se combine avec les trois villes de départ : travaux en cours, traversée rouverte, fermeture définitive. Avant, choisir l'un retirait l'autre.
- Aucun choix n'est bloqué. Si un choix ferme un passage dont le projet a besoin, la page affiche « Projet République non respecté » et dit lequel : la ville de départ, le plan ou une rue modifiée. L'alerte figure aussi sur la fiche imprimée. Le détail et les sources sont dans l'onglet Résultats.

## Ce que le projet demande

Liste modifiable : `calcul/projet_republique_regles.json`.

| Élément | Qui le prévoit | Source |
|---|---|---|
| Une voie pour les voitures, de la Mairie vers les Quatre-Chemins | Département | Bilan de concertation RD 20, 2025, p. 10 et 13 (https://ssd.fr/17582) |
| Couloir de bus en sens inverse et piste cyclable | Département | Même bilan, p. 10 et 13 |
| Détour par la rue Ferragus, autour du centre piéton | Étude Systra pour la Ville, pas une décision du Département | Étude Systra, éléments de diagnostic technique |
| Itinéraires de remplacement vers la Mairie : rues de Presles, Henri Barbusse, Léopold Réchossière, des Cités, Sadi Carnot, boulevard Félix Faure, avenue Victor Hugo | Département, plan schématique, hypothèse de travail | Même bilan, p. 11 |

Le tracé des itinéraires a été relevé sur le plan de la page 11, à environ 25 m près, puis suivi rue par rue sur le réseau du modèle : tous ces tronçons y sont ouverts dans le sens prévu.

**À confirmer avec le Département :** la liaison entre la rue Henri Barbusse et la rue des Cités. Le trait passe à environ 45 m de la rue Auvry et 110 m de la rue des Écoles. La rue Auvry est la plus probable. Elle n'est donc pas contrôlée par l'alerte. Le plan à 13 rues inverse cette rue.

## Comment l'alerte est calculée

Le moteur construit le réseau trois fois : ville de départ et projet, puis avec le plan, puis avec les rues modifiées. Un tronçon demandé par le projet et fermé à la fin est attribué à la première étape qui le ferme. Code : `horsProjet` dans `sources/page/calcul.js`, textes dans `sources/page/projet.js`.

## Limites

- La combinaison avec une traversée fermée est une hypothèse, pas un projet annoncé.
- Le calcul suppose que les bus et les vélos traversent la partie fermée, et que le couloir de bus attire autant de voyageurs que dans le projet complet. Pendant le chantier, ce n'est pas garanti. Le résultat est donc plutôt favorable.
- La solidité (11 jeux d'hypothèses) n'est pas calculée avec le projet.
- Les autres combinaisons (projet et filtres, projet et 13 rues) sont calculées sur un seul tirage.
- Avec une fermeture définitive, le projet et les 12 rues, les 5 tirages publiés donnent +3 % ± 15 de transit de quartier et 12 autres +11 % ± 12 : pas net, mais le transit augmente dans 13 tirages sur 17. Voir `methode_controle_tirages.md`.

## Faire évoluer

- **Le projet change** : modifier `calcul/projet_republique_regles.json`, puis `construire.sh`. Un carrefour inconnu ou une rue fermée dans ce sens arrête l'assemblage avec un message.
- **Publier une autre combinaison sur 5 tirages** : l'ajouter à `PROJET` dans `sources/cas.js`, puis `bash sources/projet.sh` (environ 45 min), puis `controle_tirages.js` et `construire.sh`.
- **Contrôle** : `node sources/tests/projet.js simulateur_v84.html`.

