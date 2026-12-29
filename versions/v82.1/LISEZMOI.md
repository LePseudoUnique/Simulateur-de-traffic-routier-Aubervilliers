# Simulateur d'Aubervilliers, version 82.1

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v82.1.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change depuis la v82

Correction de l'affichage seulement, demandée par Léo le 27 décembre 2026. **Le calcul, les plans et les chiffres sont ceux de la v82.**

- **Voitures figées** : avec « Voitures des habitants » ou « Origine des voitures », l'animation s'arrêtait sans effacer ses derniers points, qui restaient à l'ancienne échelle. Ils sont effacés.
- **Voitures disparues** : changer de plan ou d'heure dans ces deux couleurs faisait disparaître les voitures pour de bon. Elles reviennent.
- **Voitures roses et bleu-vert** : visibles 12 et 8 secondes au lieu de 5 et 1, et « Revoir les changements » les rejoue. `methode_animation.md`

Seul fichier de page modifié : `sources/page/animation.js`. Durées : `ANIM`, au début de ce fichier. Contrôles ajoutés : `sources/tests/animation_couleurs.js` et `animation_rejouer.js`.

## Rappel de la v82

Version préparée pour la réunion du 18 janvier à la mairie. **Le calcul du trafic et les plans ne changent pas** : les chiffres de la v81 restent valables.

