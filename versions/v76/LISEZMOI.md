# Simulateur d'Aubervilliers, version 76

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v76.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

- **La journée en accéléré.** Un curseur fait défiler les heures, de 6 h à 22 h, avec lecture automatique. Les bouchons, les voitures animées et le temps perdu par trajet suivent.
- **Elle suit vos changements.** Rue fermée, plan, situation, projet : chaque heure est recalculée. « Mon trajet », « Et dans ma rue ? » et le rideau suivent l'heure choisie.
- **Mention toujours visible** : « Illustration, pas du temps réel. »
- **Nouvel onglet « La journée »** dans « Données et méthode » : trafic de chaque heure, comparaison avec les bus, limites.

**Ce n'est pas la version minute par minute prévue au départ.** L'essai a été étendu à toute la ville et n'est pas assez fiable : avec d'autres décalages de feux, 56 % seulement des rues bloquées sont les mêmes. La vue montre donc un état moyen par heure. Détails : `methode_journee.md`. Essai complet : `simulation_dynamique/essai_v3`.

**Le calcul du trafic n'a pas changé** : le moteur est le même fichier qu'en v75, et tous les résultats publiés sont repris tels quels.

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
- Toutes les limites de la v73 restent valables. Écart médian de 35 % sur les repères gardés à part : un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 128 voitures par heure rue André Karman, sans doute trop peu.
- La solidité des deux nouvelles variantes face aux autres hypothèses n'est pas testée.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- **8 h et 18 h redonnent exactement l'heure de pointe publiée**, et le niveau « En journée » redonne le réglage « En journée ». Écart nul, dans les trois situations.
- Moteur identique à celui de la v75, fichier comparé. Seules données ajoutées : le profil de la journée, sa source et le journal des versions.
- Rue fermée, situation, plan, « Mon trajet », rideau, « Actualiser », présentation : tous suivent la journée ouverte ou la ferment proprement. Quand on la ferme, la page revient à son état d'avant.
- Les contrôles de la v75 passent encore sur la v76 : adresses et trajets, rideau, présentation, voitures animées, calques, filtres, situations.
- Aucune requête réseau, rien d'écrit dans le navigateur.
- Temps de calcul sur la machine d'essai (4 cœurs) : première heure en 5 à 7 secondes, journée entière en 25 à 45 secondes. La lecture avance dès que l'heure suivante est prête.
- Essais sur écran d'ordinateur et de téléphone simulé, en clair et en sombre. Pas de test sur un vrai téléphone, où le calcul peut être plus long.

## Fichiers

- `methode_journee.md` : la journée en accéléré. `methode_adresse_et_trajet.md` : adresse et trajet. `methode_animation.md` : voitures animées, rideau, présentation. Les autres `methode_*.md` viennent de la v73.
- `plan_par_rue.csv` : plan par défaut et filtres. `variantes_par_rue.csv` : les trois plans de sens uniques.
- `calcul/` : script et données de la v73, inchangés, plus `variantes_sens_uniques.json`, `profil_journee.csv` (trafic de chaque heure) et `journee/` (données et scripts de ce profil)
- `sources/` : la page et le moteur. `tirages/` : les 17 tirages de trajets. `preparation/` : traces des études et de l'ancienne interface.

## Faire évoluer l'outil

- **Changer le trafic d'une heure** : une ligne dans `calcul/profil_journee.csv`, puis `bash sources/construire76.sh sortie.html`.
- **Mettre à jour les adresses** : `sources/adresses76.py` avec les fichiers récents de la Base Adresse Nationale, puis `construire76.sh`.
- **Régler les deux fonctions** : `MOI` et `SORTIE` dans `sources/moi.js`, `R` au début de `sources/trajet.js`.
- **Changer le plan par défaut** : `defaut` dans `calcul/variantes_sens_uniques.json` (`1` = 12 rues, `1b` = avec la boucle, `1c` = 13 rues). Puis `bash sources/construire76.sh sortie.html`, sans refaire le calcul.
- **Ajouter une variante** : un bloc dans ce même fichier, puis `situations.sh` et `construire76.sh`.
- **Changer l'état d'une rue** (travaux, sens, fermeture) : une ligne dans `calcul/etat_des_rues.csv`, puis `situations.sh` et `construire76.sh`.
- **Changer la page** : `sources/ui.html`, et un fichier par fonction : `calques.js`, `animation.js`, `rideau.js`, `presentation.js`, `actualiser.js`, `rues.js`, `journee.js`, `moi.js` (panneau), `trajet.js` (calcul).
- **Ajouter une étape à la présentation** : une ligne dans `sources/presentation.js`.
- **Tout refaire** : `python3` sur le script de `calcul/`, `bash sources/refaire_donnees.sh`, puis `construire76.sh`. Le paquet Python `shapely` est nécessaire.
- **Contrôler** : les programmes de `sources/tests/`.
