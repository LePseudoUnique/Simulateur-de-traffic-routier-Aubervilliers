# Tests de robustesse, comparaison avec SUMO (essai v1, 26/12/2026)

Copie de travail de la v72. Aucun fichier du simulateur n'a été modifié.

- `resultats_variantes.csv` : baisse du transit de quartier et durée des trajets, pointe, tirages 0 à 4.
- `quai.json` : trafic des axes (véhicules par jour, deux sens) selon la capacité des rues tertiaires, 50 itérations.
- `prep.py` ajoute au moteur de la v72 la mesure de l'écart à l'équilibre ; `run.js` lance un lot décrit dans `j*.json` ; `quai.js` refait le test du quai. Ils attendent la v72 dans `../v72/`.
- Refaire : `python3 prep.py DOSSIER_PARENT_DE_v72`, puis `node run.js j0.json` et `node quai.js`.
- `felix_faure/lire.py` lit les sorties de `simulation_dynamique/essai_v1/sources/sumo_zone.py`, lancé avec SUMO 1.29.0.
- Code de SUMO lu : commit 82ccecb8bcffde1c7af523a77c9fd25f7834f5db. Aucun code de SUMO n'est repris ici.

Contrôle : à 10 itérations, le programme redonne les chiffres publiés de la v72 (-24,77 % ± 6,14 pour les sens uniques).
Limite : les variantes de capacité ont été faites sans refaire l'ajustement des trajets sur les comptages.
