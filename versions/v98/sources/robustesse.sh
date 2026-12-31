# Recalcule la solidité des plans (environ 3 heures sur 4 cœurs), puis lancer construire.sh. Un calcul interrompu reprend où il s'est arrêté.
# usage : bash robustesse.sh        Effacer robustesse/*.json d'abord si les plans, les trajets, le moteur ou les hypothèses ont changé.
set -e; H="$(cd "$(dirname "$0")"; pwd)"; mkdir -p "$H/robustesse" "$H/../tirages/part_transit"
node "$H/recalage.js" "$H/donnees_page.json" "$H/moteur.js" "$H/../tirages" "$H/recalage.json" "$H/../tirages/part_transit"
for m in un tirages combi; do node "$H/robustesse.js" $m "$H/robustesse/$m.json"; done
node "$H/precision.js" "$H/robustesse/precision.json"; node "$H/robustesse_bilan.js"
