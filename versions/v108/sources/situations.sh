# Applique calcul/etat_des_rues.csv puis recalcule les résultats des trois situations (environ 45 min sur 4 cœurs).
# À lancer après chaque changement d'une ligne du tableau, puis construire.sh. usage : bash situations.sh [essai]   (essai = 1 tirage, 10 passages, pour vérifier vite)
set -e; H="$(cd "$(dirname "$0")"; pwd)"; R="$(cd "$H/.."; pwd)"; P="$H/plan2"; T="$(mktemp -d)"
python3 "$H/etat.py" "$H/donnees_v64.json" "$R/calcul/etat_des_rues.csv" "$T/a.json" "$R/calcul/bus_lignes_61.json" "$R/calcul/variantes_sens_uniques.json"
N=$(python3 -c "import json;print(json.load(open('$P/etapes.json'))['leger'])"); python3 "$P/plan2.py" "$T/a.json" "$H/quartiers_par_troncon.json" "$P/ordre.json" $N "$P/rend.json" "$T/e.json"
IT=50; if [ "$1" = essai ]; then IT=10; export NT=1; fi
node "$H/situations.js" "$T/a.json" "$H/moteur.js" "$R/tirages" "$H/quartiers_par_troncon.json" "$H/carreaux_200m_aubervilliers_93001.csv" "$H/base/commerces_aubervilliers.json" "$P/rend.json" "$P/situations.json" $IT
node "$H/tirages_rues.js" "$T/a.json" "$H/moteur.js" "$R/tirages" "$P/rend.json" "$H/rues_tirages.json"   # trafic par rue, pour « Et dans ma rue ? » (environ 6 min)
mv "$T/a.json" "$H/donnees_etats.json"; rm -r "$T"
echo "Lancer ensuite construire.sh, puis heures_tirages.js (effet heure par heure, environ 25 min) et climat_tirages.js (CO2 et accidents, environ 1 h 30, voir methode_co2_accidents.md), puis encore construire.sh"
