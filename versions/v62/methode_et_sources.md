# Contexte régional : méthode, sources, limites (v62)

## 1. D'où viennent les trajets

| Élément | Source | Nature |
|---|---|---|
| Domicile-travail en voiture, commune à commune | [INSEE, navettes RP2023](https://www.insee.fr/fr/statistiques/9004795) | Observé |
| Volume total en voiture, par couronne (Paris, petite, grande) | [EGT 2018-2020, résultats détaillés, p. 17](https://www.omnil.fr/medias/omnil/21d02748-73a2-4f4a-b30d-52a5f9c2658e_2023_resultats_detailles_egt_h2020.pdf) : 13,9 millions de déplacements par jour | Observé |
| Répartition des autres motifs entre communes | Population, taux de voiture, emplois et distance. Calé sur « la moitié à moins de 3 km, 19 % à plus de 10 km » (EGT 2010) | Modèle |
| 1,28 personne par voiture | EGT 2010 | Observé, ancien |
| Livraisons, taxis et VTC : +18 % | Aucune source régionale trouvée | Hypothèse |
| Passagers et emplois de Roissy | Paris Aéroport et INSEE, repris de la v57 | Observé et modèle |

Trajets liés à Aubervilliers : environ 83 000 par jour avec d'autres communes et 15 400 internes, soit 48,4 unités du modèle contre 34,8 avant.

## 2. Face aux comptages

- Sans aucun ajustement, le modèle retrouve environ 74 % du trafic compté sur la RN 2, la RD 27 et l'avenue de la République, et 61 % des volumes de l'étude Systra.
- Après ajustement : RN 2 de -4 à +2 %, RD 27 de 0 à +10 %, avenue de la République d'environ -40 %, étude Systra -30 % au total.
- Contrôle « axe caché » : l'erreur médiane est de 23 % quand un axe est prédit sans ses propres comptages (27 % en v57.1).

## 3. Renvoi vers l'A1

On ajoute un temps perdu à la traversée de la ville et on regarde combien de trajets de passage en sortent, en pointe :

| Temps perdu | À l'entrée de la ville | Réparti le long des rues |
|---|---|---|
| +1 min | -16 % | -29 % |
| +2 min | -32 % | -42 % |
| +3 min | -41 % | -54 % |
| +5 min | -53 % | -63 % |

Essai fait sur l'état actuel, avant l'ajout des filtres (même réseau et mêmes trajets). Passer la part de conducteurs guidés par GPS de 20 à 70 % change ces chiffres d'un point au plus. Environ 7 trajets de passage sur 10 font moins de 8 km : l'A1 ne leur sert à rien.

## 4. RER B

Temps porte à porte calculés avec les [horaires d'Île-de-France Mobilités](https://eu.ftp.opendatasoft.com/stif/GTFS/IDFM-gtfs.zip) (mardi 12 janvier 2027, départs de 7 h 30 à 8 h 15), avec et sans RER B. Ils sont dans les données de la page, mais aucun automobiliste ne passe encore au RER B dans le calcul.

## 5. Limites

- Aucune mesure publique du trafic GPS ni comptage commune par commune : les parts sont des estimations. Sous 2 %, l'ordre des communes n'est pas sûr.
- La part élevée de Pantin vient des trajets courts entre voisins, donc surtout du modèle. Elle dépend de la façon dont les trajets sont répartis à l'intérieur de Pantin.
- Les autres automobilistes de l'A1 ne changent pas d'itinéraire.
- Hors d'Aubervilliers, un feu de 8 secondes tous les 300 m est supposé sur les avenues ajoutées.
- Quatre contrôles du script restent en alerte : volume local au-dessus de l'ancienne fourchette (elle ne comptait pas tous les motifs), avenue de la République trop basse, portes de la ville sans comptage, tenue des filtres sur 0 des 9 jeux d'hypothèses. Le cinquième signale une rue de calage très mal reproduite.
