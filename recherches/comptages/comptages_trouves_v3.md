# Autres comptages routiers, version 3 (1er janvier 2027)

Recherche seule : rien n'est changé dans le simulateur.

## 1. Carte du Département, lue le 1er janvier 2027
« Comptage de véhicules sur routes départementales, carte 2024 » (éditée en mars 2024) : trafic moyen journalier annuel, tous véhicules / poids lourds, année de mesure entre parenthèses, mesures hors vacances scolaires.
- Page : https://seinesaintdenis.fr/ecologie-et-amenagement/carte-des-trafics-moyens-journaliers/
- Carte : https://seinesaintdenis.fr/vp/wp-content/uploads/2024/11/tmja2024.pdf
- Lue à l'écran dans le navigateur, sans enregistrer le fichier. Le nom de chaque rue est déduit de la position de l'étiquette et des numéros de route du réseau OpenStreetMap de l'outil : à vérifier avant de s'en servir dans le calcul.

« Par heure » = total du jour x 0,07, la règle de l'outil, deux sens réunis. « Outil » = somme des deux sens du modèle v103 au point le plus proche (fiabilite_par_comptage.csv).

| Rue (route) | Véh/jour / camions | Année | Par heure | Outil | Remarque |
|---|---|---|---|---|---|
| Av. de la République, centre à Henri-Barbusse (RD20) | 11 235 / 810 | 2022 | 786 | 820 | confirme le comptage déjà utilisé (11 900) |
| Av. de la République, Henri-Barbusse à Jean-Jaurès (RD20) | 13 475 / 725 | 2022 | 943 | 640 à 740 | |
| Av. Jean-Jaurès, entre République et Casanova (RD932) | 28 450 / 3 350 | 2021 | 1 992 | 1 302 | contredit le comptage DRIEAT 2024 au même endroit (19 237) : à éclaircir |
| Av. Jean-Jaurès, au nord de Casanova | 19 485 / 1 010 | 2022 | 1 364 | 1 490 | |
| Av. Victor-Hugo, sud du centre (RD901) | 13 085 / 835 | 2022 | 916 | 800 à 830 | |
| Av. du Président-Roosevelt | 13 950 / 900 | 2022 | 977 | 867 | |
| Rue de Saint-Denis (RD27) | 17 255 / 755 | 2022 | 1 208 | 1 111 | |
| Rue du Landy / pont, entre canal et Félix-Faure (RD20) | 13 305 / 880 | 2022 | 931 | 470 à 550 | l'outil donne environ la moitié |
| Quai Adrien-Agnès | 12 055 / 755 | 2022 | 844 | 523 | outil trop bas |
| RD114 au nord de Casanova (Charles-Tillon / Raspail) | 14 889 | 2022 | 1 042 | 240 à 520 | outil trop bas |
| Av. de la Division-Leclerc (RD27) | 7 775 / 350 | 2023 | 544 | déjà utilisé | confirme DRIEAT (7 738) |
| Rue Henri-Barbusse (RD114) | 5 270 / 195 | 2022 | 369 | pas de point | nouveau |
| Rue Danielle-Casanova, est (RD27) | 7 720 / 570 | 2022 | 540 | à comparer | |
| Rue Danielle-Casanova, ouest | 7 555 / 630 | 2022 | 529 | à comparer | |
| Rue de Crèvecœur (RD27) | 7 520 / 295 | 2022 | 526 | à comparer | |
| Boulevard Félix-Faure, partie nord (RD20) | 6 565 / 340 | 2022 | 460 | à comparer | |
| Quai Lucien-Lefranc | 11 255 / 905 | 2022 | 788 | à comparer | |
| Rue de Crèvecœur, entre rue de Saint-Denis et bd Anatole-France (notée « rue Heurtault » en version 2, par erreur) | 1 800 / 75 | 2022 | 126 | 249 | l'étude Systra lit environ 840 : à éclaircir |

Aussi sur la carte : Jean-Jaurès près de la porte de la Villette 28 000 (sans année, donc estimé par le Département) ; Victor-Hugo près de Paris « 233 (2012) », valeur anormale à ne pas utiliser. Aucun chiffre visible pour le boulevard Anatole-France.

