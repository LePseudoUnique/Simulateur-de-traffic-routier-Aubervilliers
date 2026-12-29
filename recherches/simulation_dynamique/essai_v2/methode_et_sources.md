# Bouchons minute par minute : essai sur Sadi Carnot et Félix Faure (v2)

Outil réalisé par Léo Hardi-Bost. Ouvrir `essai_bouchons_v2.html`. L'essai v1 et le simulateur v71 ne sont pas modifiés.

## Ce qui change depuis la v1

**Le problème.** Boulevard Félix Faure vers Victor Hugo, le matin : file moyenne de 174 m dans SUMO, 16 m dans la v1.

**La cause dans notre calcul.** Une voiture qui tourne à gauche avance dans le carrefour, attend que le flux d'en face s'arrête, et bloque celles de derrière. La v1 étalait cette gêne sur tout le vert. Dans SUMO, sur 8 des 13 cycles observés le matin, la première voiture de Félix Faure ne passe que 7 à 25 secondes après le début du vert, et c'est ce qui forme la file.

**La correction.**
- Chaque voiture tirée au hasard tourne à gauche ou non. Si elle tourne, elle bloque la suite jusqu'à ce que la voie soit libre.
- Trois réglages : 7 s de gêne par voiture d'en face au grand carrefour et 4 s aux deux autres ; 3 places d'attente au milieu du carrefour pour les voitures venant du pont de Stains ; Félix Faure démarre 3 s plus tard, le temps que les dernières voitures de Victor Hugo traversent.
- Ces valeurs ont été **réglées sur SUMO**, avec les cas soir, matin et v71.

**Le résultat.** File du matin : 197 m contre 174 m dans SUMO.

## Contrôle sur des cas qui n'ont pas servi au réglage

Le moteur a été figé (`sources/gel_avant_controle.md5`), puis 8 cas ont été tirés au hasard : débits de chaque entrée changés de -40 % à +40 %, cycle de 70 à 110 s, partage du vert modifié. Trois passages SUMO par cas. Détail : `resultats/controle_v1_v2.csv`.

| Moyenne des 8 cas | v1 | v2 |
|---|---|---|
| Écart moyen, là où l'un des outils voit plus de 30 m de file | 51 m | 34 m |
| Files de plus de 30 m présentes dans les deux outils à la fois | 70 % | 88 % |
| Écart moyen, toutes rues | 7,8 m | 5,2 m |
| Lien entre les files | 0,91 | 0,98 |
| Écart de durée rue Sadi Carnot | 43 s | 29 s |

La v2 n'est pas meilleure partout. Elle allonge un peu trop la file de Félix Faure : 202 à 215 m, contre 178 à 180 m dans SUMO, dans les cinq cas où cette file existe. Sur les 5 variantes de la v1, l'écart moyen reste le même (8,0 m contre 8,1 m), et sur le cas du soir il augmente (6,5 m contre 4,3 m).

## Cette file est-elle réelle ? On ne le sait pas

La file du matin dépend de la façon dont SUMO dessine le grand carrefour (`resultats/sensibilite_carrefour.csv`, 2 passages par dessin, piste signalée par un autre fil du projet) :

| Dessin du carrefour dans SUMO | File Félix Faure | Sorties |
|---|---|---|
| Rayon 4 m | 160 m | 339 véh/h |
| Rayon 8 m (retenu) | 177 m | 294 véh/h |
| Rayon 14 m | 180 m | 276 véh/h |
| Rayon 20 m | 180 m | 252 véh/h |
| Sans circulation à l'intérieur du carrefour | 24 m | 336 véh/h |

La v2 reproduit donc mieux SUMO. Rien ne prouve encore qu'elle reproduise mieux la rue. **Compter les voitures de Félix Faure qui passent à chaque vert, le matin, trancherait.**

## Désaccords restants

- **Rue Sadi Carnot quand le vert suffit tout juste** : notre calcul allonge trop l'attente (382 s contre 303 s, et 499 s contre 391 s, dans deux des 8 cas).
- **Avenue Victor Hugo bouchée plus au sud** : 1,7 minute rue Sadi Carnot dans notre calcul, 6 minutes dans SUMO. Non corrigé.

## Rue Sadi Carnot : la durée du vert reste décisive

Calcul du soir, 163 véhicules par heure, 17 h 45 à 18 h 45 :

| Vert | Feux rouges subis | Durée | Voitures par vert |
|---|---|---|---|
| 5 s | 18,0 | 23,3 min | 2,1 |
| 6 s | 15,0 | 19,3 min | 2,5 |
| 7 s | 11,1 | 14,7 min | 2,9 |
| 8 s | 4,4 | 5,7 min | 3,3 |
| 9 s | 1,9 | 2,3 min | 3,5 |
| 10 s | 1,3 | 1,6 min | 3,7 |
| 12 s | 0,9 | 1,1 min | 3,4 |
| 15 s | 0,9 | 1,1 min | 3,4 |

