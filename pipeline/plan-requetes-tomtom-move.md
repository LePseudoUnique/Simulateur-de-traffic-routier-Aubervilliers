# Plan de requêtes TomTom MOVE / Traffic Stats — Aubervilliers

Préparé le 28 décembre 2026 pour le simulateur de trafic d'Aubervilliers.
Objectif : tirer le maximum d'un essai gratuit de 30 jours (portail MOVE ou API Traffic Stats),
sans enfreindre les CGU — à la différence de l'API développeur temps réel, Traffic Stats est
le produit historique fait pour l'analyse et le calage de modèles.

## Avant de démarrer l'essai (jour J-7 à J-1)

1. **Lire les conditions de l'essai** sur move.tomtom.com, en particulier :
   - droit de conserver les rapports après la fin de l'essai ;
   - droit de publier des résultats dérivés/agrégés dans un outil public non commercial ;
   - attribution requise.
   Si un point bloque, écrire à TomTom avant d'activer l'essai : projet citoyen non commercial,
   zone de 5,8 km², demande de licence « petite zone / recherche » ou d'autorisation écrite.
   Ne pas activer l'essai avant d'avoir la réponse si la publication est en jeu : les 30 jours
   ne se récupèrent pas.
2. **Préparer les polygones** (GeoJSON) :
   - Aubervilliers entière + marge de 500 m (contexte des axes d'entrée/sortie) ;
   - centre-ville (périmètre de l'étude 2022-2024 : Chapon/Noyers, Schaeffer/Goulet,
     Édouard-Poisson, André-Karman) ;
   - corridors RD20 (République + Landy), RD932 (Jean-Jaurès), RD901 (Victor-Hugo),
     quais du canal, Félix-Faure/Anatole-France.
3. **Préparer les itinéraires** (Route Analysis, 20 max par requête) :
   traversées types de transit : porte de la Villette → A86 via Jean-Jaurès ;
   Saint-Denis → Quatre-Chemins via Landy/République ; porte d'Aubervilliers → La Courneuve
   via Victor-Hugo/canal ; Pantin → Saint-Denis par les raccourcis résidentiels ;
   plus les itinéraires de desserte locale de référence.
4. **Choisir les périodes** (voir ci-dessous) et vérifier qu'elles sont dans l'historique
   accessible pendant l'essai.

## Requêtes à lancer, par priorité

Limites par défaut de Traffic Stats : Area Analysis = 1 plage de dates (max 1 an) et
24 jeux d'horaires (time-sets) par requête ; Route Analysis = 24 plages de dates,
20 itinéraires. Stratégie : peu de requêtes, chacune très riche.

### R1 — Zone entière, semaine type récente (priorité absolue)
- Area Analysis, polygone Aubervilliers + marge.
- Plage : 4 semaines ouvrées récentes hors vacances scolaires et hors événements
  (ex. un mois de novembre ou mars), jours de semaine uniquement si le filtre le permet,
  sinon filtrer à l'export.
- Time-sets : tranches horaires 6h-22h par heure (16 tranches) + nuit 22h-6h en 2 tranches.
  Rester sous 24 time-sets.
- Export : Shape + JSON, avec **taille d'échantillon (sample size) par segment** — indispensable
  pour pondérer et pour repérer les rues à échantillon trop faible.

### R2 — Zone entière, avant/après travaux du Landy
- Même polygone, deux plages comparables : avant fermeture du pont (2025, même saison)
  et après réouverture en double sens (janvier-février 2027, hors vacances).
- Mêmes time-sets que R1 pour comparabilité stricte.
- Sert à mesurer l'effet réel d'une réouverture sur les vitesses et volumes relatifs,
  axe par axe — le type d'événement que le simulateur doit reproduire.

### R3 — Zone entière, référence 2023-2024 (calage sur comptages connus)
- Plage couvrant la semaine du comptage DRIEAT Jean-Jaurès (18-24 novembre 2024)
  et, si possible, octobre 2022 (comptage RD20).
- But : relier les volumes relatifs TomTom (échantillon FCD) aux comptages absolus connus
  (RD932 ≈ 19 400 véh/j en nov. 2024 ; RD20 10 000-15 000 véh/j) pour estimer un taux de
  pénétration FCD par type de voie, puis convertir les volumes relatifs des autres rues
  en ordres de grandeur absolus, avec incertitude affichée.

### R4 — Itinéraires de transit (Route Analysis)
- Les itinéraires préparés ci-dessus, plusieurs plages de dates (24 possibles) :
  semaine type récente, avant/après Landy, semaine du comptage DRIEAT, semaine de
  fermeture Heurtault (début janvier 2027) vs après réouverture (8 janvier 2027).
- Time-sets : pointe matin 7h-9h, journée 11h-15h, pointe soir 17h-19h, nuit.
- But : temps de parcours réels des traversées, à comparer aux temps du modèle
  (validation des coûts BPR et des pénalités de carrefour).

### R5 — Centre-ville fin (si quota restant)
- Area Analysis sur le polygone centre-ville, tranches de 15 minutes aux pointes,
  semaine type. But : rues de quartier du plan de sens uniques, là où l'échantillon
  FCD est le plus faible — vérifier segment par segment si les données sont exploitables
  ou s'il faut des comptages propres (Telraam).

## Exploitation dans le simulateur

- **Vitesses par segment et par heure** → caler les vitesses à vide et les coefficients
  volume-délai (BPR) par type de voie, aujourd'hui classés « hypothèses ».
- **Volumes relatifs (échantillon)** → points de calage supplémentaires, pondérés par
  la taille d'échantillon, en complément des 6 comptages réels ; ne jamais les présenter
  comme des comptages absolus sans la conversion R3 et son incertitude.
- **Avant/après Landy et Heurtault** → validation événementielle : le modèle doit
  reproduire le sens et l'ordre de grandeur des reports observés.
- Documenter dans les fiches Sources : produit, dates d'extraction, plages, time-sets,
  licence/conditions d'usage, limites (échantillon FCD biaisé selon les usagers équipés,
  rues calmes sous-échantillonnées).

## Pièges à éviter

- Activer l'essai avant d'avoir polygones, itinéraires et périodes prêts.
- Oublier la taille d'échantillon dans les exports.
- Mélanger vacances scolaires, jours fériés et semaines d'événements dans les plages.
- Publier des données brutes TomTom si la licence ne l'autorise pas : publier les
  agrégats et paramètres dérivés, citer la source.
- Confondre volume d'échantillon FCD et trafic total.
