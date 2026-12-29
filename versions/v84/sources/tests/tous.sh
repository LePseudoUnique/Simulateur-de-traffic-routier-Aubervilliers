# bash tests.sh dossier_version dossier_journaux : tous les contrôles, trois à la fois
V="$1"; Z="$2"; mkdir -p "$Z"; cd "$V/sources/tests"; P="$(ls "$V"/simulateur_v*.html)"
un(){ n=$1; shift; o="$Z/${n}_$(echo $*|tr -c "a-z0-9\n" _|tail -c 9).log"; timeout 1700 node $n.js "$P" "$@" > "$o" 2>&1; echo "code $?" >> "$o"; }; export -f un; export P Z
printf '%s\n' "ouverture" "effets $Z" "projet $Z" "climat $Z" "partage $Z" "telephone $Z" "journee $Z ordi" "journee $Z tel" "types $Z" "fiabilite $Z" "calques $Z ordi" "calques $Z tel" "situations_page $Z ordi" "situations_page $Z tel" "zones $Z ordi" "zones $Z tel" "victimes $Z ordi" "victimes $Z tel" "animation_couleurs ordi" "animation_couleurs tel" "animation_rejouer ordi" "animation_rejouer tel" "hasard ordi 5 60" "hasard android 6 60" "moi $Z ordi" "moi $Z tel" "nouveautes $Z ordi" "nouveautes $Z tel" "chercher ordi" "chercher tel" | xargs -P 3 -I{} bash -c 'un {}'
echo fini
