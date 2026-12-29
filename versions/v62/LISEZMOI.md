# Simulateur d'Aubervilliers, version 62

La v61, avec les voitures des autres villes représentées commune par commune. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v62.html` dans un navigateur. Le fichier est autonome.

## Ce qui change par rapport à la v61

- **Origine des voitures** : trajets tous motifs entre 1 422 communes et Aubervilliers, au lieu des seuls trajets domicile-travail. L'ajustement sur les comptages ne peut plus que diviser ou multiplier un trajet par 2 (par 20 avant), donc les proportions entre communes tiennent.
- **Réseau élargi** : A1 jusqu'à Roissy, A86, A3 et grandes avenues voisines.
- **Bouchons qui réagissent** : une voiture renvoyée sur l'A1 s'ajoute à son trafic et rallonge le trajet des autres.
- **Page** : onglet « Origines » (Données et méthode), et communes de départ dans la fiche de chaque rue.

Les 74 filtres par quartier, les 7 passages à double sens et les lignes de bus sont ceux de la v61.

## Qui traverse la ville

Environ 24 000 voitures par jour entrent et ressortent sans s'arrêter (écart type 1 400 sur 17 tirages). Part de ces trajets ayant un bout dans la commune : Pantin 61 %, Paris 35 %, La Courneuve 23 %, Le Blanc-Mesnil 11 %, Saint-Denis 10 %, Garges-lès-Gonesse 4 %, Stains 2 %, Gonesse 1 %. Liste complète : `origines_par_commune.csv`.

## Résultats, moyenne de 5 tirages, heure de pointe

| | Transit dans les quartiers | Voitures en ville | Durée des trajets dans la ville |
|---|---|---|---|
| Sens uniques | -2 % (± 5) | -1,3 % | 0 % (± 0,3) |
| **Filtres** | **-41 % (± 5)** | **-5,6 %** | **+51 % (± 4)** |
| Filtres et 20 km/h | -41 % (± 5) | -6,0 % | +59 % (± 5) |

En v61, les mêmes filtres donnaient -56 % (± 36) et +40 % (± 16). Les écarts entre tirages sont bien plus faibles.

## Fichiers

- `simulateur_v62.html` : la page
- `origines_par_commune.csv`, `plan_par_rue.csv` : tableaux
- `methode_et_sources.md` : méthode, sources, limites ; `methode_filtres_v61.md` : règle des filtres, reprise de la v61 (ses chiffres de trafic sont ceux de la v61)
- `calcul/` : script Python complet, données et résultats
- `tirages/` : trajets des 17 tirages (`od_0.json` est celui de la page, 0 à 4 sont publiés) et `meta.json`
- `preparation/` : programmes qui ont construit la demande et le réseau (données brutes INSEE et OpenStreetMap non fournies)
- `sources/` : de quoi reconstruire la page (`bash construire.sh ../calcul`) ; `champs_v62.md` décrit les champs ajoutés
