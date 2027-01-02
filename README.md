# Simulateur de trafic routier d'Aubervilliers

Outil réalisé par Léo Hardi-Bost. Il estime l'effet d'un changement de circulation : sens uniques, filtres, fermetures, travaux. Les chiffres sont des ordres de grandeur issus d'un modèle.

`index.html` ouvre la dernière version, la **v110**. Ce qu'elle change et ses limites : [notes de la v110](versions/v110/LISEZMOI.md).

## Où trouver quoi

| Dossier | Contenu |
|---|---|
| `versions/` | Chaque version, avec sa page, son calcul, ses données, ses méthodes et ses contrôles |
| `recherches/` | Essais, diagnostics, maquettes et préparations |
| `outils/` | Ajouter une version, reconstituer un dossier complet, préparer le site public |
| Trois PDF | Documents du Département sur le projet de l'avenue de la République (RD 20) |

Le site public reprend toutes les pages, mais pas les fichiers de travail des versions (`sources/`, `calcul/`…), qui se lisent ici. Raison : [GitHub Pages limite un site à 1 Go](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). Le tri est fait par `outils/site.py` à chaque mise en ligne.

## Sources et méthodes

- **Toutes les sources** : [registre des sources](versions/v109/calcul/registre_sources_transparence.csv), une ligne par donnée ou hypothèse.
- **Méthodologie du calcul** : [methodologie_calculs.txt](versions/v83/calcul/methodologie_calculs.txt), et les fichiers `methode_*.md` de [la v110](versions/v110).
- **Fiabilité** : [audit de la v92](versions/v110/audit_v92.md), [rapport de validation et de robustesse](versions/v110/rapport_validation_et_robustesse.md), [hypothèses et limites](versions/v109/hypotheses_et_limites.md), [données manquantes](versions/v109/donnees_manquantes.md).
- **Influence de chaque source** : [méthode et résultats](versions/v110/methode_influence_sources.md), [tous les chiffres](versions/v110/influence_sources.csv).
- **Place à végétaliser** : [méthode, sources et limites](versions/v110/methode_vegetalisation.md), [largeurs lues sur la photo](versions/v110/calcul/largeurs_rues.csv), [règles de plantation](versions/v110/calcul/regles_plantation.json).
- **CO2 absorbé par des arbres** : [méthode, sources et limites](versions/v110/methode_co2_arbres.md), [valeurs du calcul](versions/v110/calcul/carbone_arbres.json).
- **Bus animés en direct** : [méthode, contrôles et limites](versions/v110/methode_bus_animes.md), [installer le relais](versions/v110/relais/INSTALLATION.md).
- **Travaux datés** : [règle, sources et limites](versions/v109/methode_travaux_dates.md), [tableau des chantiers](versions/v110/calcul/travaux.csv).
- **Coût des plans** : [calcul, sources et limites](versions/v110/methode_couts.md), [prix et liens](versions/v110/calcul/couts_prix.csv), [recherche et cas réels](recherches/couts_v1/sources_et_prix.md).
- **Bruit du trafic** : [calcul, sources et limites](versions/v110/methode_bruit.md), [valeurs et liens](versions/v110/calcul/bruit_parametres.json).
- **Écoles** : [liste, calcul et limites](versions/v110/methode_ecoles.md), [tableau des écoles](versions/v110/calcul/ecoles.csv), [préparation](recherches/maquette_ecoles/LISEZMOI.md).
- **Comptages du Département** : [méthode, sources et limites](versions/v110/methode_comptages_departement.md), [valeurs lues sur la carte](versions/v110/calcul/verification_departement.csv), [autres comptages trouvés](recherches/comptages/comptages_trouves_v3.md).
- **Plan en plusieurs phases** : [méthode, vérification et limites](versions/v110/methode_phases.md), [mesures](versions/v110/sources/phases_mesures.json), [essais des 34 650 ordres](recherches/maquette_phases_plan/LISEZMOI.md).
- **Contrôle des données** : [audit_qualite_donnees.txt](versions/v110/calcul/audit_qualite_donnees.txt).

