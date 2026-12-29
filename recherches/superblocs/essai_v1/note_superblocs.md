# Superblocs et report sur les avenues : première note (essai 1, 26 décembre 2026)

Aucune version du simulateur n'est modifiée. Les effets chiffrés viennent du modèle de la v72, dont on sait qu'il se trompe sur le niveau du transit. Ils sont **provisoires** et seront refaits avec la v73.

## Règle de choix (demande de Léo)

1. Baisse du transit dans les rues de quartier, puis du trafic.
2. À résultat équivalent seulement, le plan qui forme un superbloc est préféré.

## Ce qu'est un superbloc

- À Barcelone, une maille d'environ 400 m sur 400 m : le transit reste sur les rues du pourtour, l'intérieur ne se traverse pas en voiture ([revue de littérature, p. 7](https://giam.zrc-sazu.si/sites/default/files/D2.1%20Literature%20review%20on%20superblocks%E2%80%99%20effects%20on%20urban%20realm_0.pdf)).
- Les anciens « superblocs » du simulateur (v32 à v72) n'étaient qu'un découpage de la carte en mailles. Les anciens plans n'ont pas été conçus pour rendre ces mailles impossibles à traverser.

## Comment le faire sans fermer de rue

- Avec des sens uniques seuls, on allonge la traversée, mais une rue qui relie deux avenues reste franchissable. Sinon, une partie de la rue n'aurait plus d'entrée ou plus de sortie.
- La solution est la **boucle** : à certains carrefours, on est obligé de tourner et on ressort par l'avenue d'où l'on vient. Le Luxembourg décrit cette « division de carrefour en diagonale » : chaque rue reste accessible par ses deux bouts ([fiche A 12](https://transports.public.lu/dam-assets/planifier/outils/apaisement/fr/a12.pdf)). Les parkings souterrains restent donc desservis.
- Aubervilliers compte 30 carrefours de quartier à quatre branches où c'est possible, hors bus et grands axes. À vérifier sur place : largeur, camions, secours, bennes.

## Premier essai (provisoire, modèle v72)

Heure de pointe. Moyenne de 5 tirages ± écart type. Les tirages de mesure n'ont pas servi au choix. Chaque plan est comparé à la même situation sans plan.

| Plan | République fermée : transit | durée | République rouverte : transit | durée |
|---|---|---|---|---|
| 17 rues à sens unique (v71) | -27,8 % ± 9,9 | +2,1 % | -26,6 % ± 5,5 | +1,8 % |
| 7 carrefours en boucle, seuls | -9,3 % ± 5,7 | +1,5 % | -5,4 % ± 3,1 | +2,0 % |
| 17 rues + 3 carrefours en boucle | -29,4 % ± 6,8 | +2,3 % | -26,0 % ± 5,7 | +2,7 % |

- Les boucles seules font nettement moins bien que les sens uniques.
- Ajoutées aux sens uniques, elles n'apportent pas de gain mesurable : l'écart est plus petit que la variation entre tirages.
- La durée des trajets atteint ou dépasse partout l’objectif de +1,5 %.
- « République fermée » : avenue de la République et rue Ferragus fermées près de la mairie. « Rouverte » garde les autres changements de 2025 (rues Bernard et Mazoyer, Villebois-Mareuil).

## La place restante aux grands carrefours

Part de capacité encore libre à l'heure de pointe, **avant les travaux**. Selon le débit d'une file au vert : 1 200, **1 400** ou 1 600 véhicules par heure.

| Carrefour | Matin | Soir | Bus de jour |
|---|---|---|---|
| Pont du Landy et quais (entrée ouest non comptée) | au plus -13 / **3** / 15 % | non calculable | 173 |
| Victor Hugo / Félix Faure | 15 / **27** / 36 % | -2 / **13** / 24 % | 35, 139 |
| Crèvecœur / Pasteur | 2 / **16** / 26 % | 1 / **15** / 26 % | 150, 173 |
| Quatre-Chemins (deux entrées non comptées) | au plus 18 / **30** / 39 % | au plus 18 / **30** / 39 % | 150, 152, 170, 249 |
| Mairie, avant travaux | 24 / **35** / 43 % | 44 / **52** / 58 % | 150, 170, 173 |
| Casanova / Tillon | 44 / **52** / 58 % | 32 / **42** / 49 % | 173, 249, 250 |

**Lecture.** Le pont du Landy, Victor Hugo / Félix Faure le soir et Crèvecœur / Pasteur ont peu de marge. Un plan qui y renvoie du trafic retarderait aussi les bus qui y passent.

**Calcul.** 1 - (débits des deux entrées les plus chargées, une par phase) / (débit d'une file × part de vert utile).

- Débits : étude Systra pour la Ville (2022-2024), modèle calé sur 50 comptages, lu sur carte à 20 % près.
- Débit d'une file : [Cerema 2016, p. 4](https://cerema.fr/fr/system/files/documents/2017/10/cerema_pcitcv_oct2016_note_synthese_debit_saturation_cle76df75.pdf), 1 200 à 1 600 en ville, moins encore en milieu très perturbé.
- **Hypothèses** : cycle de 80 s, 10 s perdues, deux phases, une seule file par entrée. Une deuxième file augmenterait la marge ; les tourne-à-gauche et les piétons la réduisent.
- Lignes de bus : OpenStreetMap et Île-de-France Mobilités, fichier `bus_lignes_61.json` de la v72.

## Ce que d'autres villes ont mesuré

| Ville | À l'intérieur | Sur les axes autour |
|---|---|---|
| Barcelone, rue Comte Borrell | [-82 % de 2017 à 2019](https://www.elnacional.cat/ca/eleccions/municipals-2023/com-afectat-superilles-transit-barcelona_1028181_102.html) | légère hausse dans deux rues parallèles les deux premières années, sans chiffre publié dans l'article |
| Londres, 46 quartiers, filtres surtout | [-33 % en médiane](https://westminsterresearch.westminster.ac.uk/download/74b26baccb2dbc0d26f1ca1773b3cdcd08402ef0e79fae1908f79d77c2cb7653/6168872/1-s2.0-S2213624X23001785-main.pdf) | +1 % en médiane ; en hausse sur 92 axes sur 175 |
| Gand, plan de circulation | [-20 % le matin](https://giam.zrc-sazu.si/sites/default/files/D2.1%20Literature%20review%20on%20superblocks%E2%80%99%20effects%20on%20urban%20realm_0.pdf) | +9 à +18 % sur la rocade, aux heures de pointe |

Le report n'est donc pas automatique, mais Gand montre qu'il peut être fort. Il faut le mesurer carrefour par carrefour à Aubervilliers.

## Limites

- Aucun comptage dans les petites rues, ni depuis la fermeture de l'avenue de la République.
- La recherche des boucles est rapide : chaque carrefour est essayé seul, puis ajouté s'il améliore le résultat. Une meilleure combinaison peut exister.
- L'accès est contrôlé sur le réseau du modèle, pas entrée par entrée.

## Suite

Refaire la recherche avec la v73, sur la ville d'aujourd'hui, puis contrôler les plans si l'avenue rouvre ou reste fermée. Un plan sera écarté s'il surcharge un carrefour ci-dessus.

`reserve_carrefours.csv` : le tableau des carrefours. `sources/` : les programmes, qui attendent une copie de la v72 dans `v72/`.
