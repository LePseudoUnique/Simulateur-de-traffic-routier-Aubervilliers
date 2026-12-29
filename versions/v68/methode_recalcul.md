# Recalcul des sens uniques et contrôles de la v64

Tout vient du modèle. Ce sont de simples estimations : aucun chiffre ne mesure un effet réel.

## Règle de choix des rues

C'est la règle du plan publié (fonction `scenario1` du script Python, inchangée depuis la v58), portée dans la page :

1. Dix rues au plus, en trois vagues. Le trafic est recalculé entre les vagues.
2. Les rues sont classées selon le transit qui les traverse, avec priorité aux rues résidentielles et aux quartiers à apaiser.
3. Le sens fermé est celui qu'emprunte le plus le transit. À partir de trois tronçons, la rue est coupée en deux sens opposés.
4. Aucun sens unique n'est posé s'il isole un carrefour.
5. Les rues de bus et les rues déjà modifiées à la main ne sont pas touchées.

Une rue fermée est traitée comme une coupure aux voitures dans les deux sens. Le modèle annule une coupure qui laisserait moins de 90 % des carrefours reliés, et la page le signale.

## Moyenne et comparaison

Le plan est choisi sur la moyenne de 6 tirages de trajets, puis comparé au plan publié sur 6 autres. « Nettement » veut dire : écart d'au moins 1 % et supérieur à 2,6 fois l'erreur type (seuil de Student à 95 % pour 6 tirages : 2,57). La comparaison affichée ne compte pas le renoncement à la voiture ; les chiffres du bas de page le comptent.

Le plan pour le projet République est calculé d'avance : 8 tirages pour le choix, 9 pour la comparaison.

## Sources

| Donnée | Source |
|---|---|
| Réseau, noms, types de voie | OpenStreetMap, réseau de la v62 |
| Lignes de bus par tronçon | OpenStreetMap et Île-de-France Mobilités, liste établie en v61 (`bus_lignes_61.json`) |
| Tirages de trajets | v62, dossier `tirages/` |
| Filtres et définition d'un raccourci | v61, `plan_quartiers_61.py` |

La liste des bus peut avoir des trous. Si le tronçon fermé n'en montre aucun mais que la rue en porte ailleurs, la page demande de vérifier.

## Vérifications

- Règle portée dans la page et règle de l'étude : mêmes plans dans les trois situations comparées (aucun changement, République, avenue Jean Jaurès fermée).
- Contrôle des filtres : même nombre de raccourcis que la fonction d'origine sur 40 réseaux. Sans modification, il redonne l'audit publié : 384 aujourd'hui, 354 avec les sens uniques, 0 avec les filtres.
- Retour au plan publié : résultats identiques à ceux d'avant le recalcul.
- v63 et v64 : six combinaisons, résultats identiques.
- Parcours complet testé sur ordinateur, et sur téléphone simulé sans attendre la fin du recalcul. Aucune erreur.

## Mise à jour v67

L'étude a été refaite avec les trajets de la v67 : 9 situations, 17 tirages. Aucun plan recalculé ne fait nettement mieux que le plan publié. Écart en points de transit, moyenne ± erreur type : projet République +4,4 ± 1,7 ; chantier de la ligne 15 +3,5 ± 1,4 ; fermeture d'un tronçon de Jean Jaurès -2,1 ± 2,9 (détail : `sources/etude/resultats.txt`).
