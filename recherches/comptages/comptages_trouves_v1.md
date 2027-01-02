# Autres comptages routiers, version 1 (1er janvier 2027)

Recherche seule : rien n'est changé dans le simulateur.

## 1. Carte du Département (la meilleure piste, pas encore lue)
Carte des trafics moyens journaliers, toutes les routes départementales, moyenne de 3 semaines de mesures par an.
- Page : https://seinesaintdenis.fr/ecologie-et-amenagement/carte-des-trafics-moyens-journaliers/
- Fichier : https://seinesaintdenis.fr/vp/wp-content/uploads/2024/11/tmja2024.pdf (6,9 Mo, modifié le 23/11/2026)
- État : en attente de l'accord de Léo pour le télécharger. L'année exacte des mesures de chaque route reste à lire sur la carte.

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
Aucun comptage publié, depuis la fermeture de la République, sur une rue à l'intérieur d'Aubervilliers.
