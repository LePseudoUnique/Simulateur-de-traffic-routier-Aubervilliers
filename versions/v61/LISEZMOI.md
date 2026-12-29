# Simulateur d'Aubervilliers, version 61

La v60, avec des filtres pensés quartier par quartier et de vraies lignes de bus. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v61.html` dans un navigateur. Le fichier est autonome.

## Ce qui change par rapport à la v60

- **Filtres** : 74 filtres et 7 rues passées à double sens, au lieu de 12 filtres placés d'après un tirage de trafic. Plus aucun trajet par les petites rues ne relie deux axes différents. Toutes les adresses restent accessibles en voiture.
- **Bus** : 58 lignes chargées (bus de nuit et cars compris). La liste était vide de la v55 à la v60. Les filtres de la v60 coupaient les lignes 249 et 250 (rue Charles Tillon) et 234 (avenue de la Division Leclerc). Un sens unique gênait la ligne 250, dans un sens, rue Charles Tillon.
- **Sens uniques** : 9 rues au lieu de 10, plus aucune sur un trajet de bus.
- **Page** : filtres et doubles sens sur la carte, lignes de bus dans la fiche de chaque rue, tableau « Où passe le transit » dans l'onglet Comparer.

## Résultats, moyenne de 5 tirages, heure de pointe

| | Transit dans les quartiers | Voitures en ville | Durée des trajets dans la ville |
|---|---|---|---|
| Sens uniques, v60 | +3 % | -1,8 % | +4 % |
| Sens uniques, v61 | -2 % | -1,6 % | +2 % |
| Filtres, v60 | +10 % | -2,0 % | +3 % |
| **Filtres, v61** | **-56 %** | **-3,9 %** | **+40 %** |
| Filtres et 20 km/h, v60 | -23 % | -3,2 % | +8 % |
| Filtres et 20 km/h, v61 | -57 % | -4,0 % | +47 % |

Aucun aménagement ne passe tous les critères. Les écarts entre tirages restent grands (±36 points pour le transit, ±16 pour la durée).

## Fichiers

- `simulateur_v61.html` : la page
- `plan_par_rue.csv` : les 81 interventions, rue par rue
- `methode_et_sources.md` : règle, sources, limites
- `calcul/` : script Python complet, ses données et ses résultats. `plan_quartiers_61.py` calcule les plans, `plan_quartiers_61.json` est le plan retenu, `bus_lignes_61.json` les lignes de bus
- `sources/` : de quoi reconstruire la page (`construire.sh ../calcul`), `quartiers_par_troncon.json` (quartier, axe, bus, filtre par tronçon)

Pour refaire le plan : `python etude_circulation_aubervilliers_61.py --recalculer-plan` (environ 5 minutes). Il peut rendre un autre plan de 81 interventions, équivalent. Le calcul complet dure environ 45 minutes.
