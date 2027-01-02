# Recalcule l'influence de chaque source (environ 2 heures sur 4 cœurs), puis lancer construire.sh. Un calcul interrompu reprend où il s'est arrêté.
# usage : bash influence.sh dossier_de_travail     PYTHON=... pour l'interpréteur. À relancer si les données, les trajets, les plans ou le moteur changent : effacer d'abord influence/essais.json.
# Ajouter un essai : une ligne dans influence_essais.json. Ajouter une source : une ligne dans ../calcul/influence_roles.csv.
set -e; H="$(cd "$(dirname "$0")"; pwd)"; mkdir -p "$H/influence" "$1"; T="$(cd "$1"; pwd)"
bash "$H/influence_tirages.sh" "$T"
for t in 0 1 2 3 4; do cmp "$T/publie/od_$t.json" "$H/../tirages/od_$t.json"; done   # sans rien changer, on retrouve les trajets publiés
node "$H/influence.js" "$T" "$H/influence/essais.json"; node "$H/influence_bilan.js"
