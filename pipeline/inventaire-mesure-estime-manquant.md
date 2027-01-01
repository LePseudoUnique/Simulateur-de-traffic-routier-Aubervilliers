# Inventaire mesuré / estimé / manquant — simulateur de trafic d'Aubervilliers

Première pièce du pipeline de données, 1er janvier 2027. Simulateur publié :
https://lepseudounique.github.io/Simulateur-de-traffic-routier-Aubervilliers/
(version 86 au 28 décembre 2026 ; version 99 lue le 1er janvier 2027, page
dynamique non extractible en texte — les valeurs ci-dessous viennent des
fiches sources du simulateur lues le 28 décembre 2026, du CSV DRIEAT
extrait le même jour et de la mémoire du projet).

Règle de lecture : **mesuré** = comptage réel sourcé et daté ;
**estimé** = sortie de modèle ou lecture de carte ; **manquant** = aucune
donnée publique retrouvée. Aucune estimation n'est présentée comme un fait.

## État général

- 41 fiches sources (Source / Valeurs / Rôle / Limite) sur la page
  « Données et méthode » du simulateur.
- Demande surtout INSEE : RP2022, MOBPRO RP2023, IRIS et carroyage,
  SIRENE/FLORES/BPE — mesurée, mais ce n'est pas du trafic.
- Calage trafic : **6 comptages réels sur 3 avenues** (République RD20,
  Victor-Hugo RD901, Jean-Jaurès RD932, 2022-2024) ; le reste repose sur
  les cartes d'un modèle Systra lues à **±15 %**, référence complète de
  l'étude absente des fiches, aucun PDF public retrouvé (recherche du
  28 décembre 2026). Systra est titulaire depuis janvier 2022 de
  l'accord-cadre départemental 202193as0067 (lot trafic/modélisation) ;
  l'étude centre-ville 2022-2024 existe sans bureau d'études nommé
  publiquement — ne pas l'attribuer à Systra sans preuve.
- **~27 000 voitures/jour de transit : estimation du modèle**, pas un
  comptage. Idem les flux « Ma rue ».
- Aucune rue de quartier comptée directement. Aucun open data trafic
  Ville / Plaine Commune / Département, alors qu'une convention
  Région/Département de 2020 atteste capteurs permanents et comptages
  directionnels au Département, transmis à la demande.

## Tableau par axe

