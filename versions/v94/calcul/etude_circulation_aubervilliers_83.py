# -*- coding: utf-8 -*-
"""
Étude de circulation à Aubervilliers : comparaison de 4 scénarios + aménagement manuel.

  S0 : état actuel (ou + aménagements manuels si activés)
  S1 : plan de sens uniques sur des rues locales sans bus (v73)
  S2 : filtres modaux (coupures du transit motorisé sur des raccourcis résidentiels)
  S3 : S2 + apaisement à 20 km/h hors axes structurants

Version 61 : Plans de circulation par quartier et lignes de bus (à partir de la v58) :
  1. S2 n'est plus un tirage de 12 filtres : plan fixe `plan_quartiers_61.json`, calculé par `plan_quartiers_61.py` à partir du
     seul réseau (aucun trafic simulé). Aucun trajet par les rues locales ne relie deux axes différents ; tout le monde reste accessible.
  2. Lignes de bus réellement chargées (`bus_lignes_61.json` : OpenStreetMap + tracés Île-de-France Mobilités). La liste était vide
     de la v55 à la v60 ; le calcul s'arrête désormais si elle l'est. Les sens uniques de S1 évitent ces rues.
  3. Contrôles I61 : traversées restantes, accès, bus.

Version 65 : même calcul que la v62, plus rapide (résultats identiques) :
  1. Les trajets sont suivis et additionnés par tableaux (`_affectation_rapide`) au lieu d'être parcourus rue par rue. La boucle d'origine
     reste disponible avec `--chemins-nx`.
  2. Les plus courts chemins sont répartis sur les coeurs de l'ordinateur (`--coeurs`), sans effet sur les résultats.
  3. `--tirages 0-16` écrit les tirages de trajets, sans copie séparée du script.

Version 62 : Contexte régional commune par commune (à partir de la v58, moteur des versions 58 à 61) :
  1. Demande voiture tous motifs entre 1 422 communes et Aubervilliers (`demande_communes_62.csv.gz`) : navettes INSEE + autres motifs,
     calés sur les volumes de l'enquête régionale EGT 2018-2020 (Paris, petite et grande couronne), + 18 % livraisons et VTC (hypothèse).
  2. Réseau élargi jusqu'à Roissy, l'A86 et l'A3 (`cache_reseau_aubervilliers_v6.pkl`, 750 brins régionaux).
  3. L'ajustement sur comptages ne peut plus que diviser ou multiplier un trajet par 2 (20 en v57) : les proportions entre communes tiennent.
  4. Voies rapides réactives : charge de fond figée sur S0, une voiture renvoyée sur l'A1 s'y ajoute et l'allonge.
  5. `SIM_NET.communes`, communes d'origine et de destination de chaque paire (champs 9 et 10 de `od`), `SIM_NET.od_communes`.

Version 58 : Temps à trajets identiques et fourchette de report vélo (à partir de la v57.1) :
  1. Les temps moyens (Python et page) portent sur les mêmes trajets qu'en S0 ; l'ancienne moyenne sur les seules voitures
     restantes est conservée dans `*_restants` / `timesRestants`. Report de dissuasion, Wardrop et verdicts suivent la nouvelle.
  2. Report vélo en trois niveaux (`NIVEAUX_VELO`, `--niveau-velo`, défaut central) : S2 interne 6 / 10 / 14 %.
     `simulate(..., niveauVelo)`, `SIM_NET.niveaux_velo`, `fourchette_report_modal.csv`, contrôle I58.

Version 57 : Comptages officiels, flux réels entre communes, fiabilité affichée :
  1. Transit construit sur les flux voiture INSEE (navettes RP2023) entre toutes les communes d'Île-de-France, plus les emplois
     et passagers de Roissy (`flux_regionaux_57.csv`) ; une part des conducteurs suit le GPS au plus court (`--part-gps`, hypothèse) ;
  2. Desserte locale recalée sur les seuls actifs EN VOITURE (18 349 par jour : 5 602 sortants, 10 599 entrants, 2 148 internes) ;
  3. Comptages officiels de l'État (`comptages_drieat_57.csv`, notés sur 20) rattachés dans leur sens de circulation ; les volumes
     par couple origine-destination sont ajustés sur RD 20, RN 2, RD 27 et l'étude Systra (`trafics_systra_57.csv`, lus sur carte), avec contrôle « axe caché » (`ajustement_comptages_57.csv`) ;
  4. Portes : fini les capacités théoriques (18 000, 6 000...), remplacées par comptage, report du même axe ou médiane départementale,
     avec un code couleur vert / orange / rouge sur la carte et dans les tableaux ;
  5. État de référence avant le chantier de la ligne 15 (`--avec-travaux` pour les rues fermées), comme lors des comptages ;
     comptage RD 20 replacé sur l'avenue de la République (il tombait rue Paul Bert) ;
  6. Tracé du canal Saint-Denis corrigé d'après OpenStreetMap (les mailles « Est du Canal » débordaient sur l'autre rive).

Version 56 : Graphe unifié sans doublons (`simplify=False` avant `nx.compose`), appels Overpass/OpenData réparés & anti-zigzag frontières :
  1. Correction structurelle de `load_graph()` (`cache_reseau_aubervilliers_v5.pkl`) : téléchargement de `G_inner` et `G_outer`
     avec `simplify=False`, composition `nx.compose`, élagage puis **un seul** `ox.simplify_graph()` — élimine les arêtes
     « raccourcis fantômes » qui se superposaient aux tronçons courts des grands axes (56 super-raccourcis recouvrant
     178/291 arêtes structurantes en v55). Nouveau contrôle d'audit `I14_ABSENCE_DOUBLONS_GRAPHE` ;
  2. Réparation des appels réseau silencieux : en-têtes `User-Agent` / `Accept: application/json` (`_overpass_post` avec
     nouvel essai) corrigeant le `HTTP 406` sur Overpass (feux tricolores OSM, bus RATP, restrictions de virage `SRC-26`),
     et correction des requêtes ODSQL v2.1 OpenData CD93 (`search(title, ...)`) & Ville de Paris (suppression de
     `min(geo_point_2d)` dans `group_by`, filtrage `PI_`/`PE_` Périphérique, arcs directionnels sans double comptage en série) ;
  3. Anti-double-comptage capacitaire dans `_merge_borders()` (passe par nom homogène en `max()` au lieu de `+=` pour éviter
     le gonflement des zigzags de frontière comme Av. Jean Jaurès `36k/18k -> 18k/18k`) et traçabilité complète `SRC-26` dans l'audit.

Version 55 : Matrices fines INSEE (`MOBPRO` RP2023, `IRIS` & carreaux 200 m) et interdictions de tourner OpenStreetMap (`type=restriction`) :
  1. Intégration de la matrice officielle domicile-travail commune-à-commune INSEE `MOBPRO` RP2023 (`SRC-24`, `93001`,
     cache 30 j `cache_mobpro_93001.json` + export local `insee_mobpro_93001.csv`, désactivable via `--sans-mobpro`) :
     calibre séparément la rose directionnelle à 8 secteurs azimutaux (`E..SE`) et la part de courte portée (`<= 4,2 km` :
     Paris 18e/19e, Pantin, Saint-Denis, La Courneuve) des échanges sortants et entrants à volume local fixe (`27,6` u.) ;
  2. Pondération infra-communale par quartiers `IRIS` (Habitat / Activité / Divers) et population carroyée INSEE à 200 m
     (`SRC-25`, `iris_aubervilliers_93001.csv` & `carreaux_200m_aubervilliers_93001.csv`, `--sans-iris`) : module les poids
     de génération résidentielle et d'attraction économique des nœuds internes `G0` sans altérer le total communal (`V01`) ;
  3. Extraction Overpass des interdictions et obligations de tourner OpenStreetMap (`type=restriction` : `no_left_turn`,
     `no_right_turn`, `no_straight_on`, `no_u_turn`, `only_*`, `SRC-26`, `cache_restrictions_osm.json` &
     `restrictions_virages_osm.csv`, `--sans-restrictions-virages`) et routage par graphe d'états de virage sélectif
     (*Selective Turn-State CSR*) en Python (`scipy.sparse.csgraph` & repli `heapq`) comme en JavaScript (`carte_comparative.html`),
     avec garde-fou anti-piège levant localement une interdiction si une fermeture de rue ne laisse aucune autre sortie.

Version 54 : Réactivité « Toutes rues » de la variation vs S0 (irrigation capillaire, coupure inter-carrefours, échelle auto véh/h & S0 invariant) :
  1. Irrigation capillaire déterministe « Toutes rues » à somme locale constante (`CAPILLARY_IRRIGATION_SHARE = 0.42`, `SRC-23`,
     `WeightedPairsDict`, `--part-irrigation-capillaire`) : complète les paires locales spatialisées par un maillage minimal de
     chaînes multi-îlots couvrant 100 % des tronçons internes circulables d'Aubervilliers (`G0`) tout en conservant strictement
     le socle local INSEE tous-motifs (`27,6` unités fixes = `~4 769 véh/h` en pointe) et la parité exacte Python <-> JavaScript ;
  2. Coupure franche de carrefour à carrefour (`corridorCats`), inversion des sens uniques existants (brins virtuels `flag 4096`),
     action « Mettre à double sens » (`twoway`), orientation par axe principal 2D de la rue et garde-fou global par BFS : élimine
     le repli silencieux à `10 km/h` de l'ancien test local `endpointStillConnected` sur les rues multi-brins ou à sens unique ;
  3. Couche « Variation du trafic vs état actuel (S0) » convertie en `véh/h` réels avec échelle auto-adaptative (`scaleVh` ajusté
     à l'amplitude réelle de la modification, seuil dès `0,25 véh/h` en test local, courbe perceptuelle `2,4–11 px` / `40–96 %`) ;
  4. Démasquage visuel des aménagements actifs en vue `Variation vs S0` / `Trafic simulé` (fin liseré pointillé laissant voir le
     vert/violet sur la rue modifiée), Fiche Rue précise au dixième de `véh/h` avec bascule directe sur `Variation vs S0` et
     palmarès cliquable des rues allégées / rues de report ;
  5. Invariance stricte de la référence `S0` (`G0 = G_base.copy()`) face à `amenagements_manuels.csv` : les règles CSV actives sont
     évaluées face au vrai `S0` (ligne dédiée dans `resultats_scenarios.csv` et pré-chargement interactif sur la carte HTML).

Version 53 : Accélération matricielle SciPy (`_FastPaths`) de la spatialisation locale, seuil BAAC 15/100 & cohérence documentaire (base V52) :
  1. Remplacement des appels `nx.bidirectional_dijkstra` paire par paire dans `_route_struct_share` (`build_pairs()`) et dans
     `diagnostic_axe_republique()` par le moteur matriciel `scipy.sparse.csgraph` (`_FastPaths`, avec cache `pv_cache` mutualisé
     entre les catégories locales `sortant` / `entrant` / `interne` et repli automatique sur `networkx` si `--chemins-nx`) :
     divise par ~10 le temps du tirage spatialisé sur les 5 graines par défaut tout en préservant bit-à-bit la séquence `rng` ;
  2. Réglage par défaut du filtre d'accidents BAAC « Score minimal d'une zone (échelle /100 de gravité locale) » porté à
     `15/100` (au lieu de `3/100`) dans l'onglet Accidents de `carte_comparative.html` ;
  3. Harmonisation documentaire complète sur les 22 blocs du registre de transparence (`SRC-01` à `SRC-22`, bouton initial
     `Tout (22)`, contrôle `I11_TRACABILITE_SOURCES >= 22`) et sur la clé du socle local tous-motifs (`27,6` unités fixes :
     `38,6 %` sortants / `41,9 %` entrants / `19,5 %` internes dans `SRC-11`, le guide HTML et `methodologie_calculs.txt`).

Version 52 : Diagnostic structurel de l'axe RD 20, spatialisation du socle local & calage honnête (non-identification) :
  1. Diagnostic automatique de l'axe République (`diagnostic_axe_republique.csv` + console, v52) : décomposition du
     flux simulé S0 pointe par arête (local vs transit), attributs OSM (voies, vitesses), part des paires OD dont
     l'itinéraire emprunte l'axe, sensibilité mesurée du flux (véh/j par unité de transit) et facteur manquant vs
     comptage 2022 — pour expliquer un écart structurel AVANT tout recalage ;
  2. Spatialisation du socle local (v52, `SRC-22`, `--spatialisation-locale`, défaut 1.0) : les trajets locaux
     (sortants / entrants / internes) sont re-échantillonnés sans remplacement avec un poids croissant dans la part
     de voirie structurante de leur itinéraire S0 (pool de candidats x4, total local en unités strictement inchangé)
     — les axes structurants portent mécaniquement plus de trafic local que la moyenne communale (livraisons,
     commerces, dessertes d'équipements). A/B mesuré sur 5 graines (S0 pointe) : effet saturé dès bonus 0.5
     (plateau 0.5-2.0 indistinguishable) et flux de coupe de l'axe RD 20 insensible (~2 000-2 135 véh/j vs 11 900
     observés) — la spatialisation corrige la répartition spatiale du local, PAS l'écart structurel de l'axe
     (celui-ci est documenté par le diagnostic, point 1) ;
  3. Calage honnête (v52) : l'extrapolation WLS brute `u_raw` est exposée ; si elle bute sur les bornes [32 ; 125],
     le calage est déclaré NON IDENTIFIÉ et l'a priori (68 u.) est retenu comme nominal avec fourchette plausible
     [68 ; 125] affichée (console, CSV, carte, méthodologie) — la butée n'est plus présentée comme une estimation ;
  4. Nouveau contrôle d'audit `V06_QUALITE_CALAGE` : GEH des sections de calage (seuil 15) + statut
     d'identification — un calage non convergé ou GEH > 15 reste en WARN tant que des comptages CD93 réels ne
     complètent pas `comptages_sections_cd93.csv` ;
  5. Grille de transit de la sensibilité recentrée sur la fourchette [0,65 x a priori ; a priori ; butée] quand le
     calage est non identifié (au lieu de la butée), colonnes `calage_statut` / `calage_u_raw_extrapole` /
     `transit_unites_nominales` dans `resultats_scenarios.csv`, en-tête d'audit et méthodologie en (v52).

Version 51 : Validation multi-points hors calage (Hold-out CD93/Paris), socle local INSEE « Tous motifs », mode `--sensibilite` & audit non circulaire (base V50) :
  1. Rehaussement physique du socle local fixe INSEE RP2023 aux déplacements « Tous motifs + Logistique de gros » (`SRC-21`) :
     sépare explicitement les navettes domicile-travail (`LOCAL_NAVETTES_EQUIV_UNITS = 20.0`, ~3 456 véh/h en pointe) et le
     multiplicateur tous-motifs `LOCAL_ALL_PURPOSES_MULT = 1.38` (`--mult-local-tous-motifs`, portant `LOCAL_REF_EQUIV_UNITS`
     à 27,6 u. = ~4 769 véh/h en pointe avec 19,5 % d'interne) afin d'intégrer les tournées VUL/livraisons des 4 377
     établissements de commerce/gros/transport (DEN T4), l'accompagnement scolaire (16 678 élèves FOR T1) et les achats/visiteurs
     sans les imputer par erreur au transit régional lors du calage par différence ;
  2. Module de comptages routiers sur sections (`comptages_sections_cd93.csv` + téléchargement API OpenData CD93
     `data.seinesaintdenis.fr` & Ville de Paris `opendata.paris.fr` avec cache 30 j `cache_comptages_cd93.json`), rattachement
     topologique aux tronçons OSM (incluant l'appariement des chaussées séparées <= 42 m), séparation stricte entre jeu de
     CALAGE (~2/3) et jeu de VALIDATION INDÉPENDANTE mis de côté (`hold-out` ~1/3, jamais vu par le calage), export
     `validation_comptages_sections.csv` (écart %, part locale/transit, statistique GEH) et couche cartographique dédiée
     « Sections de comptage CD93 / OpenData (Calage vs Hold-out) » dans `carte_comparative.html` ;
  3. Analyse de sensibilité paramétrique (`--sensibilite` : grille factorielle complète 3x3x3 = 27 états ; faisceau axial de
     9 états exécuté d'office hors `--rapide`) faisant varier le transit extérieur (±35 %), le socle local tous-motifs
     (1,00 / 1,38 / 1,65) et l'intensité de pointe (2,05 / 2,40 / 2,75) -> publie `sensibilite_scenarios.csv`, le % de tenue
     de chaque verdict dans `resultats_scenarios.csv`, la console et la carte HTML ;
  4. Durcissement épistémique de l'audit (`audit_qualite_donnees.txt`), désormais scindé entre Intégrité mathématique interne
     (`I01..I13`) et Validation empirique externe & stabilité (`V01..V05`) : fenêtre locale resserrée à [3 600 ; 6 200] véh/h
     (`V01`), plage 10 000–15 000 véh/j effective et détection de circularité sur la RD 20 (`V02`), exigence d'au moins 2
     sections indépendantes en hold-out à MdAPE <= 25 % (`V03`), couverture réelle aux frontières (`V04`) et tenue
     paramétrique >= 70 % (`V05`).
Version 50 : Robustesse multi-graines active d'office (`N_SEEDS_DEFAULT = 5`, zéro argument CLI requis, base V49) :
  1. Passage de `N_SEEDS_DEFAULT = 1` à `N_SEEDS_DEFAULT = 5` : lancer simplement `python etude_circulation_aubervilliers_50.py`
     exécute désormais d'office les 5 tirages Origine-Destination indépendants appariés sur les plans figés S0..S3 (accélérés par
     `scipy.sparse.csgraph`), publie directement les moyennes ± écarts-types et les verdicts par intervalle de confiance à 95 %
     (`OK / NON / INSIG.`) dans la console, dans `resultats_scenarios.csv` et sur les pastilles de `carte_comparative.html` ;
  2. Ajout d'un raccourci CLI `--rapide` (équivalent à `--graines 1`) pour les tests rapides de débogage mono-graine, tout en
     laissant `--graines N` prioritaire s'il est précisé explicitement (ex. `--graines 10`), et affichage en direct de la
     progression des réplicats dans le terminal.
Version 49 : Suppression du curseur « Part de transit », verrouillage permanent du socle INSEE RP2023 & auto-calibration du transit (base V48) :
  1. Suppression complète du curseur interactif « Part de transit simulée (5 % à 95 %) », des boutons « 80 % estimation » /
     « 50 / 50 » et de la case « Socle local fixe » sur la carte HTML : élimine définitivement l'ancien mode « vase
     communicant » où faire varier un pourcentage de transit modifiait artificiellement le nombre de voitures des habitants ;
  2. Verrouillage permanent de la demande locale sur le socle fixe INSEE RP2023 (`LOCAL_FIXED_DEMAND = True`,
     `LOCAL_REF_EQUIV_UNITS = 20.0`, soit ~3 456 véh/h en pointe et ~1 656 véh/h hors pointe) avec clé de répartition
     unifiée partout sur les 64 229 navettes observées `ACT T4 / EMP T5` (`INSEE_LOCAL_SPLIT` : 42,6 % sortants = 8,52 u.,
     43,4 % entrants = 8,68 u., 14,0 % internes = 2,80 u.), y compris dans le calcul de la moyenne locale `out["local"]`
     et de la ligne « Synthèse Habitants & Local » du tableau de bord HTML ;
  3. Auto-calibration du volume de transit régional extérieur (`TRANSIT_EQUIV_UNITS`, `calibrate_transit_units_rd20()`)
     par différence face au socle INSEE fixe sur l'ancre officielle observée de l'avenue de la République (comptage
     directionnel CD93 d'octobre 2022 = 11 900 véh/j : 4 850 vers Mairie + 7 050 vers Quatre-Chemins, `SRC-18`, avec
     rétrécissement bayésien 0,70 dans [40 ; 130] unités) complétée par `comptages_frontieres.csv` s'il est fourni ;
  4. Parité mathématique exacte Python <-> JavaScript (`transit_equiv_units` flottant et `insee_local_split` transmis
     directement dans `SIM_NET.params` sans arrondi entier de pourcentage, cache JS et `bench_cfg` épurés, plafonds de
     protection riveraine S1/S2/S3 ancrés sur `TRANSIT_EQUIV_UNITS`, et contrôle `C10_COHERENCE_PONDERATION` vérifiant
     simultanément `all_weighted` et `local`).
Version 48 : Logit EDP incrémental par sous-flottes (vélo + EDPM), confort RD 20 spatialisé & audit actif (base V47 Rév. 1) :
  1. Passage d'un logit absolu à vitesse hybride unique (qui imposait `lambda[0] = 0` et dont le recalage après lecture
     CLI annulait tout effet de `--part-trottinette` et `--theta-edp`) à un LOGIT INCRÉMENTAL (pivot-point vs S0) par
     mélange des deux sous-flottes réelles : vélo `(1 - W_TROTT)` à 13,5 km/h (portée 3->6 km) et trottinette électrique
     personnelle `W_TROTT` à 18,0 km/h (portée 4->8 km, escomptée par `PHI_CAR = 0,71` pour le biais propriétaires 6t),
     évitant le biais d'agrégation de Jensen. En `S0` pur (`K_eff = K_0`), la bascule additionnelle vaut naturellement
     `0,0 %` par l'équation physique ; le calage d'amplitude `lambda` est ancré au point nominal de référence
     (`THETA_EDP_REF = 0.80`, `EDPM_W_TROTT_REF = 0.45`, avec `lambda[0] = lambda[1]`), préservant une continuité à
     0,0 % d'écart avec les cibles v46/v47 au réglage nominal (`C15`) tout en restituant une vraie sensibilité physique
     aux options CLI `--part-trottinette` et `--theta-edp` ;
  2. Spatialisation sur le seul corridor RD 20 du gain de confort cyclable `K_EDP_REP_BIKE` (0.93) via l'affinité
     géométrique de chaque paire OD `r_aff` (`K_eff = K_sc * (1 - (1 - K_rep) * r_aff)` en Python comme en JS) :
     supprime toute fuite artificielle hors bassin sur les paires éloignées de l'avenue de la République (`r_aff = 0`)
     et rend enfin actif l'effet piste cyclable bidirectionnelle dès `S0 + RD 20` sur les paires du corridor ;
  3. Combinaison véritablement multiplicative `(1 - s * push_TC) * (1 - s * edp_pull)` en Python et dans le moteur JS
     (remplaçant la somme `ms_rate + edp_pull`), alignement entier des distances OD (`int(round(d_m))`) et de l'arrondi
     `1e-6` garantissant une parité Python <-> JavaScript exacte, et restauration du vrai calcul `noshift_ev` (sans
     report EDP, sans push TC et sans évaporation) pour les colonnes CSV `temps_locale_sans_report_s` / `gain_locale_report_s` ;
  4. Contrôle `C14_PARTS_MODALES` évalué sur la captation potentielle M15 du réseau même lorsque `--ligne-15` n'est pas
     activé par défaut en CLI (sécurisant la bascule interactive HTML face à l'ancre DRIEAT GPX 2030 <= 12 %), nettoyage
     du doublon `mean_edp_pull_pk` dans `build_map` (`pair_dist_m` passé explicitement) et mise à jour des compteurs
     documentaires (`20 blocs SRC-01..SRC-20`, bouton `Tout (20)`, `15 invariants C01..C15`).
Version 47 : Logit à coûts généralisés {auto, TC, EDP} + trottinette électrique (EDPM) — la structure du report modal est refondue :
  1. Bascule EDP (vélo + trottinette électrique) pilotée par un logit binaire de coûts généralisés : pour chaque
     paire OD, la part captée par les modes actifs motorisés (EDP) vaut
     `edp_pull = min(ASC_cap, 1/(1+exp(theta*(t_edp_gen - t_car_ref))) * f_edp_dist(d))` avec
     `t_car_ref = d/V_car_ref*60 + acces_auto` (vitesse dense de référence hors congestion, SRC-20) et
     `t_edp_gen = d/V_edp*60 * K_confort[sc] + acces_edp` ; la sensibilité à la distance ÉMERGE du comparateur
     de coûts (fin des tirages uniformes BIKE_PULL_SHIFTS v41-v46) ; l'AMPLITUDE par (scénario, catégorie)
     reste calée sur la v46 : un coefficient lambda (dichotomie à l'exécution, SRC-20) ajuste le pull pour que
     sa moyenne sur les paires OD réelles du run reproduise exactement le tirage v46 x facteur vélo moyen des
     mêmes paires (continuité vérifiée par le contrôle C15) ; K_confort = [1.25, 1.16, 1.08, 1.02] porte la
     FORME (désagrément effort/pluie/sécurité par scénario) ; S0 : lambda = 0 (état actuel identique à la v46) ;
  2. Trottinette électrique (EDPM) intégrée factuellement, SANS excuser une surestimation : l'enquête nationale
     6t/ADEME 2023 (usage PERSONNEL) montre 32 % du dernier trajet sinon fait en voiture (20 % TC, 15 % marche,
     14 % vélo) et une distance moyenne ~4,6-7 km — MAIS l'échantillon est composé de propriétaires (biais de
     sélection), d'où un coefficient d'efficacité de captation auto PHI_CAR = 0.32/0.45 = 0.71 relatif au
     référentiel vélo périurbain ; courbe de portée propre plein 0-4 km -> 0 à 8 km, vitesse effective
     18 km/h (EDPM bridée 25 km/h, ecologie.gouv.fr), poids flotte W_TROTT = 0.45 (ancrage ventes FPMM/SML
     2023-2024 : 678 k EDPM 2023, 615 k vs 565 k VAE 2024) ; la courbe composite
     `f_edp_dist = (1-W_TROTT)*f_velo(3->6 km) + W_TROTT*PHI_CAR*f_trott(4->8 km)` laisse apparaître une queue
     6-8 km réelle mais fortement escomptée (SRC-20) ;
  3. Dissuasion TC (push) séparée de la bascule EDP : le push de congestion n'est PLUS multiplié par le facteur
     de distance vélo (erreur conceptuelle v41-v46 : les trajets dissuadés vont vers le TC ou disparaissent,
     ils ne sont pas une bascule vélo) ; les deux branches se combinent en forme produit
     `(1-shiftable*(push_TC + edp_pull))` avec plafonds séparés (MODAL_SHIFT_MAX pour le push, ASC_cap pour
     l'EDP) ; le bonus vélo RD 20 (REP_BIKE_BUS_PULL, nul en v46) devient un gain de confort K*0.93 (piste 2 sens) ;
  4. Parité JS complète : `edpLogitShare/fEdpDist/computeEdpPairFactors` côté navigateur (payload : 6e élément
     des paires OD = distance à vol d'oiseau en m), liveBonus manuel navigateur conservé en pull scalaire ;
  5. SRC-20 (EDPM/trottinette : enquête 6t/ADEME 2023, baromètre FPMM/SML, réglementation EDPM), SRC-15/SRC-19
     mis à jour, contrôle C15_EDPM_LOGIT (continuité v46, bornes theta/W_TROTT/portée), CLI --theta-edp et
     --part-trottinette, section report modal de `methodologie_calculs.txt` intégralement réécrite.
Version 46 : Report modal fiabilisé face aux études publiques (captations pilotées par Delta-t, évaporation de Cairns, vélo par distance) :
  1. Captations M15 / RD 20 pilotées par le gain de temps : la captation effective devient
     `cap_eff = cap_max * (1 - exp(-k * Delta-t_relatif))` (k = MS_CAP_K = 4.0, calé sur la fourchette Cerema/Gart
     « gain bus 20-30 % -> captation voiture 20-50 % sur le corridor ») ; les plafonds géométriques
     `L15_MAX_CAPTURE` (38/36/14 %) et `REP_CORRIDOR_MAX_CAPTURE` (9/18/22/26 %) ne sont plus des valeurs de base
     mais des asymptotes. Le Delta-t M15 = 30 % * affinité (temps officiels SGP : Fort<->Stade de France ~9 min vs
     ~25-30 min en auto en pointe) ; le Delta-t bus RD 20 = (temps bus mixte S0 pointe - temps couloir)/temps mixte,
     calculé à l'exécution (nouvelle fonction `rep_bus_corridor_time_s()` répliquant exactement la branche couloir de
     `evaluate()`, appliquée aux deux régimes, hypothèse documentée SRC-19). Les captations moyennes pondérées
     M15/RD 20 sont désormais publiées (contrôle C14 vs ancre officielle GPE/DRIEAT GPX 2030 : ~10 % de la
     fréquentation issue de l'auto, +3,4 pts de part TC - borne d'alerte 12 %) ;
  2. Évaporation de Cairns en retrait de demande (plus un faux « report modal ») : suppression du bonus
     `MODAL_SHIFT_RATRUN_SENS` (+0.05 de report) remplacé par un retrait de `EVAP_CAIRNS_RATE` = 17,5 % du trafic
     affecté (fourchette littérature 10-25 %, Cairns/Atkins/Goodwin 2002 : 20-25 % du trafic disparaît après
     réduction de capacité), déclenché au-delà de +15 % d'allongement du transit, montée en charge linéaire jusqu'à
     +50 %, assiette = part du transit passant par les mailles filtrées en S0 (`in_maille_transit`/`tot_transit_steps`),
     appliqué dans `evaluate()` (`(1 - evap_rate)` sur le transit pur, stocké dans `evap_rate`) — les trajets qui
     disparaissent (motifs réprimés, horaires décalés, reports hors zone) ne sont plus comptés comme des bascules
     modales ; contrôle C13 (bornes littérature) ;
  3. Tirage vélo segmenté par distance OD (Héran 2017 : portée moyenne vélo ~2,2 km vs 6,9 km en voiture) :
     les tirages BIKE_PULL_SHIFTS sont pondérés par un facteur 1.0 jusqu'à 3 km, décroissance linéaire jusqu'à 0 à
     6 km (`bike_distance_factor()`, appliqué par paire dans `evaluate()` et côté JS via `od[c][i][5]`), fini le
     report vélo uniforme sur les grandes distances ;
  4. Miroir JS complet (parité Python <-> navigateur) : `captureFactor` dans le moteur JS, `evapRate` calculé après
     la première passe et passé aux réévaluations Wardrop, facteur vélo par destination, captations effectives
     moyennes (`catMeanAffEff`) affichées au manifeste ; nouveau bloc SRC-19 (élasticités/captations : sources
     publiées vs hypothèses), SRC-15 mis à jour, contrôles C13_EVAPORATION_CAIRNS et C14_PARTS_MODALES (audit 14
     contrôles), CLI `--k-captation`, `--l15-gt-gain`, `--evaporation-cairns`, section 5 de
     `methodologie_calculs.txt` réécrite, référence S0 remontée avant les scénarios (elle ancre désormais le
     Delta-t bus RD 20 et `rat_share_s0` avant tout usage).
Version 45 : Verrouillage de cohérence multi-graines HTML/JS, repli cache `--refresh` & symétrie CSV (base V44 Rév. 1) :
  1. Verrou de cohérence `msMatchesBenchCfg` dans `buildStatsHtml()` (carte HTML/JS) : les verdicts et statistiques
     multi-graines pré-calculés en Python (`SIM_NET.multiseed`) ne s'affichent sur les pastilles du « Bilan strict » que
     lorsque les contrôles interactifs de la carte (part de transit, RD 20, variante Parvis, Métro Ligne 15, horaire
     `offpeak`/`peak`/`hpm`/`hps`, mode Wardrop, socle INSEE fixe et absence de règle manuelle) correspondent exactement
     à la configuration `SIM_NET.bench_cfg` simulée sur les N graines. Dès qu'une option est modifiée en direct dans le
     navigateur, les pastilles basculent proprement sur l'évaluation temps réel du run actif (sans jamais afficher un
     verdict multi-graines figé contredisant les chiffres du tableau) ;
  2. Préservation du repli sur `cache_feux_osm.json` même lors d'un `--refresh` en cas de panne/timeout Overpass :
     `recover_osm_traffic_signals()` lit désormais toujours le cache disque existant avant d'évaluer `cache_fresh`
     (`not refresh`), évitant de retomber à 0 feu tricolore si Overpass échoue pendant un rafraîchissement forcé ;
  3. Symétrie complète du mode multi-graines dans `main()` et `evaluate_bilan_verdicts()` : constante explicite
     `BILAN_CI_Z = 1.65`, détection de la référence alignée sur `scenario == "S0 - État actuel"` (afin que `S0 + RD20`
     ou `S0 + Ligne 15` lancé en CLI reçoive bien ses verdicts multi-graines, tant en CSV que sur la carte), statut
     `"reference"` uniforme sur toutes les colonnes `statut_effet_*` de S0 pur, export complet des 3 colonnes multi-graines
     de `sortant` (`ecart_sortant_moy_graines_pct`, `ecart_sortant_std_graines_pct`, `statut_effet_sortant`) et test IC
     sur le seuil bas `< 1,0 km cumulé/h` de `vkm_q` ;
  4. Compteur dynamique `Tout (N)` dans l'onglet Sources JS (`id="src_flt_all"`), correction typographique dans `SRC-17`
     et alignement des en-têtes d'audit sur la v45.
Version 44 : Fiabilisation décisionnelle (verdicts, sources RD 20, reproductibilité) :
  1. Nouveaux blocs de traçabilité `SRC-17` (paramètres d'exploitation RD 20 : apaisement 35 km/h, capacité voie
     conservée x1.03, délais feux x0.78, flux/vitesses bus de la voie dédiée — tous classés HYPOTHESE_MODELE, les
     études de faisabilité officielles étant en ligne mais non intégrées au dossier) et `SRC-18` (comptage
     directionnel officiel d'octobre 2022 : 4 850 véh/j vers la Mairie + 7 050 véh/j vers les Quatre-Chemins =
     11 900 véh/j, dont 59 % sur le sens conservé — CR réunion publique du 25/03/2025, p. 7), intégrés au registre
     `registre_sources_transparence.csv`, à l'onglet Sources de la carte et à `methodologie_calculs.txt` ;
  2. Contrôle `C07_REPERES_CD93_RD20` aligné sur la source officielle : seuil bus relevé de 500 à 600 passages/j
     (le bilan CD93 p. 7 dit « plus de 600 passages par jour »), comparaison de l'équivalent journalier simulé à la
     fourchette 10 000-15 000 véh/j et à l'ancre du comptage 2022 ; un WARN signale désormais honnêtement la
     sous-calibration au lieu de la masquer derrière un seuil plus indulgent que sa source ;
  3. Verdicts du bilan strict « significativité-aware » : fonction `evaluate_bilan_verdicts()` qui consomme les
     réplicats multi-graines (`--graines N >= 2`) et prononce OK / NON / INSIG. — un effet non distinguable du
     bruit d'échantillonnage OD est déclaré non concluant (INSIG.) au lieu d'un OK/NON non fondé ; CSV, console et
     `bilan_global_ok` enrichis des statuts d'effet par critère ;
  4. Cache disque des feux tricolores OSM (`cache_feux_osm.json`, TTL 30 jours, `--refresh` pour forcer) : plus de
     re-téléchargement silencieux à chaque run — reproductibilité garantie, repli sur cache explicite si Overpass
     est indisponible ;
  5. Correction des aides CLI obsolètes (`--poids-hierarchie` 0.22, `--vagues-s2` 4, `--echelle-demande` 72.0,
     `--part-max-habitants` 0.16 — les défauts réels, pas les anciennes valeurs).
  Rév. 1 (après revue croisée indépendante — correctifs) :
  6. CORRECTIF STATISTIQUE MAJEUR sur `evaluate_bilan_verdicts()` : le test porte désormais sur la position de
     l'INTERVALLE DE CONFIANCE (µ ± 1,65·SE) PAR RAPPORT AU SEUIL de chaque critère (test unilatéral de
     non-infériorité), et non plus par rapport à zéro. La première mouture verrouillait mathématiquement les
     meilleurs scénarios sur « INSIG. » : un effet proche de 0 % (habitants préservés, ex. +0,1 % ± 0,4 % contre
     un plafond « interne <= +1,5 % ») était classé « bruit » par le test à seuil d'amplitude de 1 % et rendait
     INSIG. permanent, même avec 1 000 graines et variance nulle. Désormais : OK si tout l'IC est sous le plafond,
     NON si la dégradation est avérée, INSIG. uniquement si l'IC chevauche le seuil (cas où augmenter --graines
     réduit réellement SE). La métrique `sort`, oubliée dans `sigs_row`, est incluse ; les colonnes
     `statut_effet_*` du CSV passent des statuts « significatif/bruit » aux verdicts OK/NON/INSIG. contre seuil ;
  7. Cache feux OSM réellement branché : la première mouture ne lisait le cache qu'en repli d'échec réseau
     (TTL = code mort) et re-téléchargeait donc Overpass à chaque run. Désormais : cache frais (<= 30 j, même
     emprise) => aucune requête réseau, reproductibilité par défaut ; requête seulement sur --refresh, cache
     absent/expiré ou emprise modifiée ; repli explicite sur cache (même expiré) en cas d'échec ;
  8. Amplitude d'exploitation bus RD 20 recalée à ~19 h (service urbain standard ~5h30-0h30, hors Noctilien)
     au lieu des 16 h implicites : estimation ~612 passages/j (l'ancienne formule donnait 528 et déclenchait un
     WARN systématique -12 % alors que l'offre de pointe, 24 bus/h, était correcte) ; hypothèse documentée
     (REP_BUS_SPAN_H, SRC-17) et détaillée dans le message de C07 ;
  9. SRC-18 requalifié physiquement : le sens conservé porte DÉJÀ aujourd'hui ses 7 050 véh/j — le ratio 59/41
     fonde le choix du sens conservé (flux majoritaire), il ne crée pas de charge additionnelle « ~1,19 vs
     demi-chaussée » (formulation retirée) ; l'enjeu porte sur la destination des 4 850 véh/j du sens supprimé.
     SRC-17 : « aucune étude publiée » corrigé (les études de faisabilité officielles sont en ligne selon le
     bilan p. 29, mais non intégrées au dossier et sans paramètres microscopiques) ;
 10. Synchronisation HTML/JS : bouton de l'onglet Sources « Tout (18) » (au lieu de 16 en dur) et pastilles du
     bilan strict à 3 états (OK vert / NON rouge / INSIG. ambre) alimentées par les verdicts multi-graines
     embarqués, avec source du verdict affichée (multi-graines vs run direct).
Version 43 : Lisibilité sans jargon du bilan trafic (`km cumulés/h`) & transparence intégrale des sources / hypothèses :
  1. Réécriture claire et sans ambiguïté du bloc « Bilan du trafic auto vs état actuel (S0) » sur la carte HTML,
     dans la console et dans `resultats_scenarios.csv` : suppression de la notation ambiguë `véh·km/h` et de « véhicules
     perdus » au profit de formulations explicites (`Report modal`, `Trafic dans Aubervilliers`, `Activité sur voirie
     urbaine : km cumulés/h`, `~X véh. présents en même temps`, `Desserte locale (base INSEE fixe)`, `Transit dans les
     rues de quartier : km cumulés/h`) et renommage explicite des colonnes CSV (`km_cumules_voirie_urbaine_h`,
     `vehicules_simultanes_urbain_est`, `transit_quartiers_km_cumules_h`, `vehicules_reportes_hors_auto_pct`,
     `vehicules_en_moins_commune_pct`) ;
  2. Registre exhaustif de traçabilité `build_sources_transparency_registry()` exporté automatiquement dans
     `registre_sources_transparence.csv` et intégré dans `methodologie_calculs.txt` : chaque donnée, formule et constante
     du modèle (16 blocs `SRC-01` à `SRC-16`) est classée selon 3 statuts épistémiques stricts (`OFFICIEL_OBSERVE`,
     `SCRAPE_GEOSPATIAL`, `HYPOTHESE_MODELE`) avec sa référence exacte (tableaux INSEE RP2023/FLORES/SIDE/BPE, ONISR BAAC,
     pages du bilan CD93 RD 20 2025, SGP Ligne 15 Est, littérature scientifique BPR 1964 / Wardrop 1952 / Little 1961 /
     Powell & Sheffi 1982 / Braess 1968 / Cerema), ses valeurs numériques et ses limites connues ;
  3. Nouvel onglet interactif « Sources » (4e onglet du panneau HTML) filtrable par statut + micro-références de sources
     sous chaque bloc des onglets Scénarios / Frontières / Accidents + traçabilité OSM par tronçon dans la Fiche rue
     (origine du `maxspeed`, du nombre de voies `lanes` et des lignes `route=bus`) ;
  4. Alignement mathématique 100 % identique Python <-> JavaScript sur la répartition locale INSEE (`ACT T4`), les
     modulations horaires `HPM`/`HPS` et la part incompressible d'utilitaires/poids lourds (`FREIGHT_INCOMPRESSIBLE_SHARE`),
     plus contrôle automatique `C12_TRACABILITE_SOURCES` dans `audit_qualite_donnees.txt`.
Version 42 : Fiabilisation géométrique des portes frontières (anti-couture ±28 m, appariement aller/retour 165 m, héritage de nom & flux simulés) :
  1. Filtre anti-couture / anti-zigzag en Lambert-93 (±28 m) dans `compute_borders()` : élimine les triples ou
     quadruples comptages d'un boulevard qui serpente le long de la limite communale (ex. Avenue Jean Jaurès RN2 entre
     Aubervilliers et Pantin, qui grimpait artificiellement à ~54,0 k véh/j sortants) en vérifiant par marche amont/aval
     sur le graphe que l'arête relie l'extérieur franc (> 28 m hors commune) à l'intérieur franc (> 28 m dans Aubervilliers) ;
  2. Héritage automatique du nom d'axe sur les anneaux de giratoires et bretelles OSM non nommés (`_infer_border_edge_name`) :
     rattache la chaussée entrante d'une porte complexe (ex. Place Auguste Baron / Porte de la Villette, Porte d'Aubervilliers)
     au nom de l'artère principale qu'elle prolonge au lieu de la perdre sous `(sans nom)` ;
  3. Regroupement par « Porte géographique » (`_merge_borders`, rayon 165 m à réseau homogène hors mélange A86/urbain) :
     apparie systématiquement les chaussées séparées aller et retour d'un même échangeur/boulevard afin d'éliminer les
     faux « ~0 entrant / ~54 k sortant » causés par un terre-plein central > 80 m ou un changement d'odonyme à la frontière ;
  4. Calcul dynamique des débits horaires simulés aux portes (`sim_in_h` / `sim_out_h` recalculés en direct en Python et
     dans le navigateur selon le scénario S0..S3, l'horaire HPM/HPS, la RD 20 et la Ligne 15) + contrôle `C11_EQUILIBRE_PORTES`
     dans `audit_qualite_donnees.txt` vérifiant l'absence de porte structurante déséquilibrée.
Version 41 : Intégration du Dossier complet INSEE (RP2023 / FLORES / SIDE / BPE) & fiabilisation du scraping OSM / BAAC :
  1. Référentiel INSEE exact d'Aubervilliers (93001) : 88 365 hab. (15 341,1 hab./km²), 35 359 résidences principales
     (35 923 ménages FAM T1, 90,3 % appartements), 14 766 ménages motorisés (41,8 % : 12 603 à 1 VP, 2 163 à 2 VP+),
     12 944 emplacements de stationnement réservés (36,6 % -> ~4 309 VP résidentes sans place dédiée), 36 861 emplois
     (38 343 salariés FLORES fin 2024 ; 8 688 établissements actifs DEN T4 dont 50,4 % commerce/transports et 9,7 % BTP),
     navettes ACT T4 (8 982 internes = 24,7 %, 27 368 sortants = 75,3 %, 27 879 entrants), et parts modales ACT G2
     (60,7 % TC, 21,6 % voiture/fourgonnette, 7,9 % marche, 5,0 % vélo, 2,4 % deux-roues motorisé, 2,3 % sans déplacement) ;
  2. Répartition des flux locaux calibrée sur la structure INSEE selon la période (HPM : sorties 45 %, entrants 43 %,
     interne 12 % ; HPS : entrants 46 %, sortants 38 %, interne 16 % ; hors pointe : interne majoritaire 46 %,
     sortant 27 %, entrant 27 %) + part incompressible de VUL/PL (~18 % en UVP) non reportable sur vélo/M15 ;
  3. Scraping Overpass réel des relations `route=bus` sur Aubervilliers (`fetch_ratp_bus_routes`) avec mise en cache
     dans `cache_reseau_aubervilliers_v4.pkl`, protection anti-coupure dans S1/S2 et affichage des lignes de bus dans la
     fiche rue ;
  4. Durcissement de `DRIVE_FILTER` (exclusion `access~private|no|customers|delivery` et `motor_vehicle~private|no`),
     rattrapage spatial des feux tricolores OSM (`<= 28 m`) avant simplification du graphe, forçage du Boulevard
     Périphérique à 50 km/h, recalage de la gare L15 Stade de France (`lon=2.3585`) et séparation des horizons 2027/2031 ;
  5. Dépollution autoroutière des accidents BAAC (séparation voirie urbaine vs `motorway`/`trunk`), cache annuel incrémental
     et distance à l'enceinte géométrique réelle des parcs/écoles (`<= 100 m`) + contrôle BPE 2025 (39 écoles, 10 collèges, 6 lycées).
Version 40 : Révision globale de qualité, d'intégrité mathématique et de cohérence des données (Python <-> JS <-> CSV) :
  1. Câblage complet du socle local fixe (`--socle-local-fixe` + case interactive sur la carte HTML) : maintient
     effectivement constant le volume absolu des déplacements d'habitants/actifs locaux (calé sur INSEE RP2023 :
     88 365 hab., 35 923 ménages, 36 873 emplois, ~22 % de part modale auto domicile-travail) lorsque le curseur
     de transit varie entre 5 % et 95 %, éliminant tout effet « vase communicant » ;
  2. Séparation opérationnelle des régimes horaires `hors_pointe`, `heure_de_pointe` (symétrique), `hpm` (Pointe Matin :
     sorties habitants x1,25, entrées emplois x1,15, transit dominant vers Paris/Sud-Ouest +28 %) et `hps` (Pointe Soir :
     retours habitants entrants x1,25, départs emplois x0,85, retours transit depuis Paris/Quatre-Chemins +28 %),
     en CLI (`--periode-pointe`) comme en direct sur la carte HTML ;
  3. Unification stricte des périmètres physiques entre Python et JavaScript : flag dédié `motorway` (bit 2048,
     indépendant de `spd0` et de `trunk`), nœuds intérieurs exacts (bit 4096), loi de Little exacte en fin d'équilibre
     MSA (`stock_veh_urbain_est = sum(q_urb * t_final) / 3600` au lieu de la moyenne des `t_k` intermédiaires), cohérence
     du filtre A86 / >= 200 m sur `vehicules_commune_h`, `transit_commune` et `transit_bypass_pct`, et séparation dans
     l'onglet Frontières entre voirie urbaine et autoroute A86 dénivelée ;
  4. Contrôle automatique de qualité et de cohérence des données (`run_data_quality_audit` -> `audit_qualite_donnees.txt`
     + affichage console et badge HTML) vérifiant 10 invariants physiques et comptables (conservation des flux, loi de
     Little, cohérence RD 20 vs repères CD93 10-15k véh/j & >600 bus/j, non-dilution interne, parité Python/JS sur 6 métriques).
Version 39 : Enrichissement par données publiques (INSEE RP2023, CD93 RD20, OpenData Paris / A86) & découplage local/transit :
  1. Socle local adossé aux données publiques INSEE (RP2023 Aubervilliers : 88 365 habitants, 35 923 ménages,
     36 873 emplois au lieu de travail, motorisation calibrée ~38 % / ~15 000 voitures résidentes) : découple
     la demande locale/habitants du curseur de transit (`--socle-local-fixe` activable / désactivable) afin
     d'éviter l'effet « vase communicant » lorsque la part de transit varie ;
  2. Distinction stricte entre voirie urbaine communale (`vehicules_commune_h`, excluant l'autoroute A86 et
     les effleurements marginaux < 200 m) et trafic autoroutier / régional (`vehicules_reseau_h`), avec ajout des
     indicateurs `veh_km_urbain_h` et `stock_veh_urbain_est` ;
  3. Pré-remplissage / fusion automatique des repères publics vérifiés (CD93 RD 20 avenue de la République :
     10 000 à 15 000 véh/j et > 600 bus/j ; capteurs permanents OpenData Paris aux portes Sud lorsqu'un fichier
     `comptages_frontieres.csv` est fourni) sans jamais maquiller des estimations en comptages mesurés ;
  4. Séparation explicite HPM (pointe matin) / HPS (pointe soir) sur la carte HTML et dans les sorties, plus
     documentation méthodologique mise à jour avec les sources publiques INSEE / CD93 / OpenData Paris / BAAC.
Version 38 : Robustesse multi-graines, verrou de Wardrop symétrique, critères durcis, calibration continue & parité Python/JS :
  1. Mode multi-graines (--graines N, ex. --graines 5) : évalue les aménagements figés (S0..S3) sur N tirages OD
     indépendants appariés graine par graine, calcule moyenne ± écart-type (et IC 95 %) dans le CSV, la console et la carte,
     et distingue les effets statistiquement significatifs du simple bruit d'échantillonnage ;
  2. Équilibre élastique de Wardrop 100 % SYMÉTRIQUE sur les 4 catégories de flux (--wardrop symetrique|transit|off +
     sélecteur interactif sur la carte HTML) pour éliminer tout biais asymétrique entre transit et habitants ;
  3. Critères du bilan « OK / NON » durcis et sans dilution : seuils significatifs sur le transit (traversée intra-muros
     >= +2 %, véhicules Aubervilliers <= -2 % ou contournement >= +3 pts), sur les quartiers (<= -15 % de véh.km/h) et
     vérification séparée des trajets internes habitants (<= +1,5 %) sans dilution dans les échanges extérieurs ;
  4. Import frontières tolérant au format Excel FR (virgules décimales, espaces milliers), appariement prioritaire par
     porte_id (P01..Pnn), déduplication propre et calibration continue par ratio observé/estimé pondéré par la couverture
     (zéro saut brutal d'échelle dès la 1re porte mesurée) ;
  5. Vérification automatique de parité Python <-> JavaScript affichée en direct dans la carte HTML + correction de
     --autotest-parite (prise en compte complète de rep_info / brins virtuels Ferragus sur S0 et S2).
Version 37 : intégration documentaire du bilan CD93 RD20 et sécurisation des doublons de comptage :
  - documente les choix RD20 à partir du bilan de concertation 2025 (pages 6-14, 29-41) ;
  - n'additionne pas des observations de frontière dont la période et l'indépendance ne sont pas établies ;
  - conserve le projet RD20 comme variante activable, sans le présenter comme aménagement déjà réalisé.
Version 36 : fiabilisation de l'import des données de frontières :
  - ne compte comme « comptage réel » qu'une valeur numérique non vide dans entrant_vpj / sortant_vpj ;
  - ignore les lignes d'estimation seules pour la calibration de la demande (évite de calibrer le modèle sur ses propres estimations) ;
  - agrège les mesures réellement renseignées lorsqu'elles sont rattachées au même point de franchissement ;
  - recherche aussi le fichier portes_frontieres_reference.csv (export de référence fourni) si comptages_frontieres.csv est absent ;
  - affiche le nombre de points mesurés et rappelle que les estimations ne sont pas des comptages.
Version 35 : accélération des calculs (sans modifier la physique du modèle) :
  - les plus courts chemins de l'équilibre MSA sont calculés par scipy.sparse.csgraph (Dijkstra sur matrice creuse,
    toutes les origines d'une catégorie en un seul appel) au lieu de networkx origine par origine (~90 % du temps de calcul) ;
  - option --chemins-nx : retour au moteur networkx d'origine ;
  - option --autotest-parite : compare les deux moteurs sur S0 (temps, charges, durée) et s'arrête.
Version 34 : Audit de cohérence physique, équilibre élastique de Wardrop & lisibilité décisionnelle :
  1. Équilibre offre-demande auto-cohérent sur le transit pur : l'offre cyclable locale (DSC S1, filtres S2, 20 km/h S3)
     ne s'applique plus d'office au transit régional extérieur, l'évaporation des raccourcis est pondérée par leur part
     réelle en mailles, le cisaillement latéral ne compte plus deux fois la mise à sens unique, et un amortissement
     analytique de Wardrop empêche tout sur-report endogène d'accélérer artificiellement le transit sous S0 (hors L15) ;
  2. Séparation stricte entre les voitures de transit qui CONTOURNENT désormais Aubervilliers (% détourné sur A1/Périph.)
     et le temps intra-communal des voitures qui persistent à traverser Aubervilliers (temps_transit_commune_s non dilué) ;
  3. Cinématique urbaine réaliste des BUS sur la RD 20 (vitesse commerciale inter-arrêts plafonnée à 25,5 km/h + congestion
     et feux en trafic mixte S0 vs 30 km/h en couloir réservé à contre-sens + priorité feux : gain bus cohérent hors pointe
     comme en pointe) ;
  4. Hiérarchie d'échelle réaliste RD 20 (bassin resserré ~900-1150 m sans bonus global ville entière) vs Métro Ligne 15,
     et sécurisation topologique du parvis Mairie (coupé uniquement au NO de la rue Ferragus, avec ouverture garantie du
     sens de report Victor Hugo -> Ferragus -> République) ;
  5. Convergence MSA triangulaire 2/(k+2) (poids du tir à vide initial réduit de 10 % à 1,8 %), ciblage S1/S2/S3 strictement
     borné aux tronçons intérieurs à Aubervilliers et répartition équilibrée des filtres S2 entre les mailles Est-Canal ;
  6. Tableau de bord HTML clarifié (ligne Synthèse Habitants/Local, badge « dissuadé » sur le transit ralenti, bilan direct
     des 3 critères d'objectif, détail report modal vs contournement, export/import CSV complet incluant calm20).
Version 33 : Projet départemental RD 20 « Avenue de la République » fidèle à la concertation CD93 / Ville d'Aubervilliers :
  - double sens maintenu pour les BUS uniquement : 1 voie de circulation générale apaisée (Mairie -> Quatre-Chemins, 35 km/h,
    1 seule file sans sur-capacité artificielle) + 1 voie réservée aux BUS à contre-sens (Quatre-Chemins -> Mairie, ~48 UVP/h
    en pointe / 28 UVP/h hors pointe maintenus dans les conflits de carrefours, gain de temps commercial bus calculé en direct)
    + 1 piste cyclable large à double sens séparée rive sud-ouest (numéros pairs, Métro Mairie <-> Métro Quatre-Chemins) ;
  - décongestion réaliste du carrefour Avenue Victor Hugo / Mairie (suppression du flux automobile entrant depuis 4-Chemins,
    sauf bus) et captation modale spatialisée sur le corridor NO-SE (plus forte dans le sens 4-Chemins -> Mairie où le bus en
    site propre et le vélo remplacent le sens coupé aux voitures) ;
  - sous-option interactive « Variante étude de pôle Gare M15 : piétonniser le parvis devant la Mairie (report via rue Ferragus
    vers av. Victor Hugo, maintien bus/vélos) » issue des études techniques départementales.
Version 32 : Superblocks proportionnés sur tout l'Est du Canal + variation visuelle taille/opacité + guide complet des options :
  - refonte géométrique (Lambert-93, EPSG:2154) des Mailles apaisées / Superblocks : prise en compte de 100 % du territoire
    communal situé à l'Est du Canal Saint-Denis (du Quai Lucien Lefranc / Quai Gambetta jusqu'au Fort d'Aubervilliers,
    La Maladrerie, Quatre-Chemins, Crèvecœur et Landy-Est), découpé par les axes structurants et collecteurs en mailles
    proportionnées (~15 à 34 ha, échelle Superilles ~400-550 m, sans méga-polygone ni résidus de terre-pleins) ;
  - couche « Variation du trafic vs état actuel (S0) » à hiérarchie visuelle progressive : plus l'écart |Δq| est fort,
    plus le trait grossit (jusqu'à 11,5 px) et devient opaque (96 %) au premier plan ; plus la variation est faible,
    plus le trait s'affine (1,2 px) et devient transparent (10 %) ;
  - ajout dans l'onglet Scénarios d'une légende visuelle graduée et d'un guide explicatif complet détaillant le contexte
    urbain et les formules de calcul de chacune des options et couches utilisées.
Version 31 : option « Avenue de la République en sens unique (Mairie -> 4-Chemins) » + bilan % de véhicules perdus vs S0 :
  - case interactive sur la carte (et option CLI --republique-sens-unique) passant toute l'Avenue de la République
    d'Aubervilliers en sens unique de la Mairie (NO) vers Quatre-Chemins (SE), bloquant la remontée diagonale du transit
    depuis Pantin / RN2 tout en libérant un corridor bus & vélos ;
  - affichage direct (carte HTML, console et CSV) de la variation en % du nombre de véhicules perdus par rapport à S0 :
    1) véhicules évaporés / reportés hors voiture sur l'ensemble du réseau (% et véh/h),
    2) véhicules en moins dans Aubervilliers (report modal + transit détourné hors de la commune, % et véh/h) ;
  - assouplissement du plafond bidirectionnel LOCAL_MAX_SHARE (0.16, déblocable si le transit domine fortement) pour
    éviter de figer les vrais raccourcis de mailles tout en protégeant les rues des habitants.
Version 30 : protection de la desserte riveraine (le plan doit profiter aux habitants, pas au transit) :
  - le choix des sens uniques, filtres et zones 20 km/h compare désormais la part des trajets de TRANSIT et la part des
    trajets d'HABITANTS (internes + échanges) qui empruntent chaque rue, à nombre de trajets égal (v29 comparait des
    flux pondérés par la demande : 80 % de transit contre 7 % d'interne, donc la desserte locale pesait ~11 fois moins) ;
  - une rue empruntée par plus de LOCAL_MAX_SHARE des trajets d'habitants n'est jamais modifiée ;
  - nouveaux indicateurs : temps de transit DANS la commune (et non porte-à-porte), trafic de transit dans les rues de
    quartier (véh.km/h), et un bilan « objectif » (transit pénalisé / quartiers apaisés / habitants préservés).
Version 29 : physique des bouchons calibrée + report cyclable (DSC / filtres) + option Métro Ligne 15 :
  1. ciblage complet des raccourcis de mailles (residential, unclassified ET tertiary traversants hors bus) ;
  2. S1 par vagues anti-transit + tête-bêche (jamais de « tube » dans le sens du transit) + double-sens cyclable ;
  3. S3 ciblé sur le transit résiduel post-S2 et les abords d'écoles/parcs (préserve la desserte riveraine à 30 km/h) ;
  4. report modal couplant l'effet d'offre cyclable (DSC en S1, perméabilité filtrée en S2, zone 20 en S3)
     et l'élasticité au temps / à la coupure des raccourcis (sans zone morte de 5 %) ;
  5. option interactive « Métro Ligne 15 (Grand Paris Express) » captant à la source les flux Est-Ouest
     de banlieue à banlieue (entrées/sorties & transit : Pleyel - Stade de France/Landy - Mairie - Fort),
     délestant directement les axes transversaux comme la Rue du Landy.

Sorties :
  - resultats_scenarios.csv
  - carte_comparative.html
  - portes_frontieres.csv
  - amenagements_manuels.csv (modèle créé automatiquement s'il est absent)
  - methodologie_calculs.txt (documentation transparente auto-générée des paramètres et formules)
  - audit_qualite_donnees.txt (contrôle automatique de 15 invariants physiques, comptables et épistémiques)
  - registre_sources_transparence.csv (matrice complète distinguant données officielles, scraping et hypothèses)
"""
import argparse
import csv
import heapq
import html
import io
import json
import math
import os
import pickle
import random
import re
import sys
import tempfile
import unicodedata
import time
import zipfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import folium
import geopandas as gpd
import networkx as nx
import numpy as np
import osmnx as ox
import pandas as pd
import requests
import shapely
from shapely import wkt
from shapely.geometry import LineString, MultiLineString, MultiPolygon, Point, Polygon, mapping
from shapely.ops import unary_union
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra as _sp_dijkstra

SEED = 42
# Clé domicile-travail INSEE RP2023 (ACT T4 / EMP T5 : 64 229 navettes = 27 368 sortants + 27 879 entrants + 8 982 internes) :
INSEE_NAVETTES_SPLIT = {
    "echange_sortant": 0.305,   # v57 : actifs qui se déplacent EN VOITURE (INSEE MOBPRO RP2023, TRANS=5) : 5 602 sortants,
    "echange_entrant": 0.578,   #       10 599 entrants, 2 148 internes = 18 349 (la v56 utilisait la clé tous modes confondus)
    "interne": 0.117,
}
# Clé des motifs secondaires locaux en pointe (tournées VUL/gros DEN T4, accompagnement scolaire FOR T1, achats/visiteurs) :
LOCAL_SECONDARY_SPLIT = {
    "echange_sortant": 0.280,
    "echange_entrant": 0.380,
    "interne": 0.340,
}
LOCAL_NAVETTES_EQUIV_UNITS = 25.2  # v57 : 20,0 x (18 349 / 1,05) / 13 853, volume voiture réel ; Socle strict navettes domicile-travail INSEE (~3 456 véh/h en pointe)
# v80 : part de la journée qui passe à l'heure de pointe, lue dans reglages_note.csv (ligne part_pointe), avec sa source. 0,085 sans source jusqu'à la v79.
def _lire_part_pointe():
    if os.environ.get("PART_POINTE"):   # essais de sensibilité seulement
        return float(os.environ["PART_POINTE"])
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reglages_note.csv"), encoding="utf-8-sig") as _f:
        return next(float(_l["valeur"].replace(",", ".")) for _l in csv.DictReader(_f, delimiter=";") if _l["reglage"] == "part_pointe")
K_PEAK_TO_DAILY = _lire_part_pointe()
assert 0.03 < K_PEAK_TO_DAILY < 0.15, "part_pointe hors limites"
TRAJETS_LOCAUX_JOUR = 98400        # v62 : 41 500 sortants + 41 500 entrants + 15 400 internes, en voiture, par jour
LOCAL_ALL_PURPOSES_MULT = round(TRAJETS_LOCAUX_JOUR * K_PEAK_TO_DAILY / (25.2 * 172.8), 4)     # v80 : suit la part de l'heure de pointe (1,92 avec 8,5 %) ; v51 : multiplicateur tous-motifs en pointe (+38 % : VUL/livraisons, école, achats — SRC-21)
INSEE_LOCAL_SPLIT = {
    "echange_sortant": 0.2981,
    "echange_entrant": 0.5235,
    "interne": 0.1784,
}
TRANSIT_EQUIV_UNITS_PRIOR = 68.0   # A priori régional ajusté (les 7,6 u. de motifs secondaires locaux ayant rejoint le socle local)
TRANSIT_EQUIV_UNITS = 68.0         # Unités de transit extérieur actives (calibrées sur sections observées hors hold-out)
CAL_U_MIN = 32.0                   # v52 : borne basse du calage WLS du transit (unités)
CAL_U_MAX = 125.0                  # v52 : borne haute du calage WLS du transit (unités)
GEH_CALAGE_MAX = 15.0              # v52 : seuil d'acceptation du GEH sur les sections de calage (audit V06)
LOCAL_STRUCT_BONUS = 1.0           # v52 : bonus de spatialisation du socle local vers les axes structurants (SRC-22, --spatialisation-locale) ;
                                   # 1.0 = poids minimal efficace : A/B mesuré (5 graines) -> plateau saturé dès 0.5, axe RD 20 insensible
LOCAL_STRUCT_OVERSAMPLE = 4        # v52 : taille du pool de candidats locaux = N_PAIRS_PER_CAT x ce facteur
CAPILLARY_IRRIGATION_SHARE = 0.42  # v54 : fraction du flux interne portée par le maillage capillaire couvrant 100 % des rues (SRC-23, total local invariant)
CAPILLARY_CACHE = {}               # v54 : cache topologique du maillage capillaire (réutilisé à coût nul sur les graines 2..N)
SPATIALISATION_STATS = {}          # v52 : statistiques de la dernière spatialisation (par catégorie de flux local)
USE_MOBPRO_OD = True               # v55 : orientation directionnelle des portes d'échange via INSEE MOBPRO RP2023 (SRC-24)
USE_IRIS_OD = True                 # v55 : pondération infra-communale des nœuds G0 via IRIS + carreaux 200 m (SRC-25)
USE_TURN_RESTRICTIONS = True       # v55 : prise en compte des interdictions/obligations de tourner OSM (SRC-26)
MOBPRO_STATE = {}                  # v55 : état actif de la distribution directionnelle MOBPRO 93001
IRIS_GRID_STATE = {}               # v55 : état actif des contours IRIS et carreaux 200 m d'Aubervilliers
TURN_BANS_STATS = {}               # v55 : statistiques des restrictions de virage OSM rattachées au graphe
MOBPRO_URL_2023 = "https://www.insee.fr/fr/statistiques/fichier/8998300/base-flux-mobilite-domicile-lieu-travail-2023_csv.zip"
ODS_IRIS_URL = "https://public.opendatasoft.com/api/explore/v2.1/catalog/datasets/georef-france-iris-millesime/records"
ODS_GRID200_URL = "https://public.opendatasoft.com/api/explore/v2.1/catalog/datasets/demographyref-france-donnees-carroyees-200m/records"
AUBER_CENTER = (48.9135, 2.3832)
SECTOR_NAMES_8 = ("E", "NE", "N", "NO", "O", "SO", "S", "SE")
KNOWN_COMMUNE_COORDS = {
    "75056": (48.8566, 2.3522),
    "75101": (48.8626, 2.3364), "75102": (48.8682, 2.3428), "75103": (48.8630, 2.3600),
    "75104": (48.8543, 2.3576), "75105": (48.8448, 2.3507), "75106": (48.8499, 2.3323),
    "75107": (48.8561, 2.3126), "75108": (48.8727, 2.3126), "75109": (48.8772, 2.3374),
    "75110": (48.8761, 2.3607), "75111": (48.8591, 2.3787), "75112": (48.8396, 2.3958),
    "75113": (48.8284, 2.3622), "75114": (48.8296, 2.3271), "75115": (48.8408, 2.2936),
    "75116": (48.8604, 2.2683), "75117": (48.8873, 2.3075), "75118": (48.8925, 2.3444),
    "75119": (48.8868, 2.3847), "75120": (48.8634, 2.4011),
    "93066": (48.9356, 2.3539), "93055": (48.8966, 2.4017), "93027": (48.9322, 2.3967),
    "93008": (48.9065, 2.4457), "93070": (48.9067, 2.3333), "93007": (48.9386, 2.4631),
    "93013": (48.9353, 2.4256), "93072": (48.9553, 2.3822), "93048": (48.8638, 2.4485),
    "93006": (48.8692, 2.4181), "93061": (48.8833, 2.4039), "93045": (48.8803, 2.4169),
    "93005": (48.9536, 2.4936), "93073": (48.9800, 2.5590), "93078": (48.9636, 2.5367),
    "92024": (48.9044, 2.3064), "92036": (48.9333, 2.2944), "92044": (48.8932, 2.2879),
    "92050": (48.8924, 2.2153), "92062": (48.8842, 2.2396), "92026": (48.8967, 2.2567),
    "95527": (49.0036, 2.5172),
}
FLOW_SHARES = {
    "transit_pur": 0.7113,
    "echange_sortant": 0.1114,
    "echange_entrant": 0.1210,
    "interne": 0.0563,
}

# Priorisation hiérarchique du transit (pénalité relative sur les voies non structurantes pour le transit pur) :
# 0.0 = aucun biais hiérarchique (temps de parcours pur) ; >0 = favorise les grands axes / A1 pour le transit
HIERARCHY_REDIRECTION_WEIGHT = 0.22
HWY_REDIRECTION_PENALTY = {
    "motorway": 0.00,
    "trunk": 0.03,
    "primary": 0.08,
    "secondary": 0.15,
    "tertiary": 0.40,
    "unclassified": 0.70,
    "residential": 1.05,
    "living_street": 1.40,
}

N_PAIRS_PER_CAT = 200      # paires OD échantillonnées par catégorie (stabilité statistique renforcée)
N_FILTERS = 12             # nombre de filtres modaux
APAISE_KMH = 20
PEAK_DEMAND_FACTOR = 2.4
OFFPEAK_DEMAND_FACTOR = 2.1     # v69 : une heure de journée (11 h à 15 h), réglée sur les horaires de bus ; 1,15 valait une heure moyenne, nuit comprise
# v69 : files d'attente aux feux. Réglage lu dans un fichier, pour pouvoir le remplacer par d'autres mesures de vitesse.
RETARDS_69_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "retards_rues_80.json")
def _charger_retards_69():
    if not os.path.exists(RETARDS_69_PATH):
        return {"parametres": {"file_kappa_axe": 1.0, "file_perte_max": 0.8, "file_m_par_voiture": 6.5, "file_x_max": 3.0, "file_retard_max_s": 600.0, "file_periode_h": 1.0}, "troncons": {}}
    with open(RETARDS_69_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
RETARDS_69 = _charger_retards_69()
def retard_69(u, v):
    """[secondes de retard par véhicule et par heure de débit, facteur de capacité du feu] d'un tronçon orienté."""
    return RETARDS_69["troncons"].get(f"{int(u)}_{int(v)}", (0.0, 1.0))
# v73 : feux. Chaque entrée de carrefour a son temps de vert, réparti selon le trafic (méthode de Webster), avec un minimum. Voir methode_feux.md.
FEUX_73_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "feux_73.json")
with open(FEUX_73_PATH, "r", encoding="utf-8") as _f73:
    FEUX_73 = json.load(_f73)
FEUX_73_INTERNES = set(FEUX_73["internes"])
def feu_73(u, v):
    """[véhicules par heure qui passent au feu, part de vert dans le cycle] d'une entrée de carrefour, (0, 0) sans feu."""
    return FEUX_73["entrees"].get(f"{int(u)}_{int(v)}", (0.0, 0.0))
def poser_feux_73(G):
    """Délai de base : 12 s signale une entrée à feu, 0,5 s un tronçon à l'intérieur d'un même grand carrefour."""
    for u, v, d in G.edges(data=True):
        k = f"{int(u)}_{int(v)}"
        if k in FEUX_73_INTERNES or feu_73(u, v)[0] > 0:
            d["junction_delay"] = 0.5 if k in FEUX_73_INTERNES else 12.0
            set_travel_time(d)
# K_PEAK_TO_DAILY : lu plus haut (v80)
# v94 : essais d'influence des sources (sources/influence.sh). Vide = calcul publié, inchangé. Voir methode_influence_sources.md.
#   comptages, systra, reglage : sans ces points de réglage ; communes : mêmes volumes entre toutes les communes ; quartiers : voitures, emplois et
#   habitants répartis également entre les carrefours ; equipements ; fond : aucun trafic régional de fond ; periph70 : périphérique à 70 km/h
ESSAI_SOURCE = os.environ.get("ESSAI_SOURCE", "")
assert ESSAI_SOURCE in ("", "comptages", "systra", "reglage", "communes", "quartiers", "equipements", "fond", "periph70"), ESSAI_SOURCE
BPR_ITERS = 50             # itérations MSA en heure de pointe (identiques en Python et dans le moteur JS embarqué)
OFFPEAK_ITERS = 50          # itérations MSA hors pointe (équilibre actif de journée)
RHO_CAP = 1.65             # plafond du taux de saturation dans les lois de temps
# Loi d'hyper-congestion différenciée :
#   voirie locale     : t = t0 * (1 + LOC_A * rho^LOC_B + LOC_C * max(0, rho - LOC_RHO0)^2)
#   axes structurants : t = t0 * (1 + STR_A * rho^STR_B + STR_C * max(0, rho - STR_RHO0)^3)
LOC_A, LOC_B, LOC_C, LOC_RHO0 = 1.90, 4.0, 19.0, 0.70
STR_A, STR_B, STR_C, STR_RHO0 = 0.85, 3.5, 6.5, 0.90
# Friction de croisement « face-à-face » (rue étroite à double sens) et gain du sens unique
CROSS_K = 1.35                    # dt = t0_roulage * CROSS_K * rho_opp * (1 + CROSS_RHO * rho)
CROSS_RHO = 0.95
ONEWAY_JUNCTION_FACTOR = 0.68     # conflit dynamique de priorité locale -32 % dès qu'une rue étroite est à sens unique
ONEWAY_STATIC_JDEL_FACTOR = 0.85  # allègement statique (-15 %) limité aux carrefours locaux sans feux (< 10 s)
ONEWAY_SHEAR_FACTOR = 0.85        # simplification des phases de tourne-à-gauche (-15 % en sus de la coupure d'un des 2 sens)
SB_ONEWAY_TRANSIT_PEN = 0.0   # v73 : retirée, aucune source (1,45 avant)     # dissuasion GPS Waze pour le transit pur sur les boucles à sens unique de mailles
CALM_TRANSIT_PEN = 0.90           # dissuasion GPS Waze pour le transit pur sur les zones apaisées à 20 km/h
# Cisaillement latéral aux carrefours (axes structurants) : dt = SHEAR_T0 * (Q_lat/SHEAR_QREF)^SHEAR_EXP * (SHEAR_BASE + SHEAR_RHO * rho)
SHEAR_T0 = 19.0
SHEAR_QREF = 165.0
SHEAR_EXP = 1.3
SHEAR_BASE = 0.5
SHEAR_RHO = 0.85
SHEAR_MAX_S = 45.0
# Conflit de priorité (voirie locale)
CONFLICT_T0 = 7.5
CONFLICT_QREF = 210.0
CONFLICT_MAX_S = 30.0
# Voiries traversantes de mailles éligibles aux sens uniques / filtres (inclut tertiary & unclassified hors bus !)
THROUGH_CANDIDATE_TYPES = {"residential", "unclassified", "tertiary"}
NARROW_TYPES = {"residential", "living_street", "unclassified", "tertiary"}
# v73 : capacité par voie, reprise de MATSim (LinkProperties.java : 600 véh/h par voie, 300 en zone de rencontre) et proche de SUMO marouter
# (600 à 30 km/h) et du guide britannique TA 79/99 (750 à 900 par sens pour 5,5 à 6,75 m). Hypothèse maison : sans nombre de voies connu, une
# rue étroite à double sens (hors tertiaire) n'a qu'une voie utile, partagée entre les deux sens. Avant la v73 : 130 / 230 (résidentielle), 260 / 420 (tertiaire).
CAP_VOIE_LOCALE = {"residential": 600.0, "unclassified": 600.0, "living_street": 300.0, "tertiary": 600.0}
CAP_PART_DOUBLE_SENS = 0.5
_l73 = [float(x) for x in os.environ.get("V73_LENT", "2,1.2").split(",")]
LENTEUR = {"residential": _l73[0], "unclassified": _l73[0], "living_street": _l73[0], "tertiary": _l73[1]}   # v73 : temps de roulage réel / temps à la vitesse limite (30 km/h). MATSim, LinkProperties : 15 km/h en rue résidentielle, 25 en tertiaire
if os.environ.get("V73_CAP"):
    CAP_VOIE_LOCALE = {t: c * float(os.environ["V73_CAP"]) for t, c in CAP_VOIE_LOCALE.items()}
CAP_LOCAL_ONEWAY = dict(CAP_VOIE_LOCALE)
CAP_LOCAL_TWOWAY = {t: c * (1.0 if t == "tertiary" else CAP_PART_DOUBLE_SENS) for t, c in CAP_VOIE_LOCALE.items()}
# Charge régionale de fond (laisse une réserve réaliste sur A1 / Périphérique pour absorber le report hors quartiers)
REGIONAL_BG_UTIL = {
    # v57 : périphérique à 35,2 km/h de moyenne entre 7 h et 21 h en 2024 (Ville de Paris), soit environ 30 km/h en pointe et
    # 39 km/h en journée ; même taux d'occupation supposé sur l'A1 et l'A86, faute de vitesse publiée
    "peak": {"motorway": 0.92, "trunk": 0.92, "primary": 0.56, "secondary": 0.44},
    "off": {"motorway": 0.72, "trunk": 0.72, "primary": 0.24, "secondary": 0.18},
}
if ESSAI_SOURCE == "fond":
    REGIONAL_BG_UTIL = {p_: {t_: 0.0 for t_ in v_} for p_, v_ in REGIONAL_BG_UTIL.items()}
LOCAL_PROTECT = 1.0               # poids de la desserte riveraine dans le choix des mesures (1 = autant que le transit)
LOCAL_MAX_SHARE = 0.16            # plafond bidirectionnel (~8 %/sens) protégeant les rues majeures d'habitants
S2_WAVES = 4                      # S2 : filtres posés en 4 vagues, transit recalculé entre chaque vague
S2_REEVAL_ITERS = 20               # itérations MSA triangulaire des recalculs intermédiaires de S1/S2
TRANSIT_REQUIRE_CROSSING = True   # transit_pur : ne garder que les paires qui traversent Aubervilliers en S0
TRANSIT_CROSSING_MIN_EDGES = 4    # nb min. de tronçons intérieurs sur le chemin S0
TRANSIT_OVERSAMPLE = 6            # facteur de sur-échantillonnage pour trouver assez de paires traversantes
INTERSECTION_DELAY_FACTOR = 1.0  # 1.0 = délais réalistes aux feux/carrefours ; 0.0 = temps géométrique pur
DEMAND_SCALE_H_DEFAULT = 72.0    # échelle horaire nominale calibrée sur la voirie dense d'Aubervilliers
CAP_PER_H = {
    "motorway": 2400,
    "trunk": 1800,
    "primary": 1150,
    "secondary": 850,
    "tertiary": 500,
    "unclassified": 380,
    "residential": 260,
    "living_street": 140,
}
# Calibrage report modal : offre cyclable induite (DSC en S1, perméabilité filtrée en S2, zone 20 en S3) + dissuasion routière
MODAL_SHIFT_THRESHOLD = 0.01   # Seuil de perception dès +1 % d'allongement (sans zone morte de 5 %)
MODAL_SHIFT_ELASTICITY = 0.55  # Élasticité directe au surcoût relatif de temps (soumise à l'équilibre de Wardrop)
MODAL_SHIFT_CONG_SENS = 0.10   # Bonus de report lié à la sur-saturation moyenne en pointe
MODAL_SHIFT_MAX = 0.32         # Plafond de la branche DISSUASION TC hors Ligne 15 (32 % max) — ne plafonne plus l'EDP
# v46 — Fiabilisation du report modal face aux études publiques (mémo report modal, bloc SRC-19) :
# captations pilotées par le gain de temps (plafonds = asymptotes), évaporation de Cairns en retrait de
# demande, tirage vélo segmenté par distance. Ancrages : Cerema/Gart (gain bus 20-30 % -> captation 20-50 %),
# Cairns/Atkins/Goodwin 2002 (20-25 % du trafic affecté disparaît), Héran 2017 (portée moyenne vélo ~2,2 km),
# DRIEAT GPX 2030 (report modal GPE ~10 % de la fréquentation, +3,4 pts part TC), INSEE RP2023 (21,6 % auto D-T).
MS_CAP_K = 4.0            # décroissance exponentielle de la captation : cap_eff = cap_max * (1 - exp(-k * dt_rel)) --k-captation
L15_GT_REL_GAIN = 0.30    # gain de temps généralisé relatif auto->M15 pour une paire parfaitement affine (temps officiels SGP : Fort<->Stade de France ~9 min vs ~25-30 min auto pointe)
GPE_ANCRE_CAP_MAX = 0.12  # borne d'alerte C14 : captation M15 moyenne pondérée > 12 % = au-dessus de l'ordre de grandeur GPE
EVAP_CAIRNS_MIN = 0.10    # borne basse littérature du trafic qui disparaît après réduction de capacité (contexte urbain dense)
EVAP_CAIRNS_MAX = 0.25    # borne haute (Cairns, Atkins & Goodwin 2002 : 20-25 % net du trafic affecté) --evaporation-cairns
EVAP_CAIRNS_RATE = 0.175  # valeur centrale retenue (milieu de la fourchette 10-25 %), appliquée au trafic affecté
EVAP_TRIGGER_PEN = 0.15   # l'évaporation ne se déclenche que si le transit subit >= +15 % d'allongement (détours réels)
BIKE_DIST_MIN_KM = 3.0    # vélo : portée au-delà de laquelle l'effet décroît (portée moyenne vélo ~2,2 km, Héran 2017)
BIKE_DIST_MAX_KM = 6.0    # vélo : distance au-delà de laquelle l'effet est nul (facteur 0)
# --- v47 : logit EDP (vélo + trottinette électrique) ---
THETA_EDP_REF = 0.80        # dispersion nominale de référence servant d'ancre au calage structurel lambda (v48)
THETA_EDP = 0.80            # dispersion active du logit binaire (1/min sur l'écart de temps généralisé) --theta-edp
CAR_REF_SPEED_KMH = 16.0    # vitesse auto dense porte-à-porte de référence (hors congestion endogène, fourchette urbaine 15-20 km/h)
CAR_ACCESS_MIN = 3.0        # coût d'accès auto : recherche de stationnement + marche (min)
EDP_ACCESS_MIN = 2.5        # coût d'accès EDP : sortie, casque, antivol/stationnement de l'engin (min)
BIKE_V_KMH = 13.5           # vitesse effective vélo en ville (porte-à-porte)
EDPM_V_KMH = 18.0           # vitesse effective trottinette électrique (bridée 25 km/h : arrêts, pavé, prudence — ecologie.gouv.fr)
EDPM_W_TROTT_REF = 0.45     # part nominale de référence de la trottinette servant d'ancre au calage lambda (v48)
EDPM_W_TROTT = 0.45         # part active de la trottinette dans la flotte EDP --part-trottinette (ancrage ventes FPMM/SML : EDPM >= VAE)
EDPM_PHI_CAR = 0.71         # efficacité de captation AUTO de la trottinette relative au vélo = 0.32/0.45
                            # (6t/ADEME 2023 : 32 % des trajets EDPM personnels sinon en voiture, échantillon propriétaires ;
                            #  référentiel vélo périurbain ~45 % de trajets nouveaux venant de l'auto — hypothèse documentée)
TROTT_DIST_MIN_KM = 4.0     # trottinette : plein effet jusqu'à 4 km (distance moyenne usage personnel ~4,6-7 km, 6t/ADEME 2023)
TROTT_DIST_MAX_KM = 8.0     # trottinette : effet nul au-delà de 8 km
K_EDP_COMFORT = (1.25, 1.16, 1.08, 1.02)   # multiplicateur de désagrément EDP par scénario S0..S3 (effort/pluie/sécurité :
                                           # FORME du logit ; l'AMPLITUDE est calée à l'exécution par lambda — contrôle C15)
K_EDP_REP_BIKE = 0.93       # gain de confort EDP quand la RD 20 crée la piste vélo 2 sens (remplace REP_BIKE_BUS_PULL)
EDP_ASC_CAP = {"transit_pur": 0.0, "echange_sortant": 0.16, "echange_entrant": 0.16, "interne": 0.30}
                            # asymptote structurelle de la bascule EDP par catégorie (0 = jamais de report
                            # vélo/EDP sur le transit régional extérieur, conservé de v41 à v46)
BIKE_PULL_TARGETS_V46 = [   # v47 : tirages BIKE_PULL_SHIFTS de la v46, conservés comme CIBLE DE CALAGE (lambda) —
                            # la moyenne du pull EDP calé doit reproduire tirage v46 x facteur vélo moyen (SRC-20, C15)
    {"transit_pur": 0.000, "echange_sortant": 0.000, "echange_entrant": 0.000, "interne": 0.000},
    {"transit_pur": 0.000, "echange_sortant": 0.045, "echange_entrant": 0.045, "interne": 0.090},
    {"transit_pur": 0.000, "echange_sortant": 0.075, "echange_entrant": 0.075, "interne": 0.140},
    {"transit_pur": 0.000, "echange_sortant": 0.100, "echange_entrant": 0.100, "interne": 0.190},
]
# v58 : fourchette de report vers le vélo et la trottinette (part des trajets voiture internes courts qui basculent).
#   S2 interne : 6 % prudent (mesure Lambeth, -6,4 %), 10 % central, 14 % optimiste (valeur des versions 46 à 57).
#   S1 et échanges : mêmes proportions que S2 (x 6/14 et x 10/14). S3 = S2 en prudent et en central, car aucune étude
#   trouvée ne chiffre un report supplémentaire dû au seul 20 km/h ; l'optimiste garde les 19 % d'origine (hypothèse).
def _cibles_velo(s1_int, s2_int, s3_int, s1_ech, s2_ech, s3_ech):
    return [
        {"transit_pur": 0.0, "echange_sortant": e, "echange_entrant": e, "interne": i}
        for e, i in ((0.0, 0.0), (s1_ech, s1_int), (s2_ech, s2_int), (s3_ech, s3_int))
    ]


NIVEAUX_VELO = {
    "prudent": _cibles_velo(0.039, 0.060, 0.060, 0.019, 0.032, 0.032),
    "central": _cibles_velo(0.064, 0.100, 0.100, 0.032, 0.054, 0.054),
    "optimiste": BIKE_PULL_TARGETS_V46,
}
NIVEAU_VELO = "central"     # niveau utilisé pour les résultats principaux (--niveau-velo)
EDP_LAMBDA_LEVELS = {}      # {niveau: {sc: {cat: lambda}}}
EDPM_LAMBDA_MAX = 50.0      # v48 : borne haute de la dichotomie de calage lambda sur le logit incrémental
EDPM_LAMBDA_ITERS = 60      # v47 : itérations de dichotomie (précision relative ~1e-15)
WARDROP_MODE = "symetrique"    # "symetrique" (4 flux, neutre), "transit" (v34-v37), ou "off" (sans amortissement)
N_SEEDS_DEFAULT = 5            # v50 : 5 réplicats OD indépendants évalués d'office (1 via --rapide ou --graines 1)
# Seuils stricts et non dilués du bilan d'objectif (partagés entre Python CSV/console et carte HTML) :
BILAN_MIN_TR_PEN_PCT = 2.0         # hausse min. du temps de traversée intra-Aubervilliers (+2,0 %)
BILAN_MIN_VEH_COM_DROP_PCT = 2.0   # ou baisse min. des véhicules touchant Aubervilliers (-2,0 %)
BILAN_MIN_BYPASS_GAIN_PTS = 3.0    # ou hausse min. de la part de transit contournant la commune (+3,0 pts)
BILAN_MIN_QUARTIERS_DROP_PCT = 15.0  # baisse min. du trafic de transit dans les rues de quartier (-15,0 %)
BILAN_MAX_INTERNE_PEN_PCT = 1.5    # tolérance max. sur les trajets internes habitants (+1,5 %, sans dilution)
BILAN_MAX_DESSERTE_PEN_PCT = 1.0   # tolérance max. sur la synthèse habitants/local (+1,0 %)
BILAN_MAX_SORTANT_PEN_PCT = 2.0    # tolérance max. sur les sorties habitants (+2,0 %)
BILAN_CI_Z = 1.65                  # quantile normal unilatéral (~95 %) pour les tests d'IC aux seuils (--graines N >= 2)

# Données publiques de référence (INSEE RP2023 Aubervilliers 93001 & CD93 RD 20) :
INSEE_AUBERVILLIERS_2023 = {
    "source": "INSEE Dossier complet 93001 (RP2023 géo 01/01/2026, FLORES 2024, SIDE/BPE 2025)",
    "population": 88365,
    "densite_hab_km2": 15341.1,
    "menages": 35923,                  # FAM T1
    "residences_principales": 35359,     # LOG T1 / LOG T12 / LOG T13
    "part_appartements": 0.903,          # LOG T3 : 34 292 appartements vs 2 173 maisons (5,7 %)
    "logements": 37990,                  # LOG T1
    "emplois_lieu_travail": 36861,       # EMP T5 (36 873 EMP T6 ; 38 343 salariés FLORES RES T2)
    "etablissements_actifs": 8688,       # DEN T4 (50,4 % commerce/transports, 9,7 % construction)
    "actifs_residents_occupes": 36350, # EMP T5 / ACT T4
    "actifs_internes": 8982,             # ACT T4 (24,7 %)
    "actifs_sortants": 27368,            # ACT T4 (75,3 %)
    "actifs_entrants_est": 27879,        # emplois_lieu_travail (36 861) - actifs_internes (8 982)
    "part_auto_domicile_travail": 0.216, # ACT G2 : 21,6 % voiture/fourgonnette, 60,7 % TC, 5,0 % vélo, 7,9 % marche, 2,4 % 2RM
    "part_tc_domicile_travail": 0.607,
    "part_velo_domicile_travail": 0.050,
    "menages_motorises": 14766,          # LOG T12 (41,8 % des RP : 12 603 à 1 VP, 2 163 à 2 VP+)
    "taux_motorisation_est": 0.418,
    "rp_stationnement_prive": 12944,     # LOG T13 (36,6 % des RP)
    "vehicules_residents_est": 17253,    # 12 603*1 + 2 163*2,15 (~16 929 à ~17 253 VP résidents)
    "vp_sans_stationnement_est": 4309,   # ~4 309 VP résidentes sans place dédiée (17 253 - 12 944)
    "bpe_ecoles": 39, "bpe_colleges": 10, "bpe_lycees": 6, # EQUIP T3 (2025)
}
# Part incompressible d'utilitaires/livraisons/PL (UVP) liée à l'économie locale (DEN T4 : 50,4 % commerce/transports, 9,7 % BTP)
FREIGHT_INCOMPRESSIBLE_SHARE = 0.18
RD20_REPERES_CD93 = {
    "source": "Département de la Seine-Saint-Denis (CD93) — Concertation / Bilan RD 20 (2025)",
    "trafic_journalier_min_vpj": 10000,
    "trafic_journalier_max_vpj": 15000,
    "passages_bus_jour_min": 600,
}
RD20_COMPTAGE_2022 = {
    "source": "Département de la Seine-Saint-Denis — CR réunion publique de lancement 25/03/2025, p. 7 "
              "(comptage directionnel d'octobre 2022 sur une semaine, à hauteur de la station-service, moyenne jour ouvré)",
    "vers_mairie_vpj": 4850,          # sens supprimé par le projet (Mairie <- 4-Chemins)
    "vers_quatre_chemins_vpj": 7050,  # sens conservé (Mairie -> 4-Chemins)
    "total_vpj": 11900,
    "part_sens_conserve": 0.592,      # 7 050 / 11 900 : le sens conservé est le flux majoritaire (il porte déjà ce trafic aujourd'hui) — fonde le choix du sens, pas une charge additionnelle
}
LOCAL_REF_EQUIV_UNITS = round(LOCAL_NAVETTES_EQUIV_UNITS * LOCAL_ALL_PURPOSES_MULT, 4)  # v51 : 27,6 u. tous motifs (~4 769 véh/h pointe)
LOCAL_FIXED_DEMAND = True            # Verrouillé en permanence sur le socle fixe INSEE RP2023 + motifs secondaires
PEAK_PERIOD_MODE = "peak"            # "peak" (symétrique), "hpm" (pointe matin vers Paris/emplois), "hps" (pointe soir retours)
PENDULAR_DIR_BOOST = 0.28            # Modulation +/- 28 % du transit pendulaire entre HPM (vers Paris) et HPS (retour depuis Paris)
EXCLUDE_MOTORWAY_FROM_COMMUNE = True # Exclut l'A86 (motorway) et les effleurements < 200 m de la métrique urbaine communale
MIN_COMMUNE_TOUCH_M = 200.0          # Distance minimale parcourue dans Aubervilliers pour compter comme desserte/traversée urbaine
# Offre cyclable locale (v47) : la bascule EDP n'est plus un tirage forfaitaire par scénario
# (BIKE_PULL_SHIFTS, supprimé) mais un logit de coûts généralisés par paire — l'offre d'infrastructure
# (DSC en S1, perméabilité filtrée en S2, zone 20 en S3) entre par le multiplicateur de désagrément
# K_EDP_COMFORT[sc] et la piste vélo RD 20 par K_EDP_REP_BIKE.
# Grand Paris Express — Métro Ligne 15 (rocade Est-Ouest : Pleyel - Stade de France/Landy - Mairie - Fort - Bobigny)
REPUBLIQUE_SENS_UNIQUE = False   # Projet RD 20 : sens unique auto Mairie -> 4-Chemins + voie BUS contre-sens + piste vélo 2 sens
REPUBLIQUE_PARVIS_MAIRIE = False # Sous-variante étude de pôle M15 : piétonnisation du barreau devant la Mairie (report rue Ferragus)
MAIRIE_COORDS = (48.9142, 2.3828)
QUATRE_CHEMINS_COORDS = (48.9038, 2.3958)
REP_CALM_KMH = 35.0               # Apaisement de l'axe RD 20 réaménagé (nouveaux passages piétons, 1 file auto régulée)
REP_KEEP_CAP_FACTOR = 1.03        # 1 seule voie auto conservée (l'autre file devient voie bus à contre-sens + piste vélo 2 sens rive SO)
REP_ONEWAY_JDEL_FACTOR = 0.78     # -22 % de délai feux sur Mairie -> 4-Chemins (suppression des tourne-à-gauche adverses voitures)
REP_VHUGO_JDEL_FACTOR = 0.78      # Décongestion du carrefour Av. Victor Hugo / Mairie (1 branche auto entrante en moins, sauf bus)
REP_BUS_UVP_PEAK = 48.0           # Flux régulier de la voie réservée aux BUS à contre-sens (4C -> Mairie) en pointe (~24 bus/h = 48 UVP/h)
REP_BUS_UVP_OFFPEAK = 28.0        # Flux régulier de la voie réservée aux BUS à contre-sens hors pointe (~14 bus/h = 28 UVP/h)
REP_BUS_SPAN_H = 19.0             # Amplitude d'exploitation quotidienne de l'axe (v44 rév. 1 : ~19 h, service urbain standard ~5h30-0h30, hors Noctilien — hypothèse SRC-17)
REP_BUS_PEAK_H = 4.0              # Heures de pointe cumulées (matin + soir) dans l'estimation journalière des passages bus
REP_BUS_MIXED_MAX_KMH = 25.5      # Vitesse inter-arrêts max d'un bus urbain en chaussée banalisée S0 (accél./freinage + livraisons)
REP_BUS_FREE_KMH = 30.0           # Vitesse inter-arrêts des bus dans le couloir réservé à contre-sens RD 20 (sans frottement auto)
REP_BUS_SIGNAL_FACTOR = 0.58      # Priorité aux feux tricolores pour la voie bus dédiée RD 20 (-42 % d'attente aux carrefours)
REP_BUS_STOP_DWELL_S = 70.0       # Temps cumulé d'arrêts commerciaux voyageurs sur les ~1,5 km (Quatre-Chemins -> Mairie)
REP_CORRIDOR_MAX_CAPTURE = {      # Captation modale spatialisée sur les seules paires OD alignées avec le corridor RD 20
    "transit_pur": 0.09,
    "echange_sortant": 0.18,
    "echange_entrant": 0.22,
    "interne": 0.26,
}
LIGNE_15_ACTIVE = False
L15_STATIONS = [
    {"nom": "Saint-Denis – Pleyel", "lat": 48.9176, "lon": 2.3465, "corresp": "M14 · M15 · M16 · M17 · RER D"},
    {"nom": "Stade de France (Landy)", "lat": 48.9182, "lon": 2.3585, "corresp": "M15 · RER B (horizon ~2031)"},
    {"nom": "Mairie d'Aubervilliers", "lat": 48.9142, "lon": 2.3828, "corresp": "M12 · M15"},
    {"nom": "Fort d'Aubervilliers", "lat": 48.9143, "lon": 2.4035, "corresp": "M7 · M15"},
]
L15_TRACE_COORDS = [
    [48.9168, 2.3320],
    [48.9176, 2.3465],
    [48.9180, 2.3625],
    [48.9165, 2.3725],
    [48.9142, 2.3828],
    [48.9143, 2.4035],
    [48.9132, 2.4260],
]
L15_MAX_CAPTURE = {
    "transit_pur": 0.38,       # jusqu'à -38 % sur les traversées banlieue-à-banlieue Est-Ouest (corridor Landy / Mairie / Fort)
    "echange_sortant": 0.36,   # jusqu'à -36 % sur les sorties habitants vers pôles Ouest (Pleyel/La Défense) et Est (Bobigny/Est)
    "echange_entrant": 0.36,   # jusqu'à -36 % sur les entrées automobiles Est-Ouest vers Aubervilliers
    "interne": 0.14,           # jusqu'à -14 % sur les liaisons internes Est-Ouest longues (>= 800 m entre gares L15)
}
L15_BG_RELIEF = 0.10           # allègement de -10 % de la charge régionale de fond sur les grands axes Est-Ouest
INNER_DETAIL_BUFFER_DEG = 0.0035  # Détail complet (toutes rues résidentielles) dans Aubervilliers + frange ~380 m
EXT_BUFFER_DEG = 0.035            # Périmètre régional (~3,9 km) sur grands axes / collecteurs (A1, Périphérique, RN2...)
STRUCTURANT = {"motorway", "trunk", "primary", "secondary"}
HWY_SPEEDS = {
    "motorway": 80, "trunk": 50, "primary": 40, "secondary": 35,
    "tertiary": 30, "unclassified": 30, "residential": 30, "living_street": 20,
}
APAISE_TYPES = {"residential", "living_street", "unclassified", "tertiary"}
SENSITIVE_AMENITIES = {"school", "kindergarten", "childcare", "college", "university"}
SENSITIVE_LEISURE = {"park", "playground", "garden", "pitch", "sports_centre"}

DRIVE_FILTER = (
    '["highway"~"motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link"]'
    '["area"!~"yes"]["access"!~"private|no|customers|delivery"]["motor_vehicle"!~"private|no"]'
)
MAJOR_DRIVE_FILTER = (
    '["highway"~"motorway|trunk|primary|secondary|tertiary|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link"]'
    '["area"!~"yes"]["access"!~"private|no"]["motor_vehicle"!~"private|no"]'
)

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "resultats_scenarios.csv")
MAP_PATH = os.path.join(HERE, "carte_comparative.html")
CACHE_PATH = os.path.join(HERE, "cache_reseau_aubervilliers_v6.pkl")
HTTP_HEADERS = {
    "User-Agent": "EtudeCirculationAubervilliers/56 (local research script)",
    "Accept": "application/json",
}
OVERPASS_URLS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)


def _overpass_post(query, timeout=30):
    """Envoie une requête Overpass avec en-têtes conformes (évite HTTP 406), nouvel essai court et miroir de secours."""
    last_err = None
    for idx_u, url in enumerate(OVERPASS_URLS):
        for attempt in range(2 if idx_u == 0 else 1):
            try:
                resp = requests.post(url, data={"data": query}, headers=HTTP_HEADERS, timeout=timeout)
                if resp.status_code in (429, 502, 503, 504) and (attempt == 0 and idx_u == 0):
                    time.sleep(2.5)
                    continue
                resp.raise_for_status()
                return resp.json()
            except Exception as exc:
                last_err = exc
                if attempt == 0 and idx_u == 0 and "406" not in str(exc):
                    time.sleep(2.0)
                    continue
                break
    raise last_err if last_err is not None else RuntimeError("Overpass indisponible")
ACC_CACHE = os.path.join(HERE, "accidents_aubervilliers.csv")
FEUX_OSM_CACHE = os.path.join(HERE, "cache_feux_osm.json")   # v44 : cache disque des feux tricolores OSM (reproductibilité des runs)
FEUX_OSM_TTL_J = 30.0                                        # durée de validité du cache feux (jours)
# v47 : facteurs EDP (logit) par paire et par scénario, remplis dans main() et consommés par défaut
# dans solve_equilibrium_with_wardrop (les appels multi-graines passent leurs propres dicts)
PAIR_EDP_BY_SC = {}   # v47 : facteurs EDP du RUN (rep_ow=flag) consommés par solve_equilibrium_with_wardrop
PAIR_EDP_BY_SC_BASE = {}   # v47 : facteurs EDP de BASE (rep_ow=False) pour les références « sans projet RD 20 »
EDP_LAMBDA_SC = {}    # v48 : {sc: {cat: lambda}} calage d'amplitude du logit EDP incrémental au point nominal (SRC-20)
EDP_TARGETS_SC = {}   # v48 : {sc: {cat: cible moyenne}} = tirage v46 x facteur vélo moyen (contrôle C15)
EDP_REF_MEANS_SC = {} # v48 : {sc: {cat: moyenne calée au point nominal}} vérifiée par C15 indépendamment des tests CLI
PORTES_CSV = os.path.join(HERE, "portes_frontieres.csv")
COMPTAGES_CSV = os.path.join(HERE, "comptages_frontieres.csv")
SECTIONS_CD93_CSV = os.path.join(HERE, "comptages_sections_cd93.csv")
SECTIONS_CACHE_JSON = os.path.join(HERE, "cache_comptages_cd93.json")
VALIDATION_SECTIONS_CSV = os.path.join(HERE, "validation_comptages_sections.csv")
SENSIBILITE_CSV = os.path.join(HERE, "sensibilite_scenarios.csv")
FOURCHETTE_CSV = os.path.join(HERE, "fourchette_report_modal.csv")   # v58
DIAGNOSTIC_AXE_CSV = os.path.join(HERE, "diagnostic_axe_republique.csv")   # v52 : décomposition local/transit du flux de l'axe RD 20
MOBPRO_CACHE_JSON = os.path.join(HERE, "cache_mobpro_93001.json")          # v55 : cache disque 30 j INSEE MOBPRO RP2023
MOBPRO_CSV = os.path.join(HERE, "insee_mobpro_93001.csv")                  # v55 : extrait local des navettes commune-à-commune 93001
IRIS_GRID_CACHE_JSON = os.path.join(HERE, "cache_iris_carreaux_93001.json")# v55 : cache disque 30 j IRIS & carreaux 200 m
IRIS_CSV = os.path.join(HERE, "iris_aubervilliers_93001.csv")              # v55 : référentiel local des quartiers IRIS 93001
CARREAUX_CSV = os.path.join(HERE, "carreaux_200m_aubervilliers_93001.csv") # v55 : population carroyée 200 m 93001
RESTRICTIONS_CACHE_JSON = os.path.join(HERE, "cache_restrictions_osm.json")# v55 : cache disque 30 j restrictions de virage OSM
RESTRICTIONS_CSV = os.path.join(HERE, "restrictions_virages_osm.csv")      # v55 : inventaire des interdictions de tourner OSM actives
MANUELS_CSV = os.path.join(HERE, "amenagements_manuels.csv")
METHOD_TXT = os.path.join(HERE, "methodologie_calculs.txt")
AUDIT_TXT = os.path.join(HERE, "audit_qualite_donnees.txt")
SOURCES_CSV = os.path.join(HERE, "registre_sources_transparence.csv")
BAAC_DATASET = "53698f4ca3a729239d2036df"
ANNEES = (2017, 2025)

ESRI_STREET = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}"
ESRI_GRAY = "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}"
ESRI_IMAGERY = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
OPENTOPO = "https://tile.opentopomap.org/{z}/{x}/{y}.png"

SUPERBLOCK_COLORS = [
    "#2563eb", "#0d9488", "#d97706", "#db2777", "#7c3aed", "#059669",
    "#ea580c", "#4f46e5", "#0891b2", "#65a30d", "#dc2626", "#9333ea",
]
# Axe géographique du Canal Saint-Denis traversant l'Ouest d'Aubervilliers (Sud -> Nord, WGS84)
CANAL_ST_DENIS_COORDS = [  # v57 : tracé réel OpenStreetMap (les versions précédentes le plaçaient 300 à 800 m trop à l'ouest)
    (48.89194, 2.38623),
    (48.89332, 2.38583),
    (48.89394, 2.38546),
    (48.89504, 2.38449),
    (48.89629, 2.38369),
    (48.89711, 2.38317),
    (48.90103, 2.38068),
    (48.90307, 2.37944),
    (48.90402, 2.37876),
    (48.90702, 2.37699),
    (48.9079, 2.37646),
    (48.90962, 2.37541),
    (48.91131, 2.37423),
    (48.91306, 2.37323),
    (48.91461, 2.37225),
    (48.91834, 2.37),
    (48.91911, 2.36938),
    (48.92005, 2.36889),
    (48.92564, 2.36546),
    (48.92625, 2.36493),
    (48.92713, 2.36351),
]




def build_sources_transparency_registry(params=None):
    """
    Construit la matrice exhaustive de transparence du simulateur (26 blocs SRC-01 à SRC-26).
    Sépare strictement :
      - OFFICIEL_OBSERVE  : statistique publique recensée, arrêté réglementaire ou dossier institutionnel publié ;
      - SCRAPE_GEOSPATIAL : donnée topologique ou ponctuelle extraite automatiquement (OSM / Overpass / BAAC) ;
      - HYPOTHESE_MODELE  : loi physique de trafic, formule mathématique de la littérature ou paramètre calibré.
    """
    p = params or {}
    d_scale = float(p.get("demand_scale_h", DEMAND_SCALE_H_DEFAULT))
    n_mes_b = int(p.get("n_measured_borders", 0))
    n_p_cat = int(p.get("n_pairs", N_PAIRS_PER_CAT))
    n_sd = int(p.get("n_seeds", N_SEEDS_DEFAULT))
    w_mode = str(p.get("wardrop_mode", WARDROP_MODE))

    return [
        {
            "id_source": "SRC-01",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "Démographie & ménages",
            "source_exacte": "INSEE — Dossier complet Commune d'Aubervilliers (93001), RP2023 géographie au 01/01/2026, tableaux POP T1 (p. 1), POP T2 (p. 2) et FAM T1 (p. 4)",
            "valeurs_injectees": (
                f"{INSEE_AUBERVILLIERS_2023['population']:,} habitants ; densité {INSEE_AUBERVILLIERS_2023['densite_hab_km2']} hab./km² "
                f"(5,76 km²) ; {INSEE_AUBERVILLIERS_2023['menages']:,} ménages (40,0 % d'une personne, 54,1 % familles)".replace(",", " ")
            ),
            "usage_modele": "Dimensionnement du socle démographique communal et contrôle d'ordre de grandeur C06 des flux locaux.",
            "limite_et_verification": "Statistique agrégée à la commune (sans découpage carroyé IRIS dans le fichier communal).",
        },
        {
            "id_source": "SRC-02",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "Logements, parc auto résident & stationnement",
            "source_exacte": "INSEE — Dossier complet 93001, RP2023 exploitations principales, tableaux LOG T1 & LOG T3 (p. 8), LOG T12 & LOG T13 (p. 11)",
            "valeurs_injectees": (
                f"{INSEE_AUBERVILLIERS_2023['residences_principales']:,} résidences principales (90,3 % appartements) ; "
                f"{INSEE_AUBERVILLIERS_2023['menages_motorises']:,} ménages motorisés (41,8 % : 12 603 à 1 VP, 2 163 à 2 VP+) "
                f"=> ~{INSEE_AUBERVILLIERS_2023['vehicules_residents_est']:,} VP résidentes ; "
                f"{INSEE_AUBERVILLIERS_2023['rp_stationnement_prive']:,} RP avec parking dédié (36,6 %) => ~{INSEE_AUBERVILLIERS_2023['vp_sans_stationnement_est']:,} VP dépendant de la voirie"
                .replace(",", " ")
            ),
            "usage_modele": "Ancrage du parc résident et justification physique de la contrainte d'étroitesse / stationnement latéral sur rues locales.",
            "limite_et_verification": "Le poste '2 voitures ou plus' est converti avec un facteur moyen prudent de 2,15 véh./ménage (borne basse stricte : 16 929 VP).",
        },
        {
            "id_source": "SRC-03",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "Emplois, navettes & parts modales domicile-travail",
            "source_exacte": "INSEE — Dossier complet 93001, RP2023 tableaux EMP T5 & EMP T6 (p. 15), ACT T4 & graphique vectoriel ACT G2 (p. 18)",
            "valeurs_injectees": (
                f"{INSEE_AUBERVILLIERS_2023['emplois_lieu_travail']:,} emplois locaux ; {INSEE_AUBERVILLIERS_2023['actifs_residents_occupes']:,} actifs résidents occupés "
                f"dont {INSEE_AUBERVILLIERS_2023['actifs_internes']:,} internes (24,7 %) et {INSEE_AUBERVILLIERS_2023['actifs_sortants']:,} sortants (75,3 %), "
                f"soit ~{INSEE_AUBERVILLIERS_2023['actifs_entrants_est']:,} actifs entrants ; parts modales ACT G2 : "
                "60,7 % TC, 21,6 % voiture/fourgonnette, 7,9 % marche, 5,0 % vélo/VAE, 2,4 % 2RM, 2,3 % sans déplacement"
                .replace(",", " ")
            ),
            "usage_modele": "Calibre la clé de répartition exacte du socle local fixe (42,6 % sortants / 43,4 % entrants / 14,0 % internes) et les régimes HPM/HPS.",
            "limite_et_verification": "ACT G2 mesure la part modale des actifs résidents d'Aubervilliers ; la part auto des actifs entrants venant de grande couronne peut être supérieure.",
        },
        {
            "id_source": "SRC-04",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "Tissu économique (gros/logistique/BTP) & équipements BPE",
            "source_exacte": "INSEE — FLORES fin 2024 tableaux RES T1-T3 (p. 20-21), SIDE 2024 tableau DEN T4 (p. 23), Scolarisation FOR T1 (p. 11) & BPE 2025 tableaux EQUIP T1-T3 (p. 23)",
            "valeurs_injectees": (
                "3 835 établissements employeurs (38 343 salariés dont 54,5 % en sphère productive = 20 911 postes) ; "
                "8 688 établissements marchands actifs dont 4 377 (50,4 %) en commerce de gros/détail & transports et 844 (9,7 %) en construction ; "
                "BPE 2025 : 39 écoles, 10 collèges, 6 lycées (16 678 élèves résidents de 2-17 ans), 17 pharmacies, 12 super/hypermarchés, 140 supérettes"
            ),
            "usage_modele": f"Fonde le plancher incompressible d'utilitaires/livraisons/PL ({FREIGHT_INCOMPRESSIBLE_SHARE*100:.0f} %) non reportable sur vélo ou métro et sert d'étalon BPE aux POIs.",
            "limite_et_verification": "La part horaire exacte de VUL/PL (18 %) reste un paramètre déduit de cette structure sectorielle faute de comptage classifié par silhouette.",
        },
        {
            "id_source": "SRC-05",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "Accidents corporels de la circulation (BAAC)",
            "source_exacte": f"ONISR / Ministère de l'Intérieur — Base nationale BAAC des accidents corporels (data.gouv.fr, dataset {BAAC_DATASET}, millésimes {ANNEES[0]}-{ANNEES[1]})",
            "valeurs_injectees": "Géolocalisation officielle, gravité (tué=10, blessé hospitalisé=3, blessé léger=1) et mode de déplacement (piéton, vélo, EDPm, 2RM, 4RM)",
            "usage_modele": "Affichage dans l'onglet Accidents et calcul de la composante sécurité (0 à 45 pts/100) du Score d'enjeu par rue (hors accidents A86/Périphérique isolés).",
            "limite_et_verification": "Seuls les accidents corporels constatés par les forces de l'ordre sont recensés (les accrochages matériels ne figurent pas dans le BAAC).",
        },
        {
            "id_source": "SRC-06",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "Projet départemental RD 20 (Avenue de la République)",
            "source_exacte": "Département de la Seine-Saint-Denis (CD93) & Ville d'Aubervilliers — Bilan de la concertation préalable RD 20 (2025, p. 6-8, 10-13 et 29-41) ; étude Systra pour la Ville (2022-2024), scénario 2, pour le centre piéton",
            "valeurs_injectees": (
                "Repères observés CD93 : 10 000 à 15 000 véh/j et > 600 passages de bus/jour ; programme retenu (horizon phase 1 : 2027) : "
                "1 file auto Mairie -> Quatre-Chemins, couloir BUS dédié à contre-sens Quatre-Chemins -> Mairie, piste cyclable bidirectionnelle rive sud-ouest. "
                "Le centre piéton devant la mairie, avec détour par la rue Ferragus, vient du scénario 2 de l'étude Systra : le bilan du Département n'en parle pas"
            ),
            "usage_modele": "Définit la géométrie et le régime de circulation de l'option interactive RD 20 (désactivée par défaut en S0 pour ne pas confondre projet 2027 et état actuel).",
            "limite_et_verification": "Le bilan CD93 précise (p. 11) que la coupe transversale est une hypothèse de travail non définitivement stabilisée. Le centre piéton n'est pas une décision annoncée.",
        },
        {
            "id_source": "SRC-07",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "Métro Grand Paris Express Ligne 15 Est & Périphérique 50 km/h",
            "source_exacte": "Société des Grands Projets (SGP — tracé, correspondances et calendrier Ligne 15 Est horizon ~2031) ; Ville de Paris / Préfecture de Police (arrêté 50 km/h Bd Périphérique, oct. 2024)",
            "valeurs_injectees": "4 gares du secteur (St-Denis Pleyel, Stade de France, Mairie d'Aubervilliers M12/M15, Fort d'Aubervilliers M7/M15) ; plafond réglementaire 50 km/h sur trunk Boulevard Périphérique",
            "usage_modele": "Localise les pôles de rabattement Est-Ouest de l'option M15 et empêche le modèle de surestimer la vitesse à vide du Périphérique.",
            "limite_et_verification": "Attention aux horizons temporels : RD 20 phase 1 = horizon ~2027 ; Métro Ligne 15 Est = horizon ~2031.",
        },
        {
            "id_source": "SRC-08",
            "statut": "SCRAPE_GEOSPATIAL",
            "statut_label": "Scrapé OSM / Overpass",
            "domaine": "Graphe routier, sens uniques, voies & vitesses",
            "source_exacte": "OpenStreetMap (contributeurs OSM, licence ouverte ODbL) extrait via OSMnx (polygone communal + frange détaillée ~380 m + couronne structurante ~3,9 km)",
            "valeurs_injectees": (
                f"Filtre strict excluant access~private|no|customers|delivery et motor_vehicle~private|no ; "
                f"attributs géométriques length, oneway, lanes, maxspeed (repli HWY_SPEEDS={json.dumps(HWY_SPEEDS)} si tag maxspeed absent)"
            ),
            "usage_modele": "Topologie exacte de routage automobile, longueurs métriques, sens interdits existants et hiérarchie fonctionnelle des voies.",
            "limite_et_verification": "Lorsqu'un tronçon OSM n'a pas de tag maxspeed ou lanes renseigné par les contributeurs, le barème par défaut est appliqué (indiqué dans la Fiche rue).",
        },
        {
            "id_source": "SRC-09",
            "statut": "SCRAPE_GEOSPATIAL",
            "statut_label": "Scrapé OSM / Overpass",
            "domaine": "Itinéraires de bus RATP (route=bus) & feux tricolores",
            "source_exacte": "OpenStreetMap (relations route=bus, relevé du 25/12/2026) et Île-de-France Mobilités (tracés des lignes régulières de bus, 07/09/2026), licence ODbL ; nœuds highway=traffic_signals",
            "valeurs_injectees": "Liste des lignes de bus par tronçon OSM (osmid) ; rattachement spatial des feux tricolores situés sur lignes d'arrêt à <= 28 m des nœuds de carrefour",
            "usage_modele": "S1 : aucune rue parcourue par une ligne de bus n'est mise en sens unique. S2/S3 : un filtre sur une rue de bus est évité, et sinon laisse passer le bus. Pénalité de feu (12 s).",
            "limite_et_verification": "La liste était vide de la v55 à la v60. Depuis la v61, le calcul s'arrête si elle est vide (bus_lignes_61.json). Les déviations de chantier ne sont pas suivies.",
        },
        {
            "id_source": "SRC-10",
            "statut": "SCRAPE_GEOSPATIAL",
            "statut_label": "Scrapé OSM / Overpass",
            "domaine": "Équipements sensibles, Superblocks Est-Canal & Portes frontières",
            "source_exacte": "OpenStreetMap (amenity / leisure) + projection métrique officielle RGF93 / Lambert-93 (IGN EPSG:2154) via GeoPandas & Shapely",
            "valeurs_injectees": (
                f"Écoles, crèches, collèges, universités, parcs, aires de jeux ; partition intégrale à l'Est du Canal Saint-Denis en mailles de ~15-34 ha ; "
                f"détection des portes frontières avec tampon anti-couture ±{BORDER_SEAM_BUFFER_M:.0f} m et fusion aller/retour <= {BORDER_CORRIDOR_MERGE_M:.0f}-230 m"
            ),
            "usage_modele": "Détermine les zones prioritaires 20 km/h en S3 (< 100 m), l'attraction locale OD (< 250 m), le périmètre des mailles et les flux aux frontières sans double comptage.",
            "limite_et_verification": "Contrôlé automatiquement par les tests d'intégrité C02 (superficie des mailles), C08 (isolement A86) et C11 (équilibre aller/retour des portes).",
        },
        {
            "id_source": "SRC-11",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "Matrice OD synthétique, socle INSEE verrouillé & auto-calibration du transit",
            "source_exacte": "Couplage du socle communal fixe INSEE RP2023 (SRC-01 à SRC-04) et d'un tirage gravitaire régional auto-calibré par différence sur le comptage officiel CD93 RD 20 (11 900 véh/j, SRC-18)",
            "valeurs_injectees": (
                f"4 catégories x {n_p_cat} paires OD ({n_p_cat * 4} relations routées/itération) ; socle local fixe tous-motifs = {LOCAL_REF_EQUIV_UNITS:.1f} unités "
                f"({LOCAL_REF_EQUIV_UNITS * INSEE_LOCAL_SPLIT['echange_sortant']:.2f} sortants / "
                f"{LOCAL_REF_EQUIV_UNITS * INSEE_LOCAL_SPLIT['echange_entrant']:.2f} entrants / "
                f"{LOCAL_REF_EQUIV_UNITS * INSEE_LOCAL_SPLIT['interne']:.2f} internes, soit ~{LOCAL_REF_EQUIV_UNITS * PEAK_DEMAND_FACTOR * d_scale:.0f} véh/h en pointe) ; "
                f"transit extérieur = {float(p.get('transit_equiv_units', TRANSIT_EQUIV_UNITS)):.1f} unités ({p.get('tr_cal_mode', 'auto-calibré sur ancre RD 20 = 11 900 véh/j')}) ; "
                f"facteur x{PEAK_DEMAND_FACTOR} en pointe / x{OFFPEAK_DEMAND_FACTOR} hors pointe ; échelle = {d_scale:.2f} "
                f"({'calibrée sur ' + str(n_mes_b) + ' porte(s) mesurée(s)' if n_mes_b > 0 else 'nominale'})"
            ),
            "usage_modele": "Verrouille les déplacements des habitants et actifs locaux sur l'INSEE RP2023 (sans curseur arbitraire ni effet vase communicant) et ajuste le transit traversant extérieur sur les comptages routiers observés.",
            "limite_et_verification": f"Bruit d'échantillonnage OD filtré d'office sur {n_sd} graine(s) (défaut v50 = {N_SEEDS_DEFAULT}) ; affinable automatiquement via comptages_frontieres.csv.",
        },
        {
            "id_source": "SRC-12",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "Capacités horaires, hyper-congestion BPR & conflits urbains",
            "source_exacte": "Littérature ingénierie du trafic : Bureau of Public Roads (BPR, Traffic Assignment Manual, 1964) ; guides Cerema (Capacité des carrefours urbains & Voiries apaisées)",
            "valeurs_injectees": (
                f"Voirie locale : t = t0*(1 + {LOC_A}*rho^{LOC_B} + {LOC_C}*max(0, rho-{LOC_RHO0})^2), cap. 2-sens={CAP_LOCAL_TWOWAY['residential']:.0f} vs 1-sens={CAP_LOCAL_ONEWAY['residential']:.0f} véh/h, "
                f"friction croisement face-à-face k={CROSS_K} ; Axes structurants : t = t0*(1 + {STR_A}*rho^{STR_B} + {STR_C}*max(0, rho-{STR_RHO0})^3) + cisaillement carrefour <= {SHEAR_MAX_S:.0f} s ; "
                f"charge régionale de fond A1/Périphérique = {int(REGIONAL_BG_UTIL['peak']['motorway']*100)} % en pointe"
            ),
            "usage_modele": "Reproduit la saturation rapide des petites rues étroites à double sens (stationnement bilatéral) et le gain de fluidité aux carrefours lorsqu'on canalise les mailles.",
            "limite_et_verification": "Modèle mésoscopique statique par période horaire (la remontée d'une file sur le carrefour amont est approchée depuis la v69, voir SRC-F1 ; le détail des feux n'est pas simulé).",
        },
        {
            "id_source": "SRC-F1",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "Files d'attente aux feux et temps perdu (v69)",
            "source_exacte": "Île-de-France Mobilités, horaires théoriques des bus (GTFS du 25/12/2026), 22 lignes et sens ; formule de retard aux feux du Highway Capacity Manual 2000 (TRB)",
            "valeurs_injectees": f"Feux : cycle de {FEUX_73['cycle_s']} s, vert réparti selon le trafic, {FEUX_73['vert_min_s']} s au moins ; 6,5 m par voiture en file ; période de 1 h ; journée = {OFFPEAK_DEMAND_FACTOR} contre {PEAK_DEMAND_FACTOR} en pointe ; {len(RETARDS_69['troncons'])} tronçons réglés",
            "usage_modele": "Donne la durée réelle des trajets, bouchons compris. Le retard relevé sur les bus s'ajoute aux durées en proportion du trafic ; il ne change pas le choix de la route.",
            "limite_et_verification": "Horaires prévus et non mesurés, arrondis à la minute ; 5 s de montée en plus par arrêt retirées (hypothèse). Une rue sans bus reçoit le retard moyen des rues mesurées.",
        },
        {
            "id_source": "SRC-13",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "Équilibre MSA triangulaire, Dijkstra & Verrou de Wardrop",
            "source_exacte": "Dijkstra (Numerische Mathematik, 1959) ; Powell & Sheffi (Method of Successive Averages, Transportation Science, 1982) ; Wardrop (1er principe d'équilibre à demande élastique, 1952) ; Braess (1968)",
            "valeurs_injectees": (
                f"{BPR_ITERS} itérations MSA en pointe / {OFFPEAK_ITERS} hors pointe avec pas triangulaire w_k = 2/(k+2) ; "
                f"pénalité hiérarchique GPS transit = {HIERARCHY_REDIRECTION_WEIGHT} ; mode d'amortissement élastique de Wardrop = '{w_mode}'"
            ),
            "usage_modele": "Fait converger les choix d'itinéraires et amortit symétriquement le report modal de dissuasion pour interdire qu'une sur-évaporation rende artificiellement la route plus rapide qu'en S0.",
            "limite_et_verification": "Comparable en un clic sur la carte HTML via le menu déroulant 'Équilibre élastique (Wardrop)' (Symétrique / Transit seul / Sans verrou).",
        },
        {
            "id_source": "SRC-14",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "Activité kilométrique (km cumulés/h) & véhicules simultanés",
            "source_exacte": "Théorème fondamental des files d'attente — Loi de Little : L = lambda * W (J.D.C. Little, Operations Research, vol. 9, 1961)",
            "valeurs_injectees": (
                f"km_cumules_voirie_urbaine_h = somme(debit_troncon_h * longueur_km) hors A86 ; "
                f"vehicules_simultanes_urbain_est = somme(debit_troncon_h * temps_parcours_h) = km_cumules_h / vitesse_moyenne_kmh (seuil urbain >= {MIN_COMMUNE_TOUCH_M:.0f} m)"
            ),
            "usage_modele": "Traduit les flux abstraits en indicateurs physiques tangibles : distance totale parcourue en 1 h dans les rues d'Aubervilliers et nombre moyen de voitures présentes au même instant.",
            "limite_et_verification": "Vérifié mathématiquement à chaque exécution par l'invariant C05_LOI_DE_LITTLE dans audit_qualite_donnees.txt.",
        },
        {
            "id_source": "SRC-15",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "Report modal (vélo DSC/filtres, bus RD 20, Métro 15) & évaporation de Cairns",
            "source_exacte": "Littérature européenne plans de circulation & Superilles : Cairns, Atkins & Goodwin (Disappearing traffic, Transport Policy, 2002) ; Agència d'Ecologia Urbana de Barcelona ; études Cerema ; v46 : voir SRC-19 pour le calage détaillé (captations pilotées par Delta-t, vélo segmenté par distance)",
            "valeurs_injectees": (
                f"Bascule EDP par logit incrémental par sous-flottes (v48, SRC-20) : theta = {THETA_EDP} (réf. {THETA_EDP_REF}), vitesse auto réf. "
                f"{CAR_REF_SPEED_KMH:.0f} km/h, sous-flottes vélo {BIKE_V_KMH} km/h ({(1.0 - EDPM_W_TROTT)*100:.0f} %) + trottinette {EDPM_V_KMH} km/h "
                f"({EDPM_W_TROTT*100:.0f} %, PHI_CAR={EDPM_PHI_CAR}), asymptotes ASC {json.dumps(EDP_ASC_CAP)}, confort RD 20 spatialisé par r_aff ; "
                f"élasticité temps (dissuasion TC) = {MODAL_SHIFT_ELASTICITY} (dès +{MODAL_SHIFT_THRESHOLD*100:.0f} %, plafond = {int(MODAL_SHIFT_MAX*100)} %) ; "
                f"captation corridor RD 20 = cap_max {json.dumps(REP_CORRIDOR_MAX_CAPTURE)} x capture_factor(Delta-t bus calculé) ; captation M15 = cap_max {json.dumps(L15_MAX_CAPTURE)} x capture_factor({L15_GT_REL_GAIN:.2f} x affinité) ; "
                f"évaporation de Cairns = {EVAP_CAIRNS_RATE*100:.1f} % du trafic affecté (dès +{EVAP_TRIGGER_PEN*100:.0f} % d'allongement) ; "
                f"appliqués uniquement à la fraction reportable (1 - {FREIGHT_INCOMPRESSIBLE_SHARE:.2f} hors VUL/PL)"
            ),
            "usage_modele": "Estime les trajets basculant de la voiture particulière vers le vélo sécurisé, les bus en site propre RD 20 ou la future rocade Métro 15, et le trafic qui disparaît (motifs réprimés, horaires décalés) après une perte de capacité.",
            "limite_et_verification": "Les plafonds de captation sont des asymptotes modulées par le gain de temps (SRC-19) ; le contrôle C14 compare la captation M15 moyenne pondérée à l'ordre de grandeur officiel GPE (DRIEAT GPX 2030) et le contrôle C13 borne l'évaporation à la fourchette Cairns 10-25 % du trafic affecté.",
        },
        {
            "id_source": "SRC-16",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "Seuils normatifs du Bilan strict & parité Python <-> JS",
            "source_exacte": "Cahier des charges analytique interne de l'étude (non-dilution de la desserte riveraine et reproductibilité multi-graines Monte-Carlo)",
            "valeurs_injectees": (
                f"Transit dissuadé >= +{BILAN_MIN_TR_PEN_PCT:.1f} % intra-ville (ou <= -{BILAN_MIN_VEH_COM_DROP_PCT:.1f} % véh. ville ou +{BILAN_MIN_BYPASS_GAIN_PTS:.1f} pts contournement) ; "
                f"transit rues de quartier <= -{BILAN_MIN_QUARTIERS_DROP_PCT:.1f} % ; trajets internes habitants <= +{BILAN_MAX_INTERNE_PEN_PCT:.1f} % ET synthèse locale <= +{BILAN_MAX_DESSERTE_PEN_PCT:.1f} % ; "
                f"évalué sur {n_sd} graine(s) OD"
            ),
            "usage_modele": "Délivre un verdict transparent OK / NON / INSIG. (v44 rév. 1 : test unilatéral de l'IC µ ± 1,65·SE contre le seuil de chaque critère, pas contre zéro — un scénario qui préserve les habitants à effet ~0 % est un OK, pas un INSIG.) sans noyer une dégradation des trajets internes habitants dans une moyenne globale.",
            "limite_et_verification": "Double exécution Python (SciPy) et JavaScript (navigateur) avec affichage automatique de l'écart relatif maximal (%) en direct sur la carte.",
        },
        {
            "id_source": "SRC-17",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "RD 20 : paramètres d'exploitation du corridor (option activable)",
            "source_exacte": "Hypothèses d'ingénierie de la présente étude (les études de trafic officielles CD93/Ville, mises en ligne sur la page du projet selon le bilan CD93 p. 29, ne sont pas intégrées au présent dossier et n'y exposent pas ces paramètres microscopiques) ; ancrage qualitatif : CR réunion publique 25/03/2025 (p. 3, 5, 7-8) & bilan CD93 (p. 7, 10-11)",
            "valeurs_injectees": (
                f"apaisement de l'axe = {REP_CALM_KMH:.0f} km/h ; capacité de la voie conservée x{REP_KEEP_CAP_FACTOR:.2f} ; "
                f"délai feux x{REP_ONEWAY_JDEL_FACTOR:.2f} (sens conservé, suppression des tourne-à-gauche adverses) et x{REP_VHUGO_JDEL_FACTOR:.2f} (décongestion carrefour Victor Hugo) ; "
                f"voie BUS à contre-sens : {REP_BUS_UVP_PEAK:.0f} UVP/h en pointe (~24 bus/h) / {REP_BUS_UVP_OFFPEAK:.0f} hors pointe (~14 bus/h) "
                f"sur une amplitude d'exploitation ~{REP_BUS_SPAN_H:.0f} h (service urbain standard ~5h30-0h30, hors Noctilien), "
                f"vitesses inter-arrêts {REP_BUS_FREE_KMH:.1f} km/h (couloir) vs {REP_BUS_MIXED_MAX_KMH:.1f} km/h (mixte S0), "
                f"priorité feux -{int(round((1.0 - REP_BUS_SIGNAL_FACTOR) * 100))} % d'attente, arrêts commerciaux {REP_BUS_STOP_DWELL_S:.0f} s sur ~1,5 km"
            ),
            "usage_modele": "Déterminent le bilan de l'option RD 20 (temps auto sens conservé, temps bus 4C->Mairie, capacité résiduelle) — hypothèses non recalées sur les études officielles, qui ne sont pas intégrées au dossier.",
            "limite_et_verification": "À recaler sur les études de faisabilité CD93 mises en ligne (bilan p. 29 ; CR p. 9 et p. 12 en avaient annoncé la publication). Le comptage directionnel 2022 (SRC-18) ancre les volumes directionnels, pas ces paramètres d'exploitation ; le sens conservé porte déjà aujourd'hui ses ~7 050 véh/j, l'enjeu porte sur la réaffectation des ~4 850 véh/j du sens supprimé — à confronter au facteur x1.03 retenu ici.",
        },
        {
            "id_source": "SRC-18",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "RD 20 : comptage directionnel d'octobre 2022",
            "source_exacte": "Département de la Seine-Saint-Denis — CR de la réunion publique de lancement du 25/03/2025, p. 7 (comptage directionnel d'octobre 2022 sur une semaine, à hauteur de la station-service, trafic moyen par jour ouvré)",
            "valeurs_injectees": (
                f"vers la Mairie (sens supprimé) = {RD20_COMPTAGE_2022['vers_mairie_vpj']:,} véh/j ; "
                f"vers les Quatre-Chemins (sens conservé) = {RD20_COMPTAGE_2022['vers_quatre_chemins_vpj']:,} véh/j ; "
                f"total = {RD20_COMPTAGE_2022['total_vpj']:,} véh/j, dont {RD20_COMPTAGE_2022['part_sens_conserve'] * 100:.0f} % sur le sens conservé"
            ).replace(",", " "),
            "usage_modele": "Ancre directionnelle de l'option RD 20 (v44 rév. 1) : le sens conservé Mairie -> 4-Chemins porte DÉJÀ aujourd'hui ses 7 050 véh/j — le ratio 59/41 fonde le choix du sens conservé (conserver le flux majoritaire, couper le minoritaire), il ne signifie pas que la voie conservée doive absorber 59 % du trafic total. L'enjeu de fiabilité porte sur la destination des 4 850 véh/j du sens supprimé (report vers les rues adjacentes, évaporation, report modal), précisément ce que le simulateur teste.",
            "limite_et_verification": "Comptage de 2022 (3 ans avant la concertation) ; le bilan CD93 (p. 7) décrit un trafic « stable dans le temps » compris entre 10 000 et 15 000 véh/j (SRC-06). Ne fournit ni débit de pointe horaire ni mouvements aux carrefours (ex. 219/382 tourne-à-droite vers la Porte de la Villette, comptage du 13/03/2025 matin, CR p. 7).",
        },
        {
            "id_source": "SRC-19",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "Report modal v46 : élasticités, captations pilotées par Delta-t, évaporation de Cairns, vélo par distance",
            "source_exacte": (
                "Études publiques d'ancrage : Cairns, Atkins & Goodwin (2002, Disappearing traffic : 20-25 % du trafic affecté disparaît après "
                "réduction de capacité, synthèse 70 études) ; synthèse Cerema/Gart voies réservées & BHNS (gain de temps bus 20-30 % -> captation "
                "voiture 20-50 % sur le corridor) ; DRIEAT/CGDD « Études de trafic du Grand Paris Express - GPX 2030 » (report modal ~200 000 voyages/j "
                "= ~10 % de la fréquentation GPE, +3,4 pts de part TC, trafic routier régional inchangé) ; Héran 2017 (portée moyenne vélo ~2,2 km vs "
                "6,9 km en voiture) ; INSEE RP2023 ACT G2 (21,6 % auto / 60,7 % TC domicile-travail des résidents). Les constantes de mise en oeuvre "
                "restent des hypothèses d'ingénierie de la présente étude (ces publications ne donnent pas les paramètres microscopiques par paire)."
            ),
            "valeurs_injectees": (
                f"k de captation = {MS_CAP_K} (cap_eff = cap_max x (1 - exp(-k x Delta-t relatif))) ; gain M15 gare-à-gare = {L15_GT_REL_GAIN*100:.0f} % "
                f"de temps généralisé (temps officiels SGP : Fort<->Stade de France ~9 min vs ~25-30 min auto pointe) ; Delta-t bus RD 20 calculé à "
                f"l'exécution (couloir vs mixte S0 pointe) ; évaporation = {EVAP_CAIRNS_RATE*100:.1f} % du trafic affecté, déclencheur "
                f"+{EVAP_TRIGGER_PEN*100:.0f} % d'allongement, bornes littérature {EVAP_CAIRNS_MIN*100:.0f}-{EVAP_CAIRNS_MAX*100:.0f} % ; "
                f"borne d'alerte C14 : captation M15 moyenne "
                f"{GPE_ANCRE_CAP_MAX*100:.0f} %. CLI : --k-captation, --l15-gt-gain, --evaporation-cairns. "
                f"(v47 : la bascule vélo/EDP quitte ce bloc pour le logit de coûts généralisés documenté en SRC-20.)"
            ),
            "usage_modele": (
                "Rend le report modal réactif à l'offre réellement calculée : la captation M15/RD 20 croît avec le gain de temps offert (les plafonds "
                "géométriques ne sont plus des valeurs de base mais des asymptotes) ; l'évaporation de Cairns retire de la demande (au lieu d'un faux "
                "report modal) le trafic qui disparaît après une perte de capacité."
            ),
            "limite_et_verification": (
                "Contrôles C13 (évaporation <= 25 % + 2 pts du trafic affecté) et C14 (captation M15 moyenne <= 12 % vs ancre GPE) à chaque exécution. "
                "Le Delta-t corridor est évalué en pointe (moment critique) et appliqué aux deux régimes ; le gain M15 est une constante de corridor, "
                "non un calcul porte-à-porte. (v47 : la branche EDP est passée au logit binaire de coûts généralisés — voir SRC-20.)"
            ),
        },
        {
            "id_source": "SRC-20",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "v48 : logit EDP incrémental par sous-flottes (vélo + trottinette électrique) & confort RD 20 spatialisé",
            "source_exacte": (
                "Données publiques : enquête nationale trottinettes électriques 2023 (6t / ADEME / France Mobilités — usage PERSONNEL : 32 % du "
                "dernier trajet sinon fait en voiture, 20 % TC, 15 % marche, 14 % vélo ; distance moyenne d'usage personnel ~4,6-7 km) ; baromètre "
                "de la micromobilité FPMM/Smart Mobility Lab/Mobilians (ventes 2023 : 678 000 EDPM ; 2024 : 615 000 EDPM vs 565 000 VAE ; > 3,6 M "
                "EDPM vendus 2020-2024) ; réglementation EDPM (bridage 25 km/h, ecologie.gouv.fr / DGCCRF) ; Héran 2017 (portée moyenne vélo ~2,2 km) ; "
                "économétrie des choix discrets (logit incrémental / pivot-point sur sous-populations, Ben-Akiva & Lerman 1985). "
                "L'échelle structurelle lambda est ancrée par dichotomie au point nominal (theta_ref=0,80 ; w_trott_ref=0,45) sur les tirages v46 (C15). "
                "v58 : fourchette 6 / 10 / 14 % en S2 interne ; repère prudent = étude Lambeth LTN (-6,4 % de km voiture, forte incertitude) ; 10 % et 14 % restent des hypothèses au-dessus de cette mesure, appuyées sur le contexte local."
            ),
            "valeurs_injectees": (
                f"Mélange incrémental vs S0 (K0={K_EDP_COMFORT[0]}) : Delta_u = (1-W_trott) x max(0, P_velo(K_eff)-P_velo(K0)) x f_velo({BIKE_DIST_MIN_KM:.0f}->{BIKE_DIST_MAX_KM:.0f} km) "
                f"+ W_trott x {EDPM_PHI_CAR} x max(0, P_trott(K_eff)-P_trott(K0)) x f_trott({TROTT_DIST_MIN_KM:.0f}->{TROTT_DIST_MAX_KM:.0f} km) ; "
                f"theta actif = {THETA_EDP} (réf. calage {THETA_EDP_REF}) ; W_trott actif = {EDPM_W_TROTT:.2f} (réf. calage {EDPM_W_TROTT_REF:.2f}) ; "
                f"t_car_ref = d/{CAR_REF_SPEED_KMH:.0f} km/h x 60 + {CAR_ACCESS_MIN:.0f} min ; vitesses propres vélo {BIKE_V_KMH} km/h & trottinette {EDPM_V_KMH} km/h (+ {EDP_ACCESS_MIN:.1f} min accès) ; "
                f"K_eff(sc, r_aff) = K_confort[sc] {K_EDP_COMFORT} x (1 - (1 - {K_EDP_REP_BIKE}) x r_aff) si piste RD 20 active (lambda[0]=lambda[1], S0 pur -> Delta_u=0 naturel) ; "
                f"asymptotes ASC = {json.dumps(EDP_ASC_CAP)}. CLI : --theta-edp, --part-trottinette."
            ),
            "usage_modele": (
                "Détermine par paire OD la bascule additionnelle voiture -> vélo/trottinette induite par l'apaisement (S1..S3) et la piste cyclable RD 20 "
                "(spatialisée sur son seul bassin r_aff, active dès S0+RD20 sans fuite sur le reste de la ville), tout en laissant s'exprimer "
                "l'effet physique réel d'une variation de flotte (--part-trottinette) ou de sensibilité au temps (--theta-edp)."
            ),
            "limite_et_verification": (
                "Le 32 % de l'enquête 6t concerne des PROPRIÉTAIRES d'EDPM et non la flotte générale — d'où l'escompte PHI_CAR = 0.32/0.45 = 0.71. "
                "Combinaison multiplicative stricte (1 - s*push_TC)*(1 - s*edp_pull) garantissant des bornes physiques dans [0, 1]. "
                "Contrôle C15 : continuité <= 5 % au point de calage nominal, S0 pur à 0 %, transit régional à 0 %, bornes theta/W_trott/portée <= 8 km."
            ),
        },
        {
            "id_source": "SRC-21",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "v51 : socle local tous-motifs (hors travail), calage multi-sections avec hold-out & sensibilité",
            "source_exacte": (
                "INSEE 93001 (DEN T4 : 4 377 établ. commerce/gros/transports = 50,4 %, 844 BTP = 9,7 % ; FOR T1 : 16 678 élèves ; BPE : 55 établ. scolaires) ; "
                "ordres de grandeur EGT Île-de-France Mobilités / OMNIL (part des motifs secondaires en pointe Petite Couronne) ; "
                "API publiques OpenData CD93 (data.seinesaintdenis.fr) & Ville de Paris (opendata.paris.fr, comptages-routiers-permanents) + comptage CD93 RD 20 oct. 2022 (SRC-18)."
            ),
            "valeurs_injectees": (
                f"Socle navettes = {LOCAL_NAVETTES_EQUIV_UNITS:.1f} u. x multiplicateur tous-motifs = {float(p.get('local_all_purposes_mult', LOCAL_ALL_PURPOSES_MULT)):.2f} "
                f"-> {float(p.get('local_ref_units', LOCAL_REF_EQUIV_UNITS)):.2f} u. locales fixes (~{float(p.get('local_ref_units', LOCAL_REF_EQUIV_UNITS)) * PEAK_DEMAND_FACTOR * d_scale:.0f} véh/h en pointe, "
                f"clé {json.dumps(INSEE_LOCAL_SPLIT)}) ; sections observées rattachées : {int(p.get('n_cal_sections', 1))} en calage / "
                f"{int(p.get('n_holdout_sections', 0))} mises de côté en validation hold-out ; faisceau de sensibilité : {int(p.get('n_sens_configs', 0))} configurations testées."
            ),
            "usage_modele": (
                "Évite d'imputer les livraisons, déposes scolaires et achats locaux au transit lors du calage par différence ; sépare strictement les sections "
                "servant au calage de celles servant à la validation empirique (V03) ; mesure la stabilité des verdicts quand transit, local et pointe varient (V05)."
            ),
            "limite_et_verification": (
                "Tant que moins de 2 sections indépendantes hors calage sont disponibles (hors-ligne sans CSV complémentaire), le contrôle empirique V03 reste en WARN "
                "afin de ne jamais valider circulairement le modèle sur sa propre ancre de calage."
            ),
        },
        {
            "id_source": "SRC-22",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "v52 : spatialisation du socle local vers les axes structurants",
            "source_exacte": (
                "Hypothèse d'ingénierie de la présente étude : les axes structurants (motorway/trunk/primary/secondary) portent mécaniquement "
                "plus de trafic local que la moyenne communale (livraisons, clientèle des commerces, dessertes d'équipements) ; ordre de grandeur "
                "ancré qualitativement sur la hiérarchie de voirie OSM et le comptage RD 20 (SRC-18), sans matrice OD locale publiée."
            ),
            "valeurs_injectees": (
                f"bonus de re-échantillonnage = 1 + {float(p.get('spatialisation_bonus', LOCAL_STRUCT_BONUS)):.2f} x part de voirie structurante de l'itinéraire S0 "
                f"(pool de candidats x{LOCAL_STRUCT_OVERSAMPLE}, tirage sans remplacement A-Efraimidis-Spirakis) ; nombre de paires par catégorie et "
                f"total local ({float(p.get('local_ref_units', LOCAL_REF_EQUIV_UNITS)):.2f} u.) strictement inchangés."
            ),
            "usage_modele": (
                "Répartit spatialement le socle local tous-motifs (SRC-21) : sans elle, les axes structurants sont sous-chargés en trafic local "
                "(A/B : la baseline de km cumulés/h sur voirie de quartier est multipliée par ~x3 à bonus 0). En revanche, le flux de coupe de l'axe "
                "RD 20 est mesuré INSENSIBLE au bonus (~2 000-2 135 véh/j à bonus 0 comme à 2.0, vs 11 900 observés) : l'écart structurel de l'axe "
                "n'est donc PAS un artefact du socle local, et le diagnostic (SRC-18/22, diagnostic_axe_republique.csv) reste la référence."
            ),
            "limite_et_verification": (
                "Paramètre fixé a priori (non ajusté sur le comptage RD 20 pour éviter la circularité dénoncée en V02) ; la part structurante est mesurée "
                "sur les itinéraires S0 réels des paires tirées ; sensibilité testable via --spatialisation-locale (0 = tirage uniforme v49-v51). "
                "A/B sur 5 graines (S0 pointe, itérations MSA réduites) : plateau saturé dès bonus 0.5 (0.5 / 1.0 / 2.0 indistinguables), défaut retenu "
                "= 1.0 (poids minimal efficace) ; effet sur la variance multi-graines non distinguable à n=5 (écart-types 71-148 km/h tous bonus confondus)."
            ),
        },
        {
            "id_source": "SRC-23",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "v54 : irrigation capillaire « Toutes rues » à somme locale constante & coupure inter-carrefours",
            "source_exacte": (
                "Méthodologie d'affectation fine de quartier (couverture par chaînes entre carrefours de degré >= 3 sous contrainte de "
                "conservation stricte de la marge communale INSEE RP2023 + tous-motifs SRC-21)."
            ),
            "valeurs_injectees": (
                f"Part capillaire interne = {float(p.get('capillary_share', CAPILLARY_IRRIGATION_SHARE))*100:.0f} % du flux interne "
                f"(soit {float(p.get('capillary_share', CAPILLARY_IRRIGATION_SHARE)) * LOCAL_REF_EQUIV_UNITS * INSEE_LOCAL_SPLIT['interne']:.2f} u. "
                f"réparties sur {int(p.get('n_capillary_pairs', 0))} liaisons multi-îlots couvrant 100 % des rues circulables de G0 ; "
                f"socle local total inchangé = {float(p.get('local_ref_units', LOCAL_REF_EQUIV_UNITS)):.2f} u.)."
            ),
            "usage_modele": (
                "Évite les rues résidentielles à 0,0 véh/h dues à la sous-couverture d'un tirage Monte-Carlo de 100 paires, afin que tout test "
                "d'aménagement ponctuel ou sur une rue entière produise une variation physique observable en véh/h sans gonfler le trafic communal."
            ),
            "limite_et_verification": (
                "Testable et désactivable via --part-irrigation-capillaire 0 ; conservation comptable vérifiée par I06 et V01, parité exacte "
                "Python <-> JavaScript maintenue via le 7e champ de poids unitaire de SIM_NET.od."
            ),
        },
        {
            "id_source": "SRC-24",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "v55 : matrice domicile-travail commune-à-commune INSEE MOBPRO RP2023 (93001)",
            "source_exacte": (
                "INSEE — Base des flux de mobilité domicile-lieu de travail RP2023 (géographie au 01/01/2026, archive "
                "base-flux-mobilite-domicile-lieu-travail-2023_csv.zip filtrée sur CODGEO='93001' ou DCLT='93001' -> insee_mobpro_93001.csv)."
            ),
            "valeurs_injectees": (
                f"Statut = {str((p.get('mobpro_meta') or {}).get('status', 'non_charge'))} ; "
                f"part de courte portée (<= 4,2 km : Paris 18e/19e, Pantin, Saint-Denis, La Courneuve) : "
                f"sortants = {float((p.get('mobpro_meta') or {}).get('sortant_near_share', 0.0))*100:.1f} %, "
                f"entrants = {float((p.get('mobpro_meta') or {}).get('entrant_near_share', 0.0))*100:.1f} % ; "
                "rose azimutale à 8 secteurs (E, NE, N, NO, O, SO, S, SE) normalisée par capacité de porte."
            ),
            "usage_modele": (
                "Oriente les portes extérieures des flux echange_sortant et echange_entrant vers les vraies directions géographiques observées "
                "sans modifier le volume local fixe (27,6 u.). En mode hors-ligne sans cache local, repli transparent sur les poids capacitaires."
            ),
            "limite_et_verification": (
                "Couvre les navettes professionnelles tous modes confondus (pondérées à 80 % + 20 % isotrope pour les motifs secondaires) ; "
                "désactivable via --sans-mobpro."
            ),
        },
        {
            "id_source": "SRC-25",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "v55 : quartiers IRIS (Habitat / Activité) & population carroyée INSEE 200 m (93001)",
            "source_exacte": (
                "IGN / INSEE Contours IRIS (georef-france-iris-millesime, com_code='93001') & Données carroyées INSEE à 200 m "
                "(demographyref-france-donnees-carroyees-200m, com_code='93001') -> iris_aubervilliers_93001.csv & carreaux_200m_aubervilliers_93001.csv."
            ),
            "valeurs_injectees": (
                f"Statut = {str((p.get('iris_meta') or {}).get('status', 'non_charge'))} ; "
                f"{int((p.get('iris_meta') or {}).get('n_iris', 0))} IRIS et "
                f"{int((p.get('iris_meta') or {}).get('n_grid200', 0))} carreaux de 200 m rattachés aux nœuds internes G0."
            ),
            "usage_modele": (
                "Module la génération résidentielle res_weights selon la densité de population locale (rayon 240 m) et la typologie IRIS "
                "[remplacé en v67 par SRC-29 : les totaux par quartier viennent du recensement et de Sirene ; la densité ne joue plus qu'à l'intérieur d'un quartier]."
            ),
            "limite_et_verification": (
                "Si aucun cache ni accès réseau n'est disponible, conserve la pondération morphologique OSM v54 sans inventer de population ; "
                "désactivable via --sans-iris."
            ),
        },
        {
            "id_source": "SRC-29",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "v67 : voitures des ménages et emplois par quartier INSEE (28 IRIS)",
            "source_exacte": "INSEE, recensement 2023, base logement IRIS (ménages à une voiture, à deux ou plus) ; base Sirene de décembre 2026 (tranches d'effectif) ; IGN, contours IRIS GE.",
            "valeurs_injectees": "17 253 voitures et 36 861 emplois répartis dans 28 quartiers (quartiers_67.json).",
            "usage_modele": "Part de chaque quartier dans les trajets liés à Aubervilliers : 46 % des bouts aubervillois à un domicile (voitures), 54 % à un lieu d'activité (emplois + 0,5 x population). Total de trajets inchangé.",
            "limite_et_verification": "Emplois : milieu de la tranche d'effectif, et 25 % des agents de la mairie comptés à l'hôtel de ville (hypothèses). 460 carrefours seulement : les voitures d'un quartier partent de quelques points.",
        },
        {
            "id_source": "SRC-26",
            "statut": "SCRAPE_GEOSPATIAL",
            "statut_label": "Scrapé OSM / Overpass",
            "domaine": "v55 : interdictions et obligations de tourner OpenStreetMap (type=restriction)",
            "source_exacte": (
                "API Overpass OpenStreetMap — relations type=restriction (no_left_turn, no_right_turn, no_straight_on, no_u_turn, only_*) "
                "hors exemptions motorcar/vehicle -> cache_restrictions_osm.json & restrictions_virages_osm.csv."
            ),
            "valeurs_injectees": (
                f"{int((p.get('turn_bans_meta') or {}).get('n_relations_osm', 0))} relation(s) OSM lue(s) -> "
                f"{int((p.get('turn_bans_meta') or {}).get('n_banned_pairs', 0))} couple(s) (arête entrante -> arête sortante) interdit(s) "
                f"sur {int((p.get('turn_bans_meta') or {}).get('n_restricted_nodes', 0))} carrefour(s)."
            ),
            "usage_modele": (
                "Graphe d'états de virage sélectif (Selective Turn-State CSR) actif à l'identique en Python (scipy.sparse.csgraph & repli heapq) "
                "et dans le moteur JavaScript de carte_comparative.html : interdit les tourne-à-gauche/droite illégaux sans dédoubler les arêtes BPR."
            ),
            "limite_et_verification": (
                "Garde-fou anti-piège intégré : si un filtre modal coupe toutes les autres sorties d'un carrefour, l'interdiction incompatible est "
                "levée localement pour garantir 100 % de routabilité OD (I03). Désactivable via --sans-restrictions-virages."
            ),
        },
        {
            "id_source": "SRC-27",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "v62 : trajets en voiture entre communes, tous motifs",
            "source_exacte": "INSEE, navettes domicile-travail RP2023 (voiture) ; OMNIL / Île-de-France Mobilités, résultats détaillés de l'EGT H2020 (enquête 2018-2020), page 17 : 13,9 millions de déplacements en voiture par jour, par couronne ; EGT 2010 pour les distances et 1,28 personne par voiture.",
            "valeurs_injectees": "10,7 millions de trajets de conducteurs par jour en Île-de-France, + 18 % livraisons et VTC. Autour d'Aubervilliers : 628 000 véh/j de transit candidat, 83 000 entrants et sortants, 15 400 internes.",
            "usage_modele": "Point de départ du transit, des entrants et des sortants. L'ajustement sur comptages reste entre 0,5 et 2 par trajet, pour ne pas déformer la part des communes.",
            "limite_et_verification": "Les motifs autres que le travail sont répartis par un modèle (population, taux de voiture, emplois, distance), non observés commune par commune. Les 18 % de livraisons et VTC sont une hypothèse. Sans aucun ajustement, la demande donne déjà environ les trois quarts des comptages réels.",
        },
        {
            "id_source": "SRC-28",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "v62 : bouchon de l'A1, de l'A86 et du périphérique",
            "source_exacte": "Réseau OpenStreetMap élargi jusqu'à Roissy ; charge des voies rapides : 92 % de la capacité en pointe, 72 % hors pointe, calée sur la vitesse moyenne du périphérique (35 km/h).",
            "valeurs_injectees": "Charge fixe par tronçon = charge totale - trafic simulé à l'état actuel.",
            "usage_modele": "Une voiture qui quitte la ville pour une voie rapide s'ajoute à son trafic, allonge son temps et peut en repousser d'autres vers la ville.",
            "limite_et_verification": "Les autres automobilistes de l'A1 ne changent pas d'itinéraire. Aucune mesure du trafic GPS réel.",
        },
    ]


def export_sources_registry(path, params=None):
    """Exporte la matrice complète de traçabilité (sources officielles, données scrapées, hypothèses) en CSV UTF-8 BOM."""
    reg = build_sources_transparency_registry(params=params)
    pd.DataFrame(reg).to_csv(path, index=False, sep=";", encoding="utf-8-sig")
    return reg


# ----------------------------------------------------------------- utilitaires
def as_list(v):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return []
    return list(v) if isinstance(v, (list, tuple, set)) else [v]


def hw_types(data):
    return {str(h).replace("_link", "") for h in as_list(data.get("highway"))}


def is_structurant(data):
    return bool(hw_types(data) & STRUCTURANT)


def is_bus_corridor(data):
    if data.get("_ratp_bus_lines"):
        return True
    for key in ("bus", "psv", "trolleybus", "busway", "lanes:psv", "bus:lanes"):
        vals = {str(x).strip().lower() for x in as_list(data.get(key))}
        if vals and not (vals <= {"no", "none", "0", "false"}):
            return True
    return False


def fetch_ratp_bus_routes(poly):
    """Récupère via Overpass les lignes de bus OSM (route=bus) traversant la zone pour protéger les axes bus."""
    way_lines = {}
    try:
        minx, miny, maxx, maxy = poly.bounds
        bbox = f"{miny - 0.004:.5f},{minx - 0.005:.5f},{maxy + 0.004:.5f},{maxx + 0.005:.5f}"
        query = f'[out:json][timeout:25];(relation["type"="route"]["route"="bus"]({bbox}););out body;'
        elements = _overpass_post(query, timeout=30).get("elements", [])
        for el in elements:
            if el.get("type") != "relation":
                continue
            tags = el.get("tags") or {}
            ref_line = str(tags.get("ref") or tags.get("name") or "").strip()
            if not ref_line:
                continue
            short_ref = ref_line.split(":")[0].split("-")[0].strip()[:12]
            for m in el.get("members", []):
                if m.get("type") == "way" and m.get("ref") is not None:
                    wid = int(m["ref"])
                    way_lines.setdefault(wid, set()).add(short_ref)
    except Exception as e:
        print(f"  Lignes de bus OSM (Overpass) non chargées ({type(e).__name__}: {e})")
    return {wid: sorted(ls) for wid, ls in way_lines.items()}


def annotate_ratp_bus_ways(G, bus_way_lines):
    """Marque les arêtes du graphe empruntées par une ligne de bus OSM (par osmid de la way)."""
    matched = 0
    if not bus_way_lines:
        return matched
    for _u, _v, _k, d in G.edges(keys=True, data=True):
        osmids = [int(x) for x in as_list(d.get("osmid")) if str(x).isdigit()]
        lines_hit = []
        for oid in osmids:
            for ln_b in bus_way_lines.get(oid, ()):
                if ln_b not in lines_hit:
                    lines_hit.append(ln_b)
        if lines_hit:
            d["_ratp_bus_lines"] = lines_hit
            matched += 1
    return matched


def azimuth_sector_8(lat_p, lon_p, center=AUBER_CENTER):
    """Retourne l'indice de secteur azimutal [0..7] (E, NE, N, NO, O, SO, S, SE) autour d'Aubervilliers."""
    dy = (float(lat_p) - float(center[0])) * 111320.0
    dx = (float(lon_p) - float(center[1])) * 111320.0 * 0.657
    ang = math.atan2(dy, dx)
    return int(math.floor(((ang + math.pi / 8.0) % (2.0 * math.pi)) / (math.pi / 4.0))) % 8


def fetch_insee_mobpro_93001(here_dir=HERE, refresh=False, ttl_days=30.0):
    """Extrait la matrice domicile-travail INSEE MOBPRO RP2023 pour Aubervilliers (93001) avec cache 30 j et CSV local."""
    cache_json = os.path.join(here_dir, os.path.basename(MOBPRO_CACHE_JSON))
    local_csv = os.path.join(here_dir, os.path.basename(MOBPRO_CSV))

    if (not refresh) and os.path.exists(cache_json):
        try:
            with open(cache_json, "r", encoding="utf-8") as f:
                c_obj = json.load(f)
            age_j = max(0.0, (time.time() - float(c_obj.get("_ts", 0.0))) / 86400.0)
            if age_j <= ttl_days and c_obj.get("ok") and c_obj.get("sortant_rose"):
                print(f"  [INFO] INSEE MOBPRO RP2023 (93001) : cache disque frais utilisé ({age_j:.0f} j).")
                return c_obj
        except Exception:
            pass

    df_sub = None
    if (not refresh) and os.path.exists(local_csv):
        try:
            df_sub = pd.read_csv(local_csv, sep=";", dtype=str, encoding="utf-8-sig")
        except Exception:
            df_sub = None

    if df_sub is None:
        try:
            resp = requests.get(MOBPRO_URL_2023, timeout=35)
            resp.raise_for_status()
            with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
                csv_names = [n for n in zf.namelist() if n.lower().endswith(".csv") and "meta" not in n.lower()]
                if csv_names:
                    kept = []
                    with zf.open(csv_names[0]) as raw_f:
                        for chunk in pd.read_csv(raw_f, sep=";", dtype=str, chunksize=150000, low_memory=False):
                            chunk.columns = [str(c).strip().upper() for c in chunk.columns]
                            if "CODGEO" not in chunk.columns or "DCLT" not in chunk.columns:
                                break
                            m = (chunk["CODGEO"] == "93001") | (chunk["DCLT"] == "93001")
                            if m.any():
                                kept.append(chunk.loc[m].copy())
                    if kept:
                        df_sub = pd.concat(kept, ignore_index=True)
                        df_sub.to_csv(local_csv, index=False, sep=";", encoding="utf-8-sig")
        except Exception as e:
            if os.path.exists(cache_json):
                try:
                    with open(cache_json, "r", encoding="utf-8") as f:
                        c_exp = json.load(f)
                    if c_exp.get("ok"):
                        print(f"  [WARN] Téléchargement INSEE MOBPRO indisponible ({type(e).__name__}) : repli sur cache existant.")
                        return c_exp
                except Exception:
                    pass
            return {"ok": False, "status": "hors_ligne_sans_cache"}

    if df_sub is None or df_sub.empty:
        return {"ok": False, "status": "hors_ligne_sans_cache"}

    df_sub.columns = [str(c).strip().upper() for c in df_sub.columns]
    if "CODGEO" not in df_sub.columns or "DCLT" not in df_sub.columns:
        return {"ok": False, "status": "colonnes_invalides"}
    flux_col = next((c for c in df_sub.columns if "NBFLUX" in c), df_sub.columns[-1])
    df_sub[flux_col] = pd.to_numeric(df_sub[flux_col].astype(str).str.replace(",", ".", regex=False), errors="coerce").fillna(0.0)

    coords_map = dict(KNOWN_COMMUNE_COORDS)
    partner_totals = (
        df_sub.groupby("DCLT")[flux_col].sum().add(df_sub.groupby("CODGEO")[flux_col].sum(), fill_value=0.0)
        .sort_values(ascending=False)
    )
    for code_c in partner_totals.head(55).index.tolist():
        code_s = str(code_c).strip()
        if not code_s or code_s == "93001" or code_s in coords_map:
            continue
        try:
            rc = requests.get(
                "https://geo.api.gouv.fr/communes",
                params={"code": code_s, "fields": "centre", "format": "json"},
                timeout=4,
            )
            if rc.ok and rc.json():
                lon_c, lat_c = rc.json()[0]["centre"]["coordinates"]
                coords_map[code_s] = (float(lat_c), float(lon_c))
        except Exception:
            pass

    sort_rose = [0.0] * 8
    entr_rose = [0.0] * 8
    sort_near, sort_tot = 0.0, 0.0
    entr_near, entr_tot = 0.0, 0.0
    for cod, dcl, fl in zip(df_sub["CODGEO"], df_sub["DCLT"], df_sub[flux_col]):
        cod_s, dcl_s, fl_v = str(cod).strip(), str(dcl).strip(), float(fl)
        if fl_v <= 0.0 or cod_s == dcl_s:
            continue
        if cod_s == "93001" and dcl_s in coords_map:
            la, lo = coords_map[dcl_s]
            sort_rose[azimuth_sector_8(la, lo)] += fl_v
            sort_tot += fl_v
            if haversine(AUBER_CENTER[0], AUBER_CENTER[1], la, lo) <= 4200.0:
                sort_near += fl_v
        elif dcl_s == "93001" and cod_s in coords_map:
            la, lo = coords_map[cod_s]
            entr_rose[azimuth_sector_8(la, lo)] += fl_v
            entr_tot += fl_v
            if haversine(AUBER_CENTER[0], AUBER_CENTER[1], la, lo) <= 4200.0:
                entr_near += fl_v

    if sort_tot <= 0.0 or entr_tot <= 0.0:
        return {"ok": False, "status": "aucun_flux_geolocalise"}

    out = {
        "_ts": time.time(),
        "ok": True,
        "status": "insee_mobpro_rp2023",
        "sectors": list(SECTOR_NAMES_8),
        "sortant_rose": [round(x / sort_tot, 5) for x in sort_rose],
        "entrant_rose": [round(x / entr_tot, 5) for x in entr_rose],
        "sortant_near_share": round(sort_near / sort_tot, 4),
        "entrant_near_share": round(entr_near / entr_tot, 4),
        "n_flux_sortant_geoloc": int(round(sort_tot)),
        "n_flux_entrant_geoloc": int(round(entr_tot)),
    }
    try:
        with open(cache_json, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
    print(
        f"  [v55] INSEE MOBPRO RP2023 chargé ({out['n_flux_sortant_geoloc']:,} sortants / "
        f"{out['n_flux_entrant_geoloc']:,} entrants géolocalisés ; courte portée <=4,2 km : "
        f"{out['sortant_near_share']*100:.0f} % / {out['entrant_near_share']*100:.0f} %) -> {os.path.basename(local_csv)}".replace(",", " ")
    )
    return out


def fetch_iris_and_grid200_93001(here_dir=HERE, refresh=False, ttl_days=30.0):
    """Récupère les contours/types IRIS et les carreaux INSEE 200 m d'Aubervilliers (93001) avec cache 30 j et exports CSV."""
    cache_json = os.path.join(here_dir, os.path.basename(IRIS_GRID_CACHE_JSON))
    iris_csv = os.path.join(here_dir, os.path.basename(IRIS_CSV))
    grid_csv = os.path.join(here_dir, os.path.basename(CARREAUX_CSV))

    if (not refresh) and os.path.exists(cache_json):
        try:
            with open(cache_json, "r", encoding="utf-8") as f:
                c_obj = json.load(f)
            age_j = max(0.0, (time.time() - float(c_obj.get("_ts", 0.0))) / 86400.0)
            if age_j <= ttl_days and c_obj.get("ok"):
                print(
                    f"  [INFO] IRIS & carreaux 200 m (93001) : cache disque frais utilisé "
                    f"({c_obj.get('n_iris', 0)} IRIS, {c_obj.get('n_grid200', 0)} carreaux, {age_j:.0f} j)."
                )
                return c_obj
        except Exception:
            pass

    iris_list, grid_list = [], []
    # 1) Contours & typologie IRIS (H=Habitat, A=Activité, D=Divers)
    try:
        r_ir = requests.get(
            ODS_IRIS_URL,
            params={"where": "com_code='93001'", "limit": 100},
            timeout=15,
        )
        if r_ir.ok:
            seen_ic = set()
            for rec in (r_ir.json().get("results") or []):
                ic = str(rec.get("iris_code") or "").strip()
                if isinstance(rec.get("iris_code"), list):
                    ic = str(rec["iris_code"][0]).strip() if rec["iris_code"] else ""
                if not ic or ic in seen_ic:
                    continue
                seen_ic.add(ic)
                inm = rec.get("iris_name") or ""
                if isinstance(inm, list):
                    inm = inm[0] if inm else ""
                ityp = rec.get("iris_type") or "H"
                if isinstance(ityp, list):
                    ityp = ityp[0] if ityp else "H"
                ityp_s = str(ityp).strip().upper()[:1] or "H"
                gp = rec.get("geo_point_2d") or {}
                la = float(gp.get("lat", AUBER_CENTER[0])) if isinstance(gp, dict) else AUBER_CENTER[0]
                lo = float(gp.get("lon", AUBER_CENTER[1])) if isinstance(gp, dict) else AUBER_CENTER[1]
                ring = []
                gsh = rec.get("geo_shape")
                geom_d = gsh.get("geometry") if isinstance(gsh, dict) else None
                if isinstance(geom_d, dict):
                    gtype = geom_d.get("type")
                    coords = geom_d.get("coordinates") or []
                    if gtype == "Polygon" and coords and len(coords[0]) >= 3:
                        ring = [[round(float(pt[0]), 6), round(float(pt[1]), 6)] for pt in coords[0]]
                    elif gtype == "MultiPolygon" and coords and coords[0] and len(coords[0][0]) >= 3:
                        best_part = max(coords, key=lambda part: len(part[0]) if part else 0)
                        ring = [[round(float(pt[0]), 6), round(float(pt[1]), 6)] for pt in best_part[0]]
                iris_list.append({
                    "iris_code": ic,
                    "iris_name": str(inm).strip(),
                    "iris_type": ityp_s,
                    "lat": round(la, 6),
                    "lon": round(lo, 6),
                    "ring_lonlat": ring,
                })
            if iris_list:
                pd.DataFrame([
                    {k: v for k, v in it.items() if k != "ring_lonlat"} for it in iris_list
                ]).to_csv(iris_csv, index=False, sep=";", encoding="utf-8-sig")
    except Exception:
        pass

    # Repli éventuel sur CSV local IRIS
    if not iris_list and os.path.exists(iris_csv):
        try:
            df_i = pd.read_csv(iris_csv, sep=";", dtype=str, encoding="utf-8-sig")
            for _, r in df_i.iterrows():
                la, lo = _parse_fr_float(r.get("lat")), _parse_fr_float(r.get("lon"))
                if np.isfinite(la) and np.isfinite(lo):
                    iris_list.append({
                        "iris_code": str(r.get("iris_code") or ""),
                        "iris_name": str(r.get("iris_name") or ""),
                        "iris_type": str(r.get("iris_type") or "H").strip().upper()[:1] or "H",
                        "lat": float(la),
                        "lon": float(lo),
                        "ring_lonlat": [],
                    })
        except Exception:
            pass

    # 2) Carreaux INSEE 200 m (population & ménages)
    try:
        for off_g in (0, 100):
            r_gr = requests.get(
                ODS_GRID200_URL,
                params={"where": "com_code='93001'", "limit": 100, "offset": off_g},
                timeout=15,
            )
            if not r_gr.ok:
                break
            recs_g = r_gr.json().get("results") or []
            if not recs_g:
                break
            for rec in recs_g:
                gp = rec.get("geo_point_2d") or {}
                if not (isinstance(gp, dict) and "lat" in gp and "lon" in gp):
                    continue
                pop_v = None
                for k_p in ("ind", "ind_c", "pop", "nb_ind"):
                    if rec.get(k_p) is not None:
                        fv = _parse_fr_float(rec.get(k_p))
                        if np.isfinite(fv) and fv >= 0:
                            pop_v = float(fv)
                            break
                men_v = _parse_fr_float(rec.get("men"))
                if pop_v is None and np.isfinite(men_v) and men_v >= 0:
                    pop_v = float(men_v) * 2.45
                if pop_v is None or pop_v <= 0:
                    continue
                grid_list.append({
                    "lat": round(float(gp["lat"]), 6),
                    "lon": round(float(gp["lon"]), 6),
                    "ind": round(float(pop_v), 1),
                    "men": round(float(men_v), 1) if (np.isfinite(men_v) and men_v >= 0) else round(float(pop_v) / 2.45, 1),
                })
            if len(recs_g) < 100:
                break
        if grid_list:
            pd.DataFrame(grid_list).to_csv(grid_csv, index=False, sep=";", encoding="utf-8-sig")
    except Exception:
        pass

    if not grid_list and os.path.exists(grid_csv):
        try:
            df_g = pd.read_csv(grid_csv, sep=";", dtype=str, encoding="utf-8-sig")
            for _, r in df_g.iterrows():
                la, lo, ind_v = _parse_fr_float(r.get("lat")), _parse_fr_float(r.get("lon")), _parse_fr_float(r.get("ind"))
                if np.isfinite(la) and np.isfinite(lo) and np.isfinite(ind_v) and ind_v > 0:
                    grid_list.append({"lat": float(la), "lon": float(lo), "ind": float(ind_v), "men": float(ind_v) / 2.45})
        except Exception:
            pass

    if not iris_list and not grid_list:
        if os.path.exists(cache_json):
            try:
                with open(cache_json, "r", encoding="utf-8") as f:
                    c_exp = json.load(f)
                if c_exp.get("ok"):
                    return c_exp
            except Exception:
                pass
        return {"ok": False, "status": "hors_ligne_sans_cache", "n_iris": 0, "n_grid200": 0, "iris": [], "grid200": []}

    out = {
        "_ts": time.time(),
        "ok": True,
        "status": "iris_carreaux_insee_93001",
        "n_iris": len(iris_list),
        "n_grid200": len(grid_list),
        "iris": iris_list,
        "grid200": grid_list,
    }
    try:
        with open(cache_json, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False)
    except Exception:
        pass
    print(f"  [v55] Découpage infra-communal chargé : {len(iris_list)} IRIS & {len(grid_list)} carreaux INSEE 200 m.")
    return out


def fetch_and_attach_osm_turn_restrictions(G_full, poly, refresh=False):
    """Extrait via Overpass les interdictions/obligations de tourner OSM (type=restriction) et les rattache aux arêtes de G_full."""
    cached_rels, cached_age_j, cached_bbox = None, None, None
    if os.path.exists(RESTRICTIONS_CACHE_JSON):
        try:
            with open(RESTRICTIONS_CACHE_JSON, "r", encoding="utf-8") as f:
                c_obj = json.load(f)
            cached_age_j = max(0.0, (time.time() - float(c_obj.get("_ts", 0.0))) / 86400.0)
            cached_rels = c_obj.get("relations")
            cached_bbox = tuple(round(float(x), 5) for x in c_obj.get("bbox", ())) or None
        except Exception:
            cached_rels = None

    try:
        cur_bbox = tuple(round(float(x), 5) for x in poly.bounds)
    except Exception:
        cur_bbox = None
    same_bbox = (cached_bbox == cur_bbox) if (cached_bbox is not None and cur_bbox is not None) else False

    relations = None
    fetch_error = None
    if (not refresh) and (cached_rels is not None) and (cached_age_j is not None) and (cached_age_j <= FEUX_OSM_TTL_J) and same_bbox:
        relations = cached_rels
        print(f"  [INFO] Restrictions de virage OSM : cache disque frais utilisé ({len(relations)} relations, {cached_age_j:.0f} j).")
    else:
        try:
            minx, miny, maxx, maxy = poly.bounds
            bbox = f"{miny - 0.004:.5f},{minx - 0.005:.5f},{maxy + 0.004:.5f},{maxx + 0.005:.5f}"
            query = f'[out:json][timeout:25];relation["type"="restriction"]({bbox});out body;'
            relations = [el for el in (_overpass_post(query, timeout=35).get("elements") or []) if el.get("type") == "relation"]
            try:
                with open(RESTRICTIONS_CACHE_JSON, "w", encoding="utf-8") as f:
                    json.dump({"_ts": time.time(), "bbox": list(cur_bbox or ()), "relations": relations}, f, ensure_ascii=False)
            except Exception as exc_cache:
                print(f"  [WARN] Restrictions de virage OSM : échec écriture cache ({type(exc_cache).__name__}: {exc_cache}).")
        except Exception as e:
            fetch_error = f"{type(e).__name__}: {e}"
            if cached_rels is not None:
                print(f"  [WARN] Overpass restrictions indisponible ({fetch_error}) : repli sur cache disque ({len(cached_rels)} relations).")
                relations = cached_rels
            else:
                print(f"  [WARN] Overpass restrictions indisponible ({fetch_error}) et aucun cache disque : 0 restriction de virage chargée (SRC-26 inactif).")
                relations = []

    way_in_at_node = {}
    way_out_at_node = {}
    way_edges_all = {}
    for u, v, k, d in G_full.edges(keys=True, data=True):
        if d.get("_ferragus_virtual_we"):
            continue
        ek = (u, v, k)
        for oid in [int(x) for x in as_list(d.get("osmid")) if str(x).isdigit()]:
            way_in_at_node.setdefault(v, {}).setdefault(oid, []).append(ek)
            way_out_at_node.setdefault(u, {}).setdefault(oid, []).append(ek)
            way_edges_all.setdefault(oid, []).append(ek)

    banned_uvk = set()
    csv_rows = []
    for rel in (relations or []):
        tags = rel.get("tags") or {}
        r_type = str(tags.get("restriction:motorcar") or tags.get("restriction") or "").strip().lower()
        if not r_type:
            continue
        exc_tokens = {t.strip().lower() for t in re.split(r"[;,\s]+", str(tags.get("except") or "")) if t.strip()}
        if exc_tokens & {"motorcar", "motor_vehicle", "vehicle", "car"}:
            continue
        is_no = r_type.startswith("no_")
        is_only = r_type.startswith("only_")
        if not (is_no or is_only):
            continue

        from_ways, to_ways, via_nodes, via_ways = [], [], [], []
        for m in (rel.get("members") or []):
            role = str(m.get("role") or "").strip().lower()
            mtype = str(m.get("type") or "").strip().lower()
            ref_id = m.get("ref")
            if ref_id is None:
                continue
            rid = int(ref_id)
            if role == "from" and mtype == "way":
                from_ways.append(rid)
            elif role == "to" and mtype == "way":
                to_ways.append(rid)
            elif role == "via" and mtype == "node":
                via_nodes.append(rid)
            elif role == "via" and mtype == "way":
                via_ways.append(rid)

        if not from_ways or not to_ways:
            continue

        added_here = []
        for vn in via_nodes:
            if vn not in G_full:
                continue
            ins = [ek for fw in from_ways for ek in way_in_at_node.get(vn, {}).get(fw, ())]
            outs = [ek for tw in to_ways for ek in way_out_at_node.get(vn, {}).get(tw, ())]
            if not ins:
                continue
            if is_no and outs:
                for ei in ins:
                    for eo in outs:
                        if ei[0] != eo[1] or ("u_turn" in r_type):
                            banned_uvk.add((ei, eo))
                            added_here.append((vn, ei, eo))
            elif is_only and outs:
                out_set = set(outs)
                all_vn_outs = [
                    (u_o, v_o, k_o) for u_o, v_o, k_o, d_o in G_full.out_edges(vn, keys=True, data=True)
                    if not d_o.get("_ferragus_virtual_we")
                ]
                for ei in ins:
                    for fo in all_vn_outs:
                        if fo not in out_set and fo[1] != ei[0]:
                            banned_uvk.add((ei, fo))
                            added_here.append((vn, ei, fo))

        # Cas via=way court (terre-plein central) représenté par un seul brin (na -> nb) prolongeant uniquement from_ways
        if not added_here and via_ways and is_no:
            for vw in via_ways:
                for e_via in way_edges_all.get(vw, ()):
                    na, nb, _ = e_via
                    ins_na = [ek for fw in from_ways for ek in way_in_at_node.get(na, {}).get(fw, ())]
                    all_in_na = [ek for ek in G_full.in_edges(na, keys=True) if ek[0] != nb]
                    outs_nb = [ek for tw in to_ways for ek in way_out_at_node.get(nb, {}).get(tw, ())]
                    if ins_na and outs_nb and len(all_in_na) == len(ins_na):
                        for eo in outs_nb:
                            banned_uvk.add((e_via, eo))
                            added_here.append((nb, e_via, eo))

        if added_here:
            vn0, ei0, eo0 = added_here[0]
            csv_rows.append({
                "relation_id": rel.get("id", ""),
                "restriction": r_type,
                "from_way": from_ways[0],
                "via_node": vn0,
                "to_way": to_ways[0],
                "rue_entrante": street_name(G_full[ei0[0]][ei0[1]][ei0[2]]) if G_full.has_edge(*ei0) else "",
                "rue_sortante": street_name(G_full[eo0[0]][eo0[1]][eo0[2]]) if G_full.has_edge(*eo0) else "",
                "lat": round(float(G_full.nodes[vn0]["y"]), 6) if vn0 in G_full else "",
                "lon": round(float(G_full.nodes[vn0]["x"]), 6) if vn0 in G_full else "",
                "nb_couples_interdits": len(added_here),
            })

    pd.DataFrame(csv_rows or [{
        "relation_id": "", "restriction": "", "from_way": "", "via_node": "", "to_way": "",
        "rue_entrante": "", "rue_sortante": "", "lat": "", "lon": "", "nb_couples_interdits": 0,
    }][:0]).to_csv(RESTRICTIONS_CSV, index=False, sep=";", encoding="utf-8-sig")

    active_list = sorted(banned_uvk) if USE_TURN_RESTRICTIONS else []
    G_full.graph["turn_bans_uvk"] = active_list
    rest_nodes = {ei[1] for ei, _ in active_list}
    meta = {
        "n_relations_osm": len(relations or []),
        "n_matched_relations": len(csv_rows),
        "n_banned_pairs": len(active_list),
        "n_restricted_nodes": len(rest_nodes),
        "active": bool(USE_TURN_RESTRICTIONS),
        "fetch_error": fetch_error,
        "status": ("erreur_reseau_sans_cache" if (fetch_error and not relations) else ("repli_cache" if fetch_error else "ok")),
    }
    if active_list:
        print(
            f"  [v55] Restrictions de virage OSM actives : {len(active_list)} mouvement(s) interdit(s) sur "
            f"{len(rest_nodes)} carrefour(s) ({len(csv_rows)}/{len(relations or [])} relations rattachées) -> {os.path.basename(RESTRICTIONS_CSV)}"
        )
    return meta


def recover_osm_traffic_signals(G, poly, refresh=False):
    """Rattache aux nœuds du graphe les feux tricolores OSM situés à <= 28 m (lignes d'arrêt avant carrefour).

    v44 rév. 1 : la liste des feux Overpass est réellement servie depuis le cache disque (`cache_feux_osm.json`)
    tant qu'il est frais (<= `FEUX_OSM_TTL_J` jours) et couvre la même emprise — aucune requête réseau n'est
    alors émise, ce qui garantit la reproductibilité des runs (la première mouture v44 ne lisait le cache qu'en
    repli d'échec réseau et re-téléchargeait donc à chaque exécution, contrairement à son changelog). Le réseau
    n'est interrogé que sur `refresh=True`, cache absent/expiré ou emprise modifiée ; en cas d'échec réseau,
    repli explicite (jamais silencieux) sur le cache, même expiré.
    """
    cached_pts = None
    cached_age_j = None
    cached_bbox = None
    if os.path.exists(FEUX_OSM_CACHE):
        try:
            with open(FEUX_OSM_CACHE, "r", encoding="utf-8") as f:
                _cache = json.load(f)
            cached_age_j = max(0.0, (time.time() - float(_cache.get("_ts", 0.0))) / 86400.0)
            if _cache.get("sig_pts"):
                cached_pts = [(float(a), float(b)) for a, b in _cache["sig_pts"]]
                cached_bbox = tuple(round(float(x), 5) for x in _cache.get("bbox", ())) or None
        except Exception:
            cached_pts, cached_age_j, cached_bbox = None, None, None
    try:
        cur_bbox = tuple(round(float(x), 5) for x in poly.bounds)
    except Exception:
        cur_bbox = None
    same_bbox = (cached_bbox == cur_bbox) if (cached_bbox is not None and cur_bbox is not None) else False
    cache_fresh = ((not refresh) and cached_pts is not None and cached_age_j is not None
                   and cached_age_j <= FEUX_OSM_TTL_J and same_bbox)
    sig_pts = None
    if cache_fresh:
        sig_pts = cached_pts
        print(f"  [INFO] Feux tricolores OSM : cache disque frais utilisé (âge {cached_age_j:.0f} j <= "
              f"{FEUX_OSM_TTL_J:.0f} j, même emprise) — aucune requête Overpass émise (--refresh pour forcer).")
    else:
        try:
            minx, miny, maxx, maxy = poly.bounds
            bbox = f"{miny - 0.002:.5f},{minx - 0.003:.5f},{maxy + 0.002:.5f},{maxx + 0.003:.5f}"
            query = f'[out:json][timeout:20];node["highway"="traffic_signals"]({bbox});out body;'
            sig_pts = [(float(el["lat"]), float(el["lon"])) for el in _overpass_post(query, timeout=30).get("elements", []) if "lat" in el and "lon" in el]
            try:
                with open(FEUX_OSM_CACHE, "w", encoding="utf-8") as f:
                    json.dump({"_ts": time.time(), "bbox": [round(float(x), 5) for x in poly.bounds], "sig_pts": sig_pts}, f)
            except Exception:
                pass
        except Exception as e:
            if cached_pts and (cached_bbox is None or same_bbox):
                print(f"  [WARN] Overpass indisponible ({type(e).__name__}) : feux tricolores issus du cache disque "
                      f"(âge {cached_age_j:.0f} j) — run reproductible avec l'état OSM de cette date.")
                sig_pts = cached_pts
            else:
                print(f"  [WARN] Feux tricolores OSM indisponibles ({type(e).__name__}) et aucun cache disque : les délais "
                      "de carrefour de ce run ne sont pas reproductibles. Relancez plus tard ou vérifiez la connexion.")
                return 0
    if not sig_pts:
        return 0
    added = 0
    for n, nd in G.nodes(data=True):
        nlat, nlon = float(nd["y"]), float(nd["x"])
        if any(haversine(nlat, nlon, slat, slon) <= 28.0 for slat, slon in sig_pts):
            existing = [str(x) for x in as_list(nd.get("highway"))]
            if "traffic_signals" not in existing:
                nd["highway"] = (existing + ["traffic_signals"]) if existing else "traffic_signals"
                added += 1
    return added


def _is_osm_oneway(data):
    for v in as_list(data.get("oneway")):
        if isinstance(v, bool):
            return v
        if str(v).strip().lower() in ("yes", "true", "1", "-1"):
            return True
    return False


def is_residential(data):
    return "residential" in hw_types(data) and not is_structurant(data)


def street_name(data):
    names = [str(n) for n in as_list(data.get("name"))]
    return " / ".join(dict.fromkeys(names)) if names else ""


def _norm_ascii(s):
    s_nfd = unicodedata.normalize("NFD", str(s or "").lower())
    return "".join(ch for ch in s_nfd if unicodedata.category(ch) != "Mn")


def is_aubervilliers_republique_name(name_str):
    n = _norm_ascii(name_str)
    return ("republique" in n) and ("avenue" in n or "av." in n or "av " in n)


def is_ferragus_name(name_str):
    return "ferragus" in _norm_ascii(name_str)


def offset_latlon_polyline(pts, offset_m):
    """
    Décale latéralement une polyligne [(lat, lon), ...] de `offset_m` mètres
    (>0 = rive droite dans le sens de parcours ; <0 = rive gauche) pour figurer
    distinctement la voie bus à contre-sens (rive NE) et la piste cyclable 2 sens (rive SO).
    """
    if not pts or len(pts) < 2 or abs(offset_m) < 0.1:
        return pts
    cos_lat = 0.657
    m_per_deg_lat = 111320.0
    m_per_deg_lon = 111320.0 * cos_lat
    out = []
    n_pts = len(pts)
    for i in range(n_pts):
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n_pts - 1, i + 1)]
        dx = (p_next[1] - p_prev[1]) * m_per_deg_lon
        dy = (p_next[0] - p_prev[0]) * m_per_deg_lat
        norm = math.hypot(dx, dy)
        if norm < 1e-6:
            out.append([pts[i][0], pts[i][1]])
            continue
        # Normale unitaire à droite du vecteur (dx, dy) : (dy/norm, -dx/norm)
        nx_m = (dy / norm) * offset_m
        ny_m = (-dx / norm) * offset_m
        out.append([
            round(float(pts[i][0] + ny_m / m_per_deg_lat), 6),
            round(float(pts[i][1] + nx_m / m_per_deg_lon), 6),
        ])
    return out


def ensure_ferragus_report_edges(G_full):
    """
    Garantit que la rue Ferragus possède bien les brins orientés Ouest -> Est (Av. Victor Hugo -> Av. de la République)
    nécessaires au report de circulation étudié par l'étude de pôle Gare M15. Si OSM ne comporte qu'un sens unique
    Est -> Ouest, on crée l'arête inverse marquée `_ferragus_virtual_we = True` (fermée par défaut dans S0..S3,
    ouverte uniquement lorsque la variante Parvis Mairie est activée).
    """
    to_add = []
    for u, v, k, d in G_full.edges(keys=True, data=True):
        if not is_ferragus_name(street_name(d)):
            continue
        dx = G_full.nodes[v]["x"] - G_full.nodes[u]["x"]
        if dx < -1e-7 and not G_full.has_edge(v, u):
            rev_d = dict(d)
            if rev_d.get("geometry") is not None:
                pts = list(rev_d["geometry"].coords)[::-1]
                rev_d["geometry"] = LineString(pts)
            rev_d["oneway"] = False
            rev_d["_ferragus_virtual_we"] = True
            to_add.append((v, u, rev_d))
    for u_new, v_new, attr_new in to_add:
        if not G_full.has_edge(u_new, v_new):
            G_full.add_edge(u_new, v_new, **attr_new)


def identify_republique_edges(G_full, G0, inside_nodes=None):
    """
    Identifie les composantes du projet départemental RD 20 (Avenue de la République à Aubervilliers) :
      - `forbid` : sens Quatre-Chemins -> Mairie, interdit aux voitures/PL mais CONSERVÉ en voie dédiée aux BUS à contre-sens ;
      - `keep`   : sens Mairie -> Quatre-Chemins, maintenu à 1 voie générale apaisée + piste cyclable 2 sens rive SO ;
      - `vhugo`  : approches du carrefour Avenue Victor Hugo / Mairie, décongestionné par la suppression du flux auto 4C -> Mairie ;
      - `parvis` : barreau de l'avenue devant la Mairie situé strictement en amont (NO) du carrefour avec la rue Ferragus ;
      - `ferragus_virtual_we` : brins virtuels Ouest -> Est de la rue Ferragus ouverts uniquement en variante Parvis Mairie ;
      - `ferragus_pairs` : tronçons de la rue Ferragus préservés des coupures automatiques S1/S2.
    """
    in_set = set(inside_nodes) if inside_nodes is not None else set(G0.nodes)
    vx_m2q = (QUATRE_CHEMINS_COORDS[1] - MAIRIE_COORDS[1]) * 0.657
    vy_m2q = QUATRE_CHEMINS_COORDS[0] - MAIRIE_COORDS[0]
    norm_m2q = max(1e-9, math.hypot(vx_m2q, vy_m2q))
    ux_m2q, uy_m2q = vx_m2q / norm_m2q, vy_m2q / norm_m2q

    def _axis_proj_m(lat_p, lon_p):
        dx_m = (lon_p - MAIRIE_COORDS[1]) * 111320.0 * 0.657
        dy_m = (lat_p - MAIRIE_COORDS[0]) * 111320.0
        return dx_m * ux_m2q + dy_m * uy_m2q

    cand_forbid = []
    rep_keep = set()
    ferragus_pairs = set()
    ferragus_nodes = set()
    ferragus_virtual_we = set()

    for u, v, k, d in G_full.edges(keys=True, data=True):
        nm = street_name(d)
        if d.get("_ferragus_virtual_we"):
            ferragus_virtual_we.add((u, v, k))
        if is_ferragus_name(nm):
            ferragus_pairs.add(frozenset((u, v)))
            ferragus_nodes.add(u)
            ferragus_nodes.add(v)
        if not is_aubervilliers_republique_name(nm):
            continue
        lat_m = 0.5 * (G_full.nodes[u]["y"] + G_full.nodes[v]["y"])
        lon_m = 0.5 * (G_full.nodes[u]["x"] + G_full.nodes[v]["x"])
        in_corridor = (48.9015 <= lat_m <= 48.9175) and (2.3795 <= lon_m <= 2.3995)
        if not ((u in in_set or v in in_set) and lat_m <= 48.9185) and not in_corridor:
            continue
        dx = (G_full.nodes[v]["x"] - G_full.nodes[u]["x"]) * 0.657
        dy = G_full.nodes[v]["y"] - G_full.nodes[u]["y"]
        dot = dx * vx_m2q + dy * vy_m2q
        if dot < -1e-9:
            cand_forbid.append((u, v, k))
        else:
            rep_keep.add((u, v, k))

    def _endpoints_ok(G_chk, u_c, v_c):
        return any(True for _ in G_chk.out_edges(u_c)) and any(True for _ in G_chk.in_edges(v_c))

    G0_clean = G0.copy()
    Gf_clean = G_full.copy()
    for uv_k in ferragus_virtual_we:
        if G0_clean.has_edge(*uv_k):
            G0_clean.remove_edge(*uv_k)
        if Gf_clean.has_edge(*uv_k):
            Gf_clean.remove_edge(*uv_k)

    rep_forbid = set()
    if cand_forbid:
        G0_test = G0_clean.copy()
        Gf_test = Gf_clean.copy()
        for u, v, k in cand_forbid:
            if G0_test.has_edge(u, v, k):
                G0_test.remove_edge(u, v, k)
            if Gf_test.has_edge(u, v, k):
                Gf_test.remove_edge(u, v, k)
        all_ep_ok = all(_endpoints_ok(Gf_test, u, v) for u, v, _ in cand_forbid)
        if all_ep_ok and (G0_test.number_of_nodes() == 0 or nx.is_strongly_connected(G0_test)):
            rep_forbid = set(cand_forbid)
        else:
            G0_step = G0_clean.copy()
            Gf_step = Gf_clean.copy()
            for u, v, k in cand_forbid:
                bak0 = dict(G0_step[u][v][k]) if G0_step.has_edge(u, v, k) else None
                bakf = dict(Gf_step[u][v][k]) if Gf_step.has_edge(u, v, k) else None
                if bak0 is not None:
                    G0_step.remove_edge(u, v, k)
                if bakf is not None:
                    Gf_step.remove_edge(u, v, k)
                if ((bak0 is None) or nx.is_strongly_connected(G0_step)) and _endpoints_ok(Gf_step, u, v):
                    rep_forbid.add((u, v, k))
                else:
                    if bak0 is not None:
                        G0_step.add_edge(u, v, k, **bak0)
                    if bakf is not None:
                        Gf_step.add_edge(u, v, k, **bakf)

    rep_nodes = {u for u, v, _ in (rep_keep | rep_forbid)} | {v for u, v, _ in (rep_keep | rep_forbid)}
    vhugo_junction_nodes = set()
    for n in G_full.nodes:
        dn_m = haversine(G_full.nodes[n]["y"], G_full.nodes[n]["x"], MAIRIE_COORDS[0], MAIRIE_COORDS[1])
        if dn_m <= 220.0:
            touches_vh = any(
                "victor hugo" in _norm_ascii(street_name(d)) or "mairie" in _norm_ascii(street_name(d))
                or "roosevelt" in _norm_ascii(street_name(d))
                for _, _, d in list(G_full.in_edges(n, data=True)) + list(G_full.out_edges(n, data=True))
            )
            if touches_vh or n in rep_nodes:
                vhugo_junction_nodes.add(n)

    rep_vhugo = set()
    for u, v, k, _ in G_full.edges(keys=True, data=True):
        if v in vhugo_junction_nodes and (u, v, k) not in rep_forbid:
            rep_vhugo.add((u, v, k))

    # Barreau devant la Mairie : strictement en amont (au NO) du débouché de la rue Ferragus sur l'avenue de la République
    rep_ferragus_junc = rep_nodes & ferragus_nodes
    if rep_ferragus_junc:
        max_parvis_proj = max(_axis_proj_m(G_full.nodes[n]["y"], G_full.nodes[n]["x"]) for n in rep_ferragus_junc) + 4.0
    elif ferragus_nodes:
        max_parvis_proj = max(_axis_proj_m(G_full.nodes[n]["y"], G_full.nodes[n]["x"]) for n in ferragus_nodes) + 10.0
    else:
        max_parvis_proj = 165.0

    cand_parvis = []
    for u, v, k in sorted(rep_keep):
        lat_u, lon_u = G_full.nodes[u]["y"], G_full.nodes[u]["x"]
        lat_v, lon_v = G_full.nodes[v]["y"], G_full.nodes[v]["x"]
        lat_m, lon_m = 0.5 * (lat_u + lat_v), 0.5 * (lon_u + lon_v)
        proj_v = _axis_proj_m(lat_v, lon_v)
        if haversine(lat_m, lon_m, MAIRIE_COORDS[0], MAIRIE_COORDS[1]) <= 210.0 and proj_v <= max_parvis_proj:
            cand_parvis.append((u, v, k))

    rep_parvis = set()
    if cand_parvis:
        G0_p = G0.copy()
        Gf_p = G_full.copy()
        for u, v, k in rep_forbid:
            if G0_p.has_edge(u, v, k):
                G0_p.remove_edge(u, v, k)
            if Gf_p.has_edge(u, v, k):
                Gf_p.remove_edge(u, v, k)
        for u, v, k in cand_parvis:
            bak0 = dict(G0_p[u][v][k]) if G0_p.has_edge(u, v, k) else None
            bakf = dict(Gf_p[u][v][k]) if Gf_p.has_edge(u, v, k) else None
            if bak0 is not None:
                G0_p.remove_edge(u, v, k)
            if bakf is not None:
                Gf_p.remove_edge(u, v, k)
            if ((bak0 is None) or nx.is_strongly_connected(G0_p)) and _endpoints_ok(Gf_p, u, v):
                rep_parvis.add((u, v, k))
            else:
                if bak0 is not None:
                    G0_p.add_edge(u, v, k, **bak0)
                if bakf is not None:
                    Gf_p.add_edge(u, v, k, **bakf)

    return {
        "forbid": rep_forbid,
        "keep": rep_keep,
        "vhugo": rep_vhugo,
        "parvis": rep_parvis,
        "ferragus_virtual_we": ferragus_virtual_we,
        "ferragus_pairs": ferragus_pairs,
    }


def haversine(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi = p2 - p1
    dl = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return float(2 * r * np.arcsin(np.sqrt(a)))


def largest_scc(G):
    try:
        return ox.truncate.largest_component(G, strongly=True)
    except AttributeError:
        return ox.utils_graph.get_largest_component(G, strongly=True)


def lenteur(d):
    """v73 : une rue locale se parcourt moins vite que sa limite (stationnement, croisements, ralentisseurs) :
    secondes perdues par mètre, en plus du temps à la vitesse limite. LENTEUR 2 = 15 km/h réels dans une rue à 30, 12 dans une rue à 20."""
    return 0.0 if is_structurant(d) else (LENTEUR.get(main_type(d), 1.0) - 1.0) * 3.6 / 30.0


def set_travel_time(data):
    speed = float(data.get("speed_kph") or 30.0)
    length_m = float(data.get("length", 50.0))
    j_delay = float(data.get("junction_delay", 0.0))
    data["travel_time"] = length_m / (max(5.0, speed) / 3.6) + length_m * lenteur(data) + j_delay


def apply_intersection_delays(G, factor=1.0):
    """
    Intègre les temps de perte réalistes aux carrefours urbains :
      - Feu tricolore OSM (highway=traffic_signals) : 12 s
      - Croisement majeur entre deux axes structurants distincts : 8 s
      - Stop / cédez-le-passage ou débouché d'une voie locale sur un axe structurant : 7 s
      - Carrefour local (priorité à droite / ralentissement) hors axe structurant : 3.5 s
      - Simple rue latérale le long d'un axe structurant prioritaire : 0.5 s
      - Voie rapide / autoroute (motorway, trunk) sans feu : 0 s
    """
    node_neighbors = {
        n: (set(G.successors(n)) | set(G.predecessors(n))) - {n}
        for n in G.nodes
    }
    node_struct_streets = {n: set() for n in G.nodes}
    node_has_struct = {n: False for n in G.nodes}
    for u, v, d in G.edges(data=True):
        if is_structurant(d):
            node_has_struct[u] = True
            node_has_struct[v] = True
            nm = street_name(d) or f"{min(u, v)}_{max(u, v)}"
            node_struct_streets[u].add(nm)
            node_struct_streets[v].add(nm)

    for u, v, k, d in G.edges(keys=True, data=True):
        delay = 0.0
        deg = len(node_neighbors.get(v, ()))
        if factor > 0 and deg >= 3:
            nd = G.nodes[v]
            nhw = {str(x).lower() for x in as_list(nd.get("highway"))}
            edge_is_motorway = bool(hw_types(d) & {"motorway", "trunk"})
            edge_is_struct = is_structurant(d)
            if edge_is_motorway and "traffic_signals" not in nhw:
                delay = 0.0
            elif "traffic_signals" in nhw:
                delay = 12.0
            elif "stop" in nhw or "give_way" in nhw:
                delay = 7.0
            elif edge_is_struct:
                delay = 8.0 if len(node_struct_streets.get(v, ())) >= 2 else 0.5
            else:
                delay = 7.0 if node_has_struct.get(v, False) else 3.5
        d["junction_delay"] = round(delay * float(factor), 2)
        set_travel_time(d)


def redirection_cost(data, hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT):
    """
    Calcule le coût généralisé de redirection d'une arête :
    - conserve `travel_time` inchangé pour l'évaluation des temps de parcours réels
    - applique une pénalité hiérarchique modulée selon le type de voie (`main_type(data)`)
      afin d'orienter les flux de transit / report vers les axes structurants plutôt que
      les rues résidentielles ou voies apaisées.
    """
    tt = float(data.get("travel_time", float(data.get("length", 50)) / (30.0 / 3.6)))
    if hierarchy_weight <= 0:
        return tt
    h_pen = HWY_REDIRECTION_PENALTY.get(main_type(data), 0.5)
    return tt * max(0.2, 1.0 + hierarchy_weight * h_pen)


# v62 : trajets touchant Aubervilliers, demande tous motifs calée sur l'enquête EGT 2018-2020 + 18 % livraisons et VTC (hypothèse) :
#   41 500 sortants + 41 500 entrants + 15 400 internes par jour, dont la part `part_pointe` à l'heure de pointe (v80 : 7 %, soit 39,9 unités ; 8,5 % et 48,4 unités avant)
LOCAL_SPLIT_62 = {"echange_sortant": 0.421795, "echange_entrant": 0.421795, "interne": 0.15641}


def compute_local_base_profile(mult_all_purposes=None):
    """Calcule (local_units, local_split) en combinant navettes INSEE (20,0 u.) et motifs secondaires locaux (v51)."""
    u_nav = float(LOCAL_NAVETTES_EQUIV_UNITS)
    m_all = max(0.75, float(LOCAL_ALL_PURPOSES_MULT if mult_all_purposes is None else mult_all_purposes))
    u_tot = round(u_nav * m_all, 4)
    if m_all <= 1.0:
        sp = dict(INSEE_NAVETTES_SPLIT)
    else:
        u_sec = max(0.0, u_tot - u_nav)
        s_out = round((u_nav * INSEE_NAVETTES_SPLIT["echange_sortant"] + u_sec * LOCAL_SECONDARY_SPLIT["echange_sortant"]) / u_tot, 6)
        s_in = round((u_nav * INSEE_NAVETTES_SPLIT["echange_entrant"] + u_sec * LOCAL_SECONDARY_SPLIT["echange_entrant"]) / u_tot, 6)
        s_int = round(max(0.0, 1.0 - s_out - s_in), 6)
        sp = {"echange_sortant": s_out, "echange_entrant": s_in, "interne": s_int}
    if mult_all_purposes is None or m_all > 1.0:   # v62 : répartition de la demande tous motifs (journée, deux sens équilibrés)
        sp = dict(LOCAL_SPLIT_62)
    return u_tot, sp


def build_shares_from_units(transit_units=None, local_units=None, local_split=None):
    """Calcule les parts résultantes des 4 flux à partir du socle local fixe tous-motifs et des unités de transit."""
    u_tr = max(0.0, float(TRANSIT_EQUIV_UNITS if transit_units is None else transit_units))
    u_loc = max(0.0, float(LOCAL_REF_EQUIV_UNITS if local_units is None else local_units))
    sp = local_split or INSEE_LOCAL_SPLIT
    u_out = u_loc * float(sp["echange_sortant"])
    u_in = u_loc * float(sp["echange_entrant"])
    u_int = u_loc * float(sp["interne"])
    tot = max(1e-9, u_tr + u_out + u_in + u_int)
    return {
        "transit_pur": round(u_tr / tot, 6),
        "echange_sortant": round(u_out / tot, 6),
        "echange_entrant": round(u_in / tot, 6),
        "interne": round(u_int / tot, 6),
    }


def compute_cat_total_units(flow_shares=None, local_fixed=True, transit_units=None, local_units=None, local_split=None):
    """
    Retourne les unités absolues de demande par catégorie sur le socle fixe INSEE RP2023 + tous motifs (v51) :
      - Socle local `LOCAL_REF_EQUIV_UNITS` (27,6 u. au nominal = 20,0 u. navettes + 7,6 u. VUL/école/achats) ;
      - Transit extérieur `TRANSIT_EQUIV_UNITS` (calibré hors jeu de validation hold-out).
    """
    if flow_shares is not None and (
        set(flow_shares.keys()) == {"transit_pur"} and float(flow_shares.get("transit_pur", 0.0)) > 0.0
    ):
        u_only_tr = float(TRANSIT_EQUIV_UNITS if transit_units is None else transit_units)
        return {
            "transit_pur": max(1.0, u_only_tr),
            "echange_sortant": 0.0,
            "echange_entrant": 0.0,
            "interne": 0.0,
        }
    loc_tot = max(0.0, float(LOCAL_REF_EQUIV_UNITS if local_units is None else local_units))
    sp = local_split or INSEE_LOCAL_SPLIT
    if transit_units is not None:
        u_tr = max(0.0, float(transit_units))
    elif flow_shares is not None and "transit_units" in flow_shares:
        u_tr = max(0.0, float(flow_shares["transit_units"]))
    else:
        u_tr = max(0.0, float(TRANSIT_EQUIV_UNITS))
    return {
        "transit_pur": u_tr,
        "echange_sortant": loc_tot * float(sp["echange_sortant"]),
        "echange_entrant": loc_tot * float(sp["echange_entrant"]),
        "interne": loc_tot * float(sp["interne"]),
    }


def compute_pair_pendular_cos(lat_o, lon_o, lat_d, lon_d):
    """Cosinus directionnel [-1..+1] avec l'axe pendulaire vers Paris / Pleyel (NE -> SO)."""
    dy_m = (lat_d - lat_o) * 111320.0
    dx_m = (lon_d - lon_o) * 111320.0 * 0.657
    dist_m = float(np.hypot(dx_m, dy_m))
    if dist_m < 250.0:
        return 0.0
    ux, uy = -0.65, -0.76
    return round(float(max(-1.0, min(1.0, (dx_m * ux + dy_m * uy) / dist_m))), 3)


def compute_pairs_pendular_cos(G_ref, pairs_by_cat):
    out = {}
    for c_name, plist in pairs_by_cat.items():
        arr = []
        for o, dst in plist:
            if o in G_ref and dst in G_ref:
                arr.append(compute_pair_pendular_cos(
                    G_ref.nodes[o]["y"], G_ref.nodes[o]["x"],
                    G_ref.nodes[dst]["y"], G_ref.nodes[dst]["x"],
                ))
            else:
                arr.append(0.0)
        out[c_name] = arr
    return out





def geom_to_latlon_coords(geom):
    if geom is None or geom.is_empty:
        return []
    if isinstance(geom, LineString):
        pts = list(geom.coords)
    elif isinstance(geom, MultiLineString):
        pts = [pt for part in geom.geoms for pt in part.coords]
    else:
        pts = list(getattr(geom, "coords", []))
    out = []
    for xy in pts:
        if len(xy) >= 2 and np.isfinite(xy[0]) and np.isfinite(xy[1]):
            out.append([round(float(xy[1]), 6), round(float(xy[0]), 6)])
    return out


def fmt_delta_badge(val, suffix="%", invert_good=False):
    """Formate une variation numérique avec code couleur (vert = gain / baisse, rouge = hausse)."""
    fval = float(val)
    if abs(fval) < 0.05:
        txt = f"0,0 {suffix}" if suffix == "%" else f"0,0 {suffix}"
        return f"<span style='color:#64748b'>{txt}</span>"
    is_pos = fval > 0
    is_good = (not is_pos) if not invert_good else is_pos
    color = "#15803d" if is_good else "#dc2626"
    if suffix == "%":
        txt = f"{fval:+.1f} %".replace(".", ",")
    else:
        txt = f"{fval:+.1f} {suffix}".replace(".", ",")
    return f"<span style='color:{color};font-weight:600'>{txt}</span>"


def safe_json(obj):
    raw = json.dumps(obj, allow_nan=False, ensure_ascii=False)
    return (
        raw.replace("</", "<\\/")
           .replace("\u2028", "\\u2028")
           .replace("\u2029", "\\u2029")
    )


# ------------------------------------------------------------- chargement graphe
def load_sensitive_pois(poly):
    pois = []
    try:
        tags = {
            "amenity": list(SENSITIVE_AMENITIES),
            "leisure": list(SENSITIVE_LEISURE),
        }
        gdf = ox.features_from_polygon(poly, tags=tags)
        if gdf is not None and not gdf.empty:
            for _, row in gdf.iterrows():
                geom = row.geometry
                if geom is None or geom.is_empty:
                    continue
                pt = geom.centroid if geom.geom_type != "Point" else geom
                kind = row.get("amenity") if pd.notna(row.get("amenity")) else row.get("leisure")
                nom = row.get("name") if pd.notna(row.get("name")) else str(kind or "Équipement")
                pois.append({
                    "lat": float(pt.y),
                    "lon": float(pt.x),
                    "type": str(kind or "équipement"),
                    "nom": str(nom),
                })
    except Exception as e:
        print(f"  Équipements sensibles OSM non chargés ({type(e).__name__}: {e})")
    return pois


OUTER_KEEP_HWY = {"motorway", "trunk", "primary", "secondary", "tertiary"}


def prune_outer_minor_roads(G_raw, poly):
    """
    Conserve 100 % de la voirie (y compris résidentielle) dans Aubervilliers + frange de ~380 m,
    et élague au-delà uniquement les micro-rues résidentielles lointaines des communes voisines
    afin de garder tous les axes de contournement (A1, Périphérique, RN2, D932, collecteurs)
    tout en garantissant une carte HTML légère et un recalcul JS temps réel (< 0,3 s).
    """
    G = G_raw.copy()
    inner_zone = poly.buffer(INNER_DETAIL_BUFFER_DEG)
    ids = list(G.nodes)
    if not ids:
        return G
    xs = np.array([G.nodes[n]["x"] for n in ids])
    ys = np.array([G.nodes[n]["y"] for n in ids])
    in_inner = {n for n, ok in zip(ids, shapely.contains_xy(inner_zone, xs, ys)) if ok}

    to_remove = []
    for u, v, k, d in G.edges(keys=True, data=True):
        if u in in_inner or v in in_inner:
            continue
        if not (hw_types(d) & OUTER_KEEP_HWY):
            to_remove.append((u, v, k))

    if to_remove:
        for u, v, k in to_remove:
            if G.has_edge(u, v, k):
                G.remove_edge(u, v, k)
        # Supprime les nœuds externes isolés après élagage
        isolated = [
            n for n in list(G.nodes)
            if n not in in_inner and len(list(G.successors(n))) == 0 and len(list(G.predecessors(n))) == 0
        ]
        for n in isolated:
            if hasattr(G, "remove_node"):
                G.remove_node(n)
    return G


def load_graph(refresh=False):
    if os.path.exists(CACHE_PATH) and not refresh:
        with open(CACHE_PATH, "rb") as f:
            cache = pickle.load(f)
        poly_cached = wkt.loads(cache["poly"])
        G_cached = prune_outer_minor_roads(cache["G"], poly_cached)
        bus_ways_c = cache.get("bus_ways")
        if bus_ways_c:
            annotate_ratp_bus_ways(G_cached, bus_ways_c)
        for _u, _v, _k, _d in G_cached.edges(keys=True, data=True):
            if "peripherique" in _norm_ascii(street_name(_d)) and "trunk" in hw_types(_d):
                _d["speed_kph"] = min(float(_d.get("speed_kph") or 50.0), 50.0) if ESSAI_SOURCE != "periph70" else 70.0
                set_travel_time(_d)
        print(
            f"Réseau chargé depuis le cache ({G_cached.number_of_nodes()} nœuds, {G_cached.number_of_edges()} arêtes utiles). "
            "Utilisez --refresh pour retélécharger."
        )
        return G_cached, poly_cached, cache.get("pois", [])

    print("Téléchargement du réseau routier d'Aubervilliers + grands axes régionaux (OSM)...")
    try:
        extra_way_tags = ["bus", "psv", "trolleybus", "busway", "lanes:psv", "bus:lanes"]
        cur_way_tags = list(getattr(ox.settings, "useful_tags_way", []))
        for tg in extra_way_tags:
            if tg not in cur_way_tags:
                cur_way_tags.append(tg)
        ox.settings.useful_tags_way = cur_way_tags
        ox.settings.http_user_agent = HTTP_HEADERS["User-Agent"]
    except Exception as exc_ox:
        print(f"  [WARN] Configuration OSMnx partielle ({type(exc_ox).__name__}: {exc_ox})")
    poly = ox.geocode_to_gdf("Aubervilliers, France").geometry.iloc[0]
    zone_interne = poly.buffer(INNER_DETAIL_BUFFER_DEG)
    zone_etendue = poly.buffer(EXT_BUFFER_DEG)
    print(
        f"  Périmètre : détail complet sur Aubervilliers + ~{int(round(INNER_DETAIL_BUFFER_DEG * 111000))} m, "
        f"axes structurants/collecteurs jusqu'à ~{int(round(EXT_BUFFER_DEG * 111000))} m (A1, axes limitrophes)"
    )
    # v56 : simplify=False avant nx.compose(), élagage puis simplify_graph() UNIQUE — élimine les arêtes
    # « raccourcis fantômes » de G_outer superposées aux tronçons courts de G_inner.
    G_inner = ox.graph_from_polygon(zone_interne, custom_filter=DRIVE_FILTER, simplify=False, truncate_by_edge=True)
    G_outer = ox.graph_from_polygon(zone_etendue, custom_filter=MAJOR_DRIVE_FILTER, simplify=False, truncate_by_edge=True)
    G_raw = prune_outer_minor_roads(nx.compose(G_outer, G_inner), poly)
    G = ox.simplify_graph(G_raw)
    G = ox.add_edge_speeds(G, hwy_speeds=HWY_SPEEDS, fallback=30)
    for _u, _v, _k, _d in G.edges(keys=True, data=True):
        if "peripherique" in _norm_ascii(street_name(_d)) and "trunk" in hw_types(_d):
            _d["speed_kph"] = min(float(_d.get("speed_kph") or 50.0), 50.0)
    G = ox.add_edge_travel_times(G)
    pois = load_sensitive_pois(poly)
    bus_ways = fetch_ratp_bus_routes(poly)
    annotate_ratp_bus_ways(G, bus_ways)
    print(
        f"  {G.number_of_nodes()} nœuds, {G.number_of_edges()} arêtes, "
        f"{len(pois)} équipements sensibles"
    )
    with open(CACHE_PATH, "wb") as f:
        pickle.dump({"G": G, "poly": poly.wkt, "pois": pois, "bus_ways": bus_ways}, f)
    return G, poly, pois


def appliquer_corrections_rues(G):
    """v83 : corrige le réseau d'OpenStreetMap avec `corrections_rues.csv` (une ligne = une correction, avec sa source).
    type_voie : change la catégorie de la rue (`ancienne_valeur` -> `valeur`) et sa vitesse. double_sens : ajoute le sens
    manquant entre deux carrefours ; `valeur` = nombre de voies des deux sens réunis. Mettre actif à 0 pour annuler une ligne."""
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "corrections_rues.csv")
    with open(chemin, encoding="utf-8-sig") as f:
        lignes = [l for l in csv.DictReader(f, delimiter=";") if l["actif"] == "1"]
    for l in lignes:
        noms = lambda d: d.get("name") if isinstance(d.get("name"), list) else [d.get("name")]
        n = 0
        if l["action"] == "type_voie":
            for _u, _v, _k, d in G.edges(keys=True, data=True):
                if l["rue"] in noms(d) and d.get("highway") == l["ancienne_valeur"]:
                    d["highway"] = l["valeur"]
                    if l["vitesse"]:
                        d["speed_kph"] = float(l["vitesse"])
                    set_travel_time(d)
                    n += 1
        elif l["action"] == "double_sens":
            a, b = int(l["noeud_a"]), int(l["noeud_b"])
            if G.has_edge(a, b) and G.has_edge(b, a):
                print(f"  Correction déjà présente dans OpenStreetMap, à retirer du tableau : {l['rue']} {a}-{b}")
                continue
            u, v = (a, b) if G.has_edge(a, b) else (b, a)
            assert G.has_edge(u, v) and l["rue"] in noms(next(iter(G[u][v].values()))), f"corrections_rues.csv : tronçon introuvable, {l['rue']} {a}-{b}"
            for d in list(G[u][v].values()):
                d["oneway"] = False
                e = dict(d)
                e["reversed"] = True
                e["_corrige_inverse"] = True
                if "geometry" in e:
                    e["geometry"] = type(e["geometry"])(list(e["geometry"].coords)[::-1])
                G.add_edge(v, u, **e)
                if l["valeur"]:
                    d["lanes"] = l["valeur"]
                    G[v][u][0]["lanes"] = l["valeur"]
                n += 1
        else:
            raise SystemExit("corrections_rues.csv : action inconnue " + l["action"])
        assert n, "corrections_rues.csv : aucune rue corrigée pour " + l["rue"]
        print(f"  Correction du réseau (v83) : {l['rue']}, {l['action']}, {n} brin(s)")
    return G


def split_inside(G_full, poly):
    ids = list(G_full.nodes)
    xs = np.array([G_full.nodes[n]["x"] for n in ids])
    ys = np.array([G_full.nodes[n]["y"] for n in ids])
    mask = shapely.contains_xy(poly, xs, ys)
    inside = {n for n, ok in zip(ids, mask) if ok}
    # Tolérance de ~22 m sur les carrefours de bordure (Porte d'Aubervilliers, Quatre-Chemins, Fort, Pont de Stains)
    # afin de ne pas couper les boucles riveraines limitrophes lors de l'extraction de la composante fortement connexe
    mask_g0 = shapely.contains_xy(poly.buffer(0.00022), xs, ys)
    inside_g0 = {n for n, ok in zip(ids, mask_g0) if ok}
    G0 = largest_scc(G_full.subgraph(inside_g0).copy())
    if G0.number_of_nodes() == 0 and inside:
        G0 = largest_scc(G_full.subgraph(inside).copy())
    return G0, inside


# ---------------------------------------------- superblocks / mailles apaisées
def compute_superblocks(G0, G_full=None, poly=None):
    """
    Découpe 100 % du territoire communal d'Aubervilliers situé à l'EST du Canal Saint-Denis
    en Superblocks (mailles apaisées) proportionnés (~15 à 34 ha, échelle Barcelone ~400-550 m) :
      1. Projette le polygone communal et le tracé du Canal Saint-Denis en mètres (Lambert-93, EPSG:2154)
         et isole l'ensemble du territoire à l'Est du Canal (du Quai Lucien Lefranc / Gambetta jusqu'au Fort
         d'Aubervilliers, La Maladrerie, Quatre-Chemins, Villette, Centre, Crèvecœur et Landy-Est).
      2. Découpe ce territoire par les axes structurants (motorway, trunk, primary, secondary), élimine
         automatiquement les terre-pleins centraux (RN2 / échangeurs), subdivise les grandes poches (> max_ha)
         le long des collecteurs tertiaires puis par bissection équilibrée, et fusionne les micro-îlots (< min_ha).
      3. Colore le graphe planaire des mailles pour que deux mailles voisines aient toujours des couleurs distinctes,
         et rattache 100 % des rues non structurantes à l'Est du Canal à leur maille respective.
    """
    G_ref = G_full if G_full is not None else G0
    if poly is None:
        pts_g0 = [(G0.nodes[n]["x"], G0.nodes[n]["y"]) for n in G0.nodes]
        if not pts_g0:
            return {}, {}, {}
        poly = shapely.MultiPoint(pts_g0).convex_hull.buffer(0.0005)

    poly_2154 = gpd.GeoSeries([poly], crs="EPSG:4326").to_crs(2154).iloc[0].buffer(0)
    canal_wgs = LineString([(lon, lat) for lat, lon in CANAL_ST_DENIS_COORDS])
    canal_2154 = gpd.GeoSeries([canal_wgs], crs="EPSG:4326").to_crs(2154).iloc[0]

    minx, miny, maxx, maxy = poly_2154.bounds
    c_pts = sorted(list(canal_2154.coords), key=lambda xy: xy[1])
    east_half = Polygon(
        [(c_pts[0][0], miny - 3000.0)]
        + c_pts
        + [(c_pts[-1][0], maxy + 3000.0), (maxx + 8000.0, maxy + 3000.0), (maxx + 8000.0, miny - 3000.0)]
    ).buffer(0)

    poly_east = poly_2154.intersection(east_half).buffer(0)
    # Repli de sécurité uniquement pour un graphe synthétique hors coordonnées d'Aubervilliers
    if poly_east.is_empty or poly_east.area < 0.15 * poly_2154.area:
        poly_east = poly_2154

    tot_ha = max(1.0, float(poly_east.area / 1e4))
    target_n = max(6, min(22, int(round(tot_ha / 24.0))))
    mean_target_ha = tot_ha / float(target_n)
    min_ha = max(3.5, min(14.0, 0.52 * mean_target_ha))
    max_ha = max(10.0, min(34.0, 1.38 * mean_target_ha))

    def _extract_polys(g):
        if g is None or g.is_empty:
            return []
        if isinstance(g, Polygon):
            return [g]
        if isinstance(g, MultiPolygon):
            return list(g.geoms)
        return [p for p in getattr(g, "geoms", []) if isinstance(p, Polygon)]

    struct_geoms_wgs = []
    tert_geoms_wgs = []
    seen_pairs = set()
    for u, v, d in G_ref.edges(data=True):
        pair = frozenset((u, v))
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        g = d.get("geometry")
        if g is None:
            g = LineString([(G_ref.nodes[u]["x"], G_ref.nodes[u]["y"]), (G_ref.nodes[v]["x"], G_ref.nodes[v]["y"])])
        t = hw_types(d)
        if t & STRUCTURANT:
            struct_geoms_wgs.append(g)
        elif "tertiary" in t:
            tert_geoms_wgs.append(g)

    struct_u = (
        unary_union(list(gpd.GeoSeries(struct_geoms_wgs, crs="EPSG:4326").to_crs(2154).geometry))
        if struct_geoms_wgs else Polygon()
    )
    tert_u = (
        unary_union(list(gpd.GeoSeries(tert_geoms_wgs, crs="EPSG:4326").to_crs(2154).geometry))
        if tert_geoms_wgs else Polygon()
    )

    sliver_erosion_m = min(20.0, max(7.5, math.sqrt(min_ha * 1e4) * 0.058))

    def _merge_small(cells, min_thresh_ha, max_comb_ha):
        cells = list(cells)
        changed = True
        while changed and len(cells) > 1:
            changed = False
            cells.sort(key=lambda g: g.area)
            for i, c in enumerate(cells):
                if (c.area / 1e4) >= min_thresh_ha:
                    continue
                best_j, best_sc = None, 1e18
                for j, o in enumerate(cells):
                    if i == j:
                        continue
                    dist = c.distance(o)
                    if dist > 48.0:
                        continue
                    comb = (c.area + o.area) / 1e4
                    sc = dist * 8.0 + comb + (80.0 if comb > max_comb_ha else 0.0)
                    if sc < best_sc:
                        best_sc, best_j = sc, j
                if best_j is not None:
                    o = cells[best_j]
                    fused = unary_union([c.buffer(12.0), o.buffer(12.0)]).buffer(-12.0)
                    pf = _extract_polys(fused)
                    new_p = max(pf, key=lambda x: x.area) if pf else unary_union([c, o]).convex_hull
                    cells = [cells[k] for k in range(len(cells)) if k not in (i, best_j)] + [new_p]
                    changed = True
                    break
        return cells

    def _bisect_poly(p, depth=0):
        if (p.area / 1e4) <= max_ha or depth >= 5:
            return [p]
        cx, cy = p.centroid.x, p.centroid.y
        n_samp = 64
        pts = np.array([p.exterior.interpolate(i / n_samp, normalized=True).coords[0] for i in range(n_samp)])
        pts_c = pts - np.array([cx, cy])
        _, eigvecs = np.linalg.eigh(np.cov(pts_c.T))
        major = eigvecs[:, 1]
        normal = np.array([-major[1], major[0]])
        bx0, by0, bx1, by1 = p.bounds
        L = max(bx1 - bx0, by1 - by0) * 2.0
        cutter = LineString([(cx - normal[0] * L, cy - normal[1] * L), (cx + normal[0] * L, cy + normal[1] * L)]).buffer(4.0)
        parts = [sub for sub in _extract_polys(p.difference(cutter)) if sub.area >= 500.0]
        if len(parts) < 2:
            return [p]
        parts = _merge_small(parts, min_ha * 0.45, max_ha)
        if len(parts) < 2:
            return [p]
        out_p = []
        for sub in parts:
            out_p.extend(_bisect_poly(sub, depth=depth + 1))
        return out_p

    raw_cells = (
        [p for p in _extract_polys(poly_east.difference(struct_u.buffer(5.5))) if not p.buffer(-sliver_erosion_m).is_empty]
        if not struct_u.is_empty else _extract_polys(poly_east)
    )
    if not raw_cells:
        raw_cells = _extract_polys(poly_east)

    step_cells = []
    for cell in raw_cells:
        if (cell.area / 1e4) > max_ha and not tert_u.is_empty:
            subs = [
                p for p in _extract_polys(cell.difference(tert_u.buffer(4.5)))
                if not p.buffer(-0.75 * sliver_erosion_m).is_empty
            ]
            subs = _merge_small(subs, min_ha * 0.80, max_ha)
            if len(subs) >= 2:
                for sp in subs:
                    step_cells.extend(_bisect_poly(sp))
                continue
        step_cells.extend(_bisect_poly(cell))

    final_cells = _merge_small(step_cells, min_ha, max_ha * 1.10)
    band_h = max(250.0, math.sqrt(mean_target_ha * 1e4) * 0.75)
    final_cells.sort(key=lambda p: (-round(p.centroid.y / band_h), p.centroid.x))

    # Coloration planaire : deux mailles adjacentes reçoivent toujours deux couleurs distinctes
    n_c = len(final_cells)
    colors_idx = [-1] * n_c
    usage_col = [0] * len(SUPERBLOCK_COLORS)
    for i in range(n_c):
        forbidden = {
            colors_idx[j] for j in range(i)
            if colors_idx[j] >= 0 and final_cells[i].distance(final_cells[j]) < 34.0
        }
        avail = [c_i for c_i in range(len(SUPERBLOCK_COLORS)) if c_i not in forbidden] or list(range(len(SUPERBLOCK_COLORS)))
        best_c = min(avail, key=lambda c_i: (usage_col[c_i], c_i))
        colors_idx[i] = best_c
        usage_col[best_c] += 1

    cells_wgs = list(gpd.GeoSeries(final_cells, crs=2154).to_crs(4326).geometry)
    reps_wgs = list(gpd.GeoSeries([p.representative_point() for p in final_cells], crs=2154).to_crs(4326).geometry)
    canal_clip_2154 = canal_2154.intersection(poly_2154.buffer(120.0))
    canal_clip_wgs = (
        gpd.GeoSeries([canal_clip_2154], crs=2154).to_crs(4326).iloc[0]
        if not canal_clip_2154.is_empty else canal_wgs
    )
    canal_ll = geom_to_latlon_coords(canal_clip_wgs)

    blocks_info = {}
    for idx, (p_m, p_wgs, rp_wgs) in enumerate(zip(final_cells, cells_wgs, reps_wgs)):
        bid = idx + 1
        p_simp = p_wgs.simplify(0.00003, preserve_topology=True)
        polys_s = _extract_polys(p_simp)
        ext_poly = max(polys_s, key=lambda x: x.area) if polys_s else p_wgs
        poly_latlon = (
            [[round(float(y), 6), round(float(x), 6)] for x, y in ext_poly.exterior.coords]
            if isinstance(ext_poly, Polygon) else []
        )
        blocks_info[bid] = {
            "id": bid,
            "label": f"Maille #{bid:02d}",
            "color": SUPERBLOCK_COLORS[colors_idx[idx]],
            "area_ha": round(float(p_m.area / 1e4), 1),
            "n_nodes": 0,
            "n_streets": 0,
            "lat": round(float(rp_wgs.y), 6),
            "lon": round(float(rp_wgs.x), 6),
            "hull": poly_latlon,
            "canal_coords": canal_ll if idx == 0 else [],
        }

    poly_east_guard = poly_east.buffer(10.0)
    tree_cells = shapely.STRtree(final_cells) if final_cells else None

    node_block = {n: -1 for n in G0.nodes}
    if tree_cells is not None:
        g0_nids = list(G0.nodes)
        if g0_nids:
            pts_g0_m = list(
                gpd.GeoSeries([Point(G0.nodes[n]["x"], G0.nodes[n]["y"]) for n in g0_nids], crs="EPSG:4326")
                .to_crs(2154).geometry
            )
            for n, pt_m in zip(g0_nids, pts_g0_m):
                if not poly_east_guard.contains(pt_m):
                    continue
                j = int(tree_cells.nearest(pt_m))
                if final_cells[j].distance(pt_m) <= 26.0:
                    bid = j + 1
                    node_block[n] = bid
                    blocks_info[bid]["n_nodes"] += 1

    edge_block = {}
    seen_e_pairs = set()
    minor_mids_wgs = []
    minor_pairs = []
    for u, v, d in G_ref.edges(data=True):
        pair = frozenset((u, v))
        if pair in seen_e_pairs:
            continue
        seen_e_pairs.add(pair)
        if is_structurant(d):
            edge_block[pair] = 0
        else:
            g = d.get("geometry")
            if g is not None and not g.is_empty:
                mp = g.interpolate(0.5, normalized=True)
                mx, my = float(mp.x), float(mp.y)
            else:
                mx = 0.5 * (G_ref.nodes[u]["x"] + G_ref.nodes[v]["x"])
                my = 0.5 * (G_ref.nodes[u]["y"] + G_ref.nodes[v]["y"])
            minor_mids_wgs.append(Point(mx, my))
            minor_pairs.append(pair)

    if tree_cells is not None and minor_mids_wgs:
        mids_m = list(gpd.GeoSeries(minor_mids_wgs, crs="EPSG:4326").to_crs(2154).geometry)
        for pair, mp_m in zip(minor_pairs, mids_m):
            if poly_east_guard.contains(mp_m):
                j = int(tree_cells.nearest(mp_m))
                if final_cells[j].distance(mp_m) <= 24.0:
                    bid = j + 1
                    edge_block[pair] = bid
                    blocks_info[bid]["n_streets"] += 1
                    continue
            edge_block[pair] = -1
    else:
        for pair in minor_pairs:
            edge_block[pair] = -1

    return node_block, edge_block, blocks_info


# ---------------------------------------------- aménagements manuels (CSV)
def ensure_manual_csv(path):
    if os.path.exists(path):
        return
    header = (
        "# Règles manuelles d'aménagement (séparateur ';')\n"
        "# Colonnes : actif;rue_contient;action;direction;note\n"
        "# action : oneway | twoway | filter | close | calm20 | reopen\n"
        "# direction (pour action=oneway) : ns (nord->sud), sn (sud->nord), we (ouest->est), ew (est->ouest)\n"
        "actif;rue_contient;action;direction;note\n"
        "# 0;Avenue de la République;oneway;sn;Exemple : sens unique vers Quatre-Chemins (désactivé par défaut)\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(header)


def load_manual_rules(path):
    ensure_manual_csv(path)
    rules = []
    with open(path, "r", encoding="utf-8-sig") as f:
        lines = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]
    if not lines:
        return rules
    df = pd.read_csv(io.StringIO("\n".join(lines)), sep=";", dtype=str)
    df.columns = [c.strip().lower() for c in df.columns]
    for _, r in df.iterrows():
        actif = str(r.get("actif", "1")).strip().lower()
        if actif in ("0", "false", "non", "no", "off"):
            continue
        rue = str(r.get("rue_contient", "")).strip()
        action = str(r.get("action", "")).strip().lower()
        direction = str(r.get("direction", "ns")).strip().lower()
        note = str(r.get("note", "")).strip()
        if rue and action in ("oneway", "twoway", "filter", "close", "calm20", "reopen"):
            rules.append({"rue": rue, "action": action, "direction": direction, "note": note})
    return rules


def apply_manual_rules(G_base, rules):
    G = G_base.copy()
    applied = []
    for rule in rules:
        needle = rule["rue"].lower()
        matching_edges = [
            (u, v, k, d) for u, v, k, d in G.edges(keys=True, data=True)
            if needle in street_name(d).lower()
        ]
        if not matching_edges:
            applied.append({**rule, "status": "aucune rue correspondante", "n_edges": 0})
            continue

        backup = [(u, v, k, dict(d)) for u, v, k, d in matching_edges]
        n_mod = 0

        if rule["action"] in ("filter", "close"):
            for u, v, k, _ in matching_edges:
                if G.has_edge(u, v, k):
                    G.remove_edge(u, v, k)
                    n_mod += 1
            if not nx.is_strongly_connected(G):
                G = G_base.copy()
                n_mod = 0
                for u, v, k, d in matching_edges:
                    if G.has_edge(u, v, k):
                        G.remove_edge(u, v, k)
                        if nx.is_strongly_connected(G):
                            n_mod += 1
                        else:
                            G.add_edge(u, v, k, **d)
            status = f"appliqué ({n_mod} arête(s) coupée(s))" if n_mod else "bloqué (isolerait le réseau)"

        elif rule["action"] == "twoway":
            for u, v, k, d in matching_edges:
                if not (hw_types(d) & {"motorway", "trunk"}) and not G.has_edge(v, u):
                    rev_d = dict(d)
                    if rev_d.get("geometry") is not None:
                        rev_d["geometry"] = LineString(list(rev_d["geometry"].coords)[::-1])
                    rev_d["oneway"] = False
                    G.add_edge(v, u, **rev_d)
                    n_mod += 1
            status = f"appliqué ({n_mod} sens opposé(s) ouvert(s))" if n_mod else "déjà à double sens"

        elif rule["action"] == "reopen":
            for u, v, k, d in matching_edges:
                if G.has_edge(u, v, k):
                    G[u][v][k]["speed_kph"] = float(d.get("speed_kph", 30.0))
                    set_travel_time(G[u][v][k])
                    n_mod += 1
            status = f"appliqué ({n_mod} arête(s) rouverte(s))" if n_mod else "sans effet"

        elif rule["action"] == "oneway":
            dirc = rule["direction"]
            want_x = 1.0 if dirc == "we" else (-1.0 if dirc == "ew" else 0.0)
            want_y = 1.0 if dirc == "sn" else (-1.0 if dirc == "ns" else 0.0)
            G_before_rule = G.copy()
            for u, v, k, d in matching_edges:
                if hw_types(d) & {"motorway", "trunk"}:
                    continue
                dx = (G.nodes[v]["x"] - G.nodes[u]["x"]) * 0.657
                dy = G.nodes[v]["y"] - G.nodes[u]["y"]
                if (dx * want_x + dy * want_y) < -1e-9 and not G.has_edge(v, u):
                    rev_d = dict(d)
                    if rev_d.get("geometry") is not None:
                        rev_d["geometry"] = LineString(list(rev_d["geometry"].coords)[::-1])
                    rev_d["oneway"] = True
                    G.add_edge(v, u, **rev_d)
                    n_mod += 1
            for u, v, k, _ in matching_edges:
                if not G.has_edge(u, v, k):
                    continue
                dx = (G.nodes[v]["x"] - G.nodes[u]["x"]) * 0.657
                dy = G.nodes[v]["y"] - G.nodes[u]["y"]
                if (dx * want_x + dy * want_y) < -1e-9:
                    G.remove_edge(u, v, k)
                    n_mod += 1
            if not nx.is_strongly_connected(G):
                G = G_before_rule
                n_mod = 0
            status = f"appliqué ({n_mod} modification(s) de sens)" if n_mod else "sans effet (déjà orienté ou bloqué par connexité)"

        elif rule["action"] == "calm20":
            for u, v, k, _ in matching_edges:
                if G.has_edge(u, v, k):
                    G[u][v][k]["speed_kph"] = min(float(G[u][v][k].get("speed_kph", 30.0)), float(APAISE_KMH))
                    set_travel_time(G[u][v][k])
                    n_mod += 1
            status = f"appliqué ({n_mod} arête(s) apaisée(s) à {APAISE_KMH} km/h)" if n_mod else "sans effet"

        applied.append({**rule, "status": status, "n_edges": n_mod})
    return G, applied


# ------------------------------------------------------------------ paires OD
def _weighted_choice(rng, items, weights):
    if not items:
        raise ValueError("Liste de nœuds vide pour le tirage OD.")
    tot = float(sum(weights))
    if tot <= 0:
        return rng.choice(items)
    r = rng.random() * tot
    acc = 0.0
    for item, w in zip(items, weights):
        acc += w
        if r <= acc:
            return item
    return items[-1]



def capture_factor(dt_rel, k=None):
    """v46 : fraction du plafond de captation effectivement atteinte selon le gain de temps relatif offert au mode alternatif.

    cap_effective = cap_max * (1 - exp(-k * dt_rel)) : les plafonds `L15_MAX_CAPTURE` / `REP_CORRIDOR_MAX_CAPTURE`
    deviennent des asymptotes, atteintes seulement pour des gains de temps très importants. Calage SRC-19 (Cerema/Gart) :
    un gain de temps bus de 20-30 % doit produire une captation voiture de 20-50 % sur le corridor -> k = 4.0 place la
    captation effective entre 55 % et 70 % du plafond pour ces gains, la modulant linéairement en dessous."""
    k_v = float(MS_CAP_K) if k is None else float(k)
    return float(min(1.0, 1.0 - math.exp(-k_v * max(0.0, float(dt_rel)))))


def bike_distance_factor(dist_m):
    """v46/v47 : pondération vélo par la distance OD (Héran 2017 : portée moyenne vélo ~2,2 km vs 6,9 km en voiture).

    Facteur 1.0 jusqu'à BIKE_DIST_MIN_KM (3 km), décroissance linéaire jusqu'à 0 à BIKE_DIST_MAX_KM (6 km)."""
    d_km = float(dist_m) / 1000.0
    if d_km <= BIKE_DIST_MIN_KM:
        return 1.0
    if d_km >= BIKE_DIST_MAX_KM:
        return 0.0
    return float((BIKE_DIST_MAX_KM - d_km) / (BIKE_DIST_MAX_KM - BIKE_DIST_MIN_KM))


def trot_distance_factor(dist_m):
    """v47 : courbe de portée de la trottinette électrique personnelle (SRC-20).

    Distance moyenne d'usage personnel ~4,6-7 km (enquête nationale 6t/ADEME 2023) : plein effet jusqu'à
    TROTT_DIST_MIN_KM (4 km), décroissance linéaire jusqu'à 0 à TROTT_DIST_MAX_KM (8 km). La courbe est
    ensuite multipliée par EDPM_PHI_CAR (0.71) : l'enquête 6t interroge des propriétaires, la part de leurs
    trajets qui aurait sinon été faite en voiture (32 %) surestime la captation auto de la flotte réelle
    rapportée au référentiel vélo périurbain (~45 %)."""
    d_km = float(dist_m) / 1000.0
    if d_km <= TROTT_DIST_MIN_KM:
        return 1.0
    if d_km >= TROTT_DIST_MAX_KM:
        return 0.0
    return float((TROTT_DIST_MAX_KM - d_km) / (TROTT_DIST_MAX_KM - TROTT_DIST_MIN_KM))


def edp_distance_factor(dist_m):
    """v47 : courbe de portée composite EDP = mélange vélo / trottinette pondéré par la flotte (SRC-20).

    f_edp(d) = (1 - EDPM_W_TROTT) * f_velo(d) + EDPM_W_TROTT * EDPM_PHI_CAR * f_trott(d)
    Avec W_TROTT = 0.45 et PHI_CAR = 0.71, la trottinette étend la portée pratique de 6 à 8 km MAIS sa
    contribution au report AUTO reste minoritaire (biais propriétaires 6t) — la queue 6-8 km vaut au plus
    0.45 * 0.71 = 0.32 du plein effet vélo, et 0 au-delà de 8 km."""
    return float((1.0 - EDPM_W_TROTT) * bike_distance_factor(dist_m)
                 + EDPM_W_TROTT * EDPM_PHI_CAR * trot_distance_factor(dist_m))


def edp_mode_logit_share(dist_m, v_kmh, k_comfort=1.0, theta=None):
    """v48 : probabilité logit binaire auto -> sous-mode EDP (vélo 13,5 km/h ou trottinette 18,0 km/h) à coûts généralisés."""
    th = float(THETA_EDP if theta is None else theta)
    d_km = max(0.05, float(dist_m) / 1000.0)
    t_car_ref = d_km / CAR_REF_SPEED_KMH * 60.0 + CAR_ACCESS_MIN
    t_mode_gen = d_km / max(1.0, float(v_kmh)) * 60.0 * float(k_comfort) + EDP_ACCESS_MIN
    z = max(-60.0, min(60.0, th * (t_mode_gen - t_car_ref)))
    return float(1.0 / (1.0 + math.exp(z)))


def edp_logit_share(dist_m, k_comfort=1.0, w_trott=None, theta=None):
    """Part logit composite pondérée sur les deux sous-flottes (vélo + trottinette électrique) sans biais de vitesse moyenne."""
    w = float(EDPM_W_TROTT if w_trott is None else w_trott)
    return float(
        (1.0 - w) * edp_mode_logit_share(dist_m, BIKE_V_KMH, k_comfort=k_comfort, theta=theta)
        + w * edp_mode_logit_share(dist_m, EDPM_V_KMH, k_comfort=k_comfort, theta=theta)
    )


def edp_incremental_unit(dist_m, k_eff, w_trott=None, theta=None):
    """v48 : bascule unitaire incrémentale (pivot-point vs S0, K0=K_EDP_COMFORT[0]) du mélange vélo + trottinette (SRC-20).

    - Évalue séparément la sous-flotte vélo (13,5 km/h, portée 3->6 km) et la sous-flotte trottinette (18,0 km/h,
      portée 4->8 km, escomptée par EDPM_PHI_CAR=0,71 pour corriger le biais propriétaires de l'enquête 6t/ADEME 2023).
    - En S0 sans aménagement (k_eff == K0), renvoie naturellement 0.0 sans artifice `lambda = 0`.
    """
    if float(dist_m) <= 0.0:
        return 0.0
    k0 = float(K_EDP_COMFORT[0])
    ke = float(k_eff)
    if ke >= k0 - 1e-12:
        return 0.0
    w = float(EDPM_W_TROTT if w_trott is None else w_trott)
    th = float(THETA_EDP if theta is None else theta)
    fb = bike_distance_factor(dist_m)
    ft = trot_distance_factor(dist_m)
    dp_bike = max(0.0, edp_mode_logit_share(dist_m, BIKE_V_KMH, ke, th) - edp_mode_logit_share(dist_m, BIKE_V_KMH, k0, th)) * fb if fb > 0.0 else 0.0
    dp_trot = EDPM_PHI_CAR * max(0.0, edp_mode_logit_share(dist_m, EDPM_V_KMH, ke, th) - edp_mode_logit_share(dist_m, EDPM_V_KMH, k0, th)) * ft if ft > 0.0 else 0.0
    return float((1.0 - w) * dp_bike + w * dp_trot)


def pair_edp_factor(dist_m, cat_name, sc_i, rep_ow=False, lam=1.0, rep_aff=0.0, w_trott=None, theta=None):
    """v48 : facteur de bascule EDP final d'une paire = min(ASC_cap, lambda * Delta_u_EDP(d, K_eff)).

    - `ASC_cap = EDP_ASC_CAP[cat]` borne la part structurellement basculable (0 pour le transit régional).
    - `rep_ow` spatialisé : lorsque la piste cyclable bidirectionnelle RD 20 est active, le gain de confort
      `K_EDP_REP_BIKE` (0.93) est pondéré par l'affinité `rep_aff` [0..1] de la paire OD avec le corridor République :
      `K_eff = K_sc * (1 - (1 - K_rep) * rep_aff)` — actif dès `S0 + RD 20` sur le corridor, nul hors corridor (`rep_aff = 0`).
    """
    asc = float(EDP_ASC_CAP.get(cat_name, 0.0))
    if asc <= 0.0 or float(lam) <= 0.0 or float(dist_m) <= 0.0:
        return 0.0
    k = float(K_EDP_COMFORT[min(3, max(0, int(sc_i)))])
    if rep_ow and float(rep_aff) > 0.0:
        r_a = min(1.0, max(0.0, float(rep_aff)))
        k *= (1.0 - (1.0 - float(K_EDP_REP_BIKE)) * r_a)
    u_inc = edp_incremental_unit(dist_m, k, w_trott=w_trott, theta=theta)
    if u_inc <= 0.0:
        return 0.0
    return float(min(asc, float(lam) * u_inc))


def compute_pairs_edp_factors(G_ref, pairs_by_cat, sc_i, rep_ow=False, lam_by_cat=None,
                              pair_rep_aff=None, pair_dist_m=None, w_trott=None, theta=None):
    """Facteur de bascule EDP (logit incrémental v48) [0..ASC_cap] par paire OD, aligné à 1e-6 sur le moteur JS."""
    fac_by_cat = {}
    for c_name, plist in pairs_by_cat.items():
        lam_c = 1.0 if lam_by_cat is None else float(lam_by_cat.get(c_name, 1.0))
        r_list = (pair_rep_aff or {}).get(c_name)
        d_list = (pair_dist_m or {}).get(c_name)
        fl = []
        for idx_p, (o, dst) in enumerate(plist):
            if d_list is not None and idx_p < len(d_list):
                d_m = int(d_list[idx_p])
            elif o in G_ref and dst in G_ref:
                dy_m = (float(G_ref.nodes[dst]["y"]) - float(G_ref.nodes[o]["y"])) * 111320.0
                dx_m = (float(G_ref.nodes[dst]["x"]) - float(G_ref.nodes[o]["x"])) * 111320.0 * 0.657
                d_m = int(round(math.hypot(dx_m, dy_m)))
            else:
                d_m = 0
            if r_list is not None and idx_p < len(r_list):
                r_aff = float(r_list[idx_p])
            elif rep_ow and o in G_ref and dst in G_ref:
                r_aff = compute_rep_pair_affinity(
                    G_ref.nodes[o]["y"], G_ref.nodes[o]["x"],
                    G_ref.nodes[dst]["y"], G_ref.nodes[dst]["x"],
                    c_name,
                )
            else:
                r_aff = 0.0
            if d_m > 0:
                fl.append(round(pair_edp_factor(
                    d_m, c_name, sc_i, rep_ow=rep_ow, lam=lam_c, rep_aff=r_aff, w_trott=w_trott, theta=theta
                ), 6))
            else:
                fl.append(0.0)
        fac_by_cat[c_name] = fl
    return fac_by_cat


class WeightedPairsDict(dict):
    """Dictionnaire `{cat: [(o, d), ...]}` porteur de poids unitaires par paire `.weights` (v54, irrigation capillaire)."""

    def __init__(self, *args, weights=None, n_primary=None, n_capillary=0, guided=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.guided = list(guided) if guided else []   # v57 : 1 = conducteur guidé par GPS (transit uniquement)
        self.weights = dict(weights) if weights else {}
        self.n_primary = dict(n_primary) if n_primary else {}
        self.n_capillary = int(n_capillary)


def get_cat_pair_weights(pairs_by_cat, c_name):
    """Retourne la liste des poids de base `w_i` des paires de `c_name` (`1.0` partout si non pondéré)."""
    plist = (pairs_by_cat or {}).get(c_name, [])
    n_p = len(plist)
    if n_p == 0:
        return []
    w_map = getattr(pairs_by_cat, "weights", None)
    w_list = w_map.get(c_name) if isinstance(w_map, dict) else None
    if w_list is not None and len(w_list) == n_p:
        return [round(float(x), 6) for x in w_list]
    return [1.0] * n_p


def weighted_cat_mean(values, pairs_by_cat, c_name):
    """Moyenne pondérée d'un vecteur par paire selon `get_cat_pair_weights(pairs_by_cat, c_name)`."""
    if not values:
        return 0.0
    w = get_cat_pair_weights(pairs_by_cat, c_name)
    if len(w) == len(values) and sum(w) > 1e-12:
        return float(np.average(values, weights=w))
    return float(np.mean(values))


def edp_lambda_for_target(u_values, asc_cap, target_mean, weights=None, lam_max=None, iters=None):
    """v48/v54 : calage d'amplitude lambda par dichotomie (SRC-20) sur les gains incrémentaux pondérés u_i."""
    lam_hi = float(EDPM_LAMBDA_MAX if lam_max is None else lam_max)
    n_it = int(EDPM_LAMBDA_ITERS if iters is None else iters)
    if target_mean <= 0.0 or not u_values:
        return 0.0
    w_arr = np.asarray(weights, dtype=float) if (weights is not None and len(weights) == len(u_values)) else None
    u_arr = np.asarray(u_values, dtype=float)

    def _wmean(m_val):
        capped = np.minimum(asc_cap, m_val * u_arr)
        return float(np.average(capped, weights=w_arr)) if (w_arr is not None and w_arr.sum() > 1e-12) else float(np.mean(capped))

    max_achievable = _wmean(lam_hi)
    if max_achievable <= 1e-12:
        return 0.0
    if max_achievable < target_mean:
        return lam_hi
    lo, hi = 0.0, lam_hi
    for _ in range(n_it):
        mid = 0.5 * (lo + hi)
        if _wmean(mid) < target_mean:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def set_niveau_velo(niveau):
    """v58 : choisit le niveau de report vélo utilisé pour les résultats principaux."""
    global NIVEAU_VELO
    if niveau not in NIVEAUX_VELO:
        raise ValueError(f"niveau de report vélo inconnu : {niveau}")
    NIVEAU_VELO = niveau


def niveau_record(cur_ev, ref_ev):
    """v58 : écarts d'un tirage par rapport à S0 (mêmes définitions que le bloc multi-graines)."""
    def _p(key):
        return 100.0 * (cur_ev[key] / ref_ev[key] - 1.0)
    return {
        "d_tr_com": _p("transit_commune") if ref_ev["transit_commune"] > 1.0 else 0.0,
        "d_sort": _p("echange_sortant"), "d_ent": _p("echange_entrant"), "d_int": _p("interne"), "d_loc": _p("local"),
        "d_int_rest": _p("interne_restants"), "report_int": 100.0 * (1.0 - cur_ev["interne_part_restante"]),
        "d_vcom": 100.0 * (cur_ev["veh_commune_h"] / max(1.0, ref_ev["veh_commune_h"]) - 1.0),
        "d_q": _p("transit_quartiers_vkm") if ref_ev["transit_quartiers_vkm"] >= 0.5 else 0.0,
        "d_byp": cur_ev["transit_bypass_pct"] - ref_ev["transit_bypass_pct"],
        "vkm_q": cur_ev["transit_quartiers_vkm"], "vkm_q_ref": ref_ev["transit_quartiers_vkm"],
    }


def niveau_resume(recs, is_ref):
    """v58 : moyenne, écart-type et verdicts sur les tirages (mêmes seuils que le bloc multi-graines)."""
    n = len(recs)
    st = {}
    for key in recs[0]:
        arr = np.array([float(x[key]) for x in recs], dtype=float)
        st[key] = (round(float(np.mean(arr)), 2), round(float(np.std(arr, ddof=1)), 2) if n >= 2 else 0.0)
    se = {k_s: (v_s[0], v_s[1] / math.sqrt(n) if n >= 2 else 0.0) for k_s, v_s in st.items()}
    v_tr, v_q, v_h, v_glob = evaluate_bilan_verdicts(
        st["d_tr_com"][0], st["d_vcom"][0], st["d_byp"][0], st["vkm_q"][0], float(np.mean([x["vkm_q_ref"] for x in recs])),
        st["d_q"][0], st["d_int"][0], st["d_loc"][0], st["d_sort"][0],
        stats={"tr_com": se["d_tr_com"], "vcom": se["d_vcom"], "byp": se["d_byp"], "q": se["d_q"], "vkm_q": se["vkm_q"],
               "int": se["d_int"], "loc": se["d_loc"], "sort": se["d_sort"]},
    )
    return {
        "int_m": st["d_int"][0], "int_sd": st["d_int"][1],
        "int_verdict": "reference" if is_ref else _verdict_seuil_sup(st["d_int"][0], se["d_int"][1], BILAN_MAX_INTERNE_PEN_PCT),
        "int_rest_m": st["d_int_rest"][0], "int_rest_sd": st["d_int_rest"][1],
        "report_int_m": st["report_int"][0], "report_int_sd": st["report_int"][1],
        "sort_m": st["d_sort"][0], "sort_sd": st["d_sort"][1], "ent_m": st["d_ent"][0], "ent_sd": st["d_ent"][1],
        "loc_m": st["d_loc"][0], "loc_sd": st["d_loc"][1],
        "vcom_m": st["d_vcom"][0], "vcom_sd": st["d_vcom"][1], "q_m": st["d_q"][0], "q_sd": st["d_q"][1],
        "trc_m": st["d_tr_com"][0], "trc_sd": st["d_tr_com"][1],
        "v_tr": "-" if is_ref else v_tr, "v_q": "-" if is_ref else v_q, "v_h": "-" if is_ref else v_h, "v_glob": "-" if is_ref else v_glob,
    }


def calibrate_edp_lambdas(G_ref, pairs_by_cat, pair_dist_m=None, targets=None):
    """v48 : calage structurel lambda du logit EDP incrémental au point nominal (THETA_EDP_REF, EDPM_W_TROTT_REF).

    - Pour S1..S3 (sans projet RD 20), résout `lambda[sc][cat]` au point nominal `(theta_ref=0.80, w_trott_ref=0.45)`
      pour que `mean_i min(ASC_cat, lambda * Delta_u_ref_i) = TGT_v46[sc][cat] * mean_i(bike_distance_factor(d_i))`.
    - Comme le calage est ancré au point nominal de référence et non recalculé avec les surcharges CLI, modifier
      `--part-trottinette` ou `--theta-edp` produit désormais une véritable variation physique du report modal !
    - En `S0`, `lambda[0][cat] = lambda[1][cat]` : en `S0` pur (`rep_ow=False`), `Delta_u = 0` donne exactement `0.0 %`
      de bascule ; en `S0 + RD 20` (`rep_ow=True`), les paires alignées sur le corridor République bénéficient de la
      sensibilité marginale initiale `lambda[1]` pondérée par `r_aff`.
    """
    targets = NIVEAUX_VELO[NIVEAU_VELO] if targets is None else targets   # v58
    lam_sc_cat, tgt_sc_cat = {0: {}, 1: {}, 2: {}, 3: {}}, {0: {}, 1: {}, 2: {}, 3: {}}
    for sc in (1, 2, 3):
        k_sc = float(K_EDP_COMFORT[min(3, sc)])
        for c_name, plist in pairs_by_cat.items():
            asc = float(EDP_ASC_CAP.get(c_name, 0.0))
            tgt = float(targets[min(3, sc)].get(c_name, 0.0))
            if asc <= 0.0 or tgt <= 0.0:
                lam_sc_cat[sc][c_name] = 0.0
                tgt_sc_cat[sc][c_name] = 0.0
                continue
            if not plist:
                lam_sc_cat[sc][c_name] = 1.0
                tgt_sc_cat[sc][c_name] = 0.0
                continue
            d_list = (pair_dist_m or {}).get(c_name)
            u_vals, bdf_vals = [], []
            for idx_p, (o, dst) in enumerate(plist):
                if d_list is not None and idx_p < len(d_list):
                    d_m = int(d_list[idx_p])
                elif o in G_ref and dst in G_ref:
                    dy_m = (float(G_ref.nodes[dst]["y"]) - float(G_ref.nodes[o]["y"])) * 111320.0
                    dx_m = (float(G_ref.nodes[dst]["x"]) - float(G_ref.nodes[o]["x"])) * 111320.0 * 0.657
                    d_m = int(round(math.hypot(dx_m, dy_m)))
                else:
                    d_m = 0
                u_vals.append(edp_incremental_unit(d_m, k_sc, w_trott=EDPM_W_TROTT_REF, theta=THETA_EDP_REF))
                bdf_vals.append(bike_distance_factor(d_m))
            w_vals = get_cat_pair_weights(pairs_by_cat, c_name)
            target_mean = tgt * (float(np.average(bdf_vals, weights=w_vals)) if (w_vals and sum(w_vals) > 1e-12) else float(np.mean(bdf_vals)))
            lam_sc_cat[sc][c_name] = round(edp_lambda_for_target(u_vals, asc, target_mean, weights=w_vals), 6)
            tgt_sc_cat[sc][c_name] = round(target_mean, 6)
    for c_name in pairs_by_cat:
        lam_sc_cat[0][c_name] = lam_sc_cat[1].get(c_name, 0.0)
        tgt_sc_cat[0][c_name] = 0.0
    return lam_sc_cat, tgt_sc_cat


def compute_pairs_od_distances(G_ref, pairs_by_cat):
    """Distance à vol d'oiseau (m) par paire OD (v47) — entrée du logit EDP côté navigateur (slot 5 du payload)."""
    dist_by_cat = {}
    for c_name, plist in pairs_by_cat.items():
        fl = []
        for o, dst in plist:
            if o in G_ref and dst in G_ref:
                dy_m = (float(G_ref.nodes[dst]["y"]) - float(G_ref.nodes[o]["y"])) * 111320.0
                dx_m = (float(G_ref.nodes[dst]["x"]) - float(G_ref.nodes[o]["x"])) * 111320.0 * 0.657
                fl.append(int(round(math.hypot(dx_m, dy_m))))
            else:
                fl.append(0)
        dist_by_cat[c_name] = fl
    return dist_by_cat


def rep_bus_corridor_time_s(G_route, rep_forbid_set, peak_hour=True):
    """Temps de parcours commercial du bus dans le couloir RD 20 (Quatre-Chemins -> Mairie), v46.

    Réplique exactement la branche « couloir » de `evaluate()` (30 km/h inter-arrêts sans voitures, priorité feux
    x0.58, arrêts commerciaux) afin de calculer le gain de temps relatif du bus (Delta-t) qui pilote désormais la
    captation corridor : Delta-t = (t_mixte_S0 - t_couloir) / t_mixte_S0, avec t_mixte_S0 = `bus_rep_4c_mairie_s`
    du run S0 pointe (congestion automobile réelle incluse)."""
    t_run = 0.0
    for (u_b, v_b, k_b) in (rep_forbid_set or ()):
        if not G_route.has_edge(u_b, v_b, k_b):
            continue
        d_b = G_route[u_b][v_b][k_b]
        ln_b = float(d_b.get("length", 50.0))
        jd_b = float(d_b.get("junction_delay", 0.0))
        q_b = REP_BUS_UVP_PEAK if peak_hour else REP_BUS_UVP_OFFPEAK
        rho_b = min(0.5, q_b / 600.0)
        t_run += (ln_b / (REP_BUS_FREE_KMH / 3.6)) * (1.0 + 0.15 * rho_b) + REP_BUS_SIGNAL_FACTOR * jd_b
    return t_run + REP_BUS_STOP_DWELL_S


def compute_l15_pair_affinity(lat_o, lon_o, lat_d, lon_d, cat_name, lon_center=2.385):
    """
    Calcule l'affinité [0..1] d'un déplacement Origine-Destination avec le Métro Ligne 15 (axe Est-Ouest) :
    - Nulle pour les déplacements Nord-Sud (Paris <-> La Courneuve, composante Est-Ouest <= 35 %).
    - Élevée pour les flux Est-Ouest de banlieue à banlieue (entrées, sorties et transit empruntant
      notamment le corridor de la Rue du Landy / Stade de France / Mairie / Fort d'Aubervilliers).
    """
    dy_m = (lat_d - lat_o) * 111320.0
    dx_m = (lon_d - lon_o) * 111320.0 * 0.657
    dist_m = float(np.hypot(dx_m, dy_m))
    if dist_m < 350.0:
        return 0.0
    ew_ratio = abs(dx_m) / dist_m
    if ew_ratio <= 0.35:
        return 0.0
    ew_score = min(1.0, (ew_ratio - 0.35) / 0.45)

    min_st_o = min(haversine(lat_o, lon_o, s["lat"], s["lon"]) for s in L15_STATIONS)
    min_st_d = min(haversine(lat_d, lon_d, s["lat"], s["lon"]) for s in L15_STATIONS)
    st_prox_o = max(0.0, 1.0 - min_st_o / 2200.0)
    st_prox_d = max(0.0, 1.0 - min_st_d / 2200.0)
    mid_lat = 0.5 * (lat_o + lat_d)
    corridor_band = max(0.0, 1.0 - (abs(mid_lat - 48.9155) * 111320.0) / 2400.0)

    if cat_name == "transit_pur":
        crosses_ew = (lon_o < lon_center and lon_d > lon_center) or (lon_d < lon_center and lon_o > lon_center)
        cross_bonus = 1.0 if crosses_ew else 0.55
        spatial = max(0.35 * corridor_band, 0.5 * (st_prox_o + st_prox_d), corridor_band * cross_bonus)
        return round(float(min(1.0, ew_score * spatial)), 3)
    if cat_name in ("echange_sortant", "echange_entrant"):
        in_st = st_prox_o if cat_name == "echange_sortant" else st_prox_d
        spatial = max(0.45 * corridor_band, 0.75 * in_st + 0.25 * corridor_band)
        return round(float(min(1.0, ew_score * spatial)), 3)
    if dist_m < 800.0:
        return 0.0
    return round(float(min(1.0, ew_score * min(st_prox_o, st_prox_d) * 0.75)), 3)


def compute_pairs_l15_affinities(G_ref, pairs_by_cat, poly=None):
    lon_c = 0.5 * (poly.bounds[0] + poly.bounds[2]) if poly is not None else 2.385
    aff_by_cat = {}
    for c_name, plist in pairs_by_cat.items():
        aff_list = []
        for o, dst in plist:
            if o in G_ref and dst in G_ref:
                aff_list.append(compute_l15_pair_affinity(
                    G_ref.nodes[o]["y"], G_ref.nodes[o]["x"],
                    G_ref.nodes[dst]["y"], G_ref.nodes[dst]["x"],
                    c_name, lon_center=lon_c,
                ))
            else:
                aff_list.append(0.0)
        aff_by_cat[c_name] = aff_list
    return aff_by_cat


def compute_rep_pair_affinity(lat_o, lon_o, lat_d, lon_d, cat_name):
    """
    Calcule l'affinité [0..1] d'une paire OD avec le corridor réaménagé de l'Avenue de la République (RD 20) :
    - Voie réservée aux BUS à contre-sens (Quatre-Chemins -> Mairie) : forte attractivité TC sur les trajets SE -> NO
      qui voient leur raccourci automobile coupé à Quatre-Chemins alors que le bus file en site propre.
    - Piste cyclable large à double sens séparée (rive sud-ouest, numéros pairs) entre Métro Mairie et Métro 4-Chemins :
      attractivité cyclable bidirectionnelle sur tout le corridor NO <-> SE.
    """
    dy_m = (lat_d - lat_o) * 111320.0
    dx_m = (lon_d - lon_o) * 111320.0 * 0.657
    dist_m = float(np.hypot(dx_m, dy_m))
    if dist_m < 300.0:
        return 0.0

    # Vecteur unitaire de l'axe Mairie -> Quatre-Chemins (NO -> SE)
    ax_dx = (QUATRE_CHEMINS_COORDS[1] - MAIRIE_COORDS[1]) * 111320.0 * 0.657
    ax_dy = (QUATRE_CHEMINS_COORDS[0] - MAIRIE_COORDS[0]) * 111320.0
    ax_len = max(1.0, float(np.hypot(ax_dx, ax_dy)))
    ux, uy = ax_dx / ax_len, ax_dy / ax_len

    # Alignement avec la diagonale NO <-> SE de l'avenue de la République
    cos_align = (dx_m * ux + dy_m * uy) / dist_m  # >0 : Mairie -> 4C ; <0 : 4C -> Mairie (sens de la voie BUS à contre-sens)
    abs_align = abs(cos_align)
    if abs_align <= 0.35:
        return 0.0
    align_score = min(1.0, (abs_align - 0.35) / 0.48)

    # Bassin d'attraction resserré (~900-1150 m) autour du corridor Mairie - République - Quatre-Chemins
    mid_rep = (0.5 * (MAIRIE_COORDS[0] + QUATRE_CHEMINS_COORDS[0]), 0.5 * (MAIRIE_COORDS[1] + QUATRE_CHEMINS_COORDS[1]))
    anchors = (MAIRIE_COORDS, mid_rep, QUATRE_CHEMINS_COORDS)
    d_o = min(haversine(lat_o, lon_o, a[0], a[1]) for a in anchors)
    d_d = min(haversine(lat_d, lon_d, a[0], a[1]) for a in anchors)
    mid_t_lat, mid_t_lon = 0.5 * (lat_o + lat_d), 0.5 * (lon_o + lon_d)
    d_mid = min(haversine(mid_t_lat, mid_t_lon, a[0], a[1]) for a in anchors)

    prox_o = max(0.0, 1.0 - d_o / 1150.0)
    prox_d = max(0.0, 1.0 - d_d / 1150.0)
    prox_m = max(0.0, 1.0 - d_mid / 900.0)

    if cat_name == "transit_pur":
        spatial = max(0.55 * prox_m, 0.5 * (prox_o + prox_d)) * (0.4 + 0.6 * prox_m)
    elif cat_name in ("echange_sortant", "echange_entrant"):
        spatial = max(0.75 * max(prox_o, prox_d) * (0.35 + 0.65 * prox_m), 0.5 * (prox_o + prox_d))
    else:
        spatial = max(0.6 * min(prox_o, prox_d) + 0.4 * prox_m, 0.65 * prox_m)

    # Bonus directionnel fort dans le sens Quatre-Chemins -> Mairie (cos_align < 0) où la voie BUS dédiée à contre-sens
    # + la piste cyclable bidirectionnelle remplacent directement le sens coupé aux voitures
    dir_mult = 1.30 if cos_align < -0.15 else 0.70
    return round(float(min(1.0, align_score * spatial * dir_mult)), 3)


def compute_pairs_rep_affinities(G_ref, pairs_by_cat):
    aff_by_cat = {}
    for c_name, plist in pairs_by_cat.items():
        aff_list = []
        for o, dst in plist:
            if o in G_ref and dst in G_ref:
                aff_list.append(compute_rep_pair_affinity(
                    G_ref.nodes[o]["y"], G_ref.nodes[o]["x"],
                    G_ref.nodes[dst]["y"], G_ref.nodes[dst]["x"],
                    c_name,
                ))
            else:
                aff_list.append(0.0)
        aff_by_cat[c_name] = aff_list
    return aff_by_cat


def compute_border_l15_relief_pct(b, lon_center=2.385):
    """Estime la baisse (%) de flux automobile sur une porte frontière lors de l'ouverture de la Ligne 15."""
    lat_b, lon_b = float(b["lat"]), float(b["lon"])
    nom_l = (b.get("nom") or "").lower()
    min_st = min(haversine(lat_b, lon_b, s["lat"], s["lon"]) for s in L15_STATIONS)
    st_prox = max(0.0, 1.0 - min_st / 2000.0)
    ew_side = min(1.0, abs(lon_b - lon_center) / 0.012)
    landy_bonus = 1.25 if ("landy" in nom_l or "pleyel" in nom_l or "stade" in nom_l or "fort" in nom_l or "jean jaurès" in nom_l) else 1.0
    corridor_lat = max(0.0, 1.0 - (abs(lat_b - 48.9155) * 111320.0) / 2200.0)
    raw_rel = 0.34 * ew_side * max(0.4 * corridor_lat, 0.7 * st_prox + 0.3 * corridor_lat) * landy_bonus
    return round(float(min(32.0, max(0.0, raw_rel * 100.0))), 1)


def build_capillary_od_cover(G0, G_route):
    """
    Construit un maillage déterministe minimal de liaisons locales multi-îlots couvrant 100 % des brins circulables de `G0` (v54, SRC-23).
    Décompose `G0` en chaînes orientées maximales de carrefour à carrefour (degré non orienté != 2), puis prolonge chaque chaîne non
    encore couverte en amont et en aval (14 à 55 s) par un seul appel matriciel `scipy.sparse.csgraph.dijkstra`.
    """
    edges = [
        (u, v, k) for u, v, k, d in G_route.edges(keys=True, data=True)
        if not d.get("_ferragus_virtual_we")
    ]
    if not edges:
        return [], []
    nid = {n: i for i, n in enumerate(G_route.nodes)}
    nlist = list(G_route.nodes)
    n_nodes = len(nlist)
    dref = [G_route[u][v][k] for u, v, k in edges]
    eu = np.fromiter((nid[u] for u, _, _ in edges), dtype=np.int64, count=len(edges))
    ev = np.fromiter((nid[v] for _, v, _ in edges), dtype=np.int64, count=len(edges))
    w = np.maximum(np.fromiter((float(d.get("travel_time", 1.0)) for d in dref), dtype=float, count=len(edges)), 1e-6)

    order = np.lexsort((w, ev, eu))
    eu_s, ev_s = eu[order], ev[order]
    first = np.ones(len(order), dtype=bool)
    first[1:] = (eu_s[1:] != eu_s[:-1]) | (ev_s[1:] != ev_s[:-1])
    sel = order[first]
    csr = csr_matrix((w[sel], (eu[sel], ev[sel])), shape=(n_nodes, n_nodes))
    best_e = dict(zip(zip(eu[sel].tolist(), ev[sel].tolist()), sel.tolist()))

    g0_neighbors = {n: (set(G0.successors(n)) | set(G0.predecessors(n))) - {n} for n in G0.nodes}
    junc_set = {n for n, nb in g0_neighbors.items() if len(nb) != 2}
    if not junc_set:
        junc_set = set(G0.nodes)

    g0_best_dir = set()
    for u, v, _k, d in G0.edges(keys=True, data=True):
        if u != v and not d.get("_ferragus_virtual_we") and (nid.get(u), nid.get(v)) in best_e:
            g0_best_dir.add((u, v))
    if not g0_best_dir:
        return [], []

    chains = []
    visited_dir = set()
    for u0, v0 in sorted(g0_best_dir):
        if (u0, v0) in visited_dir:
            continue
        chain = [(u0, v0)]
        cur = u0
        seen_n = {u0, v0}
        while cur not in junc_set:
            preds = [p for p in G0.predecessors(cur) if p != chain[0][1] and (p, cur) in g0_best_dir and p not in seen_n]
            if len(preds) != 1:
                break
            p = preds[0]
            chain.insert(0, (p, cur))
            seen_n.add(p)
            cur = p
        cur = v0
        while cur not in junc_set:
            prev_u = chain[-1][0]
            succs = [s for s in G0.successors(cur) if s != prev_u and (cur, s) in g0_best_dir and s not in seen_n]
            if len(succs) != 1:
                break
            s = succs[0]
            chain.append((cur, s))
            seen_n.add(s)
            cur = s
        for e_uv in chain:
            visited_dir.add(e_uv)
        t_ch = sum(float(w[best_e[(nid[a], nid[b])]]) for a, b in chain)
        chains.append((chain[0][0], chain[-1][1], chain, t_ch))

    chain_starts = sorted(({c[0] for c in chains} | junc_set) & set(nid))
    src_idx = [nid[n] for n in chain_starts]
    s_pos = {n: i for i, n in enumerate(chain_starts)}
    dist_m, pred_m = _sp_dijkstra(csr, directed=True, indices=src_idx, return_predecessors=True)

    def _trace_uv(o_node, d_node):
        row = pred_m[s_pos[o_node]]
        oi, di = nid[o_node], nid[d_node]
        if oi == di or row[di] < 0:
            return []
        seq = [di]
        guard = 0
        while seq[-1] != oi and guard < n_nodes:
            guard += 1
            prv = int(row[seq[-1]])
            if prv < 0:
                return []
            seq.append(prv)
        seq.reverse()
        return [(nlist[a], nlist[b]) for a, b in zip(seq[:-1], seq[1:])]

    j_only = [n for n in chain_starts if n in junc_set]
    up_cands = {j: [] for j in chain_starts}
    dn_cands = {j: [] for j in chain_starts}
    for o_n in j_only:
        d_row = dist_m[s_pos[o_n]]
        for j_n in j_only:
            if o_n == j_n:
                continue
            dt = float(d_row[nid[j_n]])
            if 14.0 <= dt <= 55.0:
                up_cands[j_n].append((dt, o_n))
                dn_cands[o_n].append((dt, j_n))
    for j_n in chain_starts:
        up_cands[j_n].sort(reverse=True)
        dn_cands[j_n].sort(reverse=True)

    covered = set()
    cap_pairs = []
    cap_rel_w = []
    for js, je, ch_edges, t_ch in sorted(chains, key=lambda x: -x[3]):
        if all(e_uv in covered for e_uv in ch_edges):
            continue
        chosen_pair, chosen_path = None, None
        if js in s_pos and je in nid:
            js_i, je_i = nid[js], nid[je]
            rep_uv = ch_edges[len(ch_edges) // 2]
            if abs(float(dist_m[s_pos[js], je_i]) - t_ch) <= 1e-4:
                best_o = js
                for dt_up, o_c in up_cands.get(js, ())[:8]:
                    if o_c != je and abs(dt_up + t_ch - float(dist_m[s_pos[o_c], je_i])) <= 1e-4:
                        best_o = o_c
                        break
                best_d = je
                d_row_o = dist_m[s_pos[best_o]]
                base_t = float(d_row_o[je_i])
                for dt_dn, d_c in dn_cands.get(je, ())[:8]:
                    if d_c != best_o and abs(base_t + dt_dn - float(d_row_o[nid[d_c]])) <= 1e-4:
                        pth = _trace_uv(best_o, d_c)
                        if rep_uv in pth:
                            best_d = d_c
                            chosen_path = pth
                            break
                if chosen_path is None:
                    pth = _trace_uv(best_o, best_d)
                    if rep_uv in pth:
                        chosen_path = pth
                if chosen_path is not None and best_o != best_d:
                    # v55 : si une restriction de virage touche un nœud du chemin prolongé, on se replie sur (a_n, b_n) direct
                    tb_nodes = {ei[1] for ei, _ in (G_route.graph.get("turn_bans_uvk") or ())}
                    if not (tb_nodes and any(v_p in tb_nodes for _, v_p in chosen_path[:-1])):
                        chosen_pair = (best_o, best_d)

        if chosen_pair is not None:
            cap_pairs.append(chosen_pair)
            cap_rel_w.append(1.0)
            covered.update(chosen_path)
        else:
            for a_n, b_n in ch_edges:
                if (a_n, b_n) in covered or a_n == b_n:
                    continue
                pth = _trace_uv(a_n, b_n) if a_n in s_pos else []
                cap_pairs.append((a_n, b_n))
                cap_rel_w.append(1.4)
                covered.update(pth or [(a_n, b_n)])

    return cap_pairs, cap_rel_w


QUARTIERS67_JSON = os.path.join(HERE, "quartiers_67.json")


def quartiers67_poids(G0, res_w, attr_w):
    """v67 : cale les poids des carrefours sur les voitures et sur les emplois de chaque quartier INSEE (IRIS).
    Modifie res_w et attr_w ; retourne la part des échanges dont le bout aubervillois est un domicile."""
    with open(QUARTIERS67_JSON, encoding="utf-8") as f:
        q = json.load(f)
    polys = [(it, [Polygon(p) for p in it["contour"]]) for it in q["iris"]]
    de = {}
    for n in G0.nodes:
        pt = Point(float(G0.nodes[n]["x"]), float(G0.nodes[n]["y"]))
        de[n] = min(polys, key=lambda t: min(p.distance(pt) for p in t[1]))[0]["iris"]
    par = {}
    for n, c in de.items():
        par.setdefault(c, []).append(n)
    base = dict(res_w)
    emp = {n: 0.0 for n in G0.nodes}
    for la, lo, c, e in q["emplois_cellules"]:
        ns = sorted(par.get(c) or list(G0.nodes), key=lambda n: haversine(la, lo, G0.nodes[n]["y"], G0.nodes[n]["x"]))[:3]
        w = [attr_w[n] / (40.0 + haversine(la, lo, G0.nodes[n]["y"], G0.nodes[n]["x"])) for n in ns]
        for n, x in zip(ns, w):
            emp[n] += e * x / sum(w)
    res_n = {n: 0.0 for n in G0.nodes}
    att_n = {n: 0.0 for n in G0.nodes}
    for it in q["iris"]:
        ns = par.get(it["iris"]) or []
        if not ns:   # quartier sans carrefour du réseau : ses voitures partent des 3 carrefours les plus proches
            c = max((Polygon(p) for p in it["contour"]), key=lambda p: p.area).centroid
            ns = sorted(G0.nodes, key=lambda n: haversine(c.y, c.x, G0.nodes[n]["y"], G0.nodes[n]["x"]))[:3]
        sb = sum(base[n] for n in ns)
        se = sum(emp[n] for n in ns)
        for n in ns:
            res_n[n] += it["voitures"] * base[n] / sb
            # attraction : emplois + 0,5 x population (visites, écoles, services), comme dans la demande entre communes
            att_n[n] += (it["emplois"] * emp[n] / se if se > 0 else it["emplois"] / len(ns)) + 0.5 * it["pop"] * base[n] / sb
    res_w.update(res_n)
    attr_w.update(att_n)
    phi = float(q["part_domicile"])
    if ESSAI_SOURCE == "quartiers":
        res_n, att_n = {n: 1.0 for n in G0.nodes}, {n: 1.0 for n in G0.nodes}
        res_w.update(res_n)
        attr_w.update(att_n)
    sr, sa = sum(res_n.values()), sum(att_n.values())
    part = {}
    for n, c in de.items():
        part[c] = part.get(c, 0.0) + phi * res_n[n] / sr + (1.0 - phi) * att_n[n] / sa
    return phi, de, part


def build_pairs(G0, G_full=None, inside_nodes=None, pois=None, seed=None, verbose=True, skip_bg_annot=False,
                mobpro_data=None, iris_grid_data=None):
    eff_seed = SEED if seed is None else int(seed)
    rng = random.Random(eff_seed)
    eff_mobpro = (MOBPRO_STATE if USE_MOBPRO_OD else None) if mobpro_data is None else mobpro_data
    eff_iris = (IRIS_GRID_STATE if USE_IRIS_OD else None) if iris_grid_data is None else iris_grid_data
    in_set = set(inside_nodes) if inside_nodes is not None else set(G0.nodes)
    nodes_in = pd.DataFrame(
        [(n, G0.nodes[n]["y"], G0.nodes[n]["x"]) for n in G0.nodes],
        columns=["n", "lat", "lon"],
    )
    coords_in = nodes_in.set_index("n")[["lat", "lon"]]

    res_weights = {}
    for n in G0.nodes:
        w = 1.0
        for _, _, d in G0.out_edges(n, data=True):
            t = hw_types(d)
            if "residential" in t or "living_street" in t:
                w += 2.0
            elif "tertiary" in t or "unclassified" in t:
                w += 1.0
            elif t & STRUCTURANT:
                w += 0.2
        res_weights[n] = w

    pois = [] if ESSAI_SOURCE == "equipements" else (pois or [])
    attr_weights = {}
    for n in G0.nodes:
        lat_n, lon_n = G0.nodes[n]["y"], G0.nodes[n]["x"]
        w = 1.0
        for _, _, d in G0.out_edges(n, data=True):
            t = hw_types(d)
            if t & {"primary", "secondary", "tertiary"}:
                w += 1.5
        for p in pois:
            if abs(p["lat"] - lat_n) <= 0.0025 and abs(p["lon"] - lon_n) <= 0.0035:
                dist = haversine(lat_n, lon_n, p["lat"], p["lon"])
                if dist <= 250.0:
                    w += 3.0 * (1.0 - dist / 250.0)
        attr_weights[n] = w

    part_dom67, quartier67, part67 = 1.0, {}, {}
    # v67 : voitures des ménages (INSEE, IRIS) et emplois (Sirene) par quartier ; la densité carroyée ne sert qu'à l'intérieur d'un quartier
    if isinstance(eff_iris, dict) and eff_iris.get("ok"):
        grid_cells = eff_iris.get("grid200") or []
        if grid_cells and len(G0.nodes) > 0:
            pop_near_by_n = {}
            for n in G0.nodes:
                lat_n, lon_n = float(G0.nodes[n]["y"]), float(G0.nodes[n]["x"])
                acc_p = 0.0
                for gc in grid_cells:
                    if abs(float(gc["lat"]) - lat_n) <= 0.0024 and abs(float(gc["lon"]) - lon_n) <= 0.0034:
                        d_m = haversine(lat_n, lon_n, float(gc["lat"]), float(gc["lon"]))
                        if d_m <= 240.0:
                            acc_p += float(gc.get("ind", 0.0)) * (1.0 - d_m / 240.0)
                pop_near_by_n[n] = acc_p
            mean_pop = float(np.mean(list(pop_near_by_n.values())))
            if mean_pop > 1.0:
                for n, p_val in pop_near_by_n.items():
                    mult_p = min(2.80, max(0.20, 0.35 + 0.65 * (p_val / mean_pop)))
                    res_weights[n] *= mult_p

    part_dom67, quartier67, part67 = quartiers67_poids(G0, res_weights, attr_weights)

    ext_nodes = []
    if G_full is not None:
        ext_nodes = [n for n in G_full.nodes if n not in in_set]
    ref_center = nodes_in.iloc[len(nodes_in) // 2]["n"]
    valid_ext = []
    if G_full is not None and ext_nodes:
        anc_to = nx.ancestors(G_full, ref_center)
        desc_from = nx.descendants(G_full, ref_center)
        valid_ext = [n for n in ext_nodes if (n in anc_to and n in desc_from)]

    ext_pool = valid_ext if len(valid_ext) >= 12 else nodes_in["n"].tolist()
    G_ref = G_full if (G_full is not None and len(valid_ext) >= 12) else G0
    ext_df = pd.DataFrame(
        [(n, G_ref.nodes[n]["y"], G_ref.nodes[n]["x"]) for n in ext_pool],
        columns=["n", "lat", "lon"],
    )
    q = 0.25
    lat_lo, lat_hi = ext_df.lat.quantile([q, 1 - q])
    lon_lo, lon_hi = ext_df.lon.quantile([q, 1 - q])
    sud = ext_df[ext_df.lat <= lat_lo].n.tolist() or ext_pool
    nord = ext_df[ext_df.lat >= lat_hi].n.tolist() or ext_pool
    ouest = ext_df[ext_df.lon <= lon_lo].n.tolist() or ext_pool
    est = ext_df[ext_df.lon >= lon_hi].n.tolist() or ext_pool

    ext_weights = {}
    for n in ext_pool:
        w = 1.0
        for _, _, d in list(G_ref.out_edges(n, data=True)) + list(G_ref.in_edges(n, data=True)):
            t = main_type(d)
            w = max(w, float(CAP_PER_H.get(t, 300)) / 250.0)
        ext_weights[n] = w

    in_ids = nodes_in["n"].tolist()
    in_res_w = [res_weights[n] for n in in_ids]
    in_attr_w = [attr_weights[n] for n in in_ids]

    # v55 (SRC-24) : pondération directionnelle des portes extérieures d'échange (sortant vs entrant) via INSEE MOBPRO RP2023
    ext_base_w = [ext_weights[x] for x in ext_pool]
    ext_sort_w = list(ext_base_w)
    ext_entr_w = list(ext_base_w)
    if isinstance(eff_mobpro, dict) and eff_mobpro.get("ok") and len(ext_pool) >= 8:
        s_rose = eff_mobpro.get("sortant_rose") or []
        e_rose = eff_mobpro.get("entrant_rose") or []
        if len(s_rose) == 8 and len(e_rose) == 8:
            sec_of_ext = [azimuth_sector_8(G_ref.nodes[x]["y"], G_ref.nodes[x]["x"]) for x in ext_pool]
            near_of_ext = [
                haversine(AUBER_CENTER[0], AUBER_CENTER[1], G_ref.nodes[x]["y"], G_ref.nodes[x]["x"]) <= 2300.0
                for x in ext_pool
            ]
            sec_cap_sum = [0.0] * 8
            for sec_i, bw in zip(sec_of_ext, ext_base_w):
                sec_cap_sum[sec_i] += bw

            def _oriented_gate_weights(rose_8, near_share_obs):
                tgt_8 = [0.80 * float(rose_8[s]) + 0.20 * 0.125 for s in range(8)]
                raw_w = [
                    bw * (tgt_8[sec_i] / max(1e-6, sec_cap_sum[sec_i]))
                    for bw, sec_i in zip(ext_base_w, sec_of_ext)
                ]
                near_sum = sum(w_i for w_i, is_n in zip(raw_w, near_of_ext) if is_n)
                far_sum = sum(w_i for w_i, is_n in zip(raw_w, near_of_ext) if not is_n)
                ns_clamped = min(0.82, max(0.18, float(near_share_obs or 0.50)))
                if near_sum > 1e-6 and far_sum > 1e-6:
                    nm = ns_clamped / near_sum
                    fm = (1.0 - ns_clamped) / far_sum
                    raw_w = [w_i * (nm if is_n else fm) for w_i, is_n in zip(raw_w, near_of_ext)]
                return raw_w

            ext_sort_w = _oriented_gate_weights(s_rose, eff_mobpro.get("sortant_near_share", 0.50))
            ext_entr_w = _oriented_gate_weights(e_rose, eff_mobpro.get("entrant_near_share", 0.50))

    # v57 : portes d'échange pondérées par les flux VOITURE INSEE rattachés à leur vraie entrée/sortie du secteur
    if G_ref is G_full:
        ext_sort_w = flux_gate_weights("sortant", ext_pool, G_ref) or ext_sort_w
        ext_entr_w = flux_gate_weights("entrant", ext_pool, G_ref) or ext_entr_w

    diag_quads = [(nord, est), (sud, ouest), (nord, ouest), (sud, est)]

    def _draw_transit_pair(i):
        if i % 10 < 7:
            p1, p2 = (nord, sud) if (i % 2 == 0) else (ouest, est)
        else:
            p1, p2 = diag_quads[(i // 2) % len(diag_quads)]
        if rng.random() < 0.5:
            p1, p2 = p2, p1
        a, b = None, None
        for _ in range(25):
            ca = _weighted_choice(rng, p1, [ext_weights[x] for x in p1])
            cb = _weighted_choice(rng, p2, [ext_weights[x] for x in p2])
            if ca != cb:
                a, b = ca, cb
                d_ab = haversine(
                    G_ref.nodes[ca]["y"], G_ref.nodes[ca]["x"],
                    G_ref.nodes[cb]["y"], G_ref.nodes[cb]["x"],
                )
                if d_ab >= 1000.0:
                    break
        if a is None or b is None or a == b:
            a = rng.choice(ext_pool)
            others = [x for x in ext_pool if x != a] or ext_pool
            b = rng.choice(others)
        return (a, b)

    transit_pur, transit_w, transit_guided = [], None, None
    use_crossing = bool(TRANSIT_REQUIRE_CROSSING and G_full is not None and G_ref is G_full)
    if use_crossing:
        # Sélection de paires qui traversent réellement Aubervilliers en S0 : chemin le plus court sous charge régionale
        # de fond (A1 / Périphérique saturés en pointe) comptant >= TRANSIT_CROSSING_MIN_EDGES tronçons intérieurs.
        if not skip_bg_annot:
            annotate_background_costs(G_full, in_set, peak_hour=True)
        # Utilise SciPy sur bg_cost lorsque FAST_PATHS est actif pour accélérer aussi les tirages multi-graines
        fp_bg = None
        if FAST_PATHS:
            bg_edges = list(G_full.edges(keys=True))
            bg_nid = {n: i for i, n in enumerate(G_full.nodes)}
            bg_nlist = list(G_full.nodes)
            bg_dref = [G_full[u][v][k] for u, v, k in bg_edges]
            bg_eu = np.fromiter((bg_nid[u] for u, _, _ in bg_edges), dtype=np.int64, count=len(bg_edges))
            bg_ev = np.fromiter((bg_nid[v] for _, v, _ in bg_edges), dtype=np.int64, count=len(bg_edges))
            bg_w = np.fromiter((float(d.get("bg_cost", 1.0)) for d in bg_dref), dtype=float, count=len(bg_edges))
            fp_bg = _FastPaths(ext_pool, bg_nid, bg_nlist, bg_edges, bg_dref, bg_eu, bg_ev, len(bg_nlist), bg_w, turn_bans_uvk=G_full.graph.get('turn_bans_uvk'))
        rejected = []
        attempts = 0
        reg_tr = build_transit_regional(G_full, in_set, ext_pool, rng, verbose=verbose)
        max_attempts = 0 if reg_tr else N_PAIRS_PER_CAT * max(1, TRANSIT_OVERSAMPLE)
        while len(transit_pur) < N_PAIRS_PER_CAT and attempts < max_attempts:
            pair = _draw_transit_pair(attempts)
            attempts += 1
            if fp_bg is not None and pair[0] in fp_bg.org_index:
                path = fp_bg.paths_from(pair[0]).get(pair[1])
                if not path:
                    continue
            else:
                try:
                    _, path = nx.bidirectional_dijkstra(G_full, pair[0], pair[1], weight="bg_cost")
                except (nx.NetworkXNoPath, nx.NodeNotFound):
                    continue
            n_in = sum(1 for x, y in zip(path[:-1], path[1:]) if x in in_set and y in in_set)
            if n_in >= TRANSIT_CROSSING_MIN_EDGES:
                transit_pur.append(pair)
            else:
                rejected.append(pair)
        if verbose and not reg_tr:
            print(f"Transit pur : {len(transit_pur)} paires traversantes retenues sur {attempts} tirages "
                  f"(les autres contournent déjà Aubervilliers en S0).")
        if reg_tr:
            transit_pur, transit_w, transit_guided = reg_tr
        elif len(transit_pur) < N_PAIRS_PER_CAT:
            missing = N_PAIRS_PER_CAT - len(transit_pur)
            if verbose:
                print(f"  Attention : {missing} paire(s) complétée(s) par des paires non traversantes (réseau trop contraint).")
            transit_pur.extend(rejected[:missing])
            while len(transit_pur) < N_PAIRS_PER_CAT:
                transit_pur.append(_draw_transit_pair(len(transit_pur)))
    else:
        for i in range(N_PAIRS_PER_CAT):
            transit_pur.append(_draw_transit_pair(i))

    # v52 : spatialisation du socle local (SRC-22) — tirage en deux étapes :
    #   (1) pool élargi de candidats (x LOCAL_STRUCT_OVERSAMPLE) tirés avec les mêmes poids résidentiel/attractif
    #       qu'en v49-v51 ;
    #   (2) routage S0 de chaque candidat (travel_time) puis re-échantillonnage SANS remplacement
    #       (A-Efraimidis-Spirakis) avec un poids croissant dans la part de voirie structurante de l'itinéraire.
    #       Le nombre de paires par catégorie — et donc le total local en unités (contrôle V01) — est strictement
    #       inchangé ; seule la répartition spatiale des trajets locaux est modifiée (les axes structurants portent
    #       mécaniquement plus de trafic local que la moyenne communale : livraisons, commerces, dessertes).
    use_spat = (LOCAL_STRUCT_BONUS > 0 and G_full is not None)
    n_cand = N_PAIRS_PER_CAT * (max(1, int(LOCAL_STRUCT_OVERSAMPLE)) if use_spat else 1)

    rep_edge_set = set()
    sp_edges = sp_nid = sp_nlist = sp_dref = sp_eu = sp_ev = sp_tt_w = None
    pv_cache = {}
    if use_spat:
        for _u, _v, _k, _d in G_full.edges(keys=True, data=True):
            _noms = [str(x).strip().lower() for x in as_list(_d.get("name"))]
            if any(("avenue de la republique" in _norm_ascii(_n)) or ("avenue de la république" in _n) for _n in _noms):
                rep_edge_set.add((_u, _v, _k))
        if FAST_PATHS:
            if use_crossing:
                sp_edges, sp_nid, sp_nlist, sp_dref, sp_eu, sp_ev = (
                    bg_edges, bg_nid, bg_nlist, bg_dref, bg_eu, bg_ev
                )
            else:
                sp_edges = list(G_full.edges(keys=True))
                sp_nid = {n: i for i, n in enumerate(G_full.nodes)}
                sp_nlist = list(G_full.nodes)
                sp_dref = [G_full[u][v][k] for u, v, k in sp_edges]
                sp_eu = np.fromiter((sp_nid[u] for u, _, _ in sp_edges), dtype=np.int64, count=len(sp_edges))
                sp_ev = np.fromiter((sp_nid[v] for _, v, _ in sp_edges), dtype=np.int64, count=len(sp_edges))
            sp_tt_w = np.fromiter(
                (float(d.get("travel_time", 1.0)) for d in sp_dref), dtype=float, count=len(sp_edges)
            )

    def _draw_local_candidate(cat):
        if cat == "sortant":
            o = _weighted_choice(rng, in_ids, in_res_w if rng.random() < part_dom67 else in_attr_w)
            d = _weighted_choice(rng, ext_pool, ext_sort_w)
        elif cat == "entrant":
            o = _weighted_choice(rng, ext_pool, ext_entr_w)
            d = _weighted_choice(rng, in_ids, in_res_w if rng.random() < part_dom67 else in_attr_w)
        else:
            o = _weighted_choice(rng, in_ids, in_res_w)
            d = _weighted_choice(rng, in_ids, in_attr_w)
            if rng.random() < 0.5:
                o, d = d, o   # aller ou retour
            if o == d:
                return None
            dist = haversine(
                coords_in.loc[o, "lat"], coords_in.loc[o, "lon"],
                coords_in.loc[d, "lat"], coords_in.loc[d, "lon"],
            )
            if not (300 <= dist <= 1800):
                return None
        return (o, d)

    def _route_struct_share(pair):
        """(part de voirie structurante, part de l'axe RD 20) du plus court chemin S0 de la paire (SciPy _FastPaths)."""
        if FAST_PATHS and sp_tt_w is not None:
            cached = pv_cache.get(pair[0])
            if cached is None:
                return None
            fp_obj, pv = cached
            path = pv.get(pair[1])
            if not path:
                return None
            edge_iter = fp_obj.route(path)
        else:
            try:
                _, path = nx.bidirectional_dijkstra(G_full, pair[0], pair[1], weight="travel_time")
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                return None
            edge_iter = route_edges(G_full, path)
        ln_tot = ln_struct = ln_rep = 0.0
        for u_e, v_e, k_e, d_e in edge_iter:
            ln = float(d_e.get("length", 50.0))
            ln_tot += ln
            if main_type(d_e) in STRUCTURANT:
                ln_struct += ln
            if (u_e, v_e, k_e) in rep_edge_set:
                ln_rep += ln
        if ln_tot <= 1.0:
            return None
        return (ln_struct / ln_tot, ln_rep / ln_tot)

    def _spatialised_list(cat):
        cands, guard = [], 0
        while len(cands) < n_cand and guard < 400000:
            guard += 1
            p = _draw_local_candidate(cat)
            if p is not None:
                cands.append(p)
        if len(cands) < N_PAIRS_PER_CAT:
            base = list(cands)
            j = 0
            while len(cands) < N_PAIRS_PER_CAT and base:
                cands.append(base[j % len(base)])
                j += 1
            while len(cands) < N_PAIRS_PER_CAT:
                cands.append((in_ids[0], in_ids[-1]))
        if use_spat and FAST_PATHS and sp_tt_w is not None:
            missing_o = [o for o in dict.fromkeys(p[0] for p in cands) if o not in pv_cache and o in sp_nid]
            if missing_o:
                fp_cat = _FastPaths(
                    missing_o, sp_nid, sp_nlist, sp_edges, sp_dref, sp_eu, sp_ev, len(sp_nlist), sp_tt_w,
                    turn_bans_uvk=G_full.graph.get("turn_bans_uvk"),
                )
                for o_m in missing_o:
                    pv_cache[o_m] = (fp_cat, fp_cat.paths_from(o_m))
        scored = []
        for p in cands:
            sh = _route_struct_share(p) if use_spat else (0.0, 0.0)
            if sh is not None:
                scored.append((p, sh[0], sh[1]))
        if len(scored) < N_PAIRS_PER_CAT:
            have = set(p for p, _, _ in scored)
            for p in cands:
                if len(scored) >= N_PAIRS_PER_CAT:
                    break
                if p not in have:
                    scored.append((p, 0.0, 0.0))
                    have.add(p)
        keyed = []
        for p, s_st, s_rp in scored:
            w = 1.0 + (LOCAL_STRUCT_BONUS * s_st if use_spat else 0.0)
            u_r = rng.random()
            keyed.append((-math.log(max(u_r, 1e-12)) / max(w, 1e-9), p, s_st, s_rp))
        keyed.sort(key=lambda t: t[0])
        winners = keyed[:N_PAIRS_PER_CAT]
        if part67 and cat in ("sortant", "entrant"):
            # v67 : chaque quartier reçoit sa part exacte des trajets (arrondi au plus fort reste)
            bout = 0 if cat == "sortant" else 1
            quota = {c: int(N_PAIRS_PER_CAT * p) for c, p in part67.items()}
            reste = sorted(part67, key=lambda c: (quota[c] - N_PAIRS_PER_CAT * part67[c], c))
            for c in reste[:N_PAIRS_PER_CAT - sum(quota.values())]:
                quota[c] += 1
            gard, autres = [], []
            for t in keyed:
                c = quartier67.get(t[1][bout])
                if quota.get(c, 0) > 0:
                    quota[c] -= 1
                    gard.append(t)
                else:
                    autres.append(t)
            winners = (gard + autres)[:N_PAIRS_PER_CAT]
        SPATIALISATION_STATS[cat] = {
            "n_candidats": len(scored),
            "mean_struct_pct": round(100.0 * float(np.mean([s for _, _, s, _ in winners])), 2),
            "mean_rep_axis_pct": round(100.0 * float(np.mean([r for _, _, _, r in winners])), 2),
            "bonus_actif": float(LOCAL_STRUCT_BONUS),
        }
        return [p for _, p, _, _ in winners]

    echange_sortant = _spatialised_list("sortant")
    echange_entrant = _spatialised_list("entrant")
    interne = _spatialised_list("interne")

    cap_share = min(0.85, max(0.0, float(CAPILLARY_IRRIGATION_SHARE)))
    cap_pairs, cap_rel_w = [], []
    if cap_share > 1e-4 and G0.number_of_edges() > 0:
        G_cap_route = G_full if G_full is not None else G0
        cache_key = (
            id(G_cap_route), G_cap_route.number_of_nodes(), G_cap_route.number_of_edges(),
            G0.number_of_nodes(), G0.number_of_edges(),
        )
        if cache_key in CAPILLARY_CACHE:
            cap_pairs, cap_rel_w = CAPILLARY_CACHE[cache_key]
        else:
            cap_pairs, cap_rel_w = build_capillary_od_cover(G0, G_cap_route)
            CAPILLARY_CACHE[cache_key] = (cap_pairs, cap_rel_w)
            if verbose and cap_pairs:
                n_u_orig = len({o for o, _ in cap_pairs})
                print(
                    f"  [v54] Irrigation capillaire « Toutes rues » : {len(cap_pairs)} liaisons multi-îlots "
                    f"({n_u_orig} carrefours origines, {cap_share*100:.0f} % du flux interne, socle local {LOCAL_REF_EQUIV_UNITS:.1f} u. invariant)."
                )

    n_int_prim = len(interne)
    if cap_pairs and n_int_prim > 0:
        sum_cap_rw = max(1e-9, float(sum(cap_rel_w)))
        target_cap_w_sum = float(n_int_prim) * (cap_share / max(1e-6, 1.0 - cap_share))
        scaled_cap_w = [round(max(1e-5, float(rw) * target_cap_w_sum / sum_cap_rw), 6) for rw in cap_rel_w]
        interne_all = list(interne) + list(cap_pairs)
        w_interne = [1.0] * n_int_prim + scaled_cap_w
    else:
        interne_all = list(interne)
        w_interne = [1.0] * len(interne_all)

    return WeightedPairsDict(
        {
            "transit_pur": transit_pur,
            "echange_sortant": echange_sortant,
            "echange_entrant": echange_entrant,
            "interne": interne_all,
        },
        weights={
            "transit_pur": transit_w or [1.0] * len(transit_pur),
            "echange_sortant": [1.0] * len(echange_sortant),
            "echange_entrant": [1.0] * len(echange_entrant),
            "interne": w_interne,
        },
        n_primary={
            "transit_pur": len(transit_pur),
            "echange_sortant": len(echange_sortant),
            "echange_entrant": len(echange_entrant),
            "interne": n_int_prim,
        },
        n_capillary=len(cap_pairs),
        guided=transit_guided,
    )


# ------------------------------------------------------------------ évaluation
def route_edges(G, path, weight_attr="travel_time"):
    for u, v in zip(path[:-1], path[1:]):
        k = min(G[u][v], key=lambda kk: G[u][v][kk].get(weight_attr, G[u][v][kk].get("travel_time", np.inf)))
        yield u, v, k, G[u][v][k]


def edge_caps(d):
    """
    Capacités horaires directionnelles (véh/h) d'une arête : (cap_double_sens, cap_sens_unique).
    - Rues étroites (residential / living_street / unclassified) : sans tag `lanes` (~90 % des cas), la capacité
      double sens (~130 véh/h/sens, croisement + stationnement) diffère de la capacité sens unique (~225 véh/h).
    - Autres types : capacité par voie (CAP_PER_H) x nb de voies par sens (tag `lanes` ou VOIES_DEFAUT).
    """
    t = main_type(d)
    lanes = None
    for v in as_list(d.get("lanes")):
        try:
            val = float(str(v))
            if val > 0:
                lanes = val
                break
        except ValueError:
            pass
    if t in NARROW_TYPES:
        two = float(CAP_LOCAL_TWOWAY[t])
        one = float(CAP_LOCAL_ONEWAY[t])
        if lanes is not None:
            if lanes >= 2:   # largeur connue : chaque sens a sa part des voies
                two = one * lanes / 2.0
            one *= max(1.0, lanes)
        return two, one
    per_lane = float(CAP_PER_H.get(t, 300))
    osm_ow = _is_osm_oneway(d)
    if lanes is not None:
        two = per_lane * max(0.75, lanes / 2.0)
        one = (per_lane * lanes) if osm_ow else (two * 1.18)
        return two, one
    n = float(VOIES_DEFAUT.get(t, 1))
    two = per_lane * n
    return two, (two if osm_ow else two * 1.18)


def _edge_capacity_h(d, bidir=None):
    """Capacité horaire directionnelle (véh/h/sens) selon le sens de circulation de l'arête."""
    two, one = edge_caps(d)
    return one if (_is_osm_oneway(d) or bidir is False) else two


def congestion_factor(rho, structurant):
    """Facteur multiplicatif du temps de roulage (loi différenciée voirie locale / axes structurants)."""
    if structurant:
        return 1.0 + STR_A * rho ** STR_B + STR_C * max(0.0, rho - STR_RHO0) ** 3
    return 1.0 + LOC_A * rho ** LOC_B + LOC_C * max(0.0, rho - LOC_RHO0) ** 2


def congestion_factor_np(rho, struct):
    loc = 1.0 + LOC_A * rho ** LOC_B + LOC_C * np.maximum(0.0, rho - LOC_RHO0) ** 2
    st = 1.0 + STR_A * rho ** STR_B + STR_C * np.maximum(0.0, rho - STR_RHO0) ** 3
    return np.where(struct, st, loc)


def regional_bg_util(d, inside_edge, peak_hour):
    """Taux d'occupation de fond (trafic francilien) : A1 / Périphérique partout, RN2 et axes externes hors commune."""
    if FOND_SOMME and "bg62" in d:
        return float(d["bg62"][0 if peak_hour else 1])
    t = main_type(d)
    if t in ("motorway", "trunk") or (t in ("primary", "secondary") and not inside_edge):
        return float(REGIONAL_BG_UTIL["peak" if peak_hour else "off"].get(t, 0.0))
    return 0.0


def annotate_background_costs(G_full, inside_nodes, peak_hour=True):
    """Coût de routage S0 sous charge régionale de fond seule (sert à choisir les paires de transit traversantes)."""
    for u, v, k, d in G_full.edges(keys=True, data=True):
        speed = float(d.get("speed_kph") or 30.0)
        tmove = float(d.get("length", 50.0)) / (max(5.0, speed) / 3.6) + float(d.get("length", 50.0)) * lenteur(d)
        c2, c1 = edge_caps(d)
        cap = max(50.0, c1 if (_is_osm_oneway(d) or not G_full.has_edge(v, u)) else c2)
        inside_e = (u in inside_nodes and v in inside_nodes)
        rho = min(RHO_CAP, regional_bg_util(d, inside_e, peak_hour))
        t = tmove * congestion_factor(rho, is_structurant(d)) + float(d.get("junction_delay", 0.0))
        h_pen = HWY_REDIRECTION_PENALTY.get(main_type(d), 0.5)
        d["bg_cost"] = t * max(0.2, 1.0 + HIERARCHY_REDIRECTION_WEIGHT * h_pen)


def _refresh_routing_weights(G_graph, hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT):
    for _, _, _, data in G_graph.edges(keys=True, data=True):
        data["route_cost"] = redirection_cost(data, hierarchy_weight=hierarchy_weight)


FAST_PATHS = True    # plus courts chemins scipy (True) ou networkx d'origine (False, option --chemins-nx)


class _TurnEdgePath(list):
    """Liste de nœuds `[n_0, ..., n_L]` enrichie des indices exacts d'arêtes `.edge_indices` (v55, virages contraints)."""

    def __init__(self, node_seq, edge_indices):
        super().__init__(node_seq)
        self.edge_indices = edge_indices


def compute_safe_turn_bans_idx(n_nodes, eu_arr, ev_arr, raw_bans_idx):
    """Filtre anti-piège (identique Python <-> JS) : conserve (ei, eo) ssi une autre sortie avant != U-turn existe."""
    if not raw_bans_idx:
        return set(), set()
    M_loc = len(eu_arr)
    valid_raw = {
        (int(ei), int(eo)) for (ei, eo) in raw_bans_idx
        if 0 <= int(ei) < M_loc and 0 <= int(eo) < M_loc and int(ev_arr[int(ei)]) == int(eu_arr[int(eo)])
    }
    if not valid_raw:
        return set(), set()
    out_by_u = [[] for _ in range(n_nodes)]
    for e_i in range(M_loc):
        out_by_u[int(eu_arr[e_i])].append(e_i)
    safe_bans = set()
    rest_nodes = set()
    for ei, eo in valid_raw:
        v = int(ev_arr[ei])
        u_prev = int(eu_arr[ei])
        if any((f != eo and int(ev_arr[f]) != u_prev and (ei, f) not in valid_raw) for f in out_by_u[v]):
            safe_bans.add((ei, eo))
            rest_nodes.add(v)
    return safe_bans, rest_nodes


class _FastPaths:
    """
    Plus courts chemins par Dijkstra sur matrice creuse (scipy).
    v55 : bascule automatiquement sur le graphe d'états de virage sélectif (*Selective Turn-State CSR*)
    lorsque des interdictions de tourner OSM (`turn_bans_idx` / `turn_bans_uvk`) sont actives.
    """

    def __init__(self, origins, nid, nodes_list, edges, dref, eu, ev, n_nodes, weights,
                 turn_bans_idx=None, turn_bans_uvk=None):
        w = np.maximum(np.asarray(weights, dtype=float), 1e-6)
        self.nid, self.nodes_list, self.edges, self.dref = nid, nodes_list, edges, dref
        self.turn_mode = False
        self.dest_state = None
        self.best_real_e = None

        eff_bans_idx = turn_bans_idx
        if eff_bans_idx is None and USE_TURN_RESTRICTIONS and turn_bans_uvk:
            eidx_loc = {e_k: idx_e for idx_e, e_k in enumerate(edges)}
            eff_bans_idx = [
                (eidx_loc[a], eidx_loc[b]) for a, b in turn_bans_uvk
                if a in eidx_loc and b in eidx_loc
            ]

        safe_bans, rest_nodes = (
            compute_safe_turn_bans_idx(n_nodes, eu, ev, eff_bans_idx)
            if (USE_TURN_RESTRICTIONS and eff_bans_idx) else (set(), set())
        )

        if not rest_nodes:
            order = np.lexsort((w, ev, eu))
            eu_s, ev_s = eu[order], ev[order]
            first = np.ones(len(order), dtype=bool)
            first[1:] = (eu_s[1:] != eu_s[:-1]) | (ev_s[1:] != ev_s[:-1])
            sel = order[first]
            self.csr = csr_matrix((w[sel], (eu[sel], ev[sel])), shape=(n_nodes, n_nodes))
            self.best = dict(zip(zip(eu[sel].tolist(), ev[sel].tolist()), sel.tolist()))
            n_states = n_nodes
        else:
            self.turn_mode = True
            M_e = len(edges)
            dest_state = np.arange(n_nodes, dtype=np.int64)
            nxt = n_nodes
            for v_r in sorted(rest_nodes):
                dest_state[v_r] = nxt
                nxt += 1
            arr_state = np.full(M_e, -1, dtype=np.int64)
            out_by_u = [[] for _ in range(n_nodes)]
            for e_i in range(M_e):
                u_i, v_i = int(eu[e_i]), int(ev[e_i])
                out_by_u[u_i].append(e_i)
                if v_i in rest_nodes:
                    arr_state[e_i] = nxt
                    nxt += 1

            arc_u, arc_v, arc_w, arc_re = [], [], [], []
            for e_i in range(M_e):
                u_i, v_i = int(eu[e_i]), int(ev[e_i])
                tgt = int(arr_state[e_i]) if v_i in rest_nodes else v_i
                arc_u.append(u_i)
                arc_v.append(tgt)
                arc_w.append(float(w[e_i]))
                arc_re.append(e_i)

            for e_i in range(M_e):
                s_e = int(arr_state[e_i])
                if s_e < 0:
                    continue
                v_i = int(ev[e_i])
                arc_u.append(s_e)
                arc_v.append(int(dest_state[v_i]))
                arc_w.append(1e-9)
                arc_re.append(-1)
                for f_i in out_by_u[v_i]:
                    if (e_i, f_i) in safe_bans:
                        continue
                    vf = int(ev[f_i])
                    tgt_f = int(arr_state[f_i]) if vf in rest_nodes else vf
                    arc_u.append(s_e)
                    arc_v.append(tgt_f)
                    arc_w.append(float(w[f_i]))
                    arc_re.append(f_i)

            au = np.asarray(arc_u, dtype=np.int64)
            av = np.asarray(arc_v, dtype=np.int64)
            aw = np.asarray(arc_w, dtype=float)
            ar = np.asarray(arc_re, dtype=np.int64)
            idx_tie = np.arange(len(aw), dtype=np.int64)
            order = np.lexsort((idx_tie, aw, av, au))
            us, vs = au[order], av[order]
            first = np.ones(len(order), dtype=bool)
            first[1:] = (us[1:] != us[:-1]) | (vs[1:] != vs[:-1])
            sel = order[first]
            n_states = nxt
            self.csr = csr_matrix((aw[sel], (au[sel], av[sel])), shape=(n_states, n_states))
            self.dest_state = dest_state
            self.best_real_e = dict(zip(zip(au[sel].tolist(), av[sel].tolist()), ar[sel].tolist()))
            self.best = None

        org = [o for o in origins if o in nid]
        self.org_index = {o: i for i, o in enumerate(org)}
        if org:
            _, pred = _sp_dijkstra(self.csr, directed=True, indices=[nid[o] for o in org], return_predecessors=True)
            self.pred = pred
        else:
            self.pred = np.empty((0, n_states), dtype=np.int32)

    def paths_from(self, o):
        return _PathView(self, o)

    def route(self, path):
        edges, dref = self.edges, self.dref
        e_indices = getattr(path, "edge_indices", None)
        if e_indices is not None:
            for i in e_indices:
                u, v, k = edges[i]
                yield u, v, k, dref[i]
            return
        nid, best = self.nid, self.best
        for a, b in zip(path[:-1], path[1:]):
            i = best[(nid[a], nid[b])]
            u, v, k = edges[i]
            yield u, v, k, dref[i]


class _PathView:
    """Interface minimale `.get(dest)` -> liste de nœuds (ou `_TurnEdgePath` si restrictions de virage actives)."""

    def __init__(self, fp, o):
        self.fp, self.o = fp, o
        self.o_i = fp.nid[o]
        self.row = fp.pred[fp.org_index[o]].tolist()

    def get(self, dest):
        fp = self.fp
        d_i = fp.nid.get(dest)
        if d_i is None:
            return None
        if d_i == self.o_i:
            return _TurnEdgePath([self.o], []) if fp.turn_mode else [self.o]
        row = self.row
        if not fp.turn_mode:
            if row[d_i] < 0:
                return None
            seq = [d_i]
            while seq[-1] != self.o_i:
                seq.append(row[seq[-1]])
            nl = fp.nodes_list
            return [nl[i] for i in reversed(seq)]

        t_d = int(fp.dest_state[d_i])
        if row[t_d] < 0:
            return None
        cur = t_d
        e_seq = []
        best_re = fp.best_real_e
        guard = 0
        max_g = len(row) + 4
        while cur != self.o_i and guard < max_g:
            guard += 1
            prv = row[cur]
            if prv < 0:
                return None
            re_i = best_re[(prv, cur)]
            if re_i >= 0:
                e_seq.append(re_i)
            cur = prv
        e_seq.reverse()
        edges = fp.edges
        node_seq = [self.o] + [edges[i][1] for i in e_seq]
        return _TurnEdgePath(node_seq, e_seq)


def _heapq_turn_aware_paths(o_node, nid, nodes_list, edges, eu, ev, n_nodes, weights, safe_bans, rest_nodes):
    """Repli Python pur (`--chemins-nx`) du graphe d'états de virage sélectif, garantissant 0 % d'écart avec SciPy."""
    if o_node not in nid:
        return {}
    M_e = len(edges)
    w = np.maximum(np.asarray(weights, dtype=float), 1e-6)
    dest_state = np.arange(n_nodes, dtype=np.int64)
    nxt = n_nodes
    for v_r in sorted(rest_nodes):
        dest_state[v_r] = nxt
        nxt += 1
    arr_state = np.full(M_e, -1, dtype=np.int64)
    out_by_u = [[] for _ in range(n_nodes)]
    for e_i in range(M_e):
        u_i, v_i = int(eu[e_i]), int(ev[e_i])
        out_by_u[u_i].append(e_i)
        if v_i in rest_nodes:
            arr_state[e_i] = nxt
            nxt += 1

    adj = [[] for _ in range(nxt)]
    for e_i in range(M_e):
        u_i, v_i = int(eu[e_i]), int(ev[e_i])
        tgt = int(arr_state[e_i]) if v_i in rest_nodes else v_i
        adj[u_i].append((tgt, float(w[e_i]), e_i))
    for e_i in range(M_e):
        s_e = int(arr_state[e_i])
        if s_e < 0:
            continue
        v_i = int(ev[e_i])
        adj[s_e].append((int(dest_state[v_i]), 1e-9, -1))
        for f_i in out_by_u[v_i]:
            if (e_i, f_i) in safe_bans:
                continue
            vf = int(ev[f_i])
            tgt_f = int(arr_state[f_i]) if vf in rest_nodes else vf
            adj[s_e].append((tgt_f, float(w[f_i]), f_i))

    o_i = nid[o_node]
    dist = [1e30] * nxt
    prev_st = [-1] * nxt
    prev_re = [-1] * nxt
    dist[o_i] = 0.0
    hq = [(0.0, o_i)]
    while hq:
        d_u, u_st = heapq.heappop(hq)
        if d_u > dist[u_st]:
            continue
        for v_st, w_arc, re_i in adj[u_st]:
            nd = d_u + w_arc
            if nd < dist[v_st]:
                dist[v_st] = nd
                prev_st[v_st] = u_st
                prev_re[v_st] = re_i
                heapq.heappush(hq, (nd, v_st))

    class _NxTurnView:
        def get(self, dest):
            d_i = nid.get(dest)
            if d_i is None:
                return None
            if d_i == o_i:
                return _TurnEdgePath([o_node], [])
            t_d = int(dest_state[d_i])
            if prev_st[t_d] < 0:
                return None
            cur = t_d
            e_seq = []
            while cur != o_i:
                re_i = prev_re[cur]
                if re_i >= 0:
                    e_seq.append(re_i)
                cur = prev_st[cur]
                if cur < 0:
                    return None
            e_seq.reverse()
            return _TurnEdgePath([o_node] + [edges[i][1] for i in e_seq], e_seq)

    return _NxTurnView()


# ------------------------------------------------------------------ v65 : affectation vectorisée
class _StructureChemins:
    """v65 : graphe d'états de virage construit une fois par réseau (même graphe que `_FastPaths`) ; seuls les temps changent ensuite."""
    _memo = {}

    @classmethod
    def pour(cls, n_nodes, eu, ev, bans):
        cle = (n_nodes, eu.tobytes(), ev.tobytes(), tuple(bans or ()))
        st = cls._memo.get(cle)
        if st is None:
            if len(cls._memo) >= 12:
                cls._memo.pop(next(iter(cls._memo)))
            st = cls._memo[cle] = cls(n_nodes, eu, ev, bans)
        return st

    def __init__(self, n_nodes, eu, ev, bans):
        safe, rest = compute_safe_turn_bans_idx(n_nodes, eu, ev, bans) if bans else (set(), set())
        M_e = len(eu)
        if not rest:
            au, av, ar, n_st = eu, ev, np.arange(M_e, dtype=np.int64), n_nodes
            self.dest_state = np.arange(n_nodes, dtype=np.int64)
        else:
            self.dest_state = np.arange(n_nodes, dtype=np.int64)
            nxt = n_nodes
            for v_r in sorted(rest):
                self.dest_state[v_r] = nxt
                nxt += 1
            arr = np.full(M_e, -1, dtype=np.int64)
            sorties = [[] for _ in range(n_nodes)]
            eul, evl = eu.tolist(), ev.tolist()
            for e in range(M_e):
                sorties[eul[e]].append(e)
                if evl[e] in rest:
                    arr[e] = nxt
                    nxt += 1
            cible = np.where(arr >= 0, arr, ev).tolist()
            lu, lv, lr = list(eul), list(cible), list(range(M_e))
            for e in range(M_e):
                if arr[e] < 0:
                    continue
                lu.append(int(arr[e])); lv.append(int(self.dest_state[evl[e]])); lr.append(-1)
                for f in sorties[evl[e]]:
                    if (e, f) not in safe:
                        lu.append(int(arr[e])); lv.append(cible[f]); lr.append(f)
            au, av, ar, n_st = np.array(lu, dtype=np.int64), np.array(lv, dtype=np.int64), np.array(lr, dtype=np.int64), nxt
        self.n = n_st
        ordre = np.lexsort((np.arange(len(au)), av, au))
        cle = au[ordre] * n_st + av[ordre]
        prem = np.ones(len(cle), dtype=bool)
        prem[1:] = cle[1:] != cle[:-1]
        self.ar = ar[ordre]                       # arc -> tronçon réel (-1 : arc fictif)
        self.debut = np.flatnonzero(prem)         # premier arc de chaque couple (départ, arrivée)
        self.groupe = np.cumsum(prem) - 1
        self.cles = cle[self.debut]
        self.multiples = len(self.debut) < len(cle)
        self.indices = (self.cles % n_st).astype(np.int32)
        self.indptr = np.zeros(n_st + 1, dtype=np.int32)
        np.cumsum(np.bincount(self.cles // n_st, minlength=n_st), out=self.indptr[1:])

    def arbres(self, w, origines):
        """Plus courts chemins depuis `origines` ; renvoie (prédécesseurs, tronçon réel de chaque arc)."""
        w = np.maximum(w, 1e-6)
        aw = np.where(self.ar >= 0, w[self.ar], 1e-9)
        if self.multiples:                        # tronçons parallèles : le plus rapide, puis le premier
            o = np.lexsort((aw, self.groupe))
            sel = o[self.debut]
        else:
            sel = self.debut
        csr = csr_matrix((aw[sel], self.indices, self.indptr), shape=(self.n, self.n))
        _, pred = _sp_dijkstra(csr, directed=True, indices=origines, return_predecessors=True)
        return pred, self.ar[sel]

    def traces(self, pred, reel, lig, src, dst):
        """Tronçons de tous les trajets, à la suite : (tronçons dans l'ordre de parcours, numéro de trajet, trajets reliés)."""
        cur = self.dest_state[dst].copy()
        plat = pred.ravel()
        base = lig.astype(np.int64) * self.n
        relie = (src == dst) | (plat[base + cur] >= 0)
        act = np.flatnonzero(relie & (src != dst))
        cur, base, but = cur[act], base[act], src[act]
        l_e, l_p = [], []
        while len(act):
            prv = plat[base + cur].astype(np.int64)
            l_e.append(reel[np.searchsorted(self.cles, prv * self.n + cur)])
            l_p.append(act)
            suite = prv != but
            act, base, but, cur = act[suite], base[suite], but[suite], prv[suite]
        if not l_e:
            return np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64), relie
        e, p = np.concatenate(l_e[::-1]), np.concatenate(l_p[::-1])
        o = np.argsort(p, kind="stable")
        e, p = e[o], p[o]
        ok = e >= 0
        return e[ok], p[ok], relie


COEURS = min(8, os.cpu_count() or 1)   # v65 : processus utilisés pour les plus courts chemins (--coeurs)
_EQUIPE = None


def _lot_chemins(st, w, org, lig, src, dst):
    """Un paquet d'origines, calculé dans un autre processus."""
    pred, reel = st.arbres(w, org)
    e, p, ok = st.traces(pred, reel, lig, src, dst)
    return e.astype(np.int32), p.astype(np.int32), ok


def _calculer_lots(taches):
    """Répartit les paquets sur COEURS processus ; sans processus disponible, les calcule ici. Le résultat ne dépend pas du nombre de coeurs."""
    global _EQUIPE, COEURS
    if COEURS > 1 and len(taches) > 1:
        try:
            if _EQUIPE is None:
                _EQUIPE = ProcessPoolExecutor(COEURS)
            return [f.result() for f in [_EQUIPE.submit(_lot_chemins, *t) for t in taches]]
        except (OSError, RuntimeError, PermissionError) as err:
            print(f"  [v65] calcul sur un seul coeur ({type(err).__name__}).")
            COEURS, _EQUIPE = 1, None
    return [_lot_chemins(*t) for t in taches]


class _Cumul:
    """v65 : moyenne MSA par tronçon dans un tableau ; rend un Counter dont les clés sont dans le même ordre que l'ancien calcul."""

    def __init__(self, n, cles):
        self.v, self.cles, self.vus, self.ordre = np.zeros(n), cles, np.zeros(n, dtype=bool), []

    def ajouter(self, idx, poids, msa_w):
        self.v = (1.0 - msa_w) * self.v + msa_w * np.bincount(idx, weights=poids, minlength=len(self.v))
        if len(idx) and not self.vus[idx].all():
            u, pr = np.unique(idx, return_index=True)
            cur = [self.cles[i] for i in u[np.argsort(pr)].tolist()]
            anciens = set(self.ordre)
            self.ordre.extend(e for e in set(self.ordre) | set(cur) if e not in anciens)
            self.vus[u] = True

    def counter(self, rang):
        out = Counter()
        dict.update(out, zip(self.ordre, self.v[[rang[e] for e in self.ordre]].tolist()))
        return out


def _somme(x):
    """Somme de gauche à droite, comme une boucle `+=` (np.sum regroupe les termes et change le dernier chiffre)."""
    return float(np.cumsum(x)[-1]) if len(x) else 0.0


class _Suivi:
    """v65 : parts de trajets par comptage suivi (track_edges), même calcul et même ordre des clés que les dictionnaires d'origine."""

    def __init__(self):
        self.cle = np.empty(0, dtype=np.int64)
        self.rang = np.empty(0, dtype=np.int64)
        self.v = np.empty((0, 0))
        self.n = 0

    def ajouter(self, cle, val, msa_w):
        """cle : clés sans doublon dans l'ordre d'apparition ; val : contributions déjà pondérées, (k, n_colonnes)."""
        if self.v.shape[1] != val.shape[1]:
            self.v = np.empty((0, val.shape[1]))
        self.v = self.v * (1.0 - msa_w)
        pos = np.searchsorted(self.cle, cle)
        connu = pos < len(self.cle)
        connu[connu] = self.cle[pos[connu]] == cle[connu]
        self.v[pos[connu]] += val[connu]
        nv = ~connu
        if nv.any():
            c2 = np.concatenate([self.cle, cle[nv]])
            r2 = np.concatenate([self.rang, self.n + np.flatnonzero(nv)])
            v2 = np.concatenate([self.v, val[nv]])
            o = np.argsort(c2, kind="stable")
            self.cle, self.rang, self.v = c2[o], r2[o], v2[o]
        self.n += len(cle)

    def lignes(self):
        o = np.argsort(self.rang, kind="stable")
        return self.cle[o].tolist(), self.v[o]


def _affectation_rapide(iters, cats, trajets, unit_w, st, nid, edges, dref, cur_w, push_times, scale_mult, len_arr,
                        urb_e, in_e, in_set_eval, eff_excl_mwy, inside_nodes, track_edges):
    """
    v65 : remplace la boucle MSA écrite trajet par trajet. Mêmes chemins, mêmes additions dans le même ordre, donc mêmes résultats au
    dernier chiffre près. `trajets[c]` : liste (origine, destination, gps, poids restant, indice de paire, poids fixe) dans l'ordre d'origine.
    """
    M = len(edges)
    noms_l, nom_id, nom_e = [], {}, np.full(M, -1, dtype=np.int64)
    for i, d in enumerate(dref):
        nm = street_name(d)
        if nm:
            if nm not in nom_id:
                nom_id[nm] = len(noms_l)
                noms_l.append(nm)
            nom_e[i] = nom_id[nm]
    n_nom = max(1, len(noms_l))
    # tous les trajets à la suite, dans l'ordre des catégories
    lst = [(i_c, *t) for i_c, c in enumerate(cats) for t in trajets[c]]
    cat = np.array([t[0] for t in lst], dtype=np.int64)
    src = np.array([nid[t[1]] for t in lst], dtype=np.int64)
    dst = np.array([nid[t[2]] for t in lst], dtype=np.int64)
    rem = np.array([t[4] for t in lst], dtype=float)
    pid = np.array([t[5] for t in lst], dtype=np.int64)
    fix = np.array([t[6] for t in lst], dtype=float)
    wt = np.array([unit_w[c] for c in cats])[cat] * rem if lst else np.empty(0)
    tr = cat == 0
    # les conducteurs guidés et tous les trajets locaux suivent le temps de parcours : un seul calcul par origine
    temps = ~tr | (np.array([t[3] for t in lst], dtype=np.int64) == 1)
    lots = []
    for masque, k_w in ((~temps, "rc"), (temps, "t")):
        q = np.flatnonzero(masque)
        if len(q):
            org, lig = np.unique(src[q], return_inverse=True)
            lots.append((q, org, lig, k_w))
    # paquets de taille voisine, deux par coeur environ
    taille = max(1, int(np.ceil(sum(len(z[1]) for z in lots) / max(1, 2 * COEURS if COEURS > 1 else 1))))
    paquets = []
    for q, org, lig, k_w in lots:
        n_p = max(1, round(len(org) / taille))
        for b in np.array_split(np.arange(len(org)), n_p):
            m_b = (lig >= b[0]) & (lig <= b[-1])
            paquets.append((q[m_b], org[b], lig[m_b] - b[0], k_w))
    touche_bout = np.array([(t[1] in in_set_eval) or (t[2] in in_set_eval) for t in lst], dtype=bool)
    if track_edges:
        s_e, s_i, s_a = [], [], []
        ind = {e: i for i, e in enumerate(edges)}
        for e, z in track_edges.items():
            for i_t, a_t in z:
                if e in ind:
                    s_e.append(ind[e]); s_i.append(i_t); s_a.append(a_t)
        o = np.argsort(np.array(s_e, dtype=np.int64), kind="stable")
        s_e, s_i, s_a = np.array(s_e, dtype=np.int64)[o], np.array(s_i, dtype=np.int64)[o], np.array(s_a, dtype=float)[o]
        s_n = np.bincount(s_e, minlength=M)
        s_d = np.concatenate([[0], np.cumsum(s_n)[:-1]])
        n_i = int(s_i.max()) + 1 if len(s_i) else 1
        suivi, croise = _Suivi(), _Suivi()

    C = {k: _Cumul(M, edges) for k in ["tous", "transit", "croise"] + [("c", c) for c in cats] + [("f", c) for c in cats]}
    C_nom = _Cumul(n_nom, noms_l or [""])
    msa = Counter()
    n_ok = {c: 0 for c in cats}
    q_sim = rho = None

    def moy(cle, x, w):
        msa[cle] = (1.0 - w) * msa[cle] + w * float(x)

    for it in range(iters):
        msa_w = 2.0 / float(it + 2)
        l_e, l_p, relie = [], [], np.zeros(len(lst), dtype=bool)
        for (q, *_), (e, p, ok) in zip(paquets, _calculer_lots([(st, cur_w[k_w], org, lig, src[q], dst[q]) for q, org, lig, k_w in paquets])):
            l_e.append(e.astype(np.int64)); l_p.append(q[p]); relie[q] = ok
        e_f = np.concatenate(l_e) if l_e else np.empty(0, dtype=np.int64)
        p_f = np.concatenate(l_p) if l_p else np.empty(0, dtype=np.int64)
        o = np.argsort(p_f, kind="stable")
        e_f, p_f = e_f[o], p_f[o]
        w_f, c_f, t_f = wt[p_f], cat[p_f], tr[p_f]
        C["tous"].ajouter(e_f, w_f, msa_w)
        C["transit"].ajouter(e_f[t_f], w_f[t_f], msa_w)
        for i_c, c in enumerate(cats):
            m_c = c_f == i_c
            C[("c", c)].ajouter(e_f[m_c], rem[p_f[m_c]], msa_w)
            C[("f", c)].ajouter(e_f[m_c], fix[p_f[m_c]], msa_w)
            r_c = relie & (cat == i_c)
            n_ok[c] = int(r_c.sum())
            moy(("n", c), _somme(rem[r_c]), msa_w)
            moy(("nf", c), _somme(fix[r_c]), msa_w)
        # noms de rues : une seule fois par trajet
        m_n = nom_e[e_f] >= 0
        kn = np.unique(p_f[m_n] * n_nom + nom_e[e_f[m_n]])
        C_nom.ajouter(kn % n_nom, wt[kn // n_nom], msa_w)
        # passage par la commune
        u_f, i_f = urb_e[e_f], in_e[e_f]
        m_urb = np.bincount(p_f[u_f], weights=len_arr[e_f[u_f]], minlength=len(lst))
        m_tous = np.bincount(p_f[i_f], weights=len_arr[e_f[i_f]], minlength=len(lst))
        if eff_excl_mwy:
            touche = croi = m_urb >= MIN_COMMUNE_TOUCH_M
        else:
            touche, croi = touche_bout | (m_tous > 0.0), m_tous > 0.0
        croi = croi & tr & relie
        moy("reseau", _somme(wt[relie]), msa_w)
        moy("commune", _somme(wt[relie & touche]), msa_w)
        moy("tr_total", _somme(wt[relie & tr]), msa_w)
        moy("tr_cross", _somme(wt[croi]), msa_w)
        moy("tr_cross_n", _somme(rem[croi]), msa_w)
        moy("dehors", int((t_f & ~i_f).sum()) if inside_nodes is not None else 0, msa_w)
        m_x = u_f & croi[p_f]
        C["croise"].ajouter(e_f[m_x], rem[p_f[m_x]], msa_w)
        if track_edges:
            nb = s_n[e_f]
            m_t = nb > 0
            nb, e_t, p_t = nb[m_t], e_f[m_t], p_f[m_t]
            pos = np.repeat(s_d[e_t], nb) + np.arange(int(nb.sum())) - np.repeat(np.cumsum(nb) - nb, nb)
            cle = np.repeat(p_t, nb) * n_i + s_i[pos]
            u, pr, inv = np.unique(cle, return_index=True, return_inverse=True)
            a = np.bincount(inv.ravel(), weights=s_a[pos], minlength=len(u))
            o = np.argsort(pr)
            u, a = u[o], a[o]
            suivi.ajouter(u, np.column_stack([msa_w * a, msa_w * a * wt[u // n_i]]), msa_w)
            q_x = np.flatnonzero(croi)
            croise.ajouter(q_x, np.full((len(q_x), 1), msa_w), msa_w)
        q_sim = C["tous"].v * scale_mult
        rho = push_times(q_sim, ecrire=(it == iters - 1))

    rang_e = {e: i for i, e in enumerate(edges)}
    part, flux, croix = {}, {}, {}
    if track_edges:
        cl, v = suivi.lignes()
        for k, (a, f) in zip(cl, v.tolist()):
            t = k // n_i
            cc = (cats[cat[t]], int(pid[t]))
            part.setdefault(cc, {})[k % n_i] = a
            flux.setdefault(cc, {})[k % n_i] = f
        cl, v = croise.lignes()
        croix = {int(pid[t]): x[0] for t, x in zip(cl, v.tolist())}
    return {"rho": rho, "q_sim": q_sim, "msa": msa, "n_ok": n_ok, "part": part, "flux": flux, "croix": croix,
            "noms": C_nom.counter(nom_id or {"": 0}), **{k: c.counter(rang_e) for k, c in C.items()}}


def evaluate(G, pairs_by_cat, peak_hour=False, G_route=None, inside_nodes=None,
             modal_shift_by_cat=None, flow_shares=None, hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT,
             demand_scale_h=DEMAND_SCALE_H_DEFAULT, iters_override=None,
             ligne_15=False, pair_l15_aff=None,
             republique_ow=False, republique_parvis=False, rep_info=None, pair_rep_aff=None,
             period_mode=None, local_fixed=None, exclude_mwy=None, pair_pend_cos=None,
             pair_edp_pull=None, rep_dt_bus_rel=None, evap_rate=0.0, transit_units=None,
             local_units=None, local_split=None, peak_demand_factor_override=None, track_edges=None):
    """
    Équilibre MSA actif en hors pointe (OFFPEAK_ITERS) comme en pointe (BPR_ITERS).
    Intègre :
      - loi d'hyper-congestion différenciée voirie locale / axes structurants ;
      - friction face-à-face sur voies étroites à double sens (residential, unclassified, tertiary, living_street) ;
      - cisaillement latéral réduit de 45 % lorsque les rues affluentes sont canalisées en sens unique ;
      - dissuasion GPS Waze sur les boucles de mailles à sens unique et zones 20 km/h pour le transit pur ;
      - abattement OD Est-Ouest à la source lorsque l'option Métro Ligne 15 est activée.
    """
    flow_shares = flow_shares or FLOW_SHARES
    modal_shift_by_cat = modal_shift_by_cat or {}
    pair_l15_aff = pair_l15_aff or {}
    pair_rep_aff = pair_rep_aff or {}
    pair_pend_cos = pair_pend_cos or {}
    pair_edp_pull = pair_edp_pull or {}
    rep_dt_bus_rel_v = 0.0 if rep_dt_bus_rel is None else float(rep_dt_bus_rel)
    evap_rate_v = max(0.0, min(1.0, float(evap_rate)))
    rep_info = rep_info or {}
    # local_fixed est conservé dans la signature pour compatibilité (socle local toujours verrouillé)
    eff_excl_mwy = EXCLUDE_MOTORWAY_FROM_COMMUNE if exclude_mwy is None else bool(exclude_mwy)
    if period_mode is None:
        eff_prd = (PEAK_PERIOD_MODE if PEAK_PERIOD_MODE in ("peak", "hpm", "hps") else "peak") if peak_hour else "offpeak"
    else:
        eff_prd = str(period_mode).lower()
        peak_hour = (eff_prd != "offpeak")
    rep_forbid_set = set(rep_info.get("forbid", ()))
    rep_keep_set = set(rep_info.get("keep", ()))
    rep_vhugo_set = set(rep_info.get("vhugo", ()))
    rep_parvis_set = set(rep_info.get("parvis", ()))
    ferragus_virt_set = set(rep_info.get("ferragus_virtual_we", ()))

    if G_route is not None:
        G_eval = G_route.copy()
        for u, v, k in list(G_eval.edges(keys=True)):
            if u in G and v in G and not G.has_edge(u, v, k):
                G_eval.remove_edge(u, v, k)
        for u, v, k, d in G.edges(keys=True, data=True):
            if G_eval.has_edge(u, v, k):
                for attr in ("speed_kph", "junction_delay", "travel_time"):
                    if attr in d:
                        G_eval[u][v][k][attr] = d[attr]
        _appliquer_plan_hors_g0(G_eval, G)   # v61
    else:
        G_eval = G.copy()

    # Par défaut, les brins virtuels Ouest->Est de la rue Ferragus sont fermés sauf si la variante Parvis Mairie est active
    if ferragus_virt_set and not (republique_ow and republique_parvis):
        for u_fv, v_fv, k_fv in ferragus_virt_set:
            if G_eval.has_edge(u_fv, v_fv, k_fv):
                G_eval.remove_edge(u_fv, v_fv, k_fv)

    # Coupure à la circulation automobile générale (les bus restent modélisés en site propre à contre-sens)
    if republique_ow and rep_forbid_set:
        for u, v, k in sorted(rep_forbid_set):
            if G_eval.has_edge(u, v, k):
                out_deg = sum(1 for _ in G_eval.out_edges(u))
                in_deg = sum(1 for _ in G_eval.in_edges(v))
                if out_deg > 1 and in_deg > 1:
                    G_eval.remove_edge(u, v, k)
        if republique_parvis and rep_parvis_set:
            for u, v, k in sorted(rep_parvis_set):
                if G_eval.has_edge(u, v, k):
                    out_deg = sum(1 for _ in G_eval.out_edges(u))
                    in_deg = sum(1 for _ in G_eval.in_edges(v))
                    if out_deg > 1 and in_deg > 1:
                        G_eval.remove_edge(u, v, k)

    edges = list(G_eval.edges(keys=True))
    M = len(edges)
    nid = {n: i for i, n in enumerate(G_eval.nodes)}
    n_nodes = len(nid)
    eidx = {e: i for i, e in enumerate(edges)}
    dref = [G_eval[u][v][k] for u, v, k in edges]
    raw_tb_uvk = G_eval.graph.get("turn_bans_uvk") if USE_TURN_RESTRICTIONS else None
    turn_bans_idx_eval = (
        [(eidx[a], eidx[b]) for a, b in raw_tb_uvk if a in eidx and b in eidx]
        if raw_tb_uvk else []
    )
    eu = np.fromiter((nid[u] for u, _, _ in edges), dtype=np.int64, count=M)
    ev = np.fromiter((nid[v] for _, v, _ in edges), dtype=np.int64, count=M)
    tmove = np.empty(M)
    jdel = np.empty(M)
    cap2 = np.empty(M)
    cap1 = np.empty(M)
    hpen = np.empty(M)
    struct = np.zeros(M, dtype=bool)
    motor = np.zeros(M, dtype=bool)
    mwy_only = np.zeros(M, dtype=bool)
    len_arr = np.empty(M)
    narrow = np.zeros(M, dtype=bool)
    osm_one = np.zeros(M, dtype=bool)
    inside_e = np.zeros(M, dtype=bool)
    calm_e = np.zeros(M, dtype=bool)
    ew_e = np.zeros(M, dtype=bool)
    rep_keep_e = np.zeros(M, dtype=bool)
    rep_vhugo_e = np.zeros(M, dtype=bool)
    rev_idx = np.full(M, -1, dtype=np.int64)
    voies69 = np.zeros(M); a69 = np.zeros(M); cf73 = np.zeros(M); gc73 = np.zeros(M)
    for i, ((u, v, k), d) in enumerate(zip(edges, dref)):
        a69[i] = retard_69(u, v)[0]; cf73[i], gc73[i] = feu_73(u, v)
        for lv in as_list(d.get("lanes")):
            try:
                if float(str(lv)) > 0:
                    voies69[i] = round(float(str(lv)), 2)
                    break
            except ValueError:
                pass
        is_rk = (u, v, k) in rep_keep_set
        speed = float(d.get("speed_kph") or 30.0)
        if republique_ow and is_rk:
            speed = min(speed, REP_CALM_KMH)
        tmove[i] = float(d.get("length", 50.0)) / (max(5.0, speed) / 3.6) + float(d.get("length", 50.0)) * lenteur(d)
        jdel[i] = float(d.get("junction_delay", 0.0))
        cap2[i], cap1[i] = edge_caps(d)
        t_main = main_type(d)
        hpen[i] = HWY_REDIRECTION_PENALTY.get(t_main, 0.5)
        len_arr[i] = float(d.get("length", 50.0))
        struct[i] = is_structurant(d)
        h_set = hw_types(d)
        motor[i] = bool(h_set & {"motorway", "trunk"})
        mwy_only[i] = ("motorway" in h_set)
        narrow[i] = t_main in NARROW_TYPES
        osm_one[i] = _is_osm_oneway(d)
        inside_e[i] = (u in G and v in G)
        rep_keep_e[i] = is_rk
        rep_vhugo_e[i] = (u, v, k) in rep_vhugo_set
        calm_e[i] = (not struct[i]) and (speed <= 21.0)
        dx_m = abs(G_eval.nodes[v]["x"] - G_eval.nodes[u]["x"]) * 0.657
        dy_m = abs(G_eval.nodes[v]["y"] - G_eval.nodes[u]["y"])
        ew_e[i] = dx_m > dy_m * 1.1
        if u != v and G_eval.has_edge(v, u):
            rev_idx[i] = eidx[(v, u, next(iter(G_eval[v][u])))]

    bidir = rev_idx >= 0
    is_one = osm_one | ~bidir
    new_sb_one = (~struct) & is_one & (~osm_one)
    # Sur l'Av. de la République réaménagée (RD 20), l'emprise libérée est dédiée à la voie BUS à contre-sens
    # et à la piste cyclable bidirectionnelle rive SO : la circulation générale conserve 1 seule voie (cap2 * 1.03)
    cap_raw = np.where(is_one, cap1, cap2)
    if republique_ow:
        cap_raw = np.where(rep_keep_e, cap2 * REP_KEEP_CAP_FACTOR, cap_raw)
    cap = np.maximum(50.0, cap_raw)
    jdel_eff = jdel * np.where(narrow & is_one & (jdel < 10.0), ONEWAY_STATIC_JDEL_FACTOR, 1.0)
    if republique_ow:
        jdel_eff = jdel_eff * np.where(rep_keep_e & is_one, REP_ONEWAY_JDEL_FACTOR, 1.0)
        jdel_eff = jdel_eff * np.where(rep_vhugo_e & (~rep_keep_e), REP_VHUGO_JDEL_FACTOR, 1.0)

    # Flux de la voie réservée aux BUS à contre-sens (4-Chemins -> Mairie) injecté aux carrefours traversés
    bus_in_nodes = np.zeros(n_nodes)
    if republique_ow and rep_forbid_set:
        q_bus_contra = REP_BUS_UVP_PEAK if peak_hour else REP_BUS_UVP_OFFPEAK
        for _u_b, v_b, _k_b in rep_forbid_set:
            if v_b in nid:
                bus_in_nodes[nid[v_b]] += q_bus_contra
    bg_raw = np.array([regional_bg_util(d, bool(inside_e[i]), peak_hour) for i, d in enumerate(dref)]) * cap
    bg = bg_raw * np.where(ew_e, 1.0 - L15_BG_RELIEF, 1.0) if ligne_15 else bg_raw
    rev_safe = np.where(bidir, rev_idx, 0)
    has_rev_narrow = narrow & bidir
    loc_mask = ~struct
    lat_conf_w = np.where(is_one, ONEWAY_SHEAR_FACTOR, 1.0)
    shear_mask = struct & ~motor
    extra_hpen = np.where(new_sb_one, SB_ONEWAY_TRANSIT_PEN, 0.0) + np.where(calm_e, CALM_TRANSIT_PEN, 0.0)
    route_mult = (
        np.maximum(0.2, 1.0 + float(hierarchy_weight) * (hpen + extra_hpen))
        if hierarchy_weight > 0 else np.ones(M)
    )

    P69 = RETARDS_69["parametres"]; H69 = float(P69["file_periode_h"]); PART_CHOIX = float(P69.get("file_part_choix", 0.0))
    feu69 = cf73 > 0
    capf69 = np.maximum(30.0, cf73)
    rouge73 = 0.5 * float(FEUX_73["cycle_s"]) * (1.0 - gc73) ** 2 * jdel_eff / np.maximum(0.1, jdel)   # attente du rouge, sans file
    voies69 = np.maximum(1.0, voies69); len69 = np.maximum(20.0, len_arr)

    def files_69(q, rho, t):
        cur_w["q69"] = q
        """v69 : attente au feu (formule du Highway Capacity Manual) et file qui déborde sur le carrefour amont."""
        sortie = np.zeros(n_nodes); np.add.at(sortie, eu, q)
        part = q / np.maximum(1.0, sortie[eu]); perte = np.zeros(n_nodes)
        for _ in range(3):
            c = capf69 * (1.0 - np.minimum(P69["file_perte_max"], perte[ev])); x = q / c
            stock = 0.5 * (q - c) * H69 * P69["file_m_par_voiture"] / voies69
            ref = np.where(feu69 & (x > 1.0), part * np.minimum(1.0, stock / len69) * (1.0 - 1.0 / np.maximum(x, 1e-9)), 0.0)
            perte = np.zeros(n_nodes); np.add.at(perte, eu, ref)
        c = capf69 * (1.0 - np.minimum(P69["file_perte_max"], perte[ev])); x = np.minimum(P69["file_x_max"], q / c)
        r1 = np.minimum(1.0, rho)
        fac = 1.0 + np.where(struct, STR_A * r1 ** STR_B, LOC_A * r1 ** LOC_B)
        tf = (tmove * fac + rouge73 / (1.0 - gc73 * np.minimum(1.0, x))
              + 900.0 * H69 * ((x - 1.0) + np.sqrt((x - 1.0) ** 2 + 4.0 * x / (c * H69))))
        return np.where(feu69, tf, t)

    def compute_times(q_sim):
        q = (q_sim + bg) if FOND_SOMME else np.maximum(q_sim, bg)   # v62 : somme une fois le fond figé ; v57 : le fond contient déjà le transit régional, pas de double compte
        rho = np.minimum(RHO_CAP, q / cap)
        t = files_69(q, rho, tmove * congestion_factor_np(rho, struct) + jdel_eff)
        rho_opp = np.minimum(RHO_CAP, np.where(has_rev_narrow, q[rev_safe] / cap[rev_safe], 0.0))
        t = t + np.where(has_rev_narrow, tmove * CROSS_K * rho_opp * (1.0 + CROSS_RHO * rho), 0.0)
        in_all = bus_in_nodes.copy()
        in_loc = np.zeros(n_nodes)
        out_loc = np.zeros(n_nodes)
        np.add.at(in_all, ev, q)
        q_loc_weighted = q[loc_mask] * lat_conf_w[loc_mask]
        np.add.at(in_loc, ev[loc_mask], q_loc_weighted)
        np.add.at(out_loc, eu[loc_mask], q_loc_weighted)
        q_lat = in_loc[ev] + out_loc[ev]
        shear = np.minimum(SHEAR_MAX_S, SHEAR_T0 * (q_lat / SHEAR_QREF) ** SHEAR_EXP * (SHEAR_BASE + SHEAR_RHO * rho))
        t = t + np.where(shear_mask, shear, 0.0)
        q_conf = np.maximum(0.0, in_all[ev] - q)
        conf = np.minimum(CONFLICT_MAX_S, CONFLICT_T0 * (q_conf / CONFLICT_QREF) ** SHEAR_EXP * (SHEAR_BASE + SHEAR_RHO * rho))
        conf = conf * np.where(is_one, ONEWAY_JUNCTION_FACTOR, 1.0)
        t = t + np.where(loc_mask, conf, 0.0)
        return t + PART_CHOIX * np.minimum(P69["file_retard_max_s"], a69 * q), rho   # v73 : part du retard relevé sur les bus qui compte dans le choix de la route

    cur_w = {"t": None, "rc": None}
    nodes_list = list(G_eval.nodes)

    def push_times(q_sim, ecrire=True):
        t, rho = compute_times(q_sim)
        rc = t * route_mult
        cur_w["t"], cur_w["rc"] = t, rc
        if ecrire:   # v65 : les attributs du graphe ne servent qu'à la fin (ou au moteur networkx)
            for d, tv, rv in zip(dref, t.tolist(), rc.tolist()):
                d["travel_time"] = tv
                d["route_cost"] = rv
        return rho

    iters = max(1, BPR_ITERS) if peak_hour else max(1, OFFPEAK_ITERS)
    if iters_override:
        iters = max(1, int(iters_override))
    pk_fac_eff = float(PEAK_DEMAND_FACTOR if peak_demand_factor_override is None else peak_demand_factor_override)
    demand_mult = pk_fac_eff if peak_hour else OFFPEAK_DEMAND_FACTOR
    scale_mult = demand_mult * float(demand_scale_h)
    cats = ["transit_pur", "echange_sortant", "echange_entrant", "interne"]

    cat_tot_units = compute_cat_total_units(
        flow_shares, local_fixed=True, transit_units=transit_units, local_units=local_units, local_split=local_split
    )
    if eff_prd == "hpm":
        # Pointe matin : départs actifs sortants (27 368) + arrivées emplois entrants (27 879) + transit vers Paris/SO
        prd_mults = {"transit_pur": 1.0, "echange_sortant": 1.28, "echange_entrant": 1.22, "interne": 0.85}
        pend_sign = 1.0
    elif eff_prd == "hps":
        # Pointe soir : retours résidentiels entrants + sorties d'emplois + transit de retour depuis Paris/4-Chemins
        prd_mults = {"transit_pur": 1.0, "echange_sortant": 0.88, "echange_entrant": 1.26, "interne": 1.05}
        pend_sign = -1.0
    else:
        prd_mults = {"transit_pur": 1.0, "echange_sortant": 1.0, "echange_entrant": 1.0, "interne": 1.0}
        pend_sign = 0.0

    cat_pair_base_w = {c_name: get_cat_pair_weights(pairs_by_cat, c_name) for c_name in cats}
    cat_unit_weight = {}
    for c_name in cats:
        w_sum_c = max(1e-9, float(sum(cat_pair_base_w[c_name])) if cat_pair_base_w[c_name] else 1.0)
        cat_unit_weight[c_name] = float(cat_tot_units.get(c_name, 0.0)) * float(prd_mults.get(c_name, 1.0)) / w_sum_c

    usage_edges = Counter()
    usage_transit_edges = Counter()
    usage_names = Counter()
    cat_edge_counts = {c_name: Counter() for c_name in cats}
    fix_edge_counts = {c_name: Counter() for c_name in cats}   # v58 : mêmes trajets qu'en S0, poids constants
    fix_msa_trips = {c_name: 0.0 for c_name in cats}
    cat_msa_trips = {c_name: 0.0 for c_name in cats}
    cat_n_ok = {c_name: 0 for c_name in cats}
    outside_transit_steps = 0.0
    veh_reseau_eq = 0.0
    veh_commune_eq = 0.0
    tr_total_eq = 0.0
    tr_cross_eq = 0.0
    tr_cross_msa_trips = 0.0
    tr_cross_edge_counts = Counter()
    in_set_eval = set(inside_nodes) if inside_nodes is not None else set(G.nodes)

    track_share, track_flow, track_cross = {}, {}, {}
    rho = push_times(np.zeros(M), ecrire=not FAST_PATHS)

    if FAST_PATHS:   # v65 : même calcul, par tableaux ; la boucle d'origine ci-dessous reste la référence (--chemins-nx)
        trajets = {}
        for c_name in cats:
            pairs = pairs_by_cat.get(c_name, [])
            aff_list = pair_l15_aff.get(c_name) or [0.0] * len(pairs)
            rep_aff_list = pair_rep_aff.get(c_name) or [0.0] * len(pairs)
            ms_rate = float(modal_shift_by_cat.get(c_name, 0.0))
            l15_cap_max = float(L15_MAX_CAPTURE.get(c_name, 0.0)) if ligne_15 else 0.0
            rep_cap = (float(REP_CORRIDOR_MAX_CAPTURE.get(c_name, 0.0)) * capture_factor(rep_dt_bus_rel_v)) if republique_ow else 0.0
            edp_list = pair_edp_pull.get(c_name) if pair_edp_pull else None
            evap_f_cat = evap_rate_v if (c_name == "transit_pur" and evap_rate_v > 0.0) else 0.0
            w_base_c = cat_pair_base_w[c_name]
            w_sum_c = max(1e-9, float(sum(w_base_c)) if w_base_c else 1.0)
            pend_list = pair_pend_cos.get(c_name) or [0.0] * len(pairs)
            if pend_sign != 0.0 and c_name == "transit_pur" and pairs:
                raw_dir_w = [max(0.35, 1.0 + pend_sign * PENDULAR_DIR_BOOST * float(pend_list[idx_p] if idx_p < len(pend_list) else 0.0)) for idx_p in range(len(pairs))]
                mean_dw = (float(sum(wd * wb for wd, wb in zip(raw_dir_w, w_base_c))) / w_sum_c) or 1.0
                dir_w_list = [round(w_d / mean_dw, 6) for w_d in raw_dir_w]
            else:
                dir_w_list = [1.0] * len(pairs)
            shiftable_f = (1.0 - FREIGHT_INCOMPRESSIBLE_SHARE) if c_name != "interne" else (1.0 - 0.5 * FREIGHT_INCOMPRESSIBLE_SHARE)
            g_flags = (getattr(pairs_by_cat, "guided", None) or []) if c_name == "transit_pur" else []
            by_orig = {}
            for idx_p, (o, dest) in enumerate(pairs):
                wb_p = float(w_base_c[idx_p]) if idx_p < len(w_base_c) else 1.0
                aff = float(aff_list[idx_p]) if idx_p < len(aff_list) else 0.0
                r_aff = float(rep_aff_list[idx_p]) if idx_p < len(rep_aff_list) else 0.0
                d_mult = dir_w_list[idx_p]
                edp_pull = float(edp_list[idx_p]) if (edp_list is not None and idx_p < len(edp_list)) else 0.0
                l15_cap = l15_cap_max * capture_factor(L15_GT_REL_GAIN * aff) if ligne_15 else 0.0
                rem_f = (
                    wb_p
                    * d_mult
                    * (1.0 - shiftable_f * ms_rate)
                    * (1.0 - shiftable_f * edp_pull)
                    * (1.0 - shiftable_f * l15_cap * aff)
                    * (1.0 - shiftable_f * rep_cap * r_aff)
                    * (1.0 - evap_f_cat)
                )
                g_f = int(g_flags[idx_p]) if idx_p < len(g_flags) else 0
                if o in nid and dest in nid:
                    by_orig.setdefault((o, g_f), []).append((o, dest, g_f, rem_f, idx_p, wb_p * d_mult))
            trajets[c_name] = [t for lot in by_orig.values() for t in lot]
        in_e_r = np.array([(u in in_set_eval) and (v in in_set_eval) for u, v, _ in edges], dtype=bool)
        R = _affectation_rapide(
            iters, cats, trajets, cat_unit_weight, _StructureChemins.pour(n_nodes, eu, ev, turn_bans_idx_eval), nid, edges, dref,
            cur_w, push_times, scale_mult, len_arr, in_e_r & ~(mwy_only & eff_excl_mwy), in_e_r, in_set_eval, eff_excl_mwy,
            inside_nodes, track_edges,
        )
        rho, q_sim, cat_n_ok, msa_r = R["rho"], R["q_sim"], R["n_ok"], R["msa"]
        usage_edges, usage_transit_edges, usage_names, tr_cross_edge_counts = R["tous"], R["transit"], R["noms"], R["croise"]
        cat_edge_counts = {c_name: R[("c", c_name)] for c_name in cats}
        fix_edge_counts = {c_name: R[("f", c_name)] for c_name in cats}
        cat_msa_trips = {c_name: msa_r[("n", c_name)] for c_name in cats}
        fix_msa_trips = {c_name: msa_r[("nf", c_name)] for c_name in cats}
        veh_reseau_eq, veh_commune_eq, tr_total_eq = msa_r["reseau"], msa_r["commune"], msa_r["tr_total"]
        tr_cross_eq, tr_cross_msa_trips, outside_transit_steps = msa_r["tr_cross"], msa_r["tr_cross_n"], msa_r["dehors"]
        track_share, track_flow, track_cross = R["part"], R["flux"], R["croix"]

    for it in range(0 if FAST_PATHS else iters):
        # Pas MSA triangulaire 2/(k+2) : somme exacte = 1, réduit le poids du tir à vide initial k=0 de 10 % à 1,8 %
        msa_w = 2.0 / float(it + 2)
        for _i in track_cross:
            track_cross[_i] *= (1.0 - msa_w)
        for _td in (track_share, track_flow):
            for _dd in _td.values():
                for _i in _dd:
                    _dd[_i] *= (1.0 - msa_w)
        cur_usage_edges = Counter()
        cur_usage_transit = Counter()
        cur_usage_names = Counter()
        cur_cat_edges = {c_name: Counter() for c_name in cats}
        cur_fix_edges = {c_name: Counter() for c_name in cats}
        cur_fix_trips = {c_name: 0.0 for c_name in cats}
        cur_outside_steps = 0
        cur_veh_reseau_eq = 0.0
        cur_veh_commune_eq = 0.0
        cur_tr_total_eq = 0.0
        cur_tr_cross_eq = 0.0
        cur_tr_cross_trips = 0.0
        cur_tr_cross_edges = Counter()

        for c_name in cats:
            pairs = pairs_by_cat.get(c_name, [])
            aff_list = pair_l15_aff.get(c_name) or [0.0] * len(pairs)
            rep_aff_list = pair_rep_aff.get(c_name) or [0.0] * len(pairs)
            graph_for_label = G_eval
            ms_rate = float(modal_shift_by_cat.get(c_name, 0.0))
            # v47 : ms_rate = pulls scalaires (bonus manuels) + push de dissuasion TC ; la bascule EDP
            # (vélo/trottinette) est un logit de coûts généralisés APPLIQUÉ PAR PAIRE (pair_edp_pull, SRC-20).
            # Les deux branches se combinent en forme produit et ne passent plus par un facteur de distance
            # commun (v41-v46 multipliaient push ET pull par bike_f : la dissuasion TC n'est pas une bascule vélo).
            l15_cap_max = float(L15_MAX_CAPTURE.get(c_name, 0.0)) if ligne_15 else 0.0
            rep_cap_max = float(REP_CORRIDOR_MAX_CAPTURE.get(c_name, 0.0)) if republique_ow else 0.0
            edp_list = pair_edp_pull.get(c_name) if pair_edp_pull else None
            evap_f_cat = evap_rate_v if (c_name == "transit_pur" and evap_rate_v > 0.0) else 0.0
            unit_w = cat_unit_weight[c_name]
            w_attr = "route_cost" if c_name == "transit_pur" else "travel_time"

            w_base_c = cat_pair_base_w[c_name]
            w_sum_c = max(1e-9, float(sum(w_base_c)) if w_base_c else 1.0)
            pend_list = pair_pend_cos.get(c_name) or [0.0] * len(pairs)
            if pend_sign != 0.0 and c_name == "transit_pur" and pairs:
                raw_dir_w = [max(0.35, 1.0 + pend_sign * PENDULAR_DIR_BOOST * float(pend_list[idx_p] if idx_p < len(pend_list) else 0.0)) for idx_p in range(len(pairs))]
                mean_dw = (float(sum(wd * wb for wd, wb in zip(raw_dir_w, w_base_c))) / w_sum_c) or 1.0
                dir_w_list = [round(w_d / mean_dw, 6) for w_d in raw_dir_w]
            else:
                dir_w_list = [1.0] * len(pairs)

            by_orig = {}
            g_flags = (getattr(pairs_by_cat, "guided", None) or []) if c_name == "transit_pur" else []
            for idx_p, (o, dest) in enumerate(pairs):
                wb_p = float(w_base_c[idx_p]) if idx_p < len(w_base_c) else 1.0
                aff = float(aff_list[idx_p]) if idx_p < len(aff_list) else 0.0
                r_aff = float(rep_aff_list[idx_p]) if idx_p < len(rep_aff_list) else 0.0
                d_mult = dir_w_list[idx_p]
                edp_pull = float(edp_list[idx_p]) if (edp_list is not None and idx_p < len(edp_list)) else 0.0
                # v46 : captations corridor pilotées par le gain de temps relatif (plafonds = asymptotes, SRC-19)
                l15_cap = l15_cap_max * capture_factor(L15_GT_REL_GAIN * aff) if ligne_15 else 0.0
                rep_cap = rep_cap_max * capture_factor(rep_dt_bus_rel_v) if republique_ow else 0.0
                shiftable_f = (1.0 - FREIGHT_INCOMPRESSIBLE_SHARE) if c_name != "interne" else (1.0 - 0.5 * FREIGHT_INCOMPRESSIBLE_SHARE)
                rem_f = (
                    wb_p
                    * d_mult
                    * (1.0 - shiftable_f * ms_rate)
                    * (1.0 - shiftable_f * edp_pull)
                    * (1.0 - shiftable_f * l15_cap * aff)
                    * (1.0 - shiftable_f * rep_cap * r_aff)
                    * (1.0 - evap_f_cat)
                )
                g_f = int(g_flags[idx_p]) if idx_p < len(g_flags) else 0
                by_orig.setdefault((o, g_f), []).append((dest, rem_f, idx_p, wb_p * d_mult))

            n_ok = 0
            rem_trips_sum = 0.0
            # v57 : les conducteurs guidés (GPS) suivent le temps de parcours pur, les autres le coût hiérarchisé
            w_vec_by_flag = {0: cur_w["rc"] if c_name == "transit_pur" else cur_w["t"], 1: cur_w["t"]}
            fast_by_flag = {}
            for g_f in w_vec_by_flag:
                orgs_f = [o_k for (o_k, f_k) in by_orig if f_k == g_f]
                fast_by_flag[g_f] = (
                    _FastPaths(orgs_f, nid, nodes_list, edges, dref, eu, ev, n_nodes,
                               w_vec_by_flag[g_f], turn_bans_idx=turn_bans_idx_eval)
                    if (FAST_PATHS and orgs_f) else None
                )
            fast = True if FAST_PATHS else None
            fast = True if FAST_PATHS else None
            nx_safe_bans, nx_rest_nodes = (
                compute_safe_turn_bans_idx(n_nodes, eu, ev, turn_bans_idx_eval)
                if (fast is None and USE_TURN_RESTRICTIONS and turn_bans_idx_eval) else (set(), set())
            )
            for (o, g_f), dest_items in by_orig.items():
                if o not in graph_for_label:
                    continue
                fast = fast_by_flag[g_f]
                w_vec_cur = w_vec_by_flag[g_f]
                w_attr = "route_cost" if (c_name == "transit_pur" and g_f != 1) else "travel_time"
                if fast is not None:
                    paths = fast.paths_from(o)
                elif nx_rest_nodes:
                    paths = _heapq_turn_aware_paths(o, nid, nodes_list, edges, eu, ev, n_nodes, w_vec_cur, nx_safe_bans, nx_rest_nodes)
                else:
                    _, paths = nx.single_source_dijkstra(graph_for_label, o, weight=w_attr)
                for dest, rem_f, idx_t, fix_f in dest_items:
                    path = paths.get(dest)
                    if not path:
                        continue
                    n_ok += 1
                    rem_trips_sum += rem_f
                    cur_fix_trips[c_name] += fix_f
                    w_trip = unit_w * rem_f
                    cur_veh_reseau_eq += w_trip
                    if c_name == "transit_pur":
                        cur_tr_total_eq += w_trip
                    touches_commune = False
                    commune_urb_m = 0.0
                    commune_any_m = 0.0
                    path_urb_edges = []
                    trk_p = {} if track_edges else None
                    names = set()
                    e_idx_seq = getattr(path, "edge_indices", None)
                    if fast is not None:
                        edge_iter_cur = fast.route(path)
                    elif e_idx_seq is not None:
                        edge_iter_cur = ((edges[i][0], edges[i][1], edges[i][2], dref[i]) for i in e_idx_seq)
                    else:
                        edge_iter_cur = route_edges(graph_for_label, path, weight_attr=w_attr)
                    for u, v, k, data in edge_iter_cur:
                        u_in = u in in_set_eval
                        v_in = v in in_set_eval
                        is_mwy = ("motorway" in hw_types(data))
                        ln_step = float(data.get("length", 50.0))
                        if u_in and v_in:
                            commune_any_m += ln_step
                            if not (eff_excl_mwy and is_mwy):
                                commune_urb_m += ln_step
                                if c_name == "transit_pur":
                                    path_urb_edges.append((u, v, k))
                        cur_usage_edges[(u, v, k)] += w_trip
                        if track_edges and (u, v, k) in track_edges:
                            for i_t, a_t in track_edges[(u, v, k)]:
                                trk_p[i_t] = trk_p.get(i_t, 0.0) + a_t
                        cur_cat_edges[c_name][(u, v, k)] += rem_f
                        cur_fix_edges[c_name][(u, v, k)] += fix_f
                        if c_name == "transit_pur":
                            cur_usage_transit[(u, v, k)] += w_trip
                            if inside_nodes is not None and (not u_in or not v_in):
                                cur_outside_steps += 1
                        nm = street_name(data)
                        if nm:
                            names.add(nm)
                    if trk_p:
                        for i_t, a_t in trk_p.items():
                            sh_d = track_share.setdefault((c_name, idx_t), {})
                            fl_d = track_flow.setdefault((c_name, idx_t), {})
                            sh_d[i_t] = sh_d.get(i_t, 0.0) + msa_w * a_t
                            fl_d[i_t] = fl_d.get(i_t, 0.0) + msa_w * a_t * w_trip
                    if eff_excl_mwy:
                        touches_commune = (commune_urb_m >= MIN_COMMUNE_TOUCH_M)
                        crosses_inside = (commune_urb_m >= MIN_COMMUNE_TOUCH_M)
                    else:
                        touches_commune = ((o in in_set_eval) or (dest in in_set_eval) or (commune_any_m > 0.0))
                        crosses_inside = (commune_any_m > 0.0)
                    if touches_commune:
                        cur_veh_commune_eq += w_trip
                    if c_name == "transit_pur" and crosses_inside:
                        if track_edges:
                            track_cross[idx_t] = track_cross.get(idx_t, 0.0) + msa_w
                        cur_tr_cross_eq += w_trip
                        cur_tr_cross_trips += rem_f
                        for e_urb in path_urb_edges:
                            cur_tr_cross_edges[e_urb] += rem_f
                    for nm in names:
                        cur_usage_names[nm] += w_trip

            cat_n_ok[c_name] = n_ok
            cat_msa_trips[c_name] = (1.0 - msa_w) * cat_msa_trips[c_name] + msa_w * float(rem_trips_sum)

        for e in set(usage_edges) | set(cur_usage_edges):
            usage_edges[e] = (1.0 - msa_w) * usage_edges.get(e, 0.0) + msa_w * cur_usage_edges.get(e, 0.0)
        for e in set(usage_transit_edges) | set(cur_usage_transit):
            usage_transit_edges[e] = (1.0 - msa_w) * usage_transit_edges.get(e, 0.0) + msa_w * cur_usage_transit.get(e, 0.0)
        for nm in set(usage_names) | set(cur_usage_names):
            usage_names[nm] = (1.0 - msa_w) * usage_names.get(nm, 0.0) + msa_w * cur_usage_names.get(nm, 0.0)
        for c_name in cats:
            ce = cat_edge_counts[c_name]
            cce = cur_cat_edges[c_name]
            for e in set(ce) | set(cce):
                ce[e] = (1.0 - msa_w) * ce.get(e, 0.0) + msa_w * cce.get(e, 0.0)
            fix_msa_trips[c_name] = (1.0 - msa_w) * fix_msa_trips[c_name] + msa_w * cur_fix_trips[c_name]
            fe = fix_edge_counts[c_name]
            cfe = cur_fix_edges[c_name]
            for e in set(fe) | set(cfe):
                fe[e] = (1.0 - msa_w) * fe.get(e, 0.0) + msa_w * cfe.get(e, 0.0)
        outside_transit_steps = (1.0 - msa_w) * outside_transit_steps + msa_w * float(cur_outside_steps)
        veh_reseau_eq = (1.0 - msa_w) * veh_reseau_eq + msa_w * float(cur_veh_reseau_eq)
        veh_commune_eq = (1.0 - msa_w) * veh_commune_eq + msa_w * float(cur_veh_commune_eq)
        tr_total_eq = (1.0 - msa_w) * tr_total_eq + msa_w * float(cur_tr_total_eq)
        tr_cross_eq = (1.0 - msa_w) * tr_cross_eq + msa_w * float(cur_tr_cross_eq)
        tr_cross_msa_trips = (1.0 - msa_w) * tr_cross_msa_trips + msa_w * float(cur_tr_cross_trips)
        for e_tc in set(tr_cross_edge_counts) | set(cur_tr_cross_edges):
            tr_cross_edge_counts[e_tc] = (1.0 - msa_w) * tr_cross_edge_counts.get(e_tc, 0.0) + msa_w * cur_tr_cross_edges.get(e_tc, 0.0)

        q_sim = np.fromiter((usage_edges.get(e, 0.0) for e in edges), dtype=float, count=M) * scale_mult
        rho = push_times(q_sim)

    # le retard relevé sur les bus compte en entier dans les durées, et pour PART_CHOIX dans le choix de la route
    cur_w["t"] = cur_w["t"] + (1.0 - PART_CHOIX) * np.minimum(P69["file_retard_max_s"], a69 * cur_w["q69"])
    for d, tv in zip(dref, cur_w["t"].tolist()):
        d["travel_time"] = tv

    cong_ratios = {edges[i]: round(float(rho[i]), 3) for i in range(M)}
    q62 = {edges[i]: float(q_sim[i]) for i in range(M) if q_sim[i] > 0}

    out = {}
    for c_name in cats:
        n_ok = cat_n_ok[c_name]
        denom = cat_msa_trips[c_name]
        out[c_name + "_n_ok"] = int(n_ok)
        if denom > 0:
            tot_t = 0.0
            for (u, v, k), cnt_e in cat_edge_counts[c_name].items():
                if G_eval.has_edge(u, v, k):
                    tot_t += cnt_e * float(G_eval[u][v][k]["travel_time"])
                elif G.has_edge(u, v, k):
                    tot_t += cnt_e * float(G[u][v][k]["travel_time"])
            # v58 : `out[c]` = temps moyen des MÊMES trajets qu'en S0 (poids constants). L'ancienne moyenne, pondérée
            # par les seules voitures restantes, baissait mécaniquement quand les trajets longs passaient au vélo.
            out[c_name + "_restants"] = float(tot_t / denom)
            tot_fix = 0.0
            for (u, v, k), cnt_e in fix_edge_counts[c_name].items():
                if G_eval.has_edge(u, v, k):
                    tot_fix += cnt_e * float(G_eval[u][v][k]["travel_time"])
                elif G.has_edge(u, v, k):
                    tot_fix += cnt_e * float(G[u][v][k]["travel_time"])
            out[c_name] = float(tot_fix / max(1e-12, fix_msa_trips[c_name]))
            out[c_name + "_part_restante"] = float(denom / max(1e-12, fix_msa_trips[c_name]))
        else:
            out[c_name] = np.nan
            out[c_name + "_restants"] = np.nan
            out[c_name + "_part_restante"] = np.nan

    out["transit"] = out["transit_pur"]
    if track_edges:
        out["track_share"], out["track_flow"] = track_share, track_flow
        out["track_cross"] = track_cross
    out["transit_n_ok"] = out["transit_pur_n_ok"]
    loc_u_sum = (
        float(cat_tot_units.get("echange_sortant", 0.0))
        + float(cat_tot_units.get("echange_entrant", 0.0))
        + float(cat_tot_units.get("interne", 0.0))
    )
    if loc_u_sum > 1e-9:
        out["local"] = float(sum(
            (float(cat_tot_units[c_l]) / loc_u_sum) * float(out[c_l])
            for c_l in ("echange_sortant", "echange_entrant", "interne")
            if float(cat_tot_units.get(c_l, 0.0)) > 0.0 and np.isfinite(out[c_l])
        ))
    else:
        out["local"] = float(out["interne"]) if np.isfinite(out.get("interne", np.nan)) else 0.0
    out["local_n_ok"] = (
        out["echange_sortant_n_ok"] + out["echange_entrant_n_ok"] + out["interne_n_ok"]
    )
    tot_units_eff = max(1e-9, sum(cat_tot_units.values()))
    out["all_weighted"] = float(sum(
        (float(cat_tot_units.get(c_name, 0.0)) / tot_units_eff) * float(out[c_name])
        for c_name in cats
        if float(cat_tot_units.get(c_name, 0.0)) > 0.0 and np.isfinite(out[c_name])
    ))

    tot_tr_steps = sum(usage_transit_edges.values())
    if tot_tr_steps > 0 and cong_ratios:
        mean_rho_transit = sum(
            cong_ratios.get(e, 0.0) * cnt for e, cnt in usage_transit_edges.items()
        ) / tot_tr_steps
    else:
        mean_rho_transit = 0.0

    in_maille_tr = sum(
        float(cnt) for (u, v, k), cnt in usage_transit_edges.items()
        if (u in G and v in G and G_eval.has_edge(u, v, k) and not is_structurant(G_eval[u][v][k]))
    )
    landy_flow = sum(
        float(cnt) for nm, cnt in usage_names.items()
        if "landy" in nm.lower() and "tunnel" not in nm.lower() and "autoroute" not in nm.lower()
    )
    rep_axis_len = sum(
        float(G_route[u][v][k].get("length", 50.0)) if (G_route is not None and G_route.has_edge(u, v, k))
        else (float(G_eval[u][v][k].get("length", 50.0)) if G_eval.has_edge(u, v, k) else 50.0)
        for (u, v, k) in rep_keep_set
    )
    if rep_axis_len > 1.0:
        rep_v_len = 0.0
        for (u, v, k) in (rep_keep_set | rep_forbid_set):
            fl_e = float(usage_edges.get((u, v, k), 0.0))
            if fl_e > 0:
                ln_e = (
                    float(G_route[u][v][k].get("length", 50.0))
                    if (G_route is not None and G_route.has_edge(u, v, k))
                    else (float(G_eval[u][v][k].get("length", 50.0)) if G_eval.has_edge(u, v, k) else 50.0)
                )
                rep_v_len += fl_e * ln_e
        republique_flow = rep_v_len / rep_axis_len
    else:
        republique_flow = sum(
            float(cnt) for nm, cnt in usage_names.items() if is_aubervilliers_republique_name(nm)
        )

    # Temps de parcours commercial des BUS dans le sens Quatre-Chemins -> Mairie (voie réservée RD 20 vs chaussée mixte S0)
    bus_4c_mairie_s = 0.0
    if rep_forbid_set:
        G_src_bus = G_route if G_route is not None else G_eval
        t_bus_run = 0.0
        for (u_b, v_b, k_b) in rep_forbid_set:
            if not republique_ow and G_eval.has_edge(u_b, v_b, k_b):
                # En trafic mixte S0 : vitesse inter-arrêts du bus plafonnée à REP_BUS_MIXED_MAX_KMH (25,5 km/h)
                # + dégradation par la congestion automobile réelle du tronçon + 100 % de l'attente aux feux
                d_cur = G_eval[u_b][v_b][k_b]
                ln_b = float(d_cur.get("length", 50.0))
                jd_b = float(d_cur.get("junction_delay", 0.0))
                spd_c = max(5.0, float(d_cur.get("speed_kph") or 30.0))
                t_car_move = max(0.0, float(d_cur["travel_time"]) - jd_b)
                t_car_free = ln_b / (spd_c / 3.6)
                cong_ratio_c = max(1.0, t_car_move / max(0.1, t_car_free))
                t_bus_base = ln_b / (min(spd_c, REP_BUS_MIXED_MAX_KMH) / 3.6)
                t_bus_run += t_bus_base * (1.0 + 0.85 * (cong_ratio_c - 1.0)) + jd_b
            elif G_src_bus.has_edge(u_b, v_b, k_b):
                # Projet RD 20 : couloir bus dédié à contre-sens (30 km/h inter-arrêts sans voitures) + priorité feux bus
                d_b = G_src_bus[u_b][v_b][k_b]
                ln_b = float(d_b.get("length", 50.0))
                jd_b = float(d_b.get("junction_delay", 0.0))
                q_b = REP_BUS_UVP_PEAK if peak_hour else REP_BUS_UVP_OFFPEAK
                rho_b = min(0.5, q_b / 600.0)
                t_bus_run += (ln_b / (REP_BUS_FREE_KMH / 3.6)) * (1.0 + 0.15 * rho_b) + REP_BUS_SIGNAL_FACTOR * jd_b
        bus_4c_mairie_s = t_bus_run + REP_BUS_STOP_DWELL_S

    # Parts de trajets (0..1) utilisant chaque arête, par catégorie : comparables entre transit et habitants
    pair_share = {}
    for c_name in cats:
        den_c = max(1e-9, float(cat_msa_trips[c_name]))
        pair_share[c_name] = Counter({e: float(v) / den_c for e, v in cat_edge_counts[c_name].items()})
    out["pair_share"] = pair_share

    # Temps de transit passé DANS la commune (calculé sur les seuls véhicules qui traversent effectivement Aubervilliers,
    # non dilué par les 0 s de ceux qui contournent désormais par l'A1 / Périphérique) + part de transit traversant
    tr_den_all = float(cat_msa_trips["transit_pur"])
    tr_den_cross = float(tr_cross_msa_trips)
    t_in = 0.0
    if tr_den_cross > 1e-6:
        src_tr_edges = tr_cross_edge_counts if eff_excl_mwy else cat_edge_counts["transit_pur"]
        for (u, v, k), cnt_e in src_tr_edges.items():
            if inside_nodes is not None and (u not in in_set_eval or v not in in_set_eval):
                continue
            if G_eval.has_edge(u, v, k):
                if eff_excl_mwy and ("motorway" in hw_types(G_eval[u][v][k])):
                    continue
                t_in += cnt_e * float(G_eval[u][v][k]["travel_time"])
        out["transit_commune"] = float(t_in / tr_den_cross)
    elif tr_den_all > 0:
        out["transit_commune"] = 0.0
    else:
        out["transit_commune"] = np.nan
    tr_cross_share = (tr_den_cross / tr_den_all) if tr_den_all > 1e-6 else 0.0
    out["transit_cross_share"] = round(float(tr_cross_share), 4)
    out["transit_bypass_pct"] = round(100.0 * max(0.0, 1.0 - tr_cross_share), 1)
    out["veh_transit_reseau_h"] = round(float(tr_total_eq * scale_mult), 1)
    out["veh_transit_traversant_h"] = round(float(tr_cross_eq * scale_mult), 1)
    vkm = 0.0
    for (u, v, k), cnt_e in usage_transit_edges.items():
        if not G_eval.has_edge(u, v, k):
            continue
        if inside_nodes is not None and (u not in in_set_eval or v not in in_set_eval):
            continue
        d_e = G_eval[u][v][k]
        if not is_structurant(d_e):
            vkm += float(cnt_e) * scale_mult * float(d_e.get("length", 50.0)) / 1000.0
    out["transit_quartiers_vkm"] = float(vkm)

    out["usage_edges"] = usage_edges
    out["usage_transit_edges"] = usage_transit_edges
    out["usage_names"] = usage_names
    out["cong_ratios"] = cong_ratios
    out["q62"] = q62
    out["mean_rho_transit"] = round(float(mean_rho_transit), 3)
    out["in_maille_transit"] = round(float(in_maille_tr), 2)
    out["tot_transit_steps"] = round(float(tot_tr_steps), 2)
    out["landy_flow"] = round(float(landy_flow), 2)
    out["republique_flow"] = round(float(republique_flow), 2)
    out["bus_rep_4c_mairie_s"] = round(float(bus_4c_mairie_s), 1)
    out["veh_reseau_eq"] = round(float(veh_reseau_eq), 3)
    out["veh_commune_eq"] = round(float(veh_commune_eq), 3)
    urb_vkm_final_h = 0.0
    urb_vht_final_h = 0.0
    for i_e, (u_e, v_e, k_e) in enumerate(edges):
        if (u_e in in_set_eval) and (v_e in in_set_eval) and not (eff_excl_mwy and bool(mwy_only[i_e])):
            q_e_h = float(usage_edges.get((u_e, v_e, k_e), 0.0)) * scale_mult
            if q_e_h > 0.0:
                urb_vkm_final_h += q_e_h * (float(len_arr[i_e]) / 1000.0)
                urb_vht_final_h += q_e_h * (float(cur_w["t"][i_e]) / 3600.0)

    eff_tr_pct = round(100.0 * float(cat_tot_units["transit_pur"]) / tot_units_eff, 1)
    out["veh_reseau_h"] = round(float(veh_reseau_eq * scale_mult), 1)
    out["veh_commune_h"] = round(float(veh_commune_eq * scale_mult), 1)
    out["veh_locaux_h"] = round(float(max(0.0, veh_reseau_eq - tr_total_eq) * scale_mult), 1)
    out["veh_km_urbain_h"] = round(float(urb_vkm_final_h), 1)
    out["stock_veh_urbain_est"] = round(float(urb_vht_final_h), 1)
    out["vitesse_moy_urbaine_kmh"] = round(float(urb_vkm_final_h / urb_vht_final_h), 1) if urb_vht_final_h > 1e-4 else 0.0
    out["outside_transit_steps"] = int(round(outside_transit_steps))
    out["modal_shift_by_cat"] = dict(modal_shift_by_cat)
    out["evap_rate"] = round(float(evap_rate_v), 4)  # v46 : retrait évaporatif de Cairns appliqué à cette évaluation
    out["effective_shares"] = {
        c_name: round(float(cat_tot_units.get(c_name, 0.0)) / tot_units_eff, 6) for c_name in cats
    }
    out["transit_units_eff"] = round(float(cat_tot_units.get("transit_pur", 0.0)), 4)
    out["effective_transit_share_pct"] = eff_tr_pct
    out["period_mode"] = eff_prd
    out["local_fixed"] = True
    return out


def transit_usage(G, pairs_by_cat, peak_hour=False, G_route=None, inside_nodes=None, flow_shares=None,
                  hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=DEMAND_SCALE_H_DEFAULT):
    only_transit = {"transit_pur": pairs_by_cat.get("transit_pur", [])}
    ev = evaluate(
        G, only_transit, peak_hour=peak_hour, G_route=G_route,
        inside_nodes=inside_nodes, flow_shares={"transit_pur": 1.0},
        hierarchy_weight=hierarchy_weight, demand_scale_h=demand_scale_h,
    )
    return ev["usage_transit_edges"]


# -------------------------------------------------------------------- scénarios
def _local_by_pair(local_use):
    """Part (équivalent-transit) de la desserte riveraine par tronçon, deux sens cumulés."""
    out = Counter()
    for (u, v, _k), c in (local_use or {}).items():
        out[frozenset((u, v))] += float(c)
    return out


def _is_through_candidate(d):
    t = hw_types(d)
    nm = street_name(d)
    if is_ferragus_name(nm):
        return False
    return bool(t & THROUGH_CANDIDATE_TYPES) and not is_structurant(d) and not is_bus_corridor(d) and bool(nm)


PLAN_SENS_UNIQUES_JSON = os.path.join(HERE, "plan_sens_uniques_73.json")   # v70 : voir regle_choix_du_plan.md


def scenario1(G0):
    """S1 v70 : pose le plan de sens uniques lu dans un fichier. Rend (réseau, sens fermés, rues).
    Chaque tronçon ferme le sens u -> v. Avec « inverse », la rue était déjà à sens unique : elle passe dans l'autre sens (v -> u)."""
    with open(PLAN_SENS_UNIQUES_JSON, encoding="utf-8") as f:
        plan = json.load(f)
    G, changed, rues = G0.copy(), [], []
    for it in plan["troncons"]:
        u, v, nom = int(it["u"]), int(it["v"]), it["rue"]
        if not G0.has_edge(u, v) or G0.has_edge(v, u) == bool(it["inverse"]):
            raise RuntimeError(f"Plan incompatible avec le réseau : {u}_{v} ({nom})")
        ks = list(G0[u][v].keys())
        d = dict(G0[u][v][ks[0]])
        for k in ks:
            G.remove_edge(u, v, k)
            changed.append((u, v, k, nom))
        if it["inverse"]:
            d["_v61_double_sens"] = True
            if d.get("geometry") is not None:
                d["geometry"] = d["geometry"].reverse()
            G.add_edge(v, u, 0, **d)
        if nom not in rues:
            rues.append(nom)
    if not nx.is_strongly_connected(G):
        raise RuntimeError("Plan de sens uniques refusé : un carrefour ne serait plus accessible en voiture")
    return G, changed, rues


# ============================================================ v61 : PLANS PAR QUARTIER ET LIGNES DE BUS
PLAN_QUARTIERS_JSON = os.path.join(HERE, "plan_quartiers_73.json")   # v73 : 7 quartiers sur 23, voir regle_choix_du_plan.md
BUS_LIGNES_JSON = os.path.join(HERE, "bus_lignes_61.json")


def annoter_bus_61(G):
    """v61 : pose les lignes de bus sur les tronçons. Échoue si la liste est vide ou ne correspond pas au réseau."""
    with open(BUS_LIGNES_JSON, encoding="utf-8") as f:
        data = json.load(f)["troncons"]
    n = 0
    for u, v, _k, d in G.edges(keys=True, data=True):
        b = data.get(f"{min(u, v)}_{max(u, v)}")
        if b:
            d["_ratp_bus_lines"] = list(b["lignes"])
            n += 1
    if n < 200:
        raise RuntimeError(f"Lignes de bus absentes ou incompatibles avec le réseau ({n} arêtes) : vérifier {BUS_LIGNES_JSON}")
    print(f"  Lignes de bus : {n} arêtes, {len({l for b in data.values() for l in b['lignes']})} lignes")
    return n


def _appliquer_plan_hors_g0(G_eval, G_sc):
    """v61 : coupures et mises à double sens que G_sc ne peut pas porter seul (tronçons à cheval sur la limite communale)."""
    for u, v, k in G_sc.graph.get("v61_coupes", ()):
        if G_eval.has_edge(u, v, k):
            G_eval.remove_edge(u, v, k)
    for u, v, k, d in G_sc.graph.get("v61_ajouts", ()):
        if not G_eval.has_edge(u, v):
            G_eval.add_edge(u, v, k, **dict(d))
    for u, v, k, d in G_sc.edges(keys=True, data=True):
        if d.get("_v61_double_sens") and not G_eval.has_edge(u, v):
            G_eval.add_edge(u, v, k, **dict(d))


def scenario2_quartiers(G0, G_full):
    """S2 v61 : applique le plan par quartier. Rend (réseau, filtres)."""
    with open(PLAN_QUARTIERS_JSON, encoding="utf-8") as f:
        plan = json.load(f)
    G = G0.copy()
    coupes, ajouts, filters = [], [], []
    for it in plan["filtres"]:
        u, v = int(it["u"]), int(it["v"])
        if not (G_full.has_edge(u, v) or G_full.has_edge(v, u)):
            raise RuntimeError(f"Plan incompatible avec le réseau : filtre {u}_{v} ({it['rue']})")
        for a, b in ((u, v), (v, u)):
            if G_full.has_edge(a, b):
                for k in list(G_full[a][b].keys()):
                    coupes.append((a, b, k))
                    if G.has_edge(a, b, k):
                        G.remove_edge(a, b, k)
        filters.append((u, v))
    for it in plan["double_sens"]:
        a, b = int(it["u"]), int(it["v"])          # sens ajouté : a -> b
        if G_full.has_edge(a, b) or not G_full.has_edge(b, a):
            raise RuntimeError(f"Plan incompatible avec le réseau : double sens {a}_{b} ({it['rue']})")
        k0 = next(iter(G_full[b][a]))
        d = dict(G0[b][a][k0] if G0.has_edge(b, a, k0) else G_full[b][a][k0])
        d["oneway"] = False
        d["_v61_double_sens"] = True
        d.pop("lanes", None) if "residential" not in hw_types(d) else None
        if d.get("geometry") is not None:
            d["geometry"] = d["geometry"].reverse()
        if G0.has_edge(b, a):
            G.add_edge(a, b, 0, **d)
        else:
            ajouts.append((a, b, 0, d))
    G.graph["v61_coupes"] = coupes
    G.graph["v61_ajouts"] = ajouts
    G.graph["v61_plan"] = plan
    return G, filters


def reseau_ouvert_61(G_full, G_sc):
    """Réseau complet ouvert dans un scénario (même construction que `evaluate`)."""
    G = G_full.copy()
    for u, v, k in list(G.edges(keys=True)):
        if (u in G_sc and v in G_sc and not G_sc.has_edge(u, v, k)) or G_full[u][v][k].get("_ferragus_virtual_we"):
            G.remove_edge(u, v, k)
    _appliquer_plan_hors_g0(G, G_sc)
    return G


def _rank_filter_candidates(G, use, edge_block, local_use, inside_nodes=None, maille_counts=None):
    """Classe les raccourcis de mailles candidats à un filtre modal (flux 2 sens homogènes + équilibrage entre mailles)."""
    in_set = set(inside_nodes) if inside_nodes is not None else set(G.nodes)
    maille_counts = maille_counts or Counter()
    loc_pair = _local_by_pair(local_use)
    loc_cap = LOCAL_MAX_SHARE * float(TRANSIT_EQUIV_UNITS)

    # Agrège le transit sur les deux sens du tronçon pour le comparer à loc_pair dans la même unité bidirectionnelle
    tr_pair = Counter()
    pair_sample_edge = {}
    for (u, v, k), c in use.items():
        if u not in in_set or v not in in_set or not G.has_edge(u, v, k) or c <= 0.04:
            continue
        d = G[u][v][k]
        if d.get("_ferragus_virtual_we") or is_ferragus_name(street_name(d)):
            continue
        t = hw_types(d)
        if (t & THROUGH_CANDIDATE_TYPES) and not is_structurant(d) and not is_bus_corridor(d):
            p = frozenset((u, v))
            tr_pair[p] += float(c)
            if p not in pair_sample_edge:
                pair_sample_edge[p] = d

    cand_net = Counter()
    cand_raw = Counter()
    for pair, tr_c in tr_pair.items():
        if tr_c <= 0.08:
            continue
        d = pair_sample_edge[pair]
        t = hw_types(d)
        loc_c = float(loc_pair.get(pair, 0.0))
        if loc_c > loc_cap and not (loc_c <= 1.65 * loc_cap and tr_c >= 1.35 * loc_c):
            continue    # rue majeure d'habitants où le transit ne domine pas : on la protège
        if "tertiary" in t and tr_c < 0.95 * loc_c:
            continue    # protège les collecteurs tertiaires à dominante riveraine
        bid = edge_block.get(pair, -1)
        div_factor = 1.0 / (1.0 + 0.65 * float(maille_counts.get(bid, 0))) if bid > 0 else 1.0
        bonus = (1.40 if bid > 0 else 1.0) * (1.35 if (t & {"residential", "unclassified"}) else 1.0) * div_factor
        cand_raw[pair] = tr_c * bonus
        net_transit = tr_c * (tr_c / (tr_c + LOCAL_PROTECT * loc_c + 1e-6)) ** 2
        if net_transit > 0:
            cand_net[pair] = net_transit * bonus

    ordered_pairs = [p for p, _ in cand_net.most_common()]
    for p, _ in cand_raw.most_common():
        if p not in cand_net:
            ordered_pairs.append(p)
    if not ordered_pairs:
        for u, v, d in G.edges(data=True):
            if is_residential(d) and not is_bus_corridor(d) and loc_pair.get(frozenset((u, v)), 0.0) <= loc_cap:
                p = frozenset((u, v))
                if p not in ordered_pairs:
                    ordered_pairs.append(p)
    return ordered_pairs


def scenario2(G0, use, edge_block, local_use=None, reevaluate=None, n_waves=None, inside_nodes=None):
    """
    S2 - Filtres modaux posés ITÉRATIVEMENT à cœur de maille (perméabilité filtrée vélos/piétons/secours) :
    - N_FILTERS filtres répartis en S2_WAVES vagues avec recalcul du transit entre deux vagues et diversification entre mailles.
    - Espacement minimal de 140 m, borné strictement à l'intérieur d'Aubervilliers, forte connexité vérifiée.
    """
    n_waves = max(1, int(n_waves if n_waves is not None else S2_WAVES))
    G = G0.copy()
    filters = []
    chosen_nodes = []
    maille_counts = Counter()
    for wave in range(n_waves):
        if len(filters) >= N_FILTERS:
            break
        quota = int(np.ceil((N_FILTERS - len(filters)) / float(n_waves - wave)))
        placed = 0
        for pair in _rank_filter_candidates(G, use, edge_block, local_use, inside_nodes=inside_nodes, maille_counts=maille_counts):
            if placed >= quota or len(filters) >= N_FILTERS:
                break
            if len(pair) != 2:
                continue
            u, v = tuple(pair)
            if u not in G or v not in G:
                continue
            yu, xu = 0.5 * (G.nodes[u]["y"] + G.nodes[v]["y"]), 0.5 * (G.nodes[u]["x"] + G.nodes[v]["x"])
            if any(haversine(yu, xu, y, x) < 140 for y, x in chosen_nodes):
                continue
            removed = []
            for a, b in ((u, v), (v, u)):
                if G.has_edge(a, b):
                    for k in list(G[a][b].keys()):
                        removed.append((a, b, k, dict(G[a][b][k])))
                        G.remove_edge(a, b, k)
            if not removed:
                continue
            if nx.is_strongly_connected(G):
                filters.append((u, v))
                chosen_nodes.append((yu, xu))
                bid_f = edge_block.get(pair, -1)
                if bid_f > 0:
                    maille_counts[bid_f] += 1
                placed += 1
            else:
                for a, b, k, d in removed:
                    G.add_edge(a, b, k, **d)
        if wave < n_waves - 1 and reevaluate is not None and len(filters) < N_FILTERS:
            use, local_use = reevaluate(G)
    return G, filters


def scenario3(G2, use=None, local_use=None, pois=None, inside_nodes=None):
    """
    S3 - Filtres modaux + apaisement ciblé à 20 km/h (zones écoles/parcs et transit résiduel post-S2) :
    - Utilise le transit résiduel APRÈS pose des filtres S2 (et non plus S0) et supprime `loc_c < 0.5`
      afin de ne pas ralentir inutilement 90 % des petites rues de desserte purement riveraine.
    """
    G = G2.copy()
    in_set = set(inside_nodes) if inside_nodes is not None else set(G2.nodes)
    use = use or Counter()
    pois = pois or []
    loc_pair = _local_by_pair(local_use)
    loc_cap = 1.5 * LOCAL_MAX_SHARE * float(TRANSIT_EQUIV_UNITS)
    n = 0
    calm_s3_types = {"residential", "living_street", "unclassified"}
    for u, v, k, d in G.edges(keys=True, data=True):
        if u not in in_set or v not in in_set or d.get("_ferragus_virtual_we"):
            continue
        t = hw_types(d)
        if t & STRUCTURANT or is_bus_corridor(d):
            continue
        if t & calm_s3_types:
            tr_c = float(use.get((u, v, k), 0.0))
            lat_m = 0.5 * (G.nodes[u]["y"] + G.nodes[v]["y"])
            lon_m = 0.5 * (G.nodes[u]["x"] + G.nodes[v]["x"])
            near_poi = any(haversine(lat_m, lon_m, p["lat"], p["lon"]) <= 100.0 for p in pois)
            protected = loc_pair.get(frozenset((u, v)), 0.0) > loc_cap     # grande rue de desserte des habitants
            if "living_street" in t or (not protected and (tr_c > 0.20 or near_poi)):
                d["speed_kph"] = min(float(d.get("speed_kph", 30)), APAISE_KMH)
                set_travel_time(d)
                n += 1
    return G, n


# ============================================================ v57 : COMPTAGES OFFICIELS, FLUX RÉGIONAUX, FIABILITÉ
FLUX_REGIONAUX_CSV = os.path.join(HERE, "demande_communes_62.csv.gz")
COMMUNES_62_CSV = os.path.join(HERE, "communes_62.csv")
COMMUNES62, _DEM62, ECHANGE_COM62 = {}, {}, {}
FAM_MAIN62 = []
TIRAGE62_N = 24000             # v62 : trajets tirés dans la demande de commune à commune avant sélection
FOND_SOMME = False             # v62 : True une fois la charge de fond figée sur S0 (q = fond + trafic simulé)
COMPTAGES_DRIEAT_CSV = os.path.join(HERE, "comptages_drieat_57.csv")
MEDIANES_TYPE_CSV = os.path.join(HERE, "medianes_comptages_type_voie_57.csv")
TRAFICS_SYSTRA_CSV = os.path.join(HERE, "trafics_systra_57.csv")
RD20_STATION = (48.90939, 2.38642)   # v57 : à hauteur de la station-service (l'ancienne position tombait rue Paul Bert)
ETAT_AVANT_TRAVAUX = True      # v57 : rouvre les rues fermées par le chantier de la ligne 15, ouvertes lors des comptages
USE_FLUX_REGIONAUX = True      # v57 : transit et échanges construits sur les flux INSEE / Roissy (False = tirage synthétique v56)
GUIDED_SHARE = 0.40            # v57 : HYPOTHÈSE (aucune mesure publique) : part du transit guidée par GPS, au plus court en temps
DETOUR_MAX_RATIO = 1.15        # v57 : un flux est « captable » si passer par la commune coûte au plus 30 % de temps en plus (retenu car il
                               #       approche le mieux les volumes de l'étude Systra : 36 % d'écart médian contre 42 % avec 20 %)
FLUX_MAX_PAIRS = 2000          # v57 : nombre maximal de couples entrée/sortie de transit conservés (par volume décroissant)
DIFFUS_N = 12                  # v57 : points de départ/arrivée répartis dans chaque commune voisine
FLUX_STATS = {}
SELECT_DETOUR = 8.0            # v57 : préférence pour les couples les plus directs par la commune (un détour de 10 % divise le rang par 3)
FLUX_FAM_COUPLE = {}
FIAB = {
    "vert": {"col": "#15803d", "lib": "Comptage réel fiable"},
    "orange": {"col": "#ea580c", "lib": "Entre-deux, sources solides"},
    "rouge": {"col": "#dc2626", "lib": "Estimation"},
}
FIAB_RANG = {"vert": 0, "orange": 1, "rouge": 2}
AXE_DERIVE_MAX_M = 1500.0      # au-delà, un comptage du même axe n'est plus reporté sur une porte
AXE_DIRECT_MAX_M = 150.0       # en deçà, le comptage est considéré comme fait à la porte elle-même
_CARD_AZ = {"N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SO": 225, "O": 270, "NO": 315}
# Sens de circulation des arcs OpenData Paris, déduit des carrefours origine -> destination cités dans leur libellé
_ARC_PARIS_SENS = {
    "1718": "O", "1722": "O", "1724": "O", "1725": "E", "1727": "S", "1738": "S", "1741": "O", "1742": "E", "1743": "O",
    "1744": "E", "1746": "E", "1748": "E", "1753": "S", "1754": "N", "1761": "N", "1765": "E",
}
# Boulevards de rocade parallèles à la limite communale : leur trafic n'a, pour l'essentiel, aucun lien avec Aubervilliers.
# Le modèle ne le représente pas ; ces comptages sont affichés mais ne servent ni au calage ni à la validation.
_AXES_ROCADE = ("boulevard ney", "boulevard macdonald", "boulevard serurier")


def _names57(d):
    return {_norm_ascii(p).strip() for x in as_list(d.get("name")) if x for p in str(x).split(" / ")} - {""}


def _refs57(d):
    return {str(p).replace(" ", "").upper() for x in as_list(d.get("ref")) if x for p in str(x).split(";")} - {""}


def _az57(geom, lat0):
    (x0, y0), (x1, y1) = geom.coords[0], geom.coords[-1]
    return math.degrees(math.atan2((x1 - x0) * math.cos(math.radians(lat0)), y1 - y0)) % 360.0


def _daz57(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def _edge_geom57(G, u, v, d):
    return d.get("geometry") or LineString([(G.nodes[u]["x"], G.nodes[u]["y"]), (G.nodes[v]["x"], G.nodes[v]["y"])])


def elaguer_transit(pairs_by_cat, u_cur, seuil=0.02):
    """
    Retire les couples de transit qui, une fois l'équilibre atteint, restent sur l'A1, l'A86 ou le périphérique et n'entrent
    presque jamais dans la commune ni sur une route comptée en limite (moins de 2 % de leurs trajets). Leur trafic est déjà dans la charge de fond des voies rapides :
    les garder fausserait la part et le temps moyen du transit affichés. Retourne (unités restantes, couples retirés).
    """
    tr, w = pairs_by_cat["transit_pur"], get_cat_pair_weights(pairs_by_cat, "transit_pur")
    part = getattr(pairs_by_cat, "traverse", {})
    garde = [i for i in range(len(tr)) if part.get(i, 0.0) >= seuil]
    if len(garde) < 20 or len(garde) == len(tr):
        return u_cur, 0
    u_new = float(u_cur) * sum(w[i] for i in garde) / max(1e-9, sum(w))
    pairs_by_cat["transit_pur"] = [tr[i] for i in garde]
    pairs_by_cat.weights["transit_pur"] = [w[i] for i in garde]
    if pairs_by_cat.guided:
        pairs_by_cat.guided = [pairs_by_cat.guided[i] for i in garde]
    if pairs_by_cat.n_primary:
        pairs_by_cat.n_primary["transit_pur"] = len(garde)
    return u_new, len(tr) - len(garde)


def communes62():
    """v62 : code Insee -> (nom, lon, lat, diffus)."""
    if not COMMUNES62:
        df = pd.read_csv(COMMUNES_62_CSV, sep=";", dtype={"code": str})
        COMMUNES62.update({r.code: (r.nom, float(r.lon), float(r.lat), int(r.diffus)) for r in df.itertuples()})
    return COMMUNES62


def groupe62(code):
    """v62 : regroupement affiché d'une commune."""
    c = str(code)
    if c in ("CDG", "95527", "93073", "77291", "77282"):
        return "Roissy"
    if c[:3] == "751":
        return "Paris"
    return {"93": "Seine-Saint-Denis", "95": "Val-d'Oise", "92": "Hauts-de-Seine", "94": "Val-de-Marne", "77": "Seine-et-Marne",
            "78": "Yvelines", "91": "Essonne"}.get(c[:2], "Hors Île-de-France")


def load_flux_regionaux(cat):
    if not (USE_FLUX_REGIONAUX and os.path.exists(FLUX_REGIONAUX_CSV)):
        return None
    if "df" not in _DEM62:
        _DEM62["df"] = pd.read_csv(FLUX_REGIONAUX_CSV, sep=";", dtype={"commune_o": str, "commune_d": str})
        if ESSAI_SOURCE == "communes":   # même total par catégorie, même volume pour chaque liaison entre communes
            _DEM62["df"]["veh_jour"] = _DEM62["df"].groupby("categorie")["veh_jour"].transform("mean")
    df = _DEM62["df"]
    df = df[df.categorie == cat]
    return df if len(df) else None


def _territoires57(ext_pool, G):
    """v62 : nœuds extérieurs du réseau détaillé -> commune voisine dont le centre est le plus proche (1 800 m au plus)."""
    com = communes62()
    detail = {n for u, v, d in G.edges(data=True) if not d.get("regionale") for n in (u, v)}
    ctr = [(k, v[1], v[2]) for k, v in com.items() if v[3]]
    terr = {k: [] for k, _, _ in ctr}
    for i, n in enumerate(ext_pool):
        if n not in detail:
            continue
        ds = [math.hypot((G.nodes[n]["x"] - x) * 73.2, (G.nodes[n]["y"] - y) * 111.3) for _, x, y in ctr]
        j = int(np.argmin(ds)) if ds else -1
        if j >= 0 and ds[j] <= 1.8:
            terr[ctr[j][0]].append(i)
    return terr


def flux_gate_weights(cat, ext_pool, G_ref):
    """v62 : poids des points extérieurs pour les échanges, proportionnels aux trajets tous motifs de chaque commune."""
    df = load_flux_regionaux(cat)
    if df is None:
        return None
    side, com = ("s", "commune_d") if cat == "sortant" else ("e", "commune_o")
    pos = {n: i for i, n in enumerate(ext_pool)}
    w = np.zeros(len(ext_pool))
    terr = _territoires57(ext_pool, G_ref)
    parts = {}
    for r in df.itertuples():
        c = getattr(r, com)
        if getattr(r, f"dif_{side}") and terr.get(c):
            idx = terr[c]
        else:
            idx = [pos[getattr(r, f"node_{side}")]] if getattr(r, f"node_{side}") in pos else []
        for i in idx:
            q = float(r.veh_jour) / len(idx)
            w[i] += q
            parts.setdefault(ext_pool[i], Counter())[c] += q
    ECHANGE_COM62[cat] = {n: dict(p) for n, p in parts.items()}
    return w.tolist() if w.sum() > 0 else None


def build_transit_regional(G_full, in_set, ext_pool, rng, verbose=True):
    """
    v62 : couples de transit tirés dans la demande tous motifs, de commune à commune (`demande_communes_62.csv.gz`).
    Tirage systématique proportionnel aux volumes : la part de chaque commune est respectée au départ. Un flux est retenu s'il
    peut raisonnablement passer par Aubervilliers (détour <= DETOUR_MAX_RATIO) ; les flux les plus directs par la commune sont
    tirés plus souvent, avec un poids réduit d'autant. Retourne (paires, poids, drapeaux guidés) ou None.
    """
    df = load_flux_regionaux("transit")
    if df is None:
        return None
    pool = set(ext_pool)
    terr = _territoires57(ext_pool, G_full)
    df = df.sort_values(["commune_o", "commune_d"], kind="stable")
    cum = np.cumsum(df.veh_jour.values)
    pas = cum[-1] / TIRAGE62_N
    dep = rng.random() * pas
    idx = np.searchsorted(cum, dep + pas * np.arange(TIRAGE62_N))
    rows = df[["commune_o", "commune_d", "node_e", "dif_e", "node_s", "dif_s"]].values
    tir = []
    for i in idx:
        co, cd, ne, de, ns, ds = rows[min(int(i), len(rows) - 1)]
        a_n = ext_pool[rng.choice(terr[co])] if de and terr.get(co) else ne
        b_n = ext_pool[rng.choice(terr[cd])] if ds and terr.get(cd) else ns
        if a_n != b_n and a_n in pool and b_n in pool:
            tir.append((a_n, b_n, co, cd))
    nl = list(G_full.nodes)
    ix = {n: i for i, n in enumerate(nl)}
    best = {}
    for u, v, d in G_full.edges(data=True):
        kk = (ix[u], ix[v])
        best[kk] = min(best.get(kk, 1e12), float(d.get("bg_cost", d.get("travel_time", 1.0))))
    rows_i, cols_i = zip(*best.keys())
    mat = csr_matrix((list(best.values()), (rows_i, cols_i)), shape=(len(nl), len(nl)))
    src = sorted({t[0] for t in tir}, key=ix.get)
    dst = sorted({t[1] for t in tir}, key=ix.get)
    d_f = _sp_dijkstra(mat, indices=[ix[n] for n in src])
    d_b = _sp_dijkstra(mat.T.tocsr(), indices=[ix[n] for n in dst])
    # « passer par la commune » = toucher un carrefour intérieur ou une route qui longe la limite (RN 2, RD 27)
    core = [ix[n] for n in (set(in_set) | set(G_full.graph.get("limite62") or [])) if n in ix]
    si, di = {n: i for i, n in enumerate(src)}, {n: i for i, n in enumerate(dst)}
    cand, memo = [], {}
    for a_n, b_n, co, cd in tir:
        if (a_n, b_n) not in memo:
            t0 = d_f[si[a_n], ix[b_n]]
            memo[(a_n, b_n)] = float(np.min(d_f[si[a_n]][core] + d_b[di[b_n]][core])) / t0 if np.isfinite(t0) and t0 > 1.0 else 99.0
        r = memo[(a_n, b_n)]
        if r <= DETOUR_MAX_RATIO:
            cand.append((math.exp(-SELECT_DETOUR * max(0.0, r - 1.0)), a_n, b_n, co, cd))
    if len(cand) < 50:
        return None
    cp = np.cumsum([c[0] for c in cand])
    n_t = min(int(FLUX_MAX_PAIRS), len(cand))
    pas2 = cp[-1] / n_t
    ch = np.minimum(np.searchsorted(cp, rng.random() * pas2 + pas2 * np.arange(n_t)), len(cand) - 1)
    agg = {}
    FLUX_FAM_COUPLE.clear()
    for i in ch:
        p, a_n, b_n, co, cd = cand[int(i)]
        q = pas * pas2 / p
        agg[(a_n, b_n)] = agg.get((a_n, b_n), 0.0) + q
        FLUX_FAM_COUPLE.setdefault((a_n, b_n), Counter())[(co, cd)] += q
    tot_kept = sum(agg.values())
    g_sh = min(1.0, max(0.0, float(GUIDED_SHARE)))
    norm = len(agg) / tot_kept
    pairs, weights, guided = [], [], []
    for (a_n, b_n), q in agg.items():
        for flag, sh in ((0, 1.0 - g_sh), (1, g_sh)):
            if sh > 1e-6:
                pairs.append((a_n, b_n))
                weights.append(round(max(1e-5, q * norm * sh), 6))
                guided.append(flag)
    FLUX_STATS.clear()
    FLUX_STATS.update({"fenetre_vpj": round(float(cum[-1])), "captable_vpj": round(len(cand) * pas), "retenu_vpj": round(tot_kept),
                       "n_couples": len(agg), "part_guidee": g_sh, "familles_pct": {}})
    if verbose:
        print(f"Transit régional (v62) : {FLUX_STATS['fenetre_vpj']} véh/j de commune à commune autour de la ville, dont {FLUX_STATS['captable_vpj']} "
              f"pouvant y passer (détour <= {100 * (DETOUR_MAX_RATIO - 1):.0f} %) ; {len(agg)} couples tirés, {100 * g_sh:.0f} % guidés GPS (hypothèse).")
    return pairs, weights, guided


def fixer_fond_reactif(G0, G_full, evs):
    """
    v62 : le trafic régional non simulé des voies rapides et des grands axes extérieurs devient une charge fixe par tronçon,
    B = max(0, taux de fond x capacité - trafic simulé en S0). Ensuite q = B + trafic simulé : une voiture renvoyée sur l'A1 s'y ajoute.
    """
    global FOND_SOMME
    n, tot = 0, [0.0, 0.0]
    for u, v, k, d in G_full.edges(keys=True, data=True):
        ins_e = (u in G0 and v in G0)
        cap2, cap1 = edge_caps(d)
        cap = max(50.0, cap1 if (_is_osm_oneway(d) or not G_full.has_edge(v, u)) else cap2)
        val = []
        for i_p, (ev, pk) in enumerate(evs):
            u_f = regional_bg_util(d, ins_e, pk)
            val.append(max(0.0, u_f - ev["q62"].get((u, v, k), 0.0) / cap) if u_f > 0 else 0.0)
        d["bg62"] = tuple(round(x, 4) for x in val)
        if G0.has_edge(u, v, k):
            G0[u][v][k]["bg62"] = d["bg62"]
        n += 1 if max(val) > 0 else 0
    FOND_SOMME = True
    return n


def com62_paires(p):
    """v62 : pour chaque paire, liste [(commune d'origine, commune de destination, part)] (part de plus forte à plus faible)."""
    out = {c: [] for c in ("transit_pur", "echange_sortant", "echange_entrant", "interne")}
    for a_n, b_n in p.get("transit_pur", []):
        f = FLUX_FAM_COUPLE.get((a_n, b_n)) or {}
        t = sum(f.values()) or 1.0
        out["transit_pur"].append([(o, d, round(float(q / t), 4)) for (o, d), q in sorted(f.items(), key=lambda x: -x[1])])
    for cat, cle, ext in (("echange_sortant", "sortant", 1), ("echange_entrant", "entrant", 0)):
        for pr in p.get(cat, []):
            f = (ECHANGE_COM62.get(cle) or {}).get(pr[ext]) or {}
            t = sum(f.values()) or 1.0
            top = sorted(f.items(), key=lambda x: -x[1])[:12]
            out[cat].append([(("93001", c) if ext else (c, "93001")) + (round(float(q / t), 4),) for c, q in top])
    out["interne"] = [[("93001", "93001", 1.0)] for _ in p.get("interne", [])]
    return out


def champs_com62(com, idx):
    """v62 : (indice commune d'origine, indice commune de destination) de la part principale d'une paire ; -1 si inconnu."""
    return [idx.get(com[0][0], -1), idx.get(com[0][1], -1)] if com else [-1, -1]


def liste_communes62():
    """v62 : communes dans l'ordre du fichier, et indice par code."""
    com = communes62()
    lst = [{"code": k, "nom": v[0], "lat": round(v[2], 4), "lon": round(v[1], 4), "groupe": groupe62(k)} for k, v in com.items()]
    return lst, {c["code"]: i for i, c in enumerate(lst)}


def bilan62(G0, G_full, p, com, ev_kw, u):
    """v62 : véhicules par jour par commune (transit traversant) et par arête intérieure (communes d'origine), en S0 à la pointe."""
    aretes = [e for e in G0.edges(keys=True)]
    trk = {e: [(i, 1.0)] for i, e in enumerate(aretes)}
    ev = evaluate(G0, p, track_edges=trk, transit_units=u, **ev_kw)
    f = PEAK_DEMAND_FACTOR * ev_kw["demand_scale_h"] / K_PEAK_TO_DAILY
    par_a = {}
    for (c_n, p_i), dd in ev["track_flow"].items():
        for i, q in dd.items():
            z = par_a.setdefault(i, Counter())
            for co, _, sh in com[c_n][p_i]:
                z[co] += q * f * sh
    w = np.array(get_cat_pair_weights(p, "transit_pur"), float)
    vol = w / w.sum() * u * f
    tra_o, tra_d = Counter(), Counter()
    for p_i, sh_c in (ev.get("track_cross") or {}).items():
        for co, cd, sh in com["transit_pur"][p_i]:
            tra_o[co] += float(vol[p_i] * sh_c * sh)
            tra_d[cd] += float(vol[p_i] * sh_c * sh)
    return {"transit_o": {k: round(v, 1) for k, v in tra_o.items()}, "transit_d": {k: round(v, 1) for k, v in tra_d.items()},
            "aretes": [[str(aretes[i][0]), str(aretes[i][1]), int(aretes[i][2]), {k: round(float(v), 1) for k, v in z.items()}] for i, z in par_a.items()]}


def reouvrir_rues_travaux(G_full):
    """
    Rétablit l'avenue de la République entre l'avenue Victor Hugo et la rue Ferragus, et la rue Ferragus entre Victor Hugo et
    la République. OpenStreetMap les note fermées pour le chantier de la ligne 15 (jusqu'en 2027 et 2031), alors que tous les
    comptages utilisés datent d'avant la fermeture. Tracés : OpenStreetMap, voies 30069952, 335662285, 107539227 et suivantes.
    """
    n_vh, n_fe, n_re, n_vf = 256241467, 256241325, 256241327, 6798286333
    if not all(n in G_full for n in (n_vh, n_re, n_vf)) or n_fe in G_full:
        return 0
    G_full.add_node(n_fe, y=48.91398, x=2.38196, street_count=3)
    trc = (
        (n_vh, n_fe, "Avenue de la République", "secondary", "D 20", 35.0,
         [(48.91461, 2.38135), (48.91454, 2.38142), (48.91430, 2.38165), (48.91409, 2.38185)]),
        (n_fe, n_re, "Avenue de la République", "secondary", "D 20", 35.0, [(48.91379, 2.38216), (48.91372, 2.38224)]),
        (n_vf, n_fe, "Rue Ferragus", "residential", None, 30.0, [(48.91406, 2.38096), (48.91394, 2.38185)]),
    )
    n_add = 0
    for a_n, b_n, nom, hw, ref, kmh, mid in trc:
        pts = [(G_full.nodes[a_n]["x"], G_full.nodes[a_n]["y"])] + [(x, y) for y, x in mid] + [(G_full.nodes[b_n]["x"], G_full.nodes[b_n]["y"])]
        ln = sum(haversine(p[1], p[0], q[1], q[0]) for p, q in zip(pts[:-1], pts[1:]))
        for u, v, cc in ((a_n, b_n, pts), (b_n, a_n, pts[::-1])):
            at = {"highway": hw, "name": nom, "oneway": False, "reversed": u != a_n, "length": ln, "speed_kph": kmh,
                  "travel_time": ln / (kmh / 3.6), "geometry": LineString(cc), "travaux_l15": True}
            if ref:
                at["ref"] = ref
            G_full.add_edge(u, v, **at)
            n_add += 1
    return n_add


def load_stations(G_full, poly, refresh=False):
    """Stations de comptage (base État DRIEAT 2022-2024 + arcs OpenData Paris), rattachées à une arête DANS LEUR SENS."""
    raw = []
    if os.path.exists(COMPTAGES_DRIEAT_CSV):
        df = pd.read_csv(COMPTAGES_DRIEAT_CSV, sep=";", dtype={"id": str})
        for r in df[df.distance_commune_m <= AXE_DERIVE_MAX_M].itertuples():
            sens = str(r.direction) if isinstance(r.direction, str) else ""
            sid = str(r.id)
            if sid.startswith("A86-"):
                sens = "E" if sid.startswith("A86-I") else "O"
            note = float(r.note_etat_sur_20)
            raw.append(dict(
                sid=sid, nom=str(r.nom), lat=float(r.lat), lon=float(r.lon), sens=sens, vpj=int(round(float(r.tmj_vpj))),
                note=note, fiab="vert" if note >= 14 else ("orange" if note >= 7 else "rouge"), annee=str(r.annee),
                mesure=str(r.mesure), source=f"DRIEAT, comptage {r.mesure} {r.annee}, note État {note:.0f}/20",
                osm=str(r.osm), dist_com=float(r.distance_commune_m), origine="etat", concordant=False,
            ))
    for ps in fetch_public_section_counts(poly, refresh=refresh):
        arc = str(ps["section_id"]).replace("PARIS_", "")
        if not str(ps["section_id"]).startswith("PARIS_") or arc not in _ARC_PARIS_SENS:
            continue
        m_h = re.search(r"n=(\d+) h", ps.get("source", ""))
        n_h = int(m_h.group(1)) if m_h else 0
        raw.append(dict(
            sid=str(ps["section_id"]), nom=ps["nom_axe"].split(" (")[0], lat=float(ps["lat"]), lon=float(ps["lon"]),
            sens=_ARC_PARIS_SENS[arc], vpj=int(ps["tmja_vpj"]), note=None, fiab="orange" if n_h >= 4000 else "rouge",
            annee="permanent", mesure="permanent", source=f"OpenData Paris, {n_h} heures mesurées", osm="", dist_com=0.0,
            origine="paris", concordant=False,
        ))
    if os.path.exists(TRAFICS_SYSTRA_CSV):   # v80 : trafic horaire de l'étude (moyenne matin et soir), sans passer par la conversion en journée
        for i_r, r in enumerate(pd.read_csv(TRAFICS_SYSTRA_CSV, sep=";").itertuples()):
            raw.append(dict(
                sid=f"SYSTRA_{i_r + 1:02d}", nom=str(r.rue), lat=float(r.lat), lon=float(r.lon), sens=min(_CARD_AZ, key=lambda c: _daz57(_CARD_AZ[c], r.az)),
                vpj=int(round((r.hpm + r.hps) / 2.0 / K_PEAK_TO_DAILY)), note=None, fiab="orange", annee="2022-2024", mesure="modèle", osm="", dist_com=0.0, origine="systra", concordant=False,
                source="étude Systra pour la Ville (2022-2024), modèle calé sur 50 comptages, volume lu sur la carte à 20 % près", cible=int(r.cible),
            ))
    lat0 = raw[0]["lat"] if raw else 48.91
    kx = math.cos(math.radians(lat0))
    cand = []
    for u, v, k, d in G_full.edges(keys=True, data=True):
        if d.get("_ferragus_virtual_we"):
            continue
        g = _edge_geom57(G_full, u, v, d)
        cand.append((u, v, k, d, g, LineString([(x * kx, y) for x, y in g.coords]), _az57(g, lat0), main_type(d)))
    out = []
    for s in raw:
        p = Point(s["lon"] * kx, s["lat"])
        want = _CARD_AZ.get(s["sens"])
        fam = {"motorway": ("motorway",), "motorway_link": ("motorway", "trunk"), "trunk": ("trunk",)}.get(s["osm"])
        bst = None
        for u, v, k, d, g, gk, az, tp in cand:
            if fam and tp not in fam:
                continue
            if not fam and tp not in ("primary", "secondary", "tertiary"):
                continue
            if want is not None and _daz57(az, want) > 75.0:
                continue
            dm = gk.distance(p) * 111320.0
            if dm <= 45.0 and (bst is None or dm < bst[0]):
                bst = (dm, u, v, k, d, g, az, tp)
        if bst is None:
            continue
        s.update(ek=bst[1:4], geom=bst[5], az=bst[6], type=bst[7], snap=round(bst[0], 1), names=_names57(bst[4]), refs=_refs57(bst[4]),
                 rue=street_name(bst[4]) or s["nom"])
        # Au sud du périphérique, le trafic est surtout celui du périphérique et de Paris : contexte affiché, jamais utilisé
        s["rocade"] = str(s["sid"]).startswith("PARIS_") or s["source"].startswith("DRIEAT") and bool(re.match(r"^\d{4}Q\d", str(s["sid"]))) or any(ax in n for n in s["names"] for ax in _AXES_ROCADE) or bool(s["refs"] & {"D986"}) or s["type"] in ("motorway", "trunk")
        out.append(s)
    # Deux relevés concordants (écart <= 20 %) au même endroit et dans le même sens : jamais classés en simple estimation
    for s in out:
        for t in out:
            if s is t or "systra" in (s["origine"], t["origine"]) or s["origine"] == t["origine"]:
                continue
            same = bool(s["names"] & t["names"]) and _daz57(s["az"], t["az"]) <= 60.0
            if same and haversine(s["lat"], s["lon"], t["lat"], t["lon"]) <= 400.0:
                if s["origine"] == "paris" and s["fiab"] != "vert":
                    s["double_de"] = t["sid"]
                if abs(s["vpj"] - t["vpj"]) <= 0.20 * max(s["vpj"], t["vpj"]):
                    s["concordant"] = True
                    if s["fiab"] == "rouge":
                        s["fiab"] = "orange"
    return out


def _load_medianes_type():
    med = {}
    if os.path.exists(MEDIANES_TYPE_CSV):
        for r in pd.read_csv(MEDIANES_TYPE_CSV, sep=";").itertuples():
            med[str(r.osm)] = (int(round(r.mediane, -2)), int(round(r.q25, -2)), int(round(r.q75, -2)), int(r.n))
    return med


def qualifier_frontieres(borders, stations, G_full):
    """
    Remplace les capacités théoriques des portes par, dans l'ordre : (1) un comptage réel fait à la porte ; (2) un comptage
    réel du même axe et du même sens à moins de 1 500 m (classé orange au mieux) ; (3) la médiane des comptages réels de
    Seine-Saint-Denis pour ce type de voie (rouge) ; (4) à défaut un ordre de grandeur par type de voie (rouge).
    """
    med = _load_medianes_type()
    rd20 = [
        {"sid": "CD93_RD20_" + s, "lat": RD20_STATION[0], "lon": RD20_STATION[1], "vpj": v, "az": az, "fiab": "vert", "type": "secondary",
         "names": {"avenue de la republique"}, "refs": set(), "source": "CD93, comptage directionnel d'octobre 2022"}
        for s, v, az in (("MAIRIE", RD20_COMPTAGE_2022["vers_mairie_vpj"], 335.0), ("4C", RD20_COMPTAGE_2022["vers_quatre_chemins_vpj"], 155.0))
    ]
    pool = [s for s in stations if not s.get("double_de") and (s["type"] == "motorway" or not s["rocade"] or s["refs"] & {"D986"})] + rd20
    for b in borders:
        for key, ekey, sfx in (("entrant_est", "in_edges", "in"), ("sortant_est", "out_edges", "out")):
            if not b.get(ekey) or b[key] <= 0:
                b["fiab_" + sfx], b["src_" + sfx], b["sid_" + sfx] = None, "", None
                continue
            best = None
            for u, v, k in b[ekey]:
                d = G_full[u][v][k]
                g = _edge_geom57(G_full, u, v, d)
                az, nm, rf = _az57(g, b["lat"]), _names57(d), _refs57(d)
                nm |= {_norm_ascii(p).strip() for p in str(b["nom"]).split(" / ")} - {"(sans nom)", ""}
                tp = main_type(d)
                for s in pool:
                    if tp == "motorway":
                        same = s["type"] == "motorway" and "A86" in (s["refs"] | {str(s["sid"])[:3]})
                    elif s["type"] == "motorway":
                        same = False
                    elif rf and s["refs"]:
                        same = bool(rf & s["refs"])
                    else:
                        same = bool(nm & s["names"])
                    if not same or _daz57(az, s["az"]) > 80.0:
                        continue
                    dm = haversine(b["lat"], b["lon"], s["lat"], s["lon"])
                    if dm > AXE_DERIVE_MAX_M:
                        continue
                    sys_ = s.get("origine") == "systra"
                    if sys_ and dm > 500.0:
                        continue
                    sc = ((2 if sys_ else (0 if dm <= AXE_DIRECT_MAX_M else (1 if dm <= 400.0 else 3))), dm)
                    if best is None or sc < best[0]:
                        best = (sc, s, dm)
            tp_b = b["type"]
            if best is not None:
                _, s, dm = best
                direct = dm <= AXE_DIRECT_MAX_M and s.get("origine") != "systra"
                b[key] = int(s["vpj"])
                b["fiab_" + sfx] = s["fiab"] if direct else max(("orange", s["fiab"]), key=FIAB_RANG.get)
                b["src_" + sfx] = ("comptage à la porte : " if direct else ("" if s.get("origine") == "systra" else f"déduit du comptage du même axe à {int(round(dm, -1))} m : ")) + s["source"]
                b["sid_" + sfx] = s["sid"]
                b["mes_" + sfx] = direct
            elif tp_b in med:
                m_, q1, q3, n_ = med[tp_b]
                b[key] = m_
                b["fiab_" + sfx] = "rouge"
                b["src_" + sfx] = (f"aucun comptage sur cet axe ; médiane de {n_} comptages réels de Seine-Saint-Denis sur ce type de voie, "
                                   f"la moitié se situe entre {q1:,} et {q3:,}").replace(",", " ").replace(" ;", " ;")
                b["sid_" + sfx] = None
            else:
                b["fiab_" + sfx] = "rouge"
                b["src_" + sfx] = "aucun comptage ; ordre de grandeur selon le type de voie"
                b["sid_" + sfx] = None
    return borders


def _pt57(col):
    return f'<span style="display:inline-block;width:8px;height:8px;border-radius:4px;background:{col};margin-right:2px"></span>'


def _css57(val, col):
    return f"border-left:4px solid {col};background:{col}14" if val else ""


def _tip_porte57(nom, ent, sor, pre_e, pre_s, fi_e, fi_s, or_e, or_s, suite=""):
    lig = [f"<b>{html.escape(str(nom))}</b>"]
    for lib, v, pre, fi, orig in (("Entrants", ent, pre_e, fi_e, or_e), ("Sortants", sor, pre_s, fi_s, or_s)):
        if v:
            lig.append(f"{_pt57(FIAB[fi]['col'])}{lib} : {pre}{v:,}".replace(",", " ") + f" véh/j<br><span style='color:#475569'>{FIAB[fi]['lib']} : {html.escape(orig)}</span>")
    if suite:
        lig.append(html.escape(suite.strip(" |")))
    return "<div style='max-width:300px;white-space:normal'>" + "<br>".join(lig) + "</div>"


def _texte_origine57(o):
    if not o:
        return ""
    p1 = lambda x: f"{x:.0f}"
    lst = ", ".join(f"{k} {p1(v)} %" for k, v in sorted(o.items(), key=lambda t: -t[1])[:6])
    return (f" Part des trajets de passage qui partent ou arrivent dans chaque secteur, sur les rues comptées : <b>{lst}</b> (un trajet a deux bouts, "
            f"le total dépasse donc 100 %). {p1(100 * GUIDED_SHARE)} % des conducteurs suivent un GPS (hypothèse, sans mesure publique).")


def _resume_fiab57(borders):
    """Répartition des portes et du volume par couleur (voirie urbaine, chaque station comptée une fois)."""
    vol, vus = Counter(), set()
    for b in borders:
        if _is_a86_border_row(b):
            continue
        for sfx in ("in", "out"):
            v, sid = _val_porte(b, sfx), b.get("sid_" + sfx)
            if not v or (sid is not None and (sid, sfx) in vus):
                continue
            vus.add((sid, sfx))
            vol[_fiab_porte(b, sfx)] += v
    t = max(1, sum(vol.values()))
    return ("Aux portes de la commune, hors A86, le volume affiché est " + ", ".join(
        f"{100 * vol[c] / t:.0f} % {c}" for c in ("vert", "orange", "rouge")) + ".")


def _val_porte(b, sfx):
    m_k, e_k = ("entrant_mes", "entrant_est") if sfx == "in" else ("sortant_mes", "sortant_est")
    return b[m_k] if b.get(m_k) is not None else b[e_k]


def _fiab_porte(b, sfx):
    if b.get("entrant_mes" if sfx == "in" else "sortant_mes") is not None:
        return "vert"
    return b.get("fiab_" + sfx) or "rouge"


def total_portes(borders, sfx, factor=None):
    """Somme des portes sans compter deux fois une même station (la RN 2 longe la limite et la recoupe plusieurs fois)."""
    vus, tot = set(), 0.0
    for b in borders:
        sid = b.get("sid_" + sfx) if b.get("entrant_mes" if sfx == "in" else "sortant_mes") is None else None
        if sid is not None:
            if sid in vus:
                continue
            vus.add(sid)
        tot += _val_porte(b, sfx) * (factor(b) if factor else 1.0)
    return int(round(tot))


def stations_vers_sections(stations):
    """Sections de calage/validation : comptages verts ou orange des axes qui desservent la commune, un sens par ligne."""
    secs = []
    for s in stations:
        if s["origine"] == "systra" and not s.get("cible"):
            continue
        if s.get("double_de") or s["rocade"] or s["fiab"] == "rouge" or (s["origine"] == "etat" and s["dist_com"] > 700.0):
            continue
        cal = s["fiab"] == "vert" or s["origine"] == "systra"
        secs.append({
            "section_id": f"{s['sid']}_{s['sens']}", "nom_axe": f"{'RN 2' if 'D932' in s['refs'] else ('RD 27' if 'D27' in s['refs'] else s['rue'].split(' / ')[0])} (vers {s['sens']})",
            "lat": s["lat"], "lon": s["lon"], "tmja_vpj": s["vpj"], "debit_pointe_vh": None, "bidirectionnel": False,
            "annee": s["annee"], "source": s["source"], "role": "calage" if cal else "validation",
            "assigned_role": "calage" if cal else "validation", "use_rep_axis": False, "edges_fwd": [s["ek"]], "edges_rev": [],
            "snapped_name": s["rue"], "snap_dist_m": s["snap"], "geoms": [s["geom"]], "fiab": s["fiab"], "systra": s["origine"] == "systra",
        })
    return secs


ODME_BORNES = {"transit_pur": (0.5, 2.0), "echange_sortant": (0.5, 2.0), "echange_entrant": (0.5, 2.0), "interne": (0.5, 2.0)}
# Une navette = 2 trajets par jour ; ratio identique à celui du socle local (25,2 u. x 172,8 véh/h pour 18 349 actifs en voiture)
PART_POINTE_TRAJET = 25.2 * 172.8 / (2 * 18349)


def transit_units_initial(pairs_by_cat):
    """Volume de transit de départ (unités) : véhicules/jour INSEE + Roissy retenus, passés en pointe comme le socle local."""
    vpj = float(FLUX_STATS.get("retenu_vpj") or 0.0)
    return max(5.0, vpj * K_PEAK_TO_DAILY / (DEMAND_SCALE_H_DEFAULT * PEAK_DEMAND_FACTOR))   # v62 : demande déjà tous motifs


ODME_TOURS = 14                # v57 : tours d'ajustement (affectation puis correction des volumes)


def _plus_proches57(cand_edges, keys, sec):
    """Tronçon (un seul) de l'ensemble `keys` le plus proche du point de comptage."""
    p = Point(sec["lon"] * 0.657, sec["lat"])
    best = min(((LineString([(x * 0.657, y) for x, y in ce["geom"].coords]).distance(p), str(ce["ek"]), ce["ek"])
                for ce in cand_edges if ce["ek"] in keys), default=None)
    return [best[2]] if best else []


def _cibles_comptages(sections, rep_info):
    """Une cible par sens de circulation : arêtes pondérées par la longueur + volume observé (véh/j)."""
    out = []
    for s in sections:
        if s.get("assigned_role") != "calage":
            continue
        if s.get("use_rep_axis"):
            out.append({"axe": "RD 20", "nom": "RD 20 vers les Quatre-Chemins", "edges": list(s.get("pt_fwd") or s["edges_fwd"]), "obs": float(RD20_COMPTAGE_2022["vers_quatre_chemins_vpj"]), "poids": 3.0, "systra": False,
                        "lat": 48.91029, "lon": 2.38555, "fiab": "vert", "geoms": s["geoms"], "source": "Département 93, comptage directionnel d'octobre 2022"})
            out.append({"axe": "RD 20", "nom": "RD 20 vers la Mairie", "edges": list(s.get("pt_rev") or s["edges_rev"]), "obs": float(RD20_COMPTAGE_2022["vers_mairie_vpj"]), "poids": 3.0, "systra": False,
                        "lat": 48.90849, "lon": 2.38728, "fiab": "vert", "geoms": s["geoms"], "source": "Département 93, comptage directionnel d'octobre 2022"})
        elif not s.get("bidirectionnel", True):
            # l'axe caché au contrôle regroupe toutes les sections de la même route départementale ou nationale, étude Systra comprise
            route = s["nom_axe"].split(" (vers")[0]
            # étiquettes des deux sens décalées le long de la rue, pour rester posées dessus
            c_g = list(max(s["geoms"], key=lambda g_: g_.length).coords)
            d_la = 0.0007 if "(vers N" in s["nom_axe"] else -0.0007
            pente = (c_g[-1][0] - c_g[0][0]) / (c_g[-1][1] - c_g[0][1]) if abs(c_g[-1][1] - c_g[0][1]) > 1e-5 else 0.0
            d_lo = max(-0.002, min(0.002, d_la * pente))
            out.append({"axe": route, "nom": (s["snapped_name"].split(" / ")[0] + " (vers" + s["nom_axe"].split(" (vers")[1]) if s.get("systra") else s["nom_axe"], "edges": list(s["edges_fwd"]), "obs": float(s["tmja_vpj"]), "poids": 1.0 if s.get("systra") else 3.0, "systra": bool(s.get("systra")),
                        "lat": s["lat"] + d_la, "lon": s["lon"] + d_lo, "fiab": s["fiab"], "geoms": s["geoms"], "source": s["source"]})
    garde = {"comptages": lambda c: c["systra"], "systra": lambda c: not c["systra"]}.get(ESSAI_SOURCE, lambda c: True)
    return [c for c in out if c["edges"] and garde(c)]


def ajuster_od_sur_comptages(pairs_by_cat, cibles, u0, run_eval, mult_h, tours=None):
    """
    Ajustement classique de la matrice de déplacements sur comptages (correction multiplicative par couple, bornée).
    Point de départ : volumes INSEE / Roissy. Les couples dont l'itinéraire emprunte une route comptée sont corrigés
    dans le rapport observé/simulé ; les autres restent à leur valeur INSEE. Le total local (INSEE) reste inchangé.
    Retourne (poids par catégorie, unités de transit, volumes simulés par cible).
    """
    cats = list(pairs_by_cat)
    base = {c: np.array(get_cat_pair_weights(pairs_by_cat, c), dtype=float) for c in cats}
    fac = {c: np.ones(len(base[c])) for c in cats}
    u_cur = float(u0)
    track = {}
    for i_c, cb in enumerate(cibles):
        ln_t = sum(cb["_len"])
        for e_k, ln in zip(cb["edges"], cb["_len"]):
            track.setdefault(e_k, []).append((i_c, ln / ln_t))
    sim = None
    n_t = 0 if ESSAI_SOURCE == "reglage" else int(tours or ODME_TOURS)
    for tour in range(n_t + 1):
        wd = WeightedPairsDict({c: pairs_by_cat[c] for c in cats}, guided=getattr(pairs_by_cat, "guided", None),
                               weights={c: [round(float(x), 6) for x in np.maximum(1e-5, base[c] * fac[c])] for c in cats},
                               n_primary=pairs_by_cat.n_primary, n_capillary=pairs_by_cat.n_capillary)
        ev = run_eval(wd, u_cur, track)
        sim = np.zeros(len(cibles))
        for (_c, _p), dd in ev["track_flow"].items():
            for i_c, q in dd.items():
                sim[i_c] += q
        sim = sim * mult_h / K_PEAK_TO_DAILY
        if tour == n_t:
            # un couple compte s'il traverse la commune OU emprunte une route comptée (la RN 2 et la RD 27 longent la limite, hors « intérieur »)
            pairs_by_cat.traverse = dict(ev.get("track_cross") or {})
            for (c_n, p_i), dd in ev["track_share"].items():
                if c_n == "transit_pur" and dd:
                    pairs_by_cat.traverse[p_i] = max(pairs_by_cat.traverse.get(p_i, 0.0), max(dd.values()))
            # composition du transit qui emprunte réellement les rues comptées de la commune (et non celui resté sur l'A1, l'A86 ou le périphérique)
            f_t = Counter()
            for (c_n, p_i), dd in ev["track_flow"].items():
                if c_n == "transit_pur":
                    f_c = FLUX_FAM_COUPLE.get(tuple(pairs_by_cat["transit_pur"][p_i][:2]), {})
                    s_c = sum(f_c.values()) or 1.0
                    for k_f, q_f in f_c.items():
                        f_t[k_f] += sum(dd.values()) * q_f / s_c
            if f_t:   # v62 : part des trajets de passage ayant au moins un bout dans chaque regroupement
                g_t = Counter()
                for (c_o, c_d), v_f in f_t.items():
                    for g_ in {groupe62(c_o), groupe62(c_d)}:
                        g_t[g_] += v_f
                FLUX_STATS["familles_rues_comptees_pct"] = {k_f: round(float(100.0 * v_f / sum(f_t.values())), 1) for k_f, v_f in g_t.most_common()}
            break
        ratio = np.array([min(4.0, max(0.25, cb["obs"] / max(60.0, x))) for cb, x in zip(cibles, sim)])
        old_tr = float((base["transit_pur"] * fac["transit_pur"]).sum())
        for (c_n, p_i), dd in ev["track_share"].items():
            sh = sum(a * cibles[i_c]["poids"] for i_c, a in dd.items())
            if sh <= 1e-9:
                continue
            # moyenne pondérée des corrections demandées par les routes comptées empruntées (un comptage réel pèse trois fois l'étude)
            lg = sum(a * cibles[i_c]["poids"] * math.log(ratio[i_c]) for i_c, a in dd.items()) / sh * min(1.0, sum(dd.values()))
            lo, hi = ODME_BORNES[c_n]
            fac[c_n][p_i] = min(hi, max(lo, fac[c_n][p_i] * math.exp(0.9 * lg)))
        u_cur *= float((base["transit_pur"] * fac["transit_pur"]).sum()) / max(1e-9, old_tr)
    return wd.weights, u_cur, sim


# ============================================================ FRONTIÈRES
HIER = ["motorway", "trunk", "primary", "secondary", "tertiary",
        "unclassified", "residential", "living_street"]
VPJ_PAR_VOIE = {"motorway": 20000, "trunk": 14000, "primary": 9000, "secondary": 6000,
                "tertiary": 3500, "unclassified": 1500, "residential": 800, "living_street": 300}
VOIES_DEFAUT = {"motorway": 3, "trunk": 2, "primary": 2, "secondary": 1,
                "tertiary": 1, "unclassified": 1, "residential": 1, "living_street": 1}


def main_type(d):
    t = hw_types(d)
    for h in HIER:
        if h in t:
            return h
    return "residential"


def est_vpj(d, bidir):
    t = main_type(d)
    lanes = None
    for v in as_list(d.get("lanes")):
        try:
            lanes = int(float(str(v)))
            break
        except ValueError:
            pass
    if lanes:
        per_dir = max(1, round(lanes / 2)) if bidir else lanes
    else:
        per_dir = VOIES_DEFAUT[t]
    return int(round(per_dir * VPJ_PAR_VOIE[t], -2))


BORDER_SEAM_BUFFER_M = 28.0       # Tampon anti-couture (±28 m) éliminant les zigzags d'axes longeant la frontière
BORDER_CORRIDOR_MERGE_M = 165.0   # Rayon de regroupement des chaussées séparées aller/retour d'une même grande porte


def _infer_border_edge_name(G_full, u, v, d):
    """
    Retourne le nom d'une arête frontière ou, si elle est `(sans nom)` (anneau de giratoire, bretelle de porte),
    hérite du nom de l'axe principal directement connecté en amont de `u` ou en aval de `v` (jusqu'à 2 sauts).
    """
    nm = street_name(d)
    if nm:
        return nm
    t_self = main_type(d)
    rank_self = HIER.index(t_self) if t_self in HIER else len(HIER)
    best_nm = ""
    best_score = -1.0

    def _scan_From(node_start, forward=True):
        nonlocal best_nm, best_score
        frontier = [(node_start, 0)]
        visited = {u, v}
        while frontier:
            curr, depth = frontier.pop(0)
            if depth >= 2:
                continue
            edges_it = G_full.out_edges(curr, data=True) if forward else G_full.in_edges(curr, data=True)
            for eu, ev, ed in edges_it:
                nxt = ev if forward else eu
                cand_nm = street_name(ed)
                t_c = main_type(ed)
                rk_c = HIER.index(t_c) if t_c in HIER else len(HIER)
                if cand_nm:
                    # Favorise un axe de hiérarchie proche ou supérieure à 1 saut plutôt qu'à 2 sauts
                    sc = (12.0 - abs(rk_c - rank_self) * 1.5 - rk_c * 0.6) / (1.0 + 0.5 * depth)
                    if sc > best_score:
                        best_score = sc
                        best_nm = cand_nm
                elif nxt not in visited:
                    visited.add(nxt)
                    frontier.append((nxt, depth + 1))

    _scan_From(v, forward=True)
    _scan_From(u, forward=False)
    return best_nm or "(sans nom)"


def _reaches_deep_zone(G_full, start_node, deep_set, boundary_band_set, forward=True, max_hops=7, max_dist_m=340.0):
    """
    Vérifie par parcours borné si un véhicule franchissant la frontière atteint réellement la zone franche
    (`deep_inside` ou `deep_outside`, au-delà de ±28 m de la couture communale) sans ressortir immédiatement.
    """
    if start_node in deep_set:
        return True
    if start_node not in boundary_band_set:
        return False
    queue = [(start_node, 0, 0.0)]
    seen = {start_node: 0.0}
    while queue:
        curr, hops, dist_m = queue.pop(0)
        if hops >= max_hops or dist_m >= max_dist_m:
            continue
        it_edges = G_full.out_edges(curr, data=True) if forward else G_full.in_edges(curr, data=True)
        for eu, ev, ed in it_edges:
            nxt = ev if forward else eu
            ndist = dist_m + float(ed.get("length", 40.0))
            if nxt in deep_set:
                return True
            if nxt in boundary_band_set and ndist < seen.get(nxt, 1e18):
                seen[nxt] = ndist
                queue.append((nxt, hops + 1, ndist))
    return False


def compute_borders(G_full, inside, poly):
    """
    Détecte les points d'entrée/sortie aux limites communales d'Aubervilliers en éliminant deux biais OSM :
      1. Effet « couture / zigzag » : une chaussée longeant la limite administrative (ex. RN2 Av. Jean Jaurès entre
         Aubervilliers et Pantin) coupait 3 fois la frontière et triplait le débit (~54 k). Un tampon métrique ±28 m
         (Lambert-93) + déduplication par corridor directionnel (< 260 m sur le même axe) garantit un seul comptage.
      2. Anneaux de giratoires / bretelles `(sans nom)` : héritage du nom de l'artère connectée afin que la chaussée
         entrante d'une porte (ex. Porte de la Villette) ne soit jamais perdue ni dissociée de sa chaussée sortante.
    """
    ids = list(G_full.nodes)
    if ids:
        poly_2154 = gpd.GeoSeries([poly], crs="EPSG:4326").to_crs(2154).iloc[0].buffer(0)
        inner_core = poly_2154.buffer(-BORDER_SEAM_BUFFER_M)
        outer_core_excl = poly_2154.buffer(BORDER_SEAM_BUFFER_M)
        pts_2154 = gpd.GeoSeries(
            [Point(G_full.nodes[n]["x"], G_full.nodes[n]["y"]) for n in ids], crs="EPSG:4326"
        ).to_crs(2154)
        xs_m = np.array([p.x for p in pts_2154])
        ys_m = np.array([p.y for p in pts_2154])
        deep_in = {
            n for n, ok in zip(ids, shapely.contains_xy(inner_core, xs_m, ys_m)) if ok
        } if not inner_core.is_empty else set(inside)
        in_outer_buf = {
            n for n, ok in zip(ids, shapely.contains_xy(outer_core_excl, xs_m, ys_m)) if ok
        }
        deep_out = set(ids) - in_outer_buf
        seam_band = (set(ids) - deep_in) - deep_out
    else:
        deep_in, deep_out, seam_band = set(inside), set(), set()

    cross = {}
    for u, v, k, d in G_full.edges(keys=True, data=True):
        if d.get("_ferragus_virtual_we"):
            continue
        iu, iv = (u in inside), (v in inside)
        if iu == iv:
            continue
        key = frozenset((u, v))
        rec = cross.setdefault(key, {"in": None, "out": None, "in_edges": [], "out_edges": [], "u_in": None, "u_out": None})
        if (not iu) and iv:
            # Entrée candidate : u (extérieur) -> v (intérieur)
            valid_seam = (
                _reaches_deep_zone(G_full, u, deep_out, seam_band, forward=False)
                and _reaches_deep_zone(G_full, v, deep_in, seam_band, forward=True)
            ) if seam_band else True
            if valid_seam:
                rec["in"] = rec["in"] or d
                rec["in_edges"].append((u, v, k))
                rec["u_in"] = (u, v)
        else:
            # Sortie candidate : u (intérieur) -> v (extérieur)
            valid_seam = (
                _reaches_deep_zone(G_full, u, deep_in, seam_band, forward=False)
                and _reaches_deep_zone(G_full, v, deep_out, seam_band, forward=True)
            ) if seam_band else True
            if valid_seam:
                rec["out"] = rec["out"] or d
                rec["out_edges"].append((u, v, k))
                rec["u_out"] = (u, v)

    raw_rows = []
    for key, rec in cross.items():
        if rec["in"] is None and rec["out"] is None:
            continue
        a, b = tuple(key)
        d = rec["in"] or rec["out"]
        geom = d.get("geometry")
        if geom is None:
            geom = LineString([(G_full.nodes[a]["x"], G_full.nodes[a]["y"]),
                               (G_full.nodes[b]["x"], G_full.nodes[b]["y"])])
        inter = geom.intersection(poly.boundary)
        if inter.is_empty:
            pt = geom.interpolate(0.5, normalized=True)
        elif inter.geom_type == "Point":
            pt = inter
        elif hasattr(inter, "geoms"):
            pt = list(inter.geoms)[0].centroid
        else:
            pt = inter.centroid

        uv_ref = rec["u_in"] or rec["u_out"] or (a, b)
        inferred_nom = _infer_border_edge_name(G_full, uv_ref[0], uv_ref[1], d)
        bidir = (rec["in"] is not None) and (rec["out"] is not None)
        raw_rows.append(dict(
            nom=inferred_nom,
            raw_nom=street_name(d) or "(sans nom)",
            type=main_type(d),
            lat=float(pt.y),
            lon=float(pt.x),
            geom=geom,
            entrant_est=est_vpj(rec["in"], bidir) if rec["in"] else 0,
            sortant_est=est_vpj(rec["out"], bidir) if rec["out"] else 0,
            entrant_mes=None,
            sortant_mes=None,
            source="estimation",
            in_edges=list(rec["in_edges"]),
            out_edges=list(rec["out_edges"]),
        ))

    # Pass 1 : déduplication des arêtes OSM parallèles / raccourcis partageant le même point de franchissement
    # (<= 12 m, même réseau A86/urbain, même type ou même nom) : on prend max() sur les estimations capacitaires
    # (évite de doubler Porte d'Aubervilliers 36k->72k, Bd de la Commanderie 24k->36k, Bd Anatole France 18k->36k)
    # tout en unissant in_edges/out_edges pour préserver l'intégralité du flux simulé qui bifurque en aval.
    coinc_rows = []
    for r in sorted(raw_rows, key=lambda x: -(x["entrant_est"] + x["sortant_est"])):
        r_a86 = _is_a86_border_row(r)
        r_norm = _norm_ascii(r["nom"])
        coinc_target = None
        for prev in coinc_rows:
            if _is_a86_border_row(prev) != r_a86:
                continue
            if haversine(prev["lat"], prev["lon"], r["lat"], r["lon"]) > 12.0:
                continue
            p_norm = _norm_ascii(prev["nom"])
            same_named = (r["nom"] != "(sans nom)" and prev["nom"] != "(sans nom)" and (
                r_norm == p_norm or r_norm in p_norm or p_norm in r_norm
            ))
            if prev["type"] == r["type"] or same_named:
                coinc_target = prev
                break
        if coinc_target is not None:
            coinc_target["entrant_est"] = max(coinc_target["entrant_est"], r["entrant_est"])
            coinc_target["sortant_est"] = max(coinc_target["sortant_est"], r["sortant_est"])
            for ek in r["in_edges"]:
                if ek not in coinc_target["in_edges"]:
                    coinc_target["in_edges"].append(ek)
            for ek in r["out_edges"]:
                if ek not in coinc_target["out_edges"]:
                    coinc_target["out_edges"].append(ek)
            if coinc_target["nom"] == "(sans nom)" and r["nom"] != "(sans nom)":
                coinc_target["nom"] = r["nom"]
            if (r["type"] in HIER and coinc_target["type"] in HIER
                    and HIER.index(r["type"]) < HIER.index(coinc_target["type"])):
                coinc_target["type"] = r["type"]
        else:
            coinc_rows.append(dict(r, in_edges=list(r["in_edges"]), out_edges=list(r["out_edges"])))

    # Pass 2 : déduplication anti-série sur un même axe unidirectionnel (<= 260 m, même sens unique)
    dedup_rows = []
    for r in sorted(coinc_rows, key=lambda x: -(x["entrant_est"] + x["sortant_est"])):
        is_oneway_dir = (r["entrant_est"] == 0) ^ (r["sortant_est"] == 0)
        dup_target = None
        if is_oneway_dir and r["nom"] != "(sans nom)":
            n_norm = _norm_ascii(r["nom"])
            for prev in dedup_rows:
                prev_oneway_same = (
                    (r["entrant_est"] == 0 and prev["entrant_est"] == 0 and prev["sortant_est"] > 0)
                    or (r["sortant_est"] == 0 and prev["sortant_est"] == 0 and prev["entrant_est"] > 0)
                )
                if (
                    prev_oneway_same
                    and _norm_ascii(prev["nom"]) == n_norm
                    and prev["type"] == r["type"]
                    and haversine(prev["lat"], prev["lon"], r["lat"], r["lon"]) <= 260.0
                ):
                    dup_target = prev
                    break
        if dup_target is not None:
            # Même chaussée unidirectionnelle recoupant la couture communale en série : garde le max capacitaire, pas la somme
            dup_target["entrant_est"] = max(dup_target["entrant_est"], r["entrant_est"])
            dup_target["sortant_est"] = max(dup_target["sortant_est"], r["sortant_est"])
            # Ne cumule pas deux fois les arêtes en série sur le même chemin afin de ne pas doubler le comptage simulé non plus
        else:
            dedup_rows.append(r)

    dedup_rows.sort(key=lambda r: -(r["entrant_est"] + r["sortant_est"]))
    for i, r in enumerate(dedup_rows, 1):
        r["porte_id"] = f"P{i:02d}"
    return dedup_rows


def _parse_fr_float(val):
    """Convertit un nombre potentiellement formaté à la française ('48,9142', '12 500', '~8 400') en float."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return np.nan
    if isinstance(val, (int, float, np.integer, np.floating)):
        f = float(val)
        return f if np.isfinite(f) else np.nan
    s = str(val).strip()
    if not s or s.lower() in ("nan", "none", "null", "na", "n/a", "-"):
        return np.nan
    s = s.lstrip("~≈").replace(" ", "").replace(" ", "").replace(" ", "")
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        f = float(s)
        return f if np.isfinite(f) else np.nan
    except ValueError:
        return np.nan


def apply_measured_counts(rows, path):
    """Importe les comptages réels aux frontières sans assimiler les estimations à des mesures.

    - Tolère les formats Excel FR (virgules décimales, espaces de milliers, séparateur ';' ou ',').
    - Apparie en priorité par `porte_id` (P01..Pnn) pour éviter toute collision entre bretelles voisines,
      puis par proximité géographique (<= 150 m).
    - Déduplique les valeurs identiques ; départage par `annee`/`date`/`periode` si disponible ; écarte et
      signale explicitement les séries contradictoires ou non numériques.
    """
    if not os.path.exists(path):
        return 0
    try:
        df = pd.read_csv(path, sep=None, engine="python", dtype=str, encoding="utf-8-sig")
    except Exception as exc:
        print(f"Import frontières ignoré ({os.path.basename(path)} : {type(exc).__name__}: {exc})")
        return 0
    df.columns = [str(c).strip().lower().lstrip("﻿") for c in df.columns]
    has_pid = "porte_id" in df.columns
    has_latlon = {"lat", "lon"}.issubset(df.columns)
    if not has_pid and not has_latlon:
        print(f"Import frontières ignoré : ni porte_id ni lat/lon présents dans {os.path.basename(path)}")
        return 0

    pid_to_idx = {str(r.get("porte_id", f"P{i+1:02d}")).strip().upper(): i for i, r in enumerate(rows)}
    date_cols = [c for c in ("date", "periode", "annee", "year", "campagne") if c in df.columns]

    candidates, labels = {}, {}
    parse_warnings = 0
    unmatched_warnings = 0

    for row_num, m in df.iterrows():
        vals = {}
        for src, dst in (("entrant_vpj", "entrant_mes"), ("sortant_vpj", "sortant_mes")):
            raw_v = m.get(src, None)
            if raw_v is not None and str(raw_v).strip() not in ("", "nan", "None", "null", "-"):
                f_v = _parse_fr_float(raw_v)
                if np.isfinite(f_v) and f_v >= 0:
                    vals[dst] = int(round(f_v))
                else:
                    parse_warnings += 1
        if not vals:
            continue

        j = None
        la = _parse_fr_float(m.get("lat")) if has_latlon else np.nan
        lo = _parse_fr_float(m.get("lon")) if has_latlon else np.nan
        if has_pid:
            pid_raw = str(m.get("porte_id", "") or "").strip().upper()
            if pid_raw in pid_to_idx:
                j_cand = pid_to_idx[pid_raw]
                if not (np.isfinite(la) and np.isfinite(lo)) or haversine(la, lo, rows[j_cand]["lat"], rows[j_cand]["lon"]) <= 350.0:
                    j = j_cand
        if j is None and np.isfinite(la) and np.isfinite(lo):
            distances = [haversine(la, lo, r["lat"], r["lon"]) for r in rows]
            if distances:
                j_min = int(np.argmin(distances))
                if distances[j_min] <= 150.0:
                    j = j_min
        if j is None:
            unmatched_warnings += 1
            continue

        period_tag = ""
        for dc in date_cols:
            dv = str(m.get(dc, "") or "").strip()
            if dv and dv.lower() not in ("nan", "none"):
                period_tag = dv
                break

        for dst, value in vals.items():
            candidates.setdefault((j, dst), []).append((period_tag, value))
        label = m.get("source", "comptage")
        if label is not None and str(label).strip() and str(label).strip().lower() not in ("nan", "none", "estimation"):
            labels.setdefault(j, set()).add(str(label).strip())

    accepted_points, ambiguous_details = set(), []
    for (j, dst), items in candidates.items():
        uniq_vals = sorted({v for _, v in items})
        if len(uniq_vals) == 1:
            rows[j][dst] = uniq_vals[0]
            accepted_points.add(j)
            continue
        # Plusieurs valeurs distinctes : tente un départage par période/année unique la plus récente
        dated = [(p, v) for p, v in items if p]
        if len(dated) == len(items):
            dated.sort(key=lambda pv: pv[0])
            top_p = dated[-1][0]
            top_vals = {v for p, v in dated if p == top_p}
            if len(top_vals) == 1:
                rows[j][dst] = next(iter(top_vals))
                accepted_points.add(j)
                continue
        sens_lbl = "entrant" if dst == "entrant_mes" else "sortant"
        ambiguous_details.append(f"{rows[j].get('porte_id', f'#{j+1}')} ({rows[j]['nom']}, {sens_lbl}: {uniq_vals})")

    for j in accepted_points:
        rows[j]["source"] = " + ".join(sorted(labels.get(j, {"comptage"})))
    if parse_warnings:
        print(f"Import frontières : {parse_warnings} cellule(s) entrant_vpj/sortant_vpj non numérique(s) ignorée(s) dans {os.path.basename(path)}.")
    if unmatched_warnings:
        print(f"Import frontières : {unmatched_warnings} ligne(s) mesurée(s) non rattachée(s) (>150 m ou coordonnées invalides).")
    if ambiguous_details:
        print(
            f"Import frontières : {len(ambiguous_details)} série(s) contradictoire(s) sans date/période ignorée(s) -> "
            + ", ".join(ambiguous_details[:6])
        )
    return len(accepted_points)


def calibrate_demand_scale(borders, default_scale=DEMAND_SCALE_H_DEFAULT):
    """
    Calibre progressivement `demand_scale_h` à partir du ratio (comptages réels / estimations OSM)
    sur les seules portes réellement mesurées, pondéré par leur part de couverture (`E_obs / (E_obs + 25 000)`).
    Évite toute discontinuité brutale lorsqu'une seule porte locale est renseignée, tout en convergeant
    vers le niveau réel dès que les grands axes frontières sont mesurés.
    """
    obs_vpj = 0.0
    est_on_obs_vpj = 0.0
    n_dir_obs = 0
    tot_est_vpj = 0.0
    for b in borders:
        w_type = 0.25 if b.get("type") == "motorway" else 1.0
        tot_est_vpj += w_type * float(b.get("entrant_est", 0) + b.get("sortant_est", 0))
        if b.get("entrant_mes") is not None:
            obs_vpj += float(b["entrant_mes"])
            est_on_obs_vpj += max(200.0, float(b.get("entrant_est") or 0))
            n_dir_obs += 1
        if b.get("sortant_mes") is not None:
            obs_vpj += float(b["sortant_mes"])
            est_on_obs_vpj += max(200.0, float(b.get("sortant_est") or 0))
            n_dir_obs += 1

    if n_dir_obs == 0 or est_on_obs_vpj <= 0:
        return float(default_scale), {
            "n_dir_obs": 0, "ratio_obs_est": 1.0, "coverage_pct": 0.0, "weight_cov": 0.0
        }

    ratio_raw = obs_vpj / est_on_obs_vpj
    ratio_clamped = min(3.0, max(0.30, ratio_raw))
    weight_cov = est_on_obs_vpj / (est_on_obs_vpj + 25000.0)
    cov_pct = min(100.0, 100.0 * est_on_obs_vpj / max(1.0, tot_est_vpj))
    eff_mult = 1.0 + weight_cov * (ratio_clamped - 1.0)
    scale_cal = round(float(max(25.0, min(180.0, float(default_scale) * eff_mult))), 2)
    return scale_cal, {
        "n_dir_obs": n_dir_obs,
        "ratio_obs_est": round(ratio_raw, 3),
        "coverage_pct": round(cov_pct, 1),
        "weight_cov": round(weight_cov, 3),
    }


def ensure_sections_cd93_csv(path):
    """Crée un gabarit documenté `comptages_sections_cd93.csv` avec la seule mesure officielle vérifiée RD 20 (oct. 2022)."""
    if os.path.exists(path):
        return
    content = (
        "# Sections de comptage routier observées (CD93 / Ville / OpenData) — séparateur ';'\n"
        "# role : auto (split automatique 2/3 calage vs 1/3 hold-out) | calage | validation (mis de côté hors calage)\n"
        "# Aucune estimation ne doit être saisie ici : uniquement des comptages réels observés.\n"
        "actif;section_id;nom_axe;lat;lon;tmja_vpj;debit_pointe_vh;bidirectionnel;annee;source;role\n"
        "1;CD93_RD20_2022;Avenue de la République (RD 20 station-service);48.90939;2.38642;11900;;1;2022;CD93 CR 25/03/2025 p.7 (oct. 2022 : 7050+4850);auto\n"
        "# Exemples de sections CD93 à décommenter dès que vous disposez des relevés officiels correspondants :\n"
        "# 0;CD93_RD27_LANDY;Rue du Landy (RD 27);48.9168;2.3735;;;;1;2024;CD93 comptage section;validation\n"
        "# 0;CD93_RD901_VHUGO;Avenue Victor Hugo (RD 901);48.9095;2.3788;;;;1;2024;CD93 comptage section;calage\n"
        "# 0;CD93_RN2_JJAURES;Avenue Jean Jaurès (RN 2 / D932);48.9085;2.3985;;;;1;2024;CD93 / DIRIF;validation\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def load_local_sections_cd93_csv(path):
    """Charge les sections de comptage réelles renseignées dans `comptages_sections_cd93.csv`."""
    ensure_sections_cd93_csv(path)
    out = []
    with open(path, "r", encoding="utf-8-sig") as f:
        lines = [ln.strip() for ln in f if ln.strip() and not ln.strip().startswith("#")]
    if len(lines) <= 1:
        return out
    df_s = pd.read_csv(io.StringIO("\n".join(lines)), sep=";", dtype=str)
    df_s.columns = [c.strip().lower() for c in df_s.columns]
    for idx, r in df_s.iterrows():
        if str(r.get("actif", "1")).strip().lower() in ("0", "false", "non", "no", "off"):
            continue
        la = _parse_fr_float(r.get("lat"))
        lo = _parse_fr_float(r.get("lon"))
        tmja = _parse_fr_float(r.get("tmja_vpj"))
        q_pk = _parse_fr_float(r.get("debit_pointe_vh"))
        if not (np.isfinite(la) and np.isfinite(lo)):
            continue
        if not (np.isfinite(tmja) and tmja > 100.0) and not (np.isfinite(q_pk) and q_pk > 20.0):
            continue
        if not (np.isfinite(tmja) and tmja > 100.0):
            tmja = float(q_pk) / K_PEAK_TO_DAILY
        role_raw = str(r.get("role", "auto") or "auto").strip().lower()
        if role_raw not in ("auto", "calage", "validation", "holdout"):
            role_raw = "auto"
        if role_raw == "holdout":
            role_raw = "validation"
        bidir_flag = str(r.get("bidirectionnel", "1")).strip().lower() not in ("0", "false", "non", "no")
        out.append({
            "section_id": str(r.get("section_id") or f"SEC_{idx+1:02d}").strip(),
            "nom_axe": str(r.get("nom_axe") or "Section observée").strip(),
            "lat": float(la),
            "lon": float(lo),
            "tmja_vpj": int(round(float(tmja))),
            "debit_pointe_vh": round(float(q_pk), 1) if (np.isfinite(q_pk) and q_pk > 0) else None,
            "bidirectionnel": bool(bidir_flag),
            "annee": str(r.get("annee") or "").strip(),
            "source": str(r.get("source") or "comptage local").strip(),
            "role": role_raw,
        })
    return out


def fetch_public_section_counts(poly, refresh=False):
    """
    Télécharge les comptages routiers publics géolocalisés autour d'Aubervilliers (cache disque TTL 30 j) :
      1. Portail OpenData du Département de la Seine-Saint-Denis (`data.seinesaintdenis.fr`, recherche catalogue `trafic`/`comptage`) ;
      2. Capteurs permanents OpenData Ville de Paris (`opendata.paris.fr`, `comptages-routiers-permanents`) sur les portes Sud
         incluses dans le graphe routier (hors Boulevard Périphérique).
    Ne génère jamais de valeurs synthétiques en cas d'indisponibilité réseau.
    """
    minx, miny, maxx, maxy = poly.bounds
    cur_bbox = [round(float(x), 4) for x in (minx, miny, maxx, maxy)]
    cached_rows, cached_age_j, same_bbox = None, None, False
    if os.path.exists(SECTIONS_CACHE_JSON):
        try:
            with open(SECTIONS_CACHE_JSON, "r", encoding="utf-8") as f:
                c_obj = json.load(f)
            cached_age_j = max(0.0, (time.time() - float(c_obj.get("_ts", 0.0))) / 86400.0)
            cached_rows = c_obj.get("sections", [])
            same_bbox = (c_obj.get("bbox") == cur_bbox)
        except Exception:
            cached_rows = None
    if (not refresh) and cached_rows is not None and cached_age_j is not None and cached_age_j <= 30.0 and same_bbox:
        if cached_rows:
            print(f"  [INFO] Comptages publics OpenData (CD93/Paris) : {len(cached_rows)} section(s) lues depuis le cache ({cached_age_j:.0f} j).")
        return list(cached_rows)

    fetched = []
    net_ok = False
    # 1) Tentative API OpenDataSoft CD93 (data.seinesaintdenis.fr — ODSQL v2.1 valide sur `title`)
    try:
        r_cat = requests.get(
            "https://data.seinesaintdenis.fr/api/explore/v2.1/catalog/datasets",
            params={"where": 'search(title, "trafic") OR search(title, "comptage") OR search(title, "circulation") OR search(title, "routier")', "limit": 20},
            headers=HTTP_HEADERS,
            timeout=12,
        )
        if r_cat.ok:
            net_ok = True
            for ds in (r_cat.json().get("results") or []):
                ds_id = str(ds.get("dataset_id") or "")
                if not any(k in ds_id.lower() for k in ("trafic", "comptage", "tmja", "routier", "circulation")):
                    continue
                if any(k in ds_id.lower() for k in ("velo", "cycl", "pieton", "accident")):
                    continue
                r_rec = requests.get(
                    f"https://data.seinesaintdenis.fr/api/explore/v2.1/catalog/datasets/{ds_id}/records",
                    params={"limit": 100},
                    headers=HTTP_HEADERS,
                    timeout=12,
                )
                if not r_rec.ok:
                    continue
                for rec in (r_rec.json().get("results") or []):
                    gp = rec.get("geo_point_2d") or {}
                    if isinstance(gp, dict) and "lat" in gp and "lon" in gp:
                        la, lo = float(gp["lat"]), float(gp["lon"])
                    else:
                        continue
                    if not (miny - 0.005 <= la <= maxy + 0.006 and minx - 0.006 <= lo <= maxx + 0.006):
                        continue
                    tmja_v = None
                    for k_f, v_f in rec.items():
                        kl = str(k_f).lower()
                        if any(t in kl for t in ("tmja", "mja", "trafic", "vpj", "debit_jour", "veh_j")) and isinstance(v_f, (int, float)):
                            if 300 <= float(v_f) <= 180000:
                                tmja_v = int(round(float(v_f)))
                                break
                    if not tmja_v:
                        continue
                    nm = str(rec.get("nom") or rec.get("axe") or rec.get("voie") or rec.get("rd") or rec.get("route") or ds_id).strip()
                    fetched.append({
                        "section_id": f"CD93_{len(fetched)+1:02d}",
                        "nom_axe": nm,
                        "lat": la,
                        "lon": lo,
                        "tmja_vpj": tmja_v,
                        "debit_pointe_vh": None,
                        "bidirectionnel": True,
                        "annee": str(rec.get("annee") or rec.get("date") or "")[:4],
                        "source": f"OpenData CD93 ({ds_id})",
                        "role": "auto",
                    })
        else:
            print(f"  [WARN] Catalogue OpenData CD93 HTTP {r_cat.status_code}.")
    except Exception as exc_cd:
        print(f"  [WARN] OpenData CD93 indisponible ({type(exc_cd).__name__}: {exc_cd}).")

    # 2) Tentative API OpenData Ville de Paris (capteurs permanents aux portes Sud, hors Boulevard Périphérique)
    # v56 : ODSQL v2.1 interdit `min(geo_point_2d)` dans un `group_by` -> requête agrégée puis lecture coordonnée par `iu_ac`,
    # filtrage `PI_`/`PE_`/`BP_` (Périphérique) et conservation d'arcs directionnels (`bidirectionnel=False`) en dédoublonnant
    # les capteurs consécutifs identiques en série (ex. Av_Pte_Aubervilliers 1727/1728).
    try:
        where_paris = (
            f"in_bbox(geo_point_2d, {miny - 0.0042:.5f}, {minx - 0.0025:.5f}, {miny + 0.0025:.5f}, {maxx + 0.0025:.5f}) "
            "AND q > 20"
        )
        r_par = requests.get(
            "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/comptages-routiers-permanents/records",
            params={
                "select": "iu_ac,libelle,avg(q) as q_moy,count(q) as n_obs",
                "where": where_paris,
                "group_by": "iu_ac,libelle",
                "limit": 100,
            },
            headers=HTTP_HEADERS,
            timeout=15,
        )
        if r_par.ok:
            net_ok = True
            kept_paris = []
            for rec in (r_par.json().get("results") or []):
                ac = str(rec.get("iu_ac") or "").strip()
                lib = str(rec.get("libelle") or "").strip()
                lib_n = _norm_ascii(lib)
                if not ac or not lib:
                    continue
                if (
                    "peripherique" in lib_n or "bretelle" in lib_n
                    or lib_n.startswith(("pe_", "pi_", "bp_", "pe ", "pi ", "bp "))
                ):
                    continue
                q_m = _parse_fr_float(rec.get("q_moy"))
                n_obs = int(rec.get("n_obs") or 0)
                if not (np.isfinite(q_m) and q_m >= 60.0 and n_obs >= 1000):
                    continue
                r_geo = requests.get(
                    "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/comptages-routiers-permanents/records",
                    params={
                        "select": "geo_point_2d,libelle_nd_amont,libelle_nd_aval",
                        "where": f"iu_ac = '{ac}'",
                        "limit": 1,
                    },
                    headers=HTTP_HEADERS,
                    timeout=10,
                )
                if not r_geo.ok:
                    continue
                g_rows = r_geo.json().get("results") or []
                if not g_rows:
                    continue
                gp = g_rows[0].get("geo_point_2d") or {}
                if not (isinstance(gp, dict) and "lat" in gp and "lon" in gp):
                    continue
                la, lo = float(gp["lat"]), float(gp["lon"])
                amont = str(g_rows[0].get("libelle_nd_amont") or "").strip()
                aval = str(g_rows[0].get("libelle_nd_aval") or "").strip()
                # Déduplication des capteurs en série de même libellé et quasi même débit moyen (< 10 %, <= 220 m)
                is_series_dup = False
                for prev in kept_paris:
                    if (
                        prev["lib_n"] == lib_n
                        and haversine(la, lo, prev["lat"], prev["lon"]) <= 220.0
                        and abs(float(q_m) - prev["q_m"]) / max(1.0, prev["q_m"]) <= 0.08
                    ):
                        # Vérifie si chaîné (amont == aval du précédent ou inversement)
                        if (amont and prev["aval"] and amont == prev["aval"]) or (aval and prev["amont"] and aval == prev["amont"]):
                            is_series_dup = True
                            break
                if is_series_dup:
                    continue
                kept_paris.append({
                    "ac": ac, "lib": lib.replace("_", " "), "lib_n": lib_n,
                    "lat": la, "lon": lo, "q_m": float(q_m), "n_obs": n_obs,
                    "amont": amont, "aval": aval,
                })
            for item in kept_paris:
                tmja_est_obs = int(round(item["q_m"] * 24.0))
                if 800 <= tmja_est_obs <= 90000:
                    dir_lbl = f" ({item['amont']} -> {item['aval']})" if (item["amont"] and item["aval"]) else ""
                    fetched.append({
                        "section_id": f"PARIS_{item['ac']}",
                        "nom_axe": f"{item['lib']}{dir_lbl}",
                        "lat": item["lat"],
                        "lon": item["lon"],
                        "tmja_vpj": tmja_est_obs,
                        "debit_pointe_vh": None,
                        "bidirectionnel": False,
                        "annee": "perm.",
                        "source": f"OpenData Paris (arc {item['ac']}, n={item['n_obs']} h)",
                        "role": "auto",
                    })
        else:
            print(f"  [WARN] OpenData Paris comptages HTTP {r_par.status_code}.")
    except Exception as exc_pa:
        print(f"  [WARN] OpenData Paris indisponible ({type(exc_pa).__name__}: {exc_pa}).")

    if net_ok:
        try:
            with open(SECTIONS_CACHE_JSON, "w", encoding="utf-8") as f:
                json.dump({"_ts": time.time(), "bbox": cur_bbox, "sections": fetched}, f, ensure_ascii=False)
        except Exception:
            pass
        if fetched:
            print(f"  [INFO] Comptages publics téléchargés (CD93 / OpenData Paris) : {len(fetched)} section(s) observée(s).")
        return fetched
    if cached_rows:
        print(f"  [WARN] API comptages hors-ligne : repli sur cache disque ({len(cached_rows)} section(s)).")
        return list(cached_rows)
    return []


def collect_and_snap_section_counts(G_full, G0, poly, borders, rep_info=None, refresh=False, rd20_holdout=False, stations=None):
    """
    Fusionne les sections observées (CSV local CD93 + API publiques + portes frontières mesurées hors A86),
    les rattache aux tronçons OSM du graphe (y compris chaussées jumelles séparées <= 42 m) et sépare
    strictement le jeu de CALAGE et le jeu de VALIDATION INDÉPENDANTE (hold-out).
    """
    raw_secs = load_local_sections_cd93_csv(SECTIONS_CD93_CSV)
    for s_r in raw_secs:
        if s_r["section_id"] == "CD93_RD20_2022" and haversine(s_r["lat"], s_r["lon"], 48.9090, 2.3893) < 5.0:
            s_r["lat"], s_r["lon"] = RD20_STATION   # ancienne position erronée (rue Paul Bert)
    # Garantit toujours la présence de l'ancre officielle vérifiée RD 20 oct. 2022 si l'utilisateur a vidé le fichier
    if not any("republique" in _norm_ascii(s["nom_axe"]) or s["section_id"] == "CD93_RD20_2022" for s in raw_secs):
        raw_secs.insert(0, {
            "section_id": "CD93_RD20_2022",
            "nom_axe": "Avenue de la République (RD 20 station-service)",
            "lat": RD20_STATION[0],
            "lon": RD20_STATION[1],
            "tmja_vpj": int(RD20_COMPTAGE_2022["total_vpj"]),
            "debit_pointe_vh": None,
            "bidirectionnel": True,
            "annee": "2022",
            "source": "CD93 CR 25/03/2025 p.7 (oct. 2022)",
            "role": "auto",
        })

    # v57 : les comptages publics (État, Paris) arrivent par `stations`, déjà rattachés dans leur sens de circulation

    # Ajoute les portes frontières urbaines réellement mesurées (hors estimations et hors autoroute A86)
    for gb in _merge_borders(borders, dist_threshold_m=BORDER_CORRIDOR_MERGE_M):
        if _is_a86_border_row(gb) or gb.get("source", "estimation") == "estimation":
            continue
        em, sm = gb.get("entrant_mes"), gb.get("sortant_mes")
        if em is None and sm is None:
            continue
        tmja_b = int((em or 0) + (sm or 0))
        if tmja_b < 300:
            continue
        if all(haversine(gb["lat"], gb["lon"], ex["lat"], ex["lon"]) > 110.0 for ex in raw_secs):
            raw_secs.append({
                "section_id": f"PORTE_{gb.get('porte_id', 'MES')}",
                "nom_axe": gb["nom"],
                "lat": float(gb["lat"]),
                "lon": float(gb["lon"]),
                "tmja_vpj": tmja_b,
                "debit_pointe_vh": None,
                "bidirectionnel": (em is not None and sm is not None),
                "annee": "",
                "source": f"Comptage frontière ({gb['source']})",
                "role": "auto",
            })

    # Prépare l'index spatial léger des arêtes routières non-autoroutières de G_full
    cand_edges = []
    for u, v, k, d in G_full.edges(keys=True, data=True):
        if d.get("_ferragus_virtual_we") or ("motorway" in hw_types(d)):
            continue
        la_u, lo_u = float(G_full.nodes[u]["y"]), float(G_full.nodes[u]["x"])
        la_v, lo_v = float(G_full.nodes[v]["y"]), float(G_full.nodes[v]["x"])
        la_m, lo_m = 0.5 * (la_u + la_v), 0.5 * (lo_u + lo_v)
        dx_m = (lo_v - lo_u) * 111320.0 * 0.657
        dy_m = (la_v - la_u) * 111320.0
        ln_m = max(1.0, math.hypot(dx_m, dy_m))
        cand_edges.append({
            "ek": (u, v, k), "u": u, "v": v, "lat": la_m, "lon": lo_m,
            "ux": dx_m / ln_m, "uy": dy_m / ln_m, "len_m": float(d.get("length", ln_m)),
            "nom": street_name(d), "nom_n": _norm_ascii(street_name(d)), "hwy": main_type(d),
            "geom": d.get("geometry") or LineString([(lo_u, la_u), (lo_v, la_v)]),
        })

    rep_keep_s = set((rep_info or {}).get("keep", ()))
    rep_forb_s = set((rep_info or {}).get("forbid", ()))
    snapped = []
    for sec in raw_secs:
        is_rd20_sec = (sec["section_id"] == "CD93_RD20_2022") or (
            is_aubervilliers_republique_name(sec["nom_axe"]) and (rep_keep_s or rep_forb_s)
        )
        if is_rd20_sec and (rep_keep_s or rep_forb_s):
            geoms_rd = [
                ce["geom"] for ce in cand_edges
                if ce["ek"] in rep_keep_s and haversine(sec["lat"], sec["lon"], ce["lat"], ce["lon"]) <= 350.0
            ]
            snapped.append({
                **sec,
                "use_rep_axis": True,
                "edges_fwd": sorted(rep_keep_s),
                "edges_rev": sorted(rep_forb_s),
                "snapped_name": "Avenue de la République (RD 20)",
                "snap_dist_m": 0.0,
                "geoms": geoms_rd[:6],
                # v57 : un comptage est un point ; on compare aux seuls tronçons situés à la station, pas à la moyenne de l'axe
                "pt_fwd": _plus_proches57(cand_edges, rep_keep_s, sec), "pt_rev": _plus_proches57(cand_edges, rep_forb_s, sec),
            })
            continue

        sec_tokens = [t for t in re.split(r"[^a-z0-9]+", _norm_ascii(sec["nom_axe"])) if len(t) >= 4 and t not in ("avenue", "boulevard", "route", "quai", "place", "porte", "station", "service")]
        best_ce, best_score, best_dist = None, 1e18, 1e18
        for ce in cand_edges:
            if abs(ce["lat"] - sec["lat"]) > 0.0016 or abs(ce["lon"] - sec["lon"]) > 0.0024:
                continue
            d_m = haversine(sec["lat"], sec["lon"], ce["lat"], ce["lon"])
            if d_m > 115.0:
                continue
            name_hit = bool(sec_tokens and any(tok in ce["nom_n"] for tok in sec_tokens))
            rank_pen = 0.0 if ce["hwy"] in ("trunk", "primary", "secondary", "tertiary") else 22.0
            sc_val = d_m + (0.0 if name_hit else 42.0) + rank_pen
            if sc_val < best_score:
                best_score, best_ce, best_dist = sc_val, ce, d_m
        if best_ce is None:
            continue

        e_fwd = [best_ce["ek"]]
        e_rev = []
        geoms_s = [best_ce["geom"]]
        if sec.get("bidirectionnel", True):
            u0, v0, _ = best_ce["ek"]
            if G_full.has_edge(v0, u0):
                k_r = next(iter(G_full[v0][u0]))
                e_rev.append((v0, u0, k_r))
            else:
                # Recherche d'une chaussée jumelle opposée à <= 42 m (boulevards à terre-plein central)
                best_opp, best_opp_d = None, 42.0
                for ce2 in cand_edges:
                    if ce2["ek"] == best_ce["ek"]:
                        continue
                    dot_dir = best_ce["ux"] * ce2["ux"] + best_ce["uy"] * ce2["uy"]
                    if dot_dir > -0.45:
                        continue
                    d_opp = haversine(best_ce["lat"], best_ce["lon"], ce2["lat"], ce2["lon"])
                    same_nm = bool(best_ce["nom_n"] and ce2["nom_n"] == best_ce["nom_n"])
                    if d_opp <= best_opp_d and (same_nm or ce2["hwy"] == best_ce["hwy"]):
                        best_opp, best_opp_d = ce2, d_opp
                if best_opp is not None:
                    e_rev.append(best_opp["ek"])
                    geoms_s.append(best_opp["geom"])

        snapped.append({
            **sec,
            "use_rep_axis": False,
            "edges_fwd": e_fwd,
            "edges_rev": e_rev,
            "snapped_name": best_ce["nom"] or sec["nom_axe"],
            "snap_dist_m": round(float(best_dist), 1),
            "geoms": geoms_s,
        })

    # Split déterministe Calage (Train) vs Validation indépendante (Hold-out)
    auto_indices = []
    for idx_s, s_it in enumerate(snapped):
        if rd20_holdout and s_it.get("use_rep_axis"):
            s_it["assigned_role"] = "validation"
        elif s_it["role"] in ("calage", "validation"):
            s_it["assigned_role"] = s_it["role"]
        else:
            auto_indices.append(idx_s)

    auto_sorted = sorted(auto_indices, key=lambda i: (-snapped[i]["tmja_vpj"], snapped[i]["section_id"]))
    n_auto = len(auto_sorted)
    if n_auto == 1:
        has_explicit_val = any(s.get("assigned_role") == "validation" for s in snapped)
        snapped[auto_sorted[0]]["assigned_role"] = "calage"
    elif n_auto == 2:
        snapped[auto_sorted[0]]["assigned_role"] = "calage"
        snapped[auto_sorted[1]]["assigned_role"] = "validation"
    elif n_auto >= 3:
        for rank_i, pos_i in enumerate(auto_sorted):
            # 1 section sur 3 mise de côté en validation hold-out (jamais vue par le calage)
            snapped[pos_i]["assigned_role"] = "validation" if (rank_i % 3 == 1) else "calage"

    for s_it in snapped:
        s_it.setdefault("fiab", "vert")
    snapped.extend(stations_vers_sections(stations or []))
    return snapped


def eval_section_flow_vpj(sec, ev_res, G_full, demand_scale_h, is_peak=True, k_pk_to_daily=K_PEAK_TO_DAILY):
    """Calcule (q_sim_h, sim_vpj, geh) d'une section rattachée à partir des débits d'arêtes d'un `evaluate()`."""
    mult_h = (PEAK_DEMAND_FACTOR if is_peak else OFFPEAK_DEMAND_FACTOR) * float(demand_scale_h)
    ue = (ev_res or {}).get("usage_edges") or {}
    if sec.get("use_rep_axis") and not sec.get("pt_fwd") and (ev_res is not None) and ("republique_flow" in ev_res):
        q_sim_h = float(ev_res.get("republique_flow", 0.0)) * mult_h
    else:
        def _dir_flow_h(edge_keys):
            if not edge_keys:
                return 0.0
            num, den = 0.0, 0.0
            for (u, v, k) in edge_keys:
                ln_e = float(G_full[u][v][k].get("length", 50.0)) if G_full.has_edge(u, v, k) else 50.0
                num += float(ue.get((u, v, k), 0.0)) * mult_h * ln_e
                den += ln_e
            return (num / den) if den > 0 else 0.0

        q_sim_h = _dir_flow_h(sec.get("pt_fwd") or sec.get("edges_fwd", ()))
        if sec.get("bidirectionnel", True):
            q_sim_h += _dir_flow_h(sec.get("pt_rev") or sec.get("edges_rev", ()))

    sim_vpj = q_sim_h / max(1e-4, float(k_pk_to_daily))
    obs_pk_h = float(sec["debit_pointe_vh"]) if sec.get("debit_pointe_vh") else (float(sec["tmja_vpj"]) * float(k_pk_to_daily))
    geh = math.sqrt(2.0 * (q_sim_h - obs_pk_h) ** 2 / max(1.0, q_sim_h + obs_pk_h))
    return round(q_sim_h, 1), int(round(sim_vpj)), round(geh, 2)


def calibrate_transit_units_multipoint(G0, G_full, inside, pairs_by_cat, rep_info, demand_scale_h,
                                       snapped_sections, pair_l15_aff=None, pair_rep_aff=None,
                                       pair_pend_cos=None, pair_edp_s0=None):
    """
    Calibre `TRANSIT_EQUIV_UNITS` par moindres carrés pondérés régularisés sur les SEULES sections `assigned_role == 'calage'`
    en soustrayant le socle local INSEE « tous motifs » (`LOCAL_REF_EQUIV_UNITS`), sans jamais consulter les sections `validation`.
    """
    prior_u = float(TRANSIT_EQUIV_UNITS_PRIOR)
    cal_secs = [s for s in (snapped_sections or []) if s.get("assigned_role") == "calage"]
    val_secs = [s for s in (snapped_sections or []) if s.get("assigned_role") == "validation"]

    pairs_loc_only = WeightedPairsDict(
        {
            "transit_pur": [],
            "echange_sortant": pairs_by_cat.get("echange_sortant", []),
            "echange_entrant": pairs_by_cat.get("echange_entrant", []),
            "interne": pairs_by_cat.get("interne", []),
        },
        weights=getattr(pairs_by_cat, "weights", None),
    )
    ev_loc = evaluate(
        G0, pairs_loc_only, peak_hour=True, G_route=G_full, inside_nodes=inside,
        modal_shift_by_cat={}, hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT,
        demand_scale_h=demand_scale_h, iters_override=20,
        ligne_15=False, pair_l15_aff=pair_l15_aff,
        republique_ow=False, republique_parvis=False, rep_info=rep_info, pair_rep_aff=pair_rep_aff,
        period_mode="peak", pair_pend_cos=pair_pend_cos,
        pair_edp_pull=pair_edp_s0, rep_dt_bus_rel=0.0, evap_rate=0.0, transit_units=0.0,
    )
    if not cal_secs:
        return prior_u, {
            "mode": f"a priori non calé ({prior_u:.1f} u., 0 section de calage / {len(val_secs)} en hold-out)",
            "short": f"a priori {prior_u:.0f} u. (hold-out pur)",
            "n_cal": 0,
            "n_holdout": len(val_secs),
            "rd20_in_cal": False,
            "u_raw": None,
            "u_cal_wls": None,
            "bounded": False,
            "non_identifie": False,
            "ev_loc_only": ev_loc,
        }

    ev_prior = evaluate(
        G0, pairs_by_cat, peak_hour=True, G_route=G_full, inside_nodes=inside,
        modal_shift_by_cat={}, hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT,
        demand_scale_h=demand_scale_h, iters_override=20,
        ligne_15=False, pair_l15_aff=pair_l15_aff,
        republique_ow=False, republique_parvis=False, rep_info=rep_info, pair_rep_aff=pair_rep_aff,
        period_mode="peak", pair_pend_cos=pair_pend_cos,
        pair_edp_pull=pair_edp_s0, rep_dt_bus_rel=0.0, evap_rate=0.0, transit_units=prior_u,
    )

    num_wls, den_wls, usable = 0.0, 0.0, 0
    for sec in cal_secs:
        _, vpj_loc, _ = eval_section_flow_vpj(sec, ev_loc, G_full, demand_scale_h, is_peak=True)
        _, vpj_pri, _ = eval_section_flow_vpj(sec, ev_prior, G_full, demand_scale_h, is_peak=True)
        sec["vpj_loc_insee"] = vpj_loc
        dvpj = float(vpj_pri - vpj_loc)
        if vpj_pri <= 400 or dvpj <= 200.0:
            continue
        alpha_s = dvpj / prior_u
        res_obs = max(0.0, float(sec["tmja_vpj"]) - float(vpj_loc))
        w_s = 1.0 / max(3000.0, float(sec["tmja_vpj"]))
        num_wls += w_s * alpha_s * res_obs
        den_wls += w_s * (alpha_s ** 2)
        usable += 1

    if usable == 0 or den_wls <= 1e-12:
        return prior_u, {
            "mode": f"a priori nominal ({prior_u:.1f} u., sensibilité sections insuffisante)",
            "short": f"a priori {prior_u:.0f} u.",
            "n_cal": len(cal_secs),
            "n_holdout": len(val_secs),
            "rd20_in_cal": any(s.get("use_rep_axis") for s in cal_secs),
            "u_raw": None,
            "u_cal_wls": None,
            "bounded": False,
            "non_identifie": False,
            "ev_loc_only": ev_loc,
        }

    # Régularisation bayésienne décroissante avec le nombre de points de calage (0,35 à 1 point -> 0,12 à >=4 points)
    prior_share = 0.35 / math.sqrt(float(usable))
    reg_lam = den_wls * (prior_share / max(0.05, 1.0 - prior_share))
    u_raw = (num_wls + reg_lam * prior_u) / (den_wls + reg_lam)
    u_cal = round(float(min(CAL_U_MAX, max(CAL_U_MIN, u_raw))), 2)
    # v52 : une extrapolation qui bute sur les bornes signifie que les données disponibles n'identifient PAS le
    # volume de transit (sensibilité du réseau vs comptage insuffisante) — le nominal WLS n'est alors pas défendable.
    bounded = bool(u_raw > CAL_U_MAX * 1.02 or u_raw < CAL_U_MIN * 0.98)
    rd20_in_cal = any(s.get("use_rep_axis") for s in cal_secs)
    _suffix = (
        f" ; BUTÉE : extrapolation brute = {u_raw:.0f} u. hors bornes [{CAL_U_MIN:.0f} ; {CAL_U_MAX:.0f}] -> NON IDENTIFIÉ"
        if bounded else ""
    )
    return u_cal, {
        "mode": (
            f"calibré sur {usable} section(s) observée(s) [socle local tous-motifs {LOCAL_REF_EQUIV_UNITS:.1f} u. soustrait ; "
            f"{len(val_secs)} section(s) mise(s) de côté en hold-out]{_suffix}"
        ),
        "short": (f"NON IDENTIFIÉ (WLS brut {u_raw:.0f} u. hors bornes)" if bounded
                  else f"calibré ({usable} sect. calage, {len(val_secs)} hold-out)"),
        "n_cal": usable,
        "n_holdout": len(val_secs),
        "rd20_in_cal": rd20_in_cal,
        "u_raw": round(float(u_raw), 1),
        "u_cal_wls": u_cal,
        "bounded": bounded,
        "non_identifie": bounded,
        "ev_loc_only": ev_loc,
    }


def evaluate_and_export_section_validation(path_csv, snapped_sections, base_pk_ev, ev_loc_only, G_full, demand_scale_h):
    """Évalue l'écart simulé vs observé sur chaque section (calage vs hold-out indépendant) et exporte `validation_comptages_sections.csv`."""
    rows_sec = []
    cal_errs, val_errs, val_gehs, cal_gehs = [], [], [], []
    for sec in (snapped_sections or []):
        q_sim_h, sim_vpj, geh = eval_section_flow_vpj(sec, base_pk_ev, G_full, demand_scale_h, is_peak=True)
        _, loc_vpj, _ = eval_section_flow_vpj(sec, ev_loc_only, G_full, demand_scale_h, is_peak=True) if ev_loc_only else (0.0, 0, 0.0)
        obs_vpj = max(1, int(sec["tmja_vpj"]))
        err_pct = round(100.0 * (float(sim_vpj) / float(obs_vpj) - 1.0), 1)
        loc_share_axis = round(100.0 * min(1.0, float(loc_vpj) / max(1.0, float(sim_vpj))), 1) if sim_vpj > 0 else 0.0
        role_assigned = sec.get("assigned_role", "calage")
        sec.update({
            "sim_pk_vh": q_sim_h,
            "sim_vpj": sim_vpj,
            "loc_vpj": loc_vpj,
            "loc_share_pct": loc_share_axis,
            "err_pct": err_pct,
            "geh": geh,
        })
        if role_assigned == "validation":
            val_errs.append(abs(err_pct))
            val_gehs.append(geh)
        else:
            cal_errs.append(abs(err_pct))
            cal_gehs.append(geh)
        rows_sec.append({
            "section_id": sec["section_id"],
            "role": "VALIDATION_HOLDOUT" if role_assigned == "validation" else "CALAGE",
            "fiabilite": sec.get("fiab", ""),
            "nom_axe": sec["nom_axe"],
            "troncon_osm": sec.get("snapped_name", ""),
            "distance_rattachement_m": sec.get("snap_dist_m", 0.0),
            "annee": sec.get("annee", ""),
            "source": sec.get("source", ""),
            "tmja_observe_vpj": obs_vpj,
            "equiv_journalier_simule_s0_vpj": sim_vpj,
            "dont_socle_local_tous_motifs_vpj": loc_vpj,
            "part_locale_sur_axe_pct": loc_share_axis,
            "debit_simule_pointe_s0_vh": q_sim_h,
            "ecart_relatif_pct": err_pct,
            "indice_geh_pointe": geh,
        })
    pd.DataFrame(rows_sec).to_csv(path_csv, index=False, sep=";", encoding="utf-8-sig")
    return {
        "n_total": len(rows_sec),
        "n_cal": len(cal_errs),
        "n_holdout": len(val_errs),
        "cal_mdape_pct": round(float(np.median(cal_errs)), 1) if cal_errs else None,
        "calage_geh_max": round(float(max(cal_gehs)), 2) if cal_gehs else None,
        "calage_err_mean_pct": round(float(np.mean(cal_errs)), 1) if cal_errs else None,
        "holdout_mdape_pct": round(float(np.median(val_errs)), 1) if val_errs else None,
        "holdout_mean_geh": round(float(np.mean(val_gehs)), 2) if val_gehs else None,
        "holdout_geh_ok_share": round(float(np.mean([1.0 if g <= 7.5 else 0.0 for g in val_gehs])), 3) if val_gehs else 0.0,
    }


def diagnostic_axe_republique(path_csv, G_full, base_pk_ev, ev_loc_ev, rep_dirs, demand_scale_h,
                              transit_units, pairs_by_cat, obs_vpj=None):
    """v52 : diagnostic structurel de l'axe RD 20 (Avenue de la République) — modèle vs SRC-18.

    `rep_dirs` = {"sens1": [(u,v,k)...], "sens2": [(u,v,k)...]} — les deux chaussées de l'axe.
    Le débit retenu est un COMPTAGE DE COUPE : moyenne des débits d'arêtes pondérée par leur longueur, par direction
    (même sémantique qu'`eval_section_flow_vpj`), sommée sur les deux sens — et non la somme brute des arêtes, qui
    cumulerait chaque véhicule autant de fois qu'il parcourt d'arêtes de l'axe.
    Décompose le flux simulé S0 pointe en part locale (évaluation du socle tous-motifs sans transit) et part transit
    (différence), confronte la coupe au comptage CD93 d'octobre 2022 (11 900 véh/j, GEH), mesure la sensibilité du
    flux de l'axe au volume de transit (véh/j par unité) et la part des paires OD dont l'itinéraire S0 (travel_time)
    emprunte l'axe. Objectif : expliquer un écart structurel AVANT tout recalage — cela distingue un déficit de
    demande (trop peu de paires dirigées via l'axe) d'un déficit d'attractivité (capacités/vitesses OSM).
    """
    mult_h = PEAK_DEMAND_FACTOR * float(demand_scale_h)
    ue_tot = (base_pk_ev or {}).get("usage_edges") or {}
    ue_loc = (ev_loc_ev or {}).get("usage_edges") or {}
    dirs_in = rep_dirs if isinstance(rep_dirs, dict) else {"sens1": list(rep_dirs or ()), "sens2": []}
    rep_set = set()
    for _d in dirs_in.values():
        rep_set.update(_d or ())

    def _dir_flow_h(edge_keys, ue):
        """Débit de coupe d'une direction : moyenne pondérée par la longueur des débits d'arêtes (véh/h)."""
        num = den = 0.0
        for (u_e, v_e, k_e) in (edge_keys or ()):
            if not G_full.has_edge(u_e, v_e, k_e):
                continue
            ln_e = float(G_full[u_e][v_e][k_e].get("length", 50.0))
            num += float(ue.get((u_e, v_e, k_e), 0.0)) * mult_h * ln_e
            den += ln_e
        return (num / den) if den > 0 else 0.0

    q1_h = _dir_flow_h(dirs_in.get("sens1"), ue_tot)
    q2_h = _dir_flow_h(dirs_in.get("sens2"), ue_tot)
    l1_h = _dir_flow_h(dirs_in.get("sens1"), ue_loc)
    l2_h = _dir_flow_h(dirs_in.get("sens2"), ue_loc)
    tot_h = q1_h + q2_h
    tot_loc_h = l1_h + l2_h
    tot_brut_h = 0.0
    rows_axe = []
    for (u_e, v_e, k_e) in sorted(rep_set):
        if not G_full.has_edge(u_e, v_e, k_e):
            continue
        d_e = G_full[u_e][v_e][k_e]
        q_tot = float(ue_tot.get((u_e, v_e, k_e), 0.0)) * mult_h
        q_loc = float(ue_loc.get((u_e, v_e, k_e), 0.0)) * mult_h
        tot_brut_h += q_tot
        try:
            vmax = float(d_e.get("maxspeed", 0.0) or 0.0)
        except (TypeError, ValueError):
            vmax = 0.0
        rows_axe.append({
            "u": u_e, "v": v_e, "k": k_e,
            "nom": str(d_e.get("name", "")),
            "highway": main_type(d_e),
            "longueur_m": round(float(d_e.get("length", 0.0)), 1),
            "voies_osm": str(as_list(d_e.get("lanes"))),
            "vitesse_kmh": round(vmax, 1) if vmax > 0 else "",
            "debit_s0_pointe_vh": round(q_tot, 1),
            "dont_local_vh": round(q_loc, 1),
            "dont_transit_vh": round(max(0.0, q_tot - q_loc), 1),
            "part_locale_pct": (round(100.0 * q_loc / q_tot, 1) if q_tot > 0.5 else ""),
        })
    k_daily = K_PEAK_TO_DAILY
    sim_vpj = int(round(tot_h / k_daily)) if tot_h > 0 else 0
    loc_vpj = int(round(tot_loc_h / k_daily)) if tot_loc_h > 0 else 0
    tr_vpj = max(0, sim_vpj - loc_vpj)
    obs_vpj = int(obs_vpj or RD20_COMPTAGE_2022["total_vpj"])
    obs_h = obs_vpj * k_daily
    geh = math.sqrt(2.0 * (tot_h - obs_h) ** 2 / max(1.0, tot_h + obs_h))

    # Coupe locale (screenline) au droit du point de comptage CD93 station-service (48.9090, 2.3893) :
    # somme des débits des brins parallèles qui franchissent le parallèle 48.9090 dans le couloir de l'axe
    # (sans diluer par les 38 brins hétérogènes de l'avenue entière).
    def _screenline_flow_h(pt_lat, pt_lon, ue):
        lat_ref = float(pt_lat)
        q_cut = 0.0
        n_cut = 0
        for (u_e, v_e, k_e) in sorted(rep_set):
            if not G_full.has_edge(u_e, v_e, k_e):
                continue
            yu, yv = float(G_full.nodes[u_e]["y"]), float(G_full.nodes[v_e]["y"])
            xu, xv = float(G_full.nodes[u_e]["x"]), float(G_full.nodes[v_e]["x"])
            mid_dx_m = abs(0.5 * (xu + xv) - float(pt_lon)) * 111320.0 * 0.657
            if (min(yu, yv) <= lat_ref <= max(yu, yv)) and (yu != yv) and mid_dx_m <= 450.0:
                q_cut += float(ue.get((u_e, v_e, k_e), 0.0)) * mult_h
                n_cut += 1
        return q_cut, n_cut

    cut_cd93_h, cut_cd93_n = _screenline_flow_h(48.9090, 2.3893, ue_tot)
    cut_cd93_loc_h, _ = _screenline_flow_h(48.9090, 2.3893, ue_loc)
    cut_cd93_vpj = int(round(cut_cd93_h / k_daily)) if cut_cd93_h > 0 else 0
    cut_cd93_geh = math.sqrt(2.0 * (cut_cd93_h - obs_h) ** 2 / max(1.0, cut_cd93_h + obs_h))
    tr_units = max(1e-6, float(transit_units))
    vpj_per_unit = tr_vpj / tr_units
    missing_vpj = max(0, obs_vpj - sim_vpj)
    missing_factor = (obs_vpj / sim_vpj) if sim_vpj > 50 else None
    u_to_fill = (missing_vpj / vpj_per_unit) if vpj_per_unit > 0.1 else None
    fp_diag = None
    pv_diag = {}
    if FAST_PATHS and pairs_by_cat:
        diag_edges = list(G_full.edges(keys=True))
        diag_nid = {n: i for i, n in enumerate(G_full.nodes)}
        diag_nlist = list(G_full.nodes)
        diag_dref = [G_full[u][v][k] for u, v, k in diag_edges]
        diag_eu = np.fromiter((diag_nid[u] for u, _, _ in diag_edges), dtype=np.int64, count=len(diag_edges))
        diag_ev = np.fromiter((diag_nid[v] for _, v, _ in diag_edges), dtype=np.int64, count=len(diag_edges))
        diag_w = np.fromiter((float(d.get("travel_time", 1.0)) for d in diag_dref), dtype=float, count=len(diag_edges))
        all_diag_o = list(dict.fromkeys(
            o_p for plist in (pairs_by_cat or {}).values()
            for (o_p, _) in (plist or [])[:N_PAIRS_PER_CAT]
            if o_p in diag_nid
        ))
        fp_diag = _FastPaths(
            all_diag_o, diag_nid, diag_nlist, diag_edges, diag_dref, diag_eu, diag_ev, len(diag_nlist), diag_w,
            turn_bans_uvk=G_full.graph.get("turn_bans_uvk"),
        )
        pv_diag = {o_p: fp_diag.paths_from(o_p) for o_p in all_diag_o}

    cat_stats = {}
    for cat, plist in (pairs_by_cat or {}).items():
        shares = []
        for (o_p, d_p) in (plist or [])[:N_PAIRS_PER_CAT]:
            if fp_diag is not None:
                pv_o = pv_diag.get(o_p)
                path_p = pv_o.get(d_p) if pv_o is not None else None
                if not path_p:
                    continue
                edge_it_p = fp_diag.route(path_p)
            else:
                try:
                    _, path_p = nx.bidirectional_dijkstra(G_full, o_p, d_p, weight="travel_time")
                except (nx.NetworkXNoPath, nx.NodeNotFound, KeyError):
                    continue
                edge_it_p = route_edges(G_full, path_p)
            ln_t = ln_r = 0.0
            for u_e, v_e, k_e, d_e in edge_it_p:
                ln = float(d_e.get("length", 50.0))
                ln_t += ln
                if (u_e, v_e, k_e) in rep_set:
                    ln_r += ln
            if ln_t > 1.0:
                shares.append(ln_r / ln_t)
        cat_stats[cat] = {
            "n_pairs": len(shares),
            "part_itineraire_sur_axe_pct_moy": round(100.0 * float(np.mean(shares)), 2) if shares else 0.0,
            "n_ge_5pct": int(sum(1 for x in shares if x >= 0.05)),
        }
    summary_row = {
        "u": "AXE_RD20", "v": "", "k": "",
        "nom": "Avenue de la République (RD 20) — SYNTHESE (comptage de coupe, 2 sens)",
        "highway": "", "longueur_m": "", "voies_osm": "", "vitesse_kmh": "",
        "debit_s0_pointe_vh": round(tot_h, 1),
        "dont_local_vh": round(tot_loc_h, 1),
        "dont_transit_vh": round(max(0.0, tot_h - tot_loc_h), 1),
        "part_locale_pct": (round(100.0 * tot_loc_h / tot_h, 1) if tot_h > 0.5 else ""),
        "debit_coupe_sens1_vh": round(q1_h, 1),
        "debit_coupe_sens2_vh": round(q2_h, 1),
        "debit_somme_brute_38brets_vh": round(tot_brut_h, 1),
        "equiv_journalier_simule_vpj": sim_vpj,
        "comptage_observe_2022_vpj": obs_vpj,
        "ecart_pct": round(100.0 * (sim_vpj / max(1, obs_vpj) - 1.0), 1),
        "indice_geh_pointe": round(geh, 2),
        "facteur_manquant_vs_2022": (round(missing_factor, 2) if missing_factor else ""),
        "vpj_par_unite_transit": round(vpj_per_unit, 1),
        "unites_transit_pour_combler": (round(u_to_fill, 1) if u_to_fill else ""),
        "paires_transit_ge_5pct_sur_axe": cat_stats.get("transit_pur", {}).get("n_ge_5pct", 0),
    }
    cut_row = {
        "u": "COUPE_48.9090", "v": "", "k": "",
        "nom": f"Avenue de la République (RD 20) — COUPE LOCALE station-service ({cut_cd93_n} brin(s) parallèles)",
        "highway": "", "longueur_m": "", "voies_osm": "", "vitesse_kmh": "",
        "debit_s0_pointe_vh": round(cut_cd93_h, 1),
        "dont_local_vh": round(cut_cd93_loc_h, 1),
        "dont_transit_vh": round(max(0.0, cut_cd93_h - cut_cd93_loc_h), 1),
        "part_locale_pct": (round(100.0 * cut_cd93_loc_h / cut_cd93_h, 1) if cut_cd93_h > 0.5 else ""),
        "equiv_journalier_simule_vpj": cut_cd93_vpj,
        "comptage_observe_2022_vpj": obs_vpj,
        "ecart_pct": round(100.0 * (cut_cd93_vpj / max(1, obs_vpj) - 1.0), 1),
        "indice_geh_pointe": round(cut_cd93_geh, 2),
    }
    pd.DataFrame([summary_row, cut_row] + rows_axe).to_csv(path_csv, index=False, sep=";", encoding="utf-8-sig")
    return {
        "debit_simule_vh": round(tot_h, 1),
        "debit_coupe_sens1_vh": round(q1_h, 1),
        "debit_coupe_sens2_vh": round(q2_h, 1),
        "debit_coupe_station_vh": round(cut_cd93_h, 1),
        "coupe_station_vpj": cut_cd93_vpj,
        "coupe_station_geh": round(cut_cd93_geh, 2),
        "coupe_station_brins": cut_cd93_n,
        "debit_somme_brute_vh": round(tot_brut_h, 1),
        "geh": round(geh, 2),
        "sim_vpj": sim_vpj,
        "loc_vpj": loc_vpj,
        "tr_vpj": tr_vpj,
        "obs_vpj": obs_vpj,
        "ecart_pct": round(100.0 * (sim_vpj / max(1, obs_vpj) - 1.0), 1),
        "missing_factor": (round(missing_factor, 2) if missing_factor else None),
        "vpj_per_unit": round(vpj_per_unit, 1),
        "u_to_fill": (round(u_to_fill, 1) if u_to_fill else None),
        "n_edges": len(rows_axe),
        "cat_stats": cat_stats,
    }


def calibrate_transit_units_rd20(G0, G_full, inside, pairs_by_cat, rep_info, demand_scale_h,
                                 pair_l15_aff=None, pair_rep_aff=None, pair_pend_cos=None, pair_edp_s0=None):
    """Compatibilité API v49/v50 : délègue au calage multi-points régularisé sur l'ancre RD 20 avec socle tous-motifs."""
    sec_rd20 = [{
        "section_id": "CD93_RD20_2022",
        "nom_axe": "Avenue de la République (RD 20)",
        "tmja_vpj": int(RD20_COMPTAGE_2022["total_vpj"]),
        "debit_pointe_vh": None,
        "bidirectionnel": True,
        "use_rep_axis": True,
        "assigned_role": "calage",
    }] if (rep_info and (rep_info.get("keep") or rep_info.get("forbid"))) else []
    return calibrate_transit_units_multipoint(
        G0, G_full, inside, pairs_by_cat, rep_info, demand_scale_h, sec_rd20,
        pair_l15_aff=pair_l15_aff, pair_rep_aff=pair_rep_aff,
        pair_pend_cos=pair_pend_cos, pair_edp_s0=pair_edp_s0,
    )


def _is_a86_border_row(r):
    return (r.get("type") == "motorway") or ("a86" in _norm_ascii(r.get("nom", "")))


def attach_simulated_border_flows(borders, ev_res, demand_scale_h, is_peak=True):
    """Rattache à chaque brin frontière le débit horaire réellement routé par l'équilibre MSA (`sim_in_h`, `sim_out_h`)."""
    mult = (PEAK_DEMAND_FACTOR if is_peak else OFFPEAK_DEMAND_FACTOR) * float(demand_scale_h)
    ue = (ev_res or {}).get("usage_edges") or {}
    for b in borders:
        q_in = sum(float(ue.get(e_k, 0.0)) for e_k in b.get("in_edges", ())) * mult
        q_out = sum(float(ue.get(e_k, 0.0)) for e_k in b.get("out_edges", ())) * mult
        b["sim_in_h"] = round(float(q_in), 1)
        b["sim_out_h"] = round(float(q_out), 1)


def export_borders(rows):
    out = []
    for i, r in enumerate(rows, 1):
        is_a86 = _is_a86_border_row(r)
        out.append({
            "porte_id": r.get("porte_id", f"P{i:02d}"),
            "nom": r["nom"],
            "type_voie": r["type"],
            "reseau": "autoroute_denivelee" if is_a86 else "voirie_urbaine",
            "lat": round(r["lat"], 6),
            "lon": round(r["lon"], 6),
            "entrant_estime_vpj": r["entrant_est"],
            "sortant_estime_vpj": r["sortant_est"],
            "entrant_simule_pointe_vh": r.get("sim_in_h", 0.0),
            "sortant_simule_pointe_vh": r.get("sim_out_h", 0.0),
            "entrant_vpj": r["entrant_mes"],
            "sortant_vpj": r["sortant_mes"],
            "source": r["source"],
            "fiabilite_entrant": _fiab_porte(r, "in") if (r["entrant_est"] or r["entrant_mes"]) else "",
            "origine_entrant": r.get("src_in", ""),
            "fiabilite_sortant": _fiab_porte(r, "out") if (r["sortant_est"] or r["sortant_mes"]) else "",
            "origine_sortant": r.get("src_out", ""),
        })
    pd.DataFrame(out).to_csv(PORTES_CSV, index=False, sep=";", encoding="utf-8-sig")


def _merge_borders(rows, dist_threshold_m=BORDER_CORRIDOR_MERGE_M):
    """
    Regroupe les brins OSM en vraies « Portes géographiques » :
      - ne mélange jamais l'autoroute A86 dénivelée (`motorway`) avec la voirie urbaine située dessous ;
      - regroupe d'abord les chaussées portant le même nom (<= 350 m), puis apparie les chaussées séparées
        aller/retour d'un même carrefour-porte jusqu'à `dist_threshold_m` (165 m par défaut, ou 230 m lorsqu'une
        chaussée structurante unidirectionnelle cherche sa chaussée complémentaire de sens opposé, ex. Porte de la Villette).
    """
    def _acc_into(dst, src, cap_mode="sum"):
        # v57 : la fiabilité suit la valeur ; deux brins qui portent la MÊME station ne s'additionnent jamais
        for e_k, sfx in (("entrant_est", "in"), ("sortant_est", "out")):
            f_s, f_d = src.get("fiab_" + sfx), dst.get("fiab_" + sfx)
            same_st = src.get("sid_" + sfx) is not None and src.get("sid_" + sfx) == dst.get("sid_" + sfx)
            pick = f_s is not None and (f_d is None or (src[e_k] > dst[e_k]))
            tot_v = max(dst[e_k], src[e_k]) if (cap_mode == "max" or same_st) else dst[e_k] + src[e_k]
            if f_s and f_d and cap_mode != "max" and not same_st:
                dst["fiab_" + sfx] = max((f_s, f_d), key=FIAB_RANG.get) if min(src[e_k], dst[e_k]) > 0.15 * max(src[e_k], dst[e_k]) else (f_s if pick else f_d)
            elif pick:
                dst["fiab_" + sfx] = f_s
            if pick:
                dst["src_" + sfx], dst["sid_" + sfx], dst["mes_" + sfx] = src.get("src_" + sfx, ""), src.get("sid_" + sfx), src.get("mes_" + sfx)
            dst["_tot_" + sfx] = tot_v
        if "_tot_in" in dst:
            dst["entrant_est"], dst["sortant_est"] = dst.pop("_tot_in"), dst.pop("_tot_out")
        elif cap_mode == "max":
            dst["entrant_est"] = max(dst["entrant_est"], src["entrant_est"])
            dst["sortant_est"] = max(dst["sortant_est"], src["sortant_est"])
        else:
            dst["entrant_est"] += src["entrant_est"]
            dst["sortant_est"] += src["sortant_est"]
        dst["sim_in_h"] = round(float(dst.get("sim_in_h", 0.0)) + float(src.get("sim_in_h", 0.0)), 1)
        dst["sim_out_h"] = round(float(dst.get("sim_out_h", 0.0)) + float(src.get("sim_out_h", 0.0)), 1)
        if src.get("entrant_mes") is not None:
            dst["entrant_mes"] = (dst["entrant_mes"] or 0) + src["entrant_mes"]
        if src.get("sortant_mes") is not None:
            dst["sortant_mes"] = (dst["sortant_mes"] or 0) + src["sortant_mes"]
        if src.get("source", "estimation") != "estimation":
            dst["source"] = src["source"]
        if HIER.index(src["type"]) < HIER.index(dst["type"]) if (src["type"] in HIER and dst["type"] in HIER) else False:
            dst["type"] = src["type"]
        dst["in_edges"].extend(src.get("in_edges", ()))
        dst["out_edges"].extend(src.get("out_edges", ()))
        dst["geoms"].extend(src["geoms"])

    def _border_tier(t_name):
        if t_name == "motorway":
            return 0
        if t_name in ("trunk", "primary"):
            return 1
        if t_name == "secondary":
            return 2
        return 3

    merged = []
    for r in rows:
        nom_clean = (r["nom"] or "").strip()
        r_a86 = _is_a86_border_row(r)
        r_tier = _border_tier(r["type"])
        placed = False
        if nom_clean and nom_clean != "(sans nom)":
            for m in merged:
                if (
                    _is_a86_border_row(m) == r_a86
                    and _border_tier(m["type"]) == r_tier
                    and _norm_ascii(m["nom"]) == _norm_ascii(nom_clean)
                    and haversine(m["lat"], m["lon"], r["lat"], r["lon"]) <= 350.0
                ):
                    _acc_into(m, {**r, "geoms": [r["geom"]]}, cap_mode="max")
                    placed = True
                    break
        if not placed:
            item = dict(r)
            item["nom"] = nom_clean or "(sans nom)"
            item["sim_in_h"] = float(r.get("sim_in_h", 0.0))
            item["sim_out_h"] = float(r.get("sim_out_h", 0.0))
            item["in_edges"] = list(r.get("in_edges", ()))
            item["out_edges"] = list(r.get("out_edges", ()))
            item["geoms"] = [r["geom"]]
            merged.append(item)

    compact = []
    for r in sorted(merged, key=lambda x: -(x["entrant_est"] + x["sortant_est"])):
        r_a86 = _is_a86_border_row(r)
        r_tier = _border_tier(r["type"])
        r_is_struct = r["type"] in STRUCTURANT
        target = None
        best_d = 1e18
        for c in compact:
            if _is_a86_border_row(c) != r_a86:
                continue
            # Ne fusionne jamais une artère structurante (ex. RN2 primary) avec une petite rue locale (residential)
            # ou une secondaire transversale distincte : évite les badges aberrants type « ↓~800 ↑~27,0 k ».
            if _border_tier(c["type"]) != r_tier:
                continue
            d_m = haversine(c["lat"], c["lon"], r["lat"], r["lon"])
            # Rayon élargi à 230 m si deux chaussées structurantes de sens complémentaires (l'une 0 entrant, l'autre 0 sortant)
            # forment les deux branches d'une grande porte divisée (ex. Porte de la Villette / Place Auguste Baron)
            complementary_struct = (
                r_is_struct and (c["type"] in STRUCTURANT)
                and (
                    (c["entrant_est"] == 0 and r["entrant_est"] > 0)
                    or (c["sortant_est"] == 0 and r["sortant_est"] > 0)
                )
            )
            eff_thresh = max(dist_threshold_m, 230.0) if complementary_struct else dist_threshold_m
            if d_m <= eff_thresh and d_m < best_d:
                best_d = d_m
                target = c
        if target is None:
            compact.append(dict(r))
        else:
            _acc_into(target, r)
            if target["nom"] == "(sans nom)" and r["nom"] != "(sans nom)":
                target["nom"] = r["nom"]
            elif r["nom"] != "(sans nom)":
                existing_parts = [p.strip() for p in target["nom"].split(" / ")]
                if all(_norm_ascii(r["nom"]) != _norm_ascii(ep) for ep in existing_parts) and len(existing_parts) < 3:
                    target["nom"] = f"{target['nom']} / {r['nom']}"

    compact.sort(key=lambda r: -(
        ((r["entrant_mes"] if r["entrant_mes"] is not None else r["entrant_est"]) +
         (r["sortant_mes"] if r["sortant_mes"] is not None else r["sortant_est"]))
    ))
    return compact


# ============================================================ ACCIDENTS (BAAC)
MODES = ["Piéton", "Vélo", "EDPm", "Deux-roues motorisé", "Quatre-roues motorisé", "Autre", "Indéterminé"]
MODE_COL = ["#f97316", "#22c55e", "#06b6d4", "#a855f7", "#64748b", "#a3a3a3", "#d4d4d4"]
GRAVITES = ["Tué", "Blessé hospitalisé", "Blessé léger"]
GRAV_POIDS = [10, 3, 1]
_CATV = {
    1: 1, 80: 1,
    50: 2,
    2: 3, 30: 3, 31: 3, 32: 3, 33: 3, 34: 3, 41: 3, 42: 3, 43: 3,
    3: 4, 7: 4, 10: 4, 13: 4, 14: 4, 15: 4, 16: 4, 17: 4, 35: 4, 36: 4, 37: 4, 38: 4,
    18: 5, 19: 5, 20: 5, 21: 5, 39: 5, 40: 5, 60: 5, 99: 5,
}


def _mode(catu, catv):
    if catu == 3:
        return 0
    if pd.isna(catv):
        return 6
    return _CATV.get(int(catv), 6 if int(catv) == 0 else 5)


def _read_baac(path):
    with open(path, "rb") as f:
        head = f.readline().decode("latin-1")
    sep = ";" if head.count(";") >= head.count(",") else ","
    df = None
    for enc in ("utf-8-sig", "latin-1"):
        try:
            df = pd.read_csv(path, sep=sep, dtype=str, encoding=enc, low_memory=False)
            break
        except UnicodeDecodeError:
            continue
    df.columns = [c.strip().lstrip("\ufeff").lower() for c in df.columns]
    return df.rename(columns={"accident_id": "num_acc"})


def _to_float(s):
    return pd.to_numeric(s.astype(str).str.replace(",", ".", regex=False), errors="coerce")


def process_year(year, caract, usagers, vehicules, zone):
    c = _read_baac(caract)
    lat, lon = _to_float(c["lat"]).to_numpy(), _to_float(c["long"]).to_numpy()
    lat = np.where(np.abs(lat) > 90, lat / 1e5, lat)
    lon = np.where(np.abs(lon) > 180, lon / 1e5, lon)
    ok = shapely.contains_xy(zone, lon, lat)
    c = c.loc[ok, ["num_acc"]].assign(lat=lat[ok], lon=lon[ok])
    if c.empty:
        return pd.DataFrame()
    ids = set(c["num_acc"])
    u = _read_baac(usagers)
    u = u[u["num_acc"].isin(ids)].copy()
    v = _read_baac(vehicules)
    v = v[v["num_acc"].isin(ids)].copy()
    use_id = "id_vehicule" in u.columns and "id_vehicule" in v.columns and \
        u["id_vehicule"].replace("", np.nan).notna().any()
    key = ["num_acc", "id_vehicule"] if use_id else ["num_acc", "num_veh"]
    v = v[key + ["catv"]].drop_duplicates(subset=key)
    u = u.merge(v, on=key, how="left")
    u["catu_n"] = pd.to_numeric(u["catu"], errors="coerce")
    u["grav_n"] = pd.to_numeric(u["grav"], errors="coerce")
    u["catv_n"] = pd.to_numeric(u["catv"], errors="coerce")
    u = u[u["grav_n"].isin([2, 3, 4])]
    u["mode"] = [_mode(a, b) for a, b in zip(u["catu_n"], u["catv_n"])]
    u["grav_i"] = u["grav_n"].map({2: 0, 3: 1, 4: 2}).astype(int)
    out = u[["num_acc", "mode", "grav_i", "catu_n"]].merge(c, on="num_acc")
    out["an"] = year
    return out


def _baac_resources():
    r = requests.get(f"https://www.data.gouv.fr/api/1/datasets/{BAAC_DATASET}/", timeout=60)
    r.raise_for_status()
    res = r.json().get("resources")
    if isinstance(res, dict) and res.get("href"):
        out, url = [], res["href"] + ("&" if "?" in res["href"] else "?") + "page_size=200"
        while url:
            j = requests.get(url, timeout=60).json()
            out += j.get("data", [])
            url = j.get("next_page")
        res = out
    return res or []


def _pick(resources, year, kind):
    for r in resources:
        t = str(r.get("title", "")).lower()
        if str(year) not in t:
            continue
        if kind == "caract" and t.startswith("car"):
            return r["url"]
        if kind == "usagers" and t.startswith("usager"):
            return r["url"]
        if kind == "vehicules" and t.startswith("vehicule") and "immatricul" not in t:
            return r["url"]
    return None


def _download(url, dest):
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)


def fetch_accidents(poly, y0, y1, refresh=False):
    if os.path.exists(ACC_CACHE) and not refresh:
        df = pd.read_csv(ACC_CACHE, sep=";", encoding="utf-8-sig")
        if df["an"].min() <= y0 and df["an"].max() >= y1:
            print(f"Accidents chargés depuis le cache ({len(df)} victimes).")
            return df[(df["an"] >= y0) & (df["an"] <= y1)]
    print(f"Téléchargement des accidents BAAC {y0}-{y1} (data.gouv.fr)...")
    zone = poly.buffer(0.0003)
    resources = _baac_resources()
    frames, tmp = [], tempfile.mkdtemp()
    for y in range(y0, y1 + 1):
        urls = {k: _pick(resources, y, k) for k in ("caract", "usagers", "vehicules")}
        if not all(urls.values()):
            print(f"  {y} : fichiers introuvables sur data.gouv.fr ({[k for k, x in urls.items() if not x]})")
            continue
        paths = {}
        try:
            for k, url in urls.items():
                paths[k] = os.path.join(tmp, f"{k}_{y}.csv")
                _download(url, paths[k])
            df = process_year(y, paths["caract"], paths["usagers"], paths["vehicules"], zone)
            print(f"  {y} : {len(df)} victimes")
            if len(df):
                frames.append(df)
        except Exception as e:
            print(f"  {y} : échec ({type(e).__name__}: {e})")
        finally:
            for p in paths.values():
                if os.path.exists(p):
                    os.remove(p)
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames, ignore_index=True)
    df.to_csv(ACC_CACHE, index=False, sep=";", encoding="utf-8-sig")
    return df


def prepare_accidents(df, G_full):
    if df is None or df.empty:
        return [], []
    gdf = ox.graph_to_gdfs(G_full, nodes=False).reset_index()
    names = [street_name({"name": n}) or "(sans nom)" for n in
             (gdf["name"] if "name" in gdf else [None] * len(gdf))]
    tree = shapely.STRtree(list(gdf["geometry"]))
    pts = shapely.points(df["lon"].to_numpy(), df["lat"].to_numpy())
    near = tree.nearest(pts)
    rues = sorted(set(names[i] for i in near))
    idx = {n: i for i, n in enumerate(rues)}
    rows, seen = [], Counter()
    for (lat, lon, an, mode, g, catu, ni, acc) in zip(
            df["lat"], df["lon"], df["an"], df["mode"], df["grav_i"], df["catu_n"], near, df["num_acc"]):
        k = seen[(round(lat, 6), round(lon, 6))]
        seen[(round(lat, 6), round(lon, 6))] += 1
        ang = k * 2.399963
        r = 0.000028 * np.sqrt(k)
        rows.append([round(lat + r * np.sin(ang), 6), round(lon + r * np.cos(ang) * 1.5, 6),
                     int(an), int(mode), int(g), int(catu) if pd.notna(catu) else 0,
                     idx[names[ni]]])
    return rows, rues


# ------------------------------------------------------------------------ carte
def lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def seg_counts(usage_edges):
    c = Counter()
    for (u, v, _k), n in usage_edges.items():
        c[frozenset((u, v))] += n
    return c


def to_geojson_layer(records, name, tooltip_fields, tooltip_aliases, show=False):
    fg = folium.FeatureGroup(name=name, show=show, control=False)
    if records:
        gdf = gpd.GeoDataFrame(records, geometry="geometry", crs="EPSG:4326")
        folium.GeoJson(
            gdf.to_json(),
            style_function=lambda f: {
                "color": f["properties"]["color"],
                "weight": f["properties"]["weight"],
                "opacity": f["properties"]["opacity"],
            },
            highlight_function=lambda f: {"weight": 9, "color": "#f59e0b"},
            tooltip=folium.GeoJsonTooltip(fields=tooltip_fields, aliases=tooltip_aliases, sticky=True),
        ).add_to(fg)
    return fg


def build_street_catalog(G_full, results, peak_results, edge_block, blocks_info, acc_rows, pois):
    gdf = ox.graph_to_gdfs(G_full, nodes=False).reset_index()
    acc_pts = [(r[0], r[1], GRAV_POIDS[r[4]], r[3]) for r in acc_rows]

    mwy_centres = [
        (float(g.centroid.y), float(g.centroid.x)) for g, h in zip(gdf["geometry"], gdf["highway"])
        if g is not None and not g.is_empty and (hw_types({"highway": h}) & {"motorway", "trunk"})
    ]
    pairs_meta = {}
    for _, row in gdf.iterrows():
        u, v = int(row["u"]), int(row["v"])
        pair = frozenset((u, v))
        if pair in pairs_meta or row.get("regionale") is True:   # v62 : axes régionaux ajoutés, hors catalogue des rues
            continue
        geom = row.geometry
        if geom is None or geom.is_empty:
            continue
        pt = geom.interpolate(0.5, normalized=True)
        lat_m, lon_m = float(pt.y), float(pt.x)
        if np.isnan(lat_m) or np.isnan(lon_m):
            continue
        nom = street_name({"name": row.get("name")}) or "(sans nom)"
        types = hw_types({"highway": row.get("highway")})
        mtype = main_type({"highway": row.get("highway")})
        struct = bool(types & STRUCTURANT)
        res_flag = ("residential" in types) and (not struct)
        spd_raw = row.get("speed_kph")
        spd0 = int(round(float(spd_raw))) if pd.notna(spd_raw) else 30
        has_osm_maxspeed = False
        has_osm_lanes = False
        bus_lines_seg = []
        for a_n, b_n in ((u, v), (v, u)):
            if G_full.has_edge(a_n, b_n):
                for _k_e, d_e in G_full[a_n][b_n].items():
                    if as_list(d_e.get("maxspeed")):
                        has_osm_maxspeed = True
                    if as_list(d_e.get("lanes")):
                        has_osm_lanes = True
                    for bl in (d_e.get("_ratp_bus_lines") or ()):
                        if bl not in bus_lines_seg:
                            bus_lines_seg.append(str(bl))
        if "peripherique" in _norm_ascii(nom) and mtype == "trunk":
            spd_src = "plafond réglementaire 50 km/h (Bd Périphérique, oct. 2024)"
        elif has_osm_maxspeed:
            spd_src = "tag OpenStreetMap maxspeed observé"
        else:
            spd_src = f"barème par défaut [{mtype} = {HWY_SPEEDS.get(mtype, 30)} km/h] (tag maxspeed absent)"
        lanes_src = "tag OpenStreetMap lanes observé" if has_osm_lanes else f"profil par défaut [{mtype}]"

        n_acc, acc_score, vuln_acc = 0, 0, 0
        is_mwy_road = bool(types & {"motorway", "trunk"})
        for alat, alon, gp, mode_i in acc_pts:
            if abs(alat - lat_m) > 0.0009 or abs(alon - lon_m) > 0.0014:
                continue
            if haversine(lat_m, lon_m, alat, alon) <= 75.0:
                # Évite d'imputer les accidents de l'A86/Périphérique aux rues locales adjacentes et inversement
                near_other_mwy = (not is_mwy_road) and any(haversine(alat, alon, y2, x2) <= 22.0 for y2, x2 in mwy_centres)
                if near_other_mwy:
                    continue
                n_acc += 1
                acc_score += gp
                if mode_i in (0, 1, 2):
                    vuln_acc += 1

        near_pois = []
        for p in pois:
            if abs(p["lat"] - lat_m) > 0.0013 or abs(p["lon"] - lon_m) > 0.0020:
                continue
            d_m = haversine(lat_m, lon_m, p["lat"], p["lon"])
            if d_m <= 120.0:
                near_pois.append(f"{p['nom']} ({p['type']}, {int(round(d_m))} m)")

        bid = edge_block.get(pair, -1)
        b_label = "Axe structurant (frontière)" if bid == 0 else (
            blocks_info[bid]["label"] if bid in blocks_info else "Hors maille"
        )
        b_color = "#0b2a6f" if bid == 0 else (
            blocks_info[bid]["color"] if bid in blocks_info else "#94a3b8"
        )

        coords_ll = geom_to_latlon_coords(geom)
        length_raw = row.get("length")
        length_m = float(length_raw) if pd.notna(length_raw) else float(geom.length * 111000.0)

        pairs_meta[pair] = {
            "id": f"{u}_{v}",
            "u": u,
            "v": v,
            "nom": nom,
            "hwy_type": mtype,
            "cat": f"{'Structurant' if struct else ('Résidentiel' if res_flag else 'Voie locale/tertiaire')} [{mtype}]",
            "struct": struct,
            "res": res_flag,
            "spd0": spd0,
            "lat": round(lat_m, 6),
            "lon": round(lon_m, 6),
            "length_m": round(length_m, 1),
            "coords": coords_ll,
            "geom": geom,
            "block_id": bid,
            "block_label": b_label,
            "block_color": b_color,
            "n_acc": n_acc,
            "acc_score": acc_score,
            "vuln_acc": vuln_acc,
            "pois": near_pois[:4],
            "bus_lines": bus_lines_seg,
            "spd_src": spd_src,
            "lanes_src": lanes_src,
        }

    def _unit_seg_counts(res_dict):
        sh = res_dict.get("effective_shares") or FLOW_SHARES
        tr_s = max(1e-6, float(sh.get("transit_pur", 0.0)))
        out_s = max(1e-6, float(sh.get("echange_sortant", 0.0)))
        in_s = max(1e-6, float(sh.get("echange_entrant", 0.0)))
        loc_s = max(1e-6, float(sh.get("interne", 0.0)))
        tr_u = Counter()
        non_tr_u = Counter()
        for (u, v, _k), n in res_dict.get("usage_transit_edges", {}).items():
            pair = frozenset((u, v))
            tr_u[pair] += float(n) / tr_s
        for (u, v, _k), n in res_dict.get("usage_edges", {}).items():
            pair = frozenset((u, v))
            tot_e = float(n)
            tr_e = float(res_dict.get("usage_transit_edges", {}).get((u, v, _k), 0.0))
            rem_e = max(0.0, tot_e - tr_e)
            rem_denom = out_s + in_s + loc_s
            non_tr_u[pair] += rem_e / rem_denom
        return tr_u, non_tr_u

    s0_tr_u, s0_nontr_u = _unit_seg_counts(results[0]["res"])
    s0_counts = seg_counts(results[0]["res"]["usage_edges"])
    s0_transit = seg_counts(results[0]["res"]["usage_transit_edges"])
    sc_unit_counts = [_unit_seg_counts(r["res"]) for r in results]
    pk_unit_counts = [_unit_seg_counts(r["res_peak"]) for r in peak_results] if peak_results else sc_unit_counts

    s1_pairs = {frozenset((u, v)) for u, v, _k, _s in results[1]["oneway"]}
    s2_pairs = {frozenset((u, v)) for u, v in results[2]["filters"]}

    max_acc = max([1] + [m["acc_score"] for m in pairs_meta.values()])
    max_tr = max([1] + list(s0_transit.values()))

    catalog = []
    for pair, m in pairs_meta.items():
        tr0 = s0_transit.get(pair, 0)
        tot0 = s0_counts.get(pair, 0)
        u_tr0 = round(float(s0_tr_u.get(pair, 0.0)), 3)
        u_ntr0 = round(float(s0_nontr_u.get(pair, 0.0)), 3)
        tr_share_base = max(1.0, float(results[0]["res"].get("transit_units_eff", TRANSIT_EQUIV_UNITS)))
        tr_share = round(100.0 * tr0 / tr_share_base, 1)
        poi_bonus = min(30.0, len(m["pois"]) * 12.0)
        acc_norm = 45.0 * (m["acc_score"] / max_acc)
        tr_norm = 25.0 * (tr0 / max_tr)
        enjeu_score = round(min(100.0, acc_norm + tr_norm + poi_bonus), 1)

        if m["struct"]:
            reco = "Maintenir en axe structurant (capacité & transit principal)"
            motif = (f"Axe structurant ({m['hwy_type']}, {tr0:.1f} trajets transit en S0, {m['n_acc']} victime(s) BAAC à <110 m). "
                     "À préserver pour absorber les reports hors des mailles résidentielles.")
        elif pair in s2_pairs:
            reco = "Filtre modal recommandé (coupure transit motorisé)"
            motif = (f"Rue locale ({m['hwy_type']}) d'un itinéraire qui relie deux axes différents ({tr0:.1f} trajets de transit simulés en S0). "
                     "Le filtre ferme cette traversée ; toutes les adresses restent accessibles.")
        elif pair in s1_pairs:
            reco = "Sens unique alterné recommandé"
            motif = (f"Axe résidentiel traversant ({m['hwy_type']}, {tr0:.1f} trajets transit en S0). "
                     "Le sens unique alterné casse les itinéraires de transit tout en conservant la desserte riveraine.")
        elif enjeu_score >= 45 or len(m["pois"]) > 0 or m["acc_score"] >= 6:
            reco = "Apaisement prioritaire (20 km/h + sécurisation carrefour/cheminement)"
            poi_txt = f"Équipements proches : {', '.join(m['pois'])}." if m["pois"] else ""
            motif = (f"Score d'enjeu {enjeu_score}/100 sur voie {m['hwy_type']} ({m['n_acc']} victime(s) BAAC, dont {m['vuln_acc']} piéton/vélo/EDPm). "
                     f"{poi_txt}").strip()
        else:
            reco = "Apaisement doux / surveillance"
            motif = (f"Voie {m['hwy_type']} : trafic simulé modéré ({tot0:.1f} trajets en S0, dont {tr0:.1f} transit ; score d'enjeu {enjeu_score}/100).")

        by_sc = []
        for idx_s in range(len(results)):
            u_tr_s, u_ntr_s = sc_unit_counts[idx_s]
            pk_tr_s, pk_ntr_s = pk_unit_counts[idx_s] if idx_s < len(pk_unit_counts) else (u_tr_s, u_ntr_s)
            by_sc.append({
                "u_tr": round(float(u_tr_s.get(pair, 0.0)), 3),
                "u_ntr": round(float(u_ntr_s.get(pair, 0.0)), 3),
                "pk_u_tr": round(float(pk_tr_s.get(pair, 0.0)), 3),
                "pk_u_ntr": round(float(pk_ntr_s.get(pair, 0.0)), 3),
            })

        catalog.append({
            **m,
            "tr0": round(float(tr0), 1),
            "u_tr0": u_tr0,
            "u_ntr0": u_ntr0,
            "tr_share": float(tr_share),
            "tot0": round(float(tot0), 1),
            "enjeu": float(enjeu_score),
            "reco": reco,
            "motif": motif,
            "by_sc": by_sc,
        })

    return catalog


def build_sim_payload(G_full, results, pairs_by_cat, catalog, inside_nodes, params, pair_l15_aff=None,
                      rep_info=None, pair_rep_aff=None, peak_results=None, multiseed_summary=None,
                      pair_pend_cos=None, pair_dist_m=None, audit_summary=None, grouped_borders=None):
    """
    Exporte le graphe routier complet, les 4 scénarios (S0..S3), les paires OD et leur affinité Est-Ouest
    avec le Métro Ligne 15 pour le moteur Dijkstra + BPR-MSA embarqué dans le fichier HTML.
    """
    pair_l15_aff = pair_l15_aff or {}
    pair_rep_aff = pair_rep_aff or {}
    pair_pend_cos = pair_pend_cos or {}
    pair_dist_m = pair_dist_m or {}
    rep_info = rep_info or {}
    rep_forbid_set = set(rep_info.get("forbid", ()))
    rep_keep_set = set(rep_info.get("keep", ()))
    rep_vhugo_set = set(rep_info.get("vhugo", ()))
    rep_parvis_set = set(rep_info.get("parvis", ()))
    ferragus_virt_set = set(rep_info.get("ferragus_virtual_we", ()))
    in_set = set(inside_nodes) if inside_nodes is not None else set()
    g0_nodes = set(results[0]["G"].nodes)
    node_list = list(G_full.nodes)
    node_idx = {n: i for i, n in enumerate(node_list)}

    nodes_arr = [
        [
            round(float(G_full.nodes[n]["y"]), 6),
            round(float(G_full.nodes[n]["x"]), 6),
            1 if n in in_set else 0,
        ]
        for n in node_list
    ]

    pair_to_cat = {
        frozenset((int(it["u"]), int(it["v"]))): idx
        for idx, it in enumerate(catalog)
    }

    street_names = []
    name_to_idx = {}
    edges_arr = []
    edge_tuple_to_js_idx = {}

    sc_graphs = [r["G"] for r in results]
    coupes61 = [set(g.graph.get("v61_coupes", ())) for g in sc_graphs]
    ajouts61 = [{(a, b) for a, b, _k, _d in g.graph.get("v61_ajouts", ())} for g in sc_graphs]

    for u, v, k, d in G_full.edges(keys=True, data=True):
        if u not in node_idx or v not in node_idx:
            continue
        if d.get("_corrige_inverse"):   # v83 : sens ajouté, écrit plus bas à la place du brin inverse virtuel, pour garder les numéros de brins
            continue
        is_ferragus_virt = ((u, v, k) in ferragus_virt_set) or bool(d.get("_ferragus_virtual_we"))
        open_mask = 0
        loc_mask = 0
        if not is_ferragus_virt:
            for s_i, G_sc in enumerate(sc_graphs):
                is_open_eval = not (u in G_sc and v in G_sc and not G_sc.has_edge(u, v, k)) and (u, v, k) not in coupes61[s_i]
                if is_open_eval:
                    open_mask |= (1 << s_i)
                if G_sc.has_edge(u, v, k):
                    loc_mask |= (1 << s_i)

        G0_ref = sc_graphs[0]
        G3_ref = sc_graphs[3]
        spd_base = float(G0_ref[u][v][k].get("speed_kph", d.get("speed_kph", 30.0))) if G0_ref.has_edge(u, v, k) else float(d.get("speed_kph", 30.0))
        spd_s3 = float(G3_ref[u][v][k].get("speed_kph", spd_base)) if G3_ref.has_edge(u, v, k) else spd_base

        length_m = round(float(d.get("length", 50.0)), 3)
        j_del = round(float(d.get("junction_delay", 0.0)), 3)
        t_main = main_type(d)
        cap_l = float(CAP_PER_H.get(t_main, 300))
        lanes_val = 0.0
        for lv in as_list(d.get("lanes")):
            try:
                fv = float(str(lv))
                if fv > 0:
                    lanes_val = fv
                    break
            except ValueError:
                pass
        def_l = float(VOIES_DEFAUT.get(t_main, 1))
        dx_m = abs(G_full.nodes[v]["x"] - G_full.nodes[u]["x"]) * 0.657
        dy_m = abs(G_full.nodes[v]["y"] - G_full.nodes[u]["y"])
        is_ew = dx_m > dy_m * 1.1
        flags = (
            (1 if _is_osm_oneway(d) else 0)
            | (2 if bool(hw_types(d) & {"motorway", "trunk"}) else 0)
            | (4 if is_structurant(d) else 0)
            | (8 if (u in g0_nodes and v in g0_nodes) else 0)
            | (16 if t_main in NARROW_TYPES else 0)
            | (32 if is_ew else 0)
            | (64 if ((u, v, k) in rep_forbid_set) else 0)
            | (128 if ((u, v, k) in rep_keep_set) else 0)
            | (256 if ((u, v, k) in rep_vhugo_set) else 0)
            | (512 if ((u, v, k) in rep_parvis_set) else 0)
            | (1024 if is_ferragus_virt else 0)
            | (2048 if ("motorway" in hw_types(d)) else 0)
        )
        inside_e = (u in g0_nodes and v in g0_nodes)
        cap2, cap1 = edge_caps(d)
        bg_off = regional_bg_util(d, inside_e, False)
        bg_pk = regional_bg_util(d, inside_e, True)
        h_pen = round(float(HWY_REDIRECTION_PENALTY.get(t_main, 0.5)), 4)
        cat_i = pair_to_cat.get(frozenset((int(u), int(v))), -1)

        nm = street_name(d)
        if nm:
            if nm not in name_to_idx:
                name_to_idx[nm] = len(street_names)
                street_names.append(nm)
            nm_i = name_to_idx[nm]
        else:
            nm_i = -1

        edge_tuple_to_js_idx[(u, v, k)] = len(edges_arr)
        edges_arr.append([
            node_idx[u],
            node_idx[v],
            open_mask,
            loc_mask,
            length_m,
            round(spd_base, 2),
            round(spd_s3, 2),
            j_del,
            cap_l,
            round(lanes_val, 2),
            def_l,
            flags,
            h_pen,
            cat_i,
            nm_i,
            round(cap2, 1),
            round(cap1, 1),
            round(bg_off, 4),
            round(bg_pk, 4),
            *retard_69(u, v),
            round(lenteur(d), 4),
            *feu_73(u, v),
        ])

    # v54 : brins inverses virtuels (bit 4096, fermés dans S0..S3 : open_mask=0, loc_mask=0) sur les rues à sens unique
    # hors A86/Périphérique, permettant d'inverser un sens unique existant ou de tester la mise à double sens en direct.
    seen_virt_rev = set()
    for u, v, k, d in G_full.edges(keys=True, data=True):
        if u not in node_idx or v not in node_idx or u == v:
            continue
        corrige = next((x for x in G_full[v][u].values() if x.get("_corrige_inverse")), None) if G_full.has_edge(v, u) else None
        if (v, u) in seen_virt_rev or d.get("_corrige_inverse") or (G_full.has_edge(v, u) and corrige is None):
            continue
        if d.get("_ferragus_virtual_we") or (hw_types(d) & {"motorway", "trunk"}):
            continue
        ajoute61 = any((v, u) in a_ or g_.has_edge(v, u) for a_, g_ in zip(ajouts61, sc_graphs))
        if (u not in in_set) and (v not in in_set) and not ajoute61:
            continue
        seen_virt_rev.add((v, u))
        # v61 : une rue passée à double sens par un scénario ouvre ce brin dans ce scénario
        om61 = sum(1 << s_ for s_, (a_, g_) in enumerate(zip(ajouts61, sc_graphs)) if (v, u) in a_ or g_.has_edge(v, u))
        lm61 = sum(1 << s_ for s_, g_ in enumerate(sc_graphs) if g_.has_edge(v, u))
        t_main_r = main_type(d)
        cap2_r, cap1_r = edge_caps(d)
        spd_r = float(sc_graphs[0][u][v][k].get("speed_kph", d.get("speed_kph", 30.0))) if sc_graphs[0].has_edge(u, v, k) else float(d.get("speed_kph", 30.0))
        dx_mr = abs(G_full.nodes[u]["x"] - G_full.nodes[v]["x"]) * 0.657
        dy_mr = abs(G_full.nodes[u]["y"] - G_full.nodes[v]["y"])
        flags_r = (
            (4 if is_structurant(d) else 0)
            | (8 if (u in g0_nodes and v in g0_nodes) else 0)
            | (16 if t_main_r in NARROW_TYPES else 0)
            | (32 if (dx_mr > dy_mr * 1.1) else 0)
            | (0 if corrige else 4096)
        )
        nm_r = street_name(d)
        nm_ir = name_to_idx[nm_r] if (nm_r and nm_r in name_to_idx) else -1
        cat_ir = pair_to_cat.get(frozenset((int(u), int(v))), -1)
        if corrige:
            edge_tuple_to_js_idx[(v, u, 0)] = len(edges_arr)
        edges_arr.append([
            node_idx[v],
            node_idx[u],
            om61,
            lm61,
            round(float(d.get("length", 50.0)), 3),
            round(spd_r, 2),
            round(float(next(iter(sc_graphs[3][v][u].values())).get("speed_kph", spd_r)) if sc_graphs[3].has_edge(v, u) else spd_r, 2),
            round(float(d.get("junction_delay", 3.5)), 3),
            float(CAP_PER_H.get(t_main_r, 300)),
            float(corrige["lanes"]) if corrige else 0.0,
            float(VOIES_DEFAUT.get(t_main_r, 1)),
            flags_r,
            round(float(HWY_REDIRECTION_PENALTY.get(t_main_r, 0.5)), 4),
            cat_ir,
            nm_ir,
            round(cap2_r, 1),
            round(cap1_r, 1),
            round(regional_bg_util(corrige, u in g0_nodes and v in g0_nodes, False), 4) if corrige else 0.0,
            round(regional_bg_util(corrige, u in g0_nodes and v in g0_nodes, True), 4) if corrige else 0.0,
            *retard_69(u, v),   # v73 : une rue inversée garde le retard relevé dans l'autre sens, comme dans scenario1
            round(lenteur(d), 4),
            *feu_73(v, u),
        ])

    com_l62, com_ix62 = liste_communes62()
    com62 = com62_paires(pairs_by_cat)
    od_com62 = {}
    od_payload = {}
    g_list = getattr(pairs_by_cat, "guided", None) or []
    for c_name in ("transit_pur", "echange_sortant", "echange_entrant", "interne"):
        plist = pairs_by_cat.get(c_name, [])
        w_list = get_cat_pair_weights(pairs_by_cat, c_name)
        aff_list = pair_l15_aff.get(c_name) or [0.0] * len(plist)
        r_aff_list = pair_rep_aff.get(c_name) or [0.0] * len(plist)
        p_cos_list = pair_pend_cos.get(c_name) or [0.0] * len(plist)
        dist_list = (pair_dist_m or {}).get(c_name) or [0] * len(plist)
        od_payload[c_name] = [
            [
                node_idx[o],
                node_idx[dest],
                round(float(aff_list[idx_p]) if idx_p < len(aff_list) else 0.0, 3),
                round(float(r_aff_list[idx_p]) if idx_p < len(r_aff_list) else 0.0, 3),
                round(float(p_cos_list[idx_p]) if idx_p < len(p_cos_list) else 0.0, 3),
                int(dist_list[idx_p]) if idx_p < len(dist_list) else 0,
                round(float(w_list[idx_p]) if idx_p < len(w_list) else 1.0, 6),
                (int(g_list[idx_p]) if (c_name == "transit_pur" and idx_p < len(g_list)) else 0),
                *champs_com62(com62[c_name][idx_p], com_ix62),
            ]
            for idx_p, (o, dest) in enumerate(plist)
            if o in node_idx and dest in node_idx
        ]

    sim_params = {
        "transit_equiv_units": round(float(params.get("transit_equiv_units", TRANSIT_EQUIV_UNITS)), 4),
        "insee_local_split": [
            float(INSEE_LOCAL_SPLIT["echange_sortant"]),
            float(INSEE_LOCAL_SPLIT["echange_entrant"]),
            float(INSEE_LOCAL_SPLIT["interne"]),
        ],
        "peak_demand_factor": float(PEAK_DEMAND_FACTOR),
        "demand_scale_h": round(float(params.get("demand_scale_h", DEMAND_SCALE_H_DEFAULT)), 4),
        "bpr_iters": int(BPR_ITERS),
        "feu_cycle_s": float(FEUX_73["cycle_s"]),
        "offpeak_iters": int(OFFPEAK_ITERS),
        "offpeak_demand_factor": float(OFFPEAK_DEMAND_FACTOR),
        "rho_cap": float(RHO_CAP), **RETARDS_69["parametres"],
        "loc_a": LOC_A, "loc_b": LOC_B, "loc_c": LOC_C, "loc_rho0": LOC_RHO0,
        "str_a": STR_A, "str_b": STR_B, "str_c": STR_C, "str_rho0": STR_RHO0,
        "cross_k": CROSS_K, "cross_rho": CROSS_RHO,
        "oneway_junction_factor": ONEWAY_JUNCTION_FACTOR,
        "oneway_static_jdel_factor": float(ONEWAY_STATIC_JDEL_FACTOR),
        "oneway_shear_factor": float(ONEWAY_SHEAR_FACTOR),
        "sb_oneway_transit_pen": float(SB_ONEWAY_TRANSIT_PEN),
        "calm_transit_pen": float(CALM_TRANSIT_PEN),
        "shear_t0": SHEAR_T0, "shear_qref": SHEAR_QREF, "shear_exp": SHEAR_EXP,
        "shear_base": SHEAR_BASE, "shear_rho": SHEAR_RHO, "shear_max": SHEAR_MAX_S,
        "conf_t0": CONFLICT_T0, "conf_qref": CONFLICT_QREF, "conf_max": CONFLICT_MAX_S,
        "hierarchy_weight": float(HIERARCHY_REDIRECTION_WEIGHT),
        "modal_shift_threshold": float(MODAL_SHIFT_THRESHOLD),
        "modal_shift_elasticity": float(MODAL_SHIFT_ELASTICITY),
        "modal_shift_cong_sens": float(MODAL_SHIFT_CONG_SENS),
        "modal_shift_max": float(MODAL_SHIFT_MAX),
        "ms_cap_k": float(MS_CAP_K),
        "l15_gt_rel_gain": float(L15_GT_REL_GAIN),
        "rep_dt_bus_rel": round(float(params.get("rep_dt_bus_rel", 0.0)), 4),
        "evap_cairns_rate": float(EVAP_CAIRNS_RATE),
        "evap_trigger_pen": float(EVAP_TRIGGER_PEN),
        "theta_edp": float(THETA_EDP),
        "car_ref_speed_kmh": float(CAR_REF_SPEED_KMH),
        "car_access_min": float(CAR_ACCESS_MIN),
        "edp_access_min": float(EDP_ACCESS_MIN),
        "edp_v_bike": float(BIKE_V_KMH),
        "edp_v_trott": float(EDPM_V_KMH),
        "edp_w_trott": float(EDPM_W_TROTT),
        "edp_phi_car": float(EDPM_PHI_CAR),
        "edp_bike_min_km": float(BIKE_DIST_MIN_KM),
        "edp_bike_max_km": float(BIKE_DIST_MAX_KM),
        "trot_min_km": float(TROTT_DIST_MIN_KM),
        "trot_max_km": float(TROTT_DIST_MAX_KM),
        "edp_comfort": [float(x) for x in K_EDP_COMFORT],
        "edp_lambda": [
            [float(EDP_LAMBDA_SC.get(sc, {}).get(c_name, 1.0)) for c_name in
             ("transit_pur", "echange_sortant", "echange_entrant", "interne")]
            for sc in range(4)
        ],
        "edp_lambda_levels": {
            niv: [
                [float(lam_n.get(sc, {}).get(c_name, 1.0)) for c_name in ("transit_pur", "echange_sortant", "echange_entrant", "interne")]
                for sc in range(4)
            ] for niv, lam_n in EDP_LAMBDA_LEVELS.items()
        },
        "niveau_velo": NIVEAU_VELO,
        "edp_rep_comfort": float(K_EDP_REP_BIKE),
        "edp_asc": [
            float(EDP_ASC_CAP["transit_pur"]),
            float(EDP_ASC_CAP["echange_sortant"]),
            float(EDP_ASC_CAP["echange_entrant"]),
            float(EDP_ASC_CAP["interne"]),
        ],
        "l15_max_capture": [
            float(L15_MAX_CAPTURE["transit_pur"]),
            float(L15_MAX_CAPTURE["echange_sortant"]),
            float(L15_MAX_CAPTURE["echange_entrant"]),
            float(L15_MAX_CAPTURE["interne"]),
        ],
        "l15_bg_relief": float(L15_BG_RELIEF),
        "rep_calm_kmh": float(REP_CALM_KMH),
        "rep_keep_cap_factor": float(REP_KEEP_CAP_FACTOR),
        "rep_oneway_jdel_factor": float(REP_ONEWAY_JDEL_FACTOR),
        "rep_vhugo_jdel_factor": float(REP_VHUGO_JDEL_FACTOR),
        "rep_bus_uvp_peak": float(REP_BUS_UVP_PEAK),
        "rep_bus_uvp_offpeak": float(REP_BUS_UVP_OFFPEAK),
        "rep_bus_mixed_max_kmh": float(REP_BUS_MIXED_MAX_KMH),
        "rep_bus_free_kmh": float(REP_BUS_FREE_KMH),
        "rep_bus_signal_factor": float(REP_BUS_SIGNAL_FACTOR),
        "rep_bus_stop_dwell_s": float(REP_BUS_STOP_DWELL_S),
        "rep_corridor_max_capture": [
            float(REP_CORRIDOR_MAX_CAPTURE["transit_pur"]),
            float(REP_CORRIDOR_MAX_CAPTURE["echange_sortant"]),
            float(REP_CORRIDOR_MAX_CAPTURE["echange_entrant"]),
            float(REP_CORRIDOR_MAX_CAPTURE["interne"]),
        ],
        "apaise_kmh": float(APAISE_KMH),
        "wardrop_mode": str(params.get("wardrop_mode", WARDROP_MODE)),
        "bilan_min_tr_pen_pct": float(BILAN_MIN_TR_PEN_PCT),
        "bilan_min_veh_com_drop_pct": float(BILAN_MIN_VEH_COM_DROP_PCT),
        "bilan_min_bypass_gain_pts": float(BILAN_MIN_BYPASS_GAIN_PTS),
        "bilan_min_quartiers_drop_pct": float(BILAN_MIN_QUARTIERS_DROP_PCT),
        "bilan_max_interne_pen_pct": float(BILAN_MAX_INTERNE_PEN_PCT),
        "bilan_max_desserte_pen_pct": float(BILAN_MAX_DESSERTE_PEN_PCT),
        "bilan_max_sortant_pen_pct": float(BILAN_MAX_SORTANT_PEN_PCT),
        "local_ref_equiv_units": float(LOCAL_REF_EQUIV_UNITS),
        "exclude_mwy_commune": bool(params.get("exclude_mwy", EXCLUDE_MOTORWAY_FROM_COMMUNE)),
        "min_commune_touch_m": float(MIN_COMMUNE_TOUCH_M),
        "pendular_dir_boost": float(PENDULAR_DIR_BOOST),
        "freight_incompressible_share": float(FREIGHT_INCOMPRESSIBLE_SHARE),
        "default_period_mode": str(params.get("period_mode", "peak")),
    }

    od_com62.update({c_n: {str(i): [[com_ix62.get(o, -1), com_ix62.get(d_, -1), sh] for o, d_, sh in z] for i, z in enumerate(zz) if len(z) > 1} for c_n, zz in com62.items()})
    # Référence exacte du solveur Python sur S0..S3 (permet au navigateur de vérifier et afficher la parité Python <-> JS)
    py_bench = {"off": [], "pk": []}
    for s_i, r_sc in enumerate(results):
        ev_o = r_sc.get("res") or {}
        py_bench["off"].append([
            round(float(ev_o.get("transit_pur", 0.0)), 2),
            round(float(ev_o.get("echange_sortant", 0.0)), 2),
            round(float(ev_o.get("echange_entrant", 0.0)), 2),
            round(float(ev_o.get("interne", 0.0)), 2),
            round(float(ev_o.get("veh_commune_h", 0.0)), 1),
            round(float(ev_o.get("veh_km_urbain_h", 0.0)), 1),
        ])
        if peak_results and s_i < len(peak_results):
            ev_p = peak_results[s_i].get("res_peak") or {}
            py_bench["pk"].append([
                round(float(ev_p.get("transit_pur", 0.0)), 2),
                round(float(ev_p.get("echange_sortant", 0.0)), 2),
                round(float(ev_p.get("echange_entrant", 0.0)), 2),
                round(float(ev_p.get("interne", 0.0)), 2),
                round(float(ev_p.get("veh_commune_h", 0.0)), 1),
                round(float(ev_p.get("veh_km_urbain_h", 0.0)), 1),
            ])

    return {
        "nodes": nodes_arr,
        "names": street_names,
        "edges": edges_arr,
        "od": od_payload,
        "communes": com_l62,
        "od_communes": od_com62,
        "params": sim_params,
        "py_bench": py_bench,
        "bench_cfg": {
            "l15": bool(params.get("ligne_15", False)),
            "rep_ow": bool(params.get("republique_ow", False)),
            "rep_parvis": bool(params.get("republique_parvis", False)),
            "wardrop_mode": str(params.get("wardrop_mode", WARDROP_MODE)),
            "peak_period_mode": str(params.get("period_mode", "peak")),
        },
        "niveaux_velo": params.get("niveaux_velo") or None,
        "multiseed": multiseed_summary or None,
        "sensitivity": params.get("sens_summary") or None,
        "audit": audit_summary or None,
        "sources_registry": build_sources_transparency_registry(params),
        "initial_live_rules": params.get("initial_live_rules") or [],
        "forbidden_turns": [
            [edge_tuple_to_js_idx[a], edge_tuple_to_js_idx[b]]
            for a, b in (G_full.graph.get("turn_bans_uvk") or ())
            if USE_TURN_RESTRICTIONS and (a in edge_tuple_to_js_idx) and (b in edge_tuple_to_js_idx)
        ],
        "border_gates": [
            {
                "in_e": [edge_tuple_to_js_idx[ek] for ek in b.get("in_edges", ()) if ek in edge_tuple_to_js_idx],
                "out_e": [edge_tuple_to_js_idx[ek] for ek in b.get("out_edges", ()) if ek in edge_tuple_to_js_idx],
            }
            for b in (grouped_borders or [])
        ],
    }


def build_map(G_full, G0, poly, results, peak_results, df, params, borders, acc_rows, rues,
              edge_block, blocks_info, pois, manual_applied, pairs_by_cat=None, inside_nodes=None,
              pair_l15_aff=None, rep_info=None, pair_rep_aff=None, multiseed_summary=None,
              pair_pend_cos=None, pair_dist_m=None, audit_summary=None):
    from folium.plugins import PolyLineTextPath

    gdf = ox.graph_to_gdfs(G_full, nodes=False).reset_index()
    geom, names = {}, {}
    for u, v, g, nm in zip(gdf["u"], gdf["v"], gdf["geometry"],
                           gdf["name"] if "name" in gdf else [None] * len(gdf)):
        key = frozenset((u, v))
        if key not in geom:
            geom[key] = g
            names[key] = street_name({"name": nm}) or "(sans nom)"

    minx, miny, maxx, maxy = poly.bounds
    lat_c, lon_c = (miny + maxy) / 2, (minx + maxx) / 2

    m = folium.Map(location=[lat_c, lon_c], zoom_start=14, tiles=None, control_scale=True)
    folium.TileLayer(tiles=ESRI_STREET, attr="Tiles &copy; Esri",
                     name="Esri World Street Map (par défaut)", show=True).add_to(m)
    folium.TileLayer(tiles=ESRI_GRAY, attr="Tiles &copy; Esri",
                     name="Esri Fond gris clair", show=False).add_to(m)
    folium.TileLayer(tiles=ESRI_IMAGERY, attr="Tiles &copy; Esri",
                     name="Esri Vue aérienne", show=False).add_to(m)
    folium.TileLayer(tiles=OPENTOPO, attr="&copy; OpenStreetMap contributors, SRTM",
                     name="OpenTopoMap", show=False).add_to(m)

    gdf["cat"] = ["structurant" if (hw_types({"highway": h}) & STRUCTURANT) else "autre"
                  for h in gdf["highway"]]
    gdf["nom"] = [names[frozenset((u, v))] for u, v in zip(gdf.u, gdf.v)]
    gdf["vitesse"] = gdf["speed_kph"].fillna(30).round(0).astype(int).astype(str) + " km/h"
    gdf["pair"] = [frozenset((u, v)) for u, v in zip(gdf.u, gdf.v)]
    gdf = gdf.drop_duplicates(subset=["pair", "cat"]).drop(columns=["pair"])
    for cat, titre, st in (
            ("autre", "Réseau viaire (gris)", dict(color="#8a8a8a", weight=2, opacity=0.85)),
            ("structurant", "Axes structurants (bleu foncé)", dict(color="#0b2a6f", weight=6, opacity=0.95))):
        sub = gdf[gdf.cat == cat][["nom", "vitesse", "geometry"]]
        if sub.empty:
            continue
        folium.GeoJson(
            sub.to_json(), name=titre, style_function=lambda _f, st=st: st,
            highlight_function=lambda _f: {"weight": 8, "color": "#f59e0b"},
            tooltip=folium.GeoJsonTooltip(fields=["nom", "vitesse"],
                                          aliases=["Rue :", "Vitesse actuelle :"], sticky=True),
        ).add_to(m)

    catalog = build_street_catalog(G_full, results, peak_results, edge_block, blocks_info, acc_rows, pois)
    catalog_for_js = [{k: v for k, v in item.items() if k != "geom"} for item in catalog]

    enjeu_recs = []
    for item in catalog:
        t = (item["enjeu"] / 100.0) ** 0.85
        enjeu_recs.append(dict(
            geometry=item["geom"],
            color=lerp_color("#fef08a", "#991b1b", t),
            weight=2.5 + 5.5 * t,
            opacity=0.9,
            nom=item["nom"],
            info=f"{item['enjeu']}/100 ({item['n_acc']} victimes BAAC, {len(item['pois'])} équip.)",
        ))
    enjeu_layer = to_geojson_layer(enjeu_recs, "layer_enjeu", ["nom", "info"],
                                   ["Rue :", "Score d'enjeu :"])
    enjeu_layer.add_to(m)

    sb_fg = folium.FeatureGroup(name="layer_superblocks", show=False, control=False)
    # Tracé du Canal Saint-Denis (limite Ouest du périmètre intégral des Superblocks à l'Est du Canal)
    first_b = next(iter(blocks_info.values()), None)
    canal_pts_map = (first_b.get("canal_coords") if first_b else None) or [
        [lat_v, lon_v] for lat_v, lon_v in CANAL_ST_DENIS_COORDS
    ]
    if len(canal_pts_map) >= 2:
        folium.PolyLine(
            canal_pts_map, color="#ffffff", weight=9, opacity=0.85, interactive=False
        ).add_to(sb_fg)
        folium.PolyLine(
            canal_pts_map,
            color="#0284c7",
            weight=5,
            opacity=0.92,
            tooltip="Canal Saint-Denis — Limite Ouest : 100 % du territoire communal à l'Est du Canal est découpé en mailles proportionnées",
        ).add_to(sb_fg)

    for _, binfo in blocks_info.items():
        area_txt = f"{binfo.get('area_ha', 0.0):.1f}".replace(".", ",") + " ha"
        if binfo["hull"]:
            folium.Polygon(
                locations=binfo["hull"],
                color=binfo["color"],
                weight=2.2,
                dash_array="6,4",
                fill=True,
                fill_color=binfo["color"],
                fill_opacity=0.14,
                interactive=False,
            ).add_to(sb_fg)
        folium.Marker(
            [binfo["lat"], binfo["lon"]],
            tooltip=(
                f"{binfo['label']} — {area_txt} "
                f"({binfo.get('n_streets', 0)} tronçons internes apaisables, secteur Est du Canal)"
            ),
            icon=folium.DivIcon(
                html=(
                    f'<div style="background:rgba(255,255,255,0.94);border:1.5px solid {binfo["color"]};'
                    f'color:{binfo["color"]};border-radius:10px;padding:1px 6px;font:bold 9.5px Arial;'
                    f'white-space:nowrap;transform:translate(-50%,-50%);box-shadow:0 1px 3px rgba(0,0,0,.28)">'
                    f'{html.escape(binfo["label"])} <span style="font-weight:normal;color:#334155">&middot; {area_txt}</span></div>'
                ),
                icon_size=(0, 0),
            ),
        ).add_to(sb_fg)

    sb_recs = []
    for item in catalog:
        if item["block_id"] > 0:
            b_ha = blocks_info.get(item["block_id"], {}).get("area_ha", 0.0)
            sb_recs.append(dict(
                geometry=item["geom"],
                color=item["block_color"],
                weight=3.4,
                opacity=0.88,
                nom=item["nom"],
                info=f"{item['block_label']} ({b_ha:.1f} ha, Est du Canal) — transit S0 : {item['tr0']} trajets",
            ))
    if sb_recs:
        gj_sb = gpd.GeoDataFrame(sb_recs, geometry="geometry", crs="EPSG:4326")
        folium.GeoJson(
            gj_sb.to_json(),
            style_function=lambda f: {
                "color": f["properties"]["color"],
                "weight": f["properties"]["weight"],
                "opacity": f["properties"]["opacity"],
            },
            highlight_function=lambda f: {"weight": 8, "color": "#f59e0b"},
            tooltip=folium.GeoJsonTooltip(fields=["nom", "info"], aliases=["Rue :", "Maille :"], sticky=True),
        ).add_to(sb_fg)
    sb_fg.add_to(m)

    # Couche cartographique du Métro Ligne 15 (Grand Paris Express — axe Est-Ouest)
    fg_l15 = folium.FeatureGroup(name="metro_ligne_15", show=bool(params.get("ligne_15", False)), control=False)
    folium.PolyLine(
        L15_TRACE_COORDS, color="#ffffff", weight=8, opacity=0.85, interactive=False
    ).add_to(fg_l15)
    folium.PolyLine(
        L15_TRACE_COORDS,
        color="#a21caf",
        weight=4.5,
        opacity=0.95,
        dash_array="9,6",
        tooltip="Métro Ligne 15 (Grand Paris Express) — Rocade Est-Ouest : Pleyel ↔ Stade de France/Landy ↔ Mairie ↔ Fort d'Aubervilliers",
    ).add_to(fg_l15)
    for st_l15 in L15_STATIONS:
        folium.Marker(
            [st_l15["lat"], st_l15["lon"]],
            tooltip=f"Gare Ligne 15 : {st_l15['nom']} ({st_l15['corresp']})",
            icon=folium.DivIcon(
                html=(
                    f'<div style="display:inline-flex;align-items:center;gap:4px;background:#ffffff;'
                    f'border:2px solid #a21caf;border-radius:12px;padding:1px 6px;font:bold 10px Arial;'
                    f'color:#581c87;white-space:nowrap;transform:translate(-50%,-50%);'
                    f'box-shadow:0 1px 4px rgba(0,0,0,.35)">'
                    f'<span style="background:#a21caf;color:#fff;border-radius:8px;padding:0 4px;font-size:9.5px">M15</span>'
                    f'{html.escape(st_l15["nom"])}</div>'
                ),
                icon_size=(0, 0),
            ),
        ).add_to(fg_l15)
    fg_l15.add_to(m)

    # Couches cartographiques du Projet départemental RD 20 — Avenue de la République :
    #   1) Voie circulation générale à sens unique Mairie -> Quatre-Chemins (orange #ea580c, flèches ►)
    #   2) Voie réservée aux BUS à contre-sens Quatre-Chemins -> Mairie (bleu RATP #0284c7 rive NE, flèches ◄)
    #   3) Piste cyclable large à double sens séparée (vert #16a34a rive sud-ouest, côté numéros pairs)
    #   4) Sous-couche optionnelle Étude de pôle M15 : parvis Mairie piétonnisé + report rue Ferragus
    rep_info = rep_info or {}
    rep_keep_list = sorted(rep_info.get("keep", ()))
    rep_forbid_list = sorted(rep_info.get("forbid", ()))
    rep_parvis_list = sorted(rep_info.get("parvis", ()))
    rep_ferragus_pairs = set(rep_info.get("ferragus_pairs", ()))

    fg_rep = folium.FeatureGroup(
        name="republique_rd20", show=bool(params.get("republique_ow", False)), control=False
    )
    fg_rep_parvis = folium.FeatureGroup(
        name="republique_parvis_mairie",
        show=bool(params.get("republique_ow", False) and params.get("republique_parvis", False)),
        control=False,
    )

    for u_r, v_r, k_r in rep_keep_list:
        if not G_full.has_edge(u_r, v_r, k_r):
            continue
        d_r = G_full[u_r][v_r][k_r]
        pts_r = geom_to_latlon_coords(d_r.get("geometry")) or [
            [G_full.nodes[u_r]["y"], G_full.nodes[u_r]["x"]],
            [G_full.nodes[v_r]["y"], G_full.nodes[v_r]["x"]],
        ]
        # 1. Piste cyclable large bidirectionnelle séparée (rive sud-ouest = droite dans le sens Mairie -> 4C, +6,5 m)
        pts_cycle_sw = offset_latlon_polyline(pts_r, 6.5)
        folium.PolyLine(
            pts_cycle_sw,
            color="#16a34a",
            weight=3.8,
            opacity=0.92,
            tooltip="Projet RD 20 — Piste cyclable large à DOUBLE SENS séparée (rive sud-ouest, numéros pairs : Métro Mairie ↔ Métro 4-Chemins)",
        ).add_to(fg_rep)

        # 2. File unique de circulation générale apaisée (Mairie -> Quatre-Chemins)
        line_r = folium.PolyLine(
            pts_r,
            color="#ea580c",
            weight=5.5,
            opacity=0.94,
            tooltip="Projet RD 20 — Circulation générale (1 voie apaisée) : SENS UNIQUE Mairie → Quatre-Chemins",
        )
        line_r.add_to(fg_rep)
        PolyLineTextPath(
            line_r,
            "        \u25ba        ",
            repeat=True,
            offset=4,
            attributes={"fill": "#ffffff", "font-size": "12", "font-weight": "bold"},
        ).add_to(fg_rep)

    # 3. Voie réservée aux BUS à contre-sens (Quatre-Chemins -> Mairie, rive nord-est)
    for u_b, v_b, k_b in rep_forbid_list:
        if not G_full.has_edge(u_b, v_b, k_b):
            continue
        d_b = G_full[u_b][v_b][k_b]
        pts_b = geom_to_latlon_coords(d_b.get("geometry")) or [
            [G_full.nodes[u_b]["y"], G_full.nodes[u_b]["x"]],
            [G_full.nodes[v_b]["y"], G_full.nodes[v_b]["x"]],
        ]
        # Dans le sens 4C -> Mairie, la rive nord-est est à droite (+6,5 m)
        pts_bus_ne = offset_latlon_polyline(pts_b, 6.5)
        line_bus = folium.PolyLine(
            pts_bus_ne,
            color="#0284c7",
            weight=4.8,
            opacity=0.95,
            dash_array="8,5",
            tooltip="Projet RD 20 — VOIE RÉSERVÉE AUX BUS À CONTRE-SENS (Quatre-Chemins → Mairie d'Aubervilliers, interdite aux voitures)",
        )
        line_bus.add_to(fg_rep)
        PolyLineTextPath(
            line_bus,
            "          \u25ba          ",
            repeat=True,
            offset=4,
            attributes={"fill": "#e0f2fe", "font-size": "11", "font-weight": "bold"},
        ).add_to(fg_rep)

    if rep_keep_list or rep_forbid_list:
        mid_rep_lat = 0.5 * (MAIRIE_COORDS[0] + QUATRE_CHEMINS_COORDS[0])
        mid_rep_lon = 0.5 * (MAIRIE_COORDS[1] + QUATRE_CHEMINS_COORDS[1])
        folium.Marker(
            [mid_rep_lat, mid_rep_lon],
            tooltip="Coupe RD 20 (CD93 / Aubervilliers) : 1 voie auto Mairie→4C + 1 voie BUS dédiée à contre-sens 4C→Mairie + piste cyclable 2 sens rive SO",
            icon=folium.DivIcon(
                html=(
                    '<div style="background:rgba(255,255,255,0.95);border:1.5px solid #0284c7;border-radius:10px;'
                    'padding:1px 6px;font:bold 9px Arial;color:#0f172a;white-space:nowrap;transform:translate(-50%,-50%);'
                    'box-shadow:0 1px 3px rgba(0,0,0,.3)">'
                    '<span style="color:#ea580c">Auto 1&rarr;</span> &middot; '
                    '<span style="color:#0284c7">&larr; BUS réservé</span> &middot; '
                    '<span style="color:#15803d">Piste vélo 2&harr;</span></div>'
                ),
                icon_size=(0, 0),
            ),
        ).add_to(fg_rep)
        folium.Marker(
            list(MAIRIE_COORDS),
            tooltip="Mairie d'Aubervilliers / Av. Victor Hugo : départ sens unique auto → 4-Chemins & débouché de la voie BUS à contre-sens (carrefour V. Hugo décongestionné)",
            icon=folium.DivIcon(
                html=(
                    '<div style="background:#ea580c;color:#fff;border:2px solid #fff;border-radius:10px;'
                    'padding:1px 6px;font:bold 9.5px Arial;white-space:nowrap;transform:translate(-50%,-50%);'
                    'box-shadow:0 1px 3px rgba(0,0,0,.35)">Mairie : Auto &rarr; 4C | &larr; Arrivée BUS</div>'
                ),
                icon_size=(0, 0),
            ),
        ).add_to(fg_rep)
        folium.Marker(
            list(QUATRE_CHEMINS_COORDS),
            tooltip="Quatre-Chemins (M7) : entrée réservée aux BUS à contre-sens (→ Mairie) et piste cyclable 2 sens ; voitures interdites vers Mairie",
            icon=folium.DivIcon(
                html=(
                    '<div style="background:#0369a1;color:#fff;border:2px solid #fff;border-radius:10px;'
                    'padding:1px 6px;font:bold 9.5px Arial;white-space:nowrap;transform:translate(-50%,-50%);'
                    'box-shadow:0 1px 3px rgba(0,0,0,.35)">4-Chemins : Voie BUS &rarr; Mairie (&#9940; auto)</div>'
                ),
                icon_size=(0, 0),
            ),
        ).add_to(fg_rep)
    fg_rep.add_to(m)

    # 4. Sous-couche « Étude de pôle M15 : piétonnisation du parvis devant la Mairie & report rue Ferragus »
    for u_p, v_p, k_p in rep_parvis_list:
        if not G_full.has_edge(u_p, v_p, k_p):
            continue
        pts_p = geom_to_latlon_coords(G_full[u_p][v_p][k_p].get("geometry")) or [
            [G_full.nodes[u_p]["y"], G_full.nodes[u_p]["x"]],
            [G_full.nodes[v_p]["y"], G_full.nodes[v_p]["x"]],
        ]
        folium.PolyLine(
            pts_p,
            color="#15803d",
            weight=7,
            opacity=0.92,
            dash_array="4,6",
            tooltip="Étude de pôle Gare M15 — Barreau piétonnisé devant la Mairie (maintien BUS & vélos uniquement, report auto par rue Ferragus)",
        ).add_to(fg_rep_parvis)
    for pair_f in rep_ferragus_pairs:
        if pair_f in geom:
            pts_f = geom_to_latlon_coords(geom[pair_f])
            if len(pts_f) >= 2:
                folium.PolyLine(
                    pts_f,
                    color="#d97706",
                    weight=5.5,
                    opacity=0.92,
                    tooltip="Étude de pôle Gare M15 — Rue Ferragus : itinéraire de report entre l'Av. Victor Hugo et l'Av. de la République",
                ).add_to(fg_rep_parvis)
    fg_rep_parvis.add_to(m)

    cfg = {
        "mod": [],
        "all": [enjeu_layer.get_name(), sb_fg.get_name()],
        "enjeu": enjeu_layer.get_name(),
        "superblocks": sb_fg.get_name(),
    }
    for i, r in enumerate(results):
        mod = None
        if i > 0:
            mod = folium.FeatureGroup(name=f"mod{i}", show=False, control=False)
            if i == 1:
                recs = []
                for key in {frozenset((u, v)) for u, v, _k, _s in r["oneway"]}:
                    if key in geom:
                        recs.append(dict(geometry=geom[key], color="#e11d1d", weight=5, opacity=0.9,
                                         nom=names[key], info="Sens unique anti-transit + double-sens cyclable (S1)"))
                if recs:
                    gj = gpd.GeoDataFrame(recs, geometry="geometry", crs="EPSG:4326")
                    folium.GeoJson(gj.to_json(),
                                   style_function=lambda f: {"color": "#e11d1d", "weight": 5, "opacity": 0.9},
                                   tooltip=folium.GeoJsonTooltip(fields=["nom", "info"],
                                                                 aliases=["Rue :", ""], sticky=True)).add_to(mod)
                seen = set()
                for u, v, k, nom in r["oneway"]:
                    if (u, v, k) in seen or not G0.has_edge(u, v, k):
                        continue
                    seen.add((u, v, k))
                    g = G0[u][v][k].get("geometry")
                    pts = geom_to_latlon_coords(g) or [
                        [G0.nodes[u]["y"], G0.nodes[u]["x"]],
                        [G0.nodes[v]["y"], G0.nodes[v]["x"]],
                    ]
                    line = folium.PolyLine(pts[::-1], color="#e11d1d", weight=5, opacity=0.0,
                                           tooltip=f"SENS UNIQUE + DOUBLE-SENS CYCLABLE (S1) : {nom} - sens voiture de la flèche")
                    line.add_to(mod)
                    PolyLineTextPath(line, "      \u25ba      ", repeat=True, offset=5,
                                     attributes={"fill": "#ffffff", "font-size": "13",
                                                 "font-weight": "bold"}).add_to(mod)
            else:
                if i == 3:
                    seen, recs = set(), []
                    for u, v, k, d in r["G"].edges(keys=True, data=True):
                        key = frozenset((u, v))
                        if key in seen or key not in geom or d.get("speed_kph", 99) > APAISE_KMH or is_structurant(d):
                            continue
                        seen.add(key)
                        recs.append(dict(geometry=geom[key], nom=names[key],
                                         info=f"Zone {APAISE_KMH} km/h ciblée (S3)"))
                    if recs:
                        gj = gpd.GeoDataFrame(recs, geometry="geometry", crs="EPSG:4326")
                        folium.GeoJson(gj.to_json(),
                                       style_function=lambda f: {"color": "#16a34a", "weight": 4, "opacity": 0.65},
                                       tooltip=folium.GeoJsonTooltip(fields=["nom", "info"],
                                                                     aliases=["Rue :", ""], sticky=True)).add_to(mod)
                recs = []
                for u, v in r["filters"]:
                    key = frozenset((u, v))
                    if key in geom:
                        recs.append(dict(geometry=geom[key], nom=names[key], info="Filtre modal (perméable aux vélos)"))
                if recs:
                    gj = gpd.GeoDataFrame(recs, geometry="geometry", crs="EPSG:4326")
                    folium.GeoJson(gj.to_json(),
                                   style_function=lambda f: {"color": "#e11d1d", "weight": 7, "opacity": 0.95},
                                   tooltip=folium.GeoJsonTooltip(fields=["nom", "info"],
                                                                 aliases=["Rue :", ""], sticky=True)).add_to(mod)
                for u, v in r["filters"]:
                    key = frozenset((u, v))
                    if key not in geom:
                        continue
                    p = geom[key].interpolate(0.5, normalized=True)
                    folium.Marker(
                        [p.y, p.x],
                        tooltip=f"FILTRE MODAL : {names[key]} - voitures bloquées, piétons/vélos/secours passent",
                        icon=folium.DivIcon(
                            html='<div style="width:24px;height:24px;border-radius:4px;background:#e11d1d;'
                                 'color:#fff;font:bold 16px/24px Arial;text-align:center;border:2px solid #fff;'
                                 'box-shadow:0 0 4px #000;">\u2715</div>',
                            icon_size=(24, 24), icon_anchor=(12, 12))).add_to(mod)
            mod.add_to(m)
            cfg["all"].append(mod.get_name())
        cfg["mod"].append(mod.get_name() if mod else None)

    st = gdf[(gdf.cat == "structurant") & (gdf.nom != "(sans nom)")].copy()
    st["len"] = st.geometry.to_crs(2154).length
    tot = st.groupby("nom")["len"].sum()
    lab = folium.FeatureGroup(name="Noms des grands axes")
    for nom in tot[tot > 400].index:
        g = st[st.nom == nom].sort_values("len", ascending=False).iloc[0].geometry
        p = g.interpolate(0.5, normalized=True)
        folium.Marker([p.y, p.x], icon=folium.DivIcon(
            html=f'<div style="font:600 11px Arial;color:#0b2a6f;white-space:nowrap;'
                 f'text-shadow:-1px -1px 0 #fff,1px -1px 0 #fff,-1px 1px 0 #fff,1px 1px 0 #fff;'
                 f'transform:translate(-50%,-50%);">{html.escape(nom)}</div>', icon_size=(0, 0))).add_to(lab)
    lab.add_to(m)
    folium.LayerControl(collapsed=True, position="bottomright").add_to(m)

    fgb = folium.FeatureGroup(name="frontieres", show=False, control=False)
    def _is_a86_border(b_item):
        return (b_item.get("type") == "motorway") or ("a86" in _norm_ascii(b_item.get("nom", "")))

    tot_in = sum(b["entrant_mes"] if b["entrant_mes"] is not None else b["entrant_est"] for b in borders)
    tot_out = sum(b["sortant_mes"] if b["sortant_mes"] is not None else b["sortant_est"] for b in borders)
    _urb = [b for b in borders if not _is_a86_border(b)]
    tot_in, tot_out = total_portes(borders, "in"), total_portes(borders, "out")
    urb_in, urb_out = total_portes(_urb, "in"), total_portes(_urb, "out")
    a86_in = tot_in - urb_in
    a86_out = tot_out - urb_out
    grouped_borders = _merge_borders(borders, dist_threshold_m=BORDER_CORRIDOR_MERGE_M)
    _f15 = lambda b: 1.0 - compute_border_l15_relief_pct(b, lon_center=lon_c) / 100.0
    tot_in_l15, tot_out_l15 = total_portes(borders, "in", _f15), total_portes(borders, "out", _f15)

    max_vol = max(
        [1] + [
            (b["entrant_mes"] if b["entrant_mes"] is not None else b["entrant_est"]) +
            (b["sortant_mes"] if b["sortant_mes"] is not None else b["sortant_est"])
            for b in grouped_borders
        ]
    )
    fk = lambda x: f"{x / 1000:.1f}".replace(".", ",") + " k" if x >= 1000 else str(int(round(x)))

    border_rows_html = []
    for idx, b in enumerate(grouped_borders, 1):
        ent = b["entrant_mes"] if b["entrant_mes"] is not None else b["entrant_est"]
        sor = b["sortant_mes"] if b["sortant_mes"] is not None else b["sortant_est"]
        rel_pct = compute_border_l15_relief_pct(b, lon_center=lon_c)
        mes = b["source"] != "estimation"
        fi_e, fi_s = _fiab_porte(b, "in"), _fiab_porte(b, "out")
        co_e, co_s = FIAB[fi_e]["col"], FIAB[fi_s]["col"]
        pre_e = "" if (b.get("entrant_mes") is not None or b.get("mes_in")) else "~"
        pre_s = "" if (b.get("sortant_mes") is not None or b.get("mes_out")) else "~"
        or_e = b.get("src_in") or ("relevé saisi : " + str(b["source"]) if mes else "")
        or_s = b.get("src_out") or ("relevé saisi : " + str(b["source"]) if mes else "")
        col_g = max(((ent, co_e), (sor, co_s)))[1]
        tw = 2 + 7 * ((ent + sor) / max_vol) ** 0.5
        label_axe = b["nom"] if b["nom"] != "(sans nom)" else f"Voie non nommée #{idx}"
        l15_tip = f" | Avec Ligne 15 : -{rel_pct:.0f}% Est-Ouest" if rel_pct >= 3.0 else ""

        for g_line in b["geoms"]:
            folium.GeoJson(
                {"type": "Feature", "properties": {}, "geometry": mapping(g_line)},
                style_function=lambda _f, tw=tw, cg=col_g: {"color": cg, "weight": tw, "opacity": 0.85},
                tooltip=_tip_porte57(label_axe, ent, sor, pre_e, pre_s, fi_e, fi_s, or_e, or_s, l15_tip),
            ).add_to(fgb)

        if b["nom"] != "(sans nom)" or (ent + sor) >= 2000:
            short_name = label_axe if len(label_axe) <= 24 else label_axe[:22] + "…"
            # Signale explicitement quand une artère majeure (trunk/primary) n'est franchie que dans un sens
            # parce que la chaussée opposée longe la limite communale côté voisin (ex. Av. Jean Jaurès / Pantin).
            is_split_oneway = (not mes) and (b["type"] in ("trunk", "primary")) and ((ent == 0) ^ (sor == 0))
            ent_lbl = "&#8595;hors lim." if (is_split_oneway and ent == 0) else f"{_pt57(co_e)}&#8595;{pre_e}{fk(ent)}"
            sor_lbl = "&#8593;hors lim." if (is_split_oneway and sor == 0) else f"{_pt57(co_s)}&#8593;{pre_s}{fk(sor)}"
            split_tip = " | chaussée opposée hors limite communale (OSM)" if is_split_oneway else ""
            folium.Marker(
                [b["lat"], b["lon"]],
                tooltip=_tip_porte57(label_axe, ent, sor, pre_e, pre_s, fi_e, fi_s, or_e, or_s, split_tip + l15_tip),
                icon=folium.DivIcon(
                    html=(
                        f'<div style="display:inline-block;background:rgba(255,255,255,0.96);'
                        f'border:2px solid {col_g};border-radius:4px;padding:1px 5px;'
                        f'font:600 10px/1.25 Arial;color:#0f172a;white-space:nowrap;'
                        f'box-shadow:0 1px 3px rgba(0,0,0,.35);transform:translate(-50%,-50%);">'
                        f'<span style="color:#0e7490">{html.escape(short_name)}</span><br>'
                        f'{ent_lbl} &nbsp;{sor_lbl}</div>'
                    ),
                    icon_size=(0, 0),
                ),
            ).add_to(fgb)

        is_a86_g = _is_a86_border_row(b)
        sim_in0 = int(round(float(b.get("sim_in_h", 0.0))))
        sim_out0 = int(round(float(b.get("sim_out_h", 0.0))))
        a86_tag = " <span style='font-size:9px;color:#64748b'>[A86]</span>" if is_a86_g else ""
        if (b["nom"] != "(sans nom)" or (ent + sor) >= 6000) and len(border_rows_html) < 18:
            border_rows_html.append(
                f"<tr class='brow_tr' data-gidx='{idx - 1}' data-ent='{ent}' data-sor='{sor}' data-pre-e='{pre_e}' data-pre-s='{pre_s}' data-rel='{rel_pct}'>"
                f"<td style='padding:3px 4px;border-bottom:1px solid #eee'>{html.escape(label_axe)}{a86_tag}</td>"
                f"<td class='b_ent' title='{html.escape(or_e, quote=True)}' style='padding:3px 4px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap;{_css57(ent, co_e)}'>{pre_e}{fk(ent)}</td>"
                f"<td class='b_sor' title='{html.escape(or_s, quote=True)}' style='padding:3px 4px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap;{_css57(sor, co_s)}'>{pre_s}{fk(sor)}</td>"
                f"<td class='b_sim' style='padding:3px 4px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap;color:#0369a1;font-size:10px'>&#8595;{sim_in0} &#8593;{sim_out0}</td>"
                f"</tr>"
            )
    fgb.add_to(m)

    # v57 : comptages réels, colorés selon leur fiabilité ; les comptages utilisés par le modèle portent aussi la valeur simulée
    fg_sec = folium.FeatureGroup(name="comptages_sections_cd93", show=True, control=False)
    sec_rows_html, sys_rows_html = [], []
    od57 = params.get("odme_v57") or {}
    fit57 = {f["nom"]: f for f in od57.get("fit", [])}
    loo57 = {f["nom"]: f for f in od57.get("loo", [])}
    cibles57 = params.get("cibles_v57") or []
    pts_sec = [(c["nom"], c["lat"], c["lon"], c["obs"], c["fiab"], c["source"], c["geoms"], c["systra"]) for c in cibles57]
    for nom_c, la_c, lo_c, obs_c, fi_c, src_c, geo_c, sys_c in pts_sec:
        sim_c = fit57.get(nom_c, {}).get("simule")
        err_c = fit57.get(nom_c, {}).get("ecart_pct")
        pr_c = loo57.get(nom_c, {}).get("ecart_pct")
        col_c = FIAB[fi_c]["col"]
        tip_c = html.escape(f"{nom_c} : {int(obs_c)} véh/j {'(étude)' if sys_c else 'comptés'} ({src_c})."
                            + (f" Modèle : {sim_c} véh/j ({err_c:+.0f} %)." if sim_c is not None else ""))
        for g_s in geo_c:
            folium.GeoJson({"type": "Feature", "properties": {}, "geometry": mapping(g_s)},
                           style_function=lambda _f, c=col_c: {"color": c, "weight": 6, "opacity": 0.88}, tooltip=tip_c).add_to(fg_sec)
        if sys_c:
            g_m = max(geo_c, key=lambda g_: g_.length).interpolate(0.5, normalized=True)
            folium.CircleMarker([g_m.y, g_m.x], radius=5, color="#ffffff", weight=1.5, fill=True, fill_color=col_c, fill_opacity=0.95, tooltip=tip_c).add_to(fg_sec)
        else:
            folium.Marker([la_c, lo_c], tooltip=tip_c, icon=folium.DivIcon(icon_size=(0, 0), html=(
            f'<div style="display:inline-block;background:rgba(255,255,255,0.96);border:2px solid {col_c};border-radius:5px;padding:1px 5px;'
            f'font:600 10px/1.25 Arial;color:#0f172a;white-space:nowrap;transform:translate(-50%,-50%);box-shadow:0 1px 4px rgba(0,0,0,.35)">'
            f'{_pt57(col_c)}{html.escape(nom_c[:34])}<br>Compté {fk(obs_c)}' + (f' &middot; Modèle {fk(sim_c)}' if sim_c is not None else '') + '</div>'))).add_to(fg_sec)
        _c_err = lambda x: "#334155"   # gris : le vert, l'orange et le rouge sont réservés à la fiabilité de la source
        _t_err = lambda x: "" if x is None else f"{x:+.0f} %"
        (sys_rows_html if sys_c else sec_rows_html).append(
            f"<tr title='{html.escape(src_c, quote=True)}'><td style='padding:2px 4px;border-bottom:1px solid #eee;border-left:4px solid {col_c}'>{html.escape(nom_c)}</td>"
            f"<td style='padding:2px 4px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap'>{fk(obs_c)}</td>"
            f"<td style='padding:2px 4px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap'>{fk(sim_c) if sim_c is not None else ''}</td>"
            f"<td style='padding:2px 4px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap;font-weight:600;color:{_c_err(err_c)}'>{_t_err(err_c)}</td>"
            f"<td style='padding:2px 4px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap;color:{_c_err(pr_c)}'>{_t_err(pr_c)}</td></tr>")
    ctx57 = [t for t in (params.get("stations_v57") or []) if t["rocade"] and not t.get("double_de")]
    for t in ctx57:
        ct = FIAB[t["fiab"]]["col"]
        folium.CircleMarker(
            [t["lat"], t["lon"]], radius=5, color="#ffffff", weight=1.5, fill=True, fill_color=ct, fill_opacity=0.95,
            tooltip=html.escape(f"{t['rue']}" + (f" (vers {t['sens']})" if t["sens"] else "") + f" : {t['vpj']} véh/j comptés. {t['source']}."
                                + (" Confirmé par un second relevé." if t["concordant"] else "") + " Hors du modèle : trafic de rocade ou parisien."),
        ).add_to(fg_sec)
    fg_sec.add_to(m)

    descr = [
        "Réseau OpenStreetMap tel qu'il est aujourd'hui (référence).",
        f"{len(results[1]['streets'])} rues locales passent en sens unique, ou voient leur sens unique inversé, pour gêner le transit. Aucune adresse n'est coupée. Les vélos gardent le double sens.",
        f"{len(results[2]['filters'])} filtres modaux placés quartier par quartier : aucun trajet en voiture par les petites rues ne relie plus deux axes différents. Vélos, piétons, bus et secours passent.",
        f"Filtres modaux + zone {APAISE_KMH} km/h ciblée (en vert) aux abords des écoles/parcs et sur le transit résiduel, sans ralentir les rues purement riveraines.",
    ]
    sc_data = [{"nom": r["name"], "desc": descr[i]} for i, r in enumerate(results)]
    eff_pair_dist = pair_dist_m if pair_dist_m is not None else compute_pairs_od_distances(G_full, pairs_by_cat or {})
    # v54 : pré-charge les éventuelles règles actives de amenagements_manuels.csv en règles dynamiques comparées au vrai S0
    init_live_rules = []
    for mr in (params.get("manual_rules") or []):
        needle_m = str(mr.get("rue", "")).strip().lower()
        act_m = str(mr.get("action", "")).strip().lower()
        if act_m == "close":
            act_m = "filter"
        if not needle_m or act_m not in ("oneway", "twoway", "filter", "calm20", "reopen"):
            continue
        for c_idx, c_it in enumerate(catalog):
            nm_c = str(c_it.get("nom", ""))
            if nm_c and nm_c != "(sans nom)" and needle_m in nm_c.lower():
                init_live_rules.append({
                    "key": c_it["id"],
                    "catIdx": c_idx,
                    "nom": nm_c,
                    "action": act_m,
                    "direction": str(mr.get("direction", "ns") or "ns").lower(),
                    "scope": "street",
                })
                break
    params = dict(params)
    params["initial_live_rules"] = init_live_rules

    if FAM_MAIN62:
        FLUX_FAM_COUPLE.clear()
        FLUX_FAM_COUPLE.update(FAM_MAIN62[0])
        ECHANGE_COM62.update(FAM_MAIN62[1])
    sim_net = build_sim_payload(
        G_full, results, pairs_by_cat or {}, catalog, inside_nodes, params,
        pair_l15_aff=pair_l15_aff, rep_info=rep_info, pair_rep_aff=pair_rep_aff,
        peak_results=peak_results, multiseed_summary=multiseed_summary,
        pair_pend_cos=pair_pend_cos, pair_dist_m=eff_pair_dist, audit_summary=audit_summary,
        grouped_borders=grouped_borders,
    )

    radios = "".join(
        f"<label style='display:block;cursor:pointer'><input type='radio' name='sc' value='{i}'"
        f"{' checked' if i == 0 else ''}> {html.escape(r['name'])}</label>"
        for i, r in enumerate(results))
    mode_boxes = "".join(
        f"<label style='display:inline-block;margin:2px 8px 2px 0;cursor:pointer'><input type='checkbox' class='accmode' "
        f"value='{i}' checked> <span style='display:inline-block;width:10px;height:10px;border-radius:50%;"
        f"background:{MODE_COL[i]};border:1px solid #555'></span> {MODES[i]}</label>" for i in range(len(MODES)))
    grav_boxes = "".join(
        f"<label style='margin-right:8px;cursor:pointer'><input type='checkbox' class='accgrav' value='{i}' checked> {g}</label>"
        for i, g in enumerate(GRAVITES))
    years = sorted({row[2] for row in acc_rows}) or [params["y0"], params["y1"]]
    yopts = lambda sel: "".join(f"<option value='{y}'{' selected' if y == sel else ''}>{y}</option>" for y in years)
    acc_note = ("" if acc_rows else
                "<div style='color:#b45309;margin-bottom:6px'>Données d'accidents non disponibles "
                "(téléchargement impossible). Relancez le script avec accès à Internet.</div>")

    panel = PANEL_HTML
    s0_pk_ev = (peak_results[0]["res_peak"] if peak_results else results[0]["res"])
    loc_pk_vh = int(round(float(s0_pk_ev.get("veh_locaux_h", LOCAL_REF_EQUIV_UNITS * PEAK_DEMAND_FACTOR * float(params.get("demand_scale_h", DEMAND_SCALE_H_DEFAULT))))))
    tr_urb_pk_vh = int(round(float(s0_pk_ev.get("veh_transit_traversant_h", 0.0))))
    for k, val in {
        "__RADIOS__": radios, "__MODES__": mode_boxes, "__GRAVS__": grav_boxes,
        "__Y0__": yopts(years[0]), "__Y1__": yopts(years[-1]), "__ACCNOTE__": acc_note,
        "__NP__": str(params.get("n_pairs", N_PAIRS_PER_CAT)),
        "__LOC_U__": f"{LOCAL_REF_EQUIV_UNITS:.1f}".replace(".", ","), "__LOC_PK_VH__": f"{loc_pk_vh:,}".replace(",", " "),
        "__TR_URB_PK_VH__": f"{tr_urb_pk_vh:,}".replace(",", " "),
        "__TR_CAL_TAG__": html.escape(str(params.get("tr_cal_short", "calibré sur RD 20 = 11 900 véh/j"))),
        "__BROWS__": "".join(border_rows_html),
        "__TIN__": f"{tot_in:,}".replace(",", " "), "__TOUT__": f"{tot_out:,}".replace(",", " "),
        "__URBIN__": f"{urb_in:,}".replace(",", " "), "__URBOUT__": f"{urb_out:,}".replace(",", " "),
        "__A86IN__": f"{a86_in:,}".replace(",", " "), "__A86OUT__": f"{a86_out:,}".replace(",", " "),
        "__TIN_L15__": f"{tot_in_l15:,}".replace(",", " "), "__TOUT_L15__": f"{tot_out_l15:,}".replace(",", " "),
        "__PRD_PK_CHK__": " checked" if params.get("period_mode", "peak") == "peak" else "",
        "__PRD_HPM_CHK__": " checked" if params.get("period_mode") == "hpm" else "",
        "__PRD_HPS_CHK__": " checked" if params.get("period_mode") == "hps" else "",
        "__AUDIT_BADGE__": (
            f"Intégrité : {audit_summary.get('n_int_ok', 0)}/{audit_summary.get('n_int_tot', 0)} OK · "
            f"Validation terrain : {audit_summary.get('n_emp_ok', 0)}/{audit_summary.get('n_emp_tot', 0)} OK"
            if audit_summary else "Audit qualité données : actif"
        ),
        "__AUDIT_COLOR__": (
            "#15803d" if (audit_summary and audit_summary.get("n_emp_ok", 0) == audit_summary.get("n_emp_tot", 0) and audit_summary["n_ok"] == audit_summary["n_total"])
            else "#b45309"
        ),
        "__N_CTX__": str(len(ctx57)),
        "__FIAB_NB__": _resume_fiab57(borders),
        "__TR_ORIG__": _texte_origine57(od57.get("origine")),
        "__SYS_ROWS__": "".join(sys_rows_html), "__N_SYS__": str(len(sys_rows_html)),
        "__SEC_ROWS__": "".join(sec_rows_html) if sec_rows_html else "<tr><td colspan='5' style='padding:3px;color:#64748b'>Aucune section rattachée</td></tr>",
        "__NB__": str(len(borders)),
        "__NBG__": str(len(grouped_borders)),
        "__NMES__": str(sum(1 for b in borders if b["source"] != "estimation")),
        "__PORTES__": os.path.basename(PORTES_CSV), "__COMPT__": os.path.basename(COMPTAGES_CSV),
        "__NSB__": str(len(blocks_info)),
        "__POIDS__": " / ".join(f"{g.lower()} {p}" for g, p in zip(GRAVITES, GRAV_POIDS)),
        "__L15_CHK__": " checked" if params.get("ligne_15") else "",
        "__REP_CHK__": " checked" if params.get("republique_ow") else "",
        "__REP_PARVIS_CHK__": " checked" if params.get("republique_parvis") else "",
        "__NV_PRU__": " selected" if NIVEAU_VELO == "prudent" else "",
        "__NV_CEN__": " selected" if NIVEAU_VELO == "central" else "",
        "__NV_OPT__": " selected" if NIVEAU_VELO == "optimiste" else "",
        "__W_SYM_SEL__": " selected" if params.get("wardrop_mode", "symetrique") == "symetrique" else "",
        "__W_TR_SEL__": " selected" if params.get("wardrop_mode") == "transit" else "",
        "__W_OFF_SEL__": " selected" if params.get("wardrop_mode") == "off" else "",
    }.items():
        panel = panel.replace(k, val)
    m.get_root().html.add_child(folium.Element(panel))

    js = JS_TEMPLATE
    for k, val in {
        "__MAP__": safe_json(m.get_name()),
        "__CFG__": safe_json(cfg),
        "__SC__": safe_json(sc_data),
        "__BORDERS__": safe_json(fgb.get_name()),
        "__CD93_SECTIONS__": safe_json(fg_sec.get_name()),
        "__L15_LAYER__": safe_json(fg_l15.get_name()),
        "__REP_LAYER__": safe_json(fg_rep.get_name()),
        "__REP_PARVIS_LAYER__": safe_json(fg_rep_parvis.get_name()),
        "__ACC__": safe_json(acc_rows),
        "__RUES__": safe_json(rues),
        "__MODES_N__": safe_json(MODES),
        "__MCOL__": safe_json(MODE_COL),
        "__GRAVN__": safe_json(GRAVITES),
        "__GPOIDS__": safe_json(GRAV_POIDS),
        "__CATALOG__": safe_json(catalog_for_js),
        "__SIM_NET__": safe_json(sim_net),
        "__MANUAL_FILE__": safe_json(os.path.basename(MANUELS_CSV)),
    }.items():
        js = re.sub(re.escape(k), lambda _m, r=val: r, js)

    m.get_root().html.add_child(folium.Element("<script>\n" + js + "\n</script>"))
    m.save(MAP_PATH)


PANEL_HTML = """
<div id="cpanel" style="position:fixed;top:10px;left:56px;z-index:9999;width:392px;max-height:92vh;overflow:auto;
 background:rgba(255,255,255,.97);border:1px solid #777;border-radius:6px;font:12px Arial;
 box-shadow:0 1px 6px rgba(0,0,0,.45);">
 <div style="display:flex;justify-content:space-between;align-items:center;padding:6px 10px;background:#0b2a6f;color:#fff;border-radius:5px 5px 0 0">
   <b>Circulation à Aubervilliers (100% dynamique)</b>
   <button id="ctoggle" style="border:0;background:none;color:#fff;font-size:16px;cursor:pointer">&minus;</button>
 </div>
 <div id="cbody">
  <div style="display:flex;border-bottom:1px solid #bbb">
   <button class="ctab" data-tab="t1" style="flex:1;padding:6px 4px;border:0;background:#e5edff;font-weight:bold;cursor:pointer">Scénarios</button>
   <button class="ctab" data-tab="t2" style="flex:1;padding:6px 4px;border:0;background:#f3f3f3;cursor:pointer">Frontières</button>
   <button class="ctab" data-tab="t3" style="flex:1;padding:6px 4px;border:0;background:#f3f3f3;cursor:pointer">Accidents</button>
   <button class="ctab" data-tab="t4" style="flex:1;padding:6px 4px;border:0;background:#f3f3f3;color:#0b2a6f;cursor:pointer" title="Détail complet des sources officielles, données scrapées et hypothèses mathématiques">Sources</button>
  </div>

  <div id="t1" class="cpane" style="padding:8px 10px">
   <div style="margin-bottom:7px;padding:6px 8px;background:#fffbeb;border:1px solid #fcd34d;border-radius:4px">
    <b>Filtre horaire / congestion</b>
    <div style="font-size:10.5px;color:#78350f;margin-bottom:3px">Choisit le régime de charge et recalcule en direct les itinéraires (Dijkstra) et la congestion (BPR-MSA) :</div>
    <label style="display:block;cursor:pointer;margin-top:2px">
     <input type="radio" name="prd" value="offpeak"> <b>Hors pointe</b>
     <span style="display:block;margin-left:18px;font-size:10.5px;color:#475569">Demande &times;1,15, équilibre MSA actif (6 it.) avec charge régionale de fond modérée.</span>
    </label>
    <label style="display:block;cursor:pointer;margin-top:3px">
     <input type="radio" name="prd" value="peak"__PRD_PK_CHK__> <b>Heure de pointe (symétrique)</b>
     <span style="display:block;margin-left:18px;font-size:10.5px;color:#475569">Demande &times;2,4, équilibre MSA (10 it.), charge bidirectionnelle équilibrée de référence.</span>
    </label>
    <div style="display:flex;gap:6px;margin-top:4px;padding-top:4px;border-top:1px dashed #fcd34d">
     <label style="flex:1;cursor:pointer;font-size:10.5px;background:#fff;padding:3px 5px;border:1px solid #fde68a;border-radius:3px">
      <input type="radio" name="prd" value="hpm"__PRD_HPM_CHK__> <b>Pointe Matin (HPM)</b>
      <span style="display:block;font-size:9.8px;color:#475569">Flux dominant vers Paris / Pleyel (&rarr;SO) + sorties hab.</span>
     </label>
     <label style="flex:1;cursor:pointer;font-size:10.5px;background:#fff;padding:3px 5px;border:1px solid #fde68a;border-radius:3px">
      <input type="radio" name="prd" value="hps"__PRD_HPS_CHK__> <b>Pointe Soir (HPS)</b>
      <span style="display:block;font-size:9.8px;color:#475569">Retours depuis Paris / 4-Chemins (&rarr;NE, teste RD 20).</span>
     </label>
    </div>
    <div style="margin-top:5px;font-size:10px;color:#78350f;line-height:1.3">
     <i>Sources :</i> graphe routier <b>OpenStreetMap / Overpass</b> (feux &le;28 m, Périphérique 50 km/h oct. 2024) ; loi volume-délai <b>BPR (1964) / Cerema</b> &amp; <b>MSA (Powell &amp; Sheffi, 1982)</b> ; paires OD synthétiques (voir onglet <b>Sources</b>).
    </div>
   </div>

   <div style="margin-bottom:7px;padding:6px 8px;background:#faf5ff;border:1px solid #d8b4fe;border-radius:4px">
    <label style="display:flex;align-items:center;gap:6px;cursor:pointer">
     <input type="checkbox" id="l15_on"__L15_CHK__>
     <span style="background:#a21caf;color:#fff;border-radius:8px;padding:0 5px;font:bold 10px/15px Arial">M15</span>
     <b style="color:#581c87">Ouverture du Métro Ligne 15 (Est-Ouest)</b>
    </label>
    <div style="margin-left:20px;margin-top:2px;font-size:10.5px;color:#4c1d95;line-height:1.3">
     Reporte sur la rocade Grand Paris Express (<i>Pleyel &ndash; Stade de France &ndash; Mairie &ndash; Fort</i>) une part des <b>entrées/sorties et traversées Est-Ouest</b> (délestage <b>Rue du Landy</b>).<br><span style="font-size:9.7px;color:#6b21a8"><i>Source gares &amp; horizon (~2031) :</i> <b>Société des Grands Projets (SGP)</b> &middot; <i>Taux de captation (&le;38 % hors 18 % VUL/PL) :</i> <b>hypothèse spatialisée du modèle</b>.</span>
    </div>
   </div>

   <div style="margin-bottom:7px;padding:6px 8px;background:#fff7ed;border:1px solid #fdba74;border-radius:4px">
    <label style="display:flex;align-items:center;gap:6px;cursor:pointer">
     <input type="checkbox" id="rep_ow_on"__REP_CHK__>
     <span style="background:#ea580c;color:#fff;border-radius:8px;padding:0 5px;font:bold 9.5px/15px Arial">RD20</span>
     <b style="color:#9a3412">Projet Av. de la République (auto 1&rarr; + BUS 2 sens)</b>
    </label>
    <div style="margin-left:20px;margin-top:2px;font-size:10.5px;color:#7c2d12;line-height:1.32">
     Projet CD93 / Ville : <b>1 voie auto apaisée</b> <i>Mairie &rarr; 4-Chemins</i> + <b>voie réservée aux BUS à contre-sens</b> (<i>4-Chemins &rarr; Mairie</i>, double sens TC maintenu) + <b>piste cyclable large à double sens</b> (rive sud-ouest) &amp; carrefour <i>Victor Hugo</i> allégé.
    </div>
    <label style="display:flex;align-items:flex-start;gap:5px;cursor:pointer;margin-left:18px;margin-top:5px;padding-top:4px;border-top:1px dashed #fdba74;font-size:10.3px;color:#9a3412">
     <input type="checkbox" id="rep_parvis_on" style="margin-top:1px"__REP_PARVIS_CHK__>
     <span><b>Variante étude de pôle M15 :</b> piétonniser le barreau devant la Mairie (report auto via <i>rue Ferragus &rarr; av. Victor Hugo</i>, maintien bus &amp; vélos).</span>
    </label>
    <div style="margin-left:18px;margin-top:3px;font-size:9.7px;color:#9a3412"><i>Source programme &amp; repères (10–15k véh/j, &gt;600 bus/j, horizon ~2027) :</i> <b>CD93 / Ville — Bilan concertation RD 20 (2025, p. 6–13)</b>, coupe de travail non figée.</div>
   </div>

   <div style="margin-bottom:7px;padding:6px 8px;background:#eef6ff;border:1px solid #93c5fd;border-radius:4px">
    <div style="display:flex;justify-content:space-between;align-items:center">
     <b style="color:#1e3a8a">Socle fixe INSEE RP2023 &amp; transit calibré</b>
     <span style="background:#dbeafe;color:#1e40af;border:1px solid #93c5fd;border-radius:8px;padding:0 6px;font:bold 9.5px/15px Arial">Verrouillé</span>
    </div>
    <div style="font-size:10.3px;color:#1e293b;margin-top:3px;line-height:1.34">
     &bull; <b>Desserte locale tous-motifs fixe :</b> ~<b>__LOC_PK_VH__ véh/h</b> en pointe (navettes INSEE + VUL/livraisons, école, achats : <i>29,8 %</i> sortants, <i>52,3 %</i> entrants, <i>17,8 %</i> internes).<br>
     &bull; <b>Transit extérieur S0 :</b> ~<b>__TR_URB_PK_VH__ véh/h</b> traversant la voirie urbaine (<i>__TR_CAL_TAG__</i>).__TR_ORIG__
    </div>
    <div style="margin-top:4px;padding-top:3px;border-top:1px dashed #93c5fd;font-size:9.6px;color:#334155;line-height:1.3">
     <i>Sources :</i> <b>INSEE Dossier complet 93001</b> — 88 365 hab. (POP T1), 14 766 ménages motorisés / ~17 253 VP (LOG T12), 36 861 emplois (EMP T5), 27 368 sortants / 27 879 entrants / 8 982 internes (ACT T4), 21,6 % auto &amp; 60,7 % TC (ACT G2), 18 % VUL/PL incompressibles (DEN T4) ; flux entre communes tous motifs : <b>INSEE navettes RP2023 (voiture)</b>, enquête régionale <b>EGT 2018-2020</b> et Roissy, ajustés sur les comptages réels (RD 20, RN 2, RD 27) et l'étude Systra de la Ville.
    </div>
   </div>

   <div style="margin-bottom:7px;padding:6px 8px;background:#f0fdf4;border:1px solid #86efac;border-radius:4px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
     <b style="color:#14532d">Report vers le vélo et la trottinette</b>
     <select id="niveau_velo_sel" style="font-size:10.5px;padding:1px 4px;border:1px solid #86efac;border-radius:3px;background:#fff;cursor:pointer">
      <option value="prudent"__NV_PRU__>Prudent (S2 : 6 %)</option>
      <option value="central"__NV_CEN__>Central (S2 : 10 %)</option>
      <option value="optimiste"__NV_OPT__>Optimiste (S2 : 14 %)</option>
     </select>
    </div>
    <div style="font-size:10px;color:#166534;margin-top:2px;line-height:1.28">
     Part des trajets courts en voiture à l'intérieur d'Aubervilliers qui passent au vélo ou à la trottinette. Les temps affichés comparent les <b>mêmes trajets</b> qu'à l'état actuel.
    </div>
   </div>

   <div style="margin-bottom:7px;padding:6px 8px;background:#f0fdf4;border:1px solid #86efac;border-radius:4px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
     <b style="color:#14532d">Équilibre élastique (Wardrop)</b>
     <select id="wardrop_mode_sel" style="font-size:10.5px;padding:1px 4px;border:1px solid #86efac;border-radius:3px;background:#fff;cursor:pointer">
      <option value="symetrique"__W_SYM_SEL__>Symétrique (4 flux, neutre)</option>
      <option value="transit"__W_TR_SEL__>Transit seul (v34&ndash;v37)</option>
      <option value="off"__W_OFF_SEL__>Sans verrou (report brut)</option>
     </select>
    </div>
    <div style="font-size:10px;color:#166534;margin-top:2px;line-height:1.28">
     Amortit de façon <b>symétrique</b> le report de dissuasion routière sur les 4 catégories (empêche un sur-report de rendre la route plus rapide qu'en S0 ; permet de comparer avec/sans).
    </div>
   </div>

   <div style="margin-bottom:7px;padding:6px 8px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:4px">
    <b>Scénario d'aménagement</b>
    <div style="font-size:10.5px;color:#475569;margin-bottom:3px">Définit les règles de circulation appliquées sur le réseau avant calcul des itinéraires :</div>
    __RADIOS__
   </div>

   <div style="margin-top:6px;padding:6px 8px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:4px">
    <b>Afficher en plus</b>
    <div style="font-size:10.5px;color:#475569;margin-bottom:4px">Superpose une couche analytique recalculée en direct pour lire l'effet du scénario :</div>

    <label style="display:block;cursor:pointer;margin-bottom:4px">
     <input type="radio" name="vw" value="none" checked> <b>Modifications seules</b>
     <span style="display:block;margin-left:18px;font-size:10.5px;color:#475569">Affiche uniquement les aménagements du scénario (sens uniques, filtres modaux, zone 20 km/h) et vos tests sur la carte.</span>
    </label>

    <label style="display:block;cursor:pointer;margin-bottom:4px">
     <input type="radio" name="vw" value="flux"> <b>Trafic simulé (recalculé en direct)</b>
     <span style="display:block;margin-left:18px;font-size:10.5px;color:#475569">Épaisseur et couleur chaudes proportionnelles au volume de trajets équivalents empruntant chaque axe.</span>
    </label>

    <label style="display:block;cursor:pointer;margin-bottom:4px">
     <input type="radio" name="vw" value="delta"> <b>Variation du trafic vs état actuel (S0)</b>
     <span style="display:block;margin-left:18px;font-size:10.5px;color:#475569">Compare à S0 avec <b>épaisseur et opacité proportionnelles à l'impact</b> : en <span style="color:#16a34a;font-weight:bold">vert</span> les axes allégés, en <span style="color:#7c3aed;font-weight:bold">violet</span> les reports (trait fin &amp; transparent si faible écart, épais &amp; opaque si fort impact).</span>
    </label>

    <label style="display:block;cursor:pointer;margin-bottom:4px">
     <input type="radio" name="vw" value="enjeu"> <b>Score d'enjeu (échelle /100)</b>
     <span style="display:block;margin-left:18px;font-size:10.5px;color:#475569">Note sur 100 (ex. <b>42/100</b>) combinant accidents BAAC pondérés (0–45 pts), transit simulé (0–25 pts) et équipements sensibles &lt;120 m (0–30 pts).</span>
    </label>

    <label style="display:block;cursor:pointer">
     <input type="radio" name="vw" value="superblocks"> <b>Mailles apaisées / Superblocks (__NSB__ mailles à l'Est du Canal)</b>
     <span style="display:block;margin-left:18px;font-size:10.5px;color:#475569">Découpe <b>100 % du territoire communal à l'Est du Canal Saint-Denis</b> (jusqu'au Fort et aux limites Est) en mailles proportionnées (~15–34 ha, échelle <i>Superilles</i> ~450 m) encadrées par les axes structurants et collecteurs.</span>
    </label>
   </div>
   <hr style="margin:8px 0">
   <div id="sim_status" style="font-size:10.5px;color:#0369a1;margin-bottom:2px"></div>
   <div id="audit_status" style="font-size:10px;color:__AUDIT_COLOR__;margin-bottom:4px;font-weight:600">__AUDIT_BADGE__</div>
   <div id="cdesc" style="font-style:italic"></div>
   <div id="cstats" style="margin-top:6px"></div>
   <hr style="margin:8px 0">

   <div style="padding:6px 8px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:4px">
    <b>Légende cartographique</b><br>
    <div style="margin-top:3px;line-height:1.55">
     <span style="display:inline-block;width:22px;height:6px;background:#0b2a6f;vertical-align:middle"></span> Grands axes structurants &nbsp;
     <span style="display:inline-block;width:22px;height:2px;background:#8a8a8a;vertical-align:middle"></span> Voirie locale<br>
     <span style="display:inline-block;width:22px;height:5px;background:#e11d1d;vertical-align:middle"></span> Sens unique (S1) <span style="color:#e11d1d;font-weight:bold">&#9658;</span> &nbsp;
     <span style="display:inline-block;width:14px;height:14px;background:#e11d1d;color:#fff;text-align:center;font:bold 10px/14px Arial;border-radius:2px">&#10005;</span> Filtre modal (S2) &nbsp;
     <span style="display:inline-block;width:18px;height:4px;background:#16a34a;vertical-align:middle"></span> 20 km/h (S3)<br>
     <span style="display:inline-block;width:18px;height:5px;background:#ea580c;vertical-align:middle"></span> RD20 Auto (Mairie&rarr;4C) &nbsp;
     <span style="display:inline-block;width:18px;height:0;border-bottom:3px dashed #0284c7;vertical-align:middle"></span> Voie BUS contre-sens (4C&rarr;Mairie)<br>
     <span style="display:inline-block;width:20px;height:0;border-bottom:2.5px dashed #a21caf;vertical-align:middle"></span> Métro Ligne 15<br>
     <span style="display:inline-block;width:22px;height:5px;background:#0284c7;vertical-align:middle"></span> Canal Saint-Denis &nbsp;
     <span style="display:inline-block;width:20px;height:0;border-bottom:2px dashed #2563eb;vertical-align:middle"></span> Mailles Est-Canal (__NSB__)<br>
     <span style="display:inline-block;width:22px;height:5px;background:linear-gradient(90deg,#fcd34d,#9a3412);vertical-align:middle"></span> Trafic simulé &nbsp;
     <span style="display:inline-block;width:22px;height:5px;background:linear-gradient(90deg,#fef08a,#991b1b);vertical-align:middle"></span> Score d'enjeu (/100)
    </div>
    <div style="margin-top:5px;padding-top:4px;border-top:1px dashed #cbd5e1;font-size:10.5px">
     <b>Échelle d'impact « Variation du trafic vs S0 » :</b> <span id="delta_scale_lbl" style="color:#0369a1;font-weight:bold">(auto véh/h)</span>
     <div style="display:flex;align-items:center;gap:6px;margin-top:3px">
      <span style="color:#15803d;width:72px">Baisse (&minus;) :</span>
      <span style="display:inline-block;width:22px;height:1.5px;background:rgba(22,163,74,0.18)"></span><span style="font-size:9.5px;color:#64748b">faible</span>
      <span style="display:inline-block;width:22px;height:4.5px;background:rgba(22,163,74,0.52);border-radius:2px"></span><span style="font-size:9.5px;color:#64748b">moy.</span>
      <span style="display:inline-block;width:24px;height:9px;background:rgba(22,163,74,0.96);border-radius:4px"></span><span style="font-size:9.5px;color:#0f172a;font-weight:bold">fort délestage</span>
     </div>
     <div style="display:flex;align-items:center;gap:6px;margin-top:2px">
      <span style="color:#6d28d9;width:72px">Report (+) :</span>
      <span style="display:inline-block;width:22px;height:1.5px;background:rgba(124,58,237,0.18)"></span><span style="font-size:9.5px;color:#64748b">faible</span>
      <span style="display:inline-block;width:22px;height:4.5px;background:rgba(124,58,237,0.52);border-radius:2px"></span><span style="font-size:9.5px;color:#64748b">moy.</span>
      <span style="display:inline-block;width:24px;height:9px;background:rgba(124,58,237,0.96);border-radius:4px"></span><span style="font-size:9.5px;color:#0f172a;font-weight:bold">fort report</span>
     </div>
    </div>
   </div>

   <details open style="margin-top:7px;padding:6px 8px;background:#f1f5f9;border:1px solid #94a3b8;border-radius:4px;font-size:10.5px;color:#1e293b;line-height:1.38">
    <summary style="cursor:pointer;font-weight:bold;color:#0b2a6f;font-size:11px">
     Guide des options (contexte urbain &amp; formules de calcul)
    </summary>
    <div style="margin-top:6px">
     <div style="margin-bottom:5px;padding-bottom:4px;border-bottom:1px solid #cbd5e1">
      <b>1. Régime horaire &amp; physique des bouchons (Hors pointe / Heure de pointe)</b><br>
      <i>Contexte :</i> Encadrée par l'A1, l'A86, le Périphérique et la RN2, Aubervilliers subit un report massif de transit Waze/GPS dès que les rocades ralentissent.<br>
      <i>Calcul :</i> Affectation de <b>__NP__ paires OD/catégorie</b> (Dijkstra) en équilibre <b>MSA triangulaire 2/(k+2)</b> (<b>6 it.</b> hors pointe &times;1,15 ; <b>10 it.</b> en pointe &times;2,4 ; charge régionale de fond de 76 % en pointe / 36 % hors pointe sur autoroutes). Temps d'un tronçon = roulage hyper-congestionné (loi en <b>&rho;<sup>4</sup></b> dès &rho;&gt;0,70 sur voirie locale vs <b>&rho;<sup>3,5</sup></b> sur grands axes) + <b>friction face-à-face</b> en double sens étroit (capacité 130 véh/h/sens contre 230 véh/h en sens unique) + délais de feux (12 s) et de <b>cisaillement aux carrefours</b> (divisé par ~2 par la suppression d'un sens entrant/sortant + &minus;15 % de phases).
     </div>
     <div style="margin-bottom:5px;padding-bottom:4px;border-bottom:1px solid #cbd5e1">
      <b>2. Option « Ouverture du Métro Ligne 15 (Est-Ouest) » (M15)</b><br>
      <i>Contexte :</i> L'offre lourde actuelle (M7, M12, RER B) est radiale Nord-Sud vers Paris. La Ligne 15 crée la liaison rapide Est-Ouest de banlieue à banlieue (<i>Pleyel &ndash; Stade de France/Landy &ndash; Mairie &ndash; Fort</i>).<br>
      <i>Calcul :</i> Score d'affinité par paire OD combinant la composante vectorielle Est-Ouest (|&Delta;x|/d, nulle en Nord-Sud) et la proximité aux 4 gares M15 : abattement automobile à la source jusqu'à <b>&minus;36 %</b> sur les entrées/sorties Est-Ouest, <b>&minus;38 %</b> sur le transit Est-Ouest, <b>&minus;14 %</b> sur l'interne long (&ge;800 m) et <b>&minus;10 %</b> sur la charge régionale Est-Ouest (délestant notamment la <i>Rue du Landy</i>).
     </div>
     <div style="margin-bottom:5px;padding-bottom:4px;border-bottom:1px solid #cbd5e1">
      <b>3. Projet départemental « Av. de la République (RD 20) » (scénario n&deg;2 CD93 / Ville)</b><br>
      <i>Contexte :</i> Réaménagement de cet axe de 1,5 km entre <i>Mairie (M12/M15)</i> et <i>Quatre-Chemins (M7)</i> : mise en sens unique de la circulation générale <i>Mairie &rarr; Quatre-Chemins</i> tout en <b>maintenant le double sens pour les BUS uniquement</b> grâce à une <b>voie réservée aux bus à contre-sens</b> (<i>4-Chemins &rarr; Mairie</i>) et une <b>piste cyclable large à double sens</b> (rive sud-ouest, côté pair).<br>
      <i>Calcul :</i> Coupure auto/PL sur <i>4-Chemins &rarr; Mairie</i> mais maintien d'un flux bus en site propre (<b>48 UVP/h</b> en pointe / <b>28 UVP/h</b> hors pointe, 1 bus = 2 UVP) traversant les carrefours ; maintien d'<b>une seule voie auto apaisée</b> (35 km/h, sans sur-capacité artificielle) vers 4-Chemins (&minus;22 % de perte de feux) ; décongestion du carrefour <b>Av. Victor Hugo / Mairie</b> (1 branche auto entrante supprimée, sauf bus) ; captation modale spatialisée sur le corridor NO&ndash;SE (jusqu'à &minus;16 % à &minus;30 % sur les paires alignées, majorée en sens <i>4C &rarr; Mairie</i>) et calcul direct du gain de temps bus. La sous-case active l'hypothèse de l'étude de pôle M15 : <b>piétonnisation du barreau devant la Mairie</b> avec report auto par la <i>rue Ferragus</i>.
     </div>
     <div style="margin-bottom:5px;padding-bottom:4px;border-bottom:1px solid #cbd5e1">
      <b>4. Socle local fixe tous-motifs INSEE RP2023 &amp; calibration du transit extérieur (v51–v53)</b><br>
      <i>Contexte :</i> Les navettes des habitants et actifs locaux sont connues par le recensement INSEE (93001) et complétées par les motifs secondaires locaux (livraisons/VUL de gros, déposes scolaires, achats), tandis que le transit régional traversant (extérieur &rarr; extérieur via Waze/GPS) est estimé par différence hors jeu de validation <i>hold-out</i>.<br>
      <i>Calcul :</i> Le socle local est verrouillé en permanence à <b>__LOC_U__ unités fixes tous motifs</b> (~__LOC_PK_VH__ véh/h en pointe, spatialisé vers les axes structurants en v52/v53) réparties en <b>42,2 %</b> <i>Sortants</i>, <b>42,2 %</b> <i>Entrants</i> et <b>15,6 %</b> <i>Internes proximité</i> (300–1 800 m). Le volume de <b>Transit régional extérieur</b> part des trajets en voiture de commune à commune (navettes INSEE, autres motifs calés sur l'enquête régionale, Roissy), puis chaque trajet qui passe sur une route comptée est corrigé, d'un facteur 2 au plus, pour se rapprocher des comptages réels (RD 20, RN 2, RD 27) et des volumes de l'étude Systra. La part de conducteurs guidés par GPS (40 %) est une hypothèse, sans mesure publique.
     </div>
     <div style="margin-bottom:5px;padding-bottom:4px;border-bottom:1px solid #cbd5e1">
      <b>5. Scénarios d'aménagement (S0, S1, S2, S3) &amp; protection riveraine</b><br>
      <i>Contexte :</i> Principe des <i>Superilles</i> de Barcelone (paradoxe de Braess) : chasser le transit des quartiers fluidifie les carrefours et fait gagner du temps aux habitants. Toute rue utilisée par &gt;16 % des trajets d'habitants est protégée.<br>
      <i>Calcul :</i> <b>S0</b> = réseau OSM actuel (référence). <b>S1</b> = plan de sens uniques choisi par essais successifs (v73) : rues locales sans bus, passées en sens unique ou inversées, sans isoler aucun carrefour + double-sens cyclable (DSC, report vélo interne visé : 6,4 %, fourchette 3,9 à 9 %). <b>S2</b> = plan par quartier : aucun trajet par les rues locales ne relie deux axes différents, chaque adresse reste accessible (filtres perméables aux vélos, piétons, bus et secours) (report vélo interne visé : 10 %, fourchette 6 à 14 %). <b>S3</b> = S2 + 20 km/h ciblé à &lt;100 m des écoles/parcs et sur le transit résiduel post-S2 (report interne visé : 10 %, fourchette 6 à 19 %).
     </div>
     <div style="margin-bottom:5px;padding-bottom:4px;border-bottom:1px solid #cbd5e1">
      <b>6. Couches « Afficher en plus » (Trafic, Variation, Enjeu, Superblocks)</b><br>
      <i>Calcul :</i> <b>Trafic simulé</b> = débit total MSA par tronçon. <b>Variation vs S0</b> = écart &Delta;q = q<sub>actif</sub> &minus; q<sub>S0</sub> avec épaisseur (1,2 &rarr; 11,5 px) et opacité (10 % &rarr; 96 %) croissant avec |&Delta;q| (96<sup>e</sup> centile). <b>Score d'enjeu (/100)</b> = gravité accidents BAAC &lt;110 m (0–45 pts : tué 10, hosp. 3, léger 1) + transit S0 (0–25 pts) + écoles/parcs &lt;120 m (0–30 pts). <b>Superblocks (__NSB__ mailles)</b> = partition métrique (Lambert-93) de 100 % d'Aubervilliers <b>à l'Est du Canal Saint-Denis</b> en mailles équilibrées (~15–34 ha) bordées par les grands axes et collecteurs.
     </div>
     <div>
      <b>7. Logit EDP incrémental (vélo + trottinette), évaporation de Cairns, Wardrop &amp; multi-graines (v48)</b><br>
      <i>Calcul :</i> La bascule active <b>EDP</b> (vélo 13,5 km/h jusqu'à 6 km + trottinette électrique 18 km/h jusqu'à 8 km escomptée par &Phi;<sub>car</sub>=0,71 selon 6t/ADEME 2023) est pilotée par un <b>logit incrémental par paire OD</b> (confort RD 20 spatialisé sur son corridor), séparée de la dissuasion TC (amortie symétriquement par <i>Wardrop</i>), des captations M15/RD 20 modulées par &Delta;t et du retrait évaporatif de <i>Cairns</i> (17,5 % du trafic affecté). Le bilan teste l'IC 95 % aux seuils (interne &le;+1,5 %, quartiers &le;&minus;15 %) et vérifie en direct la parité Python&harr;JS.
     </div>
    </div>
   </details>
  </div>

  <div id="t2" class="cpane" style="padding:8px 10px;display:none">
   <div style="margin-bottom:7px;padding:6px 7px;background:#fff;border:1px solid #cbd5e1;border-radius:4px;font-size:10.8px;line-height:1.4">
    <b style="font-size:11.5px">Fiabilité des chiffres</b>
    <div><span style="display:inline-block;width:10px;height:10px;border-radius:5px;background:#15803d"></span> <b>Vert</b> : comptage réel fiable (note de l'État d'au moins 14 sur 20, ou comptage du Département).</div>
    <div><span style="display:inline-block;width:10px;height:10px;border-radius:5px;background:#ea580c"></span> <b>Orange</b> : comptage réel moins bien noté, étude Systra de la Ville calée sur 50 comptages, ou report d'un comptage du même axe à moins de 1,5 km.</div>
    <div><span style="display:inline-block;width:10px;height:10px;border-radius:5px;background:#dc2626"></span> <b>Rouge</b> : estimation, faute de comptage. Laissez la souris sur un chiffre pour voir son origine.</div>
    <div style="color:#475569">__FIAB_NB__</div>
   </div>
   <div style="margin-bottom:7px;padding:6px 7px;background:#eef2ff;border:1px solid #c7d2fe;border-radius:4px">
    <label style="cursor:pointer"><input type="checkbox" id="cd93_on" checked> <b style="color:#1e3a8a">Afficher les comptages et leur fiabilité sur la carte</b></label>
    <div style="font-size:10px;color:#334155;margin:2px 0 4px">Ces comptages réels règlent les volumes du modèle. La dernière colonne est le test honnête : l'écart obtenu quand on cache cet axe au modèle et qu'on lui demande de le deviner.</div>
    <table style="width:100%;font-size:10.3px;border-collapse:collapse;background:#fff">
     <tr style="background:#e0e7ff"><th style="text-align:left;padding:2px 4px">Comptage réel</th><th style="text-align:right;padding:2px 4px">Compté/j</th><th style="text-align:right;padding:2px 4px">Modèle/j</th><th style="text-align:right;padding:2px 4px">Écart</th><th style="text-align:right;padding:2px 4px">Si caché</th></tr>
     __SEC_ROWS__
    </table>
    <details style="margin-top:4px;font-size:10.3px"><summary style="cursor:pointer"><b>__N_SYS__ autres rues, d'après l'étude Systra</b></summary>
     <table style="width:100%;font-size:10.3px;border-collapse:collapse;background:#fff">
     <tr style="background:#ffedd5"><th style="text-align:left;padding:2px 4px">Rue et sens</th><th style="text-align:right;padding:2px 4px">Étude/j</th><th style="text-align:right;padding:2px 4px">Modèle/j</th><th style="text-align:right;padding:2px 4px">Écart</th><th></th></tr>
     __SYS_ROWS__
     </table></details>
    <div style="font-size:9.6px;color:#475569;margin-top:3px">Les __N_CTX__ autres pastilles de la carte (périphérique, A1, A86, boulevards parisiens, RD 986) sont affichées pour contexte et ne règlent pas le modèle.</div>
   </div>
   <label style="cursor:pointer"><input type="checkbox" id="bord_on"> <b>Afficher les entrées / sorties aux frontières</b></label>
   <div style="font-size:10.5px;color:#475569;margin-top:2px">Active ou masque sur la carte les points d'échange routier aux limites communales d'Aubervilliers.</div>
   <div style="margin:6px 0">&#8595; entrant &nbsp; &#8593; sortant, en véhicules par jour (k = millier). Les sens et voies parallèles d'un même axe sont cumulés.</div>
   <div style="padding:6px;background:#fff7ed;border:1px solid #fdba74;border-radius:4px;color:#7c2d12">
    Les valeurs précédées de « ~ » ne sont pas mesurées à la porte même. La RN 2 longe la limite communale : elle n'est comptée qu'une fois dans le total.<br>
    <span style="font-size:10px;color:#9a3412">Repères publics : <b>INSEE RP2023</b> = 88 365 hab., 35 923 ménages, 36 873 emplois ; <b>CD93 RD 20</b> = 10 000–15 000 véh/j et &gt;600 bus/j (comptage dir. oct. 2022 : 4 850 + 7 050 = 11 900 véh/j, 59 % sens conservé — CR 25/03/2025 p. 7) ; capteurs Sud via <b>OpenData Paris</b> si renseignés.</span>
   </div>
   <div id="bord_tot_base" style="margin:6px 0;line-height:1.38">
    <b>Voirie urbaine communale (hors A86) :</b> <b>__URBIN__</b> véh/j entrants, <b>__URBOUT__</b> véh/j sortants.<br>
    <span style="font-size:10.5px;color:#475569">Autoroute A86 dénivelée : __A86IN__ entrants / __A86OUT__ sortants &middot; Total tous réseaux : __TIN__ / __TOUT__ (__NBG__ axes / __NB__ brins OSM).</span>
   </div>
   <div id="bord_tot_l15" style="display:none;margin:6px 0;padding:5px 7px;background:#faf5ff;border:1px solid #d8b4fe;border-radius:4px;color:#581c87;font-size:11px">
    <b>Effet Métro Ligne 15 actif aux portes Est-Ouest :</b><br>
    Total ramené à <b>__TIN_L15__</b> véh/j entrants et <b>__TOUT_L15__</b> véh/j sortants (report banlieue-à-banlieue sur les portes Est &amp; Ouest, dont axe du Landy).
   </div>
   <table style="width:100%;font-size:10.8px;border-collapse:collapse">
    <tr style="background:#f1f5f9">
      <th style="text-align:left;padding:3px 4px">Porte / Axe regroupé</th>
      <th style="text-align:right;padding:3px 4px">Entr./j</th>
      <th style="text-align:right;padding:3px 4px">Sort./j</th>
      <th style="text-align:right;padding:3px 4px;color:#0369a1" title="Débit horaire réellement routé par le scénario actif (véh/h)">Simulé/h</th>
    </tr>__BROWS__
   </table>
   <div style="margin-top:6px;color:#555">Les voies non nommées (bretelles, accès) restent incluses dans le total et visibles au survol sur la carte.
   Pour vos comptages réels : complétez <i>__PORTES__</i>, renommez-le en <i>__COMPT__</i> et relancez.</div>
  </div>

  <div id="t3" class="cpane" style="padding:8px 10px;display:none">
   __ACCNOTE__
   <div style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:4px;padding:6px 8px">
    <div style="font-weight:bold;margin-bottom:4px">Mode d'affichage sur la carte</div>
    <label style="display:block;cursor:pointer;margin-bottom:4px">
      <input type="radio" name="acc_view" value="grid" checked> <b>Résumé par cercles</b> (zones les plus accidentogènes)
      <span style="display:block;margin-left:18px;font-size:10.5px;color:#475569">Agrège les victimes d'un secteur (~80 m) en un cercle dimensionné par son score de gravité.</span>
    </label>
    <label style="display:block;cursor:pointer">
      <input type="radio" name="acc_view" value="pts"> <b>Données brutes par mode</b> (victimes détaillées BAAC)
      <span style="display:block;margin-left:18px;font-size:10.5px;color:#475569">Affiche chaque victime géolocalisée avec sa couleur de mode de transport et sa gravité.</span>
    </label>
   </div>

   <div id="acc_grid_opts" style="margin-top:8px">
    <b>Score minimal d'une zone (échelle /100 de gravité locale)</b> : <span id="acc_min_v">15/100</span>
    <span style="display:block;font-size:10.5px;color:#475569;margin-bottom:2px">Masque les secteurs dont le score cumulé de gravité est inférieur au seuil choisi.</span>
    <input type="range" id="acc_min" min="1" max="30" value="15" style="width:100%">
   </div>

   <div id="acc_pts_opts" style="margin-top:8px;display:none">
    <div style="font-size:10.5px;color:#475569;margin-bottom:3px">Sélectionne les catégories d'usagers affichées en mode « Données brutes par mode ».</div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px">
      <b>Filtrer par mode</b>
      <span>
        <button type="button" id="acc_all" style="cursor:pointer;padding:1px 6px;font-size:11px">Tout cocher</button>
        <button type="button" id="acc_none" style="cursor:pointer;padding:1px 6px;font-size:11px">Tout décocher</button>
      </span>
    </div>
    <div>__MODES__</div>
   </div>

   <div style="margin-top:8px">
    <b>Gravité</b>
    <span style="display:block;font-size:10.5px;color:#475569;margin-bottom:2px">Filtre les victimes selon la gravité constatée (tué, blessé hospitalisé, blessé léger).</span>
    __GRAVS__
   </div>
   <div style="margin-top:6px">
    <b>Années</b> de <select id="acc_y0">__Y0__</select> à <select id="acc_y1">__Y1__</select>
    <span style="display:block;font-size:10.5px;color:#475569;margin-top:2px">Restreint l'analyse BAAC à la plage annuelle sélectionnée.</span>
   </div>
   <div id="acc_sum" style="margin-top:8px"></div>
   <div style="margin-top:6px"><b>Zones les plus touchées</b> <span style="color:#555">(cliquer pour zoomer)</span></div>
   <ol id="acc_top" style="margin:2px 0 0 18px;padding:0"></ol>
   <div style="margin-top:6px;color:#555">Source officielle : fichier national <b>BAAC (ONISR / Ministère de l'Intérieur)</b> sur <i>data.gouv.fr</i> (jeu <code>53698f4ca3a729239d2036df</code>). Seuls les accidents corporels constatés par les forces de l'ordre sont recensés ; les accidents sur A86/Périphérique sont isolés du score des rues résidentielles voisines. Pondération gravité : __POIDS__.</div>
  </div>

  <div id="t4" class="cpane" style="padding:8px 10px;display:none">
   <div style="padding:6px 8px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:4px;margin-bottom:7px">
    <b style="color:#0b2a6f">Transparence intégrale : Sources vs Hypothèses</b>
    <div style="font-size:10.4px;color:#334155;margin-top:3px;line-height:1.35">
     Chaque chiffre ou mécanisme du simulateur est rattaché à son <b>statut exact</b> afin de ne jamais confondre une donnée officielle observée avec un scraping cartographique ou une hypothèse mathématique :
    </div>
    <div style="display:flex;gap:4px;flex-wrap:wrap;margin-top:6px">
     <button type="button" class="src_flt" id="src_flt_all" data-flt="ALL" style="cursor:pointer;padding:2px 7px;font-size:10px;font-weight:bold;border:1px solid #0b2a6f;background:#0b2a6f;color:#fff;border-radius:10px">Tout (26)</button>
     <button type="button" class="src_flt" data-flt="OFFICIEL_OBSERVE" style="cursor:pointer;padding:2px 7px;font-size:10px;border:1px solid #16a34a;background:#dcfce7;color:#166534;border-radius:10px">Officiel observé</button>
     <button type="button" class="src_flt" data-flt="SCRAPE_GEOSPATIAL" style="cursor:pointer;padding:2px 7px;font-size:10px;border:1px solid #0284c7;background:#e0f2fe;color:#075985;border-radius:10px">Scrapé OSM/API</button>
     <button type="button" class="src_flt" data-flt="HYPOTHESE_MODELE" style="cursor:pointer;padding:2px 7px;font-size:10px;border:1px solid #d97706;background:#fef3c7;color:#92400e;border-radius:10px">Hypothèse / Modèle</button>
    </div>
    <div style="margin-top:6px;display:flex;justify-content:space-between;align-items:center;padding-top:5px;border-top:1px dashed #cbd5e1;font-size:10px;color:#475569">
     <span>Exporté aussi dans <code>registre_sources_transparence.csv</code></span>
     <button type="button" id="btn_dl_sources_csv" style="cursor:pointer;padding:2px 7px;font-size:10px;background:#0b2a6f;color:#fff;border:0;border-radius:3px">Télécharger CSV</button>
    </div>
   </div>
   <div id="sources_list_box" style="font-size:10.5px;line-height:1.36"></div>
  </div>
 </div>
</div>

<div id="sfiche" style="display:none;position:fixed;bottom:14px;right:14px;z-index:9999;width:370px;max-height:76vh;overflow:auto;
 background:rgba(255,255,255,.98);border:1.5px solid #0b2a6f;border-radius:6px;font:12px Arial;
 box-shadow:0 3px 12px rgba(0,0,0,.35);">
 <div style="display:flex;justify-content:space-between;align-items:center;padding:6px 10px;background:#1e293b;color:#fff;border-radius:4px 4px 0 0">
   <b id="sf_title">Fiche rue</b>
   <button id="sf_close" style="border:0;background:none;color:#fff;font-size:16px;cursor:pointer">&times;</button>
 </div>
 <div id="sf_body" style="padding:8px 10px"></div>
</div>
"""

JS_TEMPLATE = r"""
(function () {
  function $(id) { return document.getElementById(id); }
  function qsa(sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); }

  function bindPanelControls() {
    qsa('.ctab').forEach(function (b) {
      b.addEventListener('click', function () {
        qsa('.cpane').forEach(function (p) { p.style.display = 'none'; });
        qsa('.ctab').forEach(function (t) {
          t.style.background = '#f3f3f3';
          t.style.fontWeight = 'normal';
        });
        var pane = $(b.dataset.tab);
        if (pane) pane.style.display = 'block';
        b.style.background = '#e5edff';
        b.style.fontWeight = 'bold';
      });
    });

    var ctoggle = $('ctoggle');
    if (ctoggle) {
      ctoggle.addEventListener('click', function () {
        var b = $('cbody');
        if (!b) return;
        var h = b.style.display === 'none';
        b.style.display = h ? 'block' : 'none';
        this.innerHTML = h ? '&minus;' : '+';
      });
    }

    var sfClose = $('sf_close');
    if (sfClose) {
      sfClose.addEventListener('click', function () {
        var sf = $('sfiche');
        if (sf) sf.style.display = 'none';
      });
    }
  }

  /* Moteur de simulation routière 100 % navigateur (Dijkstra + BPR-MSA v29 + offre cyclable + Métro Ligne 15) */
  function createTrafficEngine(simNet, catalogLen) {
    var nodes = simNet.nodes;
    var names = simNet.names;
    var rawEdges = simNet.edges;
    var od = simNet.od;
    var P = simNet.params;

    var N = nodes.length;
    var M = rawEdges.length;

    var nodeLat = new Float64Array(N);
    var nodeLon = new Float64Array(N);
    var nodeInside = new Uint8Array(N);
    for (var i = 0; i < N; i++) {
      nodeLat[i] = nodes[i][0];
      nodeLon[i] = nodes[i][1];
      nodeInside[i] = nodes[i][2];
    }

    var edgeU = new Int32Array(M);
    var edgeV = new Int32Array(M);
    var edgeOpenMask = new Uint8Array(M);
    var edgeLocMask = new Uint8Array(M);
    var edgeLen = new Float64Array(M);
    var edgeSpd0 = new Float64Array(M);
    var edgeSpd3 = new Float64Array(M);
    var edgeLent = new Float64Array(M);
    var edgeJDel = new Float64Array(M);
    var edgeCapL = new Float64Array(M);
    var edgeLanes = new Float64Array(M);
    var edgeDefL = new Float64Array(M);
    var edgeFlags = new Uint32Array(M);
    var edgeHPen = new Float64Array(M);
    var edgeCatIdx = new Int32Array(M);
    var edgeNameIdx = new Int32Array(M);
    var edgeCap2 = new Float64Array(M);
    var edgeCap1 = new Float64Array(M);
    var edgeBgOff = new Float64Array(M);
    var edgeBgPk = new Float64Array(M);

    var headOut = new Int32Array(N);
    for (var n = 0; n < N; n++) headOut[n] = -1;
    var nextOut = new Int32Array(M);

    var dirPairMap = {};
    for (var e = 0; e < M; e++) {
      var r = rawEdges[e];
      var u = r[0], v = r[1];
      edgeU[e] = u;
      edgeV[e] = v;
      edgeOpenMask[e] = r[2];
      edgeLocMask[e] = r[3];
      edgeLen[e] = r[4];
      edgeSpd0[e] = r[5];
      edgeSpd3[e] = r[6];
      edgeLent[e] = r[21] || 0.0;
      edgeJDel[e] = r[7];
      edgeCapL[e] = r[8];
      edgeLanes[e] = r[9];
      edgeDefL[e] = r[10];
      edgeFlags[e] = r[11];
      edgeHPen[e] = r[12];
      edgeCatIdx[e] = r[13];
      edgeNameIdx[e] = r[14];
      edgeCap2[e] = r[15];
      edgeCap1[e] = r[16];
      edgeBgOff[e] = r[17];
      edgeBgPk[e] = r[18];

      nextOut[e] = headOut[u];
      headOut[u] = e;

      var keyUV = u + '_' + v;
      if (!dirPairMap[keyUV]) dirPairMap[keyUV] = [];
      dirPairMap[keyUV].push(e);
    }

    var edgeRevList = new Array(M);
    for (var e2 = 0; e2 < M; e2++) {
      var revKey = edgeV[e2] + '_' + edgeU[e2];
      edgeRevList[e2] = dirPairMap[revKey] || null;
    }

    /* Indices des rues liées à la Rue du Landy et longueur de référence de l'Avenue de la République */
    var isLandyName = new Uint8Array(Math.max(1, names.length));
    var isRepName = new Uint8Array(Math.max(1, names.length));
    for (var ni0 = 0; ni0 < names.length; ni0++) {
      var nl = String(names[ni0] || '').toLowerCase();
      if (nl.indexOf('landy') >= 0 && nl.indexOf('tunnel') < 0 && nl.indexOf('autoroute') < 0) {
        isLandyName[ni0] = 1;
      }
      var nNorm = nl.replace(/[éèêë]/g, 'e');
      if (nNorm.indexOf('republique') >= 0 && (nNorm.indexOf('avenue') >= 0 || nNorm.indexOf('av.') >= 0 || nNorm.indexOf('av ') >= 0)) {
        isRepName[ni0] = 1;
      }
    }
    var repAxisLen = 0.0;
    for (var er0 = 0; er0 < M; er0++) {
      if ((edgeFlags[er0] & 128) !== 0) repAxisLen += edgeLen[er0];
    }

    /* v54 : pré-calcul topologique des corridors inter-carrefours (degré != 2), listes entrantes & ancre BFS */
    var headIn = new Int32Array(N);
    for (var niIn = 0; niIn < N; niIn++) headIn[niIn] = -1;
    var nextIn = new Int32Array(M);
    var undirNbrs = new Array(N);
    var incCatsByNode = new Array(N);
    for (var niU = 0; niU < N; niU++) { undirNbrs[niU] = []; incCatsByNode[niU] = []; }
    var catEndpoints = new Array(catalogLen);
    var catBidirS0 = new Uint8Array(catalogLen);
    var catFwdVec = new Float64Array(catalogLen * 2);
    for (var eTop = 0; eTop < M; eTop++) {
      var uT = edgeU[eTop], vT = edgeV[eTop];
      nextIn[eTop] = headIn[vT];
      headIn[vT] = eTop;
      var cT = edgeCatIdx[eTop];
      if ((edgeFlags[eTop] & (1024 | 4096)) === 0) {
        if (undirNbrs[uT].indexOf(vT) < 0) undirNbrs[uT].push(vT);
        if (undirNbrs[vT].indexOf(uT) < 0) undirNbrs[vT].push(uT);
        if (cT >= 0 && cT < catalogLen) {
          if (incCatsByNode[uT].indexOf(cT) < 0) incCatsByNode[uT].push(cT);
          if (incCatsByNode[vT].indexOf(cT) < 0) incCatsByNode[vT].push(cT);
          if (!catEndpoints[cT]) {
            catEndpoints[cT] = [uT, vT];
            catFwdVec[cT * 2] = (nodeLon[vT] - nodeLon[uT]) * 0.657;
            catFwdVec[cT * 2 + 1] = nodeLat[vT] - nodeLat[uT];
          } else if (catEndpoints[cT][0] === vT && catEndpoints[cT][1] === uT) {
            catBidirS0[cT] = 1;
          }
        }
      }
    }
    var isJunctionNode = new Uint8Array(N);
    var g0JuncNodes = [];
    var bfsAnchor = -1;
    for (var nj0 = 0; nj0 < N; nj0++) {
      if (undirNbrs[nj0].length !== 2) isJunctionNode[nj0] = 1;
      if (nodeInside[nj0] && isJunctionNode[nj0]) {
        var hasG0E = false, hasStructE = false;
        for (var eoJ = headOut[nj0]; eoJ !== -1; eoJ = nextOut[eoJ]) {
          if ((edgeOpenMask[eoJ] & 1) !== 0 && (edgeFlags[eoJ] & 8) !== 0) {
            hasG0E = true;
            if ((edgeFlags[eoJ] & 4) !== 0) hasStructE = true;
          }
        }
        if (hasG0E) {
          g0JuncNodes.push(nj0);
          if (bfsAnchor < 0 && hasStructE) bfsAnchor = nj0;
        }
      }
    }
    if (bfsAnchor < 0 && g0JuncNodes.length > 0) bfsAnchor = g0JuncNodes[0];

    /* Regroupe tous les sous-brins consécutifs entre deux vrais carrefours (isJunctionNode === 1) */
    var corridorCats = new Array(catalogLen);
    for (var ciC = 0; ciC < catalogLen; ciC++) {
      var epC = catEndpoints[ciC];
      if (!epC) { corridorCats[ciC] = [ciC]; continue; }
      var grpSet = [ciC];
      var qN = [];
      if (!isJunctionNode[epC[0]]) qN.push(epC[0]);
      if (!isJunctionNode[epC[1]]) qN.push(epC[1]);
      var seenN = {};
      seenN[epC[0]] = 1; seenN[epC[1]] = 1;
      while (qN.length > 0) {
        var curN = qN.pop();
        var cList = incCatsByNode[curN];
        for (var kC = 0; kC < cList.length; kC++) {
          var nbCat = cList[kC];
          if (grpSet.indexOf(nbCat) < 0) grpSet.push(nbCat);
          var epNb = catEndpoints[nbCat];
          if (epNb) {
            for (var z = 0; z < 2; z++) {
              var nxtN = epNb[z];
              if (!seenN[nxtN]) {
                seenN[nxtN] = 1;
                if (!isJunctionNode[nxtN]) qN.push(nxtN);
              }
            }
          }
        }
      }
      corridorCats[ciC] = grpSet;
    }

    var bfsQueue = new Int32Array(N + 4);
    var bfsSeenF = new Uint8Array(N);
    var bfsSeenB = new Uint8Array(N);
    function countMutuallyReachableJuncs(openArr) {
      if (bfsAnchor < 0 || g0JuncNodes.length === 0) return g0JuncNodes.length;
      for (var i = 0; i < N; i++) { bfsSeenF[i] = 0; bfsSeenB[i] = 0; }
      var qh = 0, qt = 0;
      bfsSeenF[bfsAnchor] = 1; bfsQueue[qt++] = bfsAnchor;
      while (qh < qt) {
        var u = bfsQueue[qh++];
        for (var eo = headOut[u]; eo !== -1; eo = nextOut[eo]) {
          if (!openArr[eo]) continue;
          var v = edgeV[eo];
          if (!bfsSeenF[v]) { bfsSeenF[v] = 1; bfsQueue[qt++] = v; }
        }
      }
      qh = 0; qt = 0;
      bfsSeenB[bfsAnchor] = 1; bfsQueue[qt++] = bfsAnchor;
      while (qh < qt) {
        var v2 = bfsQueue[qh++];
        for (var ei = headIn[v2]; ei !== -1; ei = nextIn[ei]) {
          if (!openArr[ei]) continue;
          var u2 = edgeU[ei];
          if (!bfsSeenB[u2]) { bfsSeenB[u2] = 1; bfsQueue[qt++] = u2; }
        }
      }
      var okCnt = 0;
      for (var j = 0; j < g0JuncNodes.length; j++) {
        var jn = g0JuncNodes[j];
        if (bfsSeenF[jn] && bfsSeenB[jn]) okCnt++;
      }
      return okCnt;
    }
    var baseS0Open = new Uint8Array(M);
    for (var eB0 = 0; eB0 < M; eB0++) baseS0Open[eB0] = (edgeOpenMask[eB0] & 1) ? 1 : 0;
    var baseReachableJuncs = Math.max(1, countMutuallyReachableJuncs(baseS0Open));

    var CATS = ['transit_pur', 'echange_sortant', 'echange_entrant', 'interne'];
    var groupedOd = [];
    var catPairCounts = [];
    var catWeightSums = [1.0, 1.0, 1.0, 1.0];
    var catMeanAff = [0.0, 0.0, 0.0, 0.0];
    var catMeanAffEff = [0.0, 0.0, 0.0, 0.0]; /* v46 : moyenne pondérée par catégorie de capture_factor(dt) * aff */
    var catMeanRepAff = [0.0, 0.0, 0.0, 0.0];
    for (var c = 0; c < 4; c++) {
      var pairs = od[CATS[c]] || [];
      catPairCounts.push(Math.max(1, pairs.length));
      var sumAff = 0.0, sumAffEff = 0.0, sumRepAff = 0.0, sumWBase = 0.0;
      var byO = {};
      var origList = [];
      var rawHpmW = new Float64Array(Math.max(1, pairs.length));
      var rawHpsW = new Float64Array(Math.max(1, pairs.length));
      var sumHpm = 0.0, sumHps = 0.0;
      for (var pi0 = 0; pi0 < pairs.length; pi0++) {
        var pCos0 = pairs[pi0].length > 4 ? pairs[pi0][4] : 0.0;
        var wB0 = (pairs[pi0].length > 6 && pairs[pi0][6] > 0) ? pairs[pi0][6] : 1.0;
        var wM = (c === 0) ? Math.max(0.35, 1.0 + P.pendular_dir_boost * pCos0) : 1.0;
        var wS = (c === 0) ? Math.max(0.35, 1.0 - P.pendular_dir_boost * pCos0) : 1.0;
        rawHpmW[pi0] = wM;
        rawHpsW[pi0] = wS;
        sumWBase += wB0;
        sumHpm += wM * wB0;
        sumHps += wS * wB0;
      }
      var meanHpm = sumWBase > 0 ? (sumHpm / sumWBase) : 1.0;
      var meanHps = sumWBase > 0 ? (sumHps / sumWBase) : 1.0;
      for (var pi = 0; pi < pairs.length; pi++) {
        var o = pairs[pi][0], d = pairs[pi][1];
        var aff = pairs[pi].length > 2 ? pairs[pi][2] : 0.0;
        var rAff = pairs[pi].length > 3 ? pairs[pi][3] : 0.0;
        var distM = pairs[pi].length > 5 ? pairs[pi][5] : 0.0; /* v47 : distance OD à vol d'oiseau (m) pour le logit EDP */
        var wBase = (pairs[pi].length > 6 && pairs[pi][6] > 0) ? pairs[pi][6] : 1.0; /* v54 : poids capillaire */
        var affEff = aff * (1.0 - Math.exp(-(P.ms_cap_k || 4.0) * (P.l15_gt_rel_gain || 0.30) * aff)); /* v46 : aff * capture_factor(dt) */
        sumAff += aff * wBase;
        sumAffEff += affEff * wBase;
        sumRepAff += rAff * wBase;
        var gF = (c === 0 && pairs[pi].length > 7 ) ? (pairs[pi][7] | 0) : 0; /* v57 : profil (1 = guidé GPS) */
        var oKey = o + '|' + gF;
        if (!byO[oKey]) {
          byO[oKey] = [];
          origList.push([o, gF, oKey]);
        }
        byO[oKey].push({
          d: d,
          wBase: wBase,
          aff: aff,
          rAff: rAff,
          distM: distM,
          idx: pi, /* v47 : index dans la catégorie (lookup edpByCat) */
          wHpm: Math.round((rawHpmW[pi] / meanHpm) * 1e6) / 1e6,
          wHps: Math.round((rawHpsW[pi] / meanHps) * 1e6) / 1e6
        });
      }
      catWeightSums[c] = sumWBase > 0 ? sumWBase : 1.0;
      catMeanAff[c] = sumWBase > 0 ? (sumAff / sumWBase) : 0.0;
      catMeanAffEff[c] = sumWBase > 0 ? (sumAffEff / sumWBase) : 0.0;
      catMeanRepAff[c] = sumWBase > 0 ? (sumRepAff / sumWBase) : 0.0;
      var groups = [];
      for (var oi = 0; oi < origList.length; oi++) {
        var orig = origList[oi];
        groups.push({ o: orig[0], g: orig[1], items: byO[orig[2]] });
      }
      groupedOd.push(groups);
    }

    var dist = new Float64Array(N);
    var prevEdge = new Int32Array(N);
    var heapNode = new Int32Array(N + 8);
    var heapDist = new Float64Array(N + 8);
    var seenNameStamp = new Int32Array(Math.max(1, names.length));
    var stampCounter = 1;

    function runSingleSourceDijkstra(src, openArr, costArr) {
      for (var i = 0; i < N; i++) {
        dist[i] = 1e30;
        prevEdge[i] = -1;
      }
      dist[src] = 0.0;
      var hSize = 1;
      heapNode[0] = src;
      heapDist[0] = 0.0;

      while (hSize > 0) {
        var u = heapNode[0];
        var dU = heapDist[0];
        hSize--;
        if (hSize > 0) {
          var lastN = heapNode[hSize];
          var lastD = heapDist[hSize];
          var idx = 0;
          var half = hSize >> 1;
          while (idx < half) {
            var left = (idx << 1) + 1;
            var right = left + 1;
            var best = left;
            if (right < hSize && heapDist[right] < heapDist[left]) best = right;
            if (lastD <= heapDist[best]) break;
            heapNode[idx] = heapNode[best];
            heapDist[idx] = heapDist[best];
            idx = best;
          }
          heapNode[idx] = lastN;
          heapDist[idx] = lastD;
        }

        if (dU > dist[u]) continue;

        for (var e = headOut[u]; e !== -1; e = nextOut[e]) {
          if (!openArr[e]) continue;
          var v = edgeV[e];
          var nd = dU + costArr[e];
          if (nd < dist[v]) {
            dist[v] = nd;
            prevEdge[v] = e;
            var cur = hSize++;
            if (cur >= heapNode.length) {
              var nHN = new Int32Array(heapNode.length * 2);
              var nHD = new Float64Array(heapDist.length * 2);
              nHN.set(heapNode);
              nHD.set(heapDist);
              heapNode = nHN;
              heapDist = nHD;
            }
            while (cur > 0) {
              var parent = (cur - 1) >> 1;
              if (heapDist[parent] <= nd) break;
              heapNode[cur] = heapNode[parent];
              heapDist[cur] = heapDist[parent];
              cur = parent;
            }
            heapNode[cur] = v;
            heapDist[cur] = nd;
          }
        }
      }
    }

    function getFixedCatUnitsJs() {
      var locTot = P.local_ref_equiv_units || 20.0;
      var trU = (typeof P.transit_equiv_units === 'number') ? P.transit_equiv_units : 80.0;
      var sp = P.insee_local_split || [0.426, 0.434, 0.140];
      return [trU, locTot * sp[0], locTot * sp[1], locTot * sp[2]];
    }

    function getFixedSharesJs() {
      var u = getFixedCatUnitsJs();
      var tot = Math.max(1e-9, u[0] + u[1] + u[2] + u[3]);
      return [u[0] / tot, u[1] / tot, u[2] / tot, u[3] / tot];
    }

    function buildScenarioState(scIdx, liveRulesList, repOnewayActive, repParvisActive) {
      var openEval = new Uint8Array(M);
      var openLoc = new Uint8Array(M);
      var spd = new Float64Array(M);
      var bit = 1 << scIdx;

      for (var e = 0; e < M; e++) {
        openEval[e] = (edgeOpenMask[e] & bit) ? 1 : 0;
        openLoc[e] = (edgeLocMask[e] & bit) ? 1 : 0;
        spd[e] = (scIdx === 3) ? edgeSpd3[e] : edgeSpd0[e];
      }

      function endpointStillConnected(eCut, arr) {
        var uC = edgeU[eCut], vC = edgeV[eCut];
        var uHasOut = false, vHasIn = false;
        for (var eo = headOut[uC]; eo !== -1; eo = nextOut[eo]) {
          if (eo !== eCut && arr[eo]) { uHasOut = true; break; }
        }
        if (!uHasOut) return false;
        for (var ei2 = 0; ei2 < M; ei2++) {
          if (ei2 !== eCut && arr[ei2] && edgeV[ei2] === vC) { vHasIn = true; break; }
        }
        return vHasIn;
      }

      /* Projet RD 20 : coupe le sens auto 4-Chemins -> Mairie (voie réservée BUS) + apaisement Mairie -> 4-Chemins */
      if (repOnewayActive) {
        for (var er = 0; er < M; er++) {
          if ((edgeFlags[er] & 64) !== 0) {
            var inG0r = (edgeFlags[er] & 8) !== 0;
            if (endpointStillConnected(er, openEval)) openEval[er] = 0;
            if (!inG0r || endpointStillConnected(er, openLoc)) openLoc[er] = 0;
          } else if ((edgeFlags[er] & 128) !== 0) {
            spd[er] = Math.min(spd[er], P.rep_calm_kmh);
          }
        }
        /* Variante étude de pôle M15 : ouverture du sens de report Ouest->Est sur rue Ferragus + piétonnisation parvis Mairie */
        if (repParvisActive) {
          for (var efv = 0; efv < M; efv++) {
            if ((edgeFlags[efv] & 1024) !== 0) {
              openEval[efv] = 1;
              if ((edgeFlags[efv] & 8) !== 0) openLoc[efv] = 1;
            }
          }
          for (var epv = 0; epv < M; epv++) {
            if ((edgeFlags[epv] & 512) !== 0) {
              var inG0p = (edgeFlags[epv] & 8) !== 0;
              if (endpointStillConnected(epv, openEval)) openEval[epv] = 0;
              if (!inG0p || endpointStillConnected(epv, openLoc)) openLoc[epv] = 0;
            }
          }
        }
      }

      var blockedRules = {};
      if (liveRulesList && liveRulesList.length > 0) {
        for (var ri = 0; ri < liveRulesList.length; ri++) {
          var rule = liveRulesList[ri];
          var targetCatMap = null;
          if (!(rule.scope === 'street' && rule.nameIdx >= 0) && rule.catIdx >= 0 && rule.catIdx < catalogLen) {
            targetCatMap = {};
            var cGrp = corridorCats[rule.catIdx] || [rule.catIdx];
            for (var cg = 0; cg < cGrp.length; cg++) targetCatMap[cGrp[cg]] = 1;
          }
          var matchedEdges = [];
          var sxx = 0.0, sxy = 0.0, syy = 0.0;
          for (var e2 = 0; e2 < M; e2++) {
            if ((edgeFlags[e2] & 1024) !== 0) continue;
            var match = (rule.scope === 'street' && rule.nameIdx >= 0)
              ? (edgeNameIdx[e2] === rule.nameIdx)
              : !!(targetCatMap && targetCatMap[edgeCatIdx[e2]]);
            if (!match) continue;
            matchedEdges.push(e2);
            if ((edgeFlags[e2] & 4096) === 0) {
              var dx0 = (nodeLon[edgeV[e2]] - nodeLon[edgeU[e2]]) * 0.657;
              var dy0 = nodeLat[edgeV[e2]] - nodeLat[edgeU[e2]];
              sxx += dx0 * dx0; sxy += dx0 * dy0; syy += dy0 * dy0;
            }
          }
          if (!matchedEdges.length) continue;

          var bakEval = new Uint8Array(matchedEdges.length);
          var bakLoc = new Uint8Array(matchedEdges.length);
          var bakSpd = new Float64Array(matchedEdges.length);
          for (var bi = 0; bi < matchedEdges.length; bi++) {
            var em0 = matchedEdges[bi];
            bakEval[bi] = openEval[em0]; bakLoc[bi] = openLoc[em0]; bakSpd[bi] = spd[em0];
          }

          var dirc = rule.direction || 'ns';
          var wantX = (dirc === 'we') ? 1.0 : ((dirc === 'ew') ? -1.0 : 0.0);
          var wantY = (dirc === 'sn') ? 1.0 : ((dirc === 'ns') ? -1.0 : 0.0);
          var tr = sxx + syy;
          var det = sxx * syy - sxy * sxy;
          var lam1 = 0.5 * tr + Math.sqrt(Math.max(0.0, 0.25 * tr * tr - det));
          var axX = wantX, axY = wantY;
          if (tr > 1e-12) {
            var vx = (Math.abs(sxy) > 1e-12) ? sxy : ((sxx >= syy) ? 1.0 : 0.0);
            var vy = (Math.abs(sxy) > 1e-12) ? (lam1 - sxx) : ((sxx >= syy) ? 0.0 : 1.0);
            var vn = Math.hypot(vx, vy) || 1.0;
            vx /= vn; vy /= vn;
            var proj = vx * wantX + vy * wantY;
            if (Math.abs(proj) >= 0.22) {
              axX = (proj >= 0) ? vx : -vx;
              axY = (proj >= 0) ? vy : -vy;
            }
          }

          for (var mi = 0; mi < matchedEdges.length; mi++) {
            var eM = matchedEdges[mi];
            var inG0 = (edgeFlags[eM] & 8) !== 0;
            var isVirtRev = (edgeFlags[eM] & 4096) !== 0;
            var isMwy = (edgeFlags[eM] & 2) !== 0;
            if (rule.action === 'filter') {
              if (!isMwy) {
                openEval[eM] = 0;
                openLoc[eM] = 0;
              }
            } else if (rule.action === 'calm20') {
              spd[eM] = Math.min(spd[eM], P.apaise_kmh);
            } else if (rule.action === 'reopen') {
              if (!isVirtRev) {
                openEval[eM] = 1;
                if (inG0) openLoc[eM] = 1;
                spd[eM] = edgeSpd0[eM];
              } else {
                openEval[eM] = 0;
                openLoc[eM] = 0;
              }
            } else if (rule.action === 'twoway') {
              openEval[eM] = 1;
              if (inG0) openLoc[eM] = 1;
              spd[eM] = edgeSpd0[eM];
            } else if (rule.action === 'oneway') {
              if (isMwy) continue;
              var dxE = (nodeLon[edgeV[eM]] - nodeLon[edgeU[eM]]) * 0.657;
              var dyE = nodeLat[edgeV[eM]] - nodeLat[edgeU[eM]];
              var dotAxis = dxE * axX + dyE * axY;
              if (Math.abs(dotAxis) < 1e-9) dotAxis = dxE * wantX + dyE * wantY;
              if (dotAxis < 0) {
                openEval[eM] = 0;
                openLoc[eM] = 0;
              } else {
                openEval[eM] = 1;
                if (inG0) openLoc[eM] = 1;
              }
            }
          }

          if (rule.action === 'filter' || rule.action === 'oneway') {
            var reachNow = countMutuallyReachableJuncs(openEval);
            if (reachNow < Math.floor(0.90 * baseReachableJuncs)) {
              for (var rbi = 0; rbi < matchedEdges.length; rbi++) {
                var emR = matchedEdges[rbi];
                openEval[emR] = bakEval[rbi]; openLoc[emR] = bakLoc[rbi]; spd[emR] = bakSpd[rbi];
              }
              blockedRules[rule.key] = "Coupure annulée : isolerait un secteur entier sans itinéraire de sortie (" + reachNow + "/" + baseReachableJuncs + " carrefours reliés).";
            }
          }
        }
      }

      return { openEval: openEval, openLoc: openLoc, spd: spd, blockedRules: blockedRules };
    }

    function evaluateCore(state, periodMode, shiftsArr, l15Active, repOnewayActive, evapRate, edpByCat) {
      var evapRateV = (typeof evapRate === 'number') ? Math.min(1.0, Math.max(0.0, evapRate)) : 0.0; /* v46 : retrait évaporatif de Cairns (transit pur uniquement) */
      var prdM = periodMode || 'peak';
      var isPeak = (prdM !== 'offpeak');
      var exclMwy = (P.exclude_mwy_commune !== false);
      var minTouchM = P.min_commune_touch_m || 200.0;
      var openEval = state.openEval;
      var spd = state.spd;

      var tMove = new Float64Array(M);
      var cap = new Float64Array(M);
      var bg = new Float64Array(M);
      var jDelEff = new Float64Array(M);
      var revIdx = new Int32Array(M);
      var isOne = new Uint8Array(M);
      var latConfW = new Float64Array(M);
      var extraHPen = new Float64Array(M);

      for (var e = 0; e < M; e++) {
        var s = Math.max(5.0, spd[e]);
        tMove[e] = edgeLen[e] / (s / 3.6) + edgeLen[e] * edgeLent[e]; /* v73 : lenteur des rues locales, en s/m */
        var rv = -1;
        var revs = edgeRevList[e];
        if (revs && edgeU[e] !== edgeV[e]) {
          for (var rIdx = 0; rIdx < revs.length; rIdx++) {
            if (openEval[revs[rIdx]]) { rv = revs[rIdx]; break; }
          }
        }
        revIdx[e] = rv;
        var osmOne = (edgeFlags[e] & 1) !== 0;
        var isStructE = (edgeFlags[e] & 4) !== 0;
        var one = osmOne || (rv < 0);
        isOne[e] = one ? 1 : 0;
        var isRepKeep = (edgeFlags[e] & 128) !== 0;
        var isRepVHugo = (edgeFlags[e] & 256) !== 0;
        var rawCap = one ? edgeCap1[e] : edgeCap2[e];
        if (repOnewayActive && isRepKeep) {
          /* 1 seule voie auto conservée (l'autre file est dédiée aux BUS à contre-sens + piste cyclable 2 sens rive SO) */
          rawCap = edgeCap2[e] * P.rep_keep_cap_factor;
        }
        cap[e] = Math.max(50.0, rawCap);
        var bgMult = (l15Active && ((edgeFlags[e] & 32) !== 0)) ? (1.0 - P.l15_bg_relief) : 1.0;
        bg[e] = openEval[e] ? ((isPeak ? edgeBgPk[e] : edgeBgOff[e]) * cap[e] * bgMult) : 0.0;
        var jMult = (((edgeFlags[e] & 16) !== 0) && one && (edgeJDel[e] < 10.0)) ? P.oneway_static_jdel_factor : 1.0;
        if (repOnewayActive) {
          if (isRepKeep && one) jMult *= P.rep_oneway_jdel_factor;
          else if (isRepVHugo && !isRepKeep) jMult *= P.rep_vhugo_jdel_factor;
        }
        jDelEff[e] = edgeJDel[e] * jMult;
        latConfW[e] = one ? P.oneway_shear_factor : 1.0;
        var sbOw = (!isStructE) && one && (!osmOne);
        var calmE = (!isStructE) && (s <= 21.0);
        extraHPen[e] = (sbOw ? P.sb_oneway_transit_pen : 0.0) + (calmE ? P.calm_transit_pen : 0.0);
      }

      var qTot = new Float64Array(M);
      var rhoArr = new Float64Array(M);
      var inAll = new Float64Array(N);
      var inLoc = new Float64Array(N);
      var outLoc = new Float64Array(N);
      var busInNodes = new Float64Array(N);
      /* v69 : files d'attente. Une approche est « à feu » si son délai de base est celui d'un feu (12 s) ou d'un croisement d'axes (8 s) */
      var partChoix = P.file_part_choix == null ? 0 : P.file_part_choix, FILES = P.file_kappa_axe > 0, aFeu = new Uint8Array(M), capF = new Float64Array(M), refus = new Float64Array(M), outAll = new Float64Array(N), perte = new Float64Array(N), fileH = P.file_periode_h || 1.0, retardBus = new Float64Array(M), rouge = new Float64Array(M), partV = new Float64Array(M);
      if (FILES) for (var ef = 0; ef < M; ef++) {
        aFeu[ef] = rawEdges[ef][22] > 0 ? 1 : 0; capF[ef] = Math.max(30.0, rawEdges[ef][22] || 0.0); retardBus[ef] = rawEdges[ef][19] || 0.0;
        rouge[ef] = aFeu[ef] ? 0.5 * P.feu_cycle_s * Math.pow(1.0 - rawEdges[ef][23], 2) * jDelEff[ef] / Math.max(0.1, edgeJDel[ef]) : 0.0; partV[ef] = rawEdges[ef][23] || 0.0;
      }
      if (repOnewayActive) {
        var qBusContra = isPeak ? P.rep_bus_uvp_peak : P.rep_bus_uvp_offpeak;
        for (var eb = 0; eb < M; eb++) {
          if ((edgeFlags[eb] & 64) !== 0) {
            busInNodes[edgeV[eb]] += qBusContra;
          }
        }
      }

      function computeTimes(usage, scaleMult, outTt) {
        var i, n;
        for (n = 0; n < N; n++) { inAll[n] = busInNodes[n]; inLoc[n] = 0.0; outLoc[n] = 0.0; }
        for (i = 0; i < M; i++) {
          if (!openEval[i]) { qTot[i] = 0.0; rhoArr[i] = 0.0; continue; }
          var q = usage[i] * scaleMult + bg[i];   // v62 : fond régional figé sur S0, une voiture renvoyée sur l'A1 s'y ajoute
          qTot[i] = q;
          var r = q / cap[i];
          if (r > P.rho_cap) r = P.rho_cap;
          rhoArr[i] = r;
          inAll[edgeV[i]] += q;
          if ((edgeFlags[i] & 4) === 0) {
            var qw = q * latConfW[i];
            inLoc[edgeV[i]] += qw;
            outLoc[edgeU[i]] += qw;
          }
        }
        if (FILES) {
          /* une file plus longue que la rue bloque une partie du carrefour amont, à proportion des voitures qui vont vers cette rue */
          for (n = 0; n < N; n++) { outAll[n] = 0.0; perte[n] = 0.0; }
          for (i = 0; i < M; i++) if (openEval[i]) outAll[edgeU[i]] += qTot[i];
          for (var tour = 0; tour < 3; tour++) {
            for (n = 0; n < N; n++) refus[n] = 0.0;
            for (i = 0; i < M; i++) {
              if (!openEval[i] || !aFeu[i]) continue;
              var cE = capF[i] * (1.0 - Math.min(P.file_perte_max, perte[edgeV[i]])), xE = qTot[i] / cE;
              if (xE <= 1.0) continue;
              var stock = 0.5 * (qTot[i] - cE) * fileH * P.file_m_par_voiture / Math.max(1.0, edgeLanes[i] || 1.0);
              refus[edgeU[i]] += (qTot[i] / Math.max(1.0, outAll[edgeU[i]])) * Math.min(1.0, stock / Math.max(20.0, edgeLen[i])) * (1.0 - 1.0 / xE);
            }
            for (n = 0; n < N; n++) perte[n] = refus[n];
          }
        }
        for (i = 0; i < M; i++) {
          if (!openEval[i]) { outTt[i] = 1e9; continue; }
          var rho = rhoArr[i];
          var isStruct = (edgeFlags[i] & 4) !== 0;
          var fac;
          if (isStruct) {
            fac = 1.0 + P.str_a * Math.pow(rho, P.str_b) + P.str_c * Math.pow(Math.max(0.0, rho - P.str_rho0), 3);
          } else {
            fac = 1.0 + P.loc_a * Math.pow(rho, P.loc_b) + P.loc_c * Math.pow(Math.max(0.0, rho - P.loc_rho0), 2);
          }
          var t;
          if (FILES && aFeu[i]) {
            /* feu : attente du rouge puis file (formule du Highway Capacity Manual), à la place du terme de sursaturation */
            fac = isStruct ? 1.0 + P.str_a * Math.pow(Math.min(1.0, rho), P.str_b) : 1.0 + P.loc_a * Math.pow(Math.min(1.0, rho), P.loc_b);
            var cF = capF[i] * (1.0 - Math.min(P.file_perte_max, perte[edgeV[i]])), xF = Math.min(P.file_x_max, qTot[i] / cF);
            t = tMove[i] * fac + rouge[i] / (1.0 - partV[i] * Math.min(1.0, xF))
              + 900.0 * fileH * ((xF - 1.0) + Math.sqrt((xF - 1.0) * (xF - 1.0) + 4.0 * xF / (cF * fileH)));
          } else t = tMove[i] * fac + jDelEff[i];
          var rr = revIdx[i];
          if (((edgeFlags[i] & 16) !== 0) && rr >= 0) {
            var rhoOpp = Math.min(P.rho_cap, qTot[rr] / cap[rr]);
            t += tMove[i] * P.cross_k * rhoOpp * (1.0 + P.cross_rho * rho);
          }
          var vv = edgeV[i];
          if (isStruct) {
            if ((edgeFlags[i] & 2) === 0) {
              var qLat = inLoc[vv] + outLoc[vv];
              t += Math.min(P.shear_max, P.shear_t0 * Math.pow(qLat / P.shear_qref, P.shear_exp) * (P.shear_base + P.shear_rho * rho));
            }
          } else {
            var qConf = Math.max(0.0, inAll[vv] - qTot[i]);
            var cf = Math.min(P.conf_max, P.conf_t0 * Math.pow(qConf / P.conf_qref, P.shear_exp) * (P.shear_base + P.shear_rho * rho));
            t += cf * (isOne[i] ? P.oneway_junction_factor : 1.0);
          }
          outTt[i] = FILES ? t + partChoix * Math.min(P.file_retard_max_s, retardBus[i] * qTot[i]) : t;
        }
      }

      var curTt = new Float64Array(M);
      var routeCost = new Float64Array(M);
      var hWeight = P.hierarchy_weight;

      var iters = isPeak ? Math.max(1, P.bpr_iters) : Math.max(1, P.offpeak_iters);
      var demandMult = isPeak ? P.peak_demand_factor : P.offpeak_demand_factor;
      var scaleMultAll = demandMult * P.demand_scale_h;

      var usageEdges = new Float64Array(M);
      var usageTransit = new Float64Array(M);
      var usageNames = new Float64Array(Math.max(1, names.length));
      var catEdges = [
        new Float64Array(M),
        new Float64Array(M),
        new Float64Array(M),
        new Float64Array(M)
      ];
      var catMsaTrips = [0.0, 0.0, 0.0, 0.0];
      /* v58 : mêmes trajets qu'en S0 (poids constants), pour un temps moyen comparable entre scénarios */
      var fixEdges = [new Float64Array(M), new Float64Array(M), new Float64Array(M), new Float64Array(M)];
      var curFixEdges = [new Float64Array(M), new Float64Array(M), new Float64Array(M), new Float64Array(M)];
      var fixMsaTrips = [0.0, 0.0, 0.0, 0.0];
      var catNOk = [0, 0, 0, 0];
      var vehReseauEq = 0.0;
      var vehCommuneEq = 0.0;
      var trTotalEq = 0.0;
      var trCrossEq = 0.0;
      var trCrossMsaTrips = 0.0;
      var trCrossEdges = new Float64Array(M);
      var curTrCrossEdges = new Float64Array(M);
      var catUnitsArr = getFixedCatUnitsJs();
      var prdMults = (prdM === 'hpm') ? [1.0, 1.28, 1.22, 0.85]
                   : ((prdM === 'hps') ? [1.0, 0.88, 1.26, 1.05] : [1.0, 1.0, 1.0, 1.0]);
      var freightFloor = (typeof P.freight_incompressible_share === 'number') ? P.freight_incompressible_share : 0.18;

      var curUsageEdges = new Float64Array(M);
      var curUsageTransit = new Float64Array(M);
      var curUsageNames = new Float64Array(Math.max(1, names.length));
      var curCatEdges = [
        new Float64Array(M),
        new Float64Array(M),
        new Float64Array(M),
        new Float64Array(M)
      ];

      /* v55 (SRC-26) : graphe d'états de virage sélectif côté navigateur (parité exacte avec _FastPaths Python) */
      var rawTurnBans = simNet.forbidden_turns || [];
      var useTurnAug = false;
      var destStateAug = null;
      var augHead = null, augNext = null, augTo = null, augRealE = null;
      var nAugStates = N;
      var stopMark62 = null, stopId62 = 0, stopN62 = 0;
      var distAug = null, prevStateAug = null, prevRealEAug = null;
      if (rawTurnBans.length > 0) {
        var rawBanMap = {};
        var validRawBans = [];
        for (var tbi = 0; tbi < rawTurnBans.length; tbi++) {
          var eiB = rawTurnBans[tbi][0], eoB = rawTurnBans[tbi][1];
          if (eiB >= 0 && eiB < M && eoB >= 0 && eoB < M && openEval[eiB] && openEval[eoB] && edgeV[eiB] === edgeU[eoB]) {
            var bk0 = eiB + '_' + eoB;
            if (!rawBanMap[bk0]) {
              rawBanMap[bk0] = 1;
              validRawBans.push(rawTurnBans[tbi]);
            }
          }
        }
        if (validRawBans.length > 0) {
          var outByU = new Array(N);
          for (var nu0 = 0; nu0 < N; nu0++) outByU[nu0] = [];
          for (var eOrd = 0; eOrd < M; eOrd++) {
            if (openEval[eOrd]) outByU[edgeU[eOrd]].push(eOrd);
          }
          var safeBanMap = {};
          var isRestNode = new Uint8Array(N);
          var nRestN = 0;
          for (var sbi = 0; sbi < validRawBans.length; sbi++) {
            var eiS = validRawBans[sbi][0], eoS = validRawBans[sbi][1];
            var vMid = edgeV[eiS], uPrv = edgeU[eiS];
            var outsV = outByU[vMid];
            var hasAltExit = false;
            for (var ovi = 0; ovi < outsV.length; ovi++) {
              var fAlt = outsV[ovi];
              if (fAlt !== eoS && edgeV[fAlt] !== uPrv && !rawBanMap[eiS + '_' + fAlt]) {
                hasAltExit = true;
                break;
              }
            }
            if (hasAltExit) {
              safeBanMap[eiS + '_' + eoS] = 1;
              if (!isRestNode[vMid]) { isRestNode[vMid] = 1; nRestN++; }
            }
          }
          if (nRestN > 0) {
            useTurnAug = true;
            destStateAug = new Int32Array(N);
            var nxtSt = N;
            for (var vr = 0; vr < N; vr++) {
              destStateAug[vr] = isRestNode[vr] ? (nxtSt++) : vr;
            }
            var arrStateE = new Int32Array(M);
            for (var ea = 0; ea < M; ea++) {
              arrStateE[ea] = (openEval[ea] && isRestNode[edgeV[ea]]) ? (nxtSt++) : -1;
            }
            nAugStates = nxtSt;
            var adjBuckets = new Array(nAugStates);
            for (var ab = 0; ab < nAugStates; ab++) adjBuckets[ab] = [];
            for (var eDep = 0; eDep < M; eDep++) {
              if (!openEval[eDep]) continue;
              var uD = edgeU[eDep], vD = edgeV[eDep];
              var tgtD = isRestNode[vD] ? arrStateE[eDep] : vD;
              adjBuckets[uD].push(tgtD, eDep);
            }
            for (var eIn = 0; eIn < M; eIn++) {
              var sE = arrStateE[eIn];
              if (sE < 0) continue;
              var vIn = edgeV[eIn];
              adjBuckets[sE].push(destStateAug[vIn], -1);
              var outsIn = outByU[vIn];
              for (var foI = 0; foI < outsIn.length; foI++) {
                var fOut = outsIn[foI];
                if (safeBanMap[eIn + '_' + fOut]) continue;
                var vfO = edgeV[fOut];
                var tgtF = isRestNode[vfO] ? arrStateE[fOut] : vfO;
                adjBuckets[sE].push(tgtF, fOut);
              }
            }
            var totArcs = 0;
            for (var st0 = 0; st0 < nAugStates; st0++) totArcs += (adjBuckets[st0].length >> 1);
            augHead = new Int32Array(nAugStates);
            var augEnd = new Int32Array(nAugStates);
            augTo = new Int32Array(totArcs);
            augRealE = new Int32Array(totArcs);
            var ptrA = 0;
            for (var st1 = 0; st1 < nAugStates; st1++) {
              augHead[st1] = ptrA;
              var bkt = adjBuckets[st1];
              for (var bi2 = 0; bi2 < bkt.length; bi2 += 2) {
                augTo[ptrA] = bkt[bi2];
                augRealE[ptrA] = bkt[bi2 + 1];
                ptrA++;
              }
              augEnd[st1] = ptrA;
            }
            augNext = augEnd;
            distAug = new Float64Array(nAugStates);
            stopMark62 = new Int32Array(nAugStates);
            prevStateAug = new Int32Array(nAugStates);
            prevRealEAug = new Int32Array(nAugStates);
          }
        }
      }

      function runSingleSourceDijkstraTurnAug(src, costArr) {
        for (var i = 0; i < nAugStates; i++) {
          distAug[i] = 1e30;
          prevStateAug[i] = -1;
          prevRealEAug[i] = -1;
        }
        distAug[src] = 0.0;
        var hSize = 1;
        heapNode[0] = src;
        heapDist[0] = 0.0;
        while (hSize > 0) {
          var u = heapNode[0];
          var dU = heapDist[0];
          hSize--;
          if (hSize > 0) {
            var lastN = heapNode[hSize];
            var lastD = heapDist[hSize];
            var idx = 0;
            var half = hSize >> 1;
            while (idx < half) {
              var left = (idx << 1) + 1;
              var right = left + 1;
              var best = left;
              if (right < hSize && heapDist[right] < heapDist[left]) best = right;
              if (lastD <= heapDist[best]) break;
              heapNode[idx] = heapNode[best];
              heapDist[idx] = heapDist[best];
              idx = best;
            }
            heapNode[idx] = lastN;
            heapDist[idx] = lastD;
          }
          if (dU > distAug[u]) continue;
          if (stopMark62[u] === stopId62 && --stopN62 === 0) break;
          var aStart = augHead[u], aStop = augNext[u];
          for (var ai = aStart; ai < aStop; ai++) {
            var vSt = augTo[ai];
            var reI = augRealE[ai];
            var wArc = (reI >= 0) ? Math.max(1e-6, costArr[reI]) : 1e-9;
            var nd = dU + wArc;
            if (nd < distAug[vSt]) {
              distAug[vSt] = nd;
              prevStateAug[vSt] = u;
              prevRealEAug[vSt] = reI;
              var cur = hSize++;
              if (cur >= heapNode.length) {
                var nHN = new Int32Array(heapNode.length * 2);
                var nHD = new Float64Array(heapDist.length * 2);
                nHN.set(heapNode);
                nHD.set(heapDist);
                heapNode = nHN;
                heapDist = nHD;
              }
              while (cur > 0) {
                var parent = (cur - 1) >> 1;
                if (heapDist[parent] <= nd) break;
                heapNode[cur] = heapNode[parent];
                heapDist[cur] = heapDist[parent];
                cur = parent;
              }
              heapNode[cur] = vSt;
              heapDist[cur] = nd;
            }
          }
        }
      }

      computeTimes(usageEdges, scaleMultAll, curTt);

      for (var it = 0; it < iters; it++) {
        var msaW = 2.0 / (it + 2.0);
        var keepW = 1.0 - msaW;

        for (var ei = 0; ei < M; ei++) {
          routeCost[ei] = (hWeight > 0)
            ? (curTt[ei] * Math.max(0.2, 1.0 + hWeight * (edgeHPen[ei] + extraHPen[ei])))
            : curTt[ei];
          curUsageEdges[ei] = 0.0;
          curUsageTransit[ei] = 0.0;
          curCatEdges[0][ei] = 0.0;
          curCatEdges[1][ei] = 0.0;
          curCatEdges[2][ei] = 0.0;
          curCatEdges[3][ei] = 0.0;
          curTrCrossEdges[ei] = 0.0;
        }
        for (var cf0 = 0; cf0 < 4; cf0++) curFixEdges[cf0].fill(0.0);
        for (var ni = 0; ni < curUsageNames.length; ni++) curUsageNames[ni] = 0.0;
        var curVehReseauEq = 0.0;
        var curVehCommuneEq = 0.0;
        var curTrTotalEq = 0.0;
        var curTrCrossEq = 0.0;
        var curTrCrossTrips = 0.0;

        for (var c = 0; c < 4; c++) {
          var unitW = (catUnitsArr[c] * prdMults[c]) / catWeightSums[c];
          var msRate = shiftsArr[c] || 0.0;
          /* v46 : les plafonds de captation deviennent des asymptotes pilotées par le gain de temps relatif (SRC-19) */
          var l15CapMax = l15Active ? (P.l15_max_capture[c] || 0.0) : 0.0;
          var repCapMax = repOnewayActive ? (P.rep_corridor_max_capture[c] || 0.0) : 0.0;
          var repCapP = repOnewayActive ? (repCapMax * (1.0 - Math.exp(-(P.ms_cap_k || 4.0) * Math.max(0.0, P.rep_dt_bus_rel || 0.0)))) : 0.0;
          var evapF = (c === 0 && evapRateV > 0.0) ? evapRateV : 0.0;
          var activeWeight = (c === 0) ? routeCost : curTt;
          var groups = groupedOd[c];
          var nOk = 0;
          var remSum = 0.0;
          var fixSum = 0.0;

          for (var gi = 0; gi < groups.length; gi++) {
            var grp = groups[gi];
            activeWeight = (c === 0 && grp.g !== 1) ? routeCost : curTt;
            if (useTurnAug) {
              /* v62 : arrêt dès que toutes les destinations sont atteintes (résultat identique, calcul plus court) */
              stopId62++; stopN62 = 0;
              for (var dm = 0; dm < grp.items.length; dm++) {
                var sm = destStateAug[grp.items[dm].d];
                if (stopMark62[sm] !== stopId62) { stopMark62[sm] = stopId62; stopN62++; }
              }
              runSingleSourceDijkstraTurnAug(grp.o, activeWeight);
            } else {
              runSingleSourceDijkstra(grp.o, openEval, activeWeight);
            }
            var items = grp.items;
            for (var di = 0; di < items.length; di++) {
              var dstObj = items[di];
              var dst = dstObj.d;
              var tDst = useTurnAug ? destStateAug[dst] : dst;
              if (dst === grp.o || (useTurnAug ? (prevStateAug[tDst] === -1) : (prevEdge[dst] === -1))) continue;
              nOk++;
              var dirW = (prdM === 'hpm') ? dstObj.wHpm : ((prdM === 'hps') ? dstObj.wHps : 1.0);
              var shiftableF = (c !== 3) ? (1.0 - freightFloor) : (1.0 - 0.5 * freightFloor);
              var l15CapP = l15Active ? (l15CapMax * (1.0 - Math.exp(-(P.ms_cap_k || 4.0) * (P.l15_gt_rel_gain || 0.30) * dstObj.aff))) : 0.0;
              /* v48 : pull EDP incrémental par paire (SRC-20) et push TC scalaire combinés en vraie forme produit */
              var edpPull = (edpByCat && edpByCat[c] && dstObj.idx !== undefined && edpByCat[c][dstObj.idx] !== undefined) ? edpByCat[c][dstObj.idx] : 0.0;
              var remF = (dstObj.wBase || 1.0) * dirW * (1.0 - shiftableF * msRate) * (1.0 - shiftableF * edpPull) * (1.0 - shiftableF * l15CapP * dstObj.aff) * (1.0 - shiftableF * repCapP * dstObj.rAff) * (1.0 - evapF);
              remSum += remF;
              var fixF = (dstObj.wBase || 1.0) * dirW;
              fixSum += fixF;
              var wTrip = unitW * remF;
              curVehReseauEq += wTrip;
              if (c === 0) curTrTotalEq += wTrip;
              var touchesCommune = false;
              var communeUrbM = 0.0;
              var communeAnyM = 0.0;
              var crossesInside = false;
              var pathUrbList = (c === 0) ? [] : null;
              stampCounter++;
              var curSt = tDst;
              var guard = 0;
              var maxGuard = useTurnAug ? (nAugStates + 4) : N;
              while (curSt !== grp.o && guard < maxGuard) {
                guard++;
                var pe;
                if (useTurnAug) {
                  pe = prevRealEAug[curSt];
                  curSt = prevStateAug[curSt];
                  if (curSt === -1) break;
                  if (pe === -1) continue;
                } else {
                  pe = prevEdge[curSt];
                  if (pe === -1) break;
                  curSt = edgeU[pe];
                }
                var uIn = nodeInside[edgeU[pe]] !== 0;
                var vIn = nodeInside[edgeV[pe]] !== 0;
                var isMwyE = (edgeFlags[pe] & 2048) !== 0;
                if (uIn && vIn) {
                  communeAnyM += edgeLen[pe];
                  if (!(exclMwy && isMwyE)) {
                    communeUrbM += edgeLen[pe];
                    if (c === 0) pathUrbList.push(pe);
                  }
                }
                curUsageEdges[pe] += wTrip;
                curCatEdges[c][pe] += remF;
                curFixEdges[c][pe] += fixF;
                if (c === 0) curUsageTransit[pe] += wTrip;
                var nmI = edgeNameIdx[pe];
                if (nmI >= 0 && seenNameStamp[nmI] !== stampCounter) {
                  seenNameStamp[nmI] = stampCounter;
                  curUsageNames[nmI] += wTrip;
                }
              }
              if (exclMwy) {
                touchesCommune = (communeUrbM >= minTouchM);
                crossesInside = (communeUrbM >= minTouchM);
              } else {
                touchesCommune = ((nodeInside[grp.o] !== 0) || (nodeInside[dst] !== 0) || (communeAnyM > 0.0));
                crossesInside = (communeAnyM > 0.0);
              }
              if (touchesCommune) curVehCommuneEq += wTrip;
              if (c === 0 && crossesInside) {
                curTrCrossEq += wTrip;
                curTrCrossTrips += remF;
                for (var pui = 0; pui < pathUrbList.length; pui++) {
                  curTrCrossEdges[pathUrbList[pui]] += remF;
                }
              }
            }
          }
          catNOk[c] = nOk;
          catMsaTrips[c] = keepW * catMsaTrips[c] + msaW * remSum;
          fixMsaTrips[c] = keepW * fixMsaTrips[c] + msaW * fixSum;
        }

        for (var ej = 0; ej < M; ej++) {
          usageEdges[ej] = keepW * usageEdges[ej] + msaW * curUsageEdges[ej];
          usageTransit[ej] = keepW * usageTransit[ej] + msaW * curUsageTransit[ej];
          catEdges[0][ej] = keepW * catEdges[0][ej] + msaW * curCatEdges[0][ej];
          catEdges[1][ej] = keepW * catEdges[1][ej] + msaW * curCatEdges[1][ej];
          catEdges[2][ej] = keepW * catEdges[2][ej] + msaW * curCatEdges[2][ej];
          catEdges[3][ej] = keepW * catEdges[3][ej] + msaW * curCatEdges[3][ej];
          for (var cf1 = 0; cf1 < 4; cf1++) fixEdges[cf1][ej] = keepW * fixEdges[cf1][ej] + msaW * curFixEdges[cf1][ej];
          trCrossEdges[ej] = keepW * trCrossEdges[ej] + msaW * curTrCrossEdges[ej];
        }
        for (var nj = 0; nj < usageNames.length; nj++) {
          usageNames[nj] = keepW * usageNames[nj] + msaW * curUsageNames[nj];
        }
        vehReseauEq = keepW * vehReseauEq + msaW * curVehReseauEq;
        vehCommuneEq = keepW * vehCommuneEq + msaW * curVehCommuneEq;
        trTotalEq = keepW * trTotalEq + msaW * curTrTotalEq;
        trCrossEq = keepW * trCrossEq + msaW * curTrCrossEq;
        trCrossMsaTrips = keepW * trCrossMsaTrips + msaW * curTrCrossTrips;

        computeTimes(usageEdges, scaleMultAll, curTt);
      }

      /* retard en plus relevé sur les horaires de bus, proportionnel au trafic : il compte en entier dans les durées, et pour la part file_part_choix dans le choix de la route */
      if (FILES) for (var er = 0; er < M; er++) if (openEval[er]) curTt[er] += (1 - partChoix) * Math.min(P.file_retard_max_s, retardBus[er] * qTot[er]);

      var meanRhoTr = 0.0;
      var totTrW = 0.0, sumRhoW = 0.0;
      var inMailleTr = 0.0;
      var vkmTrQuartiers = 0.0;
      var repFlowLen = 0.0;
      for (var em = 0; em < M; em++) {
        if ((edgeFlags[em] & 192) !== 0 && usageEdges[em] > 0) {
          repFlowLen += usageEdges[em] * edgeLen[em];
        }
        var trFlow = usageTransit[em];
        if (trFlow > 0) {
          sumRhoW += rhoArr[em] * trFlow;
          totTrW += trFlow;
          if (((edgeFlags[em] & 8) !== 0) && ((edgeFlags[em] & 4) === 0)) {
            inMailleTr += trFlow;
          }
          if (nodeInside[edgeU[em]] && nodeInside[edgeV[em]] && ((edgeFlags[em] & 4) === 0)) {
            vkmTrQuartiers += trFlow * scaleMultAll * edgeLen[em] / 1000.0;
          }
        }
      }
      if (totTrW > 0) meanRhoTr = sumRhoW / totTrW;

      var times = [0.0, 0.0, 0.0, 0.0];
      var timesRestants = [0.0, 0.0, 0.0, 0.0];
      var partRestante = [1.0, 1.0, 1.0, 1.0];
      for (var c2 = 0; c2 < 4; c2++) {
        var denom = catMsaTrips[c2];
        if (denom > 0) {
          var totT = 0.0;
          var ceArr = catEdges[c2];
          for (var en = 0; en < M; en++) {
            if (ceArr[en] > 0) totT += ceArr[en] * curTt[en];
          }
          timesRestants[c2] = totT / denom;
          var totFix = 0.0;
          var feArr = fixEdges[c2];
          for (var enf = 0; enf < M; enf++) {
            if (feArr[enf] > 0) totFix += feArr[enf] * curTt[enf];
          }
          times[c2] = totFix / fixMsaTrips[c2];
          partRestante[c2] = denom / fixMsaTrips[c2];
        }
      }

      var transitCommuneS = 0.0;
      if (trCrossMsaTrips > 1e-6) {
        var totInTrT = 0.0;
        var ceTr = exclMwy ? trCrossEdges : catEdges[0];
        for (var eti = 0; eti < M; eti++) {
          if (ceTr[eti] > 0 && nodeInside[edgeU[eti]] && nodeInside[edgeV[eti]]) {
            if (exclMwy && ((edgeFlags[eti] & 2048) !== 0)) continue;
            totInTrT += ceTr[eti] * curTt[eti];
          }
        }
        transitCommuneS = totInTrT / trCrossMsaTrips;
      }

      /* Loi de Little exacte évaluée sur l'état MSA final convergé (identique à Python) */
      var urbVkmFinalH = 0.0;
      var urbVhtFinalH = 0.0;
      for (var eu2 = 0; eu2 < M; eu2++) {
        if (nodeInside[edgeU[eu2]] && nodeInside[edgeV[eu2]] && !(exclMwy && ((edgeFlags[eu2] & 2048) !== 0))) {
          var qEh = usageEdges[eu2] * scaleMultAll;
          if (qEh > 0.0) {
            urbVkmFinalH += qEh * (edgeLen[eu2] / 1000.0);
            urbVhtFinalH += qEh * (curTt[eu2] / 3600.0);
          }
        }
      }
      var trCrossShare = catMsaTrips[0] > 1e-6 ? (trCrossMsaTrips / catMsaTrips[0]) : 0.0;

      var totUnitsEff = Math.max(1e-9, catUnitsArr[0] + catUnitsArr[1] + catUnitsArr[2] + catUnitsArr[3]);
      var effSharesW = [
        catUnitsArr[0] / totUnitsEff,
        catUnitsArr[1] / totUnitsEff,
        catUnitsArr[2] / totUnitsEff,
        catUnitsArr[3] / totUnitsEff
      ];
      var allWeighted = (
        effSharesW[0] * times[0] +
        effSharesW[1] * times[1] +
        effSharesW[2] * times[2] +
        effSharesW[3] * times[3]
      );

      var segFlow = new Float64Array(catalogLen);
      var segTrFlow = new Float64Array(catalogLen);
      for (var ep = 0; ep < M; ep++) {
        var ci = edgeCatIdx[ep];
        if (ci >= 0 && ci < catalogLen) {
          segFlow[ci] += usageEdges[ep];
          segTrFlow[ci] += usageTransit[ep];
        }
      }

      var bGates = simNet.border_gates || [];
      var gateInH = new Float64Array(bGates.length);
      var gateOutH = new Float64Array(bGates.length);
      for (var bgI = 0; bgI < bGates.length; bgI++) {
        var gObj = bGates[bgI];
        var sInG = 0.0, sOutG = 0.0;
        for (var gi1 = 0; gi1 < gObj.in_e.length; gi1++) sInG += usageEdges[gObj.in_e[gi1]] * scaleMultAll;
        for (var go1 = 0; go1 < gObj.out_e.length; go1++) sOutG += usageEdges[gObj.out_e[go1]] * scaleMultAll;
        gateInH[bgI] = sInG;
        gateOutH[bgI] = sOutG;
      }

      var landyFlow = 0.0;
      var repFallbackFlow = 0.0;
      var nameIdxList = [];
      for (var nk = 0; nk < names.length; nk++) {
        if (usageNames[nk] > 0.01) {
          nameIdxList.push(nk);
          if (isLandyName[nk]) landyFlow += usageNames[nk];
          if (isRepName[nk]) repFallbackFlow += usageNames[nk];
        }
      }
      var republiqueFlow = (repAxisLen > 1.0) ? (repFlowLen / repAxisLen) : repFallbackFlow;
      /* Temps commercial BUS dans le sens Quatre-Chemins -> Mairie (voie réservée RD 20 vs chaussée mixte S0) */
      var busRep4cMairieS = 0.0;
      var hasRepForbid = false;
      var qBusNow = isPeak ? P.rep_bus_uvp_peak : P.rep_bus_uvp_offpeak;
      var rhoBusNow = Math.min(0.5, qBusNow / 600.0);
      for (var ebr = 0; ebr < M; ebr++) {
        if ((edgeFlags[ebr] & 64) !== 0) {
          hasRepForbid = true;
          if (!repOnewayActive && openEval[ebr]) {
            var spdCar = Math.max(5.0, spd[ebr]);
            var tCarMove = Math.max(0.0, curTt[ebr] - edgeJDel[ebr]);
            var tCarFree = edgeLen[ebr] / (spdCar / 3.6);
            var congRatioC = Math.max(1.0, tCarMove / Math.max(0.1, tCarFree));
            var tBusBase = edgeLen[ebr] / (Math.min(spdCar, P.rep_bus_mixed_max_kmh) / 3.6);
            busRep4cMairieS += tBusBase * (1.0 + 0.85 * (congRatioC - 1.0)) + edgeJDel[ebr];
          } else {
            busRep4cMairieS += (edgeLen[ebr] / (P.rep_bus_free_kmh / 3.6)) * (1.0 + 0.15 * rhoBusNow) + P.rep_bus_signal_factor * edgeJDel[ebr];
          }
        }
      }
      if (hasRepForbid) busRep4cMairieS += P.rep_bus_stop_dwell_s;
      nameIdxList.sort(function (a, b) { return usageNames[b] - usageNames[a]; });
      var top5 = [];
      for (var tk = 0; tk < Math.min(5, nameIdxList.length); tk++) {
        var idxN = nameIdxList[tk];
        top5.push({ nom: names[idxN], val: usageNames[idxN] });
      }

      return {
        times: times,
        timesRestants: timesRestants,
        partRestante: partRestante,
        nOk: catNOk.slice(),
        allWeighted: allWeighted,
        meanRhoTransit: meanRhoTr,
        inMailleTransit: inMailleTr,
        totTrSteps: totTrW,
        transitCommuneS: transitCommuneS,
        trCrossShare: trCrossShare,
        vehTrReseauH: trTotalEq * scaleMultAll,
        vkmTrQuartiers: vkmTrQuartiers,
        vehReseauH: vehReseauEq * scaleMultAll,
        vehCommuneH: vehCommuneEq * scaleMultAll,
        vehLocauxH: Math.max(0.0, vehReseauEq - trTotalEq) * scaleMultAll,
        vehKmUrbainH: urbVkmFinalH,
        stockVehUrbain: urbVhtFinalH,
        vitMoyUrbaineKmh: urbVhtFinalH > 1e-4 ? (urbVkmFinalH / urbVhtFinalH) : 0.0,
        landyFlow: landyFlow,
        republiqueFlow: republiqueFlow,
        busRep4cMairieS: busRep4cMairieS,
        scaleMult: scaleMultAll,
        segFlow: segFlow,
        segTrFlow: segTrFlow,
        gateInH: gateInH,
        gateOutH: gateOutH,
        top5: top5
      };
    }

    var CAT_SHIFT_MULTS = [1.00, 0.75, 0.85, 1.10];
    var evalCache = {};

    function computeExogenousPulls(scIdx, nCustomRules, repOnewayActive) {
      /* v47 : la bascule EDP (vélo/trottinette) est un logit par paire (computeEdpPairFactors) ; les pulls
         scalaires restants se limitent au bonus des aménagements manuels (flux locaux/échanges, c > 0). */
      var liveBonus = 0.0; /* v81 : une rue modifiée à la main ne retire plus de trajets d'office (1,2 % par rue avant, sans source) */
      return [
        0.0,
        Math.min(P.modal_shift_max, Math.max(0.0, liveBonus * CAT_SHIFT_MULTS[1])),
        Math.min(P.modal_shift_max, Math.max(0.0, liveBonus * CAT_SHIFT_MULTS[2])),
        Math.min(P.modal_shift_max, Math.max(0.0, liveBonus * CAT_SHIFT_MULTS[3]))
      ];
    }

    /* v48 : logit EDP incrémental par sous-flottes (vélo + trottinette électrique) & confort RD 20 spatialisé
       — miroir exact bit-à-bit des helpers Python (SRC-20). */
    function fBikeDist(dM) {
      var d = dM / 1000.0;
      if (d <= (P.edp_bike_min_km || 3.0)) return 1.0;
      if (d >= (P.edp_bike_max_km || 6.0)) return 0.0;
      return ((P.edp_bike_max_km || 6.0) - d) / ((P.edp_bike_max_km || 6.0) - (P.edp_bike_min_km || 3.0));
    }
    function fTrotDist(dM) {
      var d = dM / 1000.0;
      if (d <= (P.trot_min_km || 4.0)) return 1.0;
      if (d >= (P.trot_max_km || 8.0)) return 0.0;
      return ((P.trot_max_km || 8.0) - d) / ((P.trot_max_km || 8.0) - (P.trot_min_km || 4.0));
    }
    function edpModeLogitShare(dM, vKmh, kComfort) {
      var dKm = Math.max(0.05, dM / 1000.0);
      var tCar = dKm / (P.car_ref_speed_kmh || 16.0) * 60.0 + (P.car_access_min || 3.0);
      var tMode = dKm / Math.max(1.0, vKmh) * 60.0 * kComfort + (P.edp_access_min || 2.5);
      var z = Math.max(-60.0, Math.min(60.0, (P.theta_edp || 0.80) * (tMode - tCar)));
      return 1.0 / (1.0 + Math.exp(z));
    }
    function edpIncrementalUnit(dM, kEff) {
      if (dM <= 0.0) return 0.0;
      var k0 = (P.edp_comfort || [1.25, 1.16, 1.08, 1.02])[0] || 1.25;
      if (kEff >= k0 - 1e-12) return 0.0;
      var w = (P.edp_w_trott === undefined) ? 0.45 : P.edp_w_trott;
      var phi = (P.edp_phi_car === undefined) ? 0.71 : P.edp_phi_car;
      var vBike = P.edp_v_bike || 13.5;
      var vTrot = P.edp_v_trott || 18.0;
      var fb = fBikeDist(dM);
      var ft = fTrotDist(dM);
      var dpBike = fb > 0.0 ? (Math.max(0.0, edpModeLogitShare(dM, vBike, kEff) - edpModeLogitShare(dM, vBike, k0)) * fb) : 0.0;
      var dpTrot = ft > 0.0 ? (phi * Math.max(0.0, edpModeLogitShare(dM, vTrot, kEff) - edpModeLogitShare(dM, vTrot, k0)) * ft) : 0.0;
      return (1.0 - w) * dpBike + w * dpTrot;
    }
    function normNiveauVelo(niveau) {
      return (P.edp_lambda_levels && P.edp_lambda_levels[niveau]) ? niveau : (P.niveau_velo || 'central');
    }
    function computeEdpPairFactors(scIdx, nCustomRules, repOnewayActive, niveauVelo) {
      var lamTab = (P.edp_lambda_levels && P.edp_lambda_levels[normNiveauVelo(niveauVelo)]) || P.edp_lambda;
      var out = [];
      var kArr = P.edp_comfort || [1.25, 1.16, 1.08, 1.02];
      var kBase = kArr[Math.max(0, Math.min(3, scIdx))] || 1.25;
      var kRepMin = P.edp_rep_comfort || 0.93;
      for (var c = 0; c < 4; c++) {
        var pairs = od[CATS[c]] || [];
        var asc = (P.edp_asc || [0, 0.16, 0.16, 0.30])[c] || 0.0;
        var lam = (lamTab && lamTab[scIdx] && lamTab[scIdx][c] !== undefined) ? lamTab[scIdx][c] : 1.0;
        var arr = [];
        for (var i = 0; i < pairs.length; i++) {
          var dM = pairs[i].length > 5 ? pairs[i][5] : 0.0;
          var v = 0.0;
          if (asc > 0.0 && lam > 0.0 && dM > 0.0) {
            var rAff = (repOnewayActive && pairs[i].length > 3) ? Math.min(1.0, Math.max(0.0, pairs[i][3])) : 0.0;
            var kEff = (repOnewayActive && rAff > 0.0) ? (kBase * (1.0 - (1.0 - kRepMin) * rAff)) : kBase;
            var uInc = edpIncrementalUnit(dM, kEff);
            if (uInc > 0.0) v = Math.min(asc, lam * uInc);
          }
          arr.push(Math.round(v * 1e6) / 1e6);
        }
        out.push(arr);
      }
      return out;
    }

    function computeEndogenousPushes(exoEv, refEv, isPeak) {
      /* v46 : le « bonus ratrun » (report modal) est supprimé — l'évaporation de Cairns est un retrait de
         demande appliqué dans solveEquilibriumWithWardrop/evaluateCore, pas un report vers un mode. */
      var rhoDiff = Math.max(0.0, exoEv.meanRhoTransit - Math.max(0.65, refEv.meanRhoTransit));
      var pushes = [0.0, 0.0, 0.0, 0.0];
      for (var c = 0; c < 4; c++) {
        var notFaster = exoEv.times[c] >= refEv.times[c] * 0.999;
        var pen = Math.max(0.0, (exoEv.times[c] / Math.max(1.0, refEv.times[c])) - 1.0);
        var pushTime = P.modal_shift_elasticity * Math.max(0.0, pen - P.modal_shift_threshold) * CAT_SHIFT_MULTS[c];
        var pushCong = (isPeak && notFaster) ? (P.modal_shift_cong_sens * rhoDiff * CAT_SHIFT_MULTS[c]) : 0.0;
        pushes[c] = pushTime + pushCong;
      }
      return pushes;
    }

    function solveEquilibriumWithWardrop(scState, periodMode, refEv, scIdx, nCustom, l15Active, repOnewayActive, wardropMode, niveauVelo) {
      var prdM = periodMode || 'peak';
      var isPeak = (prdM !== 'offpeak');
      var wMode = wardropMode || P.wardrop_mode || 'symetrique';
      var pullExo = computeExogenousPulls(scIdx, nCustom, repOnewayActive);
      var edpByCat = computeEdpPairFactors(scIdx, nCustom, repOnewayActive, niveauVelo);
      var exoEv = evaluateCore(scState, prdM, pullExo, l15Active, repOnewayActive, undefined, edpByCat);
      if (scIdx === 0 && nCustom === 0 && !repOnewayActive && !l15Active) {
        return { ev: exoEv, shifts: pullExo };
      }
      var penTrEvap = Math.max(0.0, (exoEv.times[0] / Math.max(1.0, refEv.times[0])) - 1.0);
      var ratShareS0Ev = Math.min(1.0, (refEv.inMailleTransit || 0.0) / Math.max(25.0, refEv.totTrSteps || 25.0));
      var evapRate = (penTrEvap > (P.evap_trigger_pen || 0.15) && ratShareS0Ev > 0.05)
        ? ((P.evap_cairns_rate || 0.175) * ratShareS0Ev * Math.min(1.0, (penTrEvap - P.evap_trigger_pen) / 0.35)) : 0.0;
      if (evapRate > 0.0) {
        exoEv = evaluateCore(scState, prdM, pullExo, l15Active, repOnewayActive, evapRate, edpByCat);
      }
      var pushEndo = computeEndogenousPushes(exoEv, refEv, isPeak);
      var anyEndo = (pushEndo[0] > 0.0005 || pushEndo[1] > 0.0005 || pushEndo[2] > 0.0005 || pushEndo[3] > 0.0005);
      if (!anyEndo) {
        return { ev: exoEv, shifts: pullExo };
      }
      var trialShifts = [0, 0, 0, 0];
      for (var c = 0; c < 4; c++) {
        trialShifts[c] = Math.min(P.modal_shift_max, Math.max(0.0, pullExo[c] + pushEndo[c]));
      }
      var trialEv = evaluateCore(scState, prdM, trialShifts, l15Active, repOnewayActive, evapRate, edpByCat);

      if (wMode === 'off') {
        return { ev: trialEv, shifts: trialShifts };
      }

      var needReeval = false;
      var maxCat = (wMode === 'transit') ? 1 : 4;
      for (var cw = 0; cw < maxCat; cw++) {
        if (wMode === 'transit' && l15Active) continue;
        if (pushEndo[cw] <= 0.0005) continue;
        var dRaw = exoEv.times[cw] - refEv.times[cw];
        var dDrop = Math.max(0.0, exoEv.times[cw] - trialEv.times[cw]);
        var alphaC = 1.0;
        if (dRaw <= 0.0 && trialEv.times[cw] < Math.min(refEv.times[cw], exoEv.times[cw])) {
          alphaC = 0.0;
        } else if (dRaw > 0.0 && dDrop > 0.0) {
          alphaC = dRaw / (dRaw + dDrop);
        }
        if (alphaC < 0.92) {
          trialShifts[cw] = Math.min(P.modal_shift_max, Math.max(0.0, pullExo[cw] + alphaC * pushEndo[cw]));
          needReeval = true;
        }
      }
      if (needReeval) {
        trialEv = evaluateCore(scState, prdM, trialShifts, l15Active, repOnewayActive, evapRate, edpByCat);
      }
      return { ev: trialEv, shifts: trialShifts };
    }

    function rulesSignature(rulesList) {
      if (!rulesList || !rulesList.length) return 'none';
      return rulesList
        .map(function (r) { return r.key + ':' + r.action + ':' + (r.direction || '') + ':' + (r.scope || ''); })
        .sort()
        .join('|');
    }

    function simulate(scIdx, periodMode, liveRulesList, l15Active, repOnewayActive, repParvisActive, wardropMode, niveauVelo) {
      /* v58 : niveauVelo = 'prudent' | 'central' | 'optimiste' (défaut : P.niveau_velo) */
      var nivV = normNiveauVelo(niveauVelo);
      var prdM = periodMode || 'peak';
      var isPeak = (prdM !== 'offpeak');
      var wMode = wardropMode || P.wardrop_mode || 'symetrique';
      var effParvis = !!(repOnewayActive && repParvisActive);
      var rSig = rulesSignature(liveRulesList);
      var l15Tag = l15Active ? 'l1' : 'l0';
      var repTag = repOnewayActive ? (effParvis ? 'r2' : 'r1') : 'r0';
      var cacheKey = scIdx + '_' + prdM + '_' + rSig + '_' + l15Tag + '_' + repTag + '_' + wMode + '_' + nivV;
      if (evalCache[cacheKey]) return evalCache[cacheKey];

      var t0Perf = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      var shares = getFixedSharesJs();
      var nCustom = liveRulesList ? liveRulesList.length : 0;

      var s0BaseKey = '0_' + prdM + '_none_l0_r0';
      var refS0Ev;
      if (evalCache[s0BaseKey]) {
        refS0Ev = evalCache[s0BaseKey].ev;
      } else {
        var s0State = buildScenarioState(0, null, false, false);
        var edpS0 = computeEdpPairFactors(0, 0, false);
        var s0Core = evaluateCore(s0State, prdM, [0, 0, 0, 0], false, false, undefined, edpS0);
        var s0OffForPk = isPeak ? evaluateCore(s0State, 'offpeak', [0, 0, 0, 0], false, false, undefined, edpS0) : s0Core;
        evalCache[s0BaseKey] = {
          ev: s0Core,
          refS0: s0Core,
          offEv: s0OffForPk,
          shares: shares,
          periodMode: prdM,
          localFixed: true,
          modalShiftPct: 0.0,
          l15TransitShiftPct: 0.0,
          l15ExchShiftPct: 0.0,
          l15Active: false,
          repOnewayActive: false,
          repParvisActive: false,
          elapsedMs: 0
        };
        refS0Ev = s0Core;
      }

      if (scIdx === 0 && rSig === 'none' && !l15Active && !repOnewayActive) {
        var tEnd0 = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
        evalCache[s0BaseKey].elapsedMs = Math.round(tEnd0 - t0Perf);
        return evalCache[s0BaseKey];
      }

      var scState = buildScenarioState(scIdx, liveRulesList, repOnewayActive, effParvis);
      var solvedMain = solveEquilibriumWithWardrop(scState, prdM, refS0Ev, scIdx, nCustom, l15Active, repOnewayActive, wMode, nivV);
      var finalEv = solvedMain.ev;
      var shifts = solvedMain.shifts;

      var offEv = finalEv;
      if (isPeak) {
        var s0OffKey = '0_offpeak_none_l0_r0';
        var refOff = evalCache[s0OffKey] ? evalCache[s0OffKey].ev : evaluateCore(buildScenarioState(0, null, false, false), 'offpeak', [0, 0, 0, 0], false, false, undefined, computeEdpPairFactors(0, 0, false));
        offEv = solveEquilibriumWithWardrop(scState, 'offpeak', refOff, scIdx, nCustom, l15Active, repOnewayActive, wMode, nivV).ev;
      }

      /* v46 : captations effectives moyennes = cap_max * capture_factor(Delta-t) * aff (publication au manifeste) */
      var l15TrCap = l15Active ? (P.l15_max_capture[0] * catMeanAffEff[0]) : 0.0;
      var repTrCap = repOnewayActive ? (P.rep_corridor_max_capture[0] * (1.0 - Math.exp(-(P.ms_cap_k || 4.0) * Math.max(0.0, P.rep_dt_bus_rel || 0.0))) * catMeanRepAff[0]) : 0.0;
      var l15ExchCap = l15Active ? (0.5 * (P.l15_max_capture[1] * catMeanAffEff[1] + P.l15_max_capture[2] * catMeanAffEff[2])) : 0.0;
      var totTrShift = 1.0 - (1.0 - shifts[0]) * (1.0 - l15TrCap) * (1.0 - repTrCap);

      var tEnd = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      var bundle = {
        ev: finalEv,
        refS0: refS0Ev,
        offEv: offEv,
        shares: shares,
        modalShiftPct: Math.round(totTrShift * 1000) / 10,
        l15TransitShiftPct: Math.round(l15TrCap * 1000) / 10,
        l15ExchShiftPct: Math.round(l15ExchCap * 1000) / 10,
        l15Active: !!l15Active,
        repOnewayActive: !!repOnewayActive,
        repParvisActive: effParvis,
        wardropMode: wMode,
        niveauVelo: nivV,
        periodMode: prdM,
        localFixed: true,
        blockedRules: scState.blockedRules || {},
        elapsedMs: Math.round(tEnd - t0Perf)
      };
      evalCache[cacheKey] = bundle;
      return bundle;
    }

    function findNameIndex(streetNameStr) {
      if (!streetNameStr || streetNameStr === '(sans nom)') return -1;
      for (var i = 0; i < names.length; i++) {
        if (names[i] === streetNameStr) return i;
      }
      return -1;
    }

    function getSegmentAxisInfo(catIdx) {
      if (catIdx < 0 || catIdx >= catalogLen) return { bidir: true, dx: 0.0, dy: -1.0, corridorLen: 1 };
      var cGrp = corridorCats[catIdx] || [catIdx];
      return {
        bidir: !!catBidirS0[catIdx],
        dx: catFwdVec[catIdx * 2] || 0.0,
        dy: catFwdVec[catIdx * 2 + 1] || 0.0,
        corridorLen: cGrp.length
      };
    }

    return {
      simulate: simulate,
      findNameIndex: findNameIndex,
      getSegmentAxisInfo: getSegmentAxisInfo
    };
  }

  function startWhenMapReady(attempt) {
    var map = (typeof L !== 'undefined') ? window[__MAP__] : null;
    if (!map) {
      if (attempt < 80) {
        setTimeout(function () { startWhenMapReady(attempt + 1); }, 40);
      } else {
        console.error('Carte Leaflet introuvable après attente:', __MAP__);
        if ($('sim_status')) {
          $('sim_status').innerHTML = '<span style="color:#dc2626">Erreur : carte Leaflet non chargée (vérifiez votre connexion Internet pour charger Leaflet CDN).</span>';
        }
      }
      return;
    }

    ['cpanel', 'sfiche'].forEach(function (id) {
      if ($(id) && L.DomEvent) {
        L.DomEvent.disableClickPropagation($(id));
        L.DomEvent.disableScrollPropagation($(id));
      }
    });

    var CFG = __CFG__, SC = __SC__, BORD = window[__BORDERS__], CD93_SEC = window[__CD93_SECTIONS__], L15_LAY = window[__L15_LAYER__], REP_LAY = window[__REP_LAYER__], REP_PARVIS_LAY = window[__REP_PARVIS_LAYER__];
    var ACC = __ACC__, RUES = __RUES__, MODES = __MODES_N__, MCOL = __MCOL__, GRAVN = __GRAVN__, GP = __GPOIDS__;
    var CATALOG = __CATALOG__, SIM_NET = __SIM_NET__, MANUAL_FILE = __MANUAL_FILE__;

    var engine = createTrafficEngine(SIM_NET, CATALOG.length);
    var catById = {};
    var catIdxById = {};
    CATALOG.forEach(function (it, idx) {
      catById[it.id] = it;
      catIdxById[it.id] = idx;
    });

    function lay(n) { return n ? window[n] : null; }

    var liveRules = {};
    var autoSwitchDeltaOnEdit = true;
    var liveLayer = L.layerGroup().addTo(map);
    var dynFlowLayer = L.layerGroup().addTo(map);
    var dynDeltaLayer = L.layerGroup().addTo(map);
    var selectedStreetId = null;
    var activeSimResult = null;
    if (SIM_NET.initial_live_rules && SIM_NET.initial_live_rules.length > 0) {
      SIM_NET.initial_live_rules.forEach(function (ir) {
        if (ir && ir.key) {
          liveRules[ir.key] = {
            key: ir.key,
            catIdx: (catIdxById[ir.key] !== undefined) ? catIdxById[ir.key] : ir.catIdx,
            nameIdx: engine.findNameIndex(ir.nom),
            nom: ir.nom,
            action: ir.action,
            direction: ir.direction || 'ns',
            scope: ir.scope || 'street'
          };
        }
      });
      var vwDeltaRadio = document.querySelector('input[name="vw"][value="delta"]');
      if (vwDeltaRadio) vwDeltaRadio.checked = true;
    }

    function fmtVhJs(vh, signed) {
      if (!isFinite(vh)) return '0';
      var av = Math.abs(vh);
      var s = (av > 0.04 && av < 20.0) ? av.toFixed(1).replace('.', ',') : String(Math.round(av));
      if (av <= 0.04) return '0';
      return (vh < 0 ? '-' : (signed ? '+' : '')) + s;
    }

    function currentScenarioIndex() {
      var el = document.querySelector('input[name=sc]:checked');
      return el ? +el.value : 0;
    }
    function getPeriodMode() {
      var el = document.querySelector('input[name=prd]:checked');
      return el ? el.value : 'peak';
    }
    function isLigne15Active() {
      var el = $('l15_on');
      return el ? !!el.checked : false;
    }
    function isRepOnewayActive() {
      var el = $('rep_ow_on');
      return el ? !!el.checked : false;
    }
    function isRepParvisActive() {
      var el = $('rep_parvis_on');
      return el ? !!el.checked : false;
    }
    function getNiveauVelo() {
      var el = $('niveau_velo_sel');
      return el ? el.value : (SIM_NET.params.niveau_velo || 'central');
    }
    function getWardropMode() {
      var el = $('wardrop_mode_sel');
      return el ? el.value : (SIM_NET.params.wardrop_mode || 'symetrique');
    }
    function getLiveRulesList() {
      var out = [];
      Object.keys(liveRules).forEach(function (k) { out.push(liveRules[k]); });
      return out;
    }
    function formatScoreLabel(val) {
      var n = Number(val);
      var s = (isNaN(n) ? 0 : n).toFixed(1).replace('.', ',') + '/100';
      var lvl = n >= 70 ? 'prioritaire' : (n >= 45 ? 'élevé' : (n >= 25 ? 'modéré' : 'faible'));
      return s + ' (enjeu ' + lvl + ')';
    }
    function fmtBadgeJs(fval) {
      if (!isFinite(fval) || Math.abs(fval) < 0.05) return '<span style="color:#64748b">0,0 %</span>';
      var color = (fval < 0) ? '#15803d' : '#dc2626';
      var txt = (fval > 0 ? '+' : '') + fval.toFixed(1).replace('.', ',') + ' %';
      return '<span style="color:' + color + ';font-weight:600">' + txt + '</span>';
    }
    function fmtTransitTimeBadgeJs(fval, l15On) {
      if (!isFinite(fval) || Math.abs(fval) < 0.05) return '<span style="color:#64748b">0,0 %</span>';
      var txt = (fval > 0 ? '+' : '') + fval.toFixed(1).replace('.', ',') + ' %';
      if (fval > 0) {
        /* Ralentir/dissuader le transit traversant est un objectif recherché (badge bleu-ambre, non rouge d'erreur) */
        return '<span style="color:#0369a1;font-weight:600">' + txt + ' (dissuadé)</span>';
      }
      var tag = l15On ? ' (délestage L15)' : '';
      return '<span style="color:#0f766e;font-weight:600">' + txt + tag + '</span>';
    }
    function fmtKJs(val) {
      return val >= 1000 ? (val / 1000).toFixed(1).replace('.', ',') + ' k' : String(Math.round(val));
    }
    function lerp(c1, c2, t) {
      var tc = Math.max(0.0, Math.min(1.0, t));
      var a = [1, 3, 5].map(function (i) { return parseInt(c1.substr(i, 2), 16); });
      var b = [1, 3, 5].map(function (i) { return parseInt(c2.substr(i, 2), 16); });
      return '#' + a.map(function (x, i) { return ('0' + Math.round(x + (b[i] - x) * tc).toString(16)).slice(-2); }).join('');
    }
    function escapeHtmlJs(str) {
      return String(str || '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
    }

    function updateBordersForL15(l15On, evCur) {
      var banner = $('bord_tot_l15');
      if (banner) banner.style.display = l15On ? 'block' : 'none';
      qsa('.brow_tr').forEach(function (tr) {
        var ent = parseFloat(tr.getAttribute('data-ent') || '0');
        var sor = parseFloat(tr.getAttribute('data-sor') || '0');
        var preE = tr.getAttribute('data-pre-e') || '', preS = tr.getAttribute('data-pre-s') || '';
        var rel = parseFloat(tr.getAttribute('data-rel') || '0');
        var gIdx = parseInt(tr.getAttribute('data-gidx') || '-1', 10);
        var tdE = tr.querySelector('.b_ent');
        var tdS = tr.querySelector('.b_sor');
        var tdSim = tr.querySelector('.b_sim');
        if (tdSim && evCur && evCur.gateInH && gIdx >= 0 && gIdx < evCur.gateInH.length) {
          tdSim.innerHTML = '&#8595;' + Math.round(evCur.gateInH[gIdx]) + ' &#8593;' + Math.round(evCur.gateOutH[gIdx]);
        }
        if (!tdE || !tdS) return;
        if (l15On && rel >= 1.0) {
          var ent2 = ent * (1.0 - rel / 100.0);
          var sor2 = sor * (1.0 - rel / 100.0);
          tdE.innerHTML = preE + fmtKJs(ent2) + ' <span style="color:#15803d;font-size:9.5px">(-' + rel.toFixed(0) + '%)</span>';
          tdS.innerHTML = preS + fmtKJs(sor2) + ' <span style="color:#15803d;font-size:9.5px">(-' + rel.toFixed(0) + '%)</span>';
        } else {
          tdE.textContent = preE + fmtKJs(ent);
          tdS.textContent = preS + fmtKJs(sor);
        }
      });
    }

    function redrawLiveRules(vModeArg) {
      liveLayer.clearLayers();
      var vwElCur = document.querySelector('input[name=vw]:checked');
      var effVw = vModeArg || (vwElCur ? vwElCur.value : 'none');
      /* v54 : en mode Variation vs S0 ou Trafic simulé, remplace le gros trait bleu opaque par un fin liseré pointillé
         + badge ponctuel central afin de ne JAMAIS masquer la couleur vert/violet de la variation sur la rue modifiée ! */
      var slimOverlay = (effVw === 'delta' || effVw === 'flux');
      var dirArrowMap = { ns: '&darr;', sn: '&uarr;', we: '&rarr;', ew: '&larr;' };
      Object.keys(liveRules).forEach(function (sid) {
        var r = liveRules[sid];
        var targets = [];
        if (r.scope === 'street' && r.nom && r.nom !== '(sans nom)') {
          CATALOG.forEach(function (cIt) {
            if (cIt.nom === r.nom) targets.push(cIt);
          });
        } else if (catById[sid]) {
          targets.push(catById[sid]);
        }
        targets.forEach(function (item, idxT) {
          if (!item || !item.coords || item.coords.length < 2) return;
          var pts = item.coords.slice();
          var mid = pts[Math.floor(pts.length / 2)];
          var showBadge = (r.scope !== 'street') || (idxT === Math.floor(targets.length / 2));
          var onClickOpen = function (ev) {
            if (L.DomEvent) L.DomEvent.stopPropagation(ev);
            openStreetFiche(catById[sid] || item);
          };
          var lineW = slimOverlay ? 2.0 : 6.0;
          var lineOp = slimOverlay ? 0.82 : 0.90;
          var lineDash = slimOverlay ? '3,7' : '8,5';
          if (r.action === 'oneway') {
            L.polyline(pts, { color: '#1d4ed8', weight: lineW, opacity: lineOp, dashArray: lineDash })
              .bindTooltip('SENS UNIQUE PERSONNALISÉ (' + (r.direction || 'ns').toUpperCase() + ') : ' + item.nom, { sticky: true })
              .on('click', onClickOpen)
              .addTo(liveLayer);
            if (showBadge) {
              var arrHtml = dirArrowMap[r.direction || 'ns'] || '&rarr;';
              L.marker(mid, {
                icon: L.divIcon({
                  html: '<div style="width:20px;height:20px;border-radius:10px;background:#2563eb;color:#fff;font:bold 13px/18px Arial;text-align:center;border:1.5px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.4)">' + arrHtml + '</div>',
                  iconSize: [20, 20], iconAnchor: [10, 10]
                })
              }).bindTooltip('SENS UNIQUE PERSONNALISÉ (' + (r.direction || 'ns').toUpperCase() + ') : ' + item.nom, { sticky: true })
                .on('click', onClickOpen).addTo(liveLayer);
            }
          } else if (r.action === 'twoway') {
            L.polyline(pts, { color: '#0284c7', weight: lineW, opacity: lineOp, dashArray: lineDash })
              .bindTooltip('MISE À DOUBLE SENS PERSONNALISÉE : ' + item.nom, { sticky: true })
              .on('click', onClickOpen)
              .addTo(liveLayer);
            if (showBadge) {
              L.marker(mid, {
                icon: L.divIcon({
                  html: '<div style="width:20px;height:20px;border-radius:10px;background:#0284c7;color:#fff;font:bold 12px/18px Arial;text-align:center;border:1.5px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.4)">&#8644;</div>',
                  iconSize: [20, 20], iconAnchor: [10, 10]
                })
              }).bindTooltip('MISE À DOUBLE SENS : ' + item.nom, { sticky: true })
                .on('click', onClickOpen).addTo(liveLayer);
            }
          } else if (r.action === 'filter') {
            L.polyline(pts, { color: '#2563eb', weight: slimOverlay ? 2.2 : 7.0, opacity: lineOp, dashArray: slimOverlay ? '3,7' : null })
              .on('click', onClickOpen)
              .addTo(liveLayer);
            if (showBadge) {
              L.marker(mid, {
                icon: L.divIcon({
                  html: '<div style="width:20px;height:20px;border-radius:4px;background:#2563eb;color:#fff;font:bold 13px/18px Arial;text-align:center;border:1.5px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.4)">&#10005;</div>',
                  iconSize: [20, 20], iconAnchor: [10, 10]
                })
              }).bindTooltip('FILTRE MODAL PERSONNALISÉ : ' + item.nom, { sticky: true })
                .on('click', onClickOpen)
                .addTo(liveLayer);
            }
          } else if (r.action === 'calm20') {
            L.polyline(pts, { color: '#15803d', weight: slimOverlay ? 2.0 : 5.0, opacity: lineOp, dashArray: slimOverlay ? '3,7' : '6,4' })
              .bindTooltip('ZONE 20 KM/H PERSONNALISÉE : ' + item.nom, { sticky: true })
              .on('click', onClickOpen)
              .addTo(liveLayer);
            if (showBadge) {
              L.marker(mid, {
                icon: L.divIcon({
                  html: '<div style="width:20px;height:20px;border-radius:10px;background:#fff;color:#15803d;font:bold 9.5px/17px Arial;text-align:center;border:2px solid #dc2626;box-shadow:0 1px 3px rgba(0,0,0,.35)">20</div>',
                  iconSize: [20, 20], iconAnchor: [10, 10]
                })
              }).bindTooltip('ZONE 20 KM/H PERSONNALISÉE : ' + item.nom, { sticky: true })
                .on('click', onClickOpen).addTo(liveLayer);
            }
          } else if (r.action === 'reopen') {
            L.polyline(pts, { color: '#0ea5e9', weight: slimOverlay ? 2.0 : 5.0, opacity: lineOp, dashArray: slimOverlay ? '3,7' : null })
              .bindTooltip('VOIE ROUVERTE (test) : ' + item.nom, { sticky: true })
              .on('click', onClickOpen)
              .addTo(liveLayer);
          }
        });
      });
    }

    function bindItemClick(layerObj, itemObj) {
      layerObj.on('click', function (ev) {
        if (L.DomEvent) L.DomEvent.stopPropagation(ev);
        openStreetFiche(itemObj);
      });
      return layerObj;
    }

    function renderTrafficLayers(simBundle, vMode, sIdx, hasDiffFromRef) {
      dynFlowLayer.clearLayers();
      dynDeltaLayer.clearLayers();
      if ($('delta_scale_lbl') && (vMode !== 'delta' || !hasDiffFromRef)) {
        $('delta_scale_lbl').textContent = '(auto véh/h)';
      }
      if (vMode !== 'flux' && vMode !== 'delta') return;

      var flows = simBundle.ev.segFlow;
      var refFlows = simBundle.refS0.segFlow;
      var scaleMult = simBundle.ev.scaleMult || ((simBundle.periodMode !== 'offpeak' ? SIM_NET.params.peak_demand_factor : SIM_NET.params.offpeak_demand_factor) * SIM_NET.params.demand_scale_h);

      if (vMode === 'flux') {
        var maxVhF = 20.0;
        var flowItems = [];
        for (var i = 0; i < CATALOG.length; i++) {
          var flVh = flows[i] * scaleMult;
          if (flVh > maxVhF) maxVhF = flVh;
          if (flVh >= 0.4 && CATALOG[i].coords && CATALOG[i].coords.length >= 2) {
            flowItems.push({ flVh: flVh, flEq: flows[i], it: CATALOG[i] });
          }
        }
        flowItems.sort(function (a, b) { return a.flVh - b.flVh; });
        for (var j = 0; j < flowItems.length; j++) {
          var fRow = flowItems[j];
          var t = Math.pow(fRow.flVh / maxVhF, 0.50);
          var plF = L.polyline(fRow.it.coords, {
            color: lerp('#fcd34d', '#9a3412', t),
            weight: Math.round((1.8 + 8.4 * t) * 10) / 10,
            opacity: Math.round((0.35 + 0.60 * t) * 100) / 100,
            lineCap: 'round',
            lineJoin: 'round'
          }).bindTooltip('<b>' + escapeHtmlJs(fRow.it.nom) + '</b><br>Trafic simulé : <b>' + fmtVhJs(fRow.flVh, false) + ' véh/h</b> <span style="color:#64748b">(' + fRow.flEq.toFixed(2) + ' u.)</span>', { sticky: true });
          bindItemClick(plF, fRow.it).addTo(dynFlowLayer);
        }
        dynFlowLayer.addTo(map);
      } else if (vMode === 'delta' && hasDiffFromRef) {
        /* v54 : échelle auto-adaptative en véh/h réels — zoome automatiquement sur l'impact local d'une petite rue
           (ex. ±12 véh/h) comme sur un scénario communal entier (ex. ±280 véh/h) sans jamais écraser les voiries locales. */
        var maxVh = 0.0;
        for (var k0 = 0; k0 < CATALOG.length; k0++) {
          var ad0 = Math.abs(flows[k0] - refFlows[k0]) * scaleMult;
          if (ad0 > maxVh) maxVh = ad0;
        }
        var minShowVh = (maxVh < 35.0) ? 0.25 : 1.0;
        var absDeltasVh = [];
        for (var k = 0; k < CATALOG.length; k++) {
          var adVh = Math.abs(flows[k] - refFlows[k]) * scaleMult;
          if (adVh >= minShowVh) absDeltasVh.push(adVh);
        }
        absDeltasVh.sort(function (a, b) { return a - b; });
        var p95 = absDeltasVh.length > 0 ? absDeltasVh[Math.min(absDeltasVh.length - 1, Math.floor(absDeltasVh.length * 0.95))] : maxVh;
        var scaleVh = Math.max(3.0, Math.min(Math.max(3.0, maxVh), Math.max(p95, 0.60 * maxVh)));
        if ($('delta_scale_lbl')) {
          $('delta_scale_lbl').textContent = '(échelle active : ±' + fmtVhJs(scaleVh, false) + ' véh/h)';
        }

        var drawItems = [];
        for (var mIdx = 0; mIdx < CATALOG.length; mIdx++) {
          var dltVh = (flows[mIdx] - refFlows[mIdx]) * scaleMult;
          var absVh = Math.abs(dltVh);
          if (absVh < minShowVh) continue;
          var itD = CATALOG[mIdx];
          if (!itD.coords || itD.coords.length < 2) continue;
          drawItems.push({ idx: mIdx, dltVh: dltVh, absVh: absVh, it: itD });
        }
        drawItems.sort(function (a, b) { return a.absVh - b.absVh; });

        for (var di = 0; di < drawItems.length; di++) {
          var rowD = drawItems[di];
          var norm = Math.min(1.0, rowD.absVh / scaleVh);
          var tSize = Math.pow(norm, 0.55);
          var tOp = Math.pow(norm, 0.50);
          var wLine = 2.4 + 8.6 * tSize;
          var opLine = 0.40 + 0.56 * tOp;
          var colD = rowD.dltVh > 0 ? '#7c3aed' : '#16a34a';
          var r0Vh = refFlows[rowD.idx] * scaleMult;
          var r1Vh = flows[rowD.idx] * scaleMult;
          var pctTxt = r0Vh >= 1.0 ? (' (' + (rowD.dltVh > 0 ? '+' : '') + Math.round(100.0 * rowD.dltVh / r0Vh) + ' % vs S0)') : (r1Vh >= 0.5 ? ' (nouveau report)' : '');
          var plD = L.polyline(rowD.it.coords, {
            color: colD,
            weight: Math.round(wLine * 10) / 10,
            opacity: Math.round(opLine * 100) / 100,
            lineCap: 'round',
            lineJoin: 'round'
          }).bindTooltip(
            '<b>' + escapeHtmlJs(rowD.it.nom) + '</b><br>' +
            'Variation vs S0 : <b>' + fmtVhJs(rowD.dltVh, true) + ' véh/h</b>' + pctTxt +
            '<br><span style="color:#475569;font-size:10.5px">S0 : ' + fmtVhJs(r0Vh, false) + ' véh/h &rarr; Actif : ' + fmtVhJs(r1Vh, false) + ' véh/h</span>',
            { sticky: true }
          );
          bindItemClick(plD, rowD.it).addTo(dynDeltaLayer);
        }
        dynDeltaLayer.addTo(map);
      }
    }

    function buildStatsHtml(s, pk, simBundle, nCustom) {
      var sc = SC[s];
      var ev = simBundle.ev;
      var ref = simBundle.refS0;
      var offEv = simBundle.offEv;
      var sh = simBundle.shares;
      var l15On = simBundle.l15Active;
      var repOn = simBundle.repOnewayActive;

      var dTr = ref.times[0] > 0 ? 100.0 * (ev.times[0] / ref.times[0] - 1.0) : 0.0;
      var dTrCom = ref.transitCommuneS > 1.0 ? 100.0 * (ev.transitCommuneS / ref.transitCommuneS - 1.0) : 0.0;
      var dSort = ref.times[1] > 0 ? 100.0 * (ev.times[1] / ref.times[1] - 1.0) : 0.0;
      var dEnt = ref.times[2] > 0 ? 100.0 * (ev.times[2] / ref.times[2] - 1.0) : 0.0;
      var dInt = ref.times[3] > 0 ? 100.0 * (ev.times[3] / ref.times[3] - 1.0) : 0.0;
      var dAll = ref.allWeighted > 0 ? 100.0 * (ev.allWeighted / ref.allWeighted - 1.0) : 0.0;

      var locW = Math.max(1e-9, sh[1] + sh[2] + sh[3]);
      var locCur = (sh[1] * ev.times[1] + sh[2] * ev.times[2] + sh[3] * ev.times[3]) / locW;
      var locRef = (sh[1] * ref.times[1] + sh[2] * ref.times[2] + sh[3] * ref.times[3]) / locW;
      var dLoc = locRef > 0 ? 100.0 * (locCur / locRef - 1.0) : 0.0;
      var locShareTot = locW * 100.0;

      var dVehResPct = ref.vehReseauH > 0 ? 100.0 * (ev.vehReseauH / ref.vehReseauH - 1.0) : 0.0;
      var lostResH = Math.round(ref.vehReseauH - ev.vehReseauH);
      var dVehComPct = ref.vehCommuneH > 0 ? 100.0 * (ev.vehCommuneH / ref.vehCommuneH - 1.0) : 0.0;
      var lostComH = Math.round(ref.vehCommuneH - ev.vehCommuneH);
      var detournesH = Math.max(0, Math.round(ev.vehTrReseauH * Math.max(0.0, ref.trCrossShare - ev.trCrossShare)));
      var bypassPct = Math.round(Math.max(0.0, 1.0 - ev.trCrossShare) * 1000) / 10;
      var dVkmQ = ref.vkmTrQuartiers >= 0.5 ? 100.0 * (ev.vkmTrQuartiers / ref.vkmTrQuartiers - 1.0) : 0.0;

      var shLbl = 'Pondération flux : ' + (sh[0] * 100).toFixed(0) + '% transit extérieur, ' +
        (sh[1] * 100).toFixed(1) + '% sortant habitants, ' +
        (sh[2] * 100).toFixed(1) + '% entrant, ' +
        (sh[3] * 100).toFixed(1) + '% interne.';
      var legendNote = '<div style="margin-top:2px;font-size:10px;color:#475569">Habitants/trafic : <span style="color:#15803d;font-weight:bold">vert</span> = gain de temps / baisse de voitures, <span style="color:#dc2626;font-weight:bold">rouge</span> = hausse | Transit : <span style="color:#0369a1;font-weight:bold">bleu</span> = traversée dissuadée.</div>';

      var scShort = sc.nom.split(' - ')[0] + (repOn ? ' + RD20' : '') + (l15On ? ' + L15' : '') + (nCustom > 0 ? (' + ' + nCustom + ' modif.') : '');
      var pMode = simBundle.periodMode || (pk ? 'peak' : 'offpeak');
      var prdLabel = (pMode === 'hpm') ? 'pointe matin HPM' : ((pMode === 'hps') ? 'pointe soir HPS' : (pk ? 'heure de pointe' : 'hors pointe'));
      var isRefState = (s === 0 && nCustom === 0 && !l15On && !repOn);

      var Ppar = SIM_NET.params;
      var bypassRefPct = Math.max(0.0, 1.0 - ref.trCrossShare) * 100.0;
      var bypassGainPts = bypassPct - bypassRefPct;
      var okTr = (dTrCom >= Ppar.bilan_min_tr_pen_pct) ||
                 (dVehComPct <= -Ppar.bilan_min_veh_com_drop_pct) ||
                 (bypassGainPts >= Ppar.bilan_min_bypass_gain_pts);
      var okQuart = (ev.vkmTrQuartiers < 1.0 && ref.vkmTrQuartiers < 1.0) ||
                    (ev.vkmTrQuartiers < 1.0) ||
                    (dVkmQ <= -Ppar.bilan_min_quartiers_drop_pct);
      /* Critère habitants strict et non dilué : vérifie interne, sortant ET synthèse locale séparément */
      var okHab = (dInt <= Ppar.bilan_max_interne_pen_pct) &&
                  (dLoc <= Ppar.bilan_max_desserte_pen_pct) &&
                  (dSort <= Ppar.bilan_max_sortant_pen_pct);
      var pill = function (ok, lbl) {
        var bg = ok ? '#dcfce7' : '#fee2e2';
        var fg = ok ? '#166534' : '#991b1b';
        var ic = ok ? '&#10003; ' : '&#10007; ';
        return '<span style="display:inline-block;padding:1px 5px;border-radius:3px;background:' + bg + ';color:' + fg + ';font-weight:bold;margin-right:3px;margin-top:2px">' + ic + lbl + '</span>';
      };
      /* v44 rév. 1 : pastille à 3 états alignée sur les verdicts Python OK / NON / INSIG. */
      var pill3 = function (v, lbl) {
        var st = (v === 'OK') ? { bg: '#dcfce7', fg: '#166534', ic: '&#10003; ' }
               : (v === 'NON') ? { bg: '#fee2e2', fg: '#991b1b', ic: '&#10007; ' }
               : { bg: '#fef3c7', fg: '#92400e', ic: '&#8776; ' };
        var tip = (v === 'INSIG.') ? ' title="Non concluant : intervalle de confiance multi-graines chevauchant le seuil du critère — augmentez --graines pour lever le doute."' : '';
        return '<span' + tip + ' style="display:inline-block;padding:1px 5px;border-radius:3px;background:' + st.bg + ';color:' + st.fg + ';font-weight:bold;margin-right:3px;margin-top:2px">' + st.ic + lbl + '</span>';
      };

      var hasMultiseed = !!(SIM_NET.multiseed && SIM_NET.multiseed.n_seeds > 1);
      var bCfgMs = SIM_NET.bench_cfg;
      var msMatchesBenchCfg = !!(
        hasMultiseed && bCfgMs && (nCustom === 0) &&
        ((!!l15On) === (!!bCfgMs.l15)) &&
        ((!!repOn) === (!!bCfgMs.rep_ow)) &&
        ((!!simBundle.repParvisActive) === (!!bCfgMs.rep_parvis)) &&
        (simBundle.wardropMode === bCfgMs.wardrop_mode) &&
        ((!pk && pMode === 'offpeak') || (pk && pMode === (bCfgMs.peak_period_mode || 'peak')))
      );

      var msRow = null;
      if (msMatchesBenchCfg) {
        var nivMs = SIM_NET.niveaux_velo && SIM_NET.niveaux_velo.multiseed[simBundle.niveauVelo || SIM_NET.params.niveau_velo];
        var msPrd = (nivMs || SIM_NET.multiseed)[pk ? 'pk' : 'off'];
        msRow = msPrd && msPrd[s] ? msPrd[s] : null;
      }

      var msBox = '';
      if (msRow && !isRefState && msRow.v_tr && msRow.v_tr !== '-') {
        var intVerdict = escapeHtmlJs(String(msRow.int_verdict || msRow.int_sig || ''));
        msBox = '<div style="margin-top:4px;padding:4px 6px;background:#eef2ff;border:1px solid #c7d2fe;border-radius:4px;font-size:10.2px;color:#1e3a8a">' +
          '<b>Robustesse ' + SIM_NET.multiseed.n_seeds + ' graines OD (moy. &plusmn; &sigma;) :</b><br>' +
          '&bull; Interne habitants : <b>' + (msRow.int_m >= 0 ? '+' : '') + msRow.int_m.toFixed(1) + ' &plusmn; ' + msRow.int_sd.toFixed(1) + ' %</b> <i>(vs seuil &le;+1,5 % : ' + intVerdict + ')</i><br>' +
          '&bull; Véh. Aubervilliers : <b>' + (msRow.vcom_m >= 0 ? '+' : '') + msRow.vcom_m.toFixed(1) + ' &plusmn; ' + msRow.vcom_sd.toFixed(1) + ' %</b> &middot; ' +
          'Quartiers : <b>' + (msRow.q_m >= 0 ? '+' : '') + msRow.q_m.toFixed(1) + ' &plusmn; ' + msRow.q_sd.toFixed(1) + ' %</b>' +
          '</div>';
      } else if (hasMultiseed && !isRefState && !msMatchesBenchCfg) {
        msBox = '<div style="margin-top:4px;padding:3px 6px;background:#f8fafc;border:1px dashed #cbd5e1;border-radius:4px;font-size:9.8px;color:#475569">' +
          '<i>Options modifiées en direct par rapport au tirage Python (' + SIM_NET.multiseed.n_seeds + ' graines) : pastilles calculées sur la graine active du navigateur.</i>' +
          '</div>';
      }

      if (msRow && !isRefState && SIM_NET.niveaux_velo) {
        var NV = SIM_NET.niveaux_velo;
        var fmtN = function (x) { return (x > 0 ? '+' : '') + x.toFixed(1).replace('.', ',') + ' %'; };
        msBox += '<div style="margin-top:4px;padding:4px 6px;background:#f0fdf4;border:1px solid #86efac;border-radius:4px;font-size:10.2px;color:#14532d">' +
          '<b>Fourchette selon le report vers le vélo</b> (moy. ' + NV.n_seeds + ' tirages)' +
          '<table style="width:100%;font-size:10px;border-collapse:collapse;margin-top:2px"><tr style="text-align:right"><th style="text-align:left">Niveau</th><th>Report visé</th><th>Temps interne</th><th>Véhicules</th><th>Quartiers</th></tr>' +
          NV.ordre.map(function (n) {
            var rN = NV.multiseed[n][pk ? 'pk' : 'off'][s];
            return '<tr style="text-align:right' + (n === simBundle.niveauVelo ? ';font-weight:bold;background:#dcfce7' : '') + '"><td style="text-align:left">' + NV.libelles[n] + '</td><td>' +
              NV.cibles_interne_pct[n][s].toFixed(1).replace('.', ',').replace(',0', '') + ' %</td><td>' + fmtN(rN.int_m) + '</td><td>' + fmtN(rN.vcom_m) + '</td><td>' + fmtN(rN.q_m) + '</td></tr>';
          }).join('') + '</table></div>';
      }

      var habDetail = 'interne ' + (dInt > 0 ? '+' : '') + dInt.toFixed(1).replace('.', ',') + '%';
      var useMsVerdicts = !!(msRow && !isRefState && msRow.v_tr && msRow.v_tr !== '-');
      var bilanSrcTag = useMsVerdicts
        ? ' <span style="font-weight:normal;color:#475569">[verdicts multi-graines, moy. ' + SIM_NET.multiseed.n_seeds + ' graines OD]</span>'
        : ' <span style="font-weight:normal;color:#475569">[run en direct, 1 graine]</span>';
      var impactBanner = isRefState
        ? '<div style="margin-top:5px;padding:4px 6px;background:#f1f5f9;border-radius:4px;font-size:10.5px;color:#334155">Référence S0 (' + prdLabel + ', ~' + Math.round(ref.vehCommuneH) + ' véh/h touchant Aubervilliers). Activez S1..S3, RD 20, Ligne 15 ou cliquez sur une rue.</div>'
        : '<div style="margin-top:5px;padding:5px 6px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:4px;font-size:10.5px;color:#0f172a">' +
          '<b>Bilan strict ' + escapeHtmlJs(scShort) + ' (' + prdLabel + ')</b>' + bilanSrcTag + ' :<br>' +
          (useMsVerdicts ? pill3(msRow.v_tr, 'Transit dissuadé/réduit') : pill(okTr, 'Transit dissuadé/réduit')) +
          (useMsVerdicts ? pill3(msRow.v_q, 'Quartiers &le;-15%') : pill(okQuart, 'Quartiers &le;-15%')) +
          (useMsVerdicts ? pill3(msRow.v_h, 'Habitants (' + habDetail + ')') : pill(okHab, 'Habitants (' + habDetail + ')')) +
          '</div>' + msBox + (function () {
            var sens = SIM_NET.sensitivity;
            if (!sens || !pk || isRefState || !msMatchesBenchCfg || !sens.by_sc || !sens.by_sc[s]) return '';
            if (simBundle.niveauVelo && simBundle.niveauVelo !== SIM_NET.params.niveau_velo) return '';
            var sr = sens.by_sc[s];
            var colS = sr.glob_pct >= 80 ? '#166534' : (sr.glob_pct >= 50 ? '#92400e' : '#991b1b');
            var bgS = sr.glob_pct >= 80 ? '#f0fdf4' : (sr.glob_pct >= 50 ? '#fffbeb' : '#fef2f2');
            return '<div style="margin-top:4px;padding:4px 6px;background:' + bgS + ';border:1px solid #cbd5e1;border-radius:4px;font-size:10px;color:#1e293b">' +
              '<b>Sensibilité aux hypothèses (' + sens.n_configs + ' configs transit &times; local &times; pointe) :</b><br>' +
              'Verdict global tenu dans <b style="color:' + colS + '">' + sr.glob_pct.toFixed(0) + ' % des cas [' + escapeHtmlJs(sr.tag) + ']</b> ' +
              '<i>(transit ' + sr.tr_pct.toFixed(0) + '% &middot; quartiers ' + sr.q_pct.toFixed(0) + '% &middot; habitants ' + sr.hab_pct.toFixed(0) + '%)</i>' +
              (sr.flip_note ? ('<br><span style="color:#475569">' + escapeHtmlJs(sr.flip_note) + '</span>') : '') +
              '</div>';
          })();

      var detNote = detournesH > 0 ? (', dont <b>' + detournesH.toLocaleString('fr-FR') + ' véh/h</b> redirigés sur A1/Périph.') : '';
      var urbKmCur = Math.round(ev.vehKmUrbainH || 0);
      var stockCur = Math.round(ev.stockVehUrbain || 0);
      var repNetTxt = (lostResH > 0)
        ? (' <span>(' + Math.abs(lostResH).toLocaleString('fr-FR') + ' véh/h retirés du réseau)</span>')
        : ((lostResH < 0) ? (' <span>(+' + Math.abs(lostResH).toLocaleString('fr-FR') + ' véh/h sur le réseau)</span>') : ' <span>(réf. S0)</span>');
      var comNetTxt = (lostComH > 0)
        ? (' <span>(' + Math.abs(lostComH).toLocaleString('fr-FR') + ' véh/h en moins en ville' + detNote + ')</span>')
        : ((lostComH < 0) ? (' <span>(+' + Math.abs(lostComH).toLocaleString('fr-FR') + ' véh/h en ville' + detNote + ')</span>')
                          : (' <span>(' + Math.round(ev.vehCommuneH).toLocaleString('fr-FR') + ' véh/h en ville)</span>'));
      var vehLostBox = '<div style="margin-top:4px;padding:6px 7px;background:#ecfdf5;border:1px solid #86efac;border-radius:4px;font-size:10.5px;color:#064e3b;line-height:1.38">' +
        '<b>Bilan du trafic auto vs état actuel (S0) :</b><br>' +
        '&bull; <b>Report modal</b> (vélo, bus RD20, M15) : ' + fmtBadgeJs(dVehResPct) + repNetTxt + '<br>' +
        '&bull; <b>Trafic dans Aubervilliers</b> <i>(hors A86)</i> : ' + fmtBadgeJs(dVehComPct) + comNetTxt +
        (urbKmCur > 0 ? ('<br>&bull; <span title="Distance totale parcourue en 1 h par l’ensemble des voitures circulant sur la voirie urbaine d’Aubervilliers (hors A86). Divisée par la vitesse moyenne, elle donne le nombre moyen de voitures présentes au même instant (Loi de Little, 1961)." style="border-bottom:1px dotted #047857;cursor:help"><b>Activité sur voirie urbaine :</b></span> <b>' + urbKmCur.toLocaleString('fr-FR') + ' km cumulés/h</b> <span>(~<b>' + stockCur.toLocaleString('fr-FR') + '</b> véh. présents en même temps, moy. ' + (ev.vitMoyUrbaineKmh || 0).toFixed(1).replace('.', ',') + ' km/h)</span>') : '') +
        '<br>&bull; <b>Desserte locale</b> <i>(base INSEE RP2023 fixe)</i> : <b>' + Math.round(ev.vehLocauxH || 0).toLocaleString('fr-FR') + ' véh/h</b> <span>(habitants &amp; actifs locaux)</span>' +
        (ref.vkmTrQuartiers >= 0.5 ? ('<br>&bull; <b>Transit dans les rues de quartier :</b> ' + fmtBadgeJs(dVkmQ) + ' <span>(' + Math.round(ev.vkmTrQuartiers).toLocaleString('fr-FR') + ' km cumulés/h sur voirie locale)</span>') : '') +
        '<div style="margin-top:3px;padding-top:3px;border-top:1px dashed #a7f3d0;font-size:9.6px;color:#047857">' +
          '<i>Lecture :</i> « km cumulés/h » = somme des km parcourus par toutes les voitures en 1 h (&divide; vitesse moy. = voitures simultanées, <i>Loi de Little, 1961</i>).' +
        '</div>' +
        '</div>';

      var repBox = '';
      if (ref.republiqueFlow > 0.05 || repOn) {
        var rRef = ref.republiqueFlow;
        var rCur = ev.republiqueFlow;
        var rDlt = rRef > 0.05 ? (100.0 * (rCur / rRef - 1.0)) : 0.0;
        var busLineHtml = '';
        if (ref.busRep4cMairieS > 5.0 && ev.busRep4cMairieS > 5.0) {
          var bDlt = 100.0 * (ev.busRep4cMairieS / ref.busRep4cMairieS - 1.0);
          busLineHtml = '<br>&bull; <b>BUS à contre-sens (4-Chemins &rarr; Mairie) :</b> <b>' + Math.round(ev.busRep4cMairieS) + ' s</b> (' + fmtBadgeJs(bDlt) + ' vs S0' +
            (repOn ? ', couloir dédié site propre + priorité feux' : ', chaussée mixte actuelle') + ')';
        }
        var parvisTag = simBundle.repParvisActive ? ' + parvis Mairie piéton / rue Ferragus' : '';
        repBox = '<div style="margin-top:4px;padding:4px 6px;background:#fff7ed;border:1px solid #fed7aa;border-radius:4px;font-size:10.5px;color:#7c2d12">' +
          '<b>Projet RD 20 &mdash; Av. de la République :</b><br>' +
          '&bull; Trafic auto sur l&rsquo;axe : <b>' + rCur.toFixed(1) + '</b> trajets équiv. (' + fmtBadgeJs(rDlt) + ' vs S0)' +
          (repOn ? (' <span style="color:#9a3412;font-weight:600">[auto Mairie&rarr;4C + BUS 2 sens' + parvisTag + ']</span>') : '') +
          busLineHtml +
          '</div>';
      }

      var landyBox = '';
      if (ref.landyFlow > 0.05 || l15On) {
        var lRef = ref.landyFlow;
        var lCur = ev.landyFlow;
        var lDlt = lRef > 0.05 ? (100.0 * (lCur / lRef - 1.0)) : 0.0;
        var l15Note = l15On
          ? ' <span style="color:#581c87">(entrées/sorties E-O reportées sur M15 : <b>-' + simBundle.l15ExchShiftPct.toFixed(1) + ' %</b>)</span>'
          : '';
        if (lRef > 0.05) {
          landyBox = '<div style="margin-top:4px;padding:4px 6px;background:#faf5ff;border:1px solid #e9d5ff;border-radius:4px;font-size:10.5px;color:#3b0764">' +
            '<b>Axe Rue du Landy :</b> <b>' + lCur.toFixed(1) + '</b> trajets équiv. (' + fmtBadgeJs(lDlt) + ' vs S0)' + l15Note +
            '</div>';
        } else if (l15On) {
          landyBox = '<div style="margin-top:4px;padding:4px 6px;background:#faf5ff;border:1px solid #e9d5ff;border-radius:4px;font-size:10.5px;color:#3b0764">' +
            '<b>Effet Métro Ligne 15 :</b> entrées/sorties Est-Ouest reportées <b>-' + simBundle.l15ExchShiftPct.toFixed(1) + ' %</b> | transit Est-Ouest <b>-' + simBundle.l15TransitShiftPct.toFixed(1) + ' %</b>.' +
            '</div>';
        }
      }

      var trExtra = '';
      if (pk && offEv && offEv.times[0] > 0) {
        var vsOff = 100.0 * (ev.times[0] / offEv.times[0] - 1.0);
        trExtra = ' <span style="font-size:10px;color:#64748b">(' + (vsOff >= 0 ? '+' : '') + vsOff.toFixed(0) + '% vs HP creuse)</span>';
      }
      var bypassExtra = bypassPct >= 0.5 ? (' &middot; <b>' + bypassPct.toFixed(0) + '%</b> contournent la ville') : '';

      var topHtml = ev.top5.map(function (tItem) {
        return '<li>' + escapeHtmlJs(tItem.nom) + ' <span style="color:#666">(' + tItem.val.toFixed(1) + ')</span></li>';
      }).join('');

      var rhoNote = pk ? (' (&rho; = ' + ev.meanRhoTransit.toFixed(2) + ')') : '';
      var customResetHtml = nCustom > 0
        ? '<div style="margin-top:5px;padding:4px 6px;background:#eff6ff;border:1px solid #93c5fd;border-radius:4px;display:flex;justify-content:space-between;align-items:center;font-size:10.5px">' +
          '<span><b>' + nCustom + '</b> aménagement(s) manuel(s) actif(s) sur la carte</span>' +
          '<span>' +
            '<button type="button" id="btn_inline_export" style="cursor:pointer;padding:1px 5px;font-size:10px;margin-right:3px">CSV</button>' +
            '<button type="button" id="btn_inline_reset" style="cursor:pointer;padding:1px 5px;font-size:10px">Réinitialiser</button>' +
          '</span></div>'
        : '';

      return '<table style="width:100%;font-size:11.3px;border-collapse:collapse">' +
        '<tr><td><b>Transit régional</b> (' + (sh[0] * 100).toFixed(0) + '%)</td><td style="text-align:right"><b>' + Math.round(ev.times[0]) + ' s</b></td><td style="text-align:right">' + fmtTransitTimeBadgeJs(dTr, l15On) + trExtra + '</td></tr>' +
        '<tr style="font-size:10.2px;color:#475569"><td style="padding-left:8px">&#8627; dont traversée intra-Aubervilliers</td><td style="text-align:right">' + Math.round(ev.transitCommuneS) + ' s</td><td style="text-align:right">' + fmtTransitTimeBadgeJs(dTrCom, l15On) + bypassExtra + '</td></tr>' +
        '<tr style="border-top:1px dashed #e2e8f0"><td>Sortant habitants (' + (sh[1] * 100).toFixed(1) + '%)</td><td style="text-align:right"><b>' + Math.round(ev.times[1]) + ' s</b></td><td style="text-align:right">' + fmtBadgeJs(dSort) + ' vs S0</td></tr>' +
        '<tr><td>Entrant extérieur (' + (sh[2] * 100).toFixed(1) + '%)</td><td style="text-align:right"><b>' + Math.round(ev.times[2]) + ' s</b></td><td style="text-align:right">' + fmtBadgeJs(dEnt) + ' vs S0</td></tr>' +
        '<tr><td>Interne proximité (' + (sh[3] * 100).toFixed(1) + '%)</td><td style="text-align:right"><b>' + Math.round(ev.times[3]) + ' s</b></td><td style="text-align:right">' + fmtBadgeJs(dInt) + ' vs S0</td></tr>' +
        '<tr style="border-top:1.5px solid #93c5fd;background:#eff6ff"><td><b>Synthèse Habitants &amp; Local</b> (' + locShareTot.toFixed(0) + '%)</td><td style="text-align:right"><b>' + Math.round(locCur) + ' s</b></td><td style="text-align:right">' + fmtBadgeJs(dLoc) + ' vs S0</td></tr>' +
        '<tr style="border-top:1px solid #cbd5e1;background:#f8fafc;color:#475569;font-size:10.5px"><td>Moyenne réseau tous flux (100%)</td><td style="text-align:right">' + Math.round(ev.allWeighted) + ' s</td><td style="text-align:right">' + fmtBadgeJs(dAll) + ' vs S0</td></tr>' +
        '</table>' +
        impactBanner +
        vehLostBox +
        repBox +
        landyBox +
        customResetHtml +
        '<div style="margin-top:4px;font-size:10.5px;color:#475569">' + shLbl + '</div>' + legendNote +
        '<div style="margin-top:4px;font-size:11px;color:#475569"><i>Socle INSEE RP2023 fixe (~<b>' + Math.round(ev.vehLocauxH || 0).toLocaleString('fr-FR') + ' véh/h</b>) | Report modal transit vs S0 : <b>-' + simBundle.modalShiftPct.toFixed(1) + ' %</b>' + rhoNote + '.</i></div>' +
        '<div style="margin-top:4px"><b>Axes les plus sollicités' + (pk ? ' (pointe)' : '') + '</b> (trajets équiv.)</div>' +
        '<ol style="margin:2px 0 0 18px;padding:0">' + topHtml + '</ol>';
    }

    function exportLiveCsv() {
      var rows = ['actif;rue_contient;action;direction;note'];
      Object.keys(liveRules).forEach(function (sid) {
        var r = liveRules[sid];
        if (r.action !== 'oneway' && r.action !== 'twoway' && r.action !== 'filter' && r.action !== 'calm20' && r.action !== 'reopen') return;
        var nom = (r.nom && r.nom !== '(sans nom)') ? r.nom.replace(/;/g, ' ') : sid;
        rows.push('1;' + nom + ';' + r.action + ';' + (r.direction || '') + ';Exporté depuis carte dynamique');
      });
      var blob = new Blob([rows.join('\n')], { type: 'text/csv;charset=utf-8;' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = MANUAL_FILE;
      a.click();
    }

    function openStreetFiche(item) {
      selectedStreetId = item.id;
      var s = currentScenarioIndex();
      var cIdx = catIdxById[item.id];
      var scaleMult = (activeSimResult && activeSimResult.ev && activeSimResult.ev.scaleMult)
        ? activeSimResult.ev.scaleMult
        : ((getPeriodMode() !== 'offpeak' ? SIM_NET.params.peak_demand_factor : SIM_NET.params.offpeak_demand_factor) * SIM_NET.params.demand_scale_h);
      var curVh = (activeSimResult && cIdx >= 0) ? (activeSimResult.ev.segFlow[cIdx] * scaleMult) : (item.tot0 * scaleMult);
      var refVh = (activeSimResult && cIdx >= 0) ? (activeSimResult.refS0.segFlow[cIdx] * scaleMult) : (item.tot0 * scaleMult);
      var refTrVh = (activeSimResult && cIdx >= 0) ? (activeSimResult.refS0.segTrFlow[cIdx] * scaleMult) : (item.tr0 * scaleMult);
      var deltaVh = curVh - refVh;
      var deltaPct = (refVh >= 0.5) ? (' / ' + (deltaVh >= 0 ? '+' : '') + Math.round(100.0 * deltaVh / refVh) + ' %') : '';
      var dltCol = (deltaVh < -0.15) ? '#15803d' : ((deltaVh > 0.15) ? '#6d28d9' : '#475569');

      /* Cherche une règle active sur ce tronçon ou sur toute la rue */
      var curRule = liveRules[item.id] || null;
      var ruleKey = item.id;
      if (!curRule && item.nom && item.nom !== '(sans nom)') {
        Object.keys(liveRules).forEach(function (rk) {
          var rr = liveRules[rk];
          if (rr && rr.scope === 'street' && rr.nom === item.nom) {
            curRule = rr;
            ruleKey = rk;
          }
        });
      }
      var hasStreetName = item.nom && item.nom !== '(sans nom)';

      /* Orientation naturelle de la rue + pré-sélection de l'inversion si elle est déjà à sens unique */
      var axInfo = engine.getSegmentAxisInfo(cIdx);
      var isEWAxis = Math.abs(axInfo.dx) > Math.abs(axInfo.dy);
      var curFwdCode = isEWAxis ? (axInfo.dx >= 0 ? 'we' : 'ew') : (axInfo.dy >= 0 ? 'sn' : 'ns');
      var oppDirMap = { we: 'ew', ew: 'we', sn: 'ns', ns: 'sn' };
      var autoDefDir = axInfo.bidir ? curFwdCode : oppDirMap[curFwdCode];
      var selDir = (curRule && curRule.direction) ? curRule.direction : autoDefDir;
      var regimeTxt = axInfo.bidir ? 'Double sens en S0' : ('Sens unique en S0 (' + curFwdCode.toUpperCase() + ')');

      var blockedMsg = (activeSimResult && activeSimResult.blockedRules && activeSimResult.blockedRules[ruleKey])
        ? '<div style="margin-top:5px;padding:5px 6px;background:#fef2f2;border:1px solid #fca5a5;border-radius:4px;color:#991b1b;font-size:10.3px"><b>&#9888; ' + escapeHtmlJs(activeSimResult.blockedRules[ruleKey]) + '</b></div>'
        : '';

      /* Palmarès local des délestages & reports (véh/h vs S0) pour lire immédiatement où va le trafic */
      var impactListHtml = '';
      if (activeSimResult && (Object.keys(liveRules).length > 0 || s > 0)) {
        var byNameDlt = {};
        var flArr = activeSimResult.ev.segFlow, rfArr = activeSimResult.refS0.segFlow;
        for (var kI = 0; kI < CATALOG.length; kI++) {
          var dV = (flArr[kI] - rfArr[kI]) * scaleMult;
          if (Math.abs(dV) < 0.3) continue;
          var nmK = CATALOG[kI].nom && CATALOG[kI].nom !== '(sans nom)' ? CATALOG[kI].nom : ('Tronçon #' + CATALOG[kI].id);
          if (!byNameDlt[nmK] || Math.abs(dV) > Math.abs(byNameDlt[nmK].dV)) {
            byNameDlt[nmK] = { nom: nmK, dV: dV, item: CATALOG[kI] };
          }
        }
        var allImp = Object.keys(byNameDlt).map(function (k) { return byNameDlt[k]; });
        var drops = allImp.filter(function (x) { return x.dV < -0.3; }).sort(function (a, b) { return a.dV - b.dV; }).slice(0, 3);
        var gains = allImp.filter(function (x) { return x.dV > 0.3; }).sort(function (a, b) { return b.dV - a.dV; }).slice(0, 3);
        if (drops.length || gains.length) {
          var fmtImpRow = function (arr, col) {
            return arr.map(function (x) {
              return '<span class="sf_jump_st" data-sid="' + escapeHtmlJs(x.item.id) + '" style="cursor:pointer;text-decoration:underline;margin-right:6px;white-space:nowrap">' +
                escapeHtmlJs(x.nom) + ' <b style="color:' + col + '">' + fmtVhJs(x.dV, true) + '</b></span>';
            }).join('');
          };
          impactListHtml = '<div style="margin-top:6px;padding:5px 6px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:4px;font-size:10.2px;line-height:1.4">' +
            (drops.length ? '<div><b style="color:#15803d">&#8595; Rues allégées :</b> ' + fmtImpRow(drops, '#15803d') + '</div>' : '') +
            (gains.length ? '<div><b style="color:#6d28d9">&#8593; Reports observés :</b> ' + fmtImpRow(gains, '#6d28d9') + '</div>' : '') +
            '</div>';
        }
      }

      $('sf_title').textContent = item.nom + ' (' + item.cat + ')';
      var busHtml = (item.bus_lines && item.bus_lines.length)
        ? '<div style="margin-top:4px;color:#0369a1"><b>Lignes de bus OSM :</b> ' + escapeHtmlJs(item.bus_lines.join(', ')) + '</div>'
        : '';
      var poisHtml = item.pois && item.pois.length
        ? '<div style="margin-top:4px"><b>Équipements (&lt;120 m) :</b> ' + escapeHtmlJs(item.pois.join(' ; ')) + '</div>'
        : '';

      $('sf_body').innerHTML =
        '<div style="display:flex;justify-content:space-between;gap:6px;margin-bottom:6px;flex-wrap:wrap">' +
          '<span style="background:#eef2ff;color:#1e3a8a;padding:2px 6px;border-radius:4px;font-weight:bold">' + escapeHtmlJs(item.block_label) + '</span>' +
          '<span style="background:#fef2f2;color:#991b1b;padding:2px 6px;border-radius:4px;font-weight:bold">Score : ' + formatScoreLabel(item.enjeu) + '</span>' +
        '</div>' +
        '<table style="width:100%;font-size:11px;border-collapse:collapse;margin-bottom:6px">' +
          '<tr><td>Trafic réf. S0</td><td style="text-align:right"><b>' + fmtVhJs(refVh, false) + ' véh/h</b> <span style="color:#64748b;font-size:10px">(dont ' + fmtVhJs(refTrVh, false) + ' transit)</span></td></tr>' +
          '<tr><td>Trafic simulé actif</td><td style="text-align:right"><b>' + fmtVhJs(curVh, false) + ' véh/h</b> (<b style="color:' + dltCol + '">' + fmtVhJs(deltaVh, true) + ' véh/h' + deltaPct + '</b>)</td></tr>' +
          '<tr><td>Régime initial &amp; vitesse</td><td style="text-align:right">' + escapeHtmlJs(regimeTxt) + ' &middot; <b>' + item.spd0 + ' km/h</b></td></tr>' +
          '<tr><td>Accidents BAAC (&lt;110 m)</td><td style="text-align:right"><b>' + item.n_acc + '</b> victime(s) (gravité ' + item.acc_score + ')</td></tr>' +
          '<tr><td style="color:#475569;font-size:10px">Source vitesse / voies</td><td style="text-align:right;color:#475569;font-size:10px">' + escapeHtmlJs((item.spd_src || 'OSM') + ' · ' + (item.lanes_src || 'défaut')) + '</td></tr>' +
        '</table>' +
        busHtml +
        poisHtml +
        blockedMsg +
        impactListHtml +
        '<div style="margin-top:6px;padding:6px;background:#f8fafc;border-left:3px solid #0b2a6f">' +
          '<div><b>Diagnostic &amp; justification :</b></div>' +
          '<div style="margin-top:2px">' + escapeHtmlJs(item.motif) + '</div>' +
          '<div style="margin-top:3px;color:#0b2a6f"><b>Piste :</b> ' + escapeHtmlJs(item.reco) + '</div>' +
        '</div>' +
        '<div style="margin-top:8px;padding-top:6px;border-top:1px solid #e2e8f0">' +
          '<b>Simuler en direct un aménagement sur cet axe :</b>' +
          '<div style="display:flex;gap:4px;margin-top:4px;align-items:center;flex-wrap:wrap">' +
            '<select id="sf_act" style="font-size:11px;padding:2px">' +
              '<option value="none"' + (!curRule ? ' selected' : '') + '>État du scénario S' + s + '</option>' +
              '<option value="filter"' + (curRule && curRule.action === 'filter' ? ' selected' : '') + '>Filtre modal (coupure)</option>' +
              '<option value="oneway"' + (curRule && curRule.action === 'oneway' ? ' selected' : '') + '>Sens unique' + (!axInfo.bidir ? ' / Inverser sens' : ' + DSC vélo') + '</option>' +
              (!axInfo.bidir || (curRule && curRule.action === 'twoway') ? '<option value="twoway"' + (curRule && curRule.action === 'twoway' ? ' selected' : '') + '>Mettre à double sens</option>' : '') +
              '<option value="calm20"' + (curRule && curRule.action === 'calm20' ? ' selected' : '') + '>Apaiser à 20 km/h</option>' +
              '<option value="reopen"' + (curRule && curRule.action === 'reopen' ? ' selected' : '') + '>Rouvrir / état S0</option>' +
            '</select>' +
            '<select id="sf_dir" style="font-size:11px;padding:2px;' + (curRule && curRule.action === 'oneway' ? '' : 'display:none') + '">' +
              '<option value="ns"' + (selDir === 'ns' ? ' selected' : '') + '>Nord &rarr; Sud' + (!axInfo.bidir && oppDirMap[curFwdCode] === 'ns' ? ' (inverser)' : '') + '</option>' +
              '<option value="sn"' + (selDir === 'sn' ? ' selected' : '') + '>Sud &rarr; Nord' + (!axInfo.bidir && oppDirMap[curFwdCode] === 'sn' ? ' (inverser)' : '') + '</option>' +
              '<option value="we"' + (selDir === 'we' ? ' selected' : '') + '>Ouest &rarr; Est' + (!axInfo.bidir && oppDirMap[curFwdCode] === 'we' ? ' (inverser)' : '') + '</option>' +
              '<option value="ew"' + (selDir === 'ew' ? ' selected' : '') + '>Est &rarr; Ouest' + (!axInfo.bidir && oppDirMap[curFwdCode] === 'ew' ? ' (inverser)' : '') + '</option>' +
            '</select>' +
            '<select id="sf_scope" style="font-size:11px;padding:2px">' +
              '<option value="segment"' + ((curRule && curRule.scope === 'segment') || (!curRule) || !hasStreetName ? ' selected' : '') + '>Ce tronçon (' + axInfo.corridorLen + ' brin' + (axInfo.corridorLen > 1 ? 's' : '') + ' inter-carrefours)</option>' +
              (hasStreetName ? '<option value="street"' + (curRule && curRule.scope === 'street' ? ' selected' : '') + '>Toute la rue</option>' : '') +
            '</select>' +
            '<button type="button" id="sf_apply" style="cursor:pointer;font-size:11px;padding:2px 8px;background:#0b2a6f;color:#fff;border:0;border-radius:3px">Recalculer</button>' +
          '</div>' +
          '<label style="display:flex;align-items:center;gap:5px;margin-top:4px;font-size:10px;color:#334155;cursor:pointer">' +
            '<input type="checkbox" id="sf_autoshow_delta"' + (autoSwitchDeltaOnEdit ? ' checked' : '') + '> Afficher automatiquement la couche « Variation vs S0 » au recalcul' +
          '</label>' +
        '</div>';

      $('sfiche').style.display = 'block';
      qsa('.sf_jump_st').forEach(function (elJ) {
        elJ.addEventListener('click', function () {
          var tid = elJ.getAttribute('data-sid');
          if (tid && catById[tid]) {
            map.setView([catById[tid].lat, catById[tid].lon], Math.max(map.getZoom(), 16));
            openStreetFiche(catById[tid]);
          }
        });
      });
      $('sf_act').addEventListener('change', function () {
        var vAct = $('sf_act').value;
        if ($('sf_dir')) $('sf_dir').style.display = (vAct === 'oneway') ? 'inline-block' : 'none';
        if ($('sf_scope') && hasStreetName) {
          if (vAct === 'filter') $('sf_scope').value = 'segment';
          else if (vAct === 'oneway' || vAct === 'twoway' || vAct === 'calm20') $('sf_scope').value = 'street';
        }
      });
      $('sf_apply').addEventListener('click', function () {
        var act = $('sf_act').value;
        var dir = $('sf_dir').value;
        var scp = $('sf_scope') ? $('sf_scope').value : 'segment';
        if ($('sf_autoshow_delta')) autoSwitchDeltaOnEdit = !!$('sf_autoshow_delta').checked;
        delete liveRules[ruleKey];
        delete liveRules[item.id];
        if (act !== 'none') {
          liveRules[item.id] = {
            key: item.id,
            catIdx: cIdx,
            nameIdx: engine.findNameIndex(item.nom),
            nom: item.nom,
            action: act,
            direction: dir,
            scope: scp
          };
          if (autoSwitchDeltaOnEdit) {
            var vwCur = document.querySelector('input[name="vw"]:checked');
            if (!vwCur || vwCur.value === 'none') {
              var vwD = document.querySelector('input[name="vw"][value="delta"]');
              if (vwD) vwD.checked = true;
            }
          }
        }
        update();
      });
    }

    function ptSegDistSq(px, py, ax, ay, bx, by) {
      var dx = bx - ax, dy = by - ay;
      if (dx === 0 && dy === 0) {
        var d0x = px - ax, d0y = py - ay;
        return d0x * d0x + d0y * d0y;
      }
      var t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy);
      if (t < 0) t = 0;
      else if (t > 1) t = 1;
      var cx = ax + t * dx, cy = ay + t * dy;
      var ex = px - cx, ey = py - cy;
      return ex * ex + ey * ey;
    }

    function findNearestStreet(latlng, maxPx) {
      if (!latlng || !map.latLngToLayerPoint) return null;
      var pClick = map.latLngToLayerPoint(latlng);
      var bestIt = null;
      var bestD2 = maxPx * maxPx;
      var clat = latlng.lat, clon = latlng.lng;
      for (var i = 0; i < CATALOG.length; i++) {
        var it = CATALOG[i];
        if (Math.abs(it.lat - clat) > 0.008 || Math.abs(it.lon - clon) > 0.012) continue;
        var pts = it.coords;
        if (!pts || pts.length < 2) continue;
        var pPrev = map.latLngToLayerPoint(L.latLng(pts[0][0], pts[0][1]));
        for (var j = 1; j < pts.length; j++) {
          var pCur = map.latLngToLayerPoint(L.latLng(pts[j][0], pts[j][1]));
          var d2 = ptSegDistSq(pClick.x, pClick.y, pPrev.x, pPrev.y, pCur.x, pCur.y);
          if (d2 < bestD2) {
            bestD2 = d2;
            bestIt = it;
          }
          pPrev = pCur;
        }
      }
      return bestIt;
    }

    var clickLayer = L.featureGroup().addTo(map);
    CATALOG.forEach(function (it) {
      if (!it.coords || it.coords.length < 2) return;
      var pl = L.polyline(it.coords, { color: '#000000', weight: 10, opacity: 0.01 });
      pl.on('click', function (ev) {
        if (L.DomEvent) L.DomEvent.stopPropagation(ev);
        openStreetFiche(it);
      });
      pl.addTo(clickLayer);
    });

    map.on('click', function (ev) {
      var near = findNearestStreet(ev.latlng, 22);
      if (near) openStreetFiche(near);
    });

    var accLayer = L.layerGroup(), gridLayer = L.layerGroup();
    var RAD = [8, 6, 4];
    function redrawAcc() {
      try {
        accLayer.clearLayers();
        gridLayer.clearLayers();
        var viewEl = document.querySelector('input[name="acc_view"]:checked');
        var viewMode = viewEl ? viewEl.value : 'grid';
        $('acc_grid_opts').style.display = (viewMode === 'grid') ? 'block' : 'none';
        $('acc_pts_opts').style.display = (viewMode === 'pts') ? 'block' : 'none';

        var modes = [].slice.call(document.querySelectorAll('.accmode:checked')).map(function (e) { return +e.value; });
        var gravs = [].slice.call(document.querySelectorAll('.accgrav:checked')).map(function (e) { return +e.value; });
        var y0 = +$('acc_y0').value, y1 = +$('acc_y1').value;

        var baseSel = ACC.filter(function (r) { return gravs.indexOf(r[4]) >= 0 && r[2] >= y0 && r[2] <= y1; });
        var ptsSel = baseSel.filter(function (r) { return modes.indexOf(r[3]) >= 0; });

        var activeSel = (viewMode === 'grid') ? baseSel : ptsSel;
        var cnt = [0, 0, 0];
        activeSel.forEach(function (r) { cnt[r[4]]++; });
        $('acc_sum').innerHTML = '<b>' + activeSel.length + ' victime(s)</b> : ' + cnt[0] + ' tué(s), ' + cnt[1] + ' hospitalisé(s), ' + cnt[2] + ' léger(s) (' + y0 + '-' + y1 + ')';

        var LAT0 = 48.8, LON0 = 2.3, DLAT = 0.00072, DLON = 0.0011, cells = {};
        baseSel.forEach(function (r) {
          var i = Math.floor((r[0] - LAT0) / DLAT), j = Math.floor((r[1] - LON0) / DLON), k = i + '_' + j;
          var c = cells[k] || (cells[k] = { i: i, j: j, s: 0, n: [0, 0, 0], rues: {}, la: 0, lo: 0 });
          c.s += GP[r[4]];
          c.n[r[4]]++;
          c.la += r[0] * GP[r[4]];
          c.lo += r[1] * GP[r[4]];
          c.rues[r[6]] = (c.rues[r[6]] || 0) + 1;
        });
        var list = Object.keys(cells).map(function (k) { return cells[k]; }).sort(function (a, b) { return b.s - a.s; });
        function cname(c) {
          var best = null, bn = 0;
          for (var q in c.rues) { if (c.rues[q] > bn) { bn = c.rues[q]; best = q; } }
          return best === null ? '' : RUES[best];
        }
        var mx = list.length ? list[0].s : 1;

        if (viewMode === 'grid') {
          var smin = +$('acc_min').value;
          $('acc_min_v').textContent = smin + '/100';
          list.filter(function (c) { return c.s >= smin; }).forEach(function (c) {
            var t = Math.sqrt(c.s / mx);
            L.circleMarker([c.la / c.s, c.lo / c.s], {
              radius: 12 + 14 * t, color: lerp('#f59e0b', '#7f1d1d', t), weight: 2,
              fillColor: lerp('#fde047', '#b91c1c', t), fillOpacity: 0.28 + 0.32 * t
            })
              .bindTooltip('<b>' + escapeHtmlJs(cname(c)) + '</b><br>score ' + c.s + '/100 : ' + c.n[0] + ' tué(s), ' + c.n[1] + ' hosp., ' + c.n[2] + ' léger(s)', { sticky: true })
              .addTo(gridLayer);
          });
          gridLayer.addTo(map);
        } else {
          ptsSel.forEach(function (r) {
            L.circleMarker([r[0], r[1]], {
              radius: RAD[r[4]], color: r[4] === 0 ? '#000' : '#fff', weight: r[4] === 0 ? 2 : 1, fillColor: MCOL[r[3]], fillOpacity: 0.95
            })
              .bindTooltip(r[2] + ' - ' + MODES[r[3]] + ' - ' + GRAVN[r[4]] + '<br>' + escapeHtmlJs(RUES[r[6]]), { sticky: true }).addTo(accLayer);
          });
          accLayer.addTo(map);
        }

        var ol = $('acc_top');
        ol.innerHTML = '';
        list.slice(0, 8).forEach(function (c) {
          var li = document.createElement('li');
          li.style.cursor = 'pointer';
          li.innerHTML = '<b>' + escapeHtmlJs(cname(c) || 'zone') + '</b> <span style="color:#555">score ' + c.s + '/100 (' + c.n[0] + ' t., ' + c.n[1] + ' h., ' + c.n[2] + ' l.)</span>';
          li.addEventListener('click', function () { map.setView([c.la / c.s, c.lo / c.s], 17); });
          ol.appendChild(li);
        });
      } catch (e) {
        console.error('Erreur redrawAcc:', e);
      }
    }

    qsa('#t3 input, #t3 select').forEach(function (e) {
      e.addEventListener('input', redrawAcc);
      e.addEventListener('change', redrawAcc);
    });
    function setModes(v) {
      document.querySelector('input[name="acc_view"][value="pts"]').checked = true;
      qsa('.accmode').forEach(function (e) { e.checked = v; });
      redrawAcc();
    }
    if ($('acc_all')) $('acc_all').addEventListener('click', function () { setModes(true); });
    if ($('acc_none')) $('acc_none').addEventListener('click', function () { setModes(false); });

    if ($('bord_on')) {
      $('bord_on').addEventListener('change', function () {
        if (this.checked && BORD) { map.addLayer(BORD); } else if (BORD) { map.removeLayer(BORD); }
      });
    }
    if ($('cd93_on')) {
      $('cd93_on').addEventListener('change', function () {
        if (this.checked && CD93_SEC) { map.addLayer(CD93_SEC); } else if (CD93_SEC) { map.removeLayer(CD93_SEC); }
      });
    }

    function update() {
      try {
        var s = currentScenarioIndex();
        var vwEl = document.querySelector('input[name=vw]:checked');
        var v = vwEl ? vwEl.value : 'none';
        var prdMode = getPeriodMode();
        var pk = (prdMode !== 'offpeak');
        var l15On = isLigne15Active();
        var repOn = isRepOnewayActive();
        var repParvisOn = isRepParvisActive();
        if ($('rep_parvis_on')) {
          /* Si l'utilisateur coche la sous-variante parvis Mairie, on active automatiquement le projet RD 20 parent */
          if (repParvisOn && !repOn && document.activeElement === $('rep_parvis_on')) {
            if ($('rep_ow_on')) $('rep_ow_on').checked = true;
            repOn = true;
          }
          $('rep_parvis_on').disabled = !repOn;
        }
        var effParvisOn = repOn && repParvisOn;
        var wMode = getWardropMode();
        var rulesList = getLiveRulesList();

        if (L15_LAY) {
          if (l15On && !map.hasLayer(L15_LAY)) map.addLayer(L15_LAY);
          else if (!l15On && map.hasLayer(L15_LAY)) map.removeLayer(L15_LAY);
        }
        if (REP_LAY) {
          if (repOn && !map.hasLayer(REP_LAY)) map.addLayer(REP_LAY);
          else if (!repOn && map.hasLayer(REP_LAY)) map.removeLayer(REP_LAY);
        }
        if (REP_PARVIS_LAY) {
          if (effParvisOn && !map.hasLayer(REP_PARVIS_LAY)) map.addLayer(REP_PARVIS_LAY);
          else if (!effParvisOn && map.hasLayer(REP_PARVIS_LAY)) map.removeLayer(REP_PARVIS_LAY);
        }
        CFG.all.forEach(function (n) { var l = lay(n); if (l && map.hasLayer(l)) map.removeLayer(l); });
        if (map.hasLayer(dynFlowLayer)) map.removeLayer(dynFlowLayer);
        if (map.hasLayer(dynDeltaLayer)) map.removeLayer(dynDeltaLayer);

        activeSimResult = engine.simulate(s, prdMode, rulesList, l15On, repOn, effParvisOn, wMode, getNiveauVelo());
        updateBordersForL15(l15On, activeSimResult ? activeSimResult.ev : null);
        var hasDiff = (s > 0 || rulesList.length > 0 || l15On || repOn);

        if (v === 'flux' || v === 'delta') {
          renderTrafficLayers(activeSimResult, v, s, hasDiff);
        } else if (v === 'enjeu') {
          if (CFG.enjeu && lay(CFG.enjeu)) map.addLayer(lay(CFG.enjeu));
        } else if (v === 'superblocks') {
          if (CFG.superblocks && lay(CFG.superblocks)) map.addLayer(lay(CFG.superblocks));
        }

        if (CFG.mod[s] && lay(CFG.mod[s])) map.addLayer(lay(CFG.mod[s]));
        redrawLiveRules(v);
        if (liveLayer && liveLayer.bringToFront) liveLayer.bringToFront();

        var note = (v === 'delta' && !hasDiff)
          ? '<div style="color:#b45309;margin-top:4px">L\'état actuel sert de référence : sélectionnez S1, S2, S3, activez la Ligne 15 ou cliquez sur une rue pour voir une variation.</div>'
          : '';
        var optTags = (repOn ? ' + Av. République Mairie&rarr;4C' : '') + (l15On ? ' + Métro Ligne 15' : '');
        var prdTitle = (prdMode === 'hpm') ? 'Mode Pointe Matin (HPM — vers Paris/emplois'
                     : ((prdMode === 'hps') ? 'Mode Pointe Soir (HPS — retours depuis Paris'
                     : (pk ? 'Mode Heure de pointe actif (équilibre BPR-MSA' : 'Mode Hors pointe actif (équilibre MSA'));
        var pkBadge = '<div style="color:' + (pk ? '#b45309' : '#0369a1') + ';font-weight:bold;margin-bottom:4px">' + prdTitle + optTags + ' · socle INSEE fixe)</div>';

        if ($('sim_status')) {
          var msTxt = activeSimResult.elapsedMs > 0 ? (' en ' + (activeSimResult.elapsedMs / 1000).toFixed(2).replace('.', ',') + ' s') : ' (cache instantané)';
          var parityTxt = '';
          var bCfg = SIM_NET.bench_cfg;
          var benchPrdMatch = (!pk && prdMode === 'offpeak') || (pk && prdMode === (bCfg ? (bCfg.peak_period_mode || 'peak') : 'peak'));
          var pBench = (SIM_NET.py_bench && benchPrdMatch) ? ((SIM_NET.niveaux_velo && SIM_NET.niveaux_velo.py_bench[getNiveauVelo()]) || SIM_NET.py_bench)[pk ? 'pk' : 'off'] : null;
          if (bCfg && pBench && pBench[s] && rulesList.length === 0 &&
              (!!l15On) === (!!bCfg.l15) &&
              (!!repOn) === (!!bCfg.rep_ow) && (!!effParvisOn) === (!!bCfg.rep_parvis) &&
              wMode === bCfg.wardrop_mode) {
            var refVec = pBench[s];
            var jsVec = [
              activeSimResult.ev.times[0],
              activeSimResult.ev.times[1],
              activeSimResult.ev.times[2],
              activeSimResult.ev.times[3],
              activeSimResult.ev.vehCommuneH,
              activeSimResult.ev.vehKmUrbainH
            ];
            var maxRel = 0.0;
            for (var bi = 0; bi < refVec.length; bi++) {
              if (refVec[bi] > 1.0) {
                var relE = 100.0 * Math.abs(jsVec[bi] - refVec[bi]) / refVec[bi];
                if (relE > maxRel) maxRel = relE;
              }
            }
            parityTxt = ' · Parité Python↔JS (6 ind.) : ' + maxRel.toFixed(2).replace('.', ',') + ' % ' + (maxRel < 0.5 ? '✓' : '⚠');
          }
          $('sim_status').textContent = 'Moteur Dijkstra + BPR recalculé' + msTxt + parityTxt;
        }
        $('cdesc').innerHTML = SC[s].desc;
        $('cstats').innerHTML = pkBadge + buildStatsHtml(s, pk, activeSimResult, rulesList.length) + note;

        if ($('btn_inline_reset')) {
          $('btn_inline_reset').addEventListener('click', function () {
            liveRules = {};
            redrawLiveRules();
            update();
          });
        }
        if ($('btn_inline_export')) {
          $('btn_inline_export').addEventListener('click', exportLiveCsv);
        }

        if (selectedStreetId && catById[selectedStreetId] && $('sfiche').style.display !== 'none') {
          openStreetFiche(catById[selectedStreetId]);
        }
      } catch (e) {
        console.error('Erreur update:', e);
        if ($('sim_status')) $('sim_status').textContent = 'Erreur calcul : ' + e.message;
      }
      redrawAcc();
    }

    qsa('#t1 input, #t1 select').forEach(function (e) {
      e.addEventListener('change', update);
    });


    function renderSourcesTab(filterCode) {
      var box = $('sources_list_box');
      if (!box) return;
      var reg = SIM_NET.sources_registry || [];
      if ($('src_flt_all')) $('src_flt_all').textContent = 'Tout (' + reg.length + ')';
      var flt = filterCode || 'ALL';
      var badgeStyle = {
        'OFFICIEL_OBSERVE': 'background:#dcfce7;color:#166534;border:1px solid #86efac',
        'SCRAPE_GEOSPATIAL': 'background:#e0f2fe;color:#075985;border:1px solid #7dd3fc',
        'HYPOTHESE_MODELE': 'background:#fef3c7;color:#92400e;border:1px solid #fcd34d'
      };
      var htmlCards = [];
      for (var i = 0; i < reg.length; i++) {
        var r = reg[i];
        if (flt !== 'ALL' && r.statut !== flt) continue;
        var bst = badgeStyle[r.statut] || 'background:#f1f5f9;color:#334155;border:1px solid #cbd5e1';
        htmlCards.push(
          '<div style="margin-bottom:7px;padding:6px 8px;background:#fff;border:1px solid #cbd5e1;border-radius:4px">' +
            '<div style="display:flex;justify-content:space-between;align-items:center;gap:4px;margin-bottom:3px;flex-wrap:wrap">' +
              '<b style="color:#0f172a">' + escapeHtmlJs(r.id_source + ' · ' + r.domaine) + '</b>' +
              '<span style="padding:1px 6px;border-radius:9px;font-size:9.5px;font-weight:bold;' + bst + '">' + escapeHtmlJs(r.statut_label) + '</span>' +
            '</div>' +
            '<div style="color:#0b2a6f;margin-bottom:2px"><b>Source :</b> ' + escapeHtmlJs(r.source_exacte) + '</div>' +
            '<div style="color:#1e293b;margin-bottom:2px"><b>Valeurs utilisées :</b> ' + escapeHtmlJs(r.valeurs_injectees) + '</div>' +
            '<div style="color:#334155;margin-bottom:2px"><b>Rôle dans le calcul :</b> ' + escapeHtmlJs(r.usage_modele) + '</div>' +
            '<div style="color:#64748b;font-size:9.8px"><b>Limite &amp; vérification :</b> ' + escapeHtmlJs(r.limite_et_verification) + '</div>' +
          '</div>'
        );
      }
      box.innerHTML = htmlCards.length ? htmlCards.join('') : '<div style="color:#64748b">Aucune entrée pour ce filtre.</div>';
    }

    qsa('.src_flt').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var f = btn.getAttribute('data-flt') || 'ALL';
        qsa('.src_flt').forEach(function (b2) {
          b2.style.fontWeight = (b2 === btn) ? 'bold' : 'normal';
          b2.style.boxShadow = (b2 === btn) ? '0 0 0 1.5px #0f172a' : 'none';
        });
        renderSourcesTab(f);
      });
    });

    if ($('btn_dl_sources_csv')) {
      $('btn_dl_sources_csv').addEventListener('click', function () {
        var reg = SIM_NET.sources_registry || [];
        var cols = ['id_source', 'statut', 'statut_label', 'domaine', 'source_exacte', 'valeurs_injectees', 'usage_modele', 'limite_et_verification'];
        var linesCsv = [cols.join(';')];
        reg.forEach(function (r) {
          var rowVals = cols.map(function (c) {
            return '"' + String(r[c] || '').replace(/"/g, '""') + '"';
          });
          linesCsv.push(rowVals.join(';'));
        });
        var blob = new Blob(['\ufeff' + linesCsv.join('\n')], { type: 'text/csv;charset=utf-8;' });
        var a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'registre_sources_transparence.csv';
        a.click();
      });
    }
    renderSourcesTab('ALL');

    update();
    if (clickLayer && clickLayer.bringToFront) clickLayer.bringToFront();
  }

  function bootApp() {
    bindPanelControls();
    startWhenMapReady(0);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bootApp);
  } else {
    bootApp();
  }
})();
"""


# ------------------------------------------------ documentation méthodologique
def write_methodology_doc(path, params, manual_applied, streets1, filters, n_apaise, G0, blocks_info):
    sh = params["flow_shares"]
    lines = [
        "================================================================================",
        "MÉTHODOLOGIE TRANSPARENTE DE L'ÉTUDE DE CIRCULATION — AUBERVILLIERS",
        "Fichier généré automatiquement à chaque exécution du script Python.",
        "================================================================================",
        "",
        "1. RÉSEAU ROUTIER & PÉRIMÈTRE",
        "   - Source géométrique : OpenStreetMap (OSM) via OSMnx, filtre voirie circulable.",
        "   - Périmètre communal : polygone administratif d'Aubervilliers + périmètre élargi",
        f"     de {EXT_BUFFER_DEG} deg (~{int(round(EXT_BUFFER_DEG * 111000))} m) couvrant l'A1 et les axes de contournement voisins",
        "     afin de représenter les reports de transit hors d'Aubervilliers.",
        f"   - Réseau interne fortement connexe : {G0.number_of_nodes()} nœuds, {G0.number_of_edges()} arêtes,",
        f"     découpé à l'Est du Canal Saint-Denis en {len(blocks_info)} mailles apaisées proportionnées (Lambert-93, ~15-34 ha) délimitées par les axes structurants et collecteurs.",
        f"   - Axes structurants (protégés des coupures/abaissements) : {', '.join(sorted(STRUCTURANT))}.",
        f"   - Vitesses libres par défaut (km/h) : {json.dumps(HWY_SPEEDS, ensure_ascii=False)}.",
        "   - Temps de parcours à vide d'un tronçon : t_0 = longueur (m) / (vitesse_kmh / 3.6) + delai_carrefour.",
        f"   - Pénalités de carrefours urbains (facteur={params.get('junction_factor', INTERSECTION_DELAY_FACTOR)}) : "
        "feu tricolore OSM = 12 s, croisement d'axes structurants = 8 s, stop/cédez-le-passage/débouché sur axe structurant = 7 s, "
        "priorité à droite locale = 3.5 s, rue latérale sur axe prioritaire = 0.5 s.",
        f"   - Priorisation hiérarchique lors de la redirection : poids={HIERARCHY_REDIRECTION_WEIGHT}, "
        f"pénalités par type={json.dumps(HWY_REDIRECTION_PENALTY, ensure_ascii=False)}.",
        "",
        "2. MODÉLISATION DES 4 CATÉGORIES DE DÉPLACEMENTS (ORIGINE-DESTINATION)",
        f"   - Graine aléatoire (reproductibilité) : SEED = {params['seed']}.",
        f"   - Échantillon simulé : {params['n_pairs']} paires OD par catégorie ({params['n_pairs'] * 4} trajets calculés",
        "     par itération) afin d'assurer la stabilité statistique des temps moyens.",
        f"   - Socle local tous-motifs verrouillé sur INSEE RP2023 + EGT (v51-v53) : {LOCAL_REF_EQUIV_UNITS:.1f} unités fixes "
        f"(~{LOCAL_REF_EQUIV_UNITS * PEAK_DEMAND_FACTOR * float(params.get('demand_scale_h', DEMAND_SCALE_H_DEFAULT)):.0f} véh/h en pointe, sans curseur arbitraire ni effet vase communicant).",
        f"   - Transit régional extérieur : {float(params.get('transit_equiv_units', TRANSIT_EQUIV_UNITS)):.2f} unités ({params.get('tr_cal_mode', 'auto-calibré sur RD 20 = 11 900 véh/j')}).",
        f"   - v52 spatialisation du socle local (SRC-22) : bonus structurant x{float(params.get('spatialisation_bonus', LOCAL_STRUCT_BONUS)):.2f} — les trajets locaux sont re-échantillonnés (sans remplacement, pool x{LOCAL_STRUCT_OVERSAMPLE}) avec un poids croissant dans la part de voirie structurante de leur itinéraire S0 ; total local en unités strictement inchangé (contrôle V01). A/B mesuré sur 5 graines : plateau saturé dès bonus 0.5, flux de coupe de l'axe RD 20 insensible au bonus (~2 000-2 135 véh/j vs 11 900 observés) — la spatialisation corrige la répartition spatiale du socle local, pas l'écart structurel de l'axe.",
        "   - v52 diagnostic de l'axe RD 20 (diagnostic_axe_republique.csv) : décomposition local/transit du flux simulé",
        f"     de l'axe ; flux S0 pointe simulé = ~{int((params.get('diagnostic_axe') or {}).get('sim_vpj', 0)):,} véh/j (dont {int((params.get('diagnostic_axe') or {}).get('loc_vpj', 0)):,} locaux) vs comptage 2022 = {int((params.get('diagnostic_axe') or {}).get('obs_vpj', 11900)):,} véh/j ({float((params.get('diagnostic_axe') or {}).get('ecart_pct', 0.0)):+.1f} %) ;",
        f"     sensibilité mesurée de l'axe = {(params.get('diagnostic_axe') or {}).get('vpj_per_unit', 0.0)} véh/j par unité de transit ; facteur manquant = {(params.get('diagnostic_axe') or {}).get('missing_factor') or 'n/d'} — un écart résiduel doit être résolu par des comptages CD93 réels (V03/V06), pas par un calage forcé.",
        "   - Répartition résultante des 4 flux (socle local tous-motifs INSEE/EGT + transit calibré) :",
        f"       * Transit pur (extérieur -> extérieur opposé)        : {sh['transit_pur']*100:5.1f} % ({float(params.get('transit_equiv_units', TRANSIT_EQUIV_UNITS)):.2f} u.)",
        f"       * Échange sortant (habitants Aubervilliers -> ext.)  : {sh['echange_sortant']*100:5.1f} % ({LOCAL_REF_EQUIV_UNITS * INSEE_LOCAL_SPLIT['echange_sortant']:.2f} u., {INSEE_LOCAL_SPLIT['echange_sortant']*100:.1f} % du local)",
        f"       * Échange entrant (extérieur -> pôles Aubervilliers) : {sh['echange_entrant']*100:5.1f} % ({LOCAL_REF_EQUIV_UNITS * INSEE_LOCAL_SPLIT['echange_entrant']:.2f} u., {INSEE_LOCAL_SPLIT['echange_entrant']*100:.1f} % du local)",
        f"       * Interne / proximité (Aubervilliers -> Aubervilliers): {sh['interne']*100:5.1f} % ({LOCAL_REF_EQUIV_UNITS * INSEE_LOCAL_SPLIT['interne']:.2f} u., {INSEE_LOCAL_SPLIT['interne']*100:.1f} % du local)",
        f"   - v55 ancrage géographique fin (SRC-24/25/26) : MOBPRO RP2023 = {str((params.get('mobpro_meta') or {}).get('status', 'n/d'))}, "
        f"IRIS/carreaux 200 m = {int((params.get('iris_meta') or {}).get('n_iris', 0))} IRIS / {int((params.get('iris_meta') or {}).get('n_grid200', 0))} carreaux, "
        f"interdictions de tourner OSM = {int((params.get('turn_bans_meta') or {}).get('n_banned_pairs', 0))} couples actifs sur {int((params.get('turn_bans_meta') or {}).get('n_restricted_nodes', 0))} carrefours.",
        "   - Règles de tirage spatial pondéré :",
        "       * Origines résidentielles (sortant, interne) : nœuds internes pondérés selon la",
        "         présence de voirie résidentielle (+2.0) et tertiaire/locale (+1.0).",
        "       * Destinations attractives (entrant, interne) : nœuds internes pondérés selon les",
        "         axes commerçants/structurants (+1.5) et la proximité (<250 m) d'équipements",
        "         OSM (écoles, crèches, parcs, équipements sportifs/universitaires, jusqu'à +3.0).",
        "       * Portes extérieures (transit, entrant, sortant) : nœuds de la couronne extérieure",
        "         connectés au réseau, pondérés par la capacité horaire de la voie d'accès",
        "         (70 % traversées opposées Nord<->Sud / Ouest<->Est, 30 % traversées diagonales entre frontières adjacentes >= 1 km).",
        "       * Trajets internes : distance à vol d'oiseau comprise entre 300 m et 1 800 m,",
        "         routés sur le réseau complet (boulevards de contour inclus).",
        f"       * Transit pur : {'paires sélectionnées parmi celles dont le chemin S0 (sous charge de fond) traverse >= ' + str(TRANSIT_CROSSING_MIN_EDGES) + ' tronçons de la commune' if TRANSIT_REQUIRE_CROSSING else 'tirage sans filtre de traversée'}.",
        "",
        "2 bis. PROTECTION DE LA DESSERTE RIVERAINE (v30)",
        f"   - Pour chaque tronçon, on mesure la part des trajets de transit et la part des trajets d'habitants (60 % internes,",
        f"     20 % sortants, 20 % entrants) qui l'empruntent, à nombre de trajets égal (et non pondérés par la demande).",
        f"   - Score d'une mesure = flux de transit x (part transit / (part transit + {LOCAL_PROTECT} x part habitants))^2.",
        f"   - Une rue utilisée par plus de {LOCAL_MAX_SHARE*100:.0f} % des trajets d'habitants est signalée comme rue d'habitants (repère de la v30, sans effet sur le choix des plans).",
        "   - Un temps de trajet voiture ne peut jamais baisser en retirant des liaisons : le bénéfice habitant vient de la",
        "     baisse du trafic de transit dans les quartiers (indicateur transit_quartiers_km_cumules_h, en km cumulés parcourus en 1 h) et du report modal.",
        "   - temps_transit_commune_s : temps de transit passé sur les tronçons intérieurs à la commune (et non porte-à-porte).",
        "",
        "3. SCÉNARIOS TESTÉS",
        f"   - S0 (État actuel) : réseau OSM actuel + {len(manual_applied)} règle(s) manuelle(s) active(s).",
        f"   - S1 (Sens uniques, v73) : {len(streets1)} rues locales sans bus, passées en sens unique ou inversées. Plan choisi par essais successifs",
        "     (regle_choix_du_plan.md), sans isoler aucun carrefour.",
        f"     Rues retenues : {', '.join(streets1) if streets1 else 'aucune'}.",
        f"   - S2 (Filtres modaux, v61) : {len(filters)} filtres du plan v61, limités aux 7 quartiers sur 23 choisis en v73 sur le trafic simulé.",
        "     Axes laissés ouverts : motorway, trunk, primary, secondary, tertiary (OpenStreetMap) et rue Ferragus. Dans ces 7 quartiers, aucun",
        "     trajet par les autres rues ne relie deux axes différents ; toutes les adresses restent accessibles.",
        f"   - S3 (Filtres + 20 km/h) : filtres S2 + limitation à {APAISE_KMH} km/h sur {n_apaise} tronçons",
        "     résidentiels et living streets (axes structurants et tertiaires de liaison préservés).",
        "",
        "4. CONGESTION : ÉQUILIBRE MSA TRIANGULAIRE ACTIF HORS POINTE ET EN POINTE (modèle physique v34)",
        "   - v69 : aux feux, l'attente suit la formule du Highway Capacity Manual, et une file plus longue que la rue bloque en partie le carrefour précédent.",
        "     Le retard restant est relevé sur les horaires de bus (retards_rues_73.json) et ajouté aux durées en proportion du trafic.",
        f"   - Hors pointe : {OFFPEAK_ITERS} itérations MSA triangulaire (poids 2/(k+2)), demande x{OFFPEAK_DEMAND_FACTOR}, charge régionale de fond modérée.",
        f"   - Heure de pointe : {BPR_ITERS} itérations MSA triangulaire (poids 2/(k+2), ramenant le tir initial à vide k=0 à 1,8 %), demande x{PEAK_DEMAND_FACTOR}.",
        "   - Capacités horaires par voie et par sens (véh/h/voie) :",
        f"     {json.dumps(CAP_PER_H, ensure_ascii=False)}.",
        f"   - Rues étroites (residential / unclassified / living_street) sans voie de dépassement : capacité double sens = "
        f"{json.dumps(CAP_LOCAL_TWOWAY)}, sens unique = {json.dumps(CAP_LOCAL_ONEWAY)} véh/h/sens.",
        f"   - Charge horaire par tronçon : q = flux_pondéré * demand_mult * {params.get('demand_scale_h', DEMAND_SCALE_H_DEFAULT):.1f} + charge de fond "
        f"({'échelle calibrée sur comptages_frontieres.csv' if params.get('n_measured_borders', 0) > 0 else 'échelle nominale par défaut'}).",
        f"   - Taux de saturation : rho = min({RHO_CAP}, q / capacité).",
        f"   - Voirie locale : t = t0_roulage * (1 + {LOC_A} * rho^{LOC_B} + {LOC_C} * max(0, rho - {LOC_RHO0})^2).",
        f"   - Axes structurants : t = t0_roulage * (1 + {STR_A} * rho^{STR_B} + {STR_C} * max(0, rho - {STR_RHO0})^3).",
        f"   - Friction face-à-face (rue étroite à double sens) : dt = t0_roulage * {CROSS_K} * rho_opp * (1 + {CROSS_RHO} * rho) ;",
        f"     en sens unique rho_opp = 0, capacité directionnelle accrue et délai de carrefour x{ONEWAY_JUNCTION_FACTOR}.",
        f"   - Cisaillement latéral (axes structurants hors autoroutes) : dt = {SHEAR_T0} * (Q_lat/{SHEAR_QREF})^{SHEAR_EXP} * ({SHEAR_BASE} + {SHEAR_RHO} * rho),",
        f"     plafonné à {SHEAR_MAX_S} s ; Q_lat = flux des rues non structurantes entrant ou sortant au carrefour aval.",
        f"   - Conflit de priorité (voirie locale) : dt = {CONFLICT_T0} * (Q_conflit/{CONFLICT_QREF})^{SHEAR_EXP} * ({SHEAR_BASE} + {SHEAR_RHO} * rho),",
        f"     plafonné à {CONFLICT_MAX_S} s ; Q_conflit = flux entrant au carrefour aval hors tronçon considéré (paramétrage propre à la v28).",
        f"   - Charge régionale de fond (taux d'occupation de la capacité) : {json.dumps(REGIONAL_BG_UTIL)} ; appliquée à motorway/trunk partout",
        "     et à primary/secondary hors commune. Elle charge la capacité mais ne compte pas dans les temps de trajet des déplacements simulés.",
        "   - Tous les déplacements (y compris internes) sont routés sur le réseau complet : les boulevards de contour restent utilisables.",
        "",
        "5.1. RÉFÉRENCE DOCUMENTAIRE DU PROJET RD20 (Département de la Seine-Saint-Denis, bilan phase 1, 2025)",
        "   - Pages 6-7 : avenue fréquentée à pied, continuité cyclable départementale, stationnement illicite,",
        "     plus de 600 passages de bus/jour et 10 000 à 15 000 véhicules motorisés/jour sur l'avenue.",
        "   - Pages 10-11 : circulation générale à sens unique Mairie -> Quatre-Chemins ; voie bus dédiée à contre-sens",
        "     Quatre-Chemins -> Mairie ; piste cyclable bidirectionnelle ; bande de stationnement/livraison.",
        "     La coupe page 11 est explicitement une hypothèse de travail non stabilisée.",
        "   - Page 13 : phase 1 annoncée à l'horizon 2027 ; phase 2 sur les trottoirs et la végétation.",
        "   - Pages 29-41 : inquiétudes sur les reports dans les petites rues ; demandes sur sécurité, vitesse,",
        "     traversées, visibilité, livraisons, végétalisation et confort urbain.",
        "   - Comptage directionnel d'octobre 2022 (CR réunion publique 25/03/2025, p. 7) : 4 850 véh/j vers la Mairie",
        "     (sens supprimé) + 7 050 véh/j vers les Quatre-Chemins (sens conservé) = 11 900 véh/j. Le sens conservé",
        "     porte DÉJÀ aujourd'hui ses 7 050 véh/j : le ratio 59/41 fonde le choix du sens conservé (flux majoritaire),",
        "     il ne crée pas de charge additionnelle ; l'enjeu porte sur la destination des 4 850 véh/j du sens supprimé",
        "     (report/évaporation), précisément ce que le simulateur teste (facteur de capacité x1.03 : SRC-17).",
        "   - Dans le simulateur, la piste cyclable est représentée par des coefficients de report modal,",
        "     et non par un graphe vélo détaillé. Vitesses, feux, capacités, volumes bus horaires et reports",
        "     modaux restent des paramètres/hypothèses, non des valeurs mesurées par le bilan.",
        "   - Variante RD20 désactivée par défaut ; activation via --republique-sens-unique.",
        "     Ne pas confondre la variante simulée avec un aménagement déjà réalisé.",
        "",
        "5. REPORT MODAL (v48 : LOGIT EDP INCRÉMENTAL PAR SOUS-FLOTTES {AUTO, TC, VÉLO + EDPM}), RD 20 & WARDROP",
        "   - Référence cohérente par régime : tous les scénarios (ainsi que le projet RD 20 et la Ligne 15) sont comparés",
        "     à l'état actuel S0 (sans RD 20 ni Ligne 15) au même régime horaire.",
        "   - v48 : la bascule vers les modes actifs/EDP (vélo + trottinette électrique personnelle) repose sur un LOGIT",
        "     INCRÉMENTAL (pivot-point vs S0, K0=1,25) évalué séparément sur les deux sous-flottes réelles (SRC-20) :",
        f"     Delta_u(d, K_eff) = (1-{EDPM_W_TROTT:.2f}) x max(0, P_velo(K_eff)-P_velo(K0)) x f_velo({BIKE_DIST_MIN_KM:.0f}->{BIKE_DIST_MAX_KM:.0f} km)",
        f"                       + {EDPM_W_TROTT:.2f} x {EDPM_PHI_CAR} x max(0, P_trott(K_eff)-P_trott(K0)) x f_trott({TROTT_DIST_MIN_KM:.0f}->{TROTT_DIST_MAX_KM:.0f} km),",
        f"     plafonné par l'asymptote structurelle ASC ({json.dumps(EDP_ASC_CAP)} ; 0 % sur le transit régional extérieur).",
        f"     Coûts généralisés : t_car_ref = d/{CAR_REF_SPEED_KMH:.0f} km/h x 60 + {CAR_ACCESS_MIN:.0f} min (hors congestion endogène) ;",
        f"     vitesses propres vélo = {BIKE_V_KMH} km/h et trottinette = {EDPM_V_KMH} km/h (bridée 25 km/h) + {EDP_ACCESS_MIN:.1f} min d'accès.",
        f"     Confort K_eff(sc, r_aff) = K_confort[sc] {K_EDP_COMFORT} x (1 - (1 - {K_EDP_REP_BIKE}) x r_aff) lorsque la piste 2 sens",
        "     RD 20 est active : spatialisé sur le seul corridor République (zéro fuite hors bassin, actif dès S0 + RD 20).",
        f"     ANCRAGE D'AMPLITUDE (lambda, SRC-20) : calibré par dichotomie au point nominal (theta_ref={THETA_EDP_REF}, w_trott_ref={EDPM_W_TROTT_REF})",
        "     sur les cibles v46 (BIKE_PULL_TARGETS_V46 x facteur vélo moyen des paires du run, lambda[0]=lambda[1]) : en S0 pur,",
        "     Delta_u = 0 donne naturellement 0,0 %, et toute variation CLI de --part-trottinette ou --theta-edp produit son vrai effet physique.",
        "     Combinaison multiplicative stricte : (1 - reportable x push_TC) x (1 - reportable x edp_pull) x (1 - corridors) x (1 - évaporation).",
        "   - Trottinette électrique (EDPM, SRC-20) : l'enquête nationale 6t/ADEME 2023 (usage PERSONNEL) donne 32 % du",
        "     dernier trajet sinon fait en voiture (20 % TC, 15 % marche, 14 % vélo) et une distance moyenne ~4,6-7 km ;",
        "     les ventes FPMM/SML (678 k EDPM 2023 ; 615 k vs 565 k VAE 2024) ancrent le poids de flotte W_TROTT = 0.45.",
        "     BIAIS TRAITÉ : l'échantillon 6t est composé de propriétaires -> le 32 % est une borne haute ; le coefficient",
        f"     PHI_CAR = 0.32/0.45 = {EDPM_PHI_CAR} escompte la captation AUTO de la trottinette relativement au référentiel vélo",
        "     périurbain (~45 % de trajets nouveaux venant de l'auto, hypothèse). La queue 6-8 km vaut au plus 0.32 du",
        "     plein effet vélo et 0 au-delà de 8 km : l'optimisme n'est pas codé dans le modèle.",
        f"   - Dissuasion TC endogène (branche séparée) : élasticité {MODAL_SHIFT_ELASTICITY} (seuil +{MODAL_SHIFT_THRESHOLD*100:.0f} %) et sur-saturation ({MODAL_SHIFT_CONG_SENS}),",
        f"     plafonnée à {int(MODAL_SHIFT_MAX*100)} % (MODAL_SHIFT_MAX) ; v47 : le push n'est PLUS multiplié par le facteur de distance vélo",
        "     (correction : les trajets dissuadés vont vers le TC ou disparaissent, ce ne sont pas des bascules vélo) ;",
        f"     les branches se combinent en forme produit (1 - reportable x (push_TC + edp_pull)) x (1 - captations corridor) x (1 - évaporation).",
        f"   - Évaporation de Cairns (v46, retrait de demande — pas un report modal) : {EVAP_CAIRNS_RATE*100:.1f} % du trafic affecté par la perte de capacité",
        f"     (fourchette littérature {EVAP_CAIRNS_MIN*100:.0f}-{EVAP_CAIRNS_MAX*100:.0f} %, Cairns/Atkins/Goodwin 2002), déclenchée dès +{EVAP_TRIGGER_PEN*100:.0f} % d'allongement du",
        f"     transit, montée en charge linéaire jusqu'à +50 %, assiette = part du transit passant par les mailles filtrées en S0.",
        f"   - Captations corridor pilotées par le gain de temps (v46) : cap_eff = cap_max x (1 - exp(-{MS_CAP_K} x Delta-t relatif)) ;",
        f"     Delta-t M15 = {L15_GT_REL_GAIN*100:.0f} % x affinité (temps officiels SGP), Delta-t bus RD 20 = {(params.get('rep_dt_bus_rel', 0.0) or 0.0)*100:.0f} % (couloir vs mixte S0 pointe, calculé) ;",
        f"     calage k sur la fourchette Cerema/Gart « gain bus 20-30 % -> captation voiture 20-50 % » (SRC-19).",
        f"     Soumises à un amortissement analytique de Wardrop (mode actif : {params.get('wardrop_mode', WARDROP_MODE)}, symétrique par défaut sur les 4 flux).",
        f"   - CLI v47 : --theta-edp (dispersion logit), --part-trottinette (poids flotte EDPM), --k-captation, --l15-gt-gain,",
        f"     --evaporation-cairns. Robustesse active d'office (v50) : {params.get('n_seeds', N_SEEDS_DEFAULT)} réplicat(s) OD indépendant(s) (défaut {N_SEEDS_DEFAULT}, --rapide pour 1).",
        "   - Verdicts du bilan (v44 rév. 1) : test unilatéral de l'IC (µ ± 1,65·SE multi-graines) contre le SEUIL,",
        "     pas contre zéro : OK = seuil respecté avec confiance (habitants préservés même à effet ~0 %) ; NON =",
        "     seuil manqué avec confiance ; INSIG. = IC chevauchant le seuil (non concluant ; augmenter --graines).",
        f"   - Critères stricts du bilan : transit intra >= +{BILAN_MIN_TR_PEN_PCT:.0f}% ou véh. ville <= -{BILAN_MIN_VEH_COM_DROP_PCT:.0f}%, quartiers <= -{BILAN_MIN_QUARTIERS_DROP_PCT:.0f}%, interne <= +{BILAN_MAX_INTERNE_PEN_PCT:.1f}% (sans dilution).",
        f"   - Projet départemental RD 20 — Avenue de la République (scénario n°2 CD93 / Ville d'Aubervilliers) :",
        f"     1 file auto apaisée ({REP_CALM_KMH:.0f} km/h) Mairie -> 4-Chemins, voie réservée aux BUS à contre-sens 4-Chemins -> Mairie",
        f"     ({REP_BUS_UVP_PEAK:.0f} UVP/h en pointe, vitesse inter-arrêts {REP_BUS_FREE_KMH:.0f} km/h vs {REP_BUS_MIXED_MAX_KMH:.1f} km/h en mixte S0, priorité feux x{REP_BUS_SIGNAL_FACTOR}),",
        f"     piste cyclable bidirectionnelle rive sud-ouest, captation corridor {json.dumps(REP_CORRIDOR_MAX_CAPTURE)} et variante Parvis Mairie / rue Ferragus.",
        f"   - Option Grand Paris Express — Métro Ligne 15 (Pleyel - Stade de France/Landy - Mairie - Fort d'Aubervilliers) :",
        f"     captation à la source des flux Est-Ouest selon l'affinité vectorielle et spatiale de chaque paire OD,",
        f"     plafonnée à {json.dumps(L15_MAX_CAPTURE)} et allègement de -{L15_BG_RELIEF*100:.0f} % du bruit de fond Est-Ouest.",
        "",
        "5.2. DONNÉES PUBLIQUES DE RÉFÉRENCE (v41 — INSEE RP2023 / FLORES / SIDE / BPE & CD93)",
        f"   - Population & logements ({INSEE_AUBERVILLIERS_2023['source']}) : {INSEE_AUBERVILLIERS_2023['population']:,} habitants "
        f"({INSEE_AUBERVILLIERS_2023['densite_hab_km2']} hab./km²), {INSEE_AUBERVILLIERS_2023['menages']:,} ménages, "
        f"{INSEE_AUBERVILLIERS_2023['residences_principales']:,} résidences principales ({INSEE_AUBERVILLIERS_2023['part_appartements']*100:.1f} % appartements).",
        f"   - Motorisation & stationnement (LOG T12 / LOG T13) : {INSEE_AUBERVILLIERS_2023['menages_motorises']:,} ménages motorisés "
        f"({INSEE_AUBERVILLIERS_2023['taux_motorisation_est']*100:.1f} %), ~{INSEE_AUBERVILLIERS_2023['vehicules_residents_est']:,} voitures résidentes "
        f"pour {INSEE_AUBERVILLIERS_2023['rp_stationnement_prive']:,} places privées (~{INSEE_AUBERVILLIERS_2023['vp_sans_stationnement_est']:,} VP sans place dédiée).",
        f"   - Actifs, emplois & déplacements domicile-travail (EMP T5 / ACT T4 / ACT G2) : {INSEE_AUBERVILLIERS_2023['actifs_residents_occupes']:,} actifs résidents "
        f"({INSEE_AUBERVILLIERS_2023['actifs_sortants']:,} sortants / {INSEE_AUBERVILLIERS_2023['actifs_internes']:,} internes), "
        f"{INSEE_AUBERVILLIERS_2023['emplois_lieu_travail']:,} emplois (~{INSEE_AUBERVILLIERS_2023['actifs_entrants_est']:,} entrants), "
        f"parts modales : {INSEE_AUBERVILLIERS_2023['part_tc_domicile_travail']*100:.1f} % TC, {INSEE_AUBERVILLIERS_2023['part_auto_domicile_travail']*100:.1f} % voiture/fourgonnette, {INSEE_AUBERVILLIERS_2023['part_velo_domicile_travail']*100:.1f} % vélo.",
        f"   - Tissu économique & équipements (DEN T4 / EQUIP T3) : {INSEE_AUBERVILLIERS_2023['etablissements_actifs']:,} établissements "
        f"(part incompressible VUL/PL modélisée = {FREIGHT_INCOMPRESSIBLE_SHARE*100:.0f} %) ; repère BPE : "
        f"{INSEE_AUBERVILLIERS_2023['bpe_ecoles']} écoles, {INSEE_AUBERVILLIERS_2023['bpe_colleges']} collèges, {INSEE_AUBERVILLIERS_2023['bpe_lycees']} lycées.",
        f"   - Projet RD 20 ({RD20_REPERES_CD93['source']}) : {RD20_REPERES_CD93['trafic_journalier_min_vpj']:,} à {RD20_REPERES_CD93['trafic_journalier_max_vpj']:,} véh/j "
        f"et > {RD20_REPERES_CD93['passages_bus_jour_min']} passages de bus/jour.",
        f"   - Métrique urbaine communale : {'exclut A86 et effleurements < 200 m' if EXCLUDE_MOTORWAY_FROM_COMMUNE else 'inclut A86 et tout contact aux nœuds intérieurs'}.",
        "",
        f"   - v58 : FOURCHETTE DE REPORT VÉLO. Niveau des résultats principaux : {NIVEAU_VELO}. Cibles internes S1/S2/S3 :",
        "     prudent 3,9/6/6 %, central 6,4/10/10 %, optimiste 9/14/19 % (valeurs des versions 46 à 57). Repère du niveau",
        "     prudent : -6,4 % de km voiture chez les habitants des quartiers apaisés de Lambeth (Londres). S1 et échanges suivent",
        "     les proportions de S2 ; S3 = S2 en prudent et central, faute d'étude chiffrant l'effet du seul 20 km/h.",
        "     Les trois niveaux sont évalués sur les mêmes tirages : fourchette_report_modal.csv et sélecteur de la page.",
        "   - v58 : TEMPS À TRAJETS IDENTIQUES. Les temps moyens portent sur les mêmes trajets qu'en S0, à poids constants.",
        "     Avant, la moyenne ne portait que sur les voitures restantes et baissait quand les trajets longs passaient au vélo.",
        "6. LIMITES & TRANSPARENCE DES HYPOTHÈSES",
        "   - Les paires OD restent synthétiques (basées sur la morphologie OSM et les équipements,",
        "     sans enquête ménages déplacements EGT nominative ni traces GPS privées).",
        "   - L'affectation utilise le plus court chemin pondéré par type de voie à chaque itération MSA",
        "     (sans choix d'itinéraire probabiliste multi-chemins type Logit).",
        "   - Le contournement externe du transit est limité à la couronne OSM téléchargée autour",
        "     d'Aubervilliers (les grands reports régionaux A86/Périphérique lointains sont captés via le report modal).",
        "",
        "7. MATRICE EXHAUSTIVE DE TRAÇABILITÉ (OFFICIEL OBSERVÉ vs SCRAPÉ OSM/API vs HYPOTHÈSE / MODÈLE)",
    ]
    for item_s in build_sources_transparency_registry(params):
        lines.extend([
            f"   [{item_s['id_source']}] ({item_s['statut_label'].upper()}) {item_s['domaine']}",
            f"       Source  : {item_s['source_exacte']}",
            f"       Valeurs : {item_s['valeurs_injectees']}",
            f"       Rôle    : {item_s['usage_modele']}",
            f"       Limite  : {item_s['limite_et_verification']}",
        ])
    lines.append("================================================================================")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ------------------------------------------------------------------------- main
def run_parametric_sensitivity_analysis(path_csv, G0, G_full, inside, pairs_by_cat, results, rep_info,
                                        demand_scale_h, pair_l15_aff, pair_rep_aff, pair_pend_cos,
                                        pair_edp_run, rep_dt_bus_rel, solve_fn, full_grid=False, u_grid_override=None):
    """
    Évalue la sensibilité paramétrique des verdicts d'heure de pointe des plans figés S1..S3 face aux 3 incertitudes majeures :
      - Volume de transit extérieur : [0,65 x U_cal ; 1,00 x U_cal ; 1,35 x U_cal] ;
      - Multiplicateur local tous-motifs : [1,00 (navettes INSEE seules) ; 1,38 (tous motifs nominal) ; 1,65 (haut + fret)] ;
      - Facteur de demande d'heure de pointe : [2,05 (étalée) ; 2,40 (nominale) ; 2,75 (hyper-pointe)].
    `full_grid=True` (--sensibilite) : grille factorielle complète 3x3x3 = 27 états ;
    `full_grid=False` (défaut hors --rapide) : faisceau axial + coins extrêmes = 9 états.
    """
    u_nom = float(TRANSIT_EQUIV_UNITS)
    m_nom = float(LOCAL_ALL_PURPOSES_MULT)
    p_nom = float(PEAK_DEMAND_FACTOR)
    if u_grid_override:
        # v52 : calage non identifié -> on balaie la fourchette honnête [0,65 x a priori ; a priori ; butée]
        u_grid = [round(float(x), 1) for x in u_grid_override]
    else:
        u_grid = [round(max(25.0, 0.65 * u_nom), 1), round(u_nom, 1), round(min(140.0, 1.35 * u_nom), 1)]
    m_grid = [1.00, round(m_nom, 2), 1.65]
    p_grid = [2.05, round(p_nom, 2), 2.75]

    if full_grid:
        configs = [(u_v, m_v, p_v) for u_v in u_grid for m_v in m_grid for p_v in p_grid]
    else:
        configs = list(dict.fromkeys([
            (u_grid[1], m_grid[1], p_grid[1]),
            (u_grid[0], m_grid[1], p_grid[1]),
            (u_grid[2], m_grid[1], p_grid[1]),
            (u_grid[1], m_grid[0], p_grid[1]),
            (u_grid[1], m_grid[2], p_grid[1]),
            (u_grid[1], m_grid[1], p_grid[0]),
            (u_grid[1], m_grid[1], p_grid[2]),
            (u_grid[0], m_grid[2], p_grid[0]),
            (u_grid[2], m_grid[0], p_grid[2]),
        ]))

    rows_sens = []
    by_sc_hits = {idx_s: {"tr": 0, "q": 0, "hab": 0, "glob": 0, "fails": []} for idx_s in (1, 2, 3)}
    it_sens = max(5, BPR_ITERS - 2)

    for cfg_i, (u_tr_c, m_loc_c, pk_c) in enumerate(configs, 1):
        u_loc_c, sp_loc_c = compute_local_base_profile(m_loc_c)
        sh_c = build_shares_from_units(transit_units=u_tr_c, local_units=u_loc_c, local_split=sp_loc_c)
        ref_pk_c = evaluate(
            G0, pairs_by_cat, peak_hour=True, G_route=G_full, inside_nodes=inside,
            modal_shift_by_cat={}, flow_shares=sh_c, hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT,
            demand_scale_h=demand_scale_h, iters_override=it_sens,
            ligne_15=False, pair_l15_aff=pair_l15_aff,
            republique_ow=False, republique_parvis=False, rep_info=rep_info, pair_rep_aff=pair_rep_aff,
            period_mode=PEAK_PERIOD_MODE, pair_pend_cos=pair_pend_cos,
            pair_edp_pull=PAIR_EDP_BY_SC_BASE.get(0), rep_dt_bus_rel=0.0, evap_rate=0.0,
            transit_units=u_tr_c, local_units=u_loc_c, local_split=sp_loc_c, peak_demand_factor_override=pk_c,
        )
        for idx_s in (1, 2, 3):
            if idx_s >= len(results):
                continue
            ev_c = solve_fn(
                results[idx_s]["G"], idx_s, ref_pk_c,
                u_tr_c=u_tr_c, u_loc_c=u_loc_c, sp_loc_c=sp_loc_c, sh_c=sh_c, pk_c=pk_c, it_c=it_sens,
            )
            d_tr_com = 100.0 * (ev_c["transit_commune"] / ref_pk_c["transit_commune"] - 1.0) if ref_pk_c["transit_commune"] > 1.0 else 0.0
            d_vcom = 100.0 * (ev_c["veh_commune_h"] / max(1.0, ref_pk_c["veh_commune_h"]) - 1.0)
            d_byp = float(ev_c["transit_bypass_pct"]) - float(ref_pk_c["transit_bypass_pct"])
            d_q = 100.0 * (ev_c["transit_quartiers_vkm"] / ref_pk_c["transit_quartiers_vkm"] - 1.0) if ref_pk_c["transit_quartiers_vkm"] >= 0.5 else 0.0
            d_int = 100.0 * (ev_c["interne"] / ref_pk_c["interne"] - 1.0)
            d_loc = 100.0 * (ev_c["local"] / ref_pk_c["local"] - 1.0)
            d_sort = 100.0 * (ev_c["echange_sortant"] / ref_pk_c["echange_sortant"] - 1.0)
            ok_tr, ok_q, ok_h = evaluate_bilan_criteria(
                d_tr_com, d_vcom, d_byp, ev_c["transit_quartiers_vkm"], ref_pk_c["transit_quartiers_vkm"],
                d_q, d_int, d_loc, d_sort,
            )
            ok_g = bool(ok_tr and ok_q and ok_h)
            by_sc_hits[idx_s]["tr"] += int(ok_tr)
            by_sc_hits[idx_s]["q"] += int(ok_q)
            by_sc_hits[idx_s]["hab"] += int(ok_h)
            by_sc_hits[idx_s]["glob"] += int(ok_g)
            if not ok_g:
                reason = "transit" if not ok_tr else ("quartiers" if not ok_q else f"habitants (int {d_int:+.1f}%)")
                by_sc_hits[idx_s]["fails"].append(f"U_tr={u_tr_c:.0f}/loc=x{m_loc_c:.2f}/pk={pk_c:.2f}->{reason}")
            rows_sens.append({
                "config_id": cfg_i,
                "scenario": results[idx_s]["name"],
                "unites_transit": u_tr_c,
                "mult_local_tous_motifs": m_loc_c,
                "unites_locales": u_loc_c,
                "facteur_pointe": pk_c,
                "ecart_transit_commune_pct": round(d_tr_com, 2),
                "variation_veh_commune_pct": round(d_vcom, 2),
                "ecart_quartiers_pct": round(d_q, 2),
                "ecart_interne_pct": round(d_int, 2),
                "ecart_desserte_pct": round(d_loc, 2),
                "ok_transit": "OK" if ok_tr else "NON",
                "ok_quartiers": "OK" if ok_q else "NON",
                "ok_habitants": "OK" if ok_h else "NON",
                "ok_global": "OK" if ok_g else "NON",
            })

    pd.DataFrame(rows_sens).to_csv(path_csv, index=False, sep=";", encoding="utf-8-sig")
    n_cfg = max(1, len(configs))
    out_sc = {}
    for idx_s in (1, 2, 3):
        h = by_sc_hits[idx_s]
        g_pct = round(100.0 * h["glob"] / n_cfg, 1)
        tag = "ROBUSTE" if g_pct >= 80.0 else ("CONDITIONNEL" if g_pct >= 50.0 else "FRAGILE")
        flip_note = ("Bascules observées : " + " ; ".join(h["fails"][:2])) if h["fails"] else "Aucune bascule sur le faisceau testé."
        out_sc[idx_s] = {
            "tr_pct": round(100.0 * h["tr"] / n_cfg, 1),
            "q_pct": round(100.0 * h["q"] / n_cfg, 1),
            "hab_pct": round(100.0 * h["hab"] / n_cfg, 1),
            "glob_pct": g_pct,
            "tag": tag,
            "flip_note": flip_note,
        }
    return {"n_configs": len(configs), "full_grid": bool(full_grid), "by_sc": out_sc}


def run_data_quality_audit(path, G_full, G0, inside, borders, blocks_info, results, peak_results,
                           base_off, base_pk, pairs_by_cat, rep_info, demand_scale_h, params):
    """
    Audit automatique v51 scindé en deux familles strictes et sans circularité :
      - Famille INTÉGRITÉ INTERNE (`I01..I13`) : lois mathématiques, topologie, conservation, conformité des constantes ;
      - Famille VALIDATION EMPIRIQUE & SENSIBILITÉ (`V01..V05`) : confrontation aux données hors calage et tenue aux hypothèses.
    """
    checks = []

    def _add_chk(code_id, fam, label, ok, detail):
        checks.append({"id": code_id, "family": fam, "label": label, "ok": bool(ok), "detail": str(detail)})

    # ---------------- FAMILLE A : INTÉGRITÉ MATHÉMATIQUE & PHYSIQUE INTERNE ----------------
    # v61 : accès vérifié sur le réseau complet ouvert (les rues peuvent être desservies depuis la commune voisine)
    acces61, scc_ok = [], True
    if G_full is not None:
        ouverts61 = [reseau_ouvert_61(G_full, r["G"]) for r in results]
        ref61 = max(nx.strongly_connected_components(ouverts61[0]), key=len)
        acces61 = [len(ref61 - max(nx.strongly_connected_components(g), key=len)) for g in ouverts61]
        scc_ok = all(r["G"].number_of_nodes() == G0.number_of_nodes() for r in results) and not any(acces61)
        import plan_quartiers_61 as pq61
        with open(PLAN_QUARTIERS_JSON, encoding="utf-8") as f61:
            coeur61 = {tuple(p) for p in json.load(f61)["troncons_commune"]}
        trav61 = [len(pq61.verifier(g, coeur61)) for g in ouverts61]
        _add_chk("I61_TRAVERSEES", "INTEGRITE", "S2/S3 : aucun trajet par les rues locales des 7 quartiers traités ne relie deux axes différents (v73)",
                 trav61[2] == 0 and trav61[3] == 0, f"Couples de carrefours reliés par une traversée : S0 {trav61[0]}, S1 {trav61[1]}, S2 {trav61[2]}, S3 {trav61[3]}.")
        bus_s1 = sum(1 for u, v, k, _s in results[1]["oneway"] if G_full.has_edge(u, v, k) and G_full[u][v][k].get("_ratp_bus_lines"))
        n_bus61 = sum(1 for _u, _v, d in G_full.edges(data=True) if d.get("_ratp_bus_lines"))
        _add_chk("I61_BUS", "INTEGRITE", "Lignes de bus chargées et respectées par les sens uniques de S1 (v61)", n_bus61 > 200 and bus_s1 == 0,
                 f"{n_bus61} arêtes parcourues par un bus ; {bus_s1} sens unique de S1 sur ces rues ; les filtres de S2 laissent passer les bus.")
    _add_chk("I01_CONNEXITE", "INTEGRITE", "Forte connexité & couverture des 4 scénarios (S0..S3)", scc_ok,
             f"Carrefours du réseau complet devenus inaccessibles en voiture : S0 à S3 = {acces61}.")

    sb_areas = [float(b.get("area_ha", 0.0)) for b in blocks_info.values() if b.get("area_ha", 0) > 0]
    sb_ok = (len(sb_areas) >= 6) and all(3.0 <= a <= 40.0 for a in sb_areas)
    _add_chk("I02_SUPERBLOCKS", "INTEGRITE", "Proportionnalité des mailles Est-Canal (Lambert-93)", sb_ok,
             f"{len(sb_areas)} mailles ({sum(sb_areas):.0f} ha cumulés, min={min(sb_areas) if sb_areas else 0:.1f} ha, max={max(sb_areas) if sb_areas else 0:.1f} ha).")

    cats = ("transit_pur", "echange_sortant", "echange_entrant", "interne")
    od_ok = all(int(base_pk.get(c + "_n_ok", 0)) == len(pairs_by_cat.get(c, [])) and len(pairs_by_cat.get(c, [])) > 0 for c in cats)
    _add_chk("I03_OD_ROUTABILITE", "INTEGRITE", "Routabilité à 100 % des paires Origine-Destination", od_ok,
             ", ".join(f"{c}: {base_pk.get(c + '_n_ok', 0)}/{len(pairs_by_cat.get(c, []))}" for c in cats))

    flux_ok = True
    for idx_s, r in enumerate(results):
        for ev_chk in (r["res"], peak_results[idx_s]["res_peak"]):
            if ev_chk["veh_commune_h"] > ev_chk["veh_reseau_h"] + 0.5 or ev_chk["veh_transit_traversant_h"] > ev_chk["veh_transit_reseau_h"] + 0.5:
                flux_ok = False
    _add_chk("I04_CONSERVATION_FLUX", "INTEGRITE", "Conservation des débits (voirie commune <= réseau régional)", flux_ok,
             f"S0 pointe : réseau={base_pk['veh_reseau_h']:.0f} véh/h, voirie urbaine={base_pk['veh_commune_h']:.0f} véh/h, locaux={base_pk.get('veh_locaux_h', 0):.0f} véh/h.")

    vkm_pk = float(base_pk.get("veh_km_urbain_h", 0.0))
    stk_pk = float(base_pk.get("stock_veh_urbain_est", 0.0))
    vit_pk = (vkm_pk / stk_pk) if stk_pk > 1e-3 else 0.0
    little_ok = (vkm_pk == 0.0) or (4.0 <= vit_pk <= 65.0)
    _add_chk("I05_LOI_DE_LITTLE", "INTEGRITE", "Cohérence Loi de Little (parcours urbain / stock simultané = vitesse moyenne)", little_ok,
             f"S0 pointe : {vkm_pk:.0f} km cumulés/h / {stk_pk:.1f} véh. simultanés = {vit_pk:.1f} km/h.")

    cat_u = compute_cat_total_units()
    u_sum = max(1e-9, sum(cat_u.values()))
    recomp_all = sum((cat_u[c] / u_sum) * float(base_pk[c]) for c in cats)
    loc_u_s = max(1e-9, cat_u["echange_sortant"] + cat_u["echange_entrant"] + cat_u["interne"])
    recomp_loc = sum((cat_u[c] / loc_u_s) * float(base_pk[c]) for c in ("echange_sortant", "echange_entrant", "interne"))
    w_ok = (abs(recomp_all - float(base_pk["all_weighted"])) <= 1.5) and (abs(recomp_loc - float(base_pk["local"])) <= 1.0)
    _add_chk("I06_COHERENCE_PONDERATION", "INTEGRITE", "Exactitude comptable des moyennes pondérées tous-motifs", w_ok,
             f"Tous flux recomposé = {recomp_all:.2f} s vs {base_pk['all_weighted']:.2f} s ; synthèse locale = {recomp_loc:.2f} s vs {base_pk['local']:.2f} s.")

    bus_daily_2way_est = int(round(2.0 * (REP_BUS_PEAK_H * (REP_BUS_UVP_PEAK / 2.0) + (REP_BUS_SPAN_H - REP_BUS_PEAK_H) * (REP_BUS_UVP_OFFPEAK / 2.0))))
    bus_t_s0 = float(base_pk.get("bus_rep_4c_mairie_s", 0.0))
    rd20_bus_param_ok = (bus_daily_2way_est >= RD20_REPERES_CD93["passages_bus_jour_min"]) and (len(rep_info.get("forbid", ())) == 0 or bus_t_s0 > REP_BUS_STOP_DWELL_S)
    _add_chk("I07_PARAM_OFFRE_BUS_RD20", "INTEGRITE", "Conformité paramétrique des constantes bus RD 20 injectées (SRC-17, non observé)", rd20_bus_param_ok,
             f"Paramétrage interne ~{bus_daily_2way_est} bus/j (seuil programme CD93 > 600) ; temps bus 4C->Mairie S0 pointe = {bus_t_s0:.0f} s (contrôle de paramétrage, non une validation terrain).")

    n_mes = sum(1 for b in borders if b["source"] != "estimation")
    no_fake_mes = all(
        (b["entrant_mes"] is not None or b["sortant_mes"] is not None) if b["source"] != "estimation"
        else (b["entrant_mes"] is None and b["sortant_mes"] is None)
        for b in borders
    )
    n_a86 = sum(1 for b in borders if b.get("type") == "motorway" or "a86" in _norm_ascii(b.get("nom", "")))
    _add_chk("I08_INTEGRITE_FRONTIERES", "INTEGRITE", "Absence de confusion estimation/mesure aux portes & isolement A86", no_fake_mes,
             f"{len(borders)} brins frontières dont {n_a86} brin(s) A86 isolés ; zéro estimation maquillée en comptage.")

    wardrop_ok = True
    if params.get("wardrop_mode") == "symetrique" and not params.get("ligne_15") and not params.get("republique_ow"):
        for idx_s in (1, 2, 3):
            if float(results[idx_s]["res"]["transit_pur"]) < float(base_off["transit_pur"]) * 0.96:
                wardrop_ok = False
    _add_chk("I09_EQUILIBRE_WARDROP", "INTEGRITE", "Absence d'accélération artificielle du transit par sur-évaporation (Wardrop)", wardrop_ok,
             f"Mode Wardrop = '{params.get('wardrop_mode')}' (transit hors pointe S0={base_off['transit_pur']:.1f} s -> S2={results[2]['res']['transit_pur']:.1f} s).")

    grouped_b_chk = _merge_borders(borders, dist_threshold_m=BORDER_CORRIDOR_MERGE_M)
    unbalanced_major = []
    for gb in grouped_b_chk:
        if _is_a86_border_row(gb) or gb["type"] not in ("trunk", "primary"):
            continue
        ge_v = gb["entrant_mes"] if gb["entrant_mes"] is not None else gb["entrant_est"]
        gs_v = gb["sortant_mes"] if gb["sortant_mes"] is not None else gb["sortant_est"]
        if (ge_v + gs_v) < 12000:
            continue
        if ge_v == 0 or gs_v == 0 or (max(ge_v, gs_v) / max(1.0, float(min(ge_v, gs_v))) > 4.0):
            unbalanced_major.append(f"{gb['nom']} ({ge_v}/{gs_v} véh/j est.)")
    _add_chk("I10_EQUILIBRE_PORTES", "INTEGRITE", "Équilibre aller/retour des grandes portes urbaines (anti-couture)", len(unbalanced_major) == 0,
             f"{len(grouped_b_chk)} portes regroupées sans déséquilibre primaire." if not unbalanced_major else ("Chaussées séparées / portes asymétriques (opposée hors polygone OSM) : " + ", ".join(unbalanced_major)))

    reg_chk = build_sources_transparency_registry(params)
    reg_ok = (len(reg_chk) >= 26) and all(all(bool(str(x.get(k_r, "")).strip()) for k_r in ("id_source", "statut", "source_exacte", "valeurs_injectees", "limite_et_verification")) for x in reg_chk)
    _add_chk("I11_TRACABILITE_SOURCES", "INTEGRITE", f"Complétude du registre de transparence ({len(reg_chk)} blocs Officiel / Scrapé / Hypothèse)", reg_ok,
             f"{len(reg_chk)} blocs documentés (SRC-01 à SRC-{len(reg_chk):02d}).")

    rat_share_s0_chk = min(1.0, float(base_pk.get("in_maille_transit", 0.0)) / max(25.0, float(base_pk.get("tot_transit_steps", 25.0))))
    evap_max = max([float(peak_results[i].get("res_peak", {}).get("evap_rate", 0.0) or 0.0) for i in (1, 2, 3) if i < len(peak_results)] or [0.0])
    evap_norm = evap_max / max(rat_share_s0_chk, 0.05)
    _add_chk("I12_EVAPORATION_CAIRNS", "INTEGRITE", "Évaporation de Cairns contenue dans les bornes littérature (<= 25 % du trafic affecté)", evap_norm <= (EVAP_CAIRNS_MAX + 0.02),
             f"Retrait max = {evap_max*100:.1f} % du transit ({evap_norm*100:.1f} % du trafic affecté).")

    pot_l15_eff = float(params.get("pot_l15_tr_cap", 0.0) or 0.0)
    mean_edp_pk = params.get("mean_edp_pull_pk", {}) or {}
    mean_edp_ref = EDP_REF_MEANS_SC if EDP_REF_MEANS_SC else mean_edp_pk
    tgt_sc = EDP_TARGETS_SC if EDP_TARGETS_SC else {}
    fit_ok = all(
        abs(float(mean_edp_ref.get(sc_c, {}).get(c_n, 0.0) or 0.0) - float(tgt_sc.get(sc_c, {}).get(c_n, 0.0) or 0.0)) / max(1e-9, float(tgt_sc.get(sc_c, {}).get(c_n, 0.0))) <= 0.05
        for sc_c in (1, 2, 3) for c_n in ("echange_sortant", "echange_entrant", "interne") if float(tgt_sc.get(sc_c, {}).get(c_n, 0.0) or 0.0) > 0
    )
    edp_tr_s3 = float((mean_edp_pk.get(3, {}) or {}).get("transit_pur", 0.0) or 0.0)
    edp_s0 = float((mean_edp_pk.get(0, {}) or {}).get("interne", 0.0) or 0.0)
    i13_ok = (pot_l15_eff <= GPE_ANCRE_CAP_MAX) and fit_ok and (edp_tr_s3 <= 1e-9) and (edp_s0 <= 0.005) and (0.4 <= THETA_EDP <= 1.4) and (0.25 <= EDPM_W_TROTT <= 0.60)
    _add_chk("I13_BORNES_REPORT_MODAL", "INTEGRITE", "Bornes physiques du report modal (M15 <= 12 % GPE & ancrage logit EDP v48)", i13_ok,
             f"Captation M15 transit = {pot_l15_eff*100:.1f} % (<= {GPE_ANCRE_CAP_MAX*100:.0f} %) ; S0 EDP = {edp_s0*100:.2f} % ; transit EDP = {edp_tr_s3*100:.1f} %.")

    niv_a = params.get("niveaux_velo") or {}
    if niv_a:
        ret = {n_a: niv_a["multiseed"][n_a]["pk"][2]["report_int_m"] for n_a in niv_a["ordre"]}
        _add_chk("I58_FOURCHETTE_REPORT", "INTEGRITE", "Fourchette de report vélo ordonnée et niveau actif identique au bloc multi-graines (v58)",
                 ret["prudent"] < ret["central"] < ret["optimiste"] and bool(params.get("niveaux_coherents")),
                 "Trajets voiture internes retirés en S2 (pointe) : " + " / ".join(f"{n_a} {v_a:.1f} %" for n_a, v_a in ret.items()) + ".")

    # I14 (v56) : Absence de doublons « raccourcis fantômes » G_outer / G_inner sur la voirie structurante
    maj_edges_aud = []
    for u_a, v_a, k_a, d_a in G_full.edges(keys=True, data=True):
        if hw_types(d_a) & {"trunk", "primary", "secondary"}:
            if (u_a in inside) or (v_a in inside):
                g_a = d_a.get("geometry") or LineString([
                    (G_full.nodes[u_a]["x"], G_full.nodes[u_a]["y"]),
                    (G_full.nodes[v_a]["x"], G_full.nodes[v_a]["y"]),
                ])
                maj_edges_aud.append(((u_a, v_a, k_a), float(d_a.get("length", 0.0)), g_a))
    super_shortcuts = set()
    for i_a, (ek1, l1, g1) in enumerate(maj_edges_aud):
        b1 = g1.buffer(2e-5)
        for j_a, (_ek2, l2, g2) in enumerate(maj_edges_aud):
            if i_a != j_a and l1 > l2 * 1.25 and g1.intersects(g2) and b1.contains(g2):
                super_shortcuts.add(ek1)
                break
    _add_chk(
        "I14_ABSENCE_DOUBLONS_GRAPHE", "INTEGRITE",
        "Absence d'arêtes raccourcis superposées sur la voirie structurante (simplify unique)",
        len(super_shortcuts) == 0,
        (f"0 raccourci fantôme sur {len(maj_edges_aud)} arêtes trunk/primary/secondary touchant Aubervilliers."
         if not super_shortcuts else
         f"{len(super_shortcuts)} arête(s) superposée(s) détectée(s) sur {len(maj_edges_aud)} arêtes structurantes (relancez avec --refresh)."),
    )

    # ---------------- FAMILLE B : VALIDATION EMPIRIQUE HORS CALAGE & SENSIBILITÉ ----------------
    # V01 : Fenêtre locale resserrée sur le calcul bottom-up INSEE RP2023 + EGT tous-motifs (fini 800..9 500 !)
    loc_pk_h = float(base_pk.get("veh_locaux_h", 0.0))
    nav_cars_day = (INSEE_AUBERVILLIERS_2023["actifs_residents_occupes"] * 0.216 + INSEE_AUBERVILLIERS_2023["actifs_entrants_est"] * 0.255) / 1.08
    # En heure de pointe : ~24 % des navettes A/R x multiplicateur tous-motifs EGT [1,20 .. 1,65] -> [3 600 ; 6 200] véh/h
    loc_min_strict, loc_max_strict = 3600.0, 6200.0
    v01_ok = (loc_min_strict <= loc_pk_h <= loc_max_strict)
    _add_chk(
        "V01_FLUX_LOCAL_INSEE_EGT", "VALIDATION",
        "Cohérence resserrée du socle local tous-motifs avec INSEE RP2023 + EGT ([3 600 ; 6 200] véh/h)",
        v01_ok,
        f"Flux local pointe S0 = {loc_pk_h:.0f} véh/h (base bottom-up ~{nav_cars_day:.0f} VP navetteurs/j + motifs secondaires VUL/école/achats x{params.get('local_all_purposes_mult', LOCAL_ALL_PURPOSES_MULT):.2f}). "
        + ("Conforme à la fenêtre tous-motifs." if v01_ok else "HORS fenêtre stricte [3 600 ; 6 200] véh/h (risque de sous/sur-imputation au transit)."),
    )

    # V02 : Plage RD 20 réellement vérifiée ET non circulaire !
    rep_q_pk_h = float(base_pk.get("republique_flow", 0.0)) * PEAK_DEMAND_FACTOR * float(demand_scale_h)
    rep_vpj_est = int(round(rep_q_pk_h / K_PEAK_TO_DAILY)) if rep_q_pk_h > 0 else 0
    vpj_in_range = (RD20_REPERES_CD93["trafic_journalier_min_vpj"] <= rep_vpj_est <= RD20_REPERES_CD93["trafic_journalier_max_vpj"])
    rd20_in_cal = bool(params.get("rd20_in_cal", True))
    n_cal_sec = int(params.get("n_cal_sections", 1))
    rd20_circular = (rd20_in_cal and n_cal_sec <= 1)
    v02_ok = bool(vpj_in_range and not rd20_circular)
    _add_chk(
        "V02_RD20_PLAGE_NON_CIRCULAIRE", "VALIDATION",
        "Plage observée RD 20 (10 000–15 000 véh/j) vérifiée SANS auto-validation circulaire",
        v02_ok,
        f"Équiv. journalier simulé RD 20 = ~{rep_vpj_est:,} véh/j ({'dans' if vpj_in_range else 'HORS'} 10 000–15 000 ; comptage oct. 2022 = 11 900 véh/j) — "
        + ("WARN anti-circularité : la RD 20 est l'unique section de calage, elle ne peut pas servir simultanément de preuve de validation indépendante (utilisez --rd20-en-validation ou ajoutez des sections dans comptages_sections_cd93.csv)."
           if rd20_circular else "évalué hors mono-calage circulaire."),
    )

    # V03 : Validation sur jeu de contrôle indépendant mis de côté (Hold-out)
    val_meta = params.get("section_val_summary") or {}
    n_hold = int(val_meta.get("n_holdout", 0))
    hold_mdape = val_meta.get("holdout_mdape_pct")
    hold_geh = val_meta.get("holdout_mean_geh")
    v03_ok = (n_hold >= 2) and (hold_mdape is not None and float(hold_mdape) <= 25.0)
    _add_chk(
        "V03_VALIDATION_HOLDOUT", "VALIDATION",
        "Validation empirique sur sections de comptage indépendantes mises de côté (Hold-out >= 2 sections, MdAPE <= 25 %)",
        v03_ok,
        (f"{n_hold} section(s) indépendante(s) en hold-out : erreur médiane MdAPE = {hold_mdape:.1f} % (<= 25 % exigé), GEH moyen = {hold_geh:.2f}."
         if n_hold >= 1 and hold_mdape is not None else
         "0 section de contrôle hors calage disponible : renseignez des relevés CD93 dans comptages_sections_cd93.csv (ou relancez avec accès réseau OpenData CD93/Paris)."),
    )

    # V04 : Couverture des comptages réels aux portes frontières
    v04_ok = (n_mes >= 3)
    _add_chk(
        "V04_COUVERTURE_FRONTIERES", "VALIDATION",
        "Couverture minimale de comptages réels aux portes frontières (>= 3 portes mesurées)",
        v04_ok,
        f"{n_mes}/{len(borders)} brin(s) frontière(s) avec comptage réel dans comptages_frontieres.csv "
        + ("(échelle horaire ancrée aux limites communales)." if v04_ok else "(WARN : échelle horaire nominale 72,0 non recalée aux portes)."),
    )

    # V05 : Stabilité paramétrique des verdicts (faisceau de sensibilité)
    sens_m = params.get("sens_summary") or {}
    by_sc_s = sens_m.get("by_sc") or {}
    best_hold_pct = max([float(by_sc_s.get(i, {}).get("glob_pct", 0.0)) for i in (2, 3)] or [0.0])
    s2_hold = float(by_sc_s.get(2, {}).get("glob_pct", 0.0))
    s3_hold = float(by_sc_s.get(3, {}).get("glob_pct", 0.0))
    n_cfg_s = int(sens_m.get("n_configs", 0))
    v05_ok = (n_cfg_s >= 9) and (best_hold_pct >= 70.0)
    _add_chk(
        "V05_STABILITE_SENSIBILITE", "VALIDATION",
        "Tenue des verdicts face à l'incertitude sur le transit, le socle local et la pointe (>= 70 % sur >= 9 configs)",
        v05_ok,
        (f"Sur {n_cfg_s} configurations paramétriques : S2 tient dans {s2_hold:.0f} % des cas, S3 tient dans {s3_hold:.0f} % des cas (max = {best_hold_pct:.0f} %)."
         if n_cfg_s > 0 else "Analyse de sensibilité désactivée (--rapide) : lancez sans --rapide ou avec --sensibilite (27 configs)."),
    )

    # V06 (v52) : Qualité du calage lui-même — GEH sur les sections de calage & identification du volume de transit
    cal_meta_v6 = params.get("calage_meta") or {}
    svs_v6 = params.get("section_val_summary") or {}
    geh_cal_v6 = svs_v6.get("calage_geh_max")
    n_cal_v6 = int(cal_meta_v6.get("n_cal", 0) or 0)
    non_id_v6 = bool(cal_meta_v6.get("non_identifie", False))
    u_raw_v6 = cal_meta_v6.get("u_raw")
    v06_ok = bool((n_cal_v6 >= 1) and (not non_id_v6) and geh_cal_v6 is not None and float(geh_cal_v6) <= GEH_CALAGE_MAX)
    if n_cal_v6 >= 1:
        v06_detail = (
            f"{n_cal_v6} section(s) de calage ; GEH max calage = {float(geh_cal_v6):.2f} (seuil {GEH_CALAGE_MAX:.0f}) ; "
            f"extrapolation WLS = " + (f"{float(u_raw_v6):.0f} u." if u_raw_v6 is not None else "n/d")
            + (" ; calage NON IDENTIFIÉ (butée) : a priori retenu, fourchette affichée — voir diagnostic_axe_republique.csv."
               if non_id_v6 else " ; volume de transit identifié par les données.")
        )
    else:
        v06_detail = "Aucune section de calage disponible : le volume de transit repose sur l'a priori (renseignez comptages_sections_cd93.csv)."
    _add_chk(
        "V06_QUALITE_CALAGE", "VALIDATION",
        f"Qualité du calage : GEH des sections de calage <= {GEH_CALAGE_MAX:.0f} et volume de transit identifié",
        v06_ok,
        v06_detail,
    )

    int_chks = [c for c in checks if c["family"] == "INTEGRITE"]
    emp_chks = [c for c in checks if c["family"] == "VALIDATION"]
    n_int_ok = sum(1 for c in int_chks if c["ok"])
    n_emp_ok = sum(1 for c in emp_chks if c["ok"])
    n_ok = n_int_ok + n_emp_ok

    lines = [
        "================================================================================",
        "AUDIT AUTOMATIQUE DE QUALITÉ & VALIDATION EMPIRIQUE (v62) — AUBERVILLIERS",
        f"Intégrité mathématique interne : {n_int_ok}/{len(int_chks)} OK | Validation empirique & sensibilité : {n_emp_ok}/{len(emp_chks)} OK",
        "================================================================================",
        "",
        "--- A. INTÉGRITÉ MATHÉMATIQUE, TOPOLOGIQUE & COMPTABLE INTERNE ---",
    ]
    for c in int_chks:
        lines.append(f"{'[OK]  ' if c['ok'] else '[WARN]'} {c['id']} — {c['label']}")
        lines.append(f"       {c['detail']}")
    lines.append("")
    lines.append("--- B. VALIDATION EMPIRIQUE HORS CALAGE & ROBUSTESSE AUX HYPOTHÈSES ---")
    for c in emp_chks:
        lines.append(f"{'[OK]  ' if c['ok'] else '[WARN]'} {c['id']} — {c['label']}")
        lines.append(f"       {c['detail']}")
    lines.extend([
        "",
        "SYNTHÈSE DES SOURCES & STATUT DE VALIDATION :",
        f"  - Socle local fixe INSEE RP2023 + motifs secondaires : {params.get('local_ref_units', LOCAL_REF_EQUIV_UNITS):.2f} u. (x{params.get('local_all_purposes_mult', LOCAL_ALL_PURPOSES_MULT):.2f} tous-motifs).",
        f"  - Transit extérieur : {float(params.get('transit_equiv_units', TRANSIT_EQUIV_UNITS)):.2f} u. ({params.get('tr_cal_mode', '')}).",
        f"  - Sections observées : {params.get('n_cal_sections', 0)} en calage / {n_hold} en validation indépendante hold-out -> {os.path.basename(VALIDATION_SECTIONS_CSV)}.",
        f"  - Faisceau de sensibilité : {n_cfg_s} configuration(s) testée(s) -> {os.path.basename(SENSIBILITE_CSV)}.",
        "================================================================================",
    ])
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return {
        "n_ok": n_ok, "n_total": len(checks),
        "n_int_ok": n_int_ok, "n_int_tot": len(int_chks),
        "n_emp_ok": n_emp_ok, "n_emp_tot": len(emp_chks),
        "checks": checks,
    }

def evaluate_bilan_criteria(ecart_tr_com_pct, var_veh_com_pct, bypass_gain_pts, vkm_q_cur, vkm_q_ref, ecart_q_pct,
                            ecart_int_pct, ecart_loc_pct, ecart_sort_pct):
    """Évalue les 3 critères stricts et non dilués de réussite d'un scénario (identiques en Python et en JS)."""
    ok_tr = (
        float(ecart_tr_com_pct) >= BILAN_MIN_TR_PEN_PCT
        or float(var_veh_com_pct) <= -BILAN_MIN_VEH_COM_DROP_PCT
        or float(bypass_gain_pts) >= BILAN_MIN_BYPASS_GAIN_PTS
    )
    ok_q = (
        (float(vkm_q_cur) < 1.0 and float(vkm_q_ref) < 1.0)
        or float(vkm_q_cur) < 1.0
        or float(ecart_q_pct) <= -BILAN_MIN_QUARTIERS_DROP_PCT
    )
    ok_h = (
        float(ecart_int_pct) <= BILAN_MAX_INTERNE_PEN_PCT
        and float(ecart_loc_pct) <= BILAN_MAX_DESSERTE_PEN_PCT
        and float(ecart_sort_pct) <= BILAN_MAX_SORTANT_PEN_PCT
    )
    return bool(ok_tr), bool(ok_q), bool(ok_h)


def _verdict_seuil_sup(m_v, se_v, seuil, ci_z=BILAN_CI_Z):
    """Statut unilatéral d'un critère de plafond « d <= seuil » (v44 rév. 1 / v45).

    Compare la POSITION DE L'INTERVALLE DE CONFIANCE (µ ± z·SE) AU SEUIL du critère — et non à zéro :
      - « OK »    si µ + z·SE <= seuil : certain de rester sous la tolérance (ex. habitants non pénalisés,
                  même avec un effet proche de 0 %) ;
      - « NON »   si µ - z·SE  > seuil : dégradation avérée (même la borne optimiste dépasse la tolérance) ;
      - « INSIG. » si l'IC chevauche le seuil : non concluant — seul cas où augmenter --graines (donc réduire SE)
                  lève réellement le doute.
    """
    hw = float(ci_z) * abs(float(se_v))
    if float(m_v) + hw <= float(seuil):
        return "OK"
    if float(m_v) - hw > float(seuil):
        return "NON"
    return "INSIG."


def _verdict_seuil_inf(m_v, se_v, seuil, ci_z=BILAN_CI_Z):
    """Statut unilatéral d'un critère de gain minimal « d >= seuil », symétrique de `_verdict_seuil_sup` :
    « OK » si µ - z·SE >= seuil (gain prouvé), « NON » si µ + z·SE < seuil (gain avéré absent),
    « INSIG. » si l'IC chevauche le seuil."""
    hw = float(ci_z) * abs(float(se_v))
    if float(m_v) - hw >= float(seuil):
        return "OK"
    if float(m_v) + hw < float(seuil):
        return "NON"
    return "INSIG."


def evaluate_bilan_verdicts(ecart_tr_com_pct, var_veh_com_pct, bypass_gain_pts, vkm_q_cur, vkm_q_ref, ecart_q_pct,
                            ecart_int_pct, ecart_loc_pct, ecart_sort_pct, stats=None):
    """Verdicts du bilan strict fondés sur la position de l'IC par rapport aux SEUILS (v44 rév. 1).

    Renvoie (verdict_transit, verdict_quartiers, verdict_habitants, verdict_global) avec, par critère :
      - « OK »    : seuil respecté avec confiance (tout l'IC est du bon côté du seuil) ;
      - « NON »   : seuil manqué avec confiance (dégradation avérée, ou gain prouvé absent) ;
      - « INSIG. »: l'IC chevauche le seuil -> non concluant (augmenter --graines réduit SE et lève le doute).

    Conditions individuelles identiques à `evaluate_bilan_criteria` (transit : OU entre transit intra réduit /
    véh. ville en baisse / contournement en hausse ; quartiers : baisse des km cumulés ; habitants : ET entre
    interne, desserte locale et sortants). Rév. 1 : le test porte sur le SEUIL de chaque critère (test unilatéral
    de non-infériorité), pas sur zéro — un scénario qui préserve les habitants (ex. +0,1 % ± 0,4 % contre un
    plafond « interne <= +1,5 % ») redevient OK au lieu d'être bloqué à INSIG., tandis qu'un effet réellement
    nul sur un critère exigeant un gain (ex. quartiers ~0 % contre « <= -15 % ») reste un NON honnête.

    `stats` : dict optionnel {"tr_com", "vcom", "byp", "q", "int", "loc", "sort"} -> (moyenne, erreur-type)
    issus des réplicats multi-graines. Absent ou None -> comportement v42/v43 (OK / NON sur les moyennes,
    sans test statistique).
    """

    if stats is None:
        ok_tr, ok_q, ok_h = evaluate_bilan_criteria(
            ecart_tr_com_pct, var_veh_com_pct, bypass_gain_pts, vkm_q_cur, vkm_q_ref,
            ecart_q_pct, ecart_int_pct, ecart_loc_pct, ecart_sort_pct,
        )
        v_tr = "OK" if ok_tr else "NON"
        v_q = "OK" if ok_q else "NON"
        v_h = "OK" if ok_h else "NON"
        v_glob = "OK" if (ok_tr and ok_q and ok_h) else "NON"
        return v_tr, v_q, v_h, v_glob

    def _m(k):
        return float(stats.get(k, (0.0, 0.0))[0])

    def _se(k):
        return abs(float(stats.get(k, (0.0, 0.0))[1]))

    # Transit : OU logique entre 3 leviers — OK dès qu'un levier est prouvé atteint,
    # INSIG. si aucun levier prouvé mais au moins un IC chevauchant son seuil, NON sinon.
    tr_levers = (
        _verdict_seuil_inf(_m("tr_com"), _se("tr_com"), BILAN_MIN_TR_PEN_PCT),
        _verdict_seuil_sup(_m("vcom"), _se("vcom"), -BILAN_MIN_VEH_COM_DROP_PCT),
        _verdict_seuil_inf(_m("byp"), _se("byp"), BILAN_MIN_BYPASS_GAIN_PTS),
    )
    v_tr = "OK" if "OK" in tr_levers else ("INSIG." if "INSIG." in tr_levers else "NON")

    # Quartiers : volume résiduel quasi nul (< 1,0 km cumulé/h avec confiance si "vkm_q" est fourni dans stats)
    # sinon test unilatéral de l'écart de km cumulés/h sur voirie locale contre « <= -15 % ».
    low_vkm_ok = (
        (_verdict_seuil_sup(_m("vkm_q"), _se("vkm_q"), 1.0) == "OK")
        if "vkm_q" in stats else (float(vkm_q_cur) < 1.0)
    )
    if low_vkm_ok:
        v_q = "OK"
    else:
        v_q = _verdict_seuil_sup(_m("q"), _se("q"), -BILAN_MIN_QUARTIERS_DROP_PCT)

    # Habitants : ET logique — une seule dégradation prouvée suffit à prononcer NON ;
    # un effet proche de 0 sous le plafond (habitants préservés) est un OK, pas un INSIG.
    hab_levers = (
        _verdict_seuil_sup(_m("int"), _se("int"), BILAN_MAX_INTERNE_PEN_PCT),
        _verdict_seuil_sup(_m("loc"), _se("loc"), BILAN_MAX_DESSERTE_PEN_PCT),
        _verdict_seuil_sup(_m("sort"), _se("sort"), BILAN_MAX_SORTANT_PEN_PCT),
    )
    v_h = "NON" if "NON" in hab_levers else ("INSIG." if "INSIG." in hab_levers else "OK")

    if "NON" in (v_tr, v_q, v_h):
        v_glob = "NON"
    elif "INSIG." in (v_tr, v_q, v_h):
        v_glob = "INSIG."
    else:
        v_glob = "OK"
    return v_tr, v_q, v_h, v_glob


def _parity_selftest(G0, G_full, inside, pairs_by_cat, demand_scale_h, rep_info=None, pair_l15_aff=None, pair_rep_aff=None, G2=None, rep_dt_bus_rel=None):
    """Compare le moteur scipy et le moteur networkx d'origine sur S0 (et S2 si fourni) avec la topologie exacte."""
    global FAST_PATHS
    keep = FAST_PATHS
    graphs_to_test = [("S0 (état actuel)", G0, 0)]
    if G2 is not None:
        graphs_to_test.append(("S2 (filtres modaux)", G2, 2))

    dist_t = compute_pairs_od_distances(G_full, pairs_by_cat)
    for g_label, G_t, sc_t in graphs_to_test:
        edp_t = compute_pairs_edp_factors(
            G_full, pairs_by_cat, sc_t, rep_ow=REPUBLIQUE_SENS_UNIQUE,
            lam_by_cat=(EDP_LAMBDA_SC.get(sc_t) if EDP_LAMBDA_SC else None),
            pair_rep_aff=pair_rep_aff, pair_dist_m=dist_t,
        )
        res = {}
        for label, flag in (("networkx", False), ("scipy", True)):
            FAST_PATHS = flag
            t0 = time.time()
            ev_x = evaluate(
                G_t, pairs_by_cat, peak_hour=True, G_route=G_full, inside_nodes=inside,
                modal_shift_by_cat={}, flow_shares=FLOW_SHARES,
                hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=pair_l15_aff,
                republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
                rep_info=rep_info, pair_rep_aff=pair_rep_aff,
                pair_edp_pull=edp_t, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=0.0,
            )
            res[label] = (ev_x, time.time() - t0)
        (a, ta), (b, tb) = res["networkx"], res["scipy"]
        print(f"\n=== AUTOTEST DE PARITÉ : moteur scipy vs networkx ({g_label}, heure de pointe) ===")
        worst = 0.0
        for key in ("transit_pur", "transit_commune", "echange_sortant", "echange_entrant", "interne",
                    "all_weighted", "veh_commune_h", "in_maille_transit", "transit_quartiers_vkm", "mean_rho_transit"):
            if key not in a or key not in b:
                continue
            va, vb = float(a[key]), float(b[key])
            rel = 100.0 * abs(vb - va) / max(1e-9, abs(va)) if max(abs(va), abs(vb)) > 1e-6 else 0.0
            worst = max(worst, rel)
            print(f"  {key:26s} networkx={va:10.3f}  scipy={vb:10.3f}  écart={rel:5.2f} %")
        print(f"  durée : networkx {ta:.2f} s | scipy {tb:.2f} s | accélération x{ta / max(1e-9, tb):.1f}")
        print(f"  Verdict : {'PARITÉ EXACTE OK' if worst < 0.5 else ('PARITÉ OK' if worst < 1.5 else 'ÉCART > 1,5 %')} (écart max {worst:.2f} %)")
    FAST_PATHS = keep


def main(argv=None):
    global N_FILTERS, SEED, FLOW_SHARES, TRANSIT_EQUIV_UNITS, N_PAIRS_PER_CAT, LOCAL_ALL_PURPOSES_MULT, LOCAL_REF_EQUIV_UNITS, INSEE_LOCAL_SPLIT, CAPILLARY_IRRIGATION_SHARE, LOCAL_STRUCT_BONUS
    global HIERARCHY_REDIRECTION_WEIGHT, BPR_ITERS, INTERSECTION_DELAY_FACTOR
    global OFFPEAK_ITERS, S2_WAVES, TRANSIT_REQUIRE_CROSSING, LIGNE_15_ACTIVE
    global LOCAL_PROTECT, LOCAL_MAX_SHARE, REPUBLIQUE_SENS_UNIQUE, REPUBLIQUE_PARVIS_MAIRIE, FAST_PATHS, WARDROP_MODE, LOCAL_FIXED_DEMAND, EXCLUDE_MOTORWAY_FROM_COMMUNE, PEAK_PERIOD_MODE
    global MS_CAP_K, L15_GT_REL_GAIN, EVAP_CAIRNS_RATE, THETA_EDP, EDPM_W_TROTT, USE_MOBPRO_OD, USE_IRIS_OD, USE_TURN_RESTRICTIONS

    ap = argparse.ArgumentParser(description="Étude de circulation à Aubervilliers (4 scénarios, socle fixe INSEE RP2023)")
    ap.add_argument("--unites-transit", type=float, default=None,
                    help="v49 : force le volume d'unités de transit extérieur face aux 20,0 unités locales INSEE (défaut: auto-calibré sur RD 20 = 11 900 véh/j)")
    ap.add_argument("--part-transit", type=float, default=None,
                    help="compatibilité CLI : convertit une part p en unités U_tr = 20*p/(1-p) sans altérer le socle local INSEE")
    ap.add_argument("--poids-hierarchie", type=float, default=HIERARCHY_REDIRECTION_WEIGHT,
                    help="poids de priorisation vers les axes structurants lors de la redirection (défaut: 0.22)")
    ap.add_argument("--penalite-carrefours", type=float, default=INTERSECTION_DELAY_FACTOR,
                    help="facteur de pénalité aux feux tricolores et carrefours (défaut: 1.0, 0 pour désactiver)")
    ap.add_argument("--iters-bpr", type=int, default=BPR_ITERS,
                    help="nb d'itérations MSA pour l'équilibre de congestion en pointe (défaut: 10)")
    ap.add_argument("--iters-hors-pointe", type=int, default=OFFPEAK_ITERS,
                    help="nb d'itérations MSA hors pointe (défaut: 6)")
    ap.add_argument("--vagues-s2", type=int, default=S2_WAVES,
                    help="S2 : nb de vagues de pose des filtres (transit recalculé entre deux vagues, défaut: 4)")
    ap.add_argument("--transit-tous", action="store_true",
                    help="transit pur : ne pas filtrer les paires qui traversent réellement Aubervilliers en S0")
    ap.add_argument("--ligne-15", action="store_true",
                    help="active par défaut le Métro Ligne 15 (report Est-Ouest banlieue-à-banlieue, délestage Landy & portes)")
    ap.add_argument("--republique-sens-unique", action="store_true",
                    help="active le projet RD 20 Av. de la République (auto sens unique Mairie->4C + voie BUS à contre-sens + piste vélo 2 sens)")
    ap.add_argument("--republique-parvis-mairie", action="store_true",
                    help="variante étude de pôle M15 : piétonnise aussi le barreau devant la Mairie (report via rue Ferragus)")
    ap.add_argument("--echelle-demande", type=float, default=None,
                    help="échelle horaire de demande par unité de flux (défaut: auto via comptages ou 72.0)")
    ap.add_argument("--paires-par-cat", type=int, default=N_PAIRS_PER_CAT,
                    help="nb de paires OD échantillonnées par catégorie de flux (défaut: 100)")
    ap.add_argument("--protection-locale", type=float, default=LOCAL_PROTECT,
                    help="poids de la desserte des habitants dans le choix des mesures (défaut: 1.0 ; 2.0 = plus protecteur)")
    ap.add_argument("--part-max-habitants", type=float, default=LOCAL_MAX_SHARE,
                    help="une rue utilisée par plus de cette part des trajets d'habitants n'est jamais modifiée (défaut: 0.16)")
    ap.add_argument("--k-captation", type=float, default=MS_CAP_K,
                    help="v46 : décroissance exponentielle de la captation selon le gain de temps relatif cap_eff = cap_max*(1-exp(-k*dt)) (défaut: 4.0, calage fourchette Cerema)")
    ap.add_argument("--l15-gt-gain", type=float, default=L15_GT_REL_GAIN,
                    help="v46 : gain de temps généralisé relatif auto->M15 pour une paire parfaitement affine (défaut: 0.30, temps officiels SGP)")
    ap.add_argument("--evaporation-cairns", type=float, default=EVAP_CAIRNS_RATE,
                    help="v46 : fraction du trafic affecté qui disparaît après réduction de capacité, fourchette Cairns 2002 = 10-25 %% (défaut: 0.175)")
    ap.add_argument("--theta-edp", type=float, default=THETA_EDP,
                    help="v47 : dispersion du logit EDP vélo/trottinette (1/min, défaut: 0.80)")
    ap.add_argument("--part-trottinette", type=float, default=EDPM_W_TROTT,
                    help="v47 : part de la trottinette dans la flotte EDP active (défaut: 0.45)")
    ap.add_argument("--niveau-velo", choices=list(NIVEAUX_VELO), default=NIVEAU_VELO,
                    help="v58 : niveau de report vers le vélo des résultats principaux (S2 interne : prudent 6 %%, central 10 %%, optimiste 14 %%)")
    ap.add_argument("--filtres", type=int, default=N_FILTERS, help="nb de filtres modaux")
    ap.add_argument("--recalculer-plan", action="store_true", help="v61 : recalcule plan_quartiers_61.json (réseau seul, sans trafic), puis s'arrête")
    ap.add_argument("--graine", type=int, default=SEED, help="graine aléatoire principale (conception S1..S3 & carte)")
    ap.add_argument("--graines", type=int, default=None,
                    help=f"nb de réplicats OD indépendants pour estimer moyenne ± écart-type et filtrer le bruit (défaut d'office: {N_SEEDS_DEFAULT})")
    ap.add_argument("--rapide", action="store_true",
                    help="mode rapide mono-graine (désactive les 5 graines et le faisceau de sensibilité par défaut)")
    ap.add_argument("--sensibilite", action="store_true",
                    help="v51 : exécute la grille factorielle complète de sensibilité (27 configurations transit x local x pointe)")
    ap.add_argument("--mult-local-tous-motifs", type=float, default=LOCAL_ALL_PURPOSES_MULT,
                    help=f"v51 : multiplicateur tous-motifs sur le socle navettes INSEE (défaut: {LOCAL_ALL_PURPOSES_MULT}, 1.0 = navettes seules)")
    ap.add_argument("--sans-mobpro", action="store_true",
                    help="v55 : désactive l'orientation directionnelle des portes d'échange par INSEE MOBPRO RP2023 (SRC-24)")
    ap.add_argument("--sans-flux-regionaux", action="store_true",
                    help="v57 : revient au transit synthétique de la v56 au lieu des flux INSEE / Roissy")
    ap.add_argument("--avec-travaux", action="store_true",
                    help="v57 : garde fermées les rues en chantier pour la ligne 15 (état de fin 2025 dans OpenStreetMap)")
    ap.add_argument("--part-gps", type=float, default=GUIDED_SHARE,
                    help="v57 : part du transit guidée par GPS au plus court en temps (hypothèse, défaut: %(default)s)")
    ap.add_argument("--detour-max", type=float, default=DETOUR_MAX_RATIO,
                    help="v57 : rapport de temps maximal pour qu'un flux soit captable par la commune (défaut: %(default)s)")
    ap.add_argument("--sans-iris", action="store_true",
                    help="v55 : désactive la pondération infra-communale IRIS & carreaux INSEE 200 m (SRC-25)")
    ap.add_argument("--sans-restrictions-virages", action="store_true",
                    help="v55 : désactive les interdictions et obligations de tourner OpenStreetMap (SRC-26)")
    ap.add_argument("--part-irrigation-capillaire", type=float, default=CAPILLARY_IRRIGATION_SHARE,
                    help=f"v54 : part du flux interne portée par le maillage capillaire couvrant 100 %% des rues (défaut: {CAPILLARY_IRRIGATION_SHARE} ; 0 = désactivé)")
    ap.add_argument("--spatialisation-locale", type=float, default=LOCAL_STRUCT_BONUS,
                    help=f"v52 : bonus de spatialisation du socle local vers les axes structurants (défaut: {LOCAL_STRUCT_BONUS} ; 0 = tirage uniforme v49-v51)")
    ap.add_argument("--rd20-en-validation", action="store_true",
                    help="v51 : place le comptage RD 20 (11 900 véh/j) dans le jeu hold-out hors calage pour tester l'a priori sans circularité")
    ap.add_argument("--refresh-comptages", action="store_true",
                    help="v51 : force le rafraîchissement réseau des comptages publics OpenData CD93 / Paris")
    ap.add_argument("--socle-local-fixe", action="store_true", default=True,
                    help="compatibilité CLI : le socle local INSEE RP2023 est désormais verrouillé en permanence (v49)")
    ap.add_argument("--periode-pointe", choices=["peak", "hpm", "hps"], default=PEAK_PERIOD_MODE,
                    help="régime d'heure de pointe évalué : peak (symétrique, défaut), hpm (matin vers Paris/emplois) ou hps (soir retours)")
    ap.add_argument("--inclure-a86-commune", action="store_true",
                    help="inclut l'autoroute A86 et les effleurements < 200 m dans vehicules_commune_h")
    ap.add_argument("--wardrop", choices=["symetrique", "transit", "off"], default=WARDROP_MODE,
                    help="mode d'amortissement élastique de Wardrop : symetrique (4 flux, défaut), transit (v34-v37) ou off")
    ap.add_argument("--sans-wardrop", action="store_true",
                    help="raccourci équivalent à --wardrop off (désactive l'amortissement de Wardrop pour comparer)")
    ap.add_argument("--annees", default=f"{ANNEES[0]}-{ANNEES[1]}", help="période des accidents, ex. 2017-2025")
    ap.add_argument("--sans-accidents", action="store_true", help="ne pas charger les accidents")
    ap.add_argument("--chemins-nx", action="store_true", help="moteur de plus courts chemins networkx d'origine (plus lent)")
    ap.add_argument("--autotest-parite", action="store_true",
                    help="compare les moteurs scipy et networkx sur S0 (écarts + durée) puis s'arrête")
    ap.add_argument("--tirages", default=None, metavar="0-16", help="v65 : écrit seulement les tirages de trajets demandés (od_N.json, et meta.json avec le tirage 0), puis s'arrête")
    ap.add_argument("--dossier-tirages", default="tirages", help="v65 : dossier de sortie de --tirages")
    ap.add_argument("--coeurs", type=int, default=COEURS, help="v65 : nb de coeurs utilisés (défaut : tous, 8 au plus) ; sans effet sur les résultats")
    ap.add_argument("--refresh", action="store_true", help="retélécharger le réseau OSM")
    ap.add_argument("--refresh-accidents", action="store_true", help="retélécharger les accidents BAAC")
    a = ap.parse_args(argv)
    set_niveau_velo(a.niveau_velo)
    FAST_PATHS = not a.chemins_nx
    globals()["COEURS"] = max(1, int(a.coeurs))

    N_FILTERS, SEED, N_PAIRS_PER_CAT = (
        a.filtres, a.graine, max(10, a.paires_par_cat)
    )
    HIERARCHY_REDIRECTION_WEIGHT = max(0.0, float(a.poids_hierarchie))
    INTERSECTION_DELAY_FACTOR = max(0.0, float(a.penalite_carrefours))
    BPR_ITERS = max(1, int(a.iters_bpr))
    OFFPEAK_ITERS = max(1, int(a.iters_hors_pointe))
    S2_WAVES = max(1, int(a.vagues_s2))
    TRANSIT_REQUIRE_CROSSING = not a.transit_tous
    LIGNE_15_ACTIVE = bool(a.ligne_15)
    REPUBLIQUE_PARVIS_MAIRIE = bool(a.republique_parvis_mairie)
    REPUBLIQUE_SENS_UNIQUE = bool(a.republique_sens_unique or REPUBLIQUE_PARVIS_MAIRIE)
    LOCAL_PROTECT = max(0.0, float(a.protection_locale))
    LOCAL_MAX_SHARE = max(0.01, float(a.part_max_habitants))
    MS_CAP_K = max(0.5, float(a.k_captation))
    THETA_EDP = max(0.05, float(a.theta_edp))
    EDPM_W_TROTT = min(0.9, max(0.0, float(a.part_trottinette)))
    L15_GT_REL_GAIN = min(0.80, max(0.0, float(a.l15_gt_gain)))
    EVAP_CAIRNS_RATE = min(0.40, max(0.0, float(a.evaporation_cairns)))
    WARDROP_MODE = "off" if a.sans_wardrop else str(a.wardrop)
    n_seeds = max(1, int(a.graines)) if a.graines is not None else (1 if a.rapide else N_SEEDS_DEFAULT)
    LOCAL_FIXED_DEMAND = True
    LOCAL_ALL_PURPOSES_MULT = max(0.80, float(a.mult_local_tous_motifs))
    LOCAL_STRUCT_BONUS = max(0.0, float(a.spatialisation_locale))
    CAPILLARY_IRRIGATION_SHARE = min(0.85, max(0.0, float(a.part_irrigation_capillaire)))
    CAPILLARY_CACHE.clear()
    USE_MOBPRO_OD = not bool(a.sans_mobpro)
    USE_IRIS_OD = not bool(a.sans_iris)
    globals()['USE_FLUX_REGIONAUX'] = not bool(a.sans_flux_regionaux)
    globals()['GUIDED_SHARE'] = min(1.0, max(0.0, float(a.part_gps)))
    globals()['DETOUR_MAX_RATIO'] = max(1.0, float(a.detour_max))
    USE_TURN_RESTRICTIONS = not bool(a.sans_restrictions_virages)
    LOCAL_REF_EQUIV_UNITS, INSEE_LOCAL_SPLIT = compute_local_base_profile(LOCAL_ALL_PURPOSES_MULT)
    PEAK_PERIOD_MODE = str(a.periode_pointe)
    EXCLUDE_MOTORWAY_FROM_COMMUNE = not bool(a.inclure_a86_commune)

    cli_transit_units_override = None
    if a.unites_transit is not None:
        cli_transit_units_override = max(5.0, float(a.unites_transit))
    elif a.part_transit is not None:
        p_tr_cli = min(0.95, max(0.05, float(a.part_transit)))
        cli_transit_units_override = round(LOCAL_REF_EQUIV_UNITS * (p_tr_cli / max(1e-6, 1.0 - p_tr_cli)), 2)

    TRANSIT_EQUIV_UNITS = cli_transit_units_override if cli_transit_units_override is not None else TRANSIT_EQUIV_UNITS_PRIOR
    FLOW_SHARES = build_shares_from_units(TRANSIT_EQUIV_UNITS)

    y0, y1 = (int(x) for x in a.annees.split("-"))
    random.seed(SEED)
    np.random.seed(SEED)

    G_full, poly, pois = load_graph(a.refresh)
    G_full = appliquer_corrections_rues(G_full)
    for _c in csv.DictReader(open(os.path.join(HERE, "rues_fermees.csv"), encoding="utf-8-sig"), delimiter=";"):   # v71 : rues fermées depuis le relevé OpenStreetMap
        _n = 0
        for _u, _v in ((int(_c["u"]), int(_c["v"])), (int(_c["v"]), int(_c["u"]))):
            while G_full.has_edge(_u, _v):
                G_full.remove_edge(_u, _v)
                _n += 1
        print(f"Rue fermée aux voitures : {_c['rue']} ({_n} sens retiré(s))")
        assert _n, "rues_fermees.csv : tronçon introuvable, " + _c["rue"]
    globals()['ETAT_AVANT_TRAVAUX'] = not bool(a.avec_travaux)
    if ETAT_AVANT_TRAVAUX:
        n_rt = reouvrir_rues_travaux(G_full)
        if n_rt:
            print(f"État de référence avant travaux de la ligne 15 : {n_rt} brins rouverts (République, Ferragus).")
    ensure_ferragus_report_edges(G_full)
    annoter_bus_61(G_full)   # v61
    n_sig_rec = recover_osm_traffic_signals(G_full, poly, refresh=a.refresh)
    if n_sig_rec:
        print(f"Feux tricolores OSM rattachés (<=28 m) : {n_sig_rec} carrefour(s) supplémentaire(s)")
    turn_bans_meta = fetch_and_attach_osm_turn_restrictions(G_full, poly, refresh=a.refresh)
    TURN_BANS_STATS.clear()
    TURN_BANS_STATS.update(turn_bans_meta)
    MOBPRO_STATE.clear()
    if USE_MOBPRO_OD:
        MOBPRO_STATE.update(fetch_insee_mobpro_93001(HERE, refresh=a.refresh))
    else:
        MOBPRO_STATE.update({"ok": False, "status": "desactive_cli"})
    IRIS_GRID_STATE.clear()
    if USE_IRIS_OD:
        IRIS_GRID_STATE.update(fetch_iris_and_grid200_93001(HERE, refresh=a.refresh))
    else:
        IRIS_GRID_STATE.update({"ok": False, "status": "desactive_cli", "n_iris": 0, "n_grid200": 0})
    apply_intersection_delays(G_full, factor=INTERSECTION_DELAY_FACTOR)
    for _u, _v, _k, _d in G_full.edges(keys=True, data=True):   # v62 : axes régionaux ajoutés, feu de 8 s tous les 300 m (hypothèse)
        if _d.get("regionale"):
            _t = main_type(_d)
            _d["junction_delay"] = 0.0 if _t in ("motorway", "trunk") or "_link" in str(_d.get("highway")) else round(8.0 * float(_d["length"]) / 300.0, 2)
            _d["travel_time"] = float(_d["length"]) / (max(5.0, float(_d["speed_kph"])) / 3.6) + float(_d["length"]) * lenteur(_d) + _d["junction_delay"]
    poser_feux_73(G_full)
    G_base, inside = split_inside(G_full, poly)

    borders = compute_borders(G_full, inside, poly)
    stations = load_stations(G_full, poly, refresh=bool(a.refresh or a.refresh_comptages))
    qualifier_frontieres(borders, stations, G_full)
    counts_path = COMPTAGES_CSV
    if not os.path.exists(counts_path):
        reference_path = os.path.join(HERE, "portes_frontieres_reference.csv")
        if os.path.exists(reference_path):
            counts_path = reference_path
    n_mes = apply_measured_counts(borders, counts_path)
    if n_mes == 0 and os.path.exists(counts_path):
        print(f"Frontières : {os.path.basename(counts_path)} lu, mais aucun champ entrant_vpj/sortant_vpj observé ; les *_estime_vpj restent des estimations et l'échelle nominale est conservée.")
    export_borders(borders)
    cal_info = {"n_dir_obs": 0, "ratio_obs_est": 1.0, "coverage_pct": 0.0, "weight_cov": 0.0}
    if a.echelle_demande is not None:
        demand_scale_h = max(1.0, float(a.echelle_demande))
    elif n_mes > 0:
        demand_scale_h, cal_info = calibrate_demand_scale(borders, default_scale=DEMAND_SCALE_H_DEFAULT)
        print(
            f"Calibration frontières : {cal_info['n_dir_obs']} sens mesuré(s) sur {n_mes} porte(s) "
            f"(ratio observé/estimé = {cal_info['ratio_obs_est']:.2f}, couverture = {cal_info['coverage_pct']:.1f} %, "
            f"poids = {cal_info['weight_cov']:.2f}) -> échelle horaire = {demand_scale_h:.2f} (vs {DEMAND_SCALE_H_DEFAULT:.1f} nominal)"
        )
    else:
        demand_scale_h = DEMAND_SCALE_H_DEFAULT

    manual_rules = load_manual_rules(MANUELS_CSV)
    # v54 : S0 demeure strictement l'état actuel non modifié (G0 = G_base.copy()) afin que amenagements_manuels.csv
    # soit toujours comparé au véritable état actuel S0 (en CSV comme sur la carte HTML), sans écraser sa référence !
    G0 = G_base.copy()
    G_manual, manual_applied = apply_manual_rules(G_base, manual_rules)
    for m_item in manual_applied:
        print(f"Manuel (comparé à S0) [{m_item['action']}] '{m_item['rue']}' ({m_item['direction']}) -> {m_item['status']}")

    _, edge_block, blocks_info = compute_superblocks(G0, G_full=G_full, poly=poly)
    sb_areas = [b["area_ha"] for b in blocks_info.values() if b.get("area_ha", 0) > 0]
    sb_span_txt = (
        f" (Est du Canal : {sum(sb_areas):.0f} ha, moy. {np.mean(sb_areas):.1f} ha/maille, min {min(sb_areas):.1f} - max {max(sb_areas):.1f} ha)"
        if sb_areas else ""
    )
    print(f"Réseau interne : {G0.number_of_nodes()} nœuds, {G0.number_of_edges()} arêtes, {len(blocks_info)} mailles proportionnées{sb_span_txt}")


    rep_info = identify_republique_edges(G_full, G0, inside_nodes=inside)
    if a.recalculer_plan:   # v61
        import plan_quartiers_61 as pq61
        ferme61 = set(rep_info.get("forbid", ())) | set(rep_info.get("parvis", ()))
        r61 = pq61.recalculer(G_full, set(inside), poly, ferme61, BUS_LIGNES_JSON, os.path.join(HERE, "plan_quartiers_61.json"))
        print(f"Plan recalculé : {len(r61['filtres'])} filtres, {len(r61['double_sens'])} mises à double sens, {len(r61['ouvertes'])} traversée(s) restante(s)")
        return
    print(
        f"Projet RD 20 Av. de la République : {len(rep_info['keep'])} brin(s) auto Mairie->4C, "
        f"{len(rep_info['forbid'])} brin(s) voie BUS à contre-sens 4C->Mairie, "
        f"{len(rep_info['parvis'])} brin(s) parvis Mairie ({'ACTIF par défaut' if REPUBLIQUE_SENS_UNIQUE else 'activable sur la carte / --republique-sens-unique'})"
    )

    pairs_by_cat = build_pairs(G0, G_full=G_full, inside_nodes=inside, pois=pois)
    FAM_MAIN62[:] = ({k: dict(v) for k, v in FLUX_FAM_COUPLE.items()}, {k: dict(v) for k, v in ECHANGE_COM62.items()})   # v62
    pair_l15_aff = compute_pairs_l15_affinities(G_full, pairs_by_cat, poly=poly)
    pair_rep_aff = compute_pairs_rep_affinities(G_full, pairs_by_cat)
    pair_pend_cos = compute_pairs_pendular_cos(G_full, pairs_by_cat)
    # v51 : Collecte des sections de comptage (CD93 / OpenData Paris / CSV local), split Calage vs Hold-out & calage multi-points
    snapped_sections = collect_and_snap_section_counts(
        G_full, G0, poly, borders, rep_info=rep_info,
        refresh=bool(a.refresh or a.refresh_comptages), rd20_holdout=bool(a.rd20_en_validation), stations=stations,
    )
    cibles_v57 = _cibles_comptages(snapped_sections, rep_info)
    for cb in cibles_v57:
        cb["_len"] = [float(G_full[u][v][k].get("length", 50.0)) if G_full.has_edge(u, v, k) else 50.0 for (u, v, k) in cb["edges"]]

    def _ajuster_v57(p_c, aff_l, aff_r, pend, cibles, iters_o=20):
        u0 = transit_units_initial(p_c)
        def _run(wd, u_c, trk):
            return evaluate(
                G0, wd, peak_hour=True, G_route=G_full, inside_nodes=inside, modal_shift_by_cat={},
                hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h, iters_override=iters_o,
                ligne_15=False, pair_l15_aff=aff_l, republique_ow=False, republique_parvis=False, rep_info=rep_info,
                pair_rep_aff=aff_r, period_mode="peak", pair_pend_cos=pend, rep_dt_bus_rel=0.0, evap_rate=0.0,
                transit_units=u_c, track_edges=trk,
            )
        # v62 : l'ajustement porte aussi sur des trajets restés sur les voies rapides, déjà compris dans la charge de fond figée ;
        # il se fait donc toujours avec la charge totale (maximum des deux), la charge figée reprend juste après
        f_s = FOND_SOMME
        globals()["FOND_SOMME"] = False
        try:
            return ajuster_od_sur_comptages(p_c, cibles, u0, _run, PEAK_DEMAND_FACTOR * demand_scale_h)
        finally:
            globals()["FOND_SOMME"] = f_s

    odme_v57 = None
    if FLUX_STATS and cibles_v57 and cli_transit_units_override is None:
        odme_v57 = {"u0": transit_units_initial(pairs_by_cat), "loo": []}
        # Contrôle honnête : chaque axe est retiré tour à tour, puis prédit à partir des seuls autres axes
        for axe in ([] if a.tirages and not os.environ.get("V73_LOO") else sorted({cb["axe"] for cb in cibles_v57 if not cb["systra"]})):
            w_l, u_l, _ = _ajuster_v57(pairs_by_cat, pair_l15_aff, pair_rep_aff, pair_pend_cos, [cb for cb in cibles_v57 if cb["axe"] != axe])
            wd_l = WeightedPairsDict(dict(pairs_by_cat), weights=w_l, guided=pairs_by_cat.guided)
            hors = [cb for cb in cibles_v57 if cb["axe"] == axe]
            trk = {}
            for i_c, cb in enumerate(hors):
                for e_k, ln in zip(cb["edges"], cb["_len"]):
                    trk.setdefault(e_k, []).append((i_c, ln / sum(cb["_len"])))
            ev_l = evaluate(G0, wd_l, peak_hour=True, G_route=G_full, inside_nodes=inside, modal_shift_by_cat={},
                            hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h, iters_override=20,
                            rep_info=rep_info, period_mode="peak", transit_units=u_l, track_edges=trk)
            for i_c, cb in enumerate(hors):
                v_l = sum(dd.get(i_c, 0.0) for dd in ev_l["track_flow"].values()) * PEAK_DEMAND_FACTOR * demand_scale_h / K_PEAK_TO_DAILY
                odme_v57["loo"].append({"nom": cb["nom"], "axe": axe, "obs": cb["obs"], "predit": round(v_l), "ecart_pct": round(100.0 * (v_l / cb["obs"] - 1.0), 1)})
        w_f, u_f, sim_f = _ajuster_v57(pairs_by_cat, pair_l15_aff, pair_rep_aff, pair_pend_cos, cibles_v57)
        pairs_by_cat.weights.update(w_f)
        u_av = u_f
        u_f, n_ret = elaguer_transit(pairs_by_cat, u_f)
        if n_ret:
            pair_l15_aff = compute_pairs_l15_affinities(G_full, pairs_by_cat, poly=poly)
            pair_rep_aff = compute_pairs_rep_affinities(G_full, pairs_by_cat)
            pair_pend_cos = compute_pairs_pendular_cos(G_full, pairs_by_cat)
            print(f"  Élagage : {n_ret} couples restés sur les voies rapides retirés ({u_av:.1f} -> {u_f:.1f} u., {len(pairs_by_cat['transit_pur'])} couples conservés).")
        odme_v57["u"] = u_f
        odme_v57["origine"] = dict(FLUX_STATS.get("familles_rues_comptees_pct") or {})
        # volumes affichés = simulation de référence S0 (après élagage, nombre d'itérations final), et non la fin de l'ajustement
        trk = {}
        for i_c, cb in enumerate(cibles_v57):
            for e_k, ln in zip(cb["edges"], cb["_len"]):
                trk.setdefault(e_k, []).append((i_c, ln / sum(cb["_len"])))
        ev_f = evaluate(G0, pairs_by_cat, peak_hour=True, G_route=G_full, inside_nodes=inside, modal_shift_by_cat={},
                        hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h, iters_override=BPR_ITERS,
                        pair_l15_aff=pair_l15_aff, pair_rep_aff=pair_rep_aff, pair_pend_cos=pair_pend_cos,
                        rep_info=rep_info, period_mode="peak", transit_units=u_f, track_edges=trk)
        ev_fo = evaluate(G0, pairs_by_cat, peak_hour=False, G_route=G_full, inside_nodes=inside, modal_shift_by_cat={},
                         hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                         pair_l15_aff=pair_l15_aff, pair_rep_aff=pair_rep_aff, pair_pend_cos=pair_pend_cos,
                         rep_info=rep_info, period_mode="offpeak", transit_units=u_f)
        n_fond = fixer_fond_reactif(G0, G_full, [(ev_f, True), (ev_fo, False)])
        print(f"  Voies rapides et grands axes : charge de fond figée sur {n_fond} tronçons (v62), le trafic simulé s'y ajoute.")
        sim_f = [sum(dd.get(i_c, 0.0) for dd in ev_f["track_flow"].values()) * PEAK_DEMAND_FACTOR * demand_scale_h / K_PEAK_TO_DAILY
                 for i_c in range(len(cibles_v57))]
        odme_v57["fit"] = [{"nom": cb["nom"], "fiabilite": cb["fiab"], "lat": round(cb["lat"], 6), "lon": round(cb["lon"], 6), "source": cb["source"], "obs": cb["obs"], "simule": round(float(x)), "ecart_pct": round(100.0 * (float(x) / cb["obs"] - 1.0), 1)} for cb, x in zip(cibles_v57, sim_f)]
        print(f"Ajustement sur comptages (v57) : transit {odme_v57['u0']:.1f} -> {u_f:.1f} u.")
        for f_, l_ in zip(odme_v57["fit"], [next((z for z in odme_v57["loo"] if z["nom"] == f["nom"]), {"predit": 0, "ecart_pct": 0.0}) for f in odme_v57["fit"]]):
            print(f"  {f_['nom']:<44} compté {f_['obs']:>6.0f} | simulé {f_['simule']:>6} ({f_['ecart_pct']:+.0f} %) | " + (f"prédit sans cet axe {l_['predit']:>6} ({l_['ecart_pct']:+.0f} %)" if l_["predit"] else "étude Systra"))
        print(f"  Origine du transit passant par les rues comptées : {FLUX_STATS.get('familles_rues_comptees_pct')}")

    # v48 : distances OD entières partagées Python <-> JS + ancrage lambda nominal (THETA_EDP_REF, EDPM_W_TROTT_REF)
    # + bascule EDP incrémentale par sous-flottes avec confort RD 20 spatialisé par `pair_rep_aff` (SRC-20).
    pair_od_dist = compute_pairs_od_distances(G_full, pairs_by_cat)
    lam_edp_sc, tgt_edp_sc = calibrate_edp_lambdas(G_full, pairs_by_cat, pair_dist_m=pair_od_dist)
    EDP_LAMBDA_SC.clear()
    EDP_LAMBDA_SC.update(lam_edp_sc)
    EDP_LAMBDA_LEVELS.clear()
    for niv in NIVEAUX_VELO:   # v58 : un calage par niveau, transmis à la page interactive
        EDP_LAMBDA_LEVELS[niv] = (
            lam_edp_sc if niv == NIVEAU_VELO
            else calibrate_edp_lambdas(G_full, pairs_by_cat, pair_dist_m=pair_od_dist, targets=NIVEAUX_VELO[niv])[0]
        )
    EDP_TARGETS_SC.clear()
    EDP_TARGETS_SC.update(tgt_edp_sc)
    pair_edp_ref_sc = {
        sc: compute_pairs_edp_factors(
            G_full, pairs_by_cat, sc, rep_ow=False, lam_by_cat=lam_edp_sc[sc],
            pair_rep_aff=pair_rep_aff, pair_dist_m=pair_od_dist,
            w_trott=EDPM_W_TROTT_REF, theta=THETA_EDP_REF,
        )
        for sc in range(4)
    }
    EDP_REF_MEANS_SC.clear()
    EDP_REF_MEANS_SC.update({
        sc: {c_name: weighted_cat_mean(fl, pairs_by_cat, c_name) for c_name, fl in pair_edp_ref_sc[sc].items()}
        for sc in range(4)
    })
    pair_edp_by_sc = {
        sc: compute_pairs_edp_factors(
            G_full, pairs_by_cat, sc, rep_ow=False, lam_by_cat=lam_edp_sc[sc],
            pair_rep_aff=pair_rep_aff, pair_dist_m=pair_od_dist,
        )
        for sc in range(4)
    }
    PAIR_EDP_BY_SC.clear()
    PAIR_EDP_BY_SC.update(
        {
            sc: compute_pairs_edp_factors(
                G_full, pairs_by_cat, sc, rep_ow=True, lam_by_cat=lam_edp_sc[sc],
                pair_rep_aff=pair_rep_aff, pair_dist_m=pair_od_dist,
            )
            for sc in range(4)
        }
        if REPUBLIQUE_SENS_UNIQUE else pair_edp_by_sc
    )
    PAIR_EDP_BY_SC_BASE.clear()
    PAIR_EDP_BY_SC_BASE.update(pair_edp_by_sc)

    if cli_transit_units_override is not None:
        for s_it in snapped_sections:
            s_it["assigned_role"] = "validation"
        _, mp_cal = calibrate_transit_units_multipoint(
            G0, G_full, inside, pairs_by_cat, rep_info, demand_scale_h, [],
            pair_l15_aff=pair_l15_aff, pair_rep_aff=pair_rep_aff,
            pair_pend_cos=pair_pend_cos, pair_edp_s0=pair_edp_by_sc[0],
        )
        TRANSIT_EQUIV_UNITS = cli_transit_units_override
        tr_cal_mode = f"forcé en CLI ({TRANSIT_EQUIV_UNITS:.1f} u. face aux {LOCAL_REF_EQUIV_UNITS:.1f} u. locales ; toutes sections en hold-out)"
        tr_cal_short = f"forcé CLI : {TRANSIT_EQUIV_UNITS:.1f} u."
        mp_cal["n_cal"] = 0
        mp_cal["n_holdout"] = len(snapped_sections)
        mp_cal["rd20_in_cal"] = False
    elif odme_v57 is not None:
        for s_it in snapped_sections:
            s_it["_role"] = s_it["assigned_role"]
            s_it["assigned_role"] = "validation"
        _, mp_cal = calibrate_transit_units_multipoint(
            G0, G_full, inside, pairs_by_cat, rep_info, demand_scale_h, [],
            pair_l15_aff=pair_l15_aff, pair_rep_aff=pair_rep_aff,
            pair_pend_cos=pair_pend_cos, pair_edp_s0=pair_edp_by_sc[0],
        )
        for s_it in snapped_sections:
            s_it["assigned_role"] = s_it.pop("_role")
        TRANSIT_EQUIV_UNITS = round(float(odme_v57["u"]), 4)
        n_re57 = sum(1 for c in cibles_v57 if not c["systra"])
        tr_cal_mode = (f"flux INSEE / Roissy ajustés sur {n_re57} comptages réels par sens (RD 20, RN 2, RD 27) et {len(cibles_v57) - n_re57} volumes de l'étude Systra")
        tr_cal_short = f"flux INSEE ajustés sur {n_re57} comptages réels et l'étude Systra"
        mp_cal.update({"mode": tr_cal_mode, "short": tr_cal_short, "n_cal": len(cibles_v57), "n_holdout": len(odme_v57["loo"]),
                       "rd20_in_cal": True, "u_cal_wls": TRANSIT_EQUIV_UNITS, "u_raw": TRANSIT_EQUIV_UNITS})
    else:
        TRANSIT_EQUIV_UNITS, mp_cal = calibrate_transit_units_multipoint(
            G0, G_full, inside, pairs_by_cat, rep_info, demand_scale_h, snapped_sections,
            pair_l15_aff=pair_l15_aff, pair_rep_aff=pair_rep_aff,
            pair_pend_cos=pair_pend_cos, pair_edp_s0=pair_edp_by_sc[0],
        )
        if mp_cal.get("non_identifie") and mp_cal.get("u_raw") is not None:
            # v52 : le WLS linéaire bute sur les bornes -> le volume de transit n'est pas identifié par les données
            # disponibles. On revient à l'a priori documenté (TRANSIT_EQUIV_UNITS_PRIOR) et on affiche honnêtement
            # la fourchette plausible [prior ; borne haute] au lieu de présenter la butée comme une estimation.
            u_raw_cal = float(mp_cal["u_raw"])
            TRANSIT_EQUIV_UNITS = float(TRANSIT_EQUIV_UNITS_PRIOR)
            mp_cal["nominal_retenu"] = float(TRANSIT_EQUIV_UNITS)
            mp_cal["mode"] = (
                f"NON IDENTIFIÉ : extrapolation WLS brute = {u_raw_cal:.0f} u. hors bornes de calage "
                f"[{CAL_U_MIN:.0f} ; {CAL_U_MAX:.0f}] (sensibilité du réseau insuffisante vs comptage, voir "
                f"diagnostic_axe_republique.csv) ; a priori {TRANSIT_EQUIV_UNITS_PRIOR:.0f} u. retenu comme nominal, "
                f"fourchette plausible [{TRANSIT_EQUIV_UNITS_PRIOR:.0f} ; {CAL_U_MAX:.0f}] u. — lecture des niveaux "
                f"absolus et des parts conditionnelle à cette fourchette"
            )
            mp_cal["short"] = f"NON IDENTIFIÉ (butée WLS {u_raw_cal:.0f} u.) -> a priori {TRANSIT_EQUIV_UNITS_PRIOR:.0f} u."
            print(f"  [WARN] v52 : calage du transit NON IDENTIFIÉ ({mp_cal['short']}).")
        tr_cal_mode = mp_cal["mode"]
        tr_cal_short = mp_cal["short"]
    FLOW_SHARES = build_shares_from_units(TRANSIT_EQUIV_UNITS)
    print(
        f"Demande verrouillée INSEE RP2023 + tous-motifs (x{LOCAL_ALL_PURPOSES_MULT:.2f}) : socle local fixe = {LOCAL_REF_EQUIV_UNITS:.2f} u. "
        f"(~{LOCAL_REF_EQUIV_UNITS * PEAK_DEMAND_FACTOR * demand_scale_h:.0f} véh/h pointe : "
        f"{INSEE_LOCAL_SPLIT['echange_sortant']*100:.1f} % sortants / {INSEE_LOCAL_SPLIT['echange_entrant']*100:.1f} % entrants / {INSEE_LOCAL_SPLIT['interne']*100:.1f} % internes) | "
        f"transit extérieur = {TRANSIT_EQUIV_UNITS:.2f} u. ({FLOW_SHARES['transit_pur']*100:.1f} %, {tr_cal_mode})"
    )
    if SPATIALISATION_STATS and LOCAL_STRUCT_BONUS > 0:
        _sp_det = ", ".join(
            f"{c} {v.get('mean_struct_pct', 0.0):.1f} % struct./{v.get('mean_rep_axis_pct', 0.0):.1f} % axe RD20"
            for c, v in sorted(SPATIALISATION_STATS.items())
        )
        print(
            f"  [v52] Socle local spatialisé (bonus x{LOCAL_STRUCT_BONUS:.2f}, SRC-22) : part moyenne de voirie "
            f"structurante des trajets locaux tirés — {_sp_det} (total local inchangé)."
        )

    # Référence absolue : S0 actuel (sans Ligne 15 et sans projet RD 20 République)
    # v46 : calculée AVANT les scénarios — elle fournit aussi le temps bus mixte S0 pointe qui ancre le
    # Delta-t du couloir RD 20 (captation corridor pilotée par le gain de temps, SRC-19) et rat_share_s0
    # (assiette du retrait évaporatif de Cairns). Contenu identique à l'ancien bloc, position remontée.
    base_off_nol15 = evaluate(
        G0, pairs_by_cat, peak_hour=False, G_route=G_full,
        inside_nodes=inside, modal_shift_by_cat={}, flow_shares=FLOW_SHARES,
        hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
        ligne_15=False, pair_l15_aff=pair_l15_aff,
        republique_ow=False, republique_parvis=False, rep_info=rep_info, pair_rep_aff=pair_rep_aff,
        period_mode="offpeak", local_fixed=LOCAL_FIXED_DEMAND, pair_pend_cos=pair_pend_cos,
        pair_edp_pull=pair_edp_by_sc[0], rep_dt_bus_rel=0.0, evap_rate=0.0,
    )
    base_pk_nol15 = evaluate(
        G0, pairs_by_cat, peak_hour=True, G_route=G_full,
        inside_nodes=inside, modal_shift_by_cat={}, flow_shares=FLOW_SHARES,
        hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
        ligne_15=False, pair_l15_aff=pair_l15_aff,
        republique_ow=False, republique_parvis=False, rep_info=rep_info, pair_rep_aff=pair_rep_aff,
        period_mode=PEAK_PERIOD_MODE, local_fixed=LOCAL_FIXED_DEMAND, pair_pend_cos=pair_pend_cos,
        pair_edp_pull=pair_edp_by_sc[0], rep_dt_bus_rel=0.0, evap_rate=0.0,
    )
    attach_simulated_border_flows(borders, base_pk_nol15, demand_scale_h=demand_scale_h, is_peak=True)
    export_borders(borders)
    section_val_summary = evaluate_and_export_section_validation(
        VALIDATION_SECTIONS_CSV, snapped_sections, base_pk_nol15, mp_cal.get("ev_loc_only"), G_full, demand_scale_h
    )
    if odme_v57 is not None and odme_v57["loo"]:
        errs_l = [abs(z["ecart_pct"]) for z in odme_v57["loo"]]
        gehs_l = [math.sqrt(2.0 * ((z["predit"] - z["obs"]) * K_PEAK_TO_DAILY) ** 2 / max(1.0, (z["predit"] + z["obs"]) * K_PEAK_TO_DAILY)) for z in odme_v57["loo"]]
        section_val_summary.update({
            "n_holdout": len(errs_l), "holdout_mdape_pct": round(float(np.median(errs_l)), 1), "holdout_mean_geh": round(float(np.mean(gehs_l)), 2),
            "holdout_geh_ok_share": round(float(np.mean([1.0 if g <= 7.5 else 0.0 for g in gehs_l])), 3),
        })
        pd.DataFrame([{**f_, **{("predit_axe_cache" if k_ == "predit" else "ecart_axe_cache_pct"): l_[k_] for l_ in odme_v57["loo"] if l_["nom"] == f_["nom"] for k_ in ("predit", "ecart_pct")}} for f_ in odme_v57["fit"]]
                     ).to_csv(os.path.join(HERE, "ajustement_comptages_57.csv"), sep=";", index=False, encoding="utf-8-sig")
    # v52 : diagnostic structurel de l'axe RD 20 (décomposition local/transit + sensibilité mesurée)
    _rep_dirs = {"sens1": [], "sens2": []}
    for _s in snapped_sections:
        if _s.get("use_rep_axis"):
            _rep_dirs["sens1"].extend(_s.get("edges_fwd", ()))
            _rep_dirs["sens2"].extend(_s.get("edges_rev", ()))
    diag_axe = diagnostic_axe_republique(
        DIAGNOSTIC_AXE_CSV, G_full, base_pk_nol15, mp_cal.get("ev_loc_only"), _rep_dirs, demand_scale_h,
        transit_units=TRANSIT_EQUIV_UNITS, pairs_by_cat=pairs_by_cat,
    )
    print("\n=== DIAGNOSTIC AXE RÉPUBLIQUE (RD 20, v52) ===")
    print(
        f"  Coupe S0 pointe simulée axe = {diag_axe['debit_simule_vh']:.0f} véh/h 2 sens "
        f"(sens1 {diag_axe['debit_coupe_sens1_vh']:.0f} + sens2 {diag_axe['debit_coupe_sens2_vh']:.0f} ; "
        f"somme brute des {diag_axe['n_edges']} arêtes = {diag_axe['debit_somme_brute_vh']:.0f} véh/h, "
        f"non comparable à un comptage) "
        f"-> ~{diag_axe['sim_vpj']:,} véh/j, dont {diag_axe['loc_vpj']:,} locaux, vs comptage oct. 2022 = "
        f"{diag_axe['obs_vpj']:,} véh/j ({diag_axe['ecart_pct']:+.1f} %, GEH {diag_axe['geh']:.2f} ; facteur manquant "
        + (f"x{diag_axe['missing_factor']:.2f}" if diag_axe["missing_factor"] else "n/d") + ")."
    )
    print(
        f"  Sensibilité mesurée de l'axe : {diag_axe['vpj_per_unit']:.1f} véh/j par unité de transit "
        + (f"-> il faudrait ~{diag_axe['u_to_fill']:.0f} u. de transit supplémentaires pour combler l'écart "
           f"(ou l'équivalent en trafic local spatialisé)." if diag_axe["u_to_fill"] else "-> axe hors modèle.")
    )
    _cs = diag_axe.get("cat_stats", {})
    print(
        "  Paires OD dont l'itinéraire S0 emprunte l'axe (>= 5 % du trajet) : "
        + ", ".join(f"{c}={v.get('n_ge_5pct', 0)}/{v.get('n_pairs', 0)}" for c, v in sorted(_cs.items()))
        + " -> diagnostic_axe_republique.csv"
    )
    print(
        f"Sections de comptage rattachées : {section_val_summary['n_total']} "
        f"(calage={section_val_summary['n_cal']}, hold-out indépendant={section_val_summary['n_holdout']}"
        + (f", MdAPE hold-out={section_val_summary['holdout_mdape_pct']:.1f} %" if section_val_summary["holdout_mdape_pct"] is not None else ", 0 point hold-out hors calage")
        + f") -> {os.path.basename(VALIDATION_SECTIONS_CSV)}"
    )

    # v46 : Delta-t bus RD 20 = (t_mixte S0 pointe - t_couloir) / t_mixte S0 pointe, calculé une seule fois
    # (le couloir bus ne subit pas la congestion automobile : sa valeur est une propriété du projet, évaluée
    # au moment critique de la pointe et appliquée aux deux régimes horaires — hypothèse SRC-19)
    rep_forbid_set_v46 = set(rep_info.get("forbid", ()) or ())
    t_bus_mix_pk_v46 = float(base_pk_nol15.get("bus_rep_4c_mairie_s", 0.0))
    t_bus_corr_pk_v46 = rep_bus_corridor_time_s(G_full, rep_forbid_set_v46, peak_hour=True)
    rep_dt_bus_rel = (
        max(0.0, (t_bus_mix_pk_v46 - t_bus_corr_pk_v46) / max(1.0, t_bus_mix_pk_v46))
        if (rep_forbid_set_v46 and t_bus_mix_pk_v46 > 5.0) else 0.0
    )

    # Détecte les raccourcis de mailles réellement empruntés en Heure de pointe dans S0
    ev_s0_design = evaluate(
        G0, pairs_by_cat, peak_hour=True, G_route=G_full, inside_nodes=inside,
        modal_shift_by_cat={}, flow_shares=FLOW_SHARES,
        hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
        republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
        rep_info=rep_info, pair_rep_aff=pair_rep_aff,
        pair_edp_pull=(PAIR_EDP_BY_SC.get(0) or pair_edp_by_sc[0]), rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=0.0,
    )
    use0 = ev_s0_design["usage_transit_edges"]
    def _local_equiv(ev_x):
        # Part des trajets d'habitants par tronçon, exprimée dans la même unité que le transit (équivalent-trajets)
        ps = ev_x["pair_share"]
        sc_eq = float(TRANSIT_EQUIV_UNITS)
        keys = set(ps["interne"]) | set(ps["echange_sortant"]) | set(ps["echange_entrant"])
        return Counter({
            e: sc_eq * (0.6 * ps["interne"].get(e, 0.0) + 0.2 * ps["echange_sortant"].get(e, 0.0)
                        + 0.2 * ps["echange_entrant"].get(e, 0.0))
            for e in keys
        })

    local_use0 = _local_equiv(ev_s0_design)

    def _reeval_transit_use(Gx):
        ev_x = evaluate(
            Gx, pairs_by_cat, peak_hour=True, G_route=G_full, inside_nodes=inside,
            modal_shift_by_cat={}, flow_shares=FLOW_SHARES,
            hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
            iters_override=S2_REEVAL_ITERS,
            republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
            rep_info=rep_info, pair_rep_aff=pair_rep_aff,
            pair_edp_pull=(PAIR_EDP_BY_SC.get(0) or pair_edp_by_sc[0]), rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=0.0,
        )
        return ev_x["usage_transit_edges"], _local_equiv(ev_x)

    G1, oneway_edges, streets1 = scenario1(G0)   # v70 : plan choisi à part, lu dans un fichier
    if a.tirages:   # v65
        d_t, _, f_t = a.tirages.partition("-")
        os.makedirs(a.dossier_tirages, exist_ok=True)
        rang_n = {n: i for i, n in enumerate(G_full.nodes)}

        def _ecrire(nom, x):
            with open(os.path.join(a.dossier_tirages, nom), "w") as fh:
                json.dump(x, fh)

        for rep_i in range(int(d_t), int(f_t or d_t) + 1):
            u_i = TRANSIT_EQUIV_UNITS
            if rep_i == 0:
                p_i, aff_l15_i, aff_rep_i, pend_i = pairs_by_cat, pair_l15_aff, pair_rep_aff, pair_pend_cos
                FLUX_FAM_COUPLE.clear()
                FLUX_FAM_COUPLE.update(FAM_MAIN62[0])
                ECHANGE_COM62.update(FAM_MAIN62[1])
                _ecrire("meta.json", {
                    "E": {f"{rang_n[u]}_{rang_n[v]}": [
                        1 if _is_through_candidate(d) else 0, sorted(hw_types(d)), edge_block.get(frozenset((u, v)), -1), street_name(d), int(u in inside and v in inside),
                        int(is_bus_corridor(d)), float(use0.get((u, v, k), 0)), float(local_use0.get((u, v, k), 0)), k] for u, v, k, d in G0.edges(keys=True, data=True)},
                    "streets1": streets1, "oneway": [[rang_n[u], rang_n[v], s] for u, v, k, s in oneway_edges], "g0nodes": [rang_n[n] for n in G0.nodes],
                    "parallel": [[rang_n[u], rang_n[v], k] for u, v, k in G0.edges(keys=True) if k], "pi": [[rang_n[u], rang_n[v]] for u, v, k in (rep_info.get("parvis") or [])],
                    "units": TRANSIT_EQUIV_UNITS})
            else:
                p_i = build_pairs(G0, G_full=G_full, inside_nodes=inside, pois=pois, seed=SEED + 101 * rep_i, verbose=False, skip_bg_annot=True)
                for tour_i in range(2):
                    aff_l15_i = compute_pairs_l15_affinities(G_full, p_i, poly=poly)
                    aff_rep_i = compute_pairs_rep_affinities(G_full, p_i)
                    pend_i = compute_pairs_pendular_cos(G_full, p_i)
                    if tour_i:
                        break
                    w_i, u_i, _ = _ajuster_v57(p_i, aff_l15_i, aff_rep_i, pend_i, cibles_v57)
                    p_i.weights.update(w_i)
                    u_i, n_ri = elaguer_transit(p_i, u_i)
                    if not n_ri:
                        break
            com_i, (_, com_ix) = com62_paires(p_i), liste_communes62()
            bil = bilan62(G0, G_full, p_i, com_i, dict(
                peak_hour=True, G_route=G_full, inside_nodes=inside, modal_shift_by_cat={}, hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                iters_override=BPR_ITERS, pair_l15_aff=aff_l15_i, pair_rep_aff=aff_rep_i, pair_pend_cos=pend_i, rep_info=rep_info, period_mode="peak"), u_i)
            dist_i, gps_i, od_i = compute_pairs_od_distances(G_full, p_i), getattr(p_i, "guided", None) or [], {}
            for c_n in ("transit_pur", "echange_sortant", "echange_entrant", "interne"):
                w_n = get_cat_pair_weights(p_i, c_n)
                od_i[c_n] = [[rang_n[o], rang_n[d_], round(float(aff_l15_i[c_n][j]), 3), round(float(aff_rep_i[c_n][j]), 3), round(float(pend_i[c_n][j]), 3), int(dist_i[c_n][j]),
                              round(float(w_n[j]), 6), (int(gps_i[j]) if c_n == "transit_pur" and j < len(gps_i) else 0), *champs_com62(com_i[c_n][j], com_ix)] for j, (o, d_) in enumerate(p_i[c_n])]
            _ecrire(f"od_{rep_i}.json", {
                "units": u_i, "scale": demand_scale_h, "nodes": [[round(float(G_full.nodes[n]["y"]), 6), round(float(G_full.nodes[n]["x"]), 6)] for n in G_full.nodes], "od": od_i,
                "od_communes": {c_n: {str(j): [[com_ix[o], com_ix[d_], sh] for o, d_, sh in z] for j, z in enumerate(zz) if len(z) > 1} for c_n, zz in com_i.items()}, "bilan": bil})
            print(f"Tirage {rep_i} écrit.", flush=True)
        return
    G2, filters = scenario2_quartiers(G0, G_full)   # v61 : plan par quartier, indépendant du trafic simulé
    if a.autotest_parite:
        _parity_selftest(
            G0, G_full, inside, pairs_by_cat, demand_scale_h,
            rep_info=rep_info, pair_l15_aff=pair_l15_aff, pair_rep_aff=pair_rep_aff, G2=G2,
            rep_dt_bus_rel=rep_dt_bus_rel,
        )
        return
    use_after_s2, loc_after_s2 = _reeval_transit_use(G2)
    G3, n_apaise = scenario3(G2, use=use_after_s2, local_use=loc_after_s2, pois=pois, inside_nodes=inside)
    print(f"S1 : {len(streets1)} rues en sens unique anti-transit + DSC -> {streets1}")
    print(f"S2 : {len(filters)} filtres modaux posés")
    print(f"S3 : {n_apaise} tronçons ciblés limités à {APAISE_KMH} km/h")
    if LIGNE_15_ACTIVE:
        print("Option Métro Ligne 15 : ACTIVÉE par défaut (report modal Est-Ouest banlieue-à-banlieue)")

    results = [
        dict(name="S0 - État actuel", G=G0, oneway=[], filters=[], streets=[]),
        dict(name="S1 - Sens uniques + DSC vélo", G=G1, oneway=oneway_edges, filters=[], streets=streets1),
        dict(name="S2 - Filtres modaux", G=G2, oneway=[], filters=filters, streets=[]),
        dict(name="S3 - Filtres + 20 km/h", G=G3, oneway=[], filters=filters, streets=[]),
    ]

    cat_shift_mult = {
        "transit_pur": 1.00,
        "echange_entrant": 0.85,
        "echange_sortant": 0.75,
        "interne": 1.10,
    }
    # v46 : captations moyennes pondérées = cap_max * capture_factor(Delta-t) * affinité moyenne par paire
    # (plafonds = asymptotes ; publication dans le contrôle C14 vs ancre GPE, SRC-19)
    l15_cap_eff_list = [
        float(L15_MAX_CAPTURE["transit_pur"]) * capture_factor(L15_GT_REL_GAIN * float(x)) * float(x)
        for x in (pair_l15_aff.get("transit_pur") or [])
    ]
    pot_l15_tr_cap = float(np.mean(l15_cap_eff_list)) if l15_cap_eff_list else 0.0
    pot_rep_tr_cap = (
        float(REP_CORRIDOR_MAX_CAPTURE["transit_pur"]) * capture_factor(rep_dt_bus_rel) * float(np.mean(pair_rep_aff["transit_pur"]))
        if pair_rep_aff.get("transit_pur") else 0.0
    )
    mean_l15_tr_cap = pot_l15_tr_cap if LIGNE_15_ACTIVE else 0.0
    mean_rep_tr_cap = pot_rep_tr_cap if REPUBLIQUE_SENS_UNIQUE else 0.0

    def compute_exo_pulls(sc_i, rep_ow=False):
        # v47 : la bascule EDP (vélo/trottinette) n'est plus un tirage forfaitaire — elle est portée par le
        # logit de coûts généralisés par paire (pair_edp_pull, SRC-20) appliqué dans evaluate().
        # Les pulls scalaires restants se limitent au bonus navigateur des aménagements manuels (JS) ;
        # le bonus vélo RD 20 (REP_BIKE_BUS_PULL, nul en v46) devient le gain de confort K_EDP_REP_BIKE.
        # Le push de dissuasion TC reste endogène (compute_endo_pushes) et plafonné par MODAL_SHIFT_MAX.
        return {c: 0.0 for c in cat_shift_mult}

    def compute_endo_pushes(exo_ev, ref_ev, is_peak):
        # v46 : l'ancien « bonus ratrun » (MODAL_SHIFT_RATRUN_SENS = +0.05 de report modal) est supprimé :
        # l'évaporation (Cairns/Atkins/Goodwin 2002) n'est PAS un report modal, c'est un retrait de demande
        # des trajets qui disparaissent (motifs réprimés, horaires décalés, reports hors zone). Elle est
        # désormais appliquée comme tel dans solve_equilibrium_with_wardrop (assiette = trafic affecté).
        rho_diff = max(0.0, float(exo_ev["mean_rho_transit"]) - max(0.65, float(ref_ev["mean_rho_transit"])))
        pushes = {}
        for c_name, mult in cat_shift_mult.items():
            not_faster = float(exo_ev[c_name]) >= float(ref_ev[c_name]) * 0.999
            pen = max(0.0, (float(exo_ev[c_name]) / max(1.0, float(ref_ev[c_name]))) - 1.0)
            push_time = MODAL_SHIFT_ELASTICITY * max(0.0, pen - MODAL_SHIFT_THRESHOLD) * mult
            push_cong = (MODAL_SHIFT_CONG_SENS * rho_diff * mult) if (is_peak and not_faster) else 0.0
            pushes[c_name] = float(push_time + push_cong)
        return pushes

    def solve_equilibrium_with_wardrop(G_sc, sc_i, is_peak, ref_ev, p_cat=None, p_l15=None, p_rep=None, p_pend=None, p_edp=None, skip_noshift=False):
        p_cat = pairs_by_cat if p_cat is None else p_cat
        p_l15 = pair_l15_aff if p_l15 is None else p_l15
        p_rep = pair_rep_aff if p_rep is None else p_rep
        p_pend = pair_pend_cos if p_pend is None else p_pend
        p_edp = (PAIR_EDP_BY_SC.get(int(sc_i)) if PAIR_EDP_BY_SC else None) if p_edp is None else p_edp
        prd_arg = PEAK_PERIOD_MODE if is_peak else "offpeak"

        pull_exo = compute_exo_pulls(sc_i, rep_ow=REPUBLIQUE_SENS_UNIQUE)
        exo_raw = evaluate(
            G_sc, p_cat, peak_hour=is_peak, G_route=G_full,
            inside_nodes=inside, modal_shift_by_cat=pull_exo, flow_shares=FLOW_SHARES,
            hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
            ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=p_l15,
            republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
            rep_info=rep_info, pair_rep_aff=p_rep,
            period_mode=prd_arg, local_fixed=LOCAL_FIXED_DEMAND, pair_pend_cos=p_pend,
            pair_edp_pull=p_edp, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=0.0,
        )
        pen_tr = max(0.0, (float(exo_raw["transit_pur"]) / max(1.0, float(ref_ev["transit_pur"]))) - 1.0)
        # v46 : évaporation de Cairns — retrait de demande (pas un report modal) porté par le trafic affecté
        # par la perte de capacité (part du transit passant par les mailles filtrées en S0), montée en charge
        # progressive entre +15 % et +50 % d'allongement, plafonnée à EVAP_CAIRNS_RATE de l'assiette (SRC-19)
        rat_share_s0_ev = min(1.0, float(ref_ev["in_maille_transit"]) / max(25.0, float(ref_ev.get("tot_transit_steps", 25.0))))
        if pen_tr > EVAP_TRIGGER_PEN and rat_share_s0_ev > 0.05:
            evap_rate_sc = float(EVAP_CAIRNS_RATE) * rat_share_s0_ev * min(1.0, (pen_tr - EVAP_TRIGGER_PEN) / 0.35)
        else:
            evap_rate_sc = 0.0
        eff_shares = FLOW_SHARES
        exo_ev = (
            exo_raw if evap_rate_sc <= 1e-9 else evaluate(
                G_sc, p_cat, peak_hour=is_peak, G_route=G_full,
                inside_nodes=inside, modal_shift_by_cat=pull_exo, flow_shares=eff_shares,
                hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=p_l15,
                republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
                rep_info=rep_info, pair_rep_aff=p_rep,
                period_mode=prd_arg, local_fixed=True, pair_pend_cos=p_pend,
                pair_edp_pull=p_edp, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=evap_rate_sc,
            )
        )
        if sc_i == 0 and not REPUBLIQUE_SENS_UNIQUE and not LIGNE_15_ACTIVE:
            return exo_ev, pull_exo, exo_ev

        has_exo_shift = bool(
            any(v > 0.0 for v in pull_exo.values())
            or evap_rate_sc > 1e-9
            or (p_edp and any(any(x > 0.0 for x in fl) for fl in p_edp.values()))
        )
        noshift_ev = (
            exo_ev if (skip_noshift or not has_exo_shift) else evaluate(
                G_sc, p_cat, peak_hour=is_peak, G_route=G_full,
                inside_nodes=inside, modal_shift_by_cat={}, flow_shares=eff_shares,
                hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=p_l15,
                republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
                rep_info=rep_info, pair_rep_aff=p_rep,
                period_mode=prd_arg, local_fixed=LOCAL_FIXED_DEMAND, pair_pend_cos=p_pend,
                pair_edp_pull={}, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=0.0,
            )
        )

        push_endo = compute_endo_pushes(exo_ev, ref_ev, is_peak=is_peak)
        if all(v <= 0.0005 for v in push_endo.values()):
            return exo_ev, pull_exo, noshift_ev

        trial_shifts = {
            c: float(min(MODAL_SHIFT_MAX, max(0.0, pull_exo[c] + push_endo[c])))
            for c in cat_shift_mult
        }
        trial_ev = evaluate(
            G_sc, p_cat, peak_hour=is_peak, G_route=G_full,
            inside_nodes=inside, modal_shift_by_cat=trial_shifts, flow_shares=eff_shares,
            hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
            ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=p_l15,
            republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
            rep_info=rep_info, pair_rep_aff=p_rep,
            period_mode=prd_arg, local_fixed=LOCAL_FIXED_DEMAND, pair_pend_cos=p_pend,
            pair_edp_pull=p_edp, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=evap_rate_sc,
        )

        if WARDROP_MODE == "off":
            return trial_ev, trial_shifts, noshift_ev

        cats_to_damp = ("transit_pur",) if WARDROP_MODE == "transit" else ("transit_pur", "echange_sortant", "echange_entrant", "interne")
        need_reeval = False
        for c_w in cats_to_damp:
            if WARDROP_MODE == "transit" and LIGNE_15_ACTIVE:
                continue
            if push_endo[c_w] <= 0.0005:
                continue
            d_raw = float(exo_ev[c_w]) - float(ref_ev[c_w])
            d_drop = max(0.0, float(exo_ev[c_w]) - float(trial_ev[c_w]))
            alpha_c = 1.0
            if d_raw <= 0.0 and float(trial_ev[c_w]) < min(float(ref_ev[c_w]), float(exo_ev[c_w])):
                alpha_c = 0.0
            elif d_raw > 0.0 and d_drop > 0.0:
                alpha_c = d_raw / (d_raw + d_drop)
            if alpha_c < 0.92:
                trial_shifts[c_w] = float(
                    min(MODAL_SHIFT_MAX, max(0.0, pull_exo[c_w] + alpha_c * push_endo[c_w]))
                )
                need_reeval = True
        if need_reeval:
            trial_ev = evaluate(
                G_sc, p_cat, peak_hour=is_peak, G_route=G_full,
                inside_nodes=inside, modal_shift_by_cat=trial_shifts, flow_shares=eff_shares,
                hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=p_l15,
                republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
                rep_info=rep_info, pair_rep_aff=p_rep,
                period_mode=prd_arg, local_fixed=LOCAL_FIXED_DEMAND, pair_pend_cos=p_pend,
                pair_edp_pull=p_edp, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=evap_rate_sc,
            )

        return trial_ev, trial_shifts, noshift_ev

    # Référence absolue S0 calculée plus haut (v46 : remontée avant les scénarios pour ancrer
    # le Delta-t bus RD 20 et rat_share_s0) ; base_off_nol15 / base_pk_nol15 disponibles ici.

    rows = []
    peak_results = []

    for idx_sc, r in enumerate(results):
        res, off_shifts, _ = solve_equilibrium_with_wardrop(r["G"], idx_sc, is_peak=False, ref_ev=base_off_nol15)
        # v47 : le taux de report publié inclut la bascule EDP moyenne (logit) en plus du push TC et des corridors
        mean_edp_tr_off = float(np.mean((PAIR_EDP_BY_SC.get(idx_sc) or {}).get("transit_pur") or [0.0]))
        tot_off_ms = 1.0 - (1.0 - off_shifts["transit_pur"]) * (1.0 - mean_edp_tr_off) * (1.0 - mean_l15_tr_cap) * (1.0 - mean_rep_tr_cap)
        res["modal_shift_pct"] = round(100.0 * tot_off_ms, 1)
        r["res"] = res

        res_pk, pk_shifts, res_pk_noshift = solve_equilibrium_with_wardrop(r["G"], idx_sc, is_peak=True, ref_ev=base_pk_nol15)
        local_gain_s = float(res_pk_noshift["local"]) - float(res_pk["local"])
        local_gain_pct = 100.0 * (float(res_pk["local"]) / float(res_pk_noshift["local"]) - 1.0) if res_pk_noshift["local"] else 0.0
        transit_gain_s = float(res_pk_noshift["transit_pur"]) - float(res_pk["transit_pur"])

        mean_edp_tr_pk = float(np.mean((PAIR_EDP_BY_SC.get(idx_sc) or {}).get("transit_pur") or [0.0]))
        tot_pk_ms = 1.0 - (1.0 - pk_shifts["transit_pur"]) * (1.0 - mean_edp_tr_pk) * (1.0 - mean_l15_tr_cap) * (1.0 - mean_rep_tr_cap)
        res_pk["modal_shift_pct"] = round(100.0 * tot_pk_ms, 1)
        res_pk["local_raw_s"] = round(float(res_pk_noshift["local"]), 1)
        res_pk["local_gain_shift_s"] = round(local_gain_s, 1)
        res_pk["local_gain_shift_pct"] = round(local_gain_pct, 2)
        res_pk["transit_raw_s"] = round(float(res_pk_noshift["transit_pur"]), 1)
        res_pk["transit_gain_shift_s"] = round(transit_gain_s, 1)

        peak_results.append({"name": r["name"], "res_peak": res_pk})

        top5 = [f"{n} ({c:.1f})" for n, c in res["usage_names"].most_common(5)]
        top5_pk = [f"{n} ({c:.1f})" for n, c in res_pk["usage_names"].most_common(5)]

        for prd_name, cur_ev, ref_ev, raw_loc_s, g_loc_s, g_loc_pct in (
            ("hors_pointe", res, base_off_nol15, round(res["local"], 1), 0.0, 0.0),
            ("heure_de_pointe", res_pk, base_pk_nol15, res_pk["local_raw_s"], res_pk["local_gain_shift_s"], res_pk["local_gain_shift_pct"]),
        ):
            top_list = top5 if prd_name == "hors_pointe" else top5_pk
            var_veh_res_pct = round(100.0 * (cur_ev["veh_reseau_h"] / max(1.0, ref_ev["veh_reseau_h"]) - 1.0), 2)
            var_veh_com_pct = round(100.0 * (cur_ev["veh_commune_h"] / max(1.0, ref_ev["veh_commune_h"]) - 1.0), 2)
            sc_suffix = (
                (" (+ RD20 République + BUS 2 sens" + (" + parvis Mairie" if REPUBLIQUE_PARVIS_MAIRIE else "") + ")" if REPUBLIQUE_SENS_UNIQUE else "")
                + (" (+ Ligne 15)" if LIGNE_15_ACTIVE else "")
            )
            rows.append({
                "periode": prd_name,
                "regime_horaire": cur_ev.get("period_mode", prd_name),
                "socle_local_fixe": int(bool(LOCAL_FIXED_DEMAND)),
                "scenario": r["name"] + sc_suffix,
                "republique_sens_unique": int(REPUBLIQUE_SENS_UNIQUE),
                "ligne_15_active": int(LIGNE_15_ACTIVE),
                "part_transit_effective_pct": cur_ev["effective_transit_share_pct"],
                "temps_transit_pur_s": round(cur_ev["transit_pur"], 1),
                "ecart_transit_pct": round(100 * (cur_ev["transit_pur"] / ref_ev["transit_pur"] - 1), 2),
                "temps_echange_sortant_s": round(cur_ev["echange_sortant"], 1),
                "ecart_sortant_pct": round(100 * (cur_ev["echange_sortant"] / ref_ev["echange_sortant"] - 1), 2),
                "temps_echange_entrant_s": round(cur_ev["echange_entrant"], 1),
                "ecart_entrant_pct": round(100 * (cur_ev["echange_entrant"] / ref_ev["echange_entrant"] - 1), 2),
                "temps_interne_s": round(cur_ev["interne"], 1),
                "ecart_interne_pct": round(100 * (cur_ev["interne"] / ref_ev["interne"] - 1), 2),
                "niveau_report_velo": NIVEAU_VELO,
                "ecart_interne_ancienne_methode_pct": round(100 * (cur_ev["interne_restants"] / ref_ev["interne_restants"] - 1), 2),
                "trajets_internes_retires_pct": round(100 * (1.0 - cur_ev["interne_part_restante"]), 2),
                "temps_moyen_pondere_s": round(cur_ev["all_weighted"], 1),
                "ecart_pondere_pct": round(100 * (cur_ev["all_weighted"] / ref_ev["all_weighted"] - 1), 2),
                "temps_moyen_transit_s": round(cur_ev["transit"], 1),
                "ecart_transit_s": round(cur_ev["transit"] - ref_ev["transit"], 1),
                "temps_moyen_desserte_locale_s": round(cur_ev["local"], 1),
                "ecart_desserte_s": round(cur_ev["local"] - ref_ev["local"], 1),
                "ecart_desserte_pct": round(100 * (cur_ev["local"] / ref_ev["local"] - 1), 2),
                "temps_transit_commune_s": round(cur_ev["transit_commune"], 1),
                "ecart_transit_commune_pct": (
                    round(100 * (cur_ev["transit_commune"] / ref_ev["transit_commune"] - 1), 2)
                    if ref_ev["transit_commune"] > 1.0 else 0.0
                ),
                "transit_contournement_pct": cur_ev["transit_bypass_pct"],
                "vehicules_transit_detournes_h": round(
                    max(0.0, cur_ev["veh_transit_reseau_h"] * max(0.0, ref_ev["transit_cross_share"] - cur_ev["transit_cross_share"])), 1
                ),
                "transit_quartiers_km_cumules_h": round(cur_ev["transit_quartiers_vkm"], 1),
                "ecart_transit_quartiers_pct": (
                    round(100 * (cur_ev["transit_quartiers_vkm"] / ref_ev["transit_quartiers_vkm"] - 1), 2)
                    if ref_ev["transit_quartiers_vkm"] >= 0.5 else 0.0),
                "report_modal_transit_pct": cur_ev["modal_shift_pct"],
                "vehicules_reseau_h": cur_ev["veh_reseau_h"],
                "variation_vehicules_pct": var_veh_res_pct,
                "vehicules_reportes_hors_auto_pct": round(max(0.0, -var_veh_res_pct), 2),
                "vehicules_commune_h": cur_ev["veh_commune_h"],
                "vehicules_locaux_h": cur_ev.get("veh_locaux_h", 0.0),
                "km_cumules_voirie_urbaine_h": cur_ev["veh_km_urbain_h"],
                "vehicules_simultanes_urbain_est": cur_ev["stock_veh_urbain_est"],
                "vitesse_moy_urbaine_kmh": cur_ev.get("vitesse_moy_urbaine_kmh", 0.0),
                "variation_vehicules_commune_pct": var_veh_com_pct,
                "vehicules_en_moins_commune_pct": round(max(0.0, -var_veh_com_pct), 2),
                "flux_avenue_republique": cur_ev["republique_flow"],
                "temps_bus_rep_4c_mairie_s": cur_ev["bus_rep_4c_mairie_s"],
                "gain_bus_rep_4c_mairie_pct": (
                    round(100.0 * (cur_ev["bus_rep_4c_mairie_s"] / ref_ev["bus_rep_4c_mairie_s"] - 1.0), 2)
                    if ref_ev["bus_rep_4c_mairie_s"] > 5.0 else 0.0
                ),
                "flux_rue_du_landy": cur_ev["landy_flow"],
                "temps_locale_sans_report_s": raw_loc_s,
                "gain_locale_report_s": g_loc_s,
                "gain_locale_report_pct": g_loc_pct,
                "aretes_transit_hors_commune": cur_ev["outside_transit_steps"],
                "top5_axes_sollicites": " | ".join(top_list),
            })

    # v54 : si amenagements_manuels.csv contient au moins une règle active appliquée, évalue sa variation réelle face au vrai S0
    if any(int(m.get("n_edges", 0)) > 0 for m in manual_applied):
        res_m_off, m_off_sh, _ = solve_equilibrium_with_wardrop(G_manual, 0, is_peak=False, ref_ev=base_off_nol15)
        res_m_pk, m_pk_sh, res_m_pk_ns = solve_equilibrium_with_wardrop(G_manual, 0, is_peak=True, ref_ev=base_pk_nol15)
        mean_edp_tr_m = float(np.mean((PAIR_EDP_BY_SC.get(0) or {}).get("transit_pur") or [0.0]))
        res_m_off["modal_shift_pct"] = round(100.0 * (1.0 - (1.0 - m_off_sh["transit_pur"]) * (1.0 - mean_edp_tr_m) * (1.0 - mean_l15_tr_cap) * (1.0 - mean_rep_tr_cap)), 1)
        res_m_pk["modal_shift_pct"] = round(100.0 * (1.0 - (1.0 - m_pk_sh["transit_pur"]) * (1.0 - mean_edp_tr_m) * (1.0 - mean_l15_tr_cap) * (1.0 - mean_rep_tr_cap)), 1)
        for prd_m, cur_m, ref_m in (("hors_pointe", res_m_off, base_off_nol15), ("heure_de_pointe", res_m_pk, base_pk_nol15)):
            var_vr_m = round(100.0 * (cur_m["veh_reseau_h"] / max(1.0, ref_m["veh_reseau_h"]) - 1.0), 2)
            var_vc_m = round(100.0 * (cur_m["veh_commune_h"] / max(1.0, ref_m["veh_commune_h"]) - 1.0), 2)
            rows.append({
                "periode": prd_m,
                "regime_horaire": cur_m.get("period_mode", prd_m),
                "socle_local_fixe": int(bool(LOCAL_FIXED_DEMAND)),
                "scenario": "S0 + Aménagements manuels (CSV)",
                "republique_sens_unique": int(REPUBLIQUE_SENS_UNIQUE),
                "ligne_15_active": int(LIGNE_15_ACTIVE),
                "part_transit_effective_pct": cur_m["effective_transit_share_pct"],
                "temps_transit_pur_s": round(cur_m["transit_pur"], 1),
                "ecart_transit_pct": round(100 * (cur_m["transit_pur"] / ref_m["transit_pur"] - 1), 2),
                "temps_echange_sortant_s": round(cur_m["echange_sortant"], 1),
                "ecart_sortant_pct": round(100 * (cur_m["echange_sortant"] / ref_m["echange_sortant"] - 1), 2),
                "temps_echange_entrant_s": round(cur_m["echange_entrant"], 1),
                "ecart_entrant_pct": round(100 * (cur_m["echange_entrant"] / ref_m["echange_entrant"] - 1), 2),
                "temps_interne_s": round(cur_m["interne"], 1),
                "ecart_interne_pct": round(100 * (cur_m["interne"] / ref_m["interne"] - 1), 2),
                "temps_moyen_pondere_s": round(cur_m["all_weighted"], 1),
                "ecart_pondere_pct": round(100 * (cur_m["all_weighted"] / ref_m["all_weighted"] - 1), 2),
                "temps_moyen_transit_s": round(cur_m["transit"], 1),
                "ecart_transit_s": round(cur_m["transit"] - ref_m["transit"], 1),
                "temps_moyen_desserte_locale_s": round(cur_m["local"], 1),
                "ecart_desserte_s": round(cur_m["local"] - ref_m["local"], 1),
                "ecart_desserte_pct": round(100 * (cur_m["local"] / ref_m["local"] - 1), 2),
                "temps_transit_commune_s": round(cur_m["transit_commune"], 1),
                "ecart_transit_commune_pct": round(100 * (cur_m["transit_commune"] / ref_m["transit_commune"] - 1), 2) if ref_m["transit_commune"] > 1.0 else 0.0,
                "transit_contournement_pct": cur_m["transit_bypass_pct"],
                "vehicules_transit_detournes_h": round(max(0.0, cur_m["veh_transit_reseau_h"] * max(0.0, ref_m["transit_cross_share"] - cur_m["transit_cross_share"])), 1),
                "transit_quartiers_km_cumules_h": round(cur_m["transit_quartiers_vkm"], 1),
                "ecart_transit_quartiers_pct": round(100 * (cur_m["transit_quartiers_vkm"] / ref_m["transit_quartiers_vkm"] - 1), 2) if ref_m["transit_quartiers_vkm"] >= 0.5 else 0.0,
                "report_modal_transit_pct": cur_m["modal_shift_pct"],
                "vehicules_reseau_h": cur_m["veh_reseau_h"],
                "variation_vehicules_pct": var_vr_m,
                "vehicules_reportes_hors_auto_pct": round(max(0.0, -var_vr_m), 2),
                "vehicules_commune_h": cur_m["veh_commune_h"],
                "vehicules_locaux_h": cur_m.get("veh_locaux_h", 0.0),
                "km_cumules_voirie_urbaine_h": cur_m["veh_km_urbain_h"],
                "vehicules_simultanes_urbain_est": cur_m["stock_veh_urbain_est"],
                "vitesse_moy_urbaine_kmh": cur_m.get("vitesse_moy_urbaine_kmh", 0.0),
                "variation_vehicules_commune_pct": var_vc_m,
                "vehicules_en_moins_commune_pct": round(max(0.0, -var_vc_m), 2),
                "flux_avenue_republique": cur_m["republique_flow"],
                "temps_bus_rep_4c_mairie_s": cur_m["bus_rep_4c_mairie_s"],
                "gain_bus_rep_4c_mairie_pct": round(100.0 * (cur_m["bus_rep_4c_mairie_s"] / ref_m["bus_rep_4c_mairie_s"] - 1.0), 2) if ref_m["bus_rep_4c_mairie_s"] > 5.0 else 0.0,
                "flux_rue_du_landy": cur_m["landy_flow"],
                "temps_locale_sans_report_s": round(float(res_m_pk_ns["local"]) if prd_m == "heure_de_pointe" else float(cur_m["local"]), 1),
                "gain_locale_report_s": round(float(res_m_pk_ns["local"] - cur_m["local"]) if prd_m == "heure_de_pointe" else 0.0, 1),
                "gain_locale_report_pct": (
                    round(100.0 * (float(cur_m["local"]) / float(res_m_pk_ns["local"]) - 1.0), 2)
                    if (prd_m == "heure_de_pointe" and res_m_pk_ns["local"]) else 0.0
                ),
                "aretes_transit_hors_commune": cur_m["outside_transit_steps"],
                "top5_axes_sollicites": " | ".join(f"{n} ({c:.1f})" for n, c in cur_m["usage_names"].most_common(5)),
            })

    # -------------------------------------------------------------------------
    # Évaluation multi-graines active d'office (N_SEEDS_DEFAULT = 5, ou --rapide pour 1) sur les scénarios figés S0..S3
    # -------------------------------------------------------------------------
    # v58 : fourchette prudent / central / optimiste, évaluée sur les mêmes plans et les mêmes tirages
    niv_records = {(niv, prd, i): [] for niv in NIVEAUX_VELO for prd in ("off", "pk") for i in range(len(results))}
    niv_bench = {}

    def _run_niveaux(p_n, aff_l15_n, aff_rep_n, pend_n, dist_n, refs_n, evs_actif, garder_bench=False):
        for niv in NIVEAUX_VELO:
            bench = {"off": [], "pk": []}
            for idx_n, r_n in enumerate(results):
                meme = (niv == NIVEAU_VELO) or (idx_n == 0 and not REPUBLIQUE_SENS_UNIQUE)
                edp_n = None if meme else compute_pairs_edp_factors(
                    G_full, p_n, idx_n, rep_ow=REPUBLIQUE_SENS_UNIQUE, lam_by_cat=EDP_LAMBDA_LEVELS[niv][idx_n],
                    pair_rep_aff=aff_rep_n, pair_dist_m=dist_n,
                )
                for prd in ("off", "pk"):
                    ev_n = evs_actif[(prd, idx_n)] if meme else solve_equilibrium_with_wardrop(
                        r_n["G"], idx_n, is_peak=(prd == "pk"), ref_ev=refs_n[prd],
                        p_cat=p_n, p_l15=aff_l15_n, p_rep=aff_rep_n, p_pend=pend_n, p_edp=edp_n, skip_noshift=True,
                    )[0]
                    niv_records[(niv, prd, idx_n)].append(niveau_record(ev_n, refs_n[prd]))
                    bench[prd].append(
                        [round(float(ev_n[k_b]), 2) for k_b in ("transit_pur", "echange_sortant", "echange_entrant", "interne")]
                        + [round(float(ev_n[k_b]), 1) for k_b in ("veh_commune_h", "veh_km_urbain_h")]
                    )
            if garder_bench:
                niv_bench[niv] = bench

    print("\nFourchette de report vélo (prudent / central / optimiste) en cours...", flush=True)
    _run_niveaux(
        pairs_by_cat, pair_l15_aff, pair_rep_aff, pair_pend_cos, pair_od_dist, {"off": base_off_nol15, "pk": base_pk_nol15},
        {**{("off", i): r["res"] for i, r in enumerate(results)}, **{("pk", i): r["res_peak"] for i, r in enumerate(peak_results)}},
        garder_bench=True,
    )
    multiseed_summary = {"n_seeds": n_seeds, "off": {}, "pk": {}}
    if n_seeds >= 2:
        print(f"\nÉvaluation multi-graines en cours ({n_seeds} réplicats OD indépendants appariés sur les plans figés S0..S3)...")
        seed_records = {("hors_pointe", i): [] for i in range(len(results))}
        seed_records.update({("heure_de_pointe", i): [] for i in range(len(results))})

        # Réplicat #0 = graine principale déjà calculée
        for idx_sc, r in enumerate(results):
            for prd_name, cur_ev, ref_ev in (
                ("hors_pointe", r["res"], base_off_nol15),
                ("heure_de_pointe", peak_results[idx_sc]["res_peak"], base_pk_nol15),
            ):
                seed_records[(prd_name, idx_sc)].append({
                    "d_tr": 100.0 * (cur_ev["transit_pur"] / ref_ev["transit_pur"] - 1.0),
                    "d_tr_com": 100.0 * (cur_ev["transit_commune"] / ref_ev["transit_commune"] - 1.0) if ref_ev["transit_commune"] > 1.0 else 0.0,
                    "d_sort": 100.0 * (cur_ev["echange_sortant"] / ref_ev["echange_sortant"] - 1.0),
                    "d_ent": 100.0 * (cur_ev["echange_entrant"] / ref_ev["echange_entrant"] - 1.0),
                    "d_int": 100.0 * (cur_ev["interne"] / ref_ev["interne"] - 1.0),
                    "d_loc": 100.0 * (cur_ev["local"] / ref_ev["local"] - 1.0),
                    "d_vcom": 100.0 * (cur_ev["veh_commune_h"] / max(1.0, ref_ev["veh_commune_h"]) - 1.0),
                    "d_vres": 100.0 * (cur_ev["veh_reseau_h"] / max(1.0, ref_ev["veh_reseau_h"]) - 1.0),
                    "d_q": 100.0 * (cur_ev["transit_quartiers_vkm"] / ref_ev["transit_quartiers_vkm"] - 1.0) if ref_ev["transit_quartiers_vkm"] >= 0.5 else 0.0,
                    "d_byp": cur_ev["transit_bypass_pct"] - ref_ev["transit_bypass_pct"],
                    "vkm_q": cur_ev["transit_quartiers_vkm"],
                    "vkm_q_ref": ref_ev["transit_quartiers_vkm"],
                })

        for rep_i in range(1, n_seeds):
            s_i = SEED + 101 * rep_i
            p_i = build_pairs(G0, G_full=G_full, inside_nodes=inside, pois=pois, seed=s_i, verbose=False, skip_bg_annot=True)
            aff_l15_i = compute_pairs_l15_affinities(G_full, p_i, poly=poly)
            aff_rep_i = compute_pairs_rep_affinities(G_full, p_i)
            pend_i = compute_pairs_pendular_cos(G_full, p_i)
            u_main_v57 = TRANSIT_EQUIV_UNITS
            if odme_v57 is not None:
                w_i, u_i, _ = _ajuster_v57(p_i, aff_l15_i, aff_rep_i, pend_i, cibles_v57)
                p_i.weights.update(w_i)
                u_i, n_ri = elaguer_transit(p_i, u_i)
                if n_ri:
                    aff_l15_i = compute_pairs_l15_affinities(G_full, p_i, poly=poly)
                    aff_rep_i = compute_pairs_rep_affinities(G_full, p_i)
                    pend_i = compute_pairs_pendular_cos(G_full, p_i)
                TRANSIT_EQUIV_UNITS = u_i
            dist_i = compute_pairs_od_distances(G_full, p_i)
            edp_i_by_sc = {
                sc: compute_pairs_edp_factors(
                    G_full, p_i, sc, rep_ow=False, lam_by_cat=EDP_LAMBDA_SC.get(sc),
                    pair_rep_aff=aff_rep_i, pair_dist_m=dist_i,
                )
                for sc in range(4)
            }
            edp_i_by_sc_run = (
                {
                    sc: compute_pairs_edp_factors(
                        G_full, p_i, sc, rep_ow=True, lam_by_cat=EDP_LAMBDA_SC.get(sc),
                        pair_rep_aff=aff_rep_i, pair_dist_m=dist_i,
                    )
                    for sc in range(4)
                }
                if REPUBLIQUE_SENS_UNIQUE else edp_i_by_sc
            )
            ref_off_i = evaluate(
                G0, p_i, peak_hour=False, G_route=G_full,
                inside_nodes=inside, modal_shift_by_cat={}, flow_shares=FLOW_SHARES,
                hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                ligne_15=False, pair_l15_aff=aff_l15_i,
                republique_ow=False, republique_parvis=False, rep_info=rep_info, pair_rep_aff=aff_rep_i,
                period_mode="offpeak", local_fixed=LOCAL_FIXED_DEMAND, pair_pend_cos=pend_i,
                pair_edp_pull=edp_i_by_sc[0], rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=0.0,
            )
            ref_pk_i = evaluate(
                G0, p_i, peak_hour=True, G_route=G_full,
                inside_nodes=inside, modal_shift_by_cat={}, flow_shares=FLOW_SHARES,
                hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                ligne_15=False, pair_l15_aff=aff_l15_i,
                republique_ow=False, republique_parvis=False, rep_info=rep_info, pair_rep_aff=aff_rep_i,
                period_mode=PEAK_PERIOD_MODE, local_fixed=LOCAL_FIXED_DEMAND, pair_pend_cos=pend_i,
                pair_edp_pull=edp_i_by_sc[0], rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=0.0,
            )
            evs_actif_i = {}
            for idx_sc, r in enumerate(results):
                ev_off_i, _, _ = solve_equilibrium_with_wardrop(
                    r["G"], idx_sc, is_peak=False, ref_ev=ref_off_i,
                    p_cat=p_i, p_l15=aff_l15_i, p_rep=aff_rep_i, p_pend=pend_i, p_edp=edp_i_by_sc_run[idx_sc], skip_noshift=True,
                )
                ev_pk_i, _, _ = solve_equilibrium_with_wardrop(
                    r["G"], idx_sc, is_peak=True, ref_ev=ref_pk_i,
                    p_cat=p_i, p_l15=aff_l15_i, p_rep=aff_rep_i, p_pend=pend_i, p_edp=edp_i_by_sc_run[idx_sc], skip_noshift=True,
                )
                evs_actif_i[("off", idx_sc)], evs_actif_i[("pk", idx_sc)] = ev_off_i, ev_pk_i
                for prd_name, cur_ev, ref_ev in (
                    ("hors_pointe", ev_off_i, ref_off_i),
                    ("heure_de_pointe", ev_pk_i, ref_pk_i),
                ):
                    seed_records[(prd_name, idx_sc)].append({
                        "d_tr": 100.0 * (cur_ev["transit_pur"] / ref_ev["transit_pur"] - 1.0),
                        "d_tr_com": 100.0 * (cur_ev["transit_commune"] / ref_ev["transit_commune"] - 1.0) if ref_ev["transit_commune"] > 1.0 else 0.0,
                        "d_sort": 100.0 * (cur_ev["echange_sortant"] / ref_ev["echange_sortant"] - 1.0),
                        "d_ent": 100.0 * (cur_ev["echange_entrant"] / ref_ev["echange_entrant"] - 1.0),
                        "d_int": 100.0 * (cur_ev["interne"] / ref_ev["interne"] - 1.0),
                        "d_loc": 100.0 * (cur_ev["local"] / ref_ev["local"] - 1.0),
                        "d_vcom": 100.0 * (cur_ev["veh_commune_h"] / max(1.0, ref_ev["veh_commune_h"]) - 1.0),
                        "d_vres": 100.0 * (cur_ev["veh_reseau_h"] / max(1.0, ref_ev["veh_reseau_h"]) - 1.0),
                        "d_q": 100.0 * (cur_ev["transit_quartiers_vkm"] / ref_ev["transit_quartiers_vkm"] - 1.0) if ref_ev["transit_quartiers_vkm"] >= 0.5 else 0.0,
                        "d_byp": cur_ev["transit_bypass_pct"] - ref_ev["transit_bypass_pct"],
                        "vkm_q": cur_ev["transit_quartiers_vkm"],
                        "vkm_q_ref": ref_ev["transit_quartiers_vkm"],
                    })
            _run_niveaux(p_i, aff_l15_i, aff_rep_i, pend_i, dist_i, {"off": ref_off_i, "pk": ref_pk_i}, evs_actif_i)
            TRANSIT_EQUIV_UNITS = u_main_v57
            print(f"  - Réplicat #{rep_i + 1}/{n_seeds} (graine {s_i}) terminé.", flush=True)

        def _ms_stat(recs, key):
            arr = np.array([float(x[key]) for x in recs], dtype=float)
            m_v = float(np.mean(arr))
            sd_v = float(np.std(arr, ddof=1)) if len(arr) >= 2 else 0.0
            return round(m_v, 2), round(sd_v, 2)

        row_idx_ptr = 0
        for idx_sc in range(len(results)):
            for prd_name in ("hors_pointe", "heure_de_pointe"):
                recs = seed_records[(prd_name, idx_sc)]
                n_recs = max(1, len(recs))
                tr_m, tr_sd = _ms_stat(recs, "d_tr")
                trc_m, trc_sd = _ms_stat(recs, "d_tr_com")
                int_m, int_sd = _ms_stat(recs, "d_int")
                loc_m, loc_sd = _ms_stat(recs, "d_loc")
                srt_m, srt_sd = _ms_stat(recs, "d_sort")
                vc_m, vc_sd = _ms_stat(recs, "d_vcom")
                q_m, q_sd = _ms_stat(recs, "d_q")
                byp_m, byp_sd = _ms_stat(recs, "d_byp")

                # v44 rév. 1 : verdicts fondés sur la position de l'IC (µ ± 1,65·SE) PAR RAPPORT AUX SEUILS
                # (test unilatéral de non-infériorité), et non par rapport à zéro — un scénario qui préserve
                # les habitants (effet ~0 % sous un plafond) est un OK, pas un INSIG. La clé "sort" est incluse
                # (oubli de la première mouture v44 signalé par la revue croisée).
                def _se(sd_v, _n=n_recs):
                    return sd_v / math.sqrt(_n) if _n >= 2 else 0.0

                vkm_q_m, vkm_q_sd = _ms_stat(recs, "vkm_q")
                vkm_q_ref_m = float(np.mean([x["vkm_q_ref"] for x in recs]))
                stats_row = {
                    "tr_com": (trc_m, _se(trc_sd)),
                    "vcom": (vc_m, _se(vc_sd)),
                    "byp": (byp_m, _se(byp_sd)),
                    "q": (q_m, _se(q_sd)),
                    "vkm_q": (vkm_q_m, _se(vkm_q_sd)),
                    "int": (int_m, _se(int_sd)),
                    "loc": (loc_m, _se(loc_sd)),
                    "sort": (srt_m, _se(srt_sd)),
                }
                v_tr, v_q, v_h, v_glob = evaluate_bilan_verdicts(
                    trc_m, vc_m, byp_m, vkm_q_m, vkm_q_ref_m, q_m, int_m, loc_m, srt_m, stats=stats_row,
                )
                # Aligné sur le mode mono-graine : si RD 20 ou Ligne 15 est activé en CLI, S0 (+ option) est évalué vs S0 pur
                is_ref = (rows[row_idx_ptr]["scenario"] == "S0 - État actuel")
                rows[row_idx_ptr].update({
                    "nb_graines": n_seeds,
                    "mode_wardrop": WARDROP_MODE,
                    "ecart_transit_moy_graines_pct": tr_m,
                    "ecart_transit_std_graines_pct": tr_sd,
                    "ecart_transit_commune_moy_pct": trc_m,
                    "ecart_transit_commune_std_pct": trc_sd,
                    "ecart_interne_moy_graines_pct": int_m,
                    "ecart_interne_std_graines_pct": int_sd,
                    "statut_effet_interne": "reference" if is_ref else _verdict_seuil_sup(int_m, _se(int_sd), BILAN_MAX_INTERNE_PEN_PCT),
                    "ecart_desserte_moy_graines_pct": loc_m,
                    "ecart_desserte_std_graines_pct": loc_sd,
                    "ecart_sortant_moy_graines_pct": srt_m,
                    "ecart_sortant_std_graines_pct": srt_sd,
                    "var_veh_commune_moy_graines_pct": vc_m,
                    "var_veh_commune_std_graines_pct": vc_sd,
                    "ecart_quartiers_moy_graines_pct": q_m,
                    "ecart_quartiers_std_graines_pct": q_sd,
                    "statut_effet_transit_intra": "reference" if is_ref else _verdict_seuil_inf(trc_m, _se(trc_sd), BILAN_MIN_TR_PEN_PCT),
                    "statut_effet_veh_commune": "reference" if is_ref else _verdict_seuil_sup(vc_m, _se(vc_sd), -BILAN_MIN_VEH_COM_DROP_PCT),
                    "statut_effet_quartiers": "reference" if is_ref else v_q,
                    "statut_effet_desserte": "reference" if is_ref else _verdict_seuil_sup(loc_m, _se(loc_sd), BILAN_MAX_DESSERTE_PEN_PCT),
                    "statut_effet_sortant": "reference" if is_ref else _verdict_seuil_sup(srt_m, _se(srt_sd), BILAN_MAX_SORTANT_PEN_PCT),
                    "statut_effet_contournement": "reference" if is_ref else _verdict_seuil_inf(byp_m, _se(byp_sd), BILAN_MIN_BYPASS_GAIN_PTS),
                    "bilan_transit_ok": "-" if is_ref else v_tr,
                    "bilan_quartiers_ok": "-" if is_ref else v_q,
                    "bilan_habitants_ok": "-" if is_ref else v_h,
                    "bilan_global_ok": "-" if is_ref else v_glob,
                })
                multiseed_summary["pk" if prd_name == "heure_de_pointe" else "off"][idx_sc] = {
                    "int_m": int_m, "int_sd": int_sd, "int_verdict": rows[row_idx_ptr]["statut_effet_interne"],
                    "vcom_m": vc_m, "vcom_sd": vc_sd,
                    "q_m": q_m, "q_sd": q_sd,
                    "trc_m": trc_m, "trc_sd": trc_sd,
                    "v_tr": rows[row_idx_ptr]["bilan_transit_ok"],
                    "v_q": rows[row_idx_ptr]["bilan_quartiers_ok"],
                    "v_h": rows[row_idx_ptr]["bilan_habitants_ok"],
                    "v_glob": rows[row_idx_ptr]["bilan_global_ok"],
                }
                row_idx_ptr += 1

    # v58 : synthèse de la fourchette (page interactive, CSV et contrôle de cohérence avec le bloc multi-graines)
    option_active = bool(REPUBLIQUE_SENS_UNIQUE or LIGNE_15_ACTIVE)
    niveaux_velo = {
        "ordre": list(NIVEAUX_VELO), "actif": NIVEAU_VELO, "n_seeds": n_seeds,
        "libelles": {"prudent": "Prudent", "central": "Central", "optimiste": "Optimiste"},
        "cibles_interne_pct": {niv: [round(100.0 * c_sc["interne"], 1) for c_sc in tg] for niv, tg in NIVEAUX_VELO.items()},
        "cibles_echanges_pct": {niv: [round(100.0 * c_sc["echange_sortant"], 1) for c_sc in tg] for niv, tg in NIVEAUX_VELO.items()},
        "multiseed": {
            niv: {
                "n_seeds": n_seeds,
                **{prd: {i: niveau_resume(niv_records[(niv, prd, i)], i == 0 and not option_active) for i in range(len(results))} for prd in ("off", "pk")},
            } for niv in NIVEAUX_VELO
        },
        "py_bench": niv_bench,
    }
    niveaux_coherents = n_seeds < 2 or all(
        niveaux_velo["multiseed"][NIVEAU_VELO][prd][i][k_c] == multiseed_summary[prd][i][k_c]
        for prd in ("off", "pk") for i in range(len(results)) for k_c in multiseed_summary[prd][i]
    )
    pd.DataFrame([
        {
            "niveau": niv, "periode": {"off": "hors_pointe", "pk": "heure_de_pointe"}[prd], "scenario": results[i]["name"], "nb_tirages": n_seeds,
            "cible_report_interne_pct": niveaux_velo["cibles_interne_pct"][niv][i], "trajets_internes_retires_pct": s_n["report_int_m"],
            "temps_interne_pct": s_n["int_m"], "temps_interne_ecart_type": s_n["int_sd"], "temps_interne_ancienne_methode_pct": s_n["int_rest_m"],
            "temps_sortant_pct": s_n["sort_m"], "temps_desserte_pct": s_n["loc_m"], "vehicules_commune_pct": s_n["vcom_m"],
            "transit_quartiers_pct": s_n["q_m"], "transit_quartiers_ecart_type": s_n["q_sd"],
            "bilan_transit": s_n["v_tr"], "bilan_quartiers": s_n["v_q"], "bilan_habitants": s_n["v_h"], "bilan_global": s_n["v_glob"],
        }
        for niv in NIVEAUX_VELO for prd in ("off", "pk") for i in range(len(results))
        for s_n in (niveaux_velo["multiseed"][niv][prd][i],)
    ]).to_csv(FOURCHETTE_CSV, index=False, sep=";", encoding="utf-8-sig")
    for niv in NIVEAUX_VELO:
        print(f"  [{niv:9s}] pointe : " + " | ".join(
            f"S{i} interne {s_n['int_m']:+.1f} ± {s_n['int_sd']:.1f} %, véh. {s_n['vcom_m']:+.1f} %, quartiers {s_n['q_m']:+.1f} %, bilan {s_n['v_glob']}"
            for i, s_n in niveaux_velo["multiseed"][niv]["pk"].items() if i > 0))

    # Complète les lignes mono-graine (les lignes multi-graines portent déjà leurs verdicts OK / NON / INSIG.)
    s0_bypass_by_prd = {
        r_row["periode"]: float(r_row["transit_contournement_pct"])
        for r_row in rows if r_row["scenario"].startswith("S0 - État actuel")
    }
    if not s0_bypass_by_prd:
        s0_bypass_by_prd = {"hors_pointe": float(base_off_nol15["transit_bypass_pct"]), "heure_de_pointe": float(base_pk_nol15["transit_bypass_pct"])}

    for r_row in rows:
        r_row.setdefault("nb_graines", n_seeds)
        r_row.setdefault("mode_wardrop", WARDROP_MODE)
        is_ref_s0 = (r_row["scenario"] == "S0 - État actuel")
        if n_seeds >= 2 and "bilan_global_ok" in r_row:
            # v44 rév. 1 : verdicts OK / NON / INSIG. déjà établis au bloc multi-graines (test unilatéral de
            # l'IC contre les seuils, incluant la métrique « sort » absente de la première mouture) — rien à
            # recalculer ici.
            continue
        byp_ref = base_off_nol15["transit_bypass_pct"] if r_row["periode"] == "hors_pointe" else base_pk_nol15["transit_bypass_pct"]
        vkm_ref = base_off_nol15["transit_quartiers_vkm"] if r_row["periode"] == "hors_pointe" else base_pk_nol15["transit_quartiers_vkm"]
        ok_tr, ok_q, ok_h = evaluate_bilan_criteria(
            r_row["ecart_transit_commune_pct"],
            r_row["variation_vehicules_commune_pct"],
            float(r_row["transit_contournement_pct"]) - float(byp_ref),
            r_row["transit_quartiers_km_cumules_h"],
            vkm_ref,
            r_row["ecart_transit_quartiers_pct"],
            r_row["ecart_interne_pct"],
            r_row["ecart_desserte_pct"],
            r_row["ecart_sortant_pct"],
        )
        v_tr, v_q, v_h = ("OK" if ok_tr else "NON"), ("OK" if ok_q else "NON"), ("OK" if ok_h else "NON")
        v_glob = "OK" if (ok_tr and ok_q and ok_h) else "NON"
        r_row["bilan_transit_ok"] = "-" if is_ref_s0 else v_tr
        r_row["bilan_quartiers_ok"] = "-" if is_ref_s0 else v_q
        r_row["bilan_habitants_ok"] = "-" if is_ref_s0 else v_h
        r_row["bilan_global_ok"] = "-" if is_ref_s0 else v_glob

    # v51 : Analyse de sensibilité paramétrique (27 états si --sensibilite, 9 états d'office sauf --rapide)
    sens_summary = None
    if a.sensibilite or (not a.rapide):
        def _solve_sens_cfg(G_sc_s, sc_i_s, ref_ev_s, u_tr_c, u_loc_c, sp_loc_c, sh_c, pk_c, it_c):
            pull_s = compute_exo_pulls(sc_i_s, rep_ow=REPUBLIQUE_SENS_UNIQUE)
            p_edp_s = PAIR_EDP_BY_SC.get(sc_i_s)
            exo_s = evaluate(
                G_sc_s, pairs_by_cat, peak_hour=True, G_route=G_full,
                inside_nodes=inside, modal_shift_by_cat=pull_s, flow_shares=sh_c,
                hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h, iters_override=it_c,
                ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=pair_l15_aff,
                republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
                rep_info=rep_info, pair_rep_aff=pair_rep_aff, period_mode=PEAK_PERIOD_MODE,
                pair_pend_cos=pair_pend_cos, pair_edp_pull=p_edp_s, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=0.0,
                transit_units=u_tr_c, local_units=u_loc_c, local_split=sp_loc_c, peak_demand_factor_override=pk_c,
            )
            pen_s = max(0.0, (float(exo_s["transit_pur"]) / max(1.0, float(ref_ev_s["transit_pur"]))) - 1.0)
            rat_s = min(1.0, float(ref_ev_s["in_maille_transit"]) / max(25.0, float(ref_ev_s.get("tot_transit_steps", 25.0))))
            evap_s = (float(EVAP_CAIRNS_RATE) * rat_s * min(1.0, (pen_s - EVAP_TRIGGER_PEN) / 0.35)) if (pen_s > EVAP_TRIGGER_PEN and rat_s > 0.05) else 0.0
            if evap_s > 1e-9:
                exo_s = evaluate(
                    G_sc_s, pairs_by_cat, peak_hour=True, G_route=G_full,
                    inside_nodes=inside, modal_shift_by_cat=pull_s, flow_shares=sh_c,
                    hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h, iters_override=it_c,
                    ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=pair_l15_aff,
                    republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
                    rep_info=rep_info, pair_rep_aff=pair_rep_aff, period_mode=PEAK_PERIOD_MODE,
                    pair_pend_cos=pair_pend_cos, pair_edp_pull=p_edp_s, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=evap_s,
                    transit_units=u_tr_c, local_units=u_loc_c, local_split=sp_loc_c, peak_demand_factor_override=pk_c,
                )
            push_s = compute_endo_pushes(exo_s, ref_ev_s, is_peak=True)
            if not any(v > 0.0005 for v in push_s.values()):
                return exo_s
            tr_sh = {c: min(MODAL_SHIFT_MAX, max(0.0, pull_s.get(c, 0.0) + push_s.get(c, 0.0))) for c in pull_s}
            trial_s = evaluate(
                G_sc_s, pairs_by_cat, peak_hour=True, G_route=G_full,
                inside_nodes=inside, modal_shift_by_cat=tr_sh, flow_shares=sh_c,
                hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h, iters_override=it_c,
                ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=pair_l15_aff,
                republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
                rep_info=rep_info, pair_rep_aff=pair_rep_aff, period_mode=PEAK_PERIOD_MODE,
                pair_pend_cos=pair_pend_cos, pair_edp_pull=p_edp_s, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=evap_s,
                transit_units=u_tr_c, local_units=u_loc_c, local_split=sp_loc_c, peak_demand_factor_override=pk_c,
            )
            if WARDROP_MODE == "off":
                return trial_s
            need_w = False
            for c_w in (("transit_pur",) if WARDROP_MODE == "transit" else ("transit_pur", "echange_sortant", "echange_entrant", "interne")):
                if push_s.get(c_w, 0.0) <= 0.0005:
                    continue
                d_raw = float(exo_s[c_w]) - float(ref_ev_s[c_w])
                d_drp = max(0.0, float(exo_s[c_w]) - float(trial_s[c_w]))
                alp = 0.0 if (d_raw <= 0.0 and float(trial_s[c_w]) < min(float(ref_ev_s[c_w]), float(exo_s[c_w]))) else (d_raw / (d_raw + d_drp) if (d_raw > 0.0 and d_drp > 0.0) else 1.0)
                if alp < 0.92:
                    tr_sh[c_w] = min(MODAL_SHIFT_MAX, max(0.0, pull_s.get(c_w, 0.0) + alp * push_s.get(c_w, 0.0)))
                    need_w = True
            if need_w:
                trial_s = evaluate(
                    G_sc_s, pairs_by_cat, peak_hour=True, G_route=G_full,
                    inside_nodes=inside, modal_shift_by_cat=tr_sh, flow_shares=sh_c,
                    hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h, iters_override=it_c,
                    ligne_15=LIGNE_15_ACTIVE, pair_l15_aff=pair_l15_aff,
                    republique_ow=REPUBLIQUE_SENS_UNIQUE, republique_parvis=REPUBLIQUE_PARVIS_MAIRIE,
                    rep_info=rep_info, pair_rep_aff=pair_rep_aff, period_mode=PEAK_PERIOD_MODE,
                    pair_pend_cos=pair_pend_cos, pair_edp_pull=p_edp_s, rep_dt_bus_rel=rep_dt_bus_rel, evap_rate=evap_s,
                    transit_units=u_tr_c, local_units=u_loc_c, local_split=sp_loc_c, peak_demand_factor_override=pk_c,
                )
            return trial_s

        print(f"\nAnalyse de sensibilité paramétrique en cours ({'grille complète 27 états' if a.sensibilite else 'faisceau 9 états'})...")
        sens_summary = run_parametric_sensitivity_analysis(
            SENSIBILITE_CSV, G0, G_full, inside, pairs_by_cat, results, rep_info,
            demand_scale_h, pair_l15_aff, pair_rep_aff, pair_pend_cos,
            PAIR_EDP_BY_SC, rep_dt_bus_rel, _solve_sens_cfg, full_grid=bool(a.sensibilite),
            u_grid_override=(
                [round(0.65 * TRANSIT_EQUIV_UNITS_PRIOR, 1), round(float(TRANSIT_EQUIV_UNITS_PRIOR), 1), CAL_U_MAX]
                if mp_cal.get("non_identifie") else None
            ),
        )
        for r_row in rows:
            if r_row["periode"] != "heure_de_pointe":
                continue
            for idx_s in (1, 2, 3):
                if idx_s < len(results) and r_row["scenario"] == results[idx_s]["name"]:
                    sr = sens_summary["by_sc"][idx_s]
                    r_row["tenue_sensibilite_transit_pct"] = sr["tr_pct"]
                    r_row["tenue_sensibilite_quartiers_pct"] = sr["q_pct"]
                    r_row["tenue_sensibilite_habitants_pct"] = sr["hab_pct"]
                    r_row["tenue_sensibilite_globale_pct"] = sr["glob_pct"]
                    r_row["robustesse_parametrique"] = sr["tag"]

    # v52 : traçabilité du statut de calage dans le CSV de résultats
    _cal_statut = ("force_cli" if cli_transit_units_override is not None
                   else ("non_identifie_prior" if mp_cal.get("non_identifie") else "identifie"))
    for r_row in rows:
        r_row["transit_unites_nominales"] = round(float(TRANSIT_EQUIV_UNITS), 2)
        r_row["calage_statut"] = _cal_statut
        r_row["calage_u_raw_extrapole"] = (round(float(mp_cal["u_raw"]), 1) if mp_cal.get("u_raw") is not None else "")

    df = pd.DataFrame(rows)
    df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig", sep=";")
    pd.set_option("display.width", 260, "display.max_columns", None, "display.max_colwidth", 120)
    print("\n=== RÉSULTATS ===")
    print(df.to_string(index=False))

    if n_seeds >= 2:
        print(f"\n=== ROBUSTESSE MULTI-GRAINES ({n_seeds} réplicats OD appariés, heure de pointe : moyenne ± écart-type) ===")
        for _, row in df[df["periode"] == "heure_de_pointe"].iterrows():
            if row["scenario"] == "S0 - État actuel":
                continue
            print(
                f"  {row['scenario'][:32]:32s} | véh. Aubervilliers {row['var_veh_commune_moy_graines_pct']:+5.1f} ± {row['var_veh_commune_std_graines_pct']:4.1f} % | "
                f"quartiers {row['ecart_quartiers_moy_graines_pct']:+6.1f} ± {row['ecart_quartiers_std_graines_pct']:4.1f} % | "
                f"interne {row['ecart_interne_moy_graines_pct']:+5.1f} ± {row['ecart_interne_std_graines_pct']:4.1f} % [{row['statut_effet_interne']}]"
            )

    print(
        f"\n=== BILAN STRICT DE L'OBJECTIF (heure de pointe, Wardrop={WARDROP_MODE}"
        + (f", moy. {n_seeds} graines" if n_seeds >= 2 else "")
        + ") ==="
    )
    for _, row in df[df["periode"] == "heure_de_pointe"].iterrows():
        if row["scenario"] == "S0 - État actuel":
            continue
        v_com = row["var_veh_commune_moy_graines_pct"] if n_seeds >= 2 else row["variation_vehicules_commune_pct"]
        tr_com = row["ecart_transit_commune_moy_pct"] if n_seeds >= 2 else row["ecart_transit_commune_pct"]
        q_pct = row["ecart_quartiers_moy_graines_pct"] if n_seeds >= 2 else row["ecart_transit_quartiers_pct"]
        d_loc = row["ecart_desserte_moy_graines_pct"] if n_seeds >= 2 else row["ecart_desserte_pct"]
        d_int = row["ecart_interne_moy_graines_pct"] if n_seeds >= 2 else row["ecart_interne_pct"]
        print(
            f"  {row['scenario'][:32]:32s} | transit intra {tr_com:+5.1f}% / véh. ville {v_com:+5.1f}% [{row['bilan_transit_ok']:6s}] | "
            f"quartiers {q_pct:+6.1f}% [{row['bilan_quartiers_ok']:6s}] | "
            f"interne {d_int:+5.1f}% & local {d_loc:+5.1f}% [{row['bilan_habitants_ok']:6s}] => GLOBAL [{row['bilan_global_ok']:6s}]"
        )
    print(
        f"  (Seuils stricts : transit intra >= +{BILAN_MIN_TR_PEN_PCT:.0f}% ou véh. ville <= -{BILAN_MIN_VEH_COM_DROP_PCT:.0f}% ; "
        f"quartiers <= -{BILAN_MIN_QUARTIERS_DROP_PCT:.0f}% ; interne <= +{BILAN_MAX_INTERNE_PEN_PCT:.1f}% ET local <= +{BILAN_MAX_DESSERTE_PEN_PCT:.1f}%)"
    )
    print("  (v45 : INSIG. = intervalle de confiance chevauchant le seuil du critère -> non concluant ; augmentez --graines)")
    if sens_summary:
        print(f"\n=== SENSIBILITÉ AUX HYPOTHÈSES ({sens_summary['n_configs']} configurations transit x local tous-motifs x pointe) ===")
        for idx_s in (1, 2, 3):
            if idx_s < len(results):
                sr = sens_summary["by_sc"][idx_s]
                print(
                    f"  {results[idx_s]['name'][:32]:32s} | tenue globale {sr['glob_pct']:5.1f} % [{sr['tag']:12s}] "
                    f"(transit {sr['tr_pct']:.0f}% · quartiers {sr['q_pct']:.0f}% · habitants {sr['hab_pct']:.0f}%) | {sr['flip_note']}"
                )

    print(f"\nFrontières : {len(borders)} points de franchissement ({n_mes} avec comptages réels) -> {PORTES_CSV}")

    acc_rows, rues = [], []
    if not a.sans_accidents:
        try:
            acc = fetch_accidents(poly, y0, y1, a.refresh_accidents)
            acc_rows, rues = prepare_accidents(acc, G_full)
            print(f"Accidents : {len(acc_rows)} victimes (blessés et tués) dans la commune, {y0}-{y1}")
        except Exception as e:
            print(f"Accidents indisponibles ({type(e).__name__}: {e}) - la carte est générée sans cette couche.")

    map_params = {
        "transit_equiv_units": round(float(TRANSIT_EQUIV_UNITS), 4),
        "local_ref_units": round(float(LOCAL_REF_EQUIV_UNITS), 4),
        "local_all_purposes_mult": round(float(LOCAL_ALL_PURPOSES_MULT), 4),
        "tr_cal_mode": tr_cal_mode,
        "tr_cal_short": tr_cal_short,
        "calage_meta": {
            k: mp_cal.get(k) for k in ("n_cal", "n_holdout", "rd20_in_cal", "u_raw", "bounded", "non_identifie", "nominal_retenu", "mode", "short")
        },
        "spatialisation_bonus": round(float(LOCAL_STRUCT_BONUS), 3),
        "diagnostic_axe": diag_axe if isinstance(diag_axe, dict) else None,
        "n_cal_sections": int(mp_cal.get("n_cal", 0)),
        "n_holdout_sections": int(mp_cal.get("n_holdout", 0)),
        "rd20_in_cal": bool(mp_cal.get("rd20_in_cal", False)),
        "section_counts": snapped_sections,
        "stations_v57": stations,
        "odme_v57": odme_v57,
        "cibles_v57": cibles_v57,
        "flux_stats_v57": dict(FLUX_STATS),
        "section_val_summary": section_val_summary,
        "sens_summary": sens_summary,
        "n_sens_configs": int(sens_summary["n_configs"]) if sens_summary else 0,
        "n_pairs": N_PAIRS_PER_CAT,
        "capillary_share": round(float(CAPILLARY_IRRIGATION_SHARE), 4),
        "n_capillary_pairs": int(getattr(pairs_by_cat, "n_capillary", 0)),
        "manual_rules": manual_rules,
        "mobpro_meta": {k: MOBPRO_STATE.get(k) for k in ("ok", "status", "sortant_near_share", "entrant_near_share", "n_flux_sortant_geoloc", "n_flux_entrant_geoloc")},
        "iris_meta": {k: IRIS_GRID_STATE.get(k) for k in ("ok", "status", "n_iris", "n_grid200")},
        "turn_bans_meta": dict(TURN_BANS_STATS),
        "flow_shares": FLOW_SHARES,
        "ligne_15": LIGNE_15_ACTIVE,
        "republique_ow": REPUBLIQUE_SENS_UNIQUE,
        "republique_parvis": REPUBLIQUE_PARVIS_MAIRIE,
        "wardrop_mode": WARDROP_MODE,
        "local_fixed": True,
        "exclude_mwy": EXCLUDE_MOTORWAY_FROM_COMMUNE,
        "period_mode": PEAK_PERIOD_MODE,
        "n_seeds": n_seeds,
        "niveaux_velo": niveaux_velo,
        "niveaux_coherents": niveaux_coherents,
        "junction_factor": INTERSECTION_DELAY_FACTOR,
        "demand_scale_h": demand_scale_h,
        "n_measured_borders": n_mes,
        "rep_dt_bus_rel": round(float(rep_dt_bus_rel), 4),
        "mean_l15_tr_cap": round(float(mean_l15_tr_cap), 4),
        "mean_rep_tr_cap": round(float(mean_rep_tr_cap), 4),
        "pot_l15_tr_cap": round(float(pot_l15_tr_cap), 4),
        "pot_rep_tr_cap": round(float(pot_rep_tr_cap), 4),
        # v47 : moyennes EDP calées (jeu de paires de référence, BASE) pour le contrôle C15 — l'audit est
        # exécuté AVANT build_map, il ne peut pas lire le stash calculé dans build_map
        "mean_edp_pull_pk": {
            idx_sc: {
                c_name: weighted_cat_mean(fl, pairs_by_cat, c_name)
                for c_name, fl in (PAIR_EDP_BY_SC_BASE.get(idx_sc) or PAIR_EDP_BY_SC.get(idx_sc) or {}).items()
            }
            for idx_sc in range(4)
        },
        "seed": SEED,
        "y0": y0,
        "y1": y1,
    }
    audit_summary = run_data_quality_audit(
        AUDIT_TXT, G_full, G0, inside, borders, blocks_info, results, peak_results,
        base_off_nol15, base_pk_nol15, pairs_by_cat, rep_info, demand_scale_h, map_params,
    )
    print(f"\n=== AUDIT v62 — INTÉGRITÉ INTERNE : {audit_summary['n_int_ok']}/{audit_summary['n_int_tot']} OK | VALIDATION EMPIRIQUE & SENSIBILITÉ : {audit_summary['n_emp_ok']}/{audit_summary['n_emp_tot']} OK ===")
    for chk in audit_summary["checks"]:
        mark = "OK  " if chk["ok"] else "WARN"
        print(f"  [{mark}] {chk['id']:25s} : {chk['detail']}")

    build_map(G_full, G0, poly, results, peak_results, df, map_params,
              borders, acc_rows, rues, edge_block, blocks_info, pois, manual_applied,
              pairs_by_cat=pairs_by_cat, inside_nodes=inside, pair_l15_aff=pair_l15_aff,
              rep_info=rep_info, pair_rep_aff=pair_rep_aff,
              multiseed_summary=multiseed_summary if n_seeds >= 2 else None,
              pair_pend_cos=pair_pend_cos, pair_dist_m=pair_od_dist, audit_summary=audit_summary)

    write_methodology_doc(METHOD_TXT, map_params, manual_applied, streets1, filters, n_apaise, G0, blocks_info)
    reg_exported = export_sources_registry(SOURCES_CSV, params=map_params)
    print(
        f"\nTransparence des sources : {len(reg_exported)} blocs documentés "
        f"(Officiel observé / Scrapé OSM-API / Hypothèse modèle) -> {SOURCES_CSV}"
    )
    print(
        f"\nFichiers générés :\n  {CSV_PATH}\n  {MAP_PATH}\n  {PORTES_CSV}\n  {SECTIONS_CD93_CSV}\n  {VALIDATION_SECTIONS_CSV}\n  {SENSIBILITE_CSV}\n  {FOURCHETTE_CSV}\n  {DIAGNOSTIC_AXE_CSV}\n  {RESTRICTIONS_CSV}\n  {MANUELS_CSV}\n  {METHOD_TXT}\n  {AUDIT_TXT}\n  {SOURCES_CSV}"
    )


if __name__ == "__main__":
    sys.exit(main())
