# Reconstruit la page v73. usage : construire73.sh <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"; T="$(mktemp -d)"
python3 "$H/plan2/donnees66.py" "$H/donnees_etats.json" "$H/quartiers_par_troncon.json" "$T/a.json"
python3 "$H/donnees67.py" "$T/a.json" "$H/quartiers_67.json" "$T/b.json"
python3 "$H/donnees73.py" "$T/b.json" "$H/troncons_bus.json" "$H/donnees_v73.json" "$H/../calcul/rues_hors_plan.csv"
python3 "$H/ui73.py" "$H/ui_base_v69.html" "$H/calques.js" "$H/ui.html" - "$H/actualiser.js"
python3 "$H/assemble.py" "$H/donnees_v73.json" "$H/moteur_v73.js" "$1"; rm -r "$T"
