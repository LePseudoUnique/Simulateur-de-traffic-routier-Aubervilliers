# Simulateur d'Aubervilliers, version 79

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v79.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

Demande de Léo du 27 décembre 2026 : une note de fiabilité pour chaque point de comptage. **Le calcul du trafic et les chiffres publiés ne changent pas.**

- **Onglet « Comptages »** : une note par point (bonne, passable, mauvaise), le GEH, le trafic compté et celui du modèle. Les notes mauvaises sont affichées comme les autres.
- **Fiche d'une rue** : la note du point le plus proche, à 800 m au plus.
- **Carte, ajout « Comptages »** : les 84 points, avec leur note au survol.
- Les comptages réels, les volumes Systra utilisés pour le réglage et ceux qui ne l'ont pas été sont séparés.

### Résultats

| Points | Total | Bonne | Passable | Mauvaise |
|---|---|---|---|---|
| Comptages réels | 6 | 3 | 3 | 0 |
| Étude Systra, utilisés pour le réglage | 35 | 18 | 6 | 11 |
| Étude Systra, non utilisés | 43 | 14 | 10 | 19 |

Une étude professionnelle vise au moins 85 % de bonnes notes : le modèle n'y est pas. Quand on lui cache les chiffres d'une route, 1 comptage réel sur 6 garde une bonne note.

**Défaut trouvé, non corrigé ici** : le modèle se règle en supposant que l'heure de pointe fait 8,5 % de la journée, sans source. Les données locales donnent 6 à 7 %. Il met donc sans doute trop de voitures à l'heure de pointe. Le corriger demande de refaire le réglage, et tous les résultats changeraient.

Méthode, sources et limites : `methode_fiabilite.md`.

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
- **Un seul vrai téléphone essayé.** Léo a ouvert la v77 sur son téléphone Android, à l'horizontale, sans problème le 27 décembre 2026. La v79 n'a été essayée que sur un téléphone simulé.
- Le plan recalculé par « Actualiser » reste le calcul le plus long. Voir `methode_recalcul.md`.
- Toutes les limites de la v73 restent valables. Écart médian de 35 % sur les repères gardés à part : un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 128 voitures par heure rue André Karman, sans doute trop peu.
- La solidité des deux nouvelles variantes face aux autres hypothèses n'est pas testée.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage. La marge affichée est alors la marge habituelle des plans publiés (médiane), pas une marge calculée pour ce cas.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- Moteur identique à celui de la v78. Dans les données de la page, seuls changent les notes, le journal des versions et une source ajoutée.
- `tests/fiabilite.js` (nouveau) : les notes sont recalculées, chaque point est sur sa rue, l'onglet et les fiches s'affichent sans trou ni débordement, sur ordinateur et téléphone simulé.
- Aux 35 points Systra du réglage, le premier tirage de la page retrouve les volumes du calcul Python : écart médian 2 %, 11 % au plus.
- Refaits sur la v79 : ouverture, téléphone tourné, chiffres mis en avant, adresses et trajets, présentation et rideau, couleurs, gestes au hasard (une minute environ sur ordinateur, autant sur téléphone simulé), journée en accéléré sur ordinateur. Après la dernière retouche (les vrais comptages passent devant les autres repères), seuls ouverture, note et couleurs ont été relancés.
- Non refaits, car le calcul n'a pas changé : « Actualiser », situations, voitures animées, journée sur téléphone.
- Aucune requête réseau, rien d'écrit dans le navigateur.

## Fichiers

- `methode_fiabilite.md` : la note de fiabilité. `fiabilite_par_comptage.csv` : la note de chaque point, avec le détail du calcul.
- `methode_journee.md` : la journée en accéléré. `methode_adresse_et_trajet.md` : adresse et trajet. `methode_animation.md` : voitures animées, rideau, présentation. Les autres `methode_*.md` viennent de la v73.
- `plan_par_rue.csv` : plan par défaut et filtres. `variantes_par_rue.csv` : les trois plans de sens uniques.
- `calcul/` : script et données de la v73, inchangés, plus `variantes_sens_uniques.json`, `profil_journee.csv` (trafic de chaque heure) et `journee/` (données et scripts de ce profil)
- `sources/` : la page (`page/`), le moteur (`moteur.js`), les données et les contrôles (`tests/`). `tirages/` : les 17 tirages de trajets. `preparation/` : traces des études.

## Faire évoluer l'outil

- **Ajouter ou corriger un comptage** : une ligne dans `calcul/points_de_comptage.csv`, puis `construire.sh`. La note est recalculée. Seuils et part de l'heure de pointe : `calcul/reglages_note.csv`.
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
