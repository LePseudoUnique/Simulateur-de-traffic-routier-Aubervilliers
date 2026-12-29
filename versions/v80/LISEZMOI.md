# Simulateur d'Aubervilliers, version 80

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v80.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

**Le trafic de l'heure de pointe est corrigé, et presque tous les chiffres changent.** Le modèle mettait 8,5 % de la journée dans l'heure de pointe, sans source. Il en met maintenant 7 %, d'après deux avenues d'Aubervilliers. Le réglage sur les comptages et tous les résultats ont été refaits.

Le programme de calcul, les plans et les rues n'ont pas changé.

### Avant / après, heure de pointe

Moyenne de 5 tirages ± écart type.

| | v79 | v80 |
|---|---|---|
| Voitures en circulation dans la ville, par heure | 9 700 | 8 050 |
| **12 rues, aujourd'hui** : transit de quartier | -17 % ± 7 | **-17 % ± 8** (net) |
| 12 rues, aujourd'hui : durée des trajets | +1,0 % | +1,0 % |
| 12 rues, aujourd'hui : rue des Cités, voitures par heure | 89 à 183 | 69 à 138 |
| 13 rues, aujourd'hui : transit | -13 % ± 5 | -11 % ± 10 (net de justesse) |
| 35 filtres, aujourd'hui : transit | -34 % ± 23 | -32 % ± 18 (net) |
| **15 filtres, aujourd'hui** : transit | -8 % ± 8 (net) | **-5 % ± 5 (pas net)** |
| **Effet du chantier** sur le transit de quartier | +22 % ± 10 | **+40 % ± 12** |
| **Fermeture définitive, sans plan** | +18 % ± 9 | **+42 % ± 10** |
| **Fermeture définitive, avec les 12 rues** | -1 % ± 7 (pas net) | **+13 % ± 8 (hausse nette)** |
| Traversée rouverte, avec les 12 rues | -19 % ± 10 | -12 % ± 7 (net) |
| 13 points cachés au modèle : écart médian | 35 % | 20 % |
| 6 comptages réels cachés au modèle : écart moyen | 33 % | 41 % |

**À retenir pour la mairie :**

- Les 12 rues restent un bon choix dans la ville d'aujourd'hui. Le transit baisse dans les 11 jeux d'hypothèses (de 13 à 20 %). Mais les trois objectifs du projet ne sont jamais atteints tous ensemble : la page écrit « Résultat fragile ».
- Si la traversée reste fermée pour toujours, elles ne suffisent plus. Elles évitent plus de la moitié de la hausse, mais il reste environ 13 % de transit en plus. Aucun des trois plans de sens uniques ne compense la fermeture.
- Le plan par défaut n'a pas été changé.

Sources, contrôles, autres situations et solidité : `methode_heure_de_pointe.md`.

## Les trois plans de sens uniques, ville d'aujourd'hui, heure de pointe

| Plan | Transit de quartier | Durée des trajets en ville | Durée des bus | Rue qui se charge le plus |
|---|---|---|---|---|
| **12 rues (par défaut)** | -17 % ± 8 | +1,0 % ± 0,3 | +0,7 % | Rue des Cités, de 69 à 138 voitures par heure |
| 12 rues + boucle Karman | -19 % ± 8 | +1,9 % ± 0,5 | +1,6 % | Rue des Cités, de 69 à 148 |
| 13 rues, sans rue de déviation | -11 % ± 10 | -0,4 % ± 0,3 | -0,2 % | Rue Paul Doumer, de 45 à 109 |

- **La boucle soulage surtout une rue** : rue André Karman, de 90 à 36 voitures par heure. Le transit total ne baisse pas nettement plus, et les trajets dépassent l'objectif de durée.

## Ce que le chantier a changé

Par rapport à l'avant-chantier : +40 % ± 12 de transit dans les rues de quartier et +2,6 % ± 1,1 de durée. Les rues qui se chargent le plus sont Bernard et Mazoyer (de 44 à 254 voitures par heure), Édouard Poisson (de 116 à 224) et des Écoles (de 129 à 176).

## Limites

