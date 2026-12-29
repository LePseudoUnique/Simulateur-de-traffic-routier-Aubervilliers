# Reconstruit la page v76. Adresses plus récentes : adresses76.py d'abord. usage : construire76.sh <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"; T="$(mktemp -d)"
python3 "$H/plan2/donnees66.py" "$H/donnees_etats.json" "$H/quartiers_par_troncon.json" "$T/a.json"
python3 "$H/donnees67.py" "$T/a.json" "$H/quartiers_67.json" "$T/b.json"
python3 "$H/donnees76.py" "$T/b.json" "$H/troncons_bus.json" "$H/donnees_v76.json" "$H/../calcul/rues_hors_plan.csv"
python3 "$H/assemble.py" "$H/donnees_v76.json" "$H/moteur_v76.js" "$1"; rm -r "$T"