| Axe | Statut | Valeur | Source | Date | Méthode | Incertitude |
|---|---|---|---|---|---|---|
| Avenue Jean-Jaurès (RD932) | **Mesuré** | 10 448 véh/j ouvré sens nord + 8 988 sens sud ≈ **19 400 véh/j**, ~4,7 % PL (TMJ 10 252 + 8 985) | DRIEAT, « Trafic routier moyen journalier en Île-de-France 2022-2024 », postes 103-104 (RN2), CSV `comptages-drieat-2022-2024-aubervilliers.csv` | 18-24 nov. 2024 | Comptage directionnel, 7 jours | Faible sur la semaine comptée ; représentativité annuelle non établie. Sous les ordres de grandeur publics 25 000-40 000 |
| Avenue Jean-Jaurès (RD932) | Mesuré (fiches) | Comptage réel parmi les 6 de calage | Fiches sources du simulateur | 2022-2024 | Comptage | Valeur exacte non relue dans les fiches le 1er janv. 2027 |
| Avenue de la République (RD20) | **Mesuré, écart non résolu** | **13 800 véh/j** dans les fiches, **11 900 véh/j** affichés sur le site | Fiches sources du simulateur ; aucun comptage public retrouvé | Oct. 2022 | Comptage | Écart 13 800 / 11 900 non expliqué ; fourchette Département 10 000-15 000 véh/j sans année, sens ni méthode |
| Rue du Landy (RD20) | **Manquant** | — (presse : pont ~10 000-15 000 véh/j avant travaux, méthode non établie) | Aucun point DRIEAT sur RD20 ; plan définitif, voies avant/après, capacité et comptages après réouverture du 19 déc. 2026 introuvables publiquement au 28 déc. 2026 | — | — | Totale sur l'effet de la remise en double sens |
| Avenue Victor-Hugo (RD901) | Mesuré (fiches), non public | Comptage réel parmi les 6 de calage | Fiches sources du simulateur ; aucun comptage public récent retrouvé, aucun point DRIEAT sur RD901 | 2022-2024 | Comptage | Valeur et date exactes non relues ; précédent 2022 : une voie par sens, 700 m de pistes |
| Quais du canal | **Manquant** | — | Aucun point DRIEAT | — | Estimé via cartes Systra ±15 % dans le modèle | ±15 % au mieux, non vérifiée |
| Boulevard Félix-Faure | **Manquant** | — | Aucun point DRIEAT | — | Estimé via cartes Systra ±15 % | ±15 % au mieux, non vérifiée |
| Avenue Anatole-France | **Manquant** | — | Aucune source publique retrouvée | — | Estimé via cartes Systra ±15 % | ±15 % au mieux, non vérifiée |
| Rues de quartier (plans Léger 6 / Modéré 12 / Ambitieux 20) | **Manquant** | Flux « Ma rue » = estimations du modèle | Aucune rue de quartier comptée directement ; liste exacte des rues non extractible du site dynamique le 1er janv. 2027 | — | Modèle calé sur 3 avenues + cartes Systra | Non quantifiée rue par rue ; incertitudes ± affichées dans le simulateur (ex. Modéré −20 % ±6,3 en pointe, test du 28 déc. 2026) |
| Transit total Aubervilliers | **Estimé** | ~27 000 voitures/jour | Modèle du simulateur | 2026 | Affectation sur demande INSEE calée | Non mesurée ; diagnostic PLM 2021 (MRAe 28 fév. 2024) : 41 % des VL et 61 % des PL en transit à l'échelle Plaine Commune, pas un comptage d'Aubervilliers |
| Périphérique sud / A1 / A86 (cadre) | Mesuré | BP segments Aubervilliers ~85 000-106 000 véh/j par sens ; A1 ~40 000-96 000 ; A86 ~34 000-94 000 | DRIEAT 2022-2024 (VDP, DIRIF), même CSV | 2023 | Capteurs permanents | Faible ; contexte, pas des axes du simulateur |
| Bus (10 lignes : 35, 139, 150, 152, 153, 170, 173, 239, 302, 330) | **Manquant en pratique** | Aucun CSV produit | API PRIM « Prochains passages — requête ligne » ; collecte arrêtée, 401 depuis le 29 déc. 2026 | — | SIRI Lite, 5 h-23 h prévu | Vitesse bus = signal de congestion, pas mesure du trafic automobile ; accès API refusé (401), collecte non active |

## Les 5 manques prioritaires et leur source publique

1. **Rue du Landy après réouverture (19 déc. 2026)** — voies, capacité,
   comptages avant/après : demande de données au Département de la
   Seine-Saint-Denis (capteurs permanents et comptages directionnels
   attestés par la convention Région/Département 2020, transmis à la
   demande) et qualification de l'emplacement réservé ERD022 du PLUi.
2. **Écart RD20 13 800 / 11 900 véh/j (oct. 2022)** — retrouver le
   comptage d'origine : Département (même demande) ; à défaut, corriger
   la fiche ou le site pour qu'ils concordent.
3. **Quais du canal, Félix-Faure, Anatole-France** — aucun comptage
   public : demande Département ; contrôle indépendant possible via le
   modèle EGIS 2022 du prolongement du T8 (cartes de charges en pointe
   du soir, public).
4. **Rues de quartier des trois plans** — aucune comptée : TomTom
   Traffic Stats via MOVE (essai 30 jours, vérifier droit de conserver
   et publier avant activation ; plan prêt dans
   `plan-requetes-tomtom-move.md`), ou comptages ponctuels Ville /
   Plaine Commune à demander.
5. **Référence de l'étude Systra et ses cartes** — livrable de
   l'accord-cadre 202193as0067 non public : demande au Département ;
   en attendant, chaque valeur issue des cartes reste une estimation
   à ±15 %, jamais un fait.

## Ce que le pipeline fera ensuite

Collecter automatiquement ce qui est public (DRIEAT, EGIS T8, PLUi),
reprendre l'archivage bus PRIM dès qu'un accès API valide est
rétabli, et tenir ce tableau à
jour : chaque ligne passe de « manquant » à « mesuré » seulement avec
source, date et méthode. Le simulateur lui-même n'est pas modifié.
