# Reconstruit la page v65 (données de la v64, moteur accéléré). usage : bash construire65.sh <sortie.html>
set -e; H="$(cd "$(dirname "$0")"; pwd)"
python3 "$H/patch_moteur65.py" "$H/moteur_v64.js" "$H/moteur_v65.js"
python3 "$H/ui65.py" "$H/ui_base_v64.html" "$H/ui.html"
python3 "$H/assemble.py" "$H/donnees_v64.json" "$H/moteur_v65.js" "$1"
