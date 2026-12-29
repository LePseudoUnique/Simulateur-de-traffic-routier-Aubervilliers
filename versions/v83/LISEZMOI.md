# Simulateur d'Aubervilliers, version 83

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v83.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

Version préparée pour la réunion du 18 janvier à la mairie. Elle part de la v82.1. **Le trafic est recalculé : les chiffres de la v82 ne sont plus à jour.** Les plans, eux, ont les mêmes rues.

- **Le quai Adrien Agnés n'est plus traité comme une petite rue.** Vers le sud, à l'heure de pointe, le modèle y compte 309 voitures par heure au lieu de 105. L'étude Systra en donne 500. Il en manque donc encore.
- **La rue du Landy est à double sens** entre la rue du Port et la rue Heurtault, comme OpenStreetMap depuis le 25 décembre 2026. À confirmer sur place.
- **Cinq volumes lus sur la carte de Systra ne servent plus au réglage** : ils s'arrêtent en pleine rue, sans comptage. Ils restent affichés et notés.
- **Les corrections du réseau sont dans un tableau**, `calcul/corrections_rues.csv`, avec leur source. Mode d'emploi : `methode_corrections_rues.md`.
- **Tout est refait** : réglage, 17 tirages, plans, solidité, journée heure par heure, CO2 et accidents.
- **Accidents** : la forme dit la gravité, et les cercles de « Par zone » ne se chevauchent plus.
- **Voitures animées** : réparation de la v82.1 reprise.

### Avant / après, heure de pointe

Moyenne de 5 tirages ± écart type. La fermeture définitive et le chantier sont comparés à la traversée rouverte.

| Transit dans les rues de quartier | v82 | v83 |
|---|---|---|
| **12 rues, aujourd'hui** | -17 % ± 8 | **-20 % ± 6** (net) |
| 12 rues + boucle Karman, aujourd'hui | -19 % ± 8 | -22 % ± 10 (net) |
| **13 rues, aujourd'hui** | -11 % ± 10 | **-16 % ± 6** (net) |
| 15 filtres, aujourd'hui | -5 % ± 5 (pas net) | -7 % ± 8 (pas net) |
| 35 filtres, aujourd'hui | -32 % ± 18 | -43 % ± 6 (net) |
| Traversée rouverte, avec les 12 rues | -12 % ± 7 | -17 % ± 8 (net) |
| Chantier seul, sans plan | +40 % ± 12 | +42 % ± 21 (net) |
| Fermeture définitive, sans plan | +42 % ± 10 | +41 % ± 23 (net) |
| **Fermeture définitive, avec les 12 rues** | +13 % ± 8 (net) | **+9 % ± 15 (pas net)** |

**À retenir pour la mairie :**

- Les 12 rues restent un bon choix dans la ville d'aujourd'hui. Le transit baisse dans les 11 jeux d'hypothèses. Mais les trois objectifs du projet ne sont jamais atteints tous ensemble : la page écrit toujours « Résultat fragile ».
- **Si la traversée reste fermée pour toujours, elles ne suffisent probablement pas.** La page affiche +9 % ± 15, « pas net », sur 5 tirages. Sur les 12 autres tirages, la hausse est de **+31 % ± 18** avec les 12 rues et de +64 % ± 18 sans plan. Les 12 rues font mieux que rien dans les 17 tirages, mais le transit augmente quand même dans 14 sur 17. À dire à la mairie : les 5 tirages affichés sont plutôt optimistes pour cette situation.
- Pour la ville d'aujourd'hui, les 12 autres tirages confirment les plans : -23 % ± 5 avec les 12 rues, -19 % ± 5 avec les 13 rues, en baisse dans les 17.
- Les effets du chantier et de la fermeture gardent la même moyenne sur les 5 tirages affichés, mais leur marge a doublé.

### 12 ou 13 rues

Ville d'aujourd'hui, heure de pointe.

| | 12 rues | 13 rues |
|---|---|---|
| Transit de quartier | -20,5 % ± 6,3 | -16,2 % ± 5,8 |
| Durée des trajets en ville | +0,5 % ± 1,1 | -0,8 % ± 0,8 |
| Transit, selon les 11 jeux | -12 à -23 % | -13 à -21 % |
| Objectif de 15 % de transit en moins | atteint dans 10 jeux sur 11 | atteint dans 9 jeux sur 11 |
| Les trois objectifs ensemble | 0 sur 11 | 0 sur 11 |

**Les 13 rues sont plus convaincantes qu'en v82** : leur baisse est maintenant nette. L'écart entre les deux plans est plus petit que la marge. Les 12 rues restent affichées à l'ouverture, selon le choix de Léo du 27 décembre 2026.

### Où vont les voitures, ville d'aujourd'hui

