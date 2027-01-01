# Pipeline de données du simulateur — carte du projet

Ajouté le 1er janvier 2027 par Muse, à la demande de Léo, sur une
branche dédiée avec pull request. Ce dossier `pipeline/` contient le
pipeline de données construit **à côté** du simulateur, en pièces
testables. Il ne modifie ni `index.html`, ni le README du dépôt.

Index des pièces et flux de données : `README.md` dans ce dossier.

## Règles

- Un axe ne passe à « mesuré » qu'avec un comptage sourcé et daté :
  source, date et méthode renseignées.
- Une valeur manquante reste vide (CSV) ou `null` (JSON), jamais zéro.
  Une fourchette de presse, une lecture de carte Systra (±15 %) ou une
  sortie de modèle ne sont jamais présentées comme des mesures.
- Aucune clé API dans ce dossier, le code ou les échanges. Les clés
  passent uniquement par les coffres sécurisés de chaque outil.
- Toute écriture sur `main` passe par une pull request relue par Léo.

## Où est la vérité

| Sujet | Source de vérité | Vues dérivées, à régénérer |
|---|---|---|
| Valeurs par axe (mesuré/estimé/manquant) | `inventaire-mesure-estime-manquant.md` | `export/axes.csv`, `export/axes.json`, fiches `ma-rue/` |
| État des travaux et échéances par axe | `alertes/axes-surveilles.csv` | fiches `ma-rue/`, veilles |
| Comptages publics bruts normalisés | `collecte/comptages.csv` (+ `collecte/SOURCES.md`) | inventaire, après validation |

Une correction se fait d'abord dans la source de vérité, puis les vues
dérivées sont régénérées. Ne pas corriger une vue dérivée seule.

## État au 1er janvier 2027

- Inventaire : 11 axes, 4 mesurés, 1 estimé, 6 manquants. Jean-Jaurès
  ≈ 19 400 véh/jour (DRIEAT, novembre 2024) ; République comptée en
  2022 avec un écart 13 800 / 11 900 non résolu ; Landy « manquant »
  après sa remise en double sens du 19 décembre 2026, aucun comptage
  public après réouverture.
- Collecte : seule voie publique sans clé identifiée = jeu DRIEAT
  2022-2024 sur data.gouv.fr, 57 postes normalisés, aucun poste sur
  RD20 ni RD901. Script testé et idempotent, pas programmé seul.
- Alertes : 7 axes avec état connu daté, rue Heurtault en premier
  test (réouverture attendue vers le 8 janvier 2027).
- TomTom MOVE : ne pas publier de résultats dérivés de l'essai gratuit
  sur le simulateur public sans autorisation écrite de TomTom.
  Détail et questions à poser : `tomtom-move-conditions.md` et
  `plan-requetes-tomtom-move.md`.
- Bus PRIM : archivage en pause sur décision de Léo le 1er janvier
  2027, clé refusée en 401 depuis le 29 décembre 2026, aucun CSV
  produit. Le collecteur et ses données restent hors de ce dépôt ;
  reprise seulement sur feu vert explicite de Léo.
- Hors dépôt, côté Muse : espace « Tableau de bord
  mesuré/estimé/manquant » revérifié chaque matin, veille voirie
  quotidienne jusqu'au 18 janvier 2027, veille hebdomadaire du lundi.
  Le fonctionnement est semi-automatique, avec validation avant
  qu'une valeur devienne « mesurée » et régénère l'export.

## Contrôle

Depuis la racine du dépôt :

```bash
python3 pipeline/controle.py
```

Vérifie les fichiers du pipeline, la concordance CSV/JSON de
l'export, les statuts valides, la règle « manquant jamais zéro », les
mentions source/date/méthode des axes mesurés, les CSV de collecte et
d'alertes, et la syntaxe des scripts Python.

## Décisions en attente de Léo

1. TomTom MOVE : poser ou non les questions préparées avant tout essai.
2. Demande de données au Département (Landy, RD20, écart République,
   référence Systra) : ne pas doubler la démarche sans lui demander.
3. Après le 18 janvier 2027 : prolonger ou non les alertes d'axe
   entre les veilles du lundi.
4. Valeurs à relire dans le simulateur : comptage Victor-Hugo exact,
   écart République 13 800 / 11 900 à trancher.
