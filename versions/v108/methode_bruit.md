# Estimation du bruit du trafic

Ce que la page « Bruit » et la carte « Bruit du trafic » calculent, d'où viennent les valeurs, et ce qu'on peut en attendre.

## En deux phrases

Le bruit est calculé à partir du trafic du modèle, rue par rue, avec la méthode européenne officielle. **Aucun niveau n'est écrit à la main** : si de meilleurs comptages corrigent le trafic, le bruit suit sans autre travail.

## Le calcul

1. **Trafic d'une journée.** Trafic affiché, divisé par le niveau de l'heure choisie, puis par 7 %, la part de l'heure de pointe déjà utilisée pour les comptages.
2. **Jour, soir, nuit.** 59 % de 6 h à 18 h, 20,5 % de 18 h à 22 h, 20,5 % de 22 h à 6 h (comptages permanents de la Ville de Paris, 55 séries à moins de 3 km).
3. **Types de véhicules.** 76,8 % de voitures et camionnettes, 19,7 % de deux-roues motorisés, 3,5 % de camions et autocars (Ville de Paris, boulevard Ney vers la porte d'Aubervilliers, 15 au 17 novembre 2022, bus retirés). Les bus en ligne viennent des horaires, rue par rue.
4. **Bruit émis.** Méthode CNOSSOS-EU, coefficients de l'arrêté du 23 décembre 2021, par bande de fréquence, selon la vitesse. Vitesse = celle du moteur, zones à 20 km/h et projet République compris.
5. **Bruit reçu.** À 4 m de haut et 2 m devant les façades, tous les 10 m, des deux côtés. On additionne toutes les rues visibles à moins de 150 m, avec une réflexion sur la façade d'en face. Les bâtiments (IGN, BD TOPO) coupent le bruit.
6. **Lden.** Moyenne sur 24 heures, soir majoré de 5 dB, nuit de 10 dB.

Sous 45 dB, le calcul s'arrête : d'autres bruits couvrent celui du trafic.

## Les niveaux

| Niveau | Décibels (Lden) | Origine du seuil |
|---|---|---|
| Peu de bruit | moins de 53 | Conseil de l'OMS, 2018 |
| Modéré | 53 à 60 | |
| Fort | 60 à 68 | 60 : choix du projet |
| Très fort | 68 ou plus | Valeur limite française, arrêté du 4 avril 2006, article 7 |

## La marge

Hors des grands axes, le modèle compte moins de voitures que les six points disponibles : environ 2,5 fois moins au total. Le bruit est donc calculé deux fois, avec le trafic du modèle et avec ce trafic multiplié par 2,5 hors des grands axes. Si le niveau change, le trait est fin et pâle sur la carte, et la fiche de la rue donne les deux valeurs. **Ce facteur est recalculé à chaque construction** à partir des points de comptage : la marge se réduit toute seule.

## Comparaison à la carte officielle

Carte du bruit routier de Bruitparif, 2022 (trafic de 2019, toutes les rues, tranches de 5 dB). Elle ne règle rien. Notre calcul prend ici le trafic d'avant le chantier, moyenne de 5 tirages. 533 tronçons.

| | Trafic du modèle | Trafic × 2,5 hors grands axes |
|---|---|---|
| Toutes les rues, écart médian | −2,5 dB, 73 % à 5 dB près | −0,3 dB, 79 % |
| Grands axes | −2,0 dB, 92 % | −1,8 dB, 93 % |
| Autres rues | −2,7 dB, 68 % | +0,3 dB, 75 % |

Pour comparer, on ajoute 2,55 dB à notre niveau : la carte compte le retour du bruit sur la façade du bâtiment lui-même, pas le niveau utilisé pour les valeurs limites. **C'est une supposition**, tirée de la façon dont ces cartes sont faites d'habitude.

Habitants au-dessus de 53 dB : 83 % selon Bruitparif, 71 à 89 % des adresses ici. Au-dessus de 68 dB : 9 % selon Bruitparif, 4 % des adresses ici. Notre calcul donne donc plutôt moins de bruit près des grands axes.

## Limites

- Trains, avions, chantiers, klaxons, sirènes et autoroutes lointaines : non comptés.
- Vitesse autorisée partout, même dans les bouchons. Démarrages aux feux, pentes, météo, état de la chaussée : non comptés.
- Même mélange de véhicules dans toutes les rues, d'après un boulevard parisien.
- Les bus gardent leurs rues et leurs horaires du 12 janvier 2027, détours du chantier compris.
- La part de nuit (20,5 %) est plus forte que celle que laisse voir la carte officielle.
- Un seul tirage. Une rue dont le trafic change selon le tirage est pâle sur la carte « Évolution » et n'est pas citée.
- **Un écart de 3 dB est le plus petit que l'oreille perçoit** (Bruitparif). Beaucoup d'effets sont plus petits.

## Modifier

- Valeurs, seuils, couleurs, sources : `calcul/bruit_parametres.json`, puis `sources/construire.sh`.
- Réseau, bâtiments, adresses ou bus : `python3 sources/bruit/geometrie.py sources/donnees_page.json calcul/bruit_parametres.json sources/bruit/rues.json`, puis `construire.sh`.
- Un tronçon ajouté au réseau et absent de `rues.json` reçoit le bruit de son seul trafic, à 10 m de l'axe, en attendant.
- Calcul : `sources/bruit.js`. Affichage : `sources/page/bruit.js`. Comparaison : `sources/bruit/controle.js`. Contrôle : `sources/tests/bruit.js`.

## Sources

Toutes les adresses sont dans `calcul/bruit_parametres.json` et dans la page « Bruit ». Données de Bruitparif et de l'IGN : Licence Ouverte 2.0. Comptages de Paris : ODbL.
