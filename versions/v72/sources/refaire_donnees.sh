# Refait donnees_v64.json et les chiffres du plan à 20 filtres à partir de ../calcul et ../tirages. À lancer avant construire72.sh, seulement si le calcul change.
set -e; H="$(cd "$(dirname "$0")"; pwd)"; R="$(cd "$H/.."; pwd)"; T="$(mktemp -d)"; mkdir "$T/t"; for i in 0 1 2 3 4; do cp "$R/tirages/od_$i.json" "$T/t/"; done
cp "$T"/t/od_[1-4].json "$H/base/tirages/"; TIRAGES="$R/tirages" bash "$H/base/construire.sh" "$R/calcul"
Q="$H/quartiers_par_troncon.json"; C="$H/carreaux_200m_aubervilliers_93001.csv"; M="$H/moteur_v71.js"
node "$H/indicateurs63.js" "$H/base/donnees_v62.json" "$M" "$T/t" "$Q" "$C" "$T/ind.json"
python3 -c "import json,sys;d=json.load(open(sys.argv[1]));d['ind']=json.load(open(sys.argv[2]));json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))" "$H/base/donnees_v62.json" "$T/ind.json" "$T/d63.json"
python3 "$H/donnees64.py" "$T/d63.json" "$H/attributs_brins.json" "$R/tirages" "$H/plan_republique.json" "$H/donnees_v64.json"
P="$H/plan2"; python3 "$P/plan2.py" "$H/donnees_v64.json" "$Q" "$P/ordre.json" 9 "$P/rend.json" "$T/e.json"
node "$P/stats66.js" "$T/e.json" "$M" "$T/t" "$P/stats_e.json"; node "$H/indicateurs63.js" "$T/e.json" "$M" "$T/t" "$Q" "$C" "$P/ind_e.json"
node "$H/base/local.js" "$T/e.json" "$M" "$T/t" "$Q" "$P/loc_e.json"; node "$H/base/tirages.js" "$T/e.json" "$M" "$H/base/commerces_aubervilliers.json" "$T/t" "$P/tir_e.json"
rm -rf "$H/base/tmp"
