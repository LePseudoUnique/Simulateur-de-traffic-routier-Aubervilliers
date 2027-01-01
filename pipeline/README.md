# Pipeline de données du simulateur — index

Pièces construites le 1er janvier 2027, à côté du simulateur, sans
toucher à son fichier principal et sans rien pousser sur GitHub sans
le feu vert de Léo. Carte générale et règles du projet :
`CARTE-PROJET.md`.

## Flux

```text
Sources publiques (DRIEAT, Ville, Département, Plaine Commune)
        │
        ├─ collecte/ ──► comptages.csv (brut normalisé, journalisé)
        │                       │
        │                       ▼  validation
        ├─ alertes/ ───► axes-surveilles.csv (état daté des travaux)
        │                       │
        ▼                       ▼
   inventaire-mesure-estime-manquant.md  ◄── source de vérité des valeurs
        │
        ├─► export/axes.csv + axes.json   (à brancher dans le simulateur)
        ├─► espace « Tableau de bord mesuré/estimé/manquant »
        └─► ma-rue/ (fiches par rue)
```

Les veilles (quotidienne jusqu'au 18 janvier 2027, puis lundi)
revérifient les sources, comparent à l'état daté des alertes et ne
signalent que les changements établis par une source datée.

## Les pièces

- `inventaire-mesure-estime-manquant.md` — axe par axe, ce qui est
  mesuré, estimé ou manquant, avec les manques prioritaires et la
  source publique où aller les chercher. **Source de vérité des
  valeurs** : toute correction commence ici.
- `landy-rd20-etat-des-lieux.md` — état des lieux rue du Landy / RD20
  au 1er janvier 2027 : double sens restauré le 19 décembre 2026,
  aucun comptage après réouverture public, ERD022 confirmé mais
  affectation inconnue. Le Landy reste « manquant ».
- `export/` — `axes.csv` et `axes.json`, mêmes 11 lignes, plus le
  mode d'emploi de branchement dans le simulateur. Vue dérivée de
  l'inventaire : régénérer après validation, ne pas éditer seule.
- `collecte/` — `collecte_comptages.py` (bibliothèque standard
  Python, sans clé) télécharge le jeu DRIEAT 2022-2024 depuis
  data.gouv.fr, filtre le secteur d'Aubervilliers et normalise en
  `comptages.csv` avec source, dates et méthode par poste.
  `SOURCES.md` documente les sources identifiées, l'exécution réelle
  du 1er janvier 2027 (57 postes, Jean-Jaurès retrouvée à
  l'identique, aucun poste RD20/RD901) et le branchement au tableau
  de bord. Le script n'est pas programmé seul.
- `alertes/` — `axes-surveilles.csv` (7 axes, état connu daté,
  échéance, sources à revérifier, critère d'alerte) et son README :
  mécanisme anti-bruit utilisé par les veilles, aucun message envoyé
  par la pièce elle-même. **Source de vérité des états de travaux.**
- `ma-rue/` — modèle de fiche « Ma rue » enrichie en 6 blocs et deux
  exemples remplis et sourcés : rue du Landy, avenue Jean-Jaurès.
  Vues dérivées de l'inventaire, de l'export et des alertes.
- `tomtom-move-conditions.md` — conditions TomTom MOVE vérifiées le
  1er janvier 2027 : publier des résultats dérivés de l'essai gratuit
  sur le simulateur public n'est pas couvert sans autorisation écrite
  de TomTom. Contient les requêtes prioritaires et les questions à
  poser avant toute activation. Plan de requêtes d'origine :
  `plan-requetes-tomtom-move.md`.
- `controle.py` — contrôle rejouable de l'ensemble, voir ci-dessous.

## Règles de mise à jour

1. Un axe ne passe à « mesuré » qu'avec un comptage sourcé et daté
   (source, date, méthode). Fourchette de presse, carte Systra
   (±15 %) et sortie de modèle restent « estimé » ou « manquant ».
2. Valeur manquante = vide en CSV, `null` en JSON, jamais zéro.
3. Correction d'abord dans la source de vérité (inventaire pour les
   valeurs, `alertes/axes-surveilles.csv` pour les états), puis
   régénération des vues dérivées : export, tableau de bord, fiches.
4. Après une alerte confirmée, la ligne du CSV des alertes est mise à
   jour avec le nouvel état daté : le même fait ne ré-alerte jamais.
5. Aucune clé API dans ce dossier, le code ou le chat.

## Contrôle

```bash
python3 pipeline/controle.py
```

Depuis la racine du projet (`simulateur-aubervilliers/`). Vérifie les
fichiers référencés, la concordance CSV/JSON de l'export, les statuts
et la règle « manquant jamais zéro », les mentions source/date/méthode,
les CSV de collecte et d'alertes, et la syntaxe des scripts.
