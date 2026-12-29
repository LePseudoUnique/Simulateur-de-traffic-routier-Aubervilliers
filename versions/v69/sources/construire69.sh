# Reconstruit la page v69. usage : construire69.sh <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"; T="$(mktemp -d)"
python3 "$H/plan2/donnees66.py" "$H/donnees_v64.json" "$H/quartiers_par_troncon.json" "$T/a.json"
python3 "$H/donnees67.py" "$T/a.json" "$H/quartiers_67.json" "$T/b.json"
python3 "$H/donnees69.py" "$T/b.json" "$H/plan2/autres_plans.json" "$H/plan2/solidite_20.json" "$H/donnees_v69.json"
python3 "$H/ui69.py" "$H/ui_base_v68.html" "$H/ui.html"
python3 "$H/assemble.py" "$H/donnees_v69.json" "$H/moteur_v69.js" "$1"