| Plan | Grands axes | Rues collectrices | Petites rues |
|---|---|---|---|
| 12 rues | +0,2 % ± 0,3 | -4,2 % ± 2,4 | -6,2 % ± 2,0 |
| 13 rues | 0,0 % ± 0,5 | -1,0 % ± 3,6 | -4,9 % ± 1,6 |

Si la traversée ferme pour toujours, c'est l'inverse, même avec les 12 rues : +9,7 % dans les petites rues et -4,7 % sur les grands axes, par rapport à la traversée rouverte.

Une recherche de plan qui charge moins les petites rues n'a pas trouvé mieux : `regle_choix_du_plan.md`, note v83.

### Le modèle est-il plus juste ?

En partie. Il suit mieux les points du réglage et la plupart des autres. **Mais un contrôle devient moins bon** : quand on cache une route au modèle, l'écart médian sur 13 points passe de 20 à 33 %, au-dessus des 25 % visés. Ce contrôle est maintenant affiché comme échoué. Sur les mêmes points, l'écart moyen baisse de 34 à 30 %, et de 41 à 31 % sur les 6 vrais comptages. Tableau complet : `methode_corrections_rues.md`.

## CO2 et accidents

**La page estime le CO2 et les accidents corporels potentiellement évités**, pour chaque plan et pour chaque rue modifiée. Le détail est dans Résultats, « CO2 et accidents ». Méthode et sources : `methode_co2_accidents.md`.

**Aucun plan publié ne donne de gain certain.** La première page le dit, et renvoie à l'estimation. Un gain y apparaît seulement s'il est net et s'il reste une baisse sans aucun trajet supposé passer au vélo, au bus ou à la ligne 15.

Ville d'aujourd'hui, par jour de 6 h à 22 h, moyenne de 5 tirages ± marge :

| Plan | CO2 | CO2 sans aucun report | Accidents par an, sur 125 |
|---|---|---|---|
| 12 rues (par défaut) | -1,4 t ± 0,3 | +0,6 t ± 0,3 | -0,5 ± 0,6 (pas net) |
| 12 rues + boucle Karman | -1,3 t ± 0,2 | +0,8 t ± 0,2 | -1,0 ± 0,6 (pas net) |
| 13 rues | -1,7 t ± 0,2 | +0,4 t ± 0,2 | -0,4 ± 0,5 (pas net) |
| 15 filtres | -2,4 t ± 0,1 | +1,0 t ± 0,2 | -1,5 ± 0,5 (net, mais +0,3 sans aucun report) |
| 15 filtres et 20 km/h | -2,2 t ± 0,1 | +1,4 t ± 0,2 | -2,1 ± 0,5 (net, mais trafic déplacé possible) |
| 35 filtres | -0,1 t ± 0,3 (pas net) | +9,3 t ± 0,5 | -1,2 ± 3,4 (pas net) |
| 35 filtres et 20 km/h | 0,0 t ± 0,3 (pas net) | +9,8 t ± 0,5 | -1,2 ± 3,3 (pas net) |

Repère : les voitures émettent environ 36 t par jour dans la ville. La baisse de CO2 vient donc des trajets supposés abandonner la voiture. Sans eux, les détours font rouler un peu plus.

## Les trois plans de sens uniques, ville d'aujourd'hui, heure de pointe

| Plan | Transit de quartier | Durée des trajets en ville | Durée des bus | Rue qui se charge le plus |
|---|---|---|---|---|
| **12 rues (par défaut)** | -20 % ± 6 | +0,5 % ± 1,1 | +0,7 % | Rue Solférino, de 12 à 91 voitures par heure |
| 12 rues + boucle Karman | -22 % ± 10 | +1,6 % ± 0,9 | +2,0 % | Rue Solférino, de 12 à 102 |
| 13 rues, sans rue de déviation | -16 % ± 6 | -0,8 % ± 0,8 | 0,0 % | Rue Paul Doumer, de 39 à 96 |

- Avec les 12 rues, la rue des Cités passe de 70 à 138 voitures par heure et la rue Ernest Prévost de 143 à 183.
- **La boucle soulage surtout une rue** : rue André Karman, de 89 à 34 voitures par heure. Le transit total ne baisse pas nettement plus, et les trajets dépassent l'objectif de +1,5 %.

## Ce que le chantier a changé

Par rapport à l'avant-chantier : +42 % ± 21 de transit dans les rues de quartier et +2,6 % ± 0,9 de durée. La rue qui se charge le plus est Bernard et Mazoyer (de 52 à 250 voitures par heure). Les quais Lucien Lefranc (de 548 à 691) et Adrien Agnés (de 508 à 622, deux sens) prennent aussi une partie du trafic dévié.

