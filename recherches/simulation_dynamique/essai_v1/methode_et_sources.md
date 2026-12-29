# Bouchons minute par minute : essai sur Sadi Carnot et Félix Faure (v1)

Outil réalisé par Léo Hardi-Bost. Essai séparé : la v71 du simulateur n'est pas modifiée. Ouvrir `essai_bouchons_v1.html`.

## Ce que fait le nouveau calcul

`sources/moteur_dynamique.js` avance seconde par seconde et résume les résultats par tranches de 5 minutes. Une voiture ne quitte une rue que si elle est arrivée au bout, si le feu est vert et si la rue suivante a de la place. Les files se forment, remontent dans les rues d'avant et se vident. La méthode est le « link transmission model » (Newell, 1993 ; Yperman, 2007).

Le fichier n'a aucune dépendance et peut tourner dans la page du simulateur. Sur 5 100 tronçons (100 copies de la zone), 2 heures simulées ont pris environ 12 secondes dans cet environnement. La v71 compte 4 873 tronçons.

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
| Insertion et tourne-à-gauche | Formule des créneaux du Highway Capacity Manual | Formule de référence, valeurs saisies de mémoire et non revérifiées |

Aucune donnée TomTom n'est utilisée.

## Contrôle avec SUMO

[Eclipse SUMO](https://eclipse.dev/sumo/) 1.29 simule chaque voiture sur la même zone, avec les mêmes itinéraires et les mêmes feux : 5 passages pour les trois cas de départ, 3 pour les variantes. Notre calcul est la moyenne de 8 passages avec des arrivées au hasard.

| Cas | Lien entre les files | Écart moyen par rue |
|---|---|---|
| Soir | 0,93 | 4 m |
| Matin | 0,90 | 10 m |
| Trafic v71 | 0,97 | 5 m |
| Vert de 6 s | 0,90 | 7 m |
| 1,5 fois plus de voitures | 0,94 | 5 m |
| Cycle de 120 s | 0,95 | 4 m |
| Victor Hugo bouchée plus au sud | 0,82 | 13 m |
| Victor Hugo ralentie plus au sud | 0,74 | 12 m |

- **Le calcul a été ajusté après comparaison avec SUMO** sur les trois premiers cas : créneau de 6,5 s pour tourner à gauche au lieu de 4,5 s, et vitesse à laquelle une file se débloque (5,5 m/s). Ces trois accords sont donc en partie obtenus par réglage. Les cinq variantes n'ont pas servi au réglage.
- Beaucoup de rues n'ont pas de file dans les deux outils, ce qui aide l'écart moyen à rester petit.
- **Les deux outils partagent les mêmes données de départ.** Leur accord contrôle la méthode, pas la réalité.

## Désaccords connus

- **Félix Faure vers Victor Hugo.** SUMO laisse passer environ 300 véhicules par heure, notre calcul 465 le soir. Le matin, SUMO voit une file moyenne de 174 m sur le dernier tronçon et notre calcul 16 m. Piste non vérifiée : le temps de traversée de ce grand carrefour, plus long que les 5 s prévues.
- **Pont de Stains vers le carrefour, le matin.** File de 166 m dans notre calcul, 55 m dans SUMO.
- **Avenue Victor Hugo bouchée plus au sud.** Rue Sadi Carnot, notre calcul donne 1,7 minute et SUMO 6 minutes : nous sous-estimons ce blocage.

Ces points sont à régler avant d'étendre le calcul à toute la ville.

## Rue Sadi Carnot : la durée du vert décide de tout

Calcul du soir, 163 véhicules par heure, entre 17 h 45 et 18 h 45 (`resultats/bascule_vert.csv`) :

| Vert | Feux rouges subis | Durée du dernier tronçon | Voitures par vert |
|---|---|---|---|
| 5 s | 18,0 | 23,3 min | 2,1 |
| 6 s | 15,0 | 19,3 min | 2,5 |
| 7 s | 12,0 | 15,9 min | 2,9 |
| 8 s | 5,5 | 7,1 min | 3,4 |
| 9 s | 1,9 | 2,3 min | 3,5 |
| 10 s | 1,2 | 1,5 min | 3,5 |
| 12 s | 0,9 | 1,2 min | 3,5 |
| 15 s | 0,8 | 1,1 min | 3,5 |

## Autres limites

- Le débit Systra du soir ne passe pas entièrement avec ces feux supposés, dans aucun des deux outils. Les vrais réglages, ou des voies supplémentaires au feu, laissent sans doute passer plus de voitures sur Félix Faure.
- Les voitures gardent leur itinéraire même si la file s'allonge.
- Piétons, vélos, bus à l'arrêt et livraisons ne sont pas simulés.

## Refaire ou faire évoluer

- `sources/zone.json` contient rues, itinéraires, débits et feux. **Pour entrer les réglages de la mairie**, modifier `feux`, puis lancer `node tests.js`, `./lot.sh "v71 matin soir" "1 2 3 4 5"`, `bash tests.sh`, `node exporter.js` et `python3 page.py`.
- `sources/preparer_zone.py` refait `zone.json` à partir de la v71, attendue dans `../v71`. `trajets_zone.js` en extrait les itinéraires, `variantes.py` écrit les variantes.
- Réseaux SUMO : `python3 sumo_zone.py reseau`, puis `python3 sumo_zone.py reseau zone_aval50.json sumo_aval50`, et de même pour `aval75`. Installation : `pip install eclipse-sumo`.
- `resultats/comparaison_sumo.csv` : une ligne par cas. `resultats/files_par_tranche.csv` : chaque rue, toutes les 5 minutes, dans les deux outils.
- Extraction des itinéraires, un fichier par tirage de 0 à 4 : `node trajets_zone.js ../v71 394,393,655,749,1885,970,488,1576,1595,864,1665,398,671,751,1824,1664,1613,748,1577,1578,750,1324,887,869,1810,1804,1666,397,1663 0 z0.json`. La liste donne les carrefours de la zone.
