# Reconstruit la page. usage : construire.sh <dossier du script v61 déjà calculé>
set -e; cd "$(dirname "$0")"; C="$1"; mkdir -p tmp; cp "$C/carte_comparative.html" tmp/page.html; cd tmp
node ../dump.js "$PWD/page.html" >/dev/null
python3 ../extract59.py page.html layers.json "$C/validation_comptages_sections.csv" "${EMPRISE:-/mnt/project-files/projet auber circu/cache/00ee79db05224fc9a8755477c292d562fbff2c3a.json}" ../osm_bg.json data.json >/dev/null
python3 ../projet59.py data.json donnees59.json
node ../tirages.js donnees59.json engine.js ../commerces_aubervilliers.json ../tirages tirages.json || echo "ECART TIRAGES"
python3 ../donnees60.py donnees59.json ../commerces_aubervilliers.json tirages.json donnees60.json
python3 ../donnees61.py donnees60.json ../plan_trace.json "$C/bus_lignes_61.json" ../donnees_v61.json
node ../local.js ../donnees_v61.json engine.js ../tirages ../quartiers_par_troncon.json local.json
python3 ../donnees61.py donnees60.json ../plan_trace.json "$C/bus_lignes_61.json" ../donnees_v61.json local.json
cp engine.js ../moteur_v61.js; python3 ../assemble.py ../donnees_v61.json ../moteur_v61.js ../simulateur_v61.html