- **La part de 7 % reste incertaine.** Elle s'appuie sur deux avenues et sur des volumes par heure issus d'un modèle. Paris donne 5 à 6 %. Un comptage heure par heure à Aubervilliers trancherait.
- **Quand on lui cache une route, le modèle devine mieux en général, mais se trompe du double sur l'avenue de la Division Leclerc vers le nord-ouest** : l'écart moyen sur les vrais comptages passe de 33 à 41 %.
- **La forme de la journée vient de comptages de Paris**, à moins de 3 km, pas d'Aubervilliers. Comparée aux horaires de bus : corrélation 0,96, 12 secondes par kilomètre d'écart moyen. Le contrôle n'est pas tout à fait indépendant.
- **Mêmes départs et arrivées à toute heure.** Dans la journée, la carte montre un seul tirage ; les chiffres des plans publiés en moyennent 5. Avant 7 h et après 20 h, c'est le moins sûr.
- **Les durées de trajet ont été comparées à 6 relevés Google Maps seulement** (5 dans la fourchette, la rue du Goulet dépasse). Elles servent surtout à comparer avant et après.
- 585 adresses sur 5 139 sont dans une allée ou une résidence absente du modèle : la page prend la rue la plus proche et le dit.
- **Un seul vrai téléphone essayé.** Léo a ouvert la v77 sur son téléphone Android, à l'horizontale, sans problème le 27 décembre 2026. La v80 n'a été essayée que sur un téléphone simulé.
- Le plan recalculé par « Actualiser » reste le calcul le plus long. Voir `methode_recalcul.md`.
- Toutes les limites de la v73 restent valables. Écart médian de 20 % sur les repères gardés à part : un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 90 voitures par heure rue André Karman, sans doute trop peu.
- La solidité des deux variantes (boucle Karman, 13 rues) n'est testée que pour l'autre trafic régional et 12 autres tirages.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage. La marge affichée est alors la marge habituelle des plans publiés (médiane), pas une marge calculée pour ce cas.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- **Point de départ** : le script de la v79 relancé redonne exactement ses trajets. Les écarts viennent donc bien de la correction.
- `moteur.js` et `etats.js` sont identiques à ceux de la v79.
- **Contrôle par les bus** : corrélation 0,96 et 12 secondes par kilomètre d'écart (14 en v79).
- **6 temps de trajet relevés sur Google Maps par Systra** : 5 dans la fourchette, comme avant.
- Tests refaits : ouverture, téléphone simulé tourné, notes, chiffres mis en avant (256 contrôles), adresses et trajets, présentation et rideau, couleurs (56 combinaisons), situations, voitures animées, journée en accéléré sur ordinateur, filtres rouverts un par un, gestes au hasard (une minute sur ordinateur, autant sur téléphone simulé), « Actualiser ».
- Non refait : la journée en accéléré sur téléphone simulé. Les plans n'ont pas été cherchés de nouveau avec le nouveau trafic.

## Fichiers

- `methode_heure_de_pointe.md` : la correction de la v80. Scripts : `preparation/part_pointe/`.
- `methode_fiabilite.md` : la note de fiabilité. `fiabilite_par_comptage.csv` : la note de chaque point, avec le détail du calcul.
- `methode_journee.md` : la journée en accéléré. `methode_adresse_et_trajet.md` : adresse et trajet. `methode_animation.md` : voitures animées, rideau, présentation. Les autres `methode_*.md` viennent de la v73.
- `plan_par_rue.csv` : plan par défaut et filtres. `variantes_par_rue.csv` : les trois plans de sens uniques.
- `calcul/` : script et données, réglage refait en v80, plus `variantes_sens_uniques.json`, `profil_journee.csv` (trafic de chaque heure) et `journee/` (données et scripts de ce profil)
- `sources/` : la page (`page/`), le moteur (`moteur.js`), les données et les contrôles (`tests/`). `tirages/` : les 17 tirages de trajets. `preparation/` : traces des études.

## Faire évoluer l'outil

- **Ajouter ou corriger un comptage** : une ligne dans `calcul/points_de_comptage.csv`, puis `construire.sh`. La note est recalculée. Seuils : `calcul/reglages_note.csv`.
- **Changer la part de l'heure de pointe** : ligne `part_pointe` du même fichier, puis refaire le réglage (`methode_heure_de_pointe.md`).
- **Changer le trafic d'une heure** : une ligne dans `calcul/profil_journee.csv`, puis `bash sources/construire.sh sortie.html`. Relancer aussi l'effet heure par heure (ci-dessous), sinon la page revient à un seul tirage par heure et `construire.sh` le signale.
- **Refaire l'effet heure par heure**, après un changement de plan, de rue ou de profil : dans `sources/`, `node heures_tirages.js donnees_page.json moteur.js ../tirages quartiers_par_troncon.json ../calcul/profil_journee.csv heures_tirages.json` (environ 25 min), puis `construire.sh`.
- **Changer les chiffres mis en avant** : `sources/page/effets.js`.
- **Mettre à jour les adresses** : `sources/adresses.py` avec les fichiers récents de la Base Adresse Nationale, puis `construire.sh`.
- **Régler les deux fonctions** : `MOI` et `SORTIE` dans `sources/page/moi.js`, `R` au début de `sources/trajet.js`.
- **Changer le plan par défaut** : `defaut` dans `calcul/variantes_sens_uniques.json` (`1` = 12 rues, `1b` = avec la boucle, `1c` = 13 rues). Puis `bash sources/construire.sh sortie.html`, sans refaire le calcul.
- **Ajouter une variante** : un bloc dans ce même fichier, puis `situations.sh` et `construire.sh`.
- **Changer l'état d'une rue** (travaux, sens, fermeture) : une ligne dans `calcul/etat_des_rues.csv`, puis `situations.sh` et `construire.sh`.
- **Changer la page** : `sources/page/`, puis `construire.sh`. Structure dans `page.html`, apparence dans `style.css`, un fichier par fonction : `phrase.js` (la question en haut), `reponse.js` (la réponse), `carte.js` et `couches.js` (carte), `calques.js` (couleurs et ajouts), `animation.js`, `rideau.js`, `presentation.js`, `journee.js`, `moi.js` (adresse et trajet), `calcul.js` (lien avec le moteur).
- **Ajouter une fonction** : un nouveau fichier dans `sources/page/` et son nom dans `ordre.txt`. `construire.sh` s'arrête si un fichier est oublié.
- **Ajouter une étape à la présentation** : une ligne dans `sources/page/presentation.js`.
- **Tout refaire** : `python3` sur le script de `calcul/`, `bash sources/refaire_donnees.sh`, puis `construire.sh`. Le paquet Python `shapely` est nécessaire.
- **Contrôler** : les programmes de `sources/tests/`. La première ligne de chacun dit comment le lancer. À passer en premier : `ouverture.js`, `telephone.js` et `hasard.js` (gestes au hasard).
