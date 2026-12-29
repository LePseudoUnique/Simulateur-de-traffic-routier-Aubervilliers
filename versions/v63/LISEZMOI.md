# Simulateur d'Aubervilliers, version 63

La v62, avec un bilan « Gains et contreparties » et une carte de l'origine des voitures. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v63.html` dans un navigateur. Le fichier est autonome.

## Ce qui change par rapport à la v62

- **Gains et contreparties** (« Voir le détail ») : ce qui s'améliore et ce qui se dégrade, avec les mêmes neuf indicateurs pour chaque aménagement.
- **Comparer** : les neuf indicateurs côte à côte pour les quatre cas.
- **Origine des voitures** : nouvelle vue sur la carte, onglet « Origine » commune par commune, et communes de départ dans la fiche de chaque rue.

Le moteur et les données de trafic sont ceux de la v62. Six combinaisons comparées entre les deux pages donnent les mêmes résultats.

## Bilan à l'heure de pointe, moyenne de 5 tirages ± écart type

| | Sens uniques | Filtres | Filtres + 20 km/h | République seul |
|---|---|---|---|---|
| Voitures, petites rues | -1,6 % ± 0,7 | -29 % ± 3,2 | -30 % ± 3,4 | +5,7 % ± 2,6 |
| Voitures, rues collectrices | -0,9 % ± 2,4 | +14 % ± 6,8 | +15 % ± 6,8 | -5,1 % ± 4,1 |
| Voitures, grands axes | +0,1 % ± 0,6 | +16 % ± 2,3 | +16 % ± 2,4 | -5,6 % ± 0,7 |
| Transit dans les rues de quartier | -2,4 % ± 5,4 | -41 % ± 5,4 | -41 % ± 5,1 | -9,9 % ± 17 |
| Voitures dans la ville | -1,3 % ± 0,3 | -5,6 % ± 0,8 | -6,0 % ± 0,7 | -5,0 % ± 0,2 |
| Durée des trajets dans la ville | -0,4 % ± 0,3 | +51 % ± 4,2 | +59 % ± 4,8 | +9,4 % ± 1,7 |
| Bus, Quatre-Chemins à Mairie | -0,9 % ± 0,6 | -1,6 % ± 3,0 | -1,8 % ± 2,8 | -43 % ± 0,7 |
| Habitants, moins / plus de trafic | 5 % / 4 % | 31 % / 41 % | 30 % / 42 % | 20 % / 22 % |
| Écoles et crèches (72), moins / plus | 1 / 1 | 18 / 24 | 16 / 23 | 11 / 7 |

## Fichiers

- `simulateur_v63.html` : la page
- `methode_indicateurs.md` : définitions, sources, indicateurs écartés
- `origines_par_commune.csv` : tableau complet, repris de la v62
- `sources/` : `construire63.sh` reconstruit la page. Avec un autre plan de filtres, lui donner le fichier de données et le moteur de ce plan : le bilan est recalculé sans toucher à la page.
