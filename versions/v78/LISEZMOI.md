# Simulateur d'Aubervilliers, version 78

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v78.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

Demande de Léo du 27 décembre 2026 : montrer en premier ce qui va dans le bon sens (moins de trafic de passage, pour la sécurité et l'écologie), rester factuel dans le détail. **Le calcul du trafic et les chiffres publiés ne changent pas.**

| | Dans la v77 | Dans la v78 |
|---|---|---|
| Première page | Objectifs, durée des trajets, rues qui se chargent | Transit de quartier, voitures dans la ville, voitures dans les petites rues, avec leur marge |
| Journée en accéléré, chiffre de l'heure | Temps perdu par trajet | Transit en moins dans les rues de quartier |
| Journée en accéléré, phrase | L'heure affichée | Le bilan de 6 h à 22 h |
| Journée en accéléré, barres | Temps perdu | Transit de chaque heure, avec la part évitée en couleur |
| Journée en accéléré, couleur de la carte | Bouchons | Rues allégées et plus chargées (« Bouchons » reste au choix) |
| Présentation | « Ce plan a un coût » | L'objectif est dit au début. « Un point à discuter » garde les mêmes faits |

### Les règles suivies

- **Une baisse n'est annoncée que si elle est nette.** Sinon la page écrit « pas net ». Si le transit augmente, elle écrit qu'il augmente.
- Les trois mêmes chiffres sont montrés pour tous les plans, favorables ou non.
- La marge est toujours à côté du chiffre.
- **Rien n'est supprimé.** Une ligne « Contreparties » reste en première page. Le temps perdu, les durées, les rues plus chargées, les bus et les objectifs sont dans « Voir le détail ». L'onglet « La journée » donne tout heure par heure.
- Aucun chiffre de CO2 ou d'accidents évités : le modèle ne les calcule pas. Les repères sourcés sur la sécurité restent dans le détail.
- La baisse des voitures dans la ville dépend en partie du report vers le vélo, une hypothèse du modèle. C'est écrit sous le chiffre.

### Les nouveaux chiffres de la journée

Chaque plan est calculé pour chaque heure sur 5 tirages (`sources/heures_tirages.js`). La v77 n'en montrait qu'un.

De 6 h à 22 h, ville d'aujourd'hui, moyenne de 5 tirages ± écart type :

| Plan | Transit dans les rues de quartier | Voitures dans la ville | Heures où la baisse du transit est nette |
|---|---|---|---|
| **12 rues (par défaut)** | -13 % ± 4, environ 250 km évités | -1,7 % ± 0,3 | 16 sur 16 |
| 12 rues + boucle Karman | -13 % ± 4, environ 250 km | -1,9 % ± 0,3 | 16 sur 16 |
| 13 rues, sans rue de déviation | -11 % ± 3, environ 210 km | -1,5 % ± 0,2 | 16 sur 16 |

Un cas défavorable, montré comme tel : le projet République seul, traversée rouverte, fait monter le transit de 6 % ± 2 sur la journée. Un cas incertain : les 15 filtres dans la ville d'aujourd'hui, effet pas net sur la journée (-5 % ± 6).

## Les trois plans de sens uniques, ville d'aujourd'hui, heure de pointe

Estimations du modèle, moyenne de 5 tirages ± écart type.

| Plan | Transit de quartier | Durée des trajets en ville | Durée des bus | Rue qui se charge le plus |
|---|---|---|---|---|
| **12 rues (par défaut)** | -17 % ± 7 | +1,0 % ± 0,5 | +0,6 % | Rue des Cités, de 89 à 183 voitures par heure |
| 12 rues + boucle Karman | -18 % ± 8 | +2,3 % ± 1,0 | +2,1 % | Rue des Cités, de 89 à 185 |
| 13 rues, sans rue de déviation | -13 % ± 5 | -0,3 % ± 0,4 | +0,2 % | Rue Paul Doumer, de 57 à 133 |

- **La boucle soulage surtout une rue** : rue André Karman, de 128 à 47 voitures par heure. Le transit total ne baisse pas nettement plus, et les trajets dépassent l'objectif de durée.
- **Avec une fermeture définitive de la traversée**, aucun des trois plans ne ramène nettement le transit sous celui de la traversée rouverte. Les chiffres sont dans `regle_choix_du_plan.md`.

## Ce que le chantier a changé

La présentation compare la ville d'aujourd'hui à l'avant-chantier : +22 % ± 10 de transit dans les rues de quartier et +3,7 % ± 0,7 de durée. Les rues qui se chargent le plus sont Bernard et Mazoyer (de 64 à 271 voitures par heure), Édouard Poisson (de 130 à 251) et Chapon (de 163 à 213).

## Limites

- **La forme de la journée vient de comptages de Paris**, à moins de 3 km, pas d'Aubervilliers. Comparée aux horaires de bus : corrélation 0,96, 14 secondes par kilomètre d'écart moyen. Le contrôle n'est pas tout à fait indépendant.
- **Mêmes départs et arrivées à toute heure.** Dans la journée, la carte montre un seul tirage ; les chiffres des plans publiés en moyennent 5. Avant 7 h et après 20 h, c'est le moins sûr.
- **Les durées de trajet n'ont pas été comparées à de vrais trajets en voiture.** Elles servent surtout à comparer avant et après.
- 585 adresses sur 5 139 sont dans une allée ou une résidence absente du modèle : la page prend la rue la plus proche et le dit.
- **Un seul vrai téléphone essayé.** Léo a ouvert la v77 sur son téléphone Android, à l'horizontale, sans problème le 27 décembre 2026. La v78 n'a été essayée que sur un téléphone simulé.
- Le plan recalculé par « Actualiser » reste le calcul le plus long. Voir `methode_recalcul.md`.
- Toutes les limites de la v73 restent valables. Écart médian de 35 % sur les repères gardés à part : un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 128 voitures par heure rue André Karman, sans doute trop peu.
- La solidité des deux nouvelles variantes face aux autres hypothèses n'est pas testée.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage. La marge affichée est alors la marge habituelle des plans publiés (médiane), pas une marge calculée pour ce cas.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- Le moteur, les plans et tous les résultats publiés sont ceux de la v77, à l'identique. Seuls s'ajoutent les effets heure par heure (`heuresTirages`) et la liste des petites rues.
- À l'heure de pointe, les nouveaux effets heure par heure redonnent les résultats publiés. `construire.sh` le vérifie à chaque fois.
- **`tests/effets.js` (nouveau)** : pour chaque plan, dans les deux situations du menu, à l'heure de pointe, en journée et dans la vue de la journée, il refait la règle à partir des tirages. Aucune baisse n'est annoncée sans être nette, chaque hausse est dite, la marge est toujours écrite. Le projet République sert de cas défavorable.
- Refaits et passés, sur ordinateur et téléphone simulé : journée en accéléré, présentation et rideau, adresses et trajets, couleurs, voitures animées, situations, « Actualiser », ouverture, téléphone tourné, gestes au hasard.
- Corrigé au passage : sur un petit téléphone, journée ouverte et carte réduite, la carte n'avait plus que 80 points de haut. Elle en garde 240.
- Aucune requête réseau, rien d'écrit dans le navigateur.

## Fichiers

- `methode_journee.md` : la journée en accéléré. `methode_adresse_et_trajet.md` : adresse et trajet. `methode_animation.md` : voitures animées, rideau, présentation. Les autres `methode_*.md` viennent de la v73.
- `plan_par_rue.csv` : plan par défaut et filtres. `variantes_par_rue.csv` : les trois plans de sens uniques.
- `calcul/` : script et données de la v73, inchangés, plus `variantes_sens_uniques.json`, `profil_journee.csv` (trafic de chaque heure) et `journee/` (données et scripts de ce profil)
- `sources/` : la page (`page/`), le moteur (`moteur.js`), les données et les contrôles (`tests/`). `tirages/` : les 17 tirages de trajets. `preparation/` : traces des études.

## Faire évoluer l'outil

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