La conclusion de la v1 ne change pas.

## Zone

51 tronçons autour du carrefour Sadi Carnot, Félix Faure et Victor Hugo, 16 h à 20 h (30 minutes de mise en route avant). D'après les feux relevés dans OpenStreetMap, les rues se rejoignent dans un seul grand carrefour, avec des feux seulement aux entrées. La v71 y compte trois carrefours séparés.

## Données

| Donnée | Source | Fiabilité |
|---|---|---|
| Réseau, longueurs, itinéraires | Simulateur v71, moyenne de 5 tirages (tirages 0 à 4) | Modèle |
| Débits du matin et du soir, 7 points | Étude Systra pour la Ville (2022-2024), `trafics_systra_57.csv` de la v71 | Modèle calé sur 50 comptages, lu sur carte à 20 % près |
| Débit de la rue Sadi Carnot : 163 véh/h | v71 | **Aucun comptage** |
| Emplacement des feux, voies | [OpenStreetMap](https://www.openstreetmap.org/copyright), 26/12/2026, ODbL | Relevé |
| Niveau de trafic hors pointe : 70 % de la pointe | Volumes par jour et par heure de Systra, rapportés à la forme horaire des [comptages permanents de Paris](https://opendata.paris.fr/explore/dataset/comptages-routiers-permanents/) (9 jours de semaine, nov.-déc. 2026) | Estimation |
| Horaires de la pointe : montée 16 h 30, plein 17 h 15 à 18 h 15, fin 19 h 15 | **Hypothèse** | Supposé, appliqué aussi au débit du matin et à celui de la v71 |
| Voitures par heure de vert et par voie : 1 600 | [Cerema, 2016, p. 3](https://cerema.fr/fr/system/files/documents/2017/10/cerema_pcitcv_oct2016_note_synthese_debit_saturation_cle76df75.pdf) : 1 500 à 1 600 utilisés en ville, moins en milieu très perturbé | Plutôt optimiste ici |
| Longueur par voiture en file : 6,5 m | v69 | Hypothèse |
| Durées des feux | **Supposées** : cycle de 80 s, 5 s perdues par phase, vert réparti selon le trafic du soir (méthode de Webster), 10 s au moins | À remplacer par les réglages de la mairie |
| Insertion et tourne-à-gauche | Formule des créneaux du Highway Capacity Manual | Formule de référence, saisie de mémoire et non revérifiée ; durées de gêne réglées sur SUMO (voir plus haut) |

Aucune donnée TomTom n'est utilisée.

## Autres limites

- Les durées des feux et le débit de Sadi Carnot restent supposés. SUMO et notre calcul partagent ces données : leur accord contrôle la méthode, pas la réalité.
- Les voitures gardent leur itinéraire même si la file s'allonge. Piétons, vélos, bus à l'arrêt et livraisons ne sont pas simulés.

## Refaire ou faire évoluer

- `sources/zone.json` contient rues, itinéraires, débits et feux. **Pour entrer les réglages de la mairie**, modifier `feux`, puis lancer `node tests.js`, `./lot.sh "v71 matin soir" "1 2 3 4 5"`, `bash tests.sh`, `node exporter.js` et `python3 page.py`.
- `sources/preparer_zone.py` refait `zone.json` à partir de la v71, attendue dans `../v71`. `trajets_zone.js` en extrait les itinéraires, `variantes.py` écrit les variantes.
- Réseaux SUMO : `python3 sumo_zone.py reseau`, puis `python3 sumo_zone.py reseau zone_aval50.json sumo_aval50`, et de même pour `aval75`. Installation : `pip install eclipse-sumo`.
- `resultats/comparaison_sumo.csv` : une ligne par cas. `resultats/files_par_tranche.csv` : chaque rue, toutes les 5 minutes, dans les deux outils.
- Extraction des itinéraires, un fichier par tirage de 0 à 4 : `node trajets_zone.js ../v71 394,393,655,749,1885,970,488,1576,1595,864,1665,398,671,751,1824,1664,1613,748,1577,1578,750,1324,887,869,1810,1804,1666,397,1663 0 z0.json`. La liste donne les carrefours de la zone.
- Contrôle v2 : `python3 hasard.py` écrit les 8 cas, SUMO se lance avec `python3 sumo_zone.py simuler h GRAINE zone_hN.json _N sumo`, puis `node controle.js CHEMIN_DU_MOTEUR_V1`. Dessin du carrefour : `python3 geometrie.py`.
