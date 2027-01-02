# Collecte automatique des comptages publics — Aubervilliers

Sources et méthode de collecte des comptages publics, état au
1er janvier 2027. La collecte retenue ne demande aucune
authentification.

## Sources identifiées

| Source | URL | Format | Fréquence | Licence | Accès |
|---|---|---|---|---|---|
| DRIEAT, « Trafic routier moyen journalier des véhicules légers et poids lourds en Île-de-France (2022-2024) » | https://www.data.gouv.fr/datasets/trafic-routier-moyen-journalier-des-vehicules-legers-et-poids-lourds-en-ile-de-france-2022-2024-1/informations | Shapefile (Atom), WFS/WMS | Campagne 2022-2024 collectée en 2024 ; fiche modifiée le 12 oct. 2026 | Licence Ouverte 2.0 (`lov2`) | **Sans authentification, collectée** |
| Département de la Seine-Saint-Denis (CD93) | https://seinesaintdenis.fr/ (renvoi de la fiche DRIEAT) | — | Capteurs permanents et comptages directionnels attestés par la convention Région/Département CP 2020-335 du 23 sept. 2020 | Non publiée | **Pas d'open data comptages direct retrouvé** (data.gouv, transport.data.gouv.fr/datasets/departement/93) ; données transmises à la demande, ou via l'agrégation DRIEAT ci-dessus |
| Plaine Commune / Ville d'Aubervilliers | data.gouv.fr (organisation EPT Plaine Commune, 12 jeux) | — | — | — | Aucun jeu de comptages véhicules retrouvé |
| AVATAR (Cerema) | https://ecologie.data.gouv.fr/datasets/avatar-plate-forme-publique-des-donnees-de-trafic-des-gestionnaires-routiers | Téléchargement par territoire, API avec compte Orion | Temps réel, 11 gestionnaires | Données ouvertes | API = compte requis, hors périmètre « sans clé » ; à évaluer si CD93 y verse un jour |
| Région Île-de-France, « Données routières » | https://www.iledefrance.fr/tous-les-services/donnees-routieres-en-ile-de-france | Service partenaires | — | Partenaires | Pas d'accès public direct identifié |

Point clé : le jeu DRIEAT agrège les gestionnaires (CD93, DiRIF,
Ville de Paris, départements) ; c'est aujourd'hui la seule voie
publique sans clé vers des comptages CD93, et elle ne contient
**aucun poste sur RD20 (République/Landy) ni RD901 (Victor-Hugo)** —
confirmé à l'exécution ci-dessous, cohérent avec l'inventaire.

## Script

`collecte_comptages.py` (bibliothèque standard Python uniquement) :

1. lit les métadonnées data.gouv (licence, date de modification) ;
2. télécharge l'archive shapefile Atom, sans clé ;
3. lit le DBF, filtre la boîte englobante d'Aubervilliers
   (lon 2,34-2,41, lat 48,895-48,935, `--bbox` pour changer) ;
4. normalise en `comptages.csv` : axe, valeur TMJO (jour ouvré),
   valeur TMJ, sens, source (gestionnaire + poste), dates début/fin,
   méthode (capteurs permanents / comptage temporaire directionnel),
   commune, route, adresse, id_unique. Valeur masquée dans la source
   = vide, jamais zéro ;
5. journalise chaque passage dans `journal.log` et compare au
   passage précédent (nouveaux postes / disparitions signalés,
   jamais intégrés automatiquement à l'inventaire).

## Exécution du 1er janvier 2027

- Archive : 539 434 octets, jeu complet 3 550 points.
- Retenus dans la boîte Aubervilliers : **57 postes** — DIRIF 19
  (A1/A86), Ville de Paris périphérique 18, Ville de Paris 8,
  DRIEAT 6, **CD93 6** (RD24 et RD986 à Saint-Denis, RD986 à
  La Courneuve, février 2023 — axes voisins, pas Aubervilliers même).
- Jean-Jaurès retrouvée à l'identique de l'inventaire : postes
  P103/P104, 10 448 + 8 988 véh/j ouvré, 18-24 nov. 2024.
- Aucun poste RD20, RD901, quais du canal, Félix-Faure,
  Anatole-France, rues de quartier : ces axes restent « manquant »
  dans l'inventaire, aucune valeur inventée.
- Deuxième passage : « Aucun changement », idempotence vérifiée.

## Intégration au pipeline

- Une mise à jour de l'inventaire n'est proposée que si le journal
  signale un changement **et** qu'un poste correspond à un axe suivi,
  avec source, date et méthode du CSV. Règle inchangée : « mesuré »
  seulement avec comptage sourcé et daté ; un poste voisin
  (Saint-Denis, La Courneuve) ne mesure pas un axe d'Aubervilliers.
- L'export `../export/axes.csv` est régénéré seulement après
  validation d'un changement dans l'inventaire.
- Fréquence utile : le jeu DRIEAT est une campagne 2022-2024, pas un
  flux ; un passage hebdomadaire suffit largement. Le principal
  manque reste les comptages du Département (capteurs, Landy, RD20),
  non publiés en open data à ce jour.