## Rappel des versions précédentes

- **v82.1** : voitures animées réparées.
- **v82** : partage et fiche à imprimer, grands axes d'abord, pourcentages partout, plus de bilan des commerces en première page.
- **v81** : CO2 et accidents. Modifier une rue à la main ne retire plus de trajets d'office.
- **v80** : la part de la journée dans l'heure de pointe passe de 8,5 % à 7 %. `methode_heure_de_pointe.md`

## Limites

- **Défaut connu, corrigé dans la v84** : en première page, un gain de CO2 ou d'accidents peut s'afficher alors que, sans aucun trajet reporté, la baisse est plus petite que sa marge. Cela concerne surtout des combinaisons réglées à la main. Aucun plan publié de la v83 n'affiche de gain, dans les trois situations.
- **CO2 et accidents sont des ordres de grandeur.** Les accidents ne suivent que le trafic : ni la baisse de la vitesse, ni les travaux sur la rue, ni les vélos en plus. Ils sont comptés dans la ville seulement.
- **Rues encore mal suivies vers une seule direction** : rue Heurtault vers le sud (77 voitures par heure pour 480 selon Systra), boulevard de la Commanderie (56 pour 535), rue de Crèvecœur vers l'est (25 pour 230). La cause n'est pas trouvée. Aucune n'a été forcée pour coller aux chiffres.
- **Deux lectures de la carte Systra sont peut-être fausses** et n'ont pas été corrigées : rue Charles Tillon (les deux sens du soir semblent échangés) et boulevard de la Commanderie (le sens de la flèche).
- **La rue du Landy à double sens** vient d'OpenStreetMap seulement. Si c'est faux sur place, mettre `actif` à 0 dans `calcul/corrections_rues.csv` et tout refaire.
- **La part de 7 % reste incertaine.** Elle s'appuie sur deux avenues et sur des volumes par heure issus d'un modèle. Paris donne 5 à 6 %. Un comptage heure par heure à Aubervilliers trancherait.
- **Quand on lui cache une route, le modèle se trompe encore trop** : 33 % d'écart médian sur 13 points (20 % en v82, 25 % visés). Ce contrôle porte sur un seul tirage.
- **La forme de la journée vient de comptages de Paris**, à moins de 3 km, pas d'Aubervilliers. Comparée aux horaires de bus : corrélation 0,96, 13 secondes par kilomètre d'écart moyen. Le contrôle n'est pas tout à fait indépendant.
- **Mêmes départs et arrivées à toute heure.** Dans la journée, la carte montre un seul tirage ; les chiffres des plans publiés en moyennent 5. Avant 7 h et après 20 h, c'est le moins sûr.
- **Les durées de trajet ont été comparées à 6 relevés Google Maps seulement** (5 dans la fourchette, la rue du Goulet dépasse). Elles servent surtout à comparer avant et après.
- 585 adresses sur 5 139 sont dans une allée ou une résidence absente du modèle : la page prend la rue la plus proche et le dit.
- **Un seul vrai téléphone essayé.** Léo a ouvert la v77 sur son téléphone Android, à l'horizontale, sans problème le 27 décembre 2026. La v83 n'a été essayée que sur un téléphone simulé.
- Le plan recalculé par « Actualiser » reste le calcul le plus long. Voir `methode_recalcul.md`.
- Toutes les limites de la v73 restent valables. Un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 90 voitures par heure rue André Karman, sans doute trop peu.
- La solidité de la variante avec la boucle Karman n'a pas été refaite.
- **Le lien de partage** donne les chiffres de la version ouverte : une autre version peut donner d'autres chiffres, et la page le dit.
- **Un code, pas un lien, tant que l'outil n'est pas en ligne** : il faut envoyer le fichier avec.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage. La marge affichée est alors la marge habituelle des plans publiés (médiane), pas une marge calculée pour ce cas.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- **Le programme du trafic n'a pas changé** : `moteur.js`, `etats.js` et `situations.js` sont ceux de la v82. Seules les données changent. Avant correction, le calcul redonnait à l'identique les cinq tirages et les plans publiés de la v80.
- **Deux contrôles de plus à connaître** : la route cachée échoue (voir plus haut), et 12 autres tirages donnent une hausse plus forte pour la fermeture définitive.
- **Horaires de bus** : corrélation 0,96, 12,6 secondes par kilomètre d'écart (12,1 en v80). Le retard des bus n'a pas été recalé.
- **31 passages de contrôle sur la page livrée, sans erreur** : ouverture, téléphone simulé tourné, chiffres mis en avant (256), CO2 et accidents (121), partage et fiche (174), types de rue (274), formes et zones des accidents, voitures animées, adresse et trajet, note de fiabilité, couleurs, présentation et rideau, situations et « Actualiser », journée en accéléré, gestes au hasard (829 gestes, 0 problème).
- `origines_par_commune.csv` a été refait : le fichier livré jusqu'à la v82.1 datait d'un ancien calcul. La page, elle, affichait les bons chiffres.
- Impression essayée avec Chromium seulement : à vérifier une fois avec le navigateur et l'imprimante utilisés pour la réunion.
- Aucune requête réseau, rien d'écrit dans le navigateur.

