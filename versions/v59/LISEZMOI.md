# Simulateur d'Aubervilliers, version 59

Nouvelle interface, posée sur les calculs de la v58. Aucune version précédente n'a été modifiée.

Ouvrir `simulateur_v59.html` dans un navigateur. Le fichier est autonome.

## Ce qui change par rapport à la v58

- L'interface est entièrement refaite : une question à compléter, une carte, trois chiffres.
- Le projet avenue de la République est fixe, sans option. Il suit le scénario 2 de l'étude Systra : sens unique de la Mairie vers les Quatre-Chemins, centre piéton, détour par la rue Ferragus. L'avenue et ce détour ne peuvent pas être modifiés à la main.
- L'ancienne ouverture de la rue Ferragus entre les rues Heurtault et du Goulet n'est plus liée au projet.

Le moteur de calcul est celui de la v58, sans modification. Les résultats affichés sont identiques à ceux de la page v58 sur les 6 combinaisons comparées, toutes sans le projet République.

## Limites

- Celles de la v58 restent valables.
- Les sens inversés prévus par l'étude à l'ouest du centre (rues Heurtault, du Goulet et Villebois-Mareuil) ne sont pas inclus.
- Avec la ligne 15, le projet République ou une rue modifiée, le résultat vient d'un seul tirage.
- Les fonds de carte (plan, vue aérienne) des anciennes versions ne sont pas repris.

## Reconstruire la page

`sources/` contient le modèle de page (`ui.html`) et les scripts. Copier `carte_comparative.html` de la v58 sous le nom `page.html` dans un dossier de travail, lancer `dump.js` dessus, puis `build59.sh`. `assemble.py` cherche Leaflet 1.9.4 et la police Overpass dans `npm/node_modules/` ; une copie de ces fichiers est dans `sources/`.
