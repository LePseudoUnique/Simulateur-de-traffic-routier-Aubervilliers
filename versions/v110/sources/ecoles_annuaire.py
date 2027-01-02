"""Prépare calcul/ecoles.csv à partir de l'Annuaire de l'éducation (ministère de l'Éducation nationale, Licence Ouverte 2.0).
usage : prepare_ecoles.py annuaire.json ecoles.csv
Garde les écoles, collèges et lycées ouverts d'Aubervilliers. Retire les services administratifs et l'institut médico-éducatif. Une section rattachée (SEGPA, section professionnelle) n'a pas de fiche à elle : elle est à la même adresse que son établissement.
Contrôle : chaque adresse est cherchée dans la Base Adresse Nationale ; un écart de plus de 60 m est signalé dans la colonne « controle »."""
import csv,json,re,sys,math,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
R=json.load(open(sys.argv[1]))['results']
def nom(r):
    n=re.sub(r'\s+',' ',r['nom_etablissement']).strip()
    n=re.sub(r'^Ecole','École',n).replace(' Publique ',' ').replace('École Primaire','École primaire').replace('Collège Rosa Luxembourg','Collège Rosa Luxemburg')
    return n
def adr(r):
    a=re.sub(r'\s+',' ',r['adresse_1']).strip()
    return a[0].upper()+a[1:]
def niveau(r):
    if r['type_etablissement']!='Ecole': return r['type_etablissement']
    return {('1','0'):'Maternelle',('0','1'):'Élémentaire'}.get((str(r['ecole_maternelle']),str(r['ecole_elementaire'])),'Maternelle et élémentaire')
def ban(r):
    u='https://api-adresse.data.gouv.fr/search/?'+urllib.parse.urlencode({'q':adr(r),'citycode':'93001','limit':1})
    for _ in range(3):
        try:
            f=json.load(urllib.request.urlopen(u,timeout=20))['features']
            return f and (f[0]['geometry']['coordinates'][::-1],f[0]['properties']['label'],f[0]['properties']['type'])
        except Exception as e: err=e
    return None
L=[r for r in R if r['type_etablissement'] in('Ecole','Collège','Lycée') and r['etat']=='OUVERT' and not r['libelle_nature'].startswith('SECTION')]
with ThreadPoolExecutor(6) as ex: B=list(ex.map(ban,L))
with open(sys.argv[2],'w',encoding='utf8',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow('uai,nom,niveau,secteur,adresse,lat,lon,rue_entree,precision,controle,date_source,actif'.split(','))
    for r,b in sorted(zip(L,B),key=lambda x:nom(x[0])):
        la,lo=r['latitude'],r['longitude']; c='non contrôlée'
        if b:
            d=math.hypot((la-b[0][0])*111195,(lo-b[0][1])*73100); c=f'écart {d:.0f} m' + (' : '+b[1] if d>60 else '')
        p='numéro' if 'uméro' in r['precision_localisation'] else 'rue seulement'
        w.writerow([r['identifiant_de_l_etablissement'],nom(r),niveau(r),r['statut_public_prive'],adr(r),round(la,6),round(lo,6),'',p,c,r['date_maj_ligne'],1])
