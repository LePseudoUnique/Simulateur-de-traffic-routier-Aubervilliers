# Simulateur d'Aubervilliers, version 110

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v110.html` dans un navigateur. Aucune version précédente n'a été modifiée.

## Ce qui change

**Les calculs, le trafic et les effets des plans sont ceux de la v109.** Un plan peut maintenant être réalisé en plusieurs phases.

- **Bouton « Réaliser en plusieurs phases »**, sous le résumé d'un plan. Choisir 2, 3 ou 4 phases.
- **Deux priorités au choix** : « Ménager les rues voisines » (par défaut) ou « Baisser le transit plus tôt ».
- **Une frise** « Avant, phase 1, 2, 3 » change la carte. À droite : ce qu'il faut modifier, ce qui s'améliore, ce qui se dégrade.
- **« À surveiller »** signale une phase où le transit augmente, ou une gêne de passage dans une rue.
- **Déplacer un changement** d'une phase à l'autre : l'outil refait le calcul.
- **Tout plan** : rues suggérées, filtres, 20 km/h, rues choisies à la main, projets, autres moments de la journée, ville à un mois précis.
- **Partage et impression** : les phases sont dans le lien et sur la fiche d'une page.

Pour les 12 rues de la pré-suggestion, en 3 phases, le transit baisse de 3,8 %, puis 6,7 %, puis 20,5 % si on ménage les rues voisines. Il baisse de 13,0 %, puis 17,6 %, puis 20,5 % avec l'autre priorité, mais les autres rues sont environ trois fois plus chargées entre deux phases. Moyenne de 5 tirages, marges dans `methode_phases.md`.

**Limite principale** : pour un autre plan, les phases intermédiaires sont calculées sur un seul tirage. Ce sont des ordres de grandeur, et la page le dit.

Où : `sources/page/phases.js` (affichage), `sources/phases_ordre.js` (choix de l'ordre), `sources/phases_calcul.js` (mesures faites d'avance). Méthode, vérification et réglages : `methode_phases.md`.

## Contrôles

Les 59 séries de contrôles passent, sur ordinateur et sur téléphone simulé. Contrôle propre à la version : `sources/tests/phases.js` (59 points sur ordinateur, 54 sur téléphone simulé). Aucun essai sur un vrai téléphone.

Reconstruire : `bash sources/construire.sh simulateur_v110.html`.

## Rappel, version 109 : le modèle face aux comptages du Département

La nouveauté est dans les détails, page « Comptages », bloc « Autre vérification : la carte du Département ».

- 18 portions de rue comparées, 7 bien reproduites. Aucune n'a servi au réglage.
- Le calcul du trafic et les effets des plans n'ont pas changé depuis la v108.
- Détail, sources et limites : `methode_comptages_departement.md`. Résultats : `verification_departement_resultats.csv`.
- Contrôle propre à la version : `sources/tests/comptages_dep.js`.
