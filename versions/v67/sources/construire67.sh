# Reconstruit la page v67. usage : construire67.sh <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"; T="$(mktemp -d)"
python3 "$H/plan2/donnees66.py" "$H/donnees_v64.json" "$H/quartiers_par_troncon.json" "$T/d.json"
python3 "$H/donnees67.py" "$T/d.json" "$H/quartiers_67.json" "$H/donnees_v67.json"
python3 "$H/ui67.py" "$H/ui_base_v66.html" "$H/ui.html"
python3 "$H/assemble.py" "$H/donnees_v67.json" "$H/moteur_v65.js" "$1"
