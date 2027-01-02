# CO2 absorbé par les arbres possibles : méthode (v101)

La page « CO2 et accidents » estime le CO2 que pourraient absorber les arbres de la page « Végétaliser ». **C'est un ordre de grandeur, pas une compensation du trafic.**

## Le calcul

1. **Arbres.** Ceux de la page « Végétaliser », avec les mêmes réglages : rues qui passent de double sens à sens unique, largeur gardée pour rouler, stationnement gardé ou une file remplacée. Voir `methode_vegetalisation.md`.
2. **Houppiers adultes.** Surface des couronnes de feuilles, selon la taille de chaque arbre : 4, 7 ou 8 m de diamètre.
3. **CO2 par an, arbres adultes.** Surface × 0,205 kg de carbone par m² et par an × 44/12, soit 0,75 kg de CO2 par m². Un arbre moyen : environ 29 kg par an.
4. **Plantation.** 140 kg de CO2 émis par arbre, une seule fois.
5. **Sur 50 ans.** CO2 par an × 50 × 0,5, moins la plantation. Le 0,5 tient compte des années où l'arbre est petit.

## Le résultat sur le plan affiché à l'ouverture (12 rues)

| | Stationnement gardé | Une file remplacée |
|---|---|---|
| Arbres possibles | 0 | 19 |
| CO2 absorbé par an, arbres adultes | 0 | 600 kg (360 à 840) |
| CO2 émis pour planter | 0 | 2,7 t |
| CO2 retenu en 50 ans, plantation déduite | 0 | 12,4 t (5,7 à 18,8) |

- 600 kg par an font 1,6 kg par jour. Les voitures en émettent environ 36 t par jour dans la ville.
- Si aucun trajet ne quitte la voiture, ce plan ajoute environ 570 kg de CO2 par jour. Il faudrait environ 7 200 arbres moyens pour les absorber.
- Si toutes les rues à double sens mesurées passaient à sens unique : 462 arbres, environ 11,6 t par an.

## Les valeurs et leurs sources

| Valeur | Source ou nature |
|---|---|
| 0,205 kg de carbone par m² de houppier et par an, erreur type 0,041. Pertes des arbres malades et morts déduites | [Nowak et al. 2013](https://www.itreetools.org/documents/559/i-Tree_Canopy_Carbon_Storage_and_Sequestration.pdf), 28 villes et 6 États américains, partie 3 |
| Fourchette : plus ou moins 2 erreurs types | Choix |
| 140 kg émis par arbre planté, de 120 à 173 | [Lind et al. 2023](https://www.frontiersin.org/articles/10.3389/frsc.2023.1182408/pdf), arbres de parc en Suède : pépinière, livraison, plantation, arrosage. 138 à 148 kg à Stockholm |
| Houppier moyen sur 50 ans = moitié du houppier adulte | Hypothèse |
| Sol non compté | [Havu et al. 2022](https://bg.copernicus.org/articles/19/2121/2022/bg-19-2121-2022.pdf), rues d'Helsinki : la terre neuve perd d'abord du carbone. Sol et arbres ensemble n'absorbent plus qu'ils n'émettent qu'après 12 à 14 ans, et le total ne devient positif qu'après 30 ans ou plus |
| Émissions des voitures | Même calcul que le reste de la page : `methode_co2_accidents.md` |

## Comparaison avec d'autres méthodes

| Lieu | kg de CO2 par arbre et par an |
|---|---|
| Ici, arbre moyen adulte | 29 |
| Ici, arbre moyen, moyenne sur 50 ans | 14 |
| [Strasbourg](https://www.itreetools.org/documents/385/iTree_Strasbourg_Report_updated.pdf), arbres de la ville hors forêts | environ 34 (calcul : 3 744,5 − 2 660,1 = 1 084 t de carbone, pour 20 % de 588 000 arbres) |
| [Finlande](https://pub.norden.org/us2024-428/annex-4-carbon-stock-and-sink-data-of-trees-in-urban-areas-in-the-context-of-building-climate-reporting), feuillu planté, moyenne sur 50 ans | 21 |
| Helsinki, tilleul de rue, 10 premières années (Riikonen et al. 2017, cité par Havu et al. 2022) | environ 10 (26,1 kg de carbone en 10 ans) |

## Les limites

- **Aucune mesure trouvée à Aubervilliers.** Le taux vient de villes américaines.
- **Le sol et l'entretien ne sont pas comptés.** Avec le sol, le bilan des premières décennies serait moins bon.
- **Une fosse de rue** émet sans doute plus qu'une plantation de parc : découpe de la chaussée, terre apportée.
- **Un arbre qui meurt rend son CO2.** Le bilan suppose qu'il vit 50 ans ou qu'il est remplacé. Les arbres remplaçants ne sont pas comptés dans la plantation.
- **Le nombre d'arbres est un maximum**, à vérifier sur place.
- **La fraîcheur** n'est pas convertie en CO2.
- Ce CO2 n'entre pas dans l'effet du plan et ne permet jamais d'annoncer un gain de CO2.

## Changer une valeur

`calcul/carbone_arbres.json`, puis `sources/construire.sh`. Le calcul est dans `sources/carbone.js`, l'affichage dans `sources/page/carbone.js`.
