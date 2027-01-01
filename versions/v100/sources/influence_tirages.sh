# Refait les trajets et leur réglage sur les comptages en retirant ou en changeant une source à la fois (v94). Environ une heure sur 4 cœurs.
# usage : bash influence_tirages.sh dossier_de_travail [essai...]     PYTHON=... pour choisir l'interpréteur (networkx, osmnx, geopandas, scipy, folium).
# Chaque essai travaille sur une copie de calcul/ : rien n'est modifié dans la version. Un essai déjà fini est gardé.
set -e; H="$(cd "$(dirname "$0")"; pwd)"; T="$1"; shift; mkdir -p "$T"; T="$(cd "$T"; pwd)"; export H T PY="${PYTHON:-python3}"
un(){ n=$1; [ -f "$T/$n/od_4.json" ] && return 0; d="$T/_calcul_$n"; rm -rf "$d"; cp -r "$H/../calcul" "$d"; o=""; e=""
  case $n in publie) ;; virages) o="--sans-restrictions-virages";; densite) o="--sans-iris";; navettes_direction) o="--sans-mobpro";; axes) o="--spatialisation-locale 0";; fines) o="--part-irrigation-capillaire 0";;
    locaux_bas) o="--mult-local-tous-motifs $(awk 'BEGIN{print 98400*0.07/(25.2*172.8)*0.85}')";; locaux_haut) o="--mult-local-tous-motifs $(awk 'BEGIN{print 98400*0.07/(25.2*172.8)*1.15}')";; *) e=$n;; esac
  (cd "$d"; ESSAI_SOURCE=$e "$PY" etude_circulation_aubervilliers_83.py --tirages 0-4 --dossier-tirages "$T/$n" --coeurs 1 $o > "$T/$n.log" 2>&1) && echo "fini $n" || echo "ECHEC $n"; rm -rf "$d"; }; export -f un
[ $# -gt 0 ] || set -- publie comptages systra reglage communes quartiers equipements densite navettes_direction locaux_bas locaux_haut axes fines virages fond periph70
printf '%s\n' "$@" | xargs -P "${COEURS:-4}" -I{} bash -c 'un {}'
