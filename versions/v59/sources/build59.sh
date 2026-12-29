# usage : build59.sh <dossier de travail> <dossier de la version source>
set -e; W=$(cd "$(dirname "$0")"; pwd); cd "$W/$1"
python3 $W/extract59.py page.html layers.json "$2/validation_comptages_sections.csv" "/mnt/project-files/projet auber circu/cache/00ee79db05224fc9a8755477c292d562fbff2c3a.json" $W/osm_bg.json data.json >/dev/null
python3 $W/projet59.py data.json data2.json; ln -sfn $W/npm npm; cp $W/ui.html ui.html; python3 $W/assemble.py maquette.html data2.json
