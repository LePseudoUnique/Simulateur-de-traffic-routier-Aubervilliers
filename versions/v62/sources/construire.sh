# Reconstruit la page v62. usage : construire.sh ../calcul
# TIRAGES : dossier des 17 tirages (od_0.json à od_16.json), sert aux origines par commune et par rue
set -e; cd "$(dirname "$0")"; C="$(cd "$1"; pwd)"; T="${TIRAGES:-../../tirages}"; mkdir -p tmp; cp "$C/carte_comparative.html" tmp/page.html; cd tmp
node ../dump.js "$PWD/page.html" >/dev/null
python3 ../extract59.py page.html layers.json "$C/validation_comptages_sections.csv" "${EMPRISE:-/mnt/project-files/projet auber circu/cache/00ee79db05224fc9a8755477c292d562fbff2c3a.json}" ../osm_bg.json data.json >/dev/null
python3 ../projet59.py data.json donnees59.json
node ../tirages.js donnees59.json engine.js ../commerces_aubervilliers.json ../tirages tirages.json || echo "ECART TIRAGES"
python3 ../donnees60.py donnees59.json ../commerces_aubervilliers.json tirages.json donnees60.json
python3 ../donnees61.py donnees60.json ../plan_trace.json "$C/bus_lignes_61.json" donnees61.json
node ../local.js donnees61.json engine.js ../tirages ../quartiers_par_troncon.json local.json
python3 ../donnees61.py donnees60.json ../plan_trace.json "$C/bus_lignes_61.json" donnees61.json local.json
python3 ../origines62.py donnees61.json "$T" ../temps_transports.json "$C" origines.json
python3 ../donnees62.py donnees61.json origines.json ../donnees_v62.json
cp engine.js ../moteur_v62.js; python3 ../assemble.py ../donnees_v62.json ../moteur_v62.js ../../simulateur_v62.html
