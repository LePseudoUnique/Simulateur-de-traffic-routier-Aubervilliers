# Simulateur d'Aubervilliers, version 65

La v64, plus rapide. Les résultats ne changent pas. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v65.html` dans un navigateur. Le fichier est autonome.

## Temps mesurés

Même machine pour les deux colonnes (4 coeurs, Intel Xeon 2,3 GHz), sans autre calcul en parallèle, sauf mention contraire.

| | Avant | v65 | Gain |
|---|---|---|---|
| Script Python, calcul complet | 30 min 19 s (v62) | 5 min 38 s | 5,4 fois |
| Tirages de trajets 0 à 2 | 4 min 43 s (v62) | 1 min 06 s | 4,3 fois |
| Les 17 tirages | environ 24 min (estimation : 3 tirages mesurés, prolongés) | 5 min 51 s (3 coeurs, autre calcul en parallèle) | environ 4 fois |
| Page, bouton « Recalculer le plan » (avenue Victor Hugo fermée) | 15,8 et 16,8 s (v64) | 8,8 et 8,7 s | 1,9 fois |
| Page, ouverture | 9,2 et 9,4 s (v64) | 4,6 et 4,7 s | 2 fois |
| Page, passage aux sens uniques | 2,9 et 3,1 s (v64) | 1,1 et 1,3 s | 2,5 fois |

Le script de la v62 est le dernier en date : la v63 et la v64 n'ont changé que la page. La v64 annonçait 24 s pour le recalcul, mesurées dans d'autres conditions. Rien n'a été mesuré sur un vrai téléphone.

## Ce qui prenait du temps

- **Script** : chaque simulation suivait plus d'un millier de trajets rue par rue, dans une boucle Python, et refaisait trois fois certaines recherches. Les trajets sont maintenant additionnés par tableaux, et les plus courts chemins répartis sur les coeurs de l'ordinateur.
- **Page** : 98 % du temps passait dans la recherche du plus court trajet, qui explorait presque tout le réseau. Elle est maintenant guidée vers l'arrivée (méthode A*), avec un temps minimal qui ne dépasse jamais le temps réel : le trajet trouvé reste le plus court.

## Vérifications

- Calcul complet : tous les fichiers sont identiques à ceux de la v62. Dans la carte, seuls changent des identifiants internes tirés au hasard à chaque calcul.
- 17 tirages : fichiers identiques octet par octet à ceux de la v62.
- 12 simulations comparées une à une avec l'ancien code, dont 4 avec la ligne 15, le projet République et la pointe du matin : identiques.
- Moteur de la page : 22 situations comparées à la v64 (scénarios, périodes, ligne 15, République, rues coupées, 2 tirages), environ 1,3 million de valeurs, toutes identiques sauf le chronomètre.
- « Recalculer le plan » : mêmes plans que l'étude de la v64 dans les trois situations de contrôle.
- Lancement des processus à la façon de Windows et macOS : testé sous Linux sur 2 tirages, identique. Pas de test sur un vrai Windows ou Mac.

## Lancer le script

    cd calcul
    python3 etude_circulation_aubervilliers_65.py                  # calcul complet
    python3 etude_circulation_aubervilliers_65.py --rapide         # un seul tirage, sans analyse de sensibilité
    python3 etude_circulation_aubervilliers_65.py --tirages 0-16   # seulement les tirages de trajets
    python3 etude_circulation_aubervilliers_65.py --coeurs 2       # laisse des coeurs libres

Aucune bibliothèque nouvelle. L'ancienne boucle reste disponible avec `--chemins-nx`, très lente, pour contrôle.

## Sources

Données, hypothèses et chiffres de trafic : ceux de la v62 et de la v64, inchangés. Voir `calcul/registre_sources_transparence.csv` et `methode_recalcul.md`. Les temps ci-dessus sont nos mesures, reproductibles avec les programmes de `verification/`.

## Fichiers

- `simulateur_v65.html` : la page
- `calcul/` : script, données et résultats
- `sources/` : `bash construire65.sh <sortie.html>` reconstruit la page. `patch_script65.py` et `patch_moteur65.py` montrent exactement ce qui a changé.
- `verification/` : comparaisons avec les versions précédentes
- `methode_recalcul.md`, `methode_indicateurs.md`, `origines_par_commune.csv` : repris de la v64
