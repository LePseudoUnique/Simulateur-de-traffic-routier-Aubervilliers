# Commerces : ce que la page montre, et pourquoi elle ne chiffre pas les ventes

Depuis la v73, la page ne donne plus aucun pourcentage de ventes, ni en hausse ni en baisse. Elle montre ce que le modèle calcule : combien de commerces se trouvent dans une rue qui devient plus calme ou plus chargée.

L'effet sur les ventes est probablement faible, incertain dans les deux sens, et non mesuré à Aubervilliers.

## Ce que faisaient les versions précédentes

Les versions 60 à 72 affichaient une fourchette de −10 % / 0 % / +8 % pour une rue vidée de ses voitures, réduite en proportion de la baisse du trafic. Elle venait des études ci-dessous. Trois raisons de l'abandonner :

- Les études se contredisent, donc même le sens de l'effet n'est pas établi.
- Aucune ne porte sur une ville comme Aubervilliers : densité, transports, revenus et habitudes d'achat sont différents.
- La règle s'appliquait presque pareil à toutes les boutiques, sans savoir comment viennent leurs clients.

Garder seulement les hausses aurait donné une image trop favorable. Toutes les valeurs ont donc été retirées.

## Les études, y compris les résultats défavorables

| Lieu | Écart de ventes ou de dépenses | Méthode |
|---|---|---|
| [Vancouver, rue Hornby](https://council.vancouver.ca/20110728/documents/penv3-BusinessImpactStudyReportDowntownSeparatedBicycleLanes-StantecReport.pdf) | −10 % | Déclarations des commerçants, 32 % de réponses |
| Vancouver, rue Dunsmuir (même étude) | −4 % | Même enquête |
| [Madrid, Barcelone, Valence](https://senseable.mit.edu/papers/pdf/20211028_Yoshimura-etal_StreetPedestrianization_Cities.pdf) | pas d'effet global | Paiements par carte, rues piétonnes |
| [Toronto, rue Bloor](https://www.zukunft-nachhaltige-mobilitaet.de/wp-content/uploads/2020/10/Arancibia-et-al.-2019_Measuring-the-Local-Economic-Impacts-of-Replacing-On-Street-Parking-With-Bike-Lanes.pdf) | pas significatif | Enquête, avec une rue témoin |
| New York, Columbus Avenue (même article) | +8 % | Taxe sur les ventes |
| New York, Vanderbilt Avenue (même article) | +23 % | Taxe sur les ventes, population du quartier en changement |
| New York, St. Nicholas et Amsterdam (même article) | +38 % | Taxe sur les ventes, une place créée en même temps |

[Une revue de 23 études](https://nabsa.net/wp-content/uploads/2021/06/Economic-Impacts-of-Bicycling_01441647.2021.pdf) voit un risque de baisse pour les commerces liés à l'automobile et le gros équipement.

Un repère local : la partie est de la rue du Moutier est piétonne depuis [les travaux lancés fin novembre 2024](https://www.aubervilliers.fr/IMG/pdf/lna_84-bat-web_compressed.pdf). Deux ans après, la rue entière est passée de 55 à 58 boutiques (+5 %), contre +4 % dans la ville. L'écart est trop faible pour conclure.

## Comment une rue est classée

- Plus calme ou plus chargée : au moins 20 % de voitures en moins ou en plus, avec au moins 50 voitures par heure avant ou après. Ces deux seuils sont des choix, sans source.
- Il faut que 4 tirages sur 5 aillent dans le même sens. Sinon la rue est notée « sens incertain ».
- Les commerces sont les établissements employeurs de la base Sirene géolocalisée (Insee, décembre 2026). Les boutiques sans salarié, les marchés, les grossistes, les banques et les agences n'y sont pas.

## Pour en savoir plus

Demander à quelques commerçants quelle part de leurs clients vient à pied, en transport ou en voiture. Puis comparer les ventes avant et après, avec des rues témoins, si un aménagement est réalisé.

## Affichage (v82)

La première page ne donne plus aucun bilan des commerces, que le résultat soit bon ou mauvais (choix de Léo, 27 décembre 2026). De la v75 à la v81, le bilan n'était chiffré que s'il était favorable : c'était une présentation trompeuse.

Le lien « Commerces : voir le détail » est toujours là. Il ouvre le tableau complet, hausses et baisses, dans la page « Commerces ». Contrôles : `sources/tests/moi.js` et `sources/tests/partage.js`.

## Affichage (v100)

La page « Commerces » s'ouvre sur un résumé visuel (demande de Léo, 1er janvier 2027). Les parts portent sur tous les commerces : « peu de changement, ou très peu de voitures » et « rue non étudiée » sont montrés avec les autres, pour que les hausses et les baisses gardent leur vraie taille. La première page ne change pas. Contrôle : `sources/tests/commerces.js`.