Limites : moyennes sur tous les jours de l'année, et non les seuls jours ouvrés ; mesures d'avant le chantier actuel ; pas de détail par sens ni par heure.

La comparaison complète, calculée sur le modèle, est dans `preparation_comptages/verification_departement.csv` et son script. Elle remplace la colonne « Outil » ci-dessus, qui était approchée.

## 2. Compteurs permanents de la Ville de Paris, aux portes d'Aubervilliers
Source : https://opendata.paris.fr/explore/dataset/comptages-routiers-permanents/ (licence ODbL).
Déjà utilisés dans l'outil pour le profil heure par heure, pas comme points de comptage.
Calcul : total d'un jour = moyenne des heures renseignées x 24, jours avec 22 heures au moins, lundi à vendredi, médiane du mois (jours fériés et vacances non retirés).

| Compteur (arc) | Sens | déc. 2025 | oct. 2026 | nov. 2026 | déc. 2026 |
|---|---|---|---|---|---|
| Av. de la Porte d'Aubervilliers (1727) | vers Paris | 8 288 | 8 552 | 8 869 | 8 615 |
| Av. de la Porte de la Villette (1754) | vers Aubervilliers | 19 310 | 18 670 | 19 915 | 22 091 |
| Av. de la Porte de la Villette (1753) | vers Paris | 14 842 | 13 999 | 13 151 | 13 656 |
| Rue d'Aubervilliers, Paris (1738) | Ney-Macdonald vers Crimée | 13 621 | 13 138 | 13 028 | 12 855 |

Limites : ce sont des compteurs côté Paris, en limite de ville. Le sens est lu dans le nom des carrefours du jeu de données, à vérifier sur la carte. La hausse de décembre 2026 à la Villette n'est pas expliquée. La rue d'Aubervilliers est plus au sud, dans Paris.

## 3. Chiffres anciens ou voisins (contrôle seulement)
| Lieu | Valeur | Année | Source |
|---|---|---|---|
| Rue du Landy (RD20), Saint-Denis, n° 16 | 6 956 véh/jour, deux sens | 2018 | Bruitparif, campagne Pleyel (données du Département), https://www.bruitparif.fr/rapports-d-etude/ |
| Bd Anatole France, Saint-Denis | 15 000 véh/jour (valeur ronde) | 2018 | même rapport |
| Bd de la Libération, Saint-Denis | 12 747 véh/jour | 2018 | même rapport |
| Bd Ornano, Saint-Denis | 16 740 véh/jour | 2018 | même rapport |
| Avenue de la République, près de la rue Guyard-Delalain | environ 830 UVP/heure de pointe (un bus ou camion compte pour 2) | comptages de mars 2020 | MRAe, avis du 22/10/2020, https://www.drieat.ile-de-france.developpement-durable.gouv.fr/IMG/pdf/201022_mrae_avis_delibere_projet_construction_ensemble_immobilier_mixte_aubervilliers_93_.pdf |
| Jaurès 46 000, Victor Hugo 19 000, République 18 000, Lefranc 14 000, Casanova 11 000, Barbusse 9 000 par jour | trop ancien | avant 2004, non daté | PLU d’Aubervilliers, diagnostic de juin 2004, https://archives.aubervilliers.fr/IMG/pdf/PLU_Diagnostic1.pdf |

## 4. Regardé sans résultat utile
- DRIEAT 2022-2024 : déjà utilisé (Jaurès, Division Leclerc). Aucun autre poste dans Aubervilliers hors A86.
- ZAC du Fort d'Aubervilliers (étude d'impact, mémoire en réponse) : seulement le trafic ajouté par le projet dans le texte lu.
- ZAC Port Chemin Vert (avis MRAe 2021) : cite une étude de 2017 (carrefour Roosevelt / Heurtault) sans les comptages. L'étude complète n'a pas pu être ouverte.
- Campus Condorcet : comptages sur le bd Ney, à Paris.
- Dossier T8 (Île-de-France Mobilités) : site protégé, non lu.

## Non trouvé
Aucun comptage publié depuis le début du chantier de la République sur une rue à l'intérieur d'Aubervilliers.
