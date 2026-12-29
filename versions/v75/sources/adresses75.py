"""Prépare la recherche d'adresse et les sorties de ville (v75).
usage : adresses75.py adresses-93.csv.gz adresses-75.csv.gz donnees.json AAAA-MM-JJ sortie.json
Fichiers de la Base Adresse Nationale : https://adresse.data.gouv.fr/data/ban/adresses/latest/csv/ (Licence Ouverte 2.0).
Seuls le numéro, la rue et la position sont gardés. La base ne contient aucun nom d'habitant.
AAAA-MM-JJ = date du fichier. À relancer quand la base ou le réseau change, puis construire75.sh."""
import csv,gzip,json,math,sys
F93,F75,DON,DATE,OUT=sys.argv[1:6]
def lire(f):
    with gzip.open(f,'rt',encoding='utf-8') as h: yield from csv.DictReader(h,delimiter=';')
d=json.load(open(DON,encoding='utf8'));S=d['sim'];N=S['nodes'];E=S['edges']
rues={};voisins=[];n=0;vus=set()
la=[p[0] for p in d['comm']];lo=[p[1] for p in d['comm']];bb=(min(la)-.01,max(la)+.01,min(lo)-.015,max(lo)+.015)
for f in (F93,F75):
    for r in lire(f):
        try: a,o=float(r['lat']),float(r['lon'])
        except ValueError: continue
        if r['code_insee']=='93001':
            k=(r['nom_voie'],r['numero'],r['rep'].lower())
            if k in vus: continue            # plusieurs entrées pour un même numéro : la première suffit
            vus.add(k);rep=k[2].replace('quarter','quater');rues.setdefault(k[0],[]).append((int(k[1]),rep,a,o));n+=1
        elif bb[0]<a<bb[1] and bb[2]<o<bb[3]: voisins.append((a,o,r['nom_commune'].split(' ')[0] if r['nom_commune'].startswith('Paris') else r['nom_commune']))
# position en cent-millièmes de degré (environ 1 m), comptée depuis (48.9, 2.36)
R=[[nom,[[f"{x[0]}{(' '+x[1]) if x[1] else ''}",round((x[2]-48.9)*1e5),round((x[3]-2.36)*1e5)] for x in sorted(v)]] for nom,v in sorted(rues.items())]
def commune(p):
    q=min(voisins,key=lambda v:(v[0]-p[0])**2+((v[1]-p[1])*.657)**2);return q[2] if math.hypot((q[0]-p[0])*111195,(q[1]-p[1])*73100)<400 else ''
# commune voisine de chaque sortie, par brin : [brin, commune]
P=[]
for g in S['border_gates']:
    for k,b in (('out_e',1),('in_e',0)):
        for e in g[k]: P.append([e,commune(N[E[e][b]])])
json.dump({'date':DATE,'n':n,'rues':R,'portes':P},open(OUT,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
from collections import Counter
print(n,'adresses,',len(R),'rues ;',len(P),'brins de sortie',Counter(x[1] for x in P))