- **« Partager »** : un lien (ou un code, quand l'outil est ouvert comme un fichier) qui rouvre le scénario affiché. Il contient la ville, le plan, les rues modifiées et le moment, jamais les adresses tapées.
- **Fiche d'une page à imprimer**, depuis « Partager » : plan, carte, chiffres avec leur marge, rues modifiées, contreparties, CO2 et accidents. `methode_partage_et_fiche.md`
- **Les grands axes d'abord** : l'évolution sur les grands axes, les rues collectrices et les petites rues est donnée côte à côte, et la page dit si le plan va dans ce sens. Une hausse sur les grands axes n'est plus comptée comme un défaut. `methode_types_de_rues.md`
- **Un pourcentage pour chaque « de X à Y voitures »**, avec un astérisque si la rue avait peu de voitures au départ.
- **Commerces** : plus aucun bilan en première page, bon ou mauvais. Le tableau complet, hausses et baisses, reste dans l'onglet Commerces.
- **Filtres « fragiles »** : Comparer montre quel objectif échoue. Un trajet un peu plus long fait partie du principe des filtres, mais l'objectif n'a pas été assoupli et l'échec reste affiché.
- **Textes et contrôles anciens corrigés** : guide, fiches de sources, contrôles I11 et V05. Aucun seuil n'a été élargi. Un contrôle qui échoue donne sa raison.
- **Plan à l'ouverture : toujours les 12 rues** (choix de Léo, 27 décembre 2026). La v80 n'a pas confirmé les 13 rues, voir ci-dessous.

### 12 ou 13 rues

Ville d'aujourd'hui, heure de pointe. La solidité des 13 rues est nouvelle : mêmes 11 jeux d'hypothèses que les autres plans.

| | 12 rues | 13 rues |
|---|---|---|
| Transit de quartier | -16,7 % ± 8,4 | -10,6 % ± 9,7 (net de justesse) |
| Durée des trajets en ville | +1,0 % ± 0,3 | -0,4 % ± 0,3 |
| Transit, selon les 11 jeux | -13 à -20 % | -10 à -16 % |
| Objectif de 15 % de transit en moins | atteint dans 8 jeux sur 11 | atteint dans 2 jeux sur 11 |
| Les trois objectifs ensemble | 0 sur 11 | 0 sur 11 |

### Où vont les voitures, ville d'aujourd'hui

| Plan | Grands axes | Rues collectrices | Petites rues |
|---|---|---|---|
| 12 rues | +0,2 % ± 0,4 | -1,8 % ± 1,8 | -6,4 % ± 1,2 |
| 13 rues | -0,3 % ± 0,5 | +0,3 % ± 2,9 | -5,1 % ± 1,7 |

Si la traversée ferme pour toujours, c'est l'inverse, même avec les 12 rues : +8,9 % dans les petites rues et -5,6 % sur les grands axes, par rapport à la traversée rouverte.

## Rappel de la v81 : CO2 et accidents

**La page estime le CO2 et les accidents corporels potentiellement évités**, pour chaque plan et pour chaque rue modifiée. Le détail est dans Résultats, « CO2 et accidents ». Méthode et sources : `methode_co2_accidents.md`.

**Aucun plan publié ne donne de gain certain.** La première page le dit, et renvoie à l'estimation. Un gain y apparaît seulement s'il est net et s'il reste une baisse sans aucun trajet supposé passer au vélo, au bus ou à la ligne 15.

Ville d'aujourd'hui, par jour de 6 h à 22 h, moyenne de 5 tirages ± marge :

| Plan | CO2 | CO2 sans aucun report | Accidents par an, sur 124 |
|---|---|---|---|
| 12 rues (par défaut) | -1,4 t ± 0,2 | +0,6 t ± 0,2 | -0,4 ± 0,5 (pas net) |
| 12 rues + boucle Karman | -1,3 t ± 0,2 | +0,8 t ± 0,2 | -1,0 ± 0,6 (pas net) |
| 13 rues | -1,7 t ± 0,1 | +0,4 t ± 0,1 | -0,4 ± 0,4 (pas net) |
| 15 filtres | -2,4 t ± 0,2 | +1,0 t ± 0,2 | -1,5 ± 0,5 (net, mais +0,2 sans aucun report) |
| 15 filtres et 20 km/h | -2,2 t ± 0,2 | +1,4 t ± 0,2 | -2,1 ± 0,6 (net, mais trafic déplacé possible) |
| 35 filtres | -0,4 t ± 0,2 | +9,4 t ± 0,9 | -1,0 ± 3,7 (pas net) |
| 35 filtres et 20 km/h | -0,3 t ± 0,2 (pas net) | +10,0 t ± 0,9 | -1,1 ± 3,5 (pas net) |

Repère : les voitures émettent environ 35 t par jour dans la ville. La baisse de CO2 vient donc des trajets supposés abandonner la voiture. Sans eux, les détours font rouler un peu plus.

**Modifier une rue à la main ne retire plus de trajets d'office.** Jusqu'à la v80, chaque rue modifiée retirait 1,2 % des trajets en voiture (3,5 % au plus), sans source. Exemple, rue des Cités fermée, sans plan, heure de pointe :

| | v80 | v81 |
|---|---|---|
| Voitures dans la ville | -0,73 % | -0,14 % |
| Trajets en voiture, par heure | -58,5 | -1,1 |
| Transit dans les rues de quartier | -4,3 % | -4,8 % |

Les plans publiés ne changent pas.

## Rappel de la v80 : le trafic de l'heure de pointe

La part de la journée dans l'heure de pointe est passée de 8,5 % à 7 %.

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

- **CO2 et accidents sont des ordres de grandeur.** Les accidents ne suivent que le trafic : ni la baisse de la vitesse, ni les travaux sur la rue, ni les vélos en plus. Ils sont comptés dans la ville seulement.
- **Rue du Landy, entre la rue du Port et la rue Heurtault** : le modèle la garde en sens unique vers l'est. OpenStreetMap l'a remise à double sens le 25 décembre 2026 (https://www.openstreetmap.org/way/23652155). À vérifier sur place, puis à corriger dans `calcul/etat_des_rues.csv`.
- **La part de 7 % reste incertaine.** Elle s'appuie sur deux avenues et sur des volumes par heure issus d'un modèle. Paris donne 5 à 6 %. Un comptage heure par heure à Aubervilliers trancherait.
- **Quand on lui cache une route, le modèle devine mieux en général, mais se trompe du double sur l'avenue de la Division Leclerc vers le nord-ouest** : l'écart moyen sur les vrais comptages passe de 33 à 41 %.
- **La forme de la journée vient de comptages de Paris**, à moins de 3 km, pas d'Aubervilliers. Comparée aux horaires de bus : corrélation 0,96, 12 secondes par kilomètre d'écart moyen. Le contrôle n'est pas tout à fait indépendant.
- **Mêmes départs et arrivées à toute heure.** Dans la journée, la carte montre un seul tirage ; les chiffres des plans publiés en moyennent 5. Avant 7 h et après 20 h, c'est le moins sûr.
- **Les durées de trajet ont été comparées à 6 relevés Google Maps seulement** (5 dans la fourchette, la rue du Goulet dépasse). Elles servent surtout à comparer avant et après.
- 585 adresses sur 5 139 sont dans une allée ou une résidence absente du modèle : la page prend la rue la plus proche et le dit.
- **Un seul vrai téléphone essayé.** Léo a ouvert la v77 sur son téléphone Android, à l'horizontale, sans problème le 27 décembre 2026. La v82 n'a été essayée que sur un téléphone simulé.
- Le plan recalculé par « Actualiser » reste le calcul le plus long. Voir `methode_recalcul.md`.
- Toutes les limites de la v73 restent valables. Écart médian de 20 % sur les repères gardés à part : un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 90 voitures par heure rue André Karman, sans doute trop peu.
- La solidité de la variante avec la boucle Karman n'est testée que pour l'autre trafic régional et 12 autres tirages.
- **Le lien de partage** donne les chiffres de la version ouverte : une autre version peut donner d'autres chiffres, et la page le dit.
- **Un code, pas un lien, tant que l'outil n'est pas en ligne** : il faut envoyer le fichier avec.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage. La marge affichée est alors la marge habituelle des plans publiés (médiane), pas une marge calculée pour ce cas.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- **Trafic, plans et tirages identiques à la v81** : `moteur.js`, `etats.js`, les tirages et les résultats publiés n'ont pas été touchés.
- `tests/types.js` (nouveau, 274 contrôles) : l'évolution par type de rue est celle des tirages publiés, pour 21 cas, et chaque rue de la fiche a son pourcentage.
- `tests/partage.js` (nouveau, 174 contrôles) : une seule page A4 pour chaque plan et chaque situation, lien rouvert à l'identique, aucune adresse dans le lien ni la fiche, liens abîmés refusés.
- **Solidité des 13 rues** : le même calcul retrouve exactement les résultats publiés des quatre plans de filtres.
- Refaits sur la page livrée, sans erreur : ouverture, téléphone simulé tourné, chiffres mis en avant (256), CO2 et accidents (121), adresse et trajet, note de fiabilité, couleurs (56 combinaisons, ordinateur et téléphone), présentation et rideau, voitures animées, situations et « Actualiser », journée en accéléré (version courte sur téléphone), gestes au hasard (793 gestes, 0 problème).
- Impression essayée avec Chromium seulement : à vérifier une fois avec le navigateur et l'imprimante utilisés pour la réunion.
- Aucune requête réseau, rien d'écrit dans le navigateur.

## Fichiers

- `methode_partage_et_fiche.md` : lien et fiche. `methode_types_de_rues.md` : grands axes, collectrices, petites rues, pourcentages.
- `methode_co2_accidents.md` : le CO2 et les accidents. Paramètres : `calcul/parametres_co2_accidents.json`.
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
- **Refaire le CO2 et les accidents**, après un changement de trafic, de plan ou de rue : quatre commandes à la fin de `methode_co2_accidents.md` (environ 1 h 30).
- **Changer un facteur d'émission ou un exposant** : `calcul/parametres_co2_accidents.json`, puis les mêmes commandes.
- **Refaire la solidité des 13 rues**, après un changement de trafic ou de plan, depuis le dossier de la version : `node sources/sensibilite.js preparation/part_pointe/sensibilite/jeux.json sources/moteur.js preparation/part_pointe/sensibilite/plan_13_rues.json sources/plan2/rend.json sources/plan2/sensibilite_1c.json` (30 min), puis `construire.sh`. Un calcul périmé n'est pas repris.
- **Changer la fiche imprimée** : `sources/page/imprimer.js`. **Le lien** : `partage.js`. **Le guide** : `guide.js`. **Les textes des sources et des contrôles** : `sources/textes.py`.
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
