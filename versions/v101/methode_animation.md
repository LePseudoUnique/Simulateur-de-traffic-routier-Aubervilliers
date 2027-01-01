# Les voitures animées, le rideau et la présentation (v74)

## Ce que montrent les points

**Un point est une voiture du modèle.** Pour chaque sens de chaque rue, le modèle donne deux chiffres : le débit et le temps de passage. Le nombre de voitures présentes au même moment est leur produit :

> voitures présentes = voitures par heure × temps de passage en heures

C'est la loi de Little, valable pour toute file d'attente en régime stable. Une rue bouchée a donc plus de points, et ils avancent plus lentement. Aucun effet n'est ajouté à la main.

- **Vitesse** : le mouvement est accéléré 10 fois. Le nombre de points, lui, n'est pas multiplié.
- **Aux carrefours** : chaque point choisit une rue au hasard, avec des proportions calculées pour redonner les débits du modèle. Pas de demi-tour, sauf s'il n'y a pas d'autre choix, ni de virage interdit. Un point n'est donc pas un trajet réel d'un bout à l'autre.
- **Zone** : les rues de la ville, hors A86. Les rues voisines sont colorées, mais sans points.
- **Tirage** : les points viennent du calcul affiché sur la carte, donc d'un seul tirage.

## Les voitures en plus et en moins (v86)

Dès que des changements sont affichés, les points montrent **en permanence** l'écart avec la situation de départ, pour chaque sens de chaque rue :

- **Rose, en plus** : si une rue passe de 100 à 150 voitures par heure, un tiers de ses points est rose. Une même voiture peut donc changer de couleur d'une rue à l'autre : la couleur parle de la rue, pas du trajet.
- **Bleu-vert, en moins** : les voitures présentes au départ et qui ne passent plus dans la rue. Elles y tournent en boucle, à leur vitesse de départ. Elles s'ajoutent aux autres points : le nombre de voitures écrit dans la légende ne les compte pas.
- **Seuil** : la couleur n'est utilisée que si le débit change d'au moins 5 voitures par heure et de 10 %.

La référence est la même que pour la couleur « Évolution du trafic ». Avec le rideau et la journée en accéléré, les points gardent une seule couleur. De la v74 à la v85, la couleur marquait seulement le passage d'un résultat au suivant, pendant quelques secondes : une recherche qui gardait la même liste ne montrait rien.

## Quand les voitures sont masquées

Les couleurs « Voitures des habitants » et « Origine des voitures » les masquent : ces cartes ne montrent pas la circulation. La liste est `NON`, dans `sources/page/calques.js`. Tout passage de visible à masqué efface la toile (`animSuivre`, dans `animation.js`).

## Limites

- Illustration, pas du temps réel : le modèle décrit une heure moyenne, pas la formation d'un bouchon minute par minute.
- Dans une rue, les points sont répartis partout, alors que la file réelle se forme au feu.
- Les limites du modèle s'appliquent aussi ici, surtout pour la rue André Karman, sans comptage.

## Contrôle

`sources/tests/animation.js` fait rouler les points pendant 2 heures simulées et les compte. Résultat : les passages comptés et le nombre de voitures présentes sont à moins de 2 % du modèle, avec un lien de 0,999 rue par rue. Pour une rue de 100 voitures par heure ou plus, l'écart maximal est d'environ 18 % : c'est l'effet du hasard sur 2 heures.

`animation_couleurs.js` vérifie qu'aucun point ne reste figé dans ces deux couleurs, et `animation_ecarts.js` que le nombre de points roses et bleu-vert correspond aux écarts du modèle, sans disparaître (ordinateur et téléphone).

## Le rideau

À gauche la situation de départ, à droite l'aménagement, avec la même échelle de couleurs. Il fonctionne avec les couleurs « Trafic » et « Bouchons ».

## La présentation

Six étapes, environ une minute hors temps de calcul. Les chiffres sont lus dans les résultats sur 5 tirages. Les étapes 2 et 3 comparent la ville d'aujourd'hui à l'avant-chantier, avec une situation ajoutée pour cela (`chantier`, dans `sources/etat74.py`). Ajouter une étape = une ligne dans `ETAPES`, au début de `sources/presentation.js`.

## Régler

Vitesse et seuils : `ANIM`, au début de `sources/page/animation.js`. Seuils pour citer une rue qui se charge : `RUES.S`, dans `sources/rues.js`.
