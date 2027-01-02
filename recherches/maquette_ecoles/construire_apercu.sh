# construit l'aperçu : copie de la v103 + bandeau de la v104 + écoles. Rien n'est écrit dans les versions livrées.
set -e; cd /home/user/w; rm -rf ap; cp -r v103 ap; python3 patch104.py ap/page >/dev/null; python3 prep/patch_ecoles.py ap/page
python3 - <<'P'
import csv,json
d=json.load(open('ap/donnees_page.json'));L=[]
for r in csv.DictReader(open('prep/ecoles.csv')):
    if r['actif']!='1': continue
    L.append({'nom':r['nom'],'niv':r['niveau'],'sect':r['secteur'],'adr':r['adresse'],'la':float(r['lat']),'lo':float(r['lon']),'entree':r['rue_entree'],'sur':int(r['precision']=='numéro' and ' : ' not in r['controle'])})
d['ecoles']={'source':'https://data.education.gouv.fr/explore/dataset/fr-en-annuaire-education/','date':'2026-12-23','liste':L}
json.dump(d,open('ap/donnees_page.json','w'),ensure_ascii=False,separators=(',',':'))
P
sed -i "s/= 'Version ' + D.versions\[0\].v;/= 'Aperçu écoles, version ' + D.versions[0].v;/" ap/page/detail.js; grep -c 'Aperçu écoles' ap/page/detail.js
python3 ap/assemble.py ap/donnees_page.json ap/moteur.js apercu.html
