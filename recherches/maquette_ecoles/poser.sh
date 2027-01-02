# pose la partie « Écoles » sur une copie d'une version. usage : poser.sh <dossier de la copie> <numéro>
set -e; H="$(cd "$(dirname "$0")"; pwd)"; V="$1"; N="$2"; S="$V/sources"
cp "$H/ecoles.csv" "$V/calcul/ecoles.csv"; cp "$H/ecoles.py" "$S/"; cp "$H/prepare_ecoles.py" "$S/ecoles_annuaire.py"; cp "$H/ecoles_test.js" "$S/tests/ecoles.js"
python3 "$H/patch_ecoles.py" "$S/page"
python3 - "$V" <<'P'
import sys; V=sys.argv[1]
def rep(f,o,n):
    s=open(f,encoding='utf8').read(); assert s.count(o)==1,(f,s.count(o),o); open(f,'w',encoding='utf8').write(s.replace(o,n))
rep(V+'/sources/construire.sh','python3 "$H/v101.py" "$H/donnees_page.json"\n','python3 "$H/v101.py" "$H/donnees_page.json"\npython3 "$H/ecoles.py" "$H/donnees_page.json"\n')
rep(V+'/sources/tests/tous.sh','"commerces $Z" ','"commerces $Z" "ecoles $Z" ')
f=V+'/calcul/influence_roles.csv'; s=open(f,encoding='utf8').read().rstrip('\n'); assert 'SRC-V108' not in s
open(f,'w',encoding='utf8').write(s+"\nSRC-V108;aucune;Écoles, collèges et lycées, pour le calque et les pages « Écoles » seulement. Ne change pas le trafic.\n")
P
python3 "$S/ecoles.py" "$S/donnees_page.json"; (cd "$S"; node influence_bilan.js | tail -1)
bash "$S/construire.sh" "$V/simulateur_v$N.html" | tail -2
