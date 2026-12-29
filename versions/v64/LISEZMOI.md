# Simulateur d'Aubervilliers, version 64

La v63, avec la fermeture temporaire d'une rue et le recalcul des sens uniques. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v64.html` dans un navigateur. Le fichier est autonome.

## Ce qui change par rapport à la v63

- **Fermer la rue** : nouvelle action dans la fiche de chaque rue, pour des travaux, un marché ou un accident. Elle existe aussi sur l'avenue de la République. Les voies de type autoroute sont exclues.
- **Alerte bus** : la page nomme les lignes à dévier. Elle prévient aussi si une rue de bus passe en sens unique.
- **Alerte accès** : la page compte les carrefours qu'une voiture ne peut plus rejoindre ou quitter.
- **Contrôle des filtres** : si une rue modifiée rouvre un raccourci entre deux axes, la page dit lequel et le montre.
- **Recalculer le plan** : avec les sens uniques, un bouton refait le choix des rues pour la situation affichée, compare le résultat au plan publié et liste les rues qui changent. On peut revenir au plan publié.
- **Téléphone** : la carte garde plus de place quand une fiche ou une alerte est ouverte.

Sans rue modifiée, les chiffres sont ceux de la v63 : six combinaisons comparées, résultats identiques.

## Faut-il changer le plan à chaque situation ?

D'après le modèle, non. Écart entre le plan recalculé et le plan publié, moyenne de 17 tirages ± erreur type :

| Situation | Transit dans les rues de quartier | Durée des trajets dans la ville |
|---|---|---|
| Projet République | +0,3 % ± 1,3 | -0,3 % ± 0,1 |
| Chantier de la ligne 15 | +2,3 % ± 1,3 | -0,2 % ± 0,1 |
| Avenue Jean Jaurès fermée | -3,4 % ± 2,5 | +0,3 % ± 0,3 |
| Rue de Saint-Denis fermée | +2,5 % ± 1,3 | +0,1 % ± 0,1 |
| Avenue du Président Roosevelt fermée | +2,6 % ± 1,4 | +0,2 % ± 0,2 |
| Rue Danielle Casanova fermée | +1,1 % ± 1,5 | -0,4 % ± 0,1 |
| Avenue Victor Hugo fermée | +1,7 % ± 1,0 | -0,2 % ± 0,1 |
| Pont de Stains fermé | +1,6 % ± 1,3 | -0,1 % ± 0,1 |

Pour les six fermetures, un seul tronçon est coupé. Écarts en points du trafic d'aujourd'hui.

Cela corrige l'essai fait sur le trafic de la v60, où un plan moyenné faisait mieux que le plan publié. Avec le trafic des villes voisines (v62), ce n'est plus le cas : le plan publié est conservé.

## Limites

- Le recalcul porte sur les sens uniques. Les filtres ne sont pas recalculés dans la page, seulement contrôlés.
- Il raisonne à l'heure de pointe moyenne. Les conducteurs sont supposés connaître la fermeture : le modèle ne décrit pas la désorganisation des premiers jours.
- La page nomme les bus à dévier, mais ne propose pas de déviation et ne calcule pas leur retard.
- Durée du recalcul : 24 secondes sur l'ordinateur de test. Sur téléphone, comptez plutôt une à deux minutes (estimation, pas de mesure sur un vrai téléphone).

## Fichiers

- `simulateur_v64.html` : la page
- `methode_recalcul.md` : règle, sources et vérifications
- `methode_indicateurs.md`, `origines_par_commune.csv` : repris de la v63
- `sources/` : `construire64.sh <dossier v62/tirages> <sortie.html>` reconstruit la page. `sources/etude/` contient les plans et les résultats détaillés.
