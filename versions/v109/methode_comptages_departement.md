# Vérification avec la carte du Département (version 109)

## Source
Département de la Seine-Saint-Denis, « Comptage de véhicules sur routes départementales, carte 2024 », trafic moyen journalier annuel (tous véhicules / poids lourds, année de mesure), hors vacances scolaires.
- https://seinesaintdenis.fr/ecologie-et-amenagement/carte-des-trafics-moyens-journaliers/
- https://seinesaintdenis.fr/vp/wp-content/uploads/2024/11/tmja2024.pdf

Lue à l'écran le 1er janvier 2027. Le fichier n'est pas recopié dans le projet.

## Méthode
- Les chiffres ne servent **pas** au réglage : ni les points de comptage ni le calcul du trafic ne changent.
- Le nom de chaque rue est déduit de la place de l'étiquette sur la carte et des numéros de route d'OpenStreetMap.
- Carte : total du jour x 7 %, deux sens réunis. Modèle : somme des deux sens, heure de pointe, traversée de la République rouverte, moyenne de 5 tirages.
- Note : GEH, mêmes seuils que les comptages.

## Résultat : 7 portions bien reproduites sur 18
| Portion | Véh/jour | Année | Carte/h | Modèle/h | GEH |
|---|---|---|---|---|---|
| Avenue de la République, du centre à la rue Henri-Barbusse | 11235 | 2022 | 786 | 820 | 1.2 |
| Avenue de la République, de la rue Henri-Barbusse à l’avenue Jean-Jaurès | 13475 | 2022 | 943 | 641 | 10.7 |
| Avenue Jean-Jaurès, de la République à la rue Danielle-Casanova | 28450 | 2021 | 1992 | 1302 | 17.0 |
| Avenue Jean-Jaurès, au nord de la rue Danielle-Casanova | 19485 | 2022 | 1364 | 1883 | 12.9 |
| Avenue Victor-Hugo, au sud du centre | 13085 | 2022 | 916 | 804 | 3.8 |
| Avenue du Président-Roosevelt | 13950 | 2022 | 977 | 867 | 3.6 |
| Rue de Saint-Denis | 17255 | 2022 | 1208 | 1110 | 2.9 |
| Rue du Landy, entre le canal et le boulevard Félix-Faure | 13305 | 2022 | 931 | 469 | 17.5 |
| Quai Adrien-Agnès | 12055 | 2022 | 844 | 507 | 13.0 |
| Rue Charles-Tillon et rue Raspail, au sud de l’A86 | 14889 | 2022 | 1042 | 522 | 18.6 |
| Rue Henri-Barbusse | 5270 | 2022 | 369 | 141 | 14.3 |
| Rue Danielle-Casanova, partie est | 7720 | 2022 | 540 | 648 | 4.4 |
| Rue Danielle-Casanova, partie ouest | 7555 | 2022 | 529 | 577 | 2.0 |
| Rue de Crèvecœur, à l’est du boulevard Anatole-France | 7520 | 2022 | 526 | 776 | 9.8 |
| Rue de Crèvecœur, entre la rue de Saint-Denis et le boulevard Anatole-France | 1800 | 2022 | 126 | 249 | 9.0 |
| Boulevard Félix-Faure, partie nord | 6565 | 2022 | 460 | 41 | 26.5 |
| Quai Lucien-Lefranc | 11255 | 2022 | 788 | 501 | 11.3 |
| Avenue de la Division-Leclerc | 7775 | 2023 | 544 | 598 | 2.3 |

## Limites
- La carte est une moyenne de tous les jours de l'année, le modèle une heure de pointe de jour ouvré.
- Le trafic du modèle varie le long d'une portion ; un seul point est lu.
- Toutes les mesures datent d'avant le chantier de la République.
- Deux écarts entre sources restent ouverts : avenue Jean-Jaurès (28 450 en 2021 sur la carte, 19 237 au comptage DRIEAT de 2024 au même endroit) et rue de Crèvecœur près de la rue de Saint-Denis (1 800 sur la carte, environ 840 voitures par heure dans l'étude Systra).

## Modifier
`calcul/verification_departement.csv` : une ligne par portion et par sens (`actif` à 0 pour l'écarter). Puis `sources/construire.sh`.
