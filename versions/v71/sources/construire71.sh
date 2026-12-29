# Reconstruit la page v71. usage : construire71.sh <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"; T="$(mktemp -d)"
python3 "$H/plan2/donnees66.py" "$H/donnees_v64.json" "$H/quartiers_par_troncon.json" "$T/a.json"
python3 "$H/donnees67.py" "$T/a.json" "$H/quartiers_67.json" "$T/b.json"
python3 "$H/donnees69.py" "$T/b.json" "$H/plan2/autres_plans.json" "$H/plan2/solidite_20.json" "$T/c.json"
python3 "$H/donnees71.py" "$T/c.json" "$H/troncons_bus.json" "$H/donnees_v71.json" "$H/../calcul/rues_hors_plan.csv"
python3 "$H/ui71.py" "$H/ui_base_v69.html" "$H/calques.js" "$H/ui.html" - "$H/actualiser.js"
python3 "$H/assemble.py" "$H/donnees_v71.json" "$H/moteur_v71.js" "$1"