## Fichiers

- `methode_corrections_rues.md` : les corrections du réseau (v83) et leur effet sur les comptages.
- `methode_partage_et_fiche.md` : lien et fiche. `methode_types_de_rues.md` : grands axes, collectrices, petites rues, pourcentages.
- `methode_co2_accidents.md` : le CO2 et les accidents. Paramètres : `calcul/parametres_co2_accidents.json`.
- `methode_heure_de_pointe.md` : la correction de la v80. Scripts : `preparation/part_pointe/`.
- `methode_fiabilite.md` : la note de fiabilité. `fiabilite_par_comptage.csv` : la note de chaque point, avec le détail du calcul.
- `methode_journee.md` : la journée en accéléré. `methode_adresse_et_trajet.md` : adresse et trajet. `methode_animation.md` : voitures animées, rideau, présentation. Les autres `methode_*.md` viennent de la v73.
- `plan_par_rue.csv` : plan par défaut et filtres. `variantes_par_rue.csv` : les trois plans de sens uniques.
- `calcul/` : script et données, réglage refait en v83, plus `variantes_sens_uniques.json`, `profil_journee.csv` (trafic de chaque heure) et `journee/` (données et scripts de ce profil)
- `sources/` : la page (`page/`), le moteur (`moteur.js`), les données et les contrôles (`tests/`). `tirages/` : les 17 tirages de trajets. `preparation/` : traces des études.

## Faire évoluer l'outil

- **Corriger une rue mal décrite dans OpenStreetMap** (catégorie, sens manquant) : une ligne dans `calcul/corrections_rues.csv`, puis « Tout refaire ».
- **Changer la forme d'une gravité, ou la taille des zones d'accidents** : `GRAV` et `ZONE` dans `sources/page/victimes.js`.
- **Ajouter ou corriger un comptage** : une ligne dans `calcul/points_de_comptage.csv`, puis `construire.sh`. La note est recalculée. Seuils : `calcul/reglages_note.csv`.
- **Changer la part de l'heure de pointe** : ligne `part_pointe` du même fichier, puis refaire le réglage (`methode_heure_de_pointe.md`).
- **Changer le trafic d'une heure** : une ligne dans `calcul/profil_journee.csv`, puis `bash sources/construire.sh sortie.html`. Relancer aussi l'effet heure par heure (ci-dessous), sinon la page revient à un seul tirage par heure et `construire.sh` le signale.
- **Refaire l'effet heure par heure**, après un changement de plan, de rue ou de profil : dans `sources/`, `node heures_tirages.js donnees_page.json moteur.js ../tirages quartiers_par_troncon.json ../calcul/profil_journee.csv heures_tirages.json` (environ 25 min), puis `construire.sh`.
- **Refaire le CO2 et les accidents**, après un changement de trafic, de plan ou de rue : quatre commandes à la fin de `methode_co2_accidents.md` (environ 1 h 30).
- **Changer un facteur d'émission ou un exposant** : `calcul/parametres_co2_accidents.json`, puis les mêmes commandes.
- **Refaire la solidité**, après un changement de trafic ou de plan. Pour les 13 rues, depuis le dossier de la version : `node sources/sensibilite.js preparation/part_pointe/sensibilite/jeux.json sources/moteur.js preparation/part_pointe/sensibilite/plan_13_rues.json sources/plan2/rend.json sources/plan2/sensibilite_1c.json` (15 à 30 min) ; pour les 12 rues, `plan_12_rues.json` et `sensibilite.json`, puis `construire.sh`. Un calcul périmé n'est pas repris.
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
- **Tout refaire**, dans l'ordre : le script de `calcul/`, les 17 tirages (`preparation/part_pointe/LISEZMOI.md`), `bash sources/refaire_donnees.sh`, `python3 preparation/origines_par_commune.py sources/base/donnees_v62.json origines_par_commune.csv`, la solidité, l'effet heure par heure, le CO2 et les accidents, puis `construire.sh`. Compter environ 4 heures sur 4 cœurs. Le paquet Python `shapely` est nécessaire.
- **Contrôler** : les programmes de `sources/tests/`. La première ligne de chacun dit comment le lancer. À passer en premier : `ouverture.js`, `telephone.js` et `hasard.js` (gestes au hasard).
