# Simulateur d'Aubervilliers, version 74

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v74.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

- **Voitures animées.** Un point est une voiture du modèle. Quand on ferme une rue ou qu'on change son sens, les voitures s'effacent de la rue et apparaissent en rose là où elles se reportent. Il faut attendre la fin du calcul, 5 à 15 secondes sur notre machine. Illustration, pas du temps réel (`methode_animation.md`).
- **Rideau avant / après.** Une barre à faire glisser : la situation de départ à gauche, l'aménagement à droite.
- **Présentation.** Une visite en six étapes, environ une minute, avec pause et retour. Le bouton est en haut à droite.
- **Rues qui se chargent le plus**, nommées sous la carte. La liste complète est dans « Voir le détail ».
- **Deux variantes du plan de sens uniques** : avec la boucle André Karman / Écoles, et à 13 rues.
- **Téléphone** : un bouton agrandit la carte, et elle s'agrandit seule après un changement de rue.

**Le calcul du trafic n'a pas changé.** Les 48 719 valeurs déjà publiées dans la v73 ont été recalculées et sont identiques.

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

- Toutes les limites de la v73 restent valables. Écart médian de 35 % sur les repères gardés à part : un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 128 voitures par heure rue André Karman, sans doute trop peu.
- La solidité des deux nouvelles variantes face aux autres hypothèses n'est pas testée.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- La page et le calcul séparé donnent exactement les mêmes trafics, rue par rue, pour les plans essayés, variantes comprises.
- Voitures animées : nombre et passages à moins de 2 % du modèle.
- 35 filtres rouverts un par un, 35 alertes, dans les trois situations.
- « Actualiser » donne les mêmes résultats qu'en v73 sur les deux cas essayés, en environ 2 minutes sur 4 cœurs.
- 56 combinaisons de calques, rideau et présentation essayés sur écran d'ordinateur et de téléphone simulé, sans erreur. Pas de test sur un vrai téléphone.

## Fichiers

- `methode_animation.md` : voitures animées, rideau, présentation. Les autres `methode_*.md` viennent de la v73.
- `plan_par_rue.csv` : plan par défaut et filtres. `variantes_par_rue.csv` : les trois plans de sens uniques.
- `calcul/` : script et données de la v73, inchangés, plus `variantes_sens_uniques.json`
- `sources/` : la page et le moteur. `tirages/` : les 17 tirages de trajets. `preparation/` : traces des études et de l'ancienne interface.

## Faire évoluer l'outil

- **Changer le plan par défaut** : `defaut` dans `calcul/variantes_sens_uniques.json` (`1` = 12 rues, `1b` = avec la boucle, `1c` = 13 rues). Puis `bash sources/construire74.sh sortie.html`, sans refaire le calcul.
- **Ajouter une variante** : un bloc dans ce même fichier, puis `situations.sh` et `construire74.sh`.
- **Changer l'état d'une rue** (travaux, sens, fermeture) : une ligne dans `calcul/etat_des_rues.csv`, puis `situations.sh` et `construire74.sh`.
- **Changer la page** : `sources/ui.html`, et un fichier par fonction : `calques.js`, `animation.js`, `rideau.js`, `presentation.js`, `actualiser.js`, `rues.js`.
- **Ajouter une étape à la présentation** : une ligne dans `sources/presentation.js`.
- **Tout refaire** : `python3` sur le script de `calcul/`, `bash sources/refaire_donnees.sh`, puis `construire74.sh`. Le paquet Python `shapely` est nécessaire.
- **Contrôler** : les programmes de `sources/tests/`.
