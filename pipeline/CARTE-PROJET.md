# Pipeline de données du simulateur — carte du projet

Ce dossier `pipeline/` contient le pipeline de données du simulateur
de trafic d'Aubervilliers, construit en pièces testables à côté du
simulateur lui-même. Il documente, axe par axe, ce qui est mesuré,
estimé ou manquant, et prépare des fichiers propres à brancher dans
le simulateur.

Index des pièces et flux de données : `README.md` dans ce dossier.

## Règles de qualité des données

- Un axe ne passe à « mesuré » qu'avec un comptage sourcé et daté :
  source, date et méthode renseignées.
- Une valeur manquante reste vide (CSV) ou `null` (JSON), jamais zéro.
  Une fourchette de presse, une lecture de carte de modèle (±15 %) ou
  une sortie de simulation ne sont jamais présentées comme des mesures.
- Aucune clé API, aucun identifiant et aucune donnée personnelle dans
  ce dossier. Les accès authentifiés restent hors du dépôt.
- Les contributions passent par pull request, relue par le mainteneur
  du projet avant fusion sur `main`.

## Sources de vérité

| Sujet | Source de vérité | Vues dérivées, à régénérer |
|---|---|---|
| Valeurs par axe (mesuré/estimé/manquant) | `inventaire-mesure-estime-manquant.md` | `export/axes.csv`, `export/axes.json`, fiches `ma-rue/` |
| État des travaux et échéances par axe | `alertes/axes-surveilles.csv` | fiches `ma-rue/` |
| Comptages publics bruts normalisés | `collecte/comptages.csv` (+ `collecte/SOURCES.md`) | inventaire, après validation |

Une correction se fait d'abord dans la source de vérité, puis les vues
dérivées sont régénérées. Ne pas corriger une vue dérivée seule.

## État au 1er janvier 2027

- Inventaire : 11 axes, 4 mesurés, 1 estimé, 6 manquants. Avenue
  Jean-Jaurès ≈ 19 400 véh/jour (DRIEAT, novembre 2024) ; avenue de la
  République comptée en 2022 avec un écart 13 800 / 11 900 non résolu ;
  rue du Landy « manquante » après sa remise en double sens du
  19 décembre 2026, aucun comptage public après réouverture.
- Collecte : la seule voie publique sans authentification identifiée
  est le jeu DRIEAT 2022-2024 sur data.gouv.fr, soit 57 postes
  normalisés autour d'Aubervilliers, sans poste sur la RD20 ni la
  RD901. Le script est testé et idempotent ; il se lance à la demande.
- Alertes : 7 axes avec état connu daté, dont la rue Heurtault
  (réouverture attendue vers le 8 janvier 2027).
- TomTom MOVE : les conditions publiques de l'essai gratuit ne
  couvrent pas la publication de résultats dérivés sur un site public
  sans autorisation écrite. Détail : `tomtom-move-conditions.md` et
  `plan-requetes-tomtom-move.md`.
- Bus PRIM : la collecte des passages estimés n'est pas active,
  l'accès API étant refusé (401) depuis le 29 décembre 2026 ; aucun
  jeu de données bus n'est donc publié ici. La reprise suppose un
  accès valide, et la vitesse des bus resterait un signal de
  congestion, pas une mesure du trafic automobile.

Le suivi des sources est semi-automatique : les revérifications
proposent des changements, mais une valeur ne devient « mesurée » et
l'export n'est régénéré qu'après validation.

## Contrôle

Depuis la racine du dépôt :

```bash
python3 pipeline/controle.py
```

Le contrôle vérifie les fichiers du pipeline, la concordance CSV/JSON
de l'export, les statuts valides, la règle « manquant jamais zéro »,
les mentions source/date/méthode des axes mesurés, les CSV de
collecte et d'alertes, et la syntaxe des scripts Python.

## Questions ouvertes

1. TomTom MOVE : obtenir une réponse écrite sur le droit de publier
   des résultats dérivés avant tout essai.
2. Données du Département de la Seine-Saint-Denis : comptages du
   Landy et de la RD20, écart République, référence de l'étude de
   modélisation citée par le simulateur.
3. Rythme de revérification des sources et des alertes d'axe.
4. Valeurs à confirmer dans le simulateur : comptage exact de
   l'avenue Victor-Hugo, écart République 13 800 / 11 900.
