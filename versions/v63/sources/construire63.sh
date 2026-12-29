# Reconstruit la page v63. usage : construire63.sh <donnees.json> <moteur.js> <sortie.html>
# Pour un autre plan de filtres : donner le donnees.json et le moteur produits avec ce plan. Le bilan est recalculé, la page ne change pas.
set -e; H="$(cd "$(dirname "$0")"; pwd)"; T="$(mktemp -d)"
node "$H/indicateurs63.js" "$1" "$2" "${TIRAGES:-$H/tirages}" "$H/quartiers_par_troncon.json" "$H/carreaux_200m_aubervilliers_93001.csv" "$T/ind.json"
python3 "$H/ui63.py" "$H/ui_base_v61.html" "$H/ui.html"
python3 -c "import json,sys;d=json.load(open(sys.argv[1]));d['ind']=json.load(open(sys.argv[2]));json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))" "$1" "$T/ind.json" "$H/donnees_v63.json"
python3 "$H/assemble.py" "$H/donnees_v63.json" "$2" "$3"
