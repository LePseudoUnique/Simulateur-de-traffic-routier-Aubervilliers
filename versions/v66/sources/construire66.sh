# Reconstruit la page v66 à partir des fichiers de la v65. usage : construire66.sh <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"
python3 "$H/plan2/donnees66.py" "$H/donnees_v64.json" "$H/quartiers_par_troncon.json" "$H/donnees_v66.json"
python3 "$H/plan2/ui66.py" "$H/ui_base_v65.html" "$H/ui.html"
python3 "$H/assemble.py" "$H/donnees_v66.json" "$H/moteur_v65.js" "$1"
