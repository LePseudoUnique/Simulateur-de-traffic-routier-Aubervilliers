"""Données des curseurs : dose.py donnees_page.json ordre_su.json [grille.json]. Complète donnees_page.json (clé « dose »)."""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__))+'/';L=lambda f:json.load(open(f))
d=L(sys.argv[1]);T=L(H+'quartiers_par_troncon.json')['troncons'];Q=L(H+'plan2/ordre.json')[L(H+'plan2/etapes.json')['fort']]
E=d['sim']['edges'];C=d['cat'];pl=L(H+'plan2/plan_quartiers_73.json')
cle=lambda a,b:'_'.join(map(str,sorted((int(a),int(b)))))
def q(c): return T.get(cle(*C[c]['id'].split('_')[:2]),{}).get('quartier') if c>=0 else None
B=[[] for _ in Q]
for i,e in enumerate(E):
    if any((e[k]>>2&1)!=(e[k]&1) for k in(2,3)):
        a=q(e[13]); assert a in Q,(i,a); B[Q.index(a)].append(i)
for k in('filtres','double_sens'):
    for a,b in zip(pl[k],d['plan'][k]): assert a['rue']==b['rue']; b['k']=Q.index(T[cle(a['u'],a['v'])]['quartier'])
n=[sum(f['k']<k for f in d['plan']['filtres']) for k in range(len(Q)+1)]
lent=[i for i,e in enumerate(E) if e[6]<e[5]]
ec=[i for i in lent if E[i][13]>=0 and any('(school' in p or '(kindergarten' in p for p in C[E[i][13]]['pois'])]
d['dose']={'quartiers':Q,'brinsQ':B,'filtres':n,'lent':[ec,lent],'su':[{'n':x['n'],'l':x['l']} for x in L(sys.argv[2])]}
if len(sys.argv)>3: d['dose']['grille']=L(sys.argv[3])
json.dump(d,open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':'));print('filtres',n,'brins',[len(b) for b in B],'20 km/h',len(ec),len(lent))
