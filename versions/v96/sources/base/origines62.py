"""Origines des voitures par commune et par rue, et temps en transports. Usage : origines62.py donnees.json dossier_od temps_transports.json dossier_calcul sortie.json"""
import json,glob,sys,csv,gzip,numpy as np
from collections import Counter,defaultdict
D,O,TC,CALC,OUT=sys.argv[1:6];d=json.load(open(D));com=d['sim']['communes'];ix={c['code']:i for i,c in enumerate(com)}
fs=sorted(glob.glob(O+'/od_*.json'),key=lambda f:int(f.split('_')[-1][:-5]));n=len(fs)
ent,sor=Counter(),Counter()
for r in csv.DictReader(gzip.open(CALC+'/demande_communes_62.csv.gz','rt'),delimiter=';'):
    q=float(r['veh_jour'])
    if r['categorie']=='entrant':ent[r['commune_o']]+=q
    if r['categorie']=='sortant':sor[r['commune_d']]+=q
T=defaultdict(lambda:np.zeros((2,n)));tot=np.zeros(n);seg=defaultdict(Counter)
cid={frozenset(c['id'].split('_')):i for i,c in enumerate(d['cat'])}
for j,f in enumerate(fs):
    b=json.load(open(f))['bilan'];tot[j]=sum(b['transit_o'].values())
    for s,k in enumerate(('transit_o','transit_d')):
        for c,v in b[k].items():T[c][s,j]=v
    for u,v,k,z in b['aretes']:
        i=cid.get(frozenset((u,v)))
        if i is not None:
            for c,q in z.items():seg[i][c]+=q/n
org=[]
for c in com:
    k=c['code'];t=T[k] if k in T else np.zeros((2,n));m=t.mean(1);x=dict(c=ix[k],entrant=round(ent[k]),sortant=round(sor[k]),transit_depart=round(m[0]),transit_arrivee=round(m[1]),part_transit=round(100*t.sum()/tot.sum(),1),part_transit_et=round(float(np.std(100*t.sum(0)/tot,ddof=1)),1))
    if k!='93001' and x['entrant']+x['sortant']+x['transit_depart']+x['transit_arrivee']>=20:x['fiab']='mid' if x['part_transit']>=4 or x['entrant']+x['sortant']>=1500 else 'ko';org.append(x)
org.sort(key=lambda x:-(x['entrant']+x['sortant']+x['transit_depart']+x['transit_arrivee']))
rues={}
for i,z in seg.items():
    s=sum(z.values())
    if s>=150:rues[i]=dict(veh=round(s),top=[[ix[c],round(100*q/s,1)] for c,q in z.most_common(5)])
t=json.load(open(TC));C2=t['codes'];p,q=[np.array(t[k],float) for k in('avec_rerb','sans_rerb')];ci={k:i for i,k in enumerate(C2)};tr={}
for f in fs:
    for l in json.load(open(f))['od'].values():
        for e in l:
            a,b=e[8],e[9]
            if a>=0 and b>=0 and a!=b and f'{a}_{b}' not in tr and com[a]['code'] in ci and com[b]['code'] in ci:
                x,y=p[ci[com[a]['code']],ci[com[b]['code']]],q[ci[com[a]['code']],ci[com[b]['code']]]
                if x==x:tr[f'{a}_{b}']=[round(x),round(y) if y==y else None]
src=dict(texte="INSEE navettes RP2023 (voiture), enquête régionale EGT 2018-2020 pour les autres motifs, ajustement sur comptages (facteur 2 au plus)",annee="2018-2023",tirages=n,traversants_jour=round(tot.mean()),traversants_et=round(tot.std(ddof=1)))
json.dump(dict(origines=dict(source=src,communes=org),origines_rues=rues,transports=dict(source="Horaires Île-de-France Mobilités, mardi 12 janvier 2027, départs 7 h 30 à 8 h 15, porte à porte en minutes : [avec RER B, sans RER B]. Sans tenir compte de la place dans les trains.",paires=tr)),open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
print(n,'tirages',src['traversants_jour'],len(org),'communes',len(rues),'rues',len(tr),'paires TC')
nm=lambda i:com[i]['nom']
for x in org[:12]:print(nm(x['c']),x)
for i in sorted(rues,key=lambda i:-rues[i]['veh'])[:6]:print(d['cat'][i]['nom'],rues[i]['veh'],[(nm(a),b) for a,b in rues[i]['top']])
