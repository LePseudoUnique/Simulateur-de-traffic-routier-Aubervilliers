# Simulateur d'Aubervilliers, version 77

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v77.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

Aucune nouvelle fonction. La v77 est une revue complète : bugs, rapidité, rangement du code. **Aucun chiffre publié ne change** (voir « Vérifications »).

### Bugs corrigés

| Dans la v76 | Dans la v77 |
|---|---|
| Téléphone tenu à l'horizontale : la carte disparaissait (hauteur nulle) et restait minuscule une fois le téléphone redressé | La carte est à gauche, la phrase et les résultats à droite. La ville se recadre quand on tourne le téléphone |
| Cliquer sur un bouton de la fiche d'une rue pouvait provoquer une erreur après une étape de la présentation | La fiche se ferme quand la présentation commence |
| Quitter la présentation obligeait à attendre la fin de tous les calculs préparés d'avance | La demande de l'habitant passe toujours en premier |
| Les voitures animées pouvaient rester cachées après deux recadrages rapprochés | Corrigé |
| « Actualiser » additionnait ses tirages dans un ordre qui dépendait du nombre de cœurs de l'appareil | L'ordre est toujours le même |

### Rapidité

Mesures sur la machine d'essai (4 cœurs). « Téléphone simulé » : écran d'un Pixel 7, affichage ralenti 4 fois. Les calculs du modèle, eux, n'y sont pas ralentis : un vrai téléphone sera plus lent.

| | v76 | v77 |
|---|---|---|
| Premier résultat, ordinateur | 15 s | 0,5 s |
| Premier résultat, téléphone simulé | 16,5 s | 2 s |
| Changer de plan, ordinateur | 14 s | 3 s |
| Voitures animées, téléphone simulé | 24 images par seconde | 52 à 60 images par seconde |
| Journée entière, téléphone simulé | 30 s | 21 s |
| « Actualiser », deux essais sur ordinateur | 148 s et 130 s | 127 s et 122 s |
| Poids de la page | 5,4 Mo | 5,1 Mo |

- Le premier résultat est calculé une fois, à la construction de la page, avec le même moteur. La page s'ouvre sans attendre.
- La situation de départ n'est plus recalculée à chaque changement, et un résultat déjà vu revient tout de suite.
- Un calcul jamais affiché (la version « en journée » faite en plus à chaque fois) a été retiré de la page.
- Si l'appareil ne suit pas, les voitures sont dessinées un peu moins finement, sans en retirer.

### Code

- `sources/ui.html` faisait toute la page. Elle est maintenant découpée dans `sources/page/`, un fichier par fonction, dans l'ordre de `ordre.txt`, avec une présentation lisible.
- Les noms de fichiers n'ont plus de numéro de version : `moteur.js`, `donnees_page.json`, `construire.sh`, `situations.sh`.
- Les programmes et données que plus rien n'utilisait sont retirés. Ils restent dans la v76.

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
- **Mêmes départs et arrivées à toute heure**, et un seul tirage par heure. Avant 7 h et après 20 h, c'est le moins sûr.
- **Les durées de trajet n'ont pas été comparées à de vrais trajets en voiture.** Elles servent surtout à comparer avant et après.
- 585 adresses sur 5 139 sont dans une allée ou une résidence absente du modèle : la page prend la rue la plus proche et le dit.
- **Pas d'essai sur un vrai téléphone Android.** Les essais sont faits sur un téléphone simulé, avec un processeur ralenti 4 fois.
- Le plan recalculé par « Actualiser » reste le calcul le plus long. Voir `methode_recalcul.md`.
- Toutes les limites de la v73 restent valables. Écart médian de 35 % sur les repères gardés à part : un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 128 voitures par heure rue André Karman, sans doute trop peu.
- La solidité des deux nouvelles variantes face aux autres hypothèses n'est pas testée.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- **Tous les résultats publiés ont été recalculés avec le moteur de la v77** (plans, projets, situations, 5 tirages, et trafic rue par rue) : les fichiers obtenus sont identiques à ceux de la v76, octet par octet.
- Moteur v76 contre moteur v77, sur 8 cas (plans, situations, heures) : 7 résultats identiques au bit près. Le dernier passe par le réglage « journée » au niveau de pointe : écart d'arrondi, 0,0000000000002 seconde.
- Même parcours dans les deux pages, textes comparés (178 lignes sur ordinateur, 14 sur téléphone) : seul le journal des versions change.
- « Actualiser », deux essais : même plan et mêmes chiffres qu'en v76.
- Le premier résultat préparé d'avance est comparé à celui que la page calcule elle-même (48 000 valeurs) : écart sous le milliardième (`tests/ouverture.js`).
- Gestes au hasard, sur ordinateur et téléphone simulé, avec rotations et clavier ouvert : plus de 2 000 gestes sur la v77. Les défauts trouvés ont été corrigés, puis les mêmes parcours rejoués sans erreur.
- Tous les contrôles de la v76 passent encore : adresses et trajets, rideau, présentation, voitures animées, couleurs, filtres, situations, journée.
- Aucune requête réseau, rien d'écrit dans le navigateur.

## Fichiers

- `methode_journee.md` : la journée en accéléré. `methode_adresse_et_trajet.md` : adresse et trajet. `methode_animation.md` : voitures animées, rideau, présentation. Les autres `methode_*.md` viennent de la v73.
- `plan_par_rue.csv` : plan par défaut et filtres. `variantes_par_rue.csv` : les trois plans de sens uniques.
- `calcul/` : script et données de la v73, inchangés, plus `variantes_sens_uniques.json`, `profil_journee.csv` (trafic de chaque heure) et `journee/` (données et scripts de ce profil)
- `sources/` : la page (`page/`), le moteur (`moteur.js`), les données et les contrôles (`tests/`). `tirages/` : les 17 tirages de trajets. `preparation/` : traces des études.

## Faire évoluer l'outil

- **Changer le trafic d'une heure** : une ligne dans `calcul/profil_journee.csv`, puis `bash sources/construire.sh sortie.html`.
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
