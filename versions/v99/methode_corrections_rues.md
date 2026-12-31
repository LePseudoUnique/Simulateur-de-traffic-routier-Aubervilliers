# Corriger le réseau de rues (v83)

Le réseau vient d'OpenStreetMap. Quand une rue y est mal décrite pour le calcul, la correction est une ligne de `calcul/corrections_rues.csv`, avec sa source. Aucune correction n'est écrite dans le programme.

À ne pas confondre avec `calcul/etat_des_rues.csv` : ce tableau décrit les travaux et fermetures, qui changent selon la situation. Les corrections, elles, valent dans toutes les situations.

## Les colonnes

| Colonne | Contenu |
|---|---|
| `actif` | 1 pour appliquer la ligne, 0 pour l'annuler |
| `rue` | nom de la rue |
| `noeud_a`, `noeud_b` | carrefours OpenStreetMap du tronçon, pour `double_sens` |
| `action` | `type_voie` (change la catégorie de la rue) ou `double_sens` (ajoute le sens manquant) |
| `ancienne_valeur`, `valeur` | catégorie avant et après, ou nombre de voies des deux sens réunis |
| `vitesse` | en km/h, pour `type_voie` |
| `source`, `date`, `remarque` | d'où vient la correction |

Après un changement, tout se refait dans l'ordre de « Tout refaire » du `LISEZMOI.md`.

## Les corrections de la v83

**Quai Adrien Agnés.** OpenStreetMap le classe « tertiary ». Le modèle lui donnait donc 600 voitures par heure et un trajet pénalisé. Les barres de la carte Systra (volume et taux d'occupation, p. 9 et 10) impliquent environ 900 à 1 260. Le quai Lucien Lefranc, qui le prolonge, est « secondary ». Le quai prend la même catégorie, à 35 km/h.

**Rue du Landy, entre la rue du Port et la rue Heurtault.** Remise à double sens. OpenStreetMap l'indique depuis le 25 décembre 2026, avec la mention « vérifié » le 22 : https://www.openstreetmap.org/way/23652155/history. À confirmer sur place.

**Cinq points de la carte Systra ne servent plus au réglage** (colonne `cible` de `calcul/trafics_systra_57.csv`, colonne `reglage` de `calcul/points_de_comptage.csv`) : rue du Landy et pont du Landy vers l'est, rue Charles Tillon dans les deux sens, boulevard Félix Faure vers le nord-ouest. Sur la carte, ces flux naissent ou s'arrêtent en pleine rue, sans comptage montré sur le pont du Landy, la rue Charles Tillon ni le boulevard Félix Faure. C'est très probablement un effet du modèle de Systra, mais ce n'est pas prouvé. Ces points restent affichés et notés : ils comptent parmi ceux que le modèle ne suit pas.

## Est-ce mieux ?

En partie. Notes de la page, heure de pointe, traversée rouverte, moyenne de 5 tirages. Les cinq points écartés sont comptés à part dans les deux colonnes, pour comparer les mêmes points.

| Points | Écart médian v82 | v83 | GEH moyen v82 | v83 |
|---|---|---|---|---|
| 6 comptages réels, utilisés pour le réglage | 3,0 % | 3,4 % | 1,3 | 1,1 |
| 30 points Systra utilisés pour le réglage | 21,3 % | 17,9 % | 5,5 | 4,5 |
| 43 points Systra non utilisés | 29,3 % | 30,9 % | 8,2 | 7,6 |
| 5 points écartés du réglage | 57,8 % | 63,2 % | 13,9 | 15,8 |

Le GEH mesure l'écart entre modèle et repère : plus il est bas, mieux c'est (`methode_fiabilite.md`).

**Test de la route cachée** (un seul tirage) :

| | v82 | v83 |
|---|---|---|
| 13 points cachés : écart médian (visé : 25 % au plus) | 20,2 % | **33,3 %, échoué** |
| 13 points cachés : écart moyen | 33,9 % | 30,0 % |
| 13 points cachés : GEH moyen | 6,4 | 5,9 |
| 6 comptages réels cachés : écart moyen | 40,8 % | 30,9 % |

À lire avec prudence :

- **Le contrôle V03 réussissait en v82 et échoue en v83.** Les plus grosses erreurs baissent, mais les erreurs moyennes augmentent. Le seuil n'a pas été changé.
- Le quai a été corrigé parce que son chiffre Systra était mal suivi. Son progrès (105 à 309 voitures par heure vers le sud, pour 500) n'est donc pas une preuve indépendante.
- Écarter cinq points du réglage rend leur écart un peu plus grand. C'est attendu.

## Ce qui reste mal expliqué

Rue Heurtault vers le sud (77 voitures par heure pour 480), boulevard de la Commanderie (56 pour 535), rue de Crèvecœur vers l'est (25 pour 230). Aucune n'a été réglée à part pour coller aux chiffres. Deux lectures de la carte sont aussi douteuses et n'ont pas été corrigées : les deux sens du soir rue Charles Tillon, qui semblent échangés, et le sens de la flèche boulevard de la Commanderie.

Étude complète : dossier `diagnostic_rues_sous_estimees` des fichiers du projet.

