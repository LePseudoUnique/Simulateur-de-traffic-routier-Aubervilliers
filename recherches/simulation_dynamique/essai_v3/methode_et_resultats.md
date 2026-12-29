# Essai v3 : le minute par minute sur toute la ville

**Conclusion : pas assez fiable pour être montré.** La v76 du simulateur montre à la place un état moyen par heure. Les essais v1 et v2 n'ont pas été modifiés.

## Ce qui a été fait

- Réseau de toute la ville : 909 tronçons, 74 carrefours à feux, 166 entrées à feu. Phases de feux reconstruites à partir des temps de vert du modèle (cycle de 80 s).
- Trajets : itinéraires du moteur de la v75, qui couvrent 99,9 % des kilomètres parcourus en ville. Cinq tirages.
- Moteur : celui de l'essai v2, réécrit pour être plus rapide. Sur la zone de l'essai v2, il redonne les mêmes files : 3 cm d'écart moyen, 70 cm au plus.

## Résultats

- **La ville se bloque** avec trois heures de trafic de pointe constant : 53 à 90 % des voitures arrivent selon les essais. Pourtant aucun feu ne dépasse sa capacité (92 % au plus, rue Sadi Carnot).
- Jusqu'à 70 % du trafic de pointe, la ville reste fluide. Le blocage commence vers 80 %.
- Autoriser deux voitures à attendre au milieu du carrefour, allonger les tronçons très courts ou corriger le nombre de files ne suffit pas.

| Comparaison, entre 1 h et 1 h 40 | Rues bloquées en commun | Corrélation des files |
|---|---|---|
| Notre moteur, mêmes données, autres décalages de feux | 56 % (40 % au pire) | 0,76 |
| SUMO, deux graines | 68 % | 0,85 |
| Notre moteur contre SUMO | 13 % | 0,30 |

« En commun » : rues bloquées dans les deux calculs, divisées par les rues bloquées dans au moins un. Sur six calculs, seules 22 rues sur 554 sont bloquées à chaque fois. SUMO (1.29.0) se bloque aussi : après 1 h 40 à la pointe, 12 701 voitures arrivées sur 27 697 demandées en deux heures.

## Ce qui manque

1. Les plans de feux réels : durées, ordre des phases et décalages entre carrefours (Ville ou Département).
2. Les files réservées pour tourner et la longueur de stockage aux carrefours.
3. Au moins une journée de comptages par quart d'heure dans la ville.

Tant que les décalages sont inconnus, l'endroit où un bouchon se forme dépend surtout du hasard.

## Fichiers

- `sources/` : `chemins.js` (itinéraires), `zone_ville.py` et `phases.py` (réseau et feux), `moteur_ville.js`, `t1.js` (contrôle contre l'essai v2), `t2.js` et `t3.js` (ville entière), `accord.js` (accord entre calculs), `sumo_ville.py`. Les chemins de fichiers sont ceux du dossier de travail d'origine, à adapter.
- `donnees/` : réseau et feux par tirage, itinéraires. `resultats/` : sorties brutes.
