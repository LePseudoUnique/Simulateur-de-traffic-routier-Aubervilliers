# Refait les données de la page à partir de ../calcul et ../tirages. À lancer avant construire76.sh, seulement si le calcul Python change.
set -e; H="$(cd "$(dirname "$0")"; pwd)"; R="$(cd "$H/.."; pwd)"
python3 "$H/plan2/trace_plan.py" "$R/calcul/plan_quartiers_73.json" "$R/calcul/cache_reseau_aubervilliers_v6.pkl" "$H/base/plan_trace.json"
cp "$R"/tirages/od_[1-4].json "$H/base/tirages/"; TIRAGES="$R/tirages" bash "$H/base/construire.sh" "$R/calcul"
python3 "$H/donnees64.py" "$H/base/donnees_v62.json" "$H/attributs_brins.json" "$R/tirages" "$H/plan_republique.json" "$H/donnees_v64.json"
rm -rf "$H/base/tmp"; bash "$H/situations.sh" $1
