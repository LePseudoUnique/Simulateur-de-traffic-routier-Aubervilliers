# Reconstruit la page v75. Adresses plus récentes : adresses75.py d'abord. usage : construire75.sh <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"; T="$(mktemp -d)"
python3 "$H/plan2/donnees66.py" "$H/donnees_etats.json" "$H/quartiers_par_troncon.json" "$T/a.json"
python3 "$H/donnees67.py" "$T/a.json" "$H/quartiers_67.json" "$T/b.json"
python3 "$H/donnees75.py" "$T/b.json" "$H/troncons_bus.json" "$H/donnees_v75.json" "$H/../calcul/rues_hors_plan.csv"
python3 "$H/assemble.py" "$H/donnees_v75.json" "$H/moteur_v75.js" "$1"; rm -r "$T"
