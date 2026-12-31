# Scripts de la v80 (part de l'heure de pointe)

À lancer depuis le dossier de la version. Les chemins sont donnés en arguments.

| Fichier | Rôle |
|---|---|
| `niveaux.js` | trafic et temps de passage à plusieurs niveaux de demande |
| `controle_bus.py` | compare ces temps aux horaires de bus, écrit `calcul/journee/controle_bus.csv` |
| `retards.js` | recalcule le retard propre à chaque rue à partir des horaires de bus |
| `plans.js` | effet des plans de sens uniques sur n'importe quels tirages, ville d'aujourd'hui |
| `plans_situation.js` | même chose pour une autre situation (`SIT=definitive CAS0=1 node ...`) |
| `itineraires.js` | durée des 6 itinéraires relevés sur Google Maps par Systra |
| `sensibilite/` | les 11 jeux d'hypothèses du tableau « Solidité », et les plans à 12 et 13 rues |
| `bilan.py` | tableau avant / après : `python3 bilan.py <v79> <v80>` |
| `tirages_6_pct/`, `tirages_8_5_pct/` | 5 tirages réglés avec une part de 6 %, et avec 8,5 %, refaits en v83 |

## Refaire les tirages de trajets

Dans `calcul/`, en plusieurs parties qui peuvent tourner en même temps :

    python3 etude_circulation_aubervilliers_83.py --tirages 0-4 --dossier-tirages ../tirages

La variable `PART_POINTE=0.06` remplace la valeur du fichier de réglage, pour un essai seulement.

## Refaire le tableau « Solidité »

    node sources/sensibilite.js preparation/part_pointe/sensibilite/jeux.json sources/moteur.js preparation/part_pointe/sensibilite/plan_12_rues.json sources/plan2/rend.json sources/plan2/sensibilite.json

Environ 30 minutes sur 4 cœurs. Puis `sources/construire.sh`. Pour tester les 13 rues, prendre `plan_13_rues.json` et un autre fichier de sortie : la colonne 1 est alors celle des 13 rues.
