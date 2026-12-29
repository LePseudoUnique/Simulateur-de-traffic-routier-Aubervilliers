# Impact sur les commerces : méthode et sources (v60)

Statut : **simple estimation**. Rien ici n'est mesuré à Aubervilliers. Aucun montant en euros n'est affiché.

## 1. Quels commerces
- [Sirene](https://www.data.gouv.fr/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret) (Insee, 1er décembre 2026) et sa [géolocalisation](https://www.data.gouv.fr/datasets/geolocalisation-des-etablissements-du-repertoire-sirene-pour-les-etudes-statistiques) (décembre 2026).
- Gardés : établissements ouverts, employeurs, dans une activité de boutique (détail, restauration, boulangerie, coiffure, pressing, réparation, automobile). Une seule enseigne par adresse et par famille.
- Écartés : gros, marchés, vente à distance, traiteurs, établissements masqués. Banques, agences et cabinets médicaux ne sont pas comptés.
- Les boutiques sans salarié manquent. Des fermetures non déclarées peuvent rester.
- Contrôle : dans le centre-ville (périmètre tracé par nous, donc approché), on trouve 34 commerces alimentaires et 44 restaurants. La Ville compte 200 locaux, dont 15 % alimentaires (30) et 18 % en restauration (36) ([délibération du 9 octobre 2025](https://www.aubervilliers.fr/IMG/pdf/delib_146_-_candidature_de_la_ville_d_aubervilliers_a_la_3eme_edition_du_dispositif_metropolitain_centres-villes_vivants.pdf)).
- Données personnelles : ni nom, ni SIRET, ni adresse dans les fichiers produits. Seulement position, famille, poids estimé (moyenne du secteur × tranche d'effectif) et tronçon.

## 2. Effet sur une rue : -10 % / 0 % / +8 %
Pour une rue entièrement vidée de son trafic. Écarts avec des rues comparables :

| Cas | Écart | Solidité |
|---|---|---|
| Vancouver, Hornby (piste cyclable) | -10 % | Déclaratif, 32 % de réponses ([Stantec 2011](https://council.vancouver.ca/20110728/documents/penv3-BusinessImpactStudyReportDowntownSeparatedBicycleLanes-StantecReport.pdf)) |
| Vancouver, Dunsmuir | -4 % | Idem |
| Madrid, Barcelone, Valence (piétonnisation) | pas d'effet global | Paiements par carte, avec groupe témoin ([Yoshimura et al.](https://senseable.mit.edu/papers/pdf/20211028_Yoshimura-etal_StreetPedestrianization_Cities.pdf)) |
| Toronto, Bloor (piste cyclable) | pas d'écart significatif de dépense | Enquête avec rue témoin ([Arancibia et al. 2019](https://www.zukunft-nachhaltige-mobilitaet.de/wp-content/uploads/2020/10/Arancibia-et-al.-2019_Measuring-the-Local-Economic-Impacts-of-Replacing-On-Street-Parking-With-Bike-Lanes.pdf)) |
| New York, Columbus Avenue | +8 % (1,20 / 1,11) | Taxe sur les ventes, 2 ans (NYC DOT 2013, cité par Arancibia) |
| New York, Vanderbilt Avenue | +23 % (2,02 / 1,64) | Idem ; quartier en [embourgeoisement](https://nyc.streetsblog.org/2013/12/20/dot-bennett-midland-study-economic-impact-retail-sales-bike-lanes-plazas-sbs) |
| New York, St. Nicholas / Amsterdam | +38 % (1,48 / 1,07) | Idem ; place créée |

- La médiane de ces sept cas est 0 : c'est la valeur centrale. La borne basse est le pire cas.
- La borne haute est +8 % et non +38 % : choix prudent. Elle peut être trop basse pour une vraie rue piétonne, car Columbus est une piste cyclable.
- La revue de [Volker et Handy](https://nabsa.net/wp-content/uploads/2021/06/Economic-Impacts-of-Bicycling_01441647.2021.pdf) conclut à des effets positifs ou nuls dans la plupart des cas, mais à un risque de baisse pour les commerces liés à la voiture.
- Automobile et gros équipement : -10 % / -4 % / 0 %. Le sens vient de cette revue, les valeurs sont **une convention**.

## 3. Calcul (conventions, sans source)
- Effet proportionnel à la baisse du trafic : une baisse de 50 % donne la moitié de la fourchette.
- Aucun effet si la rue a moins de 50 véh/h ou si le trafic change de moins de 20 %.
- Rue plus chargée : les commerces sont comptés, l'effet n'est pas chiffré. Le total de la ville ignore donc ces pertes possibles.
- Total ville = somme (poids × variation) / somme des poids, puis multiplié par (1 - part des ventes prises à d'autres rues de la ville). Réglage à 50 % par défaut, faute de mesure.
- Poids : chiffre d'affaires moyen par personne du secteur × effectif, d'après l'Insee ([commerce 2024](https://www.insee.fr/fr/statistiques/2015773), [services 2024](https://recherche-naf.insee.fr/fr/statistiques/2129675)). Moyennes nationales.

## 4. Rue du Moutier
- La partie est a été rendue piétonne par des travaux commencés fin novembre 2024 ([Les Nouvelles d'Auber n° 84](https://www.aubervilliers.fr/IMG/pdf/lna_84-bat-web_compressed.pdf)).
- Boutiques ouvertes dans Sirene, hors automobile, employeuses ou avec enseigne, sans dédoublonnage, entre novembre 2024 et novembre 2026 : 55 à 58 dans toute la rue (+5 %), 1 227 à 1 271 dans la ville (+4 %).
- Trois boutiques d'écart, toute la rue et non la seule partie piétonne : on ne peut conclure ni à un gain, ni à une perte. Ce sont des boutiques, pas des ventes. Le chantier de la ligne 15 brouille aussi la comparaison.
- La Ville constate elle-même « un manque d'appropriation » de ces espaces par les habitants et les commerçants (même délibération, action 2).

## 5. Cinq tirages
- Pour les trois aménagements types, sans autre modification, l'effet est calculé sur les 5 tirages du modèle, puis moyenné. Contrôle : les 18 moyennes et écarts types publiés dans la v59 sont retrouvés.
- Une rue est dite plus calme ou plus chargée si au moins 4 tirages sur 5 le disent. Sinon l'effet est « incertain » et aucun pourcentage n'est affiché sur la rue. Le total de la ville garde quand même la moyenne de ses baisses de trafic.
- Avec la ligne 15, le projet République ou une rue modifiée, il n'y a qu'un seul tirage : le sens de l'effet n'est pas vérifié.
