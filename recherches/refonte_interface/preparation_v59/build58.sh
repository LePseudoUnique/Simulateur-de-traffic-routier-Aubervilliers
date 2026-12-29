set -e; cd "$(dirname "$0")"; W=$PWD
cd v58; python3 ../extract.py page.html layers.json "/mnt/user-data/uploads/projet auber circu/validation_comptages_sections.csv" "/mnt/project-files/projet auber circu/cache/00ee79db05224fc9a8755477c292d562fbff2c3a.json" ../osm_bg.json data.json >/dev/null
python3 ../projet_republique.py data.json data2.json >/dev/null; ln -sfn ../npm npm; cp ../ui.html ui.html; python3 ../assemble.py maquette.html data2.json
