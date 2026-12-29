# Reconstruit la page v82.1. CO2 et accidents : climat_tirages.js, à relancer dans les mêmes cas. Effet heure par heure des plans : heures_tirages.js, à relancer si les plans ou le profil de la journée changent. Adresses plus récentes : adresses.py d'abord. usage : construire.sh <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"; T="$(mktemp -d)"
python3 "$H/plan2/donnees66.py" "$H/donnees_etats.json" "$H/quartiers_par_troncon.json" "$T/a.json"
python3 "$H/donnees67.py" "$T/a.json" "$H/quartiers_67.json" "$T/b.json"
python3 "$H/donnees.py" "$T/b.json" "$H/troncons_bus.json" "$H/donnees_page.json" "$H/../calcul/rues_hors_plan.csv"
python3 "$H/textes.py" "$H/donnees_page.json" "$H/../calcul"
node "$H/fiabilite.js" "$H/donnees_page.json" "$H/moteur.js" "$H/../calcul" "$H/../tirages" "$H/../fiabilite_par_comptage.csv"
node "$H/depart.js" "$H/donnees_page.json" "$H/moteur.js"
python3 "$H/assemble.py" "$H/donnees_page.json" "$H/moteur.js" "$1"; rm -r "$T"