Les données viennent surtout de l'Insee, d'OpenStreetMap (© les contributeurs d'OpenStreetMap, licence ODbL), d'Île-de-France Mobilités, de la Base Adresse Nationale, de la base des accidents BAAC, du Département de la Seine-Saint-Denis, de la DRIEAT et de la Ville de Paris. Chaque donnée garde la licence de sa source. Les horaires et tracés de bus (`sources/bus/bus_animes.json`) contiennent des informations de « Réseaux urbains et interurbains d'Île-de-France Mobilités », sous Licence Mobilités.

## Versions

| Version | Page | Notes |
|---|---|---|
| v110 | [simulateur_v110.html](versions/v110/simulateur_v110.html) | [notes](versions/v110/LISEZMOI.md) |
| v109 | [simulateur_v109.html](versions/v109/simulateur_v109.html) | [notes](versions/v109/LISEZMOI.md) |
| v108 | [simulateur_v108.html](versions/v108/simulateur_v108.html) | [notes](versions/v108/LISEZMOI.md) |
| v107 | [simulateur_v107.html](versions/v107/simulateur_v107.html) | [notes](versions/v107/LISEZMOI.md) |
| v106 | [simulateur_v106.html](versions/v106/simulateur_v106.html) | [notes](versions/v106/LISEZMOI.md) |
| v105 | [simulateur_v105.html](versions/v105/simulateur_v105.html) | [notes](versions/v105/LISEZMOI.md) |
| v104 | [simulateur_v104.html](versions/v104/simulateur_v104.html) | [notes](versions/v104/LISEZMOI.md) |
| v103 | [simulateur_v103.html](versions/v103/simulateur_v103.html) | [notes](versions/v103/LISEZMOI.md) |
| v102 | [simulateur_v102.html](versions/v102/simulateur_v102.html) | [notes](versions/v102/LISEZMOI.md) |
| v101 | [simulateur_v101.html](versions/v101/simulateur_v101.html) | [notes](versions/v101/LISEZMOI.md) |
| v100 | [simulateur_v100.html](versions/v100/simulateur_v100.html) | [notes](versions/v100/LISEZMOI.md) |
| v99 | [simulateur_v99.html](versions/v99/simulateur_v99.html) | [notes](versions/v99/LISEZMOI.md) |
| v98 | [simulateur_v98.html](versions/v98/simulateur_v98.html) | [notes](versions/v98/LISEZMOI.md) |
| v97 | [simulateur_v97.html](versions/v97/simulateur_v97.html) | [notes](versions/v97/LISEZMOI.md) |
| v96 | [simulateur_v96.html](versions/v96/simulateur_v96.html) | [notes](versions/v96/LISEZMOI.md) |
| v95 | [simulateur_v95.html](versions/v95/simulateur_v95.html) | [notes](versions/v95/LISEZMOI.md) |
| v94 | [simulateur_v94.html](versions/v94/simulateur_v94.html) | [notes](versions/v94/LISEZMOI.md) |
| v93 | [simulateur_v93.html](versions/v93/simulateur_v93.html) | [notes](versions/v93/LISEZMOI.md) |
| v92 | [simulateur_v92.html](versions/v92/simulateur_v92.html) | [notes](versions/v92/LISEZMOI.md) |
| v91 | [simulateur_v91.html](versions/v91/simulateur_v91.html) | [notes](versions/v91/LISEZMOI.md) |
| v90 | [simulateur_v90.html](versions/v90/simulateur_v90.html) | [notes](versions/v90/LISEZMOI.md) |
| v89 | [simulateur_v89.html](versions/v89/simulateur_v89.html) | [notes](versions/v89/LISEZMOI.md) |
| v87 | [simulateur_v87.html](versions/v87/simulateur_v87.html) | [notes](versions/v87/LISEZMOI.md) |
| v86 | [simulateur_v86.html](versions/v86/simulateur_v86.html) | [notes](versions/v86/LISEZMOI.md) |
| v85 | [simulateur_v85.html](versions/v85/simulateur_v85.html) | [notes](versions/v85/LISEZMOI.md) |
| v84 | [simulateur_v84.html](versions/v84/simulateur_v84.html) | [notes](versions/v84/LISEZMOI.md) |
| v83 | [simulateur_v83.html](versions/v83/simulateur_v83.html) | [notes](versions/v83/LISEZMOI.md) |
| v82.1 | [simulateur_v82.1.html](versions/v82.1/simulateur_v82.1.html) | [notes](versions/v82.1/LISEZMOI.md) |
| v82 | [simulateur_v82.html](versions/v82/simulateur_v82.html) | [notes](versions/v82/LISEZMOI.md) |
| v81 | [simulateur_v81.html](versions/v81/simulateur_v81.html) | [notes](versions/v81/LISEZMOI.md) |
| v80 | [simulateur_v80.html](versions/v80/simulateur_v80.html) | [notes](versions/v80/LISEZMOI.md) |
| v79 | [simulateur_v79.html](versions/v79/simulateur_v79.html) | [notes](versions/v79/LISEZMOI.md) |
| v78 | [simulateur_v78.html](versions/v78/simulateur_v78.html) | [notes](versions/v78/LISEZMOI.md) |
| v77 | [simulateur_v77.html](versions/v77/simulateur_v77.html) | [notes](versions/v77/LISEZMOI.md) |
| v76 | [simulateur_v76.html](versions/v76/simulateur_v76.html) | [notes](versions/v76/LISEZMOI.md) |
| v75 | [simulateur_v75.html](versions/v75/simulateur_v75.html) | [notes](versions/v75/LISEZMOI.md) |
| v74 | [simulateur_v74.html](versions/v74/simulateur_v74.html) | [notes](versions/v74/LISEZMOI.md) |
| v73 | [simulateur_v73.html](versions/v73/simulateur_v73.html) | [notes](versions/v73/LISEZMOI.md) |
| v72 | [simulateur_v72.html](versions/v72/simulateur_v72.html) | [notes](versions/v72/LISEZMOI.md) |
| v71 | [simulateur_v71.html](versions/v71/simulateur_v71.html) | [notes](versions/v71/LISEZMOI.md) |
| v70 | [simulateur_v70.html](versions/v70/simulateur_v70.html) | [notes](versions/v70/LISEZMOI.md) |
| v69 | [simulateur_v69.html](versions/v69/simulateur_v69.html) | [notes](versions/v69/LISEZMOI.md) |
| v68 | [simulateur_v68.html](versions/v68/simulateur_v68.html) | [notes](versions/v68/LISEZMOI.md) |
| v67 | [simulateur_v67.html](versions/v67/simulateur_v67.html) | [notes](versions/v67/LISEZMOI.md) |
| v66 | [simulateur_v66.html](versions/v66/simulateur_v66.html) | [notes](versions/v66/LISEZMOI.md) |
| v65 | [simulateur_v65.html](versions/v65/simulateur_v65.html) | [notes](versions/v65/LISEZMOI.md) |
| v64 | [simulateur_v64.html](versions/v64/simulateur_v64.html) | [notes](versions/v64/LISEZMOI.md) |
| v63 | [simulateur_v63.html](versions/v63/simulateur_v63.html) | [notes](versions/v63/LISEZMOI.md) |
| v62 | [simulateur_v62.html](versions/v62/simulateur_v62.html) | [notes](versions/v62/LISEZMOI.md) |
| v61 | [simulateur_v61.html](versions/v61/simulateur_v61.html) | [notes](versions/v61/LISEZMOI.md) |
| v60 | [simulateur_v60.html](versions/v60/simulateur_v60.html) | [notes](versions/v60/LISEZMOI.md) |
| v59 | [simulateur_v59.html](versions/v59/simulateur_v59.html) | [notes](versions/v59/LISEZMOI.md) |
| v58 | [carte_comparative.html](versions/v58/carte_comparative.html) | [notes](versions/v58/LISEZMOI.md) |
| v57.1 | [carte_comparative.html](versions/v57.1/carte_comparative.html) | [notes](versions/v57.1/LISEZMOI.md) |
| v57 | [carte_comparative.html](versions/v57/carte_comparative.html) | [notes](versions/v57/LISEZMOI.md) |
| v55 | [index.html](versions/v55/index.html) |  |

Les pages s'ouvrent dans un navigateur, après téléchargement. La v88, un essai remplacé par la v89, n'est pas publiée. La v55 est la plus ancienne, sans notes.

## Recherches

| Dossier | Sujet |
|---|---|
| [collecteur_bus_v1](recherches/collecteur_bus_v1) | Programme qui relève les temps de parcours des bus |
| [commerces_v60](recherches/commerces_v60) | Emplacement des commerces, méthode et sources |
| [comparaison_sumo](recherches/comparaison_sumo) | Comparaison du modèle avec le logiciel SUMO |
| [contexte_regional](recherches/contexte_regional) | Trajets venant des autres communes, préparation de la v62 |
| [diagnostic_rues_sous_estimees](recherches/diagnostic_rues_sous_estimees) | Pourquoi certaines rues étaient sous-estimées, essais v79 et v80 |
| [diagnostic_s2_v57_1](recherches/diagnostic_s2_v57_1) | Diagnostic sur la v57.1 |
| [maquette_filtres_remis_en_question](recherches/maquette_filtres_remis_en_question) | Maquette avant la v85 : filtres remis en question |
| [maquette_liste_de_rues](recherches/maquette_liste_de_rues) | Maquette avant la v85 : liste de rues |
| [maquette_detail_v96](recherches/maquette_detail_v96) | Captures de travail de la v96 : détails, résumé, volets à masquer |
| [maquette_etapes_bandeau](recherches/maquette_etapes_bandeau) | Maquettes avant la v104 : bandeau en deux parties |
| [maquette_niveaux_de_changement](recherches/maquette_niveaux_de_changement) | Maquette avant la v85 : niveaux de changement |
| [maquette_reponse_ville](recherches/maquette_reponse_ville) | Maquette avant la v85 : réponse pour toute la ville |
| [notes](recherches/notes) | Liste des fonctions prévues et leur état |
| [plan_intermediaire](recherches/plan_intermediaire) | Choix d'un plan avec moins de filtres |
| [preparation_v73](recherches/preparation_v73) | Données et moteur de la v73 |
| [preparation_v79](recherches/preparation_v79) | Note de fiabilité |
| [preparation_v81](recherches/preparation_v81) | CO2 et accidents |
| [preparation_v82](recherches/preparation_v82) | Fiche à imprimer, solidité des 13 rues |
| [preparation_v83](recherches/preparation_v83) | Voitures animées, gravité des accidents |
| [preparation_v84_co2](recherches/preparation_v84_co2) | CO2 net |
| [preparation_v84_projet](recherches/preparation_v84_projet) | Projet République |
| [refonte_interface](recherches/refonte_interface) | Maquettes de l'interface et indicateurs |
| [report_modal](recherches/report_modal) | Report vers le vélo, le bus et le métro |
| [scenarios_dynamiques](recherches/scenarios_dynamiques) | Essai de recalcul des plans selon les fermetures |
| [simulation_dynamique](recherches/simulation_dynamique) | Essais minute par minute |
| [superblocs](recherches/superblocs) | Essais de superblocs et de boucles |
| [voitures_habitants](recherches/voitures_habitants) | Voitures des habitants par quartier |

## Fichiers rangés ailleurs

Un fichier de plus de 50 Ko identique d'une version à l'autre n'est gardé qu'une fois. `fichiers_identiques.csv` dit où il est. Pour obtenir un dossier complet :

    python3 outils/reconstituer.py versions/v93 dossier_complet

## Ajouter une version

    python3 outils/publier.py version "dossier de la version" v95 --cles fichier_de_cles.txt

Le programme refuse d'écraser une version existante et s'arrête s'il trouve une clé. Il met à jour `index.html`. Il reste à ajouter la ligne dans ce fichier. Le fichier de clés reste hors du dépôt.

## Ce qui n'est pas publié

- Les clés d'accès aux services.
- L'export TomTom, la comparaison qui en est tirée et deux fichiers de la v89 : les conditions de TomTom ne semblent pas permettre leur partage.
- L'étude Systra réalisée pour la Ville et une autre version du bilan de concertation : droit de rediffusion non vérifié. Les chiffres utilisés sont dans le registre des sources.
- Les réponses brutes d'Île-de-France Mobilités : licence à vérifier.
- Un relevé OpenStreetMap avec des emails et des téléphones d'établissements.

La liste exacte des motifs est dans `outils/exclusions.txt`.
