# Reconstruit la page v64 à partir de la page et des données de la v63. usage : construire64.sh <dossier des tirages de la v62> <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"
python3 "$H/patch_moteur.py" "$H/moteur_v62.js" "$H/regle_s1.js" "$H/moteur_v64.js"
python3 "$H/donnees64.py" "$H/donnees_v63.json" "$H/attributs_brins.json" "$1" "$H/plan_republique.json" "$H/donnees_v64.json"
python3 "$H/ui64.py" "$H/ui_base_v63.html" "$H/ui.html"
python3 "$H/assemble.py" "$H/donnees_v64.json" "$H/moteur_v64.js" "$2"
