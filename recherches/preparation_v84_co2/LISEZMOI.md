# Correctif CO2 et accidents, à reprendre dans la v84

La v82 n'est pas modifiée. Correctif préparé sur une copie.

## Le défaut

La première page annonçait un gain dès que le calcul sans aucun report donnait une baisse, même minuscule. Exemple : traversée rouverte, 15 filtres, ligne 15 et projet République : « 1,4 t de CO2 en moins par heure (± 17 kg, 10 kg sans aucun report) ».

Même cas sur 5 tirages, sans aucun report : -10, +38, +50, +89 et -9 kg par heure. Il n'y a donc pas de gain de CO2 sans report.

## La correction

Le gain sans aucun report doit être net lui aussi : au moins 1 %, au moins égal à la marge, pour le CO2 comme pour les accidents. Les plans publiés ne changent pas : aucun n'annonçait de gain.

Un calcul en direct (rue modifiée ou combinaison) n'est fait que sur un seul tirage. Il ne montre pas si le gain tient dans 4 tirages sur 5. La première page ne donne donc plus de chiffre dans ce cas : elle écrit au plus « baisse possible, mais fragile. Calculé une seule fois », et l'estimation est derrière le lien.

## Appliquer

Depuis le dossier de la nouvelle version : `patch -p1 < co2_accidents_complet.patch`, puis `construire.sh`, puis `node tests/climat.js ../simulateur_v84.html` dans `sources/`.

Si `co2_net.patch` (première partie seule) est déjà appliqué : `co2_accidents_suite.patch` à la place.

Fichiers touchés : `sources/page/climat.js`, `sources/tests/climat.js` (contrôle ajouté), `methode_co2_accidents.md`.

## Contrôle

Sur la copie corrigée, sans erreur : `climat.js` (123 contrôles), `effets.js` (256), `telephone.js`, `ouverture.js`, `hasard.js` sur ordinateur et téléphone simulé. Le premier contrôle ajouté échoue bien sur la v82 livrée. Les autres tests n'ont pas été relancés.

## Non corrigé

- **La marge en direct est trop étroite pour un gros effet.** Elle reprend celle des plans publiés (± 17 kg par heure). Sur ce cas, l'écart entre 5 tirages est d'environ 70 kg.

## Pourquoi « fragile » pour les accidents

Même cas, sans aucun report : le nombre d'accidents baisse dans les 5 tirages, de 0,9 à 3,8 par an, mais la baisse n'est nette que dans 3 sur 5.

`mesure_5_tirages.js` : le programme de cette mesure (chemins à adapter).
