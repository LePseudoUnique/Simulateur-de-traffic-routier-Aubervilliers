# Voitures des habitants par quartier : préparation de la v67

Copie de travail. Aucune version livrée n'est modifiée.

## Défaut corrigé
Le type des 28 quartiers INSEE valait « I » partout dans le cache, donc les coefficients habitat / activité n'ont jamais joué. Le vrai découpage (IGN, IRIS GE) compte 25 quartiers d'habitat et 3 d'activité. De plus, le tirage dépendait du nombre de carrefours du quartier : Villette, sans carrefour, n'avait aucun départ.

## Correction (`patch_v67.py`, s'applique aux scripts v62 et v65)
- Voitures par quartier : [INSEE, logement 2023, IRIS](https://www.insee.fr/fr/statistiques/9061333), ménages à 1 voiture et à 2 ou plus. Total inchangé : 17 253 (2,15 voitures par ménage qui en a 2 ou plus, valeur qui redonne ce total).
- Emplois : [Sirene](https://www.data.gouv.fr/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/), milieu de la tranche d'effectif, ramené à 36 861. Hypothèse : 25 % des agents de la mairie travaillent à l'hôtel de ville, le reste est réparti selon la population.
- Un échange avec une autre commune a son bout aubervillois à un domicile dans 46 % des cas, à un lieu d'activité sinon. Calculé avec la demande v62.
- Activités : emplois + 0,5 x population, comme dans la demande entre communes.
- Trajets internes : moitié domicile vers activité, moitié l'inverse.
- Chaque quartier reçoit sa part des trajets avant l'ajustement sur les comptages.

## Fichiers
`prep67.py` crée `quartiers_67.json` (à placer à côté du script). `tirages/` : 17 tirages corrigés. `cmp67.js`, `mes.py` : mesures. `calcul/` : sorties du calcul complet avec le script v65 corrigé.

## Mesures
- Trajets partant du mauvais quartier : 26 % avant, 6 % après (arrivées : 25 % et 9 %).
- 6 comptages réels : écart moyen 921 puis 773 véhicules par jour. 31 estimations Systra : écart médian 31 % puis 40 %. Contrôle « axe caché » : 23 % puis 28,5 %, au-dessus du seuil de 25 %.
- Filtres (74), pointe, 5 tirages : transit dans les quartiers -28 % (± 4), durée des trajets dans la ville +186 % (± 33). En v62 : -41 % (± 5) et +51 % (± 4).
- Sur 17 tirages, plans v62 gardés : -31 % (± 10) et +176 % (± 26), contre -48 % (± 13) et +53 % (± 7).
- Goulot principal : rues Jacques Salvator, Charron et de la Nouvelle France (environ 400 véhicules par heure pour 130 de capacité par sens). Réduire de 65 % les trajets de Vallès, La Frette et Centre Ville ramène la durée à environ +128 % sur 2 tirages : ce goulot n'explique donc qu'une partie de la hausse.

## Limites
Le réseau n'a que 460 carrefours, donc les voitures d'un quartier partent de quelques points (1 à Maladrerie, 3 à Vallès, 4 à La Frette). Les durées très élevées viennent de la formule d'encombrement au-delà de 3 fois la capacité : le sens est fiable, pas la valeur exacte.
