# Les voitures animées, le rideau et la présentation (v74)

## Ce que montrent les points

**Un point est une voiture du modèle.** Pour chaque sens de chaque rue, le modèle donne deux chiffres : le débit et le temps de passage. Le nombre de voitures présentes au même moment est leur produit :

> voitures présentes = voitures par heure × temps de passage en heures

C'est la loi de Little, valable pour toute file d'attente en régime stable. Une rue bouchée a donc plus de points, et ils avancent plus lentement. Aucun effet n'est ajouté à la main.

- **Vitesse** : le mouvement est accéléré 10 fois. Le nombre de points, lui, n'est pas multiplié.
- **Aux carrefours** : chaque point choisit une rue au hasard, avec des proportions calculées pour redonner les débits du modèle. Pas de demi-tour, sauf s'il n'y a pas d'autre choix, ni de virage interdit. Un point n'est donc pas un trajet réel d'un bout à l'autre.
- **Zone** : les rues de la ville, hors A86. Les rues voisines sont colorées, mais sans points.
- **Tirage** : les points viennent du calcul affiché sur la carte, donc d'un seul tirage.

## Quand on ferme une rue

La page refait le calcul complet, puis compare l'ancien et le nouveau nombre de voitures, rue par rue. Les voitures en trop passent en bleu-vert, tournent en boucle dans leur rue et s'effacent au bout de 8 secondes environ. Celles qui s'ajoutent apparaissent en rose et le restent 12 secondes. Pendant ces quelques secondes, la carte montre donc à la fois les voitures d'avant et celles d'après. La couleur n'est utilisée que si le débit change d'au moins 5 voitures par heure et de 10 %.

« Revoir les changements », dans la légende, rejoue ce passage : la situation de départ, puis l'aménagement affiché. Il est rejoué aussi quand on réaffiche les voitures. Sans aménagement, ou avec le rideau, il n'y a rien à rejouer.

## Quand les voitures sont masquées

Les couleurs « Voitures des habitants » et « Origine des voitures » les masquent : ces cartes ne montrent pas la circulation. La liste est `NON`, dans `sources/page/calques.js`. Tout passage de visible à masqué efface la toile (`animSuivre`, dans `animation.js`).

## Limites

- Illustration, pas du temps réel : le modèle décrit une heure moyenne, pas la formation d'un bouchon minute par minute.
- Dans une rue, les points sont répartis partout, alors que la file réelle se forme au feu.
- Les limites du modèle s'appliquent aussi ici, surtout pour la rue André Karman, sans comptage.

## Contrôle

`sources/tests/animation.js` fait rouler les points pendant 2 heures simulées et les compte. Résultat : les passages comptés et le nombre de voitures présentes sont à moins de 2 % du modèle, avec un lien de 0,999 rue par rue. Pour une rue de 100 voitures par heure ou plus, l'écart maximal est d'environ 18 % : c'est l'effet du hasard sur 2 heures.

`animation_couleurs.js` vérifie qu'aucun point ne reste figé dans ces deux couleurs, et `animation_rejouer.js` que le rose et le bleu-vert apparaissent, durent et se rejouent (ordinateur et téléphone).

## Le rideau

À gauche la situation de départ, à droite l'aménagement, avec la même échelle de couleurs. Il fonctionne avec les couleurs « Trafic » et « Bouchons ».

## La présentation

Six étapes, environ une minute hors temps de calcul. Les chiffres sont lus dans les résultats sur 5 tirages. Les étapes 2 et 3 comparent la ville d'aujourd'hui à l'avant-chantier, avec une situation ajoutée pour cela (`chantier`, dans `sources/etat74.py`). Ajouter une étape = une ligne dans `ETAPES`, au début de `sources/presentation.js`.

## Régler

Vitesse, durée de la couleur et seuils : `ANIM`, au début de `sources/page/animation.js`. Seuils pour citer une rue qui se charge : `RUES.S`, dans `sources/rues.js`.
