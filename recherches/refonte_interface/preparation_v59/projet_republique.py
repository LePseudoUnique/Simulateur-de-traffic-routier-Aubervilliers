"""Fige le projet avenue de la République (étude Systra, scénario 2 : sens unique nord -> sud).
Ajoute la rue Ferragus entre Victor Hugo et la République, fermée pour travaux et donc absente du graphe v56.
Ces brins portent le drapeau 1024 : le moteur ne les ouvre qu'avec le projet, l'état actuel ne change pas."""
import json,math,sys
d=json.load(open(sys.argv[1]));S=d['sim'];N=S['nodes'];E=S['edges'];nm=S['names'];C=d['cat']
def node(a,b): 
    i=[k for k,n in enumerate(N) if abs(n[0]-a)<2e-5 and abs(n[1]-b)<2e-5]; assert len(i)==1,(a,b,i); return i[0]
hugo,rep,dom=node(48.91409,2.3808),node(48.91334,2.3826),node(48.91386,2.38229)
for e in E:
    if e[11]&1024: e[11]=(e[11]&~1024)|4096      # ancien brin virtuel Heurtault-Goulet : hors projet
N.append([48.91398,2.38196,1]); J=len(N)-1
fer=[[48.91409,2.3808],[48.91406,2.38096],[48.91398,2.38196]]; av=[[48.91398,2.38196],[48.91379,2.38216],[48.91334,2.3826]]; do=[[48.91379,2.38216],[48.91386,2.38229]]
L=lambda p:sum(math.hypot((a[0]-b[0])*111195,(a[1]-b[1])*73100) for a,b in zip(p,p[1:]))
def tpl(name,f): return next(e for e in E if e[14]>=0 and nm[e[14]]==name and e[2]&1 and f(e))
tF=tpl('Rue Ferragus',lambda e:e[0]==hugo); tR=tpl('Avenue de la République',lambda e:e[0]==rep); tD=tpl('Rue Achille Domart',lambda e:e[0]==dom)
def add(u,v,pts,t,ident):
    c=dict(C[t[13]]); c.update(id=ident,coords=pts,lat=pts[len(pts)//2][0],lon=pts[len(pts)//2][1],tr0=0,tot0=0,proj=True,motif='Fermée pour les travaux de la ligne 15 dans le réseau actuel. Rouverte par le projet.',reco='Itinéraire du projet avenue de la République')
    C.append(c); e=list(t); e[0],e[1],e[2],e[3],e[4]=u,v,0,0,round(L(pts),1); e[11]=1024|8|(e[11]&(4|16)); e[13]=len(C)-1; E.append(e)
add(hugo,J,fer,tF,'projet_ferragus'); add(J,rep,av,tR,'projet_republique'); add(J,dom,do,tD,'projet_domart')
d['projet']={'pieton':[[48.91484,2.38117],[48.91459,2.38137],[48.91409,2.38185],[48.91398,2.38196]],'detour':[fer,av],
 'avenue':sorted({e[13] for e in E if e[13]>=0 and nm[e[14]]=='Avenue de la République'} if True else [])}
d['parvis']=[]
# Position des comptages : RD 20 ramené devant la station-service de l'avenue (OSM 1432006008), v56 le plaçait rue Paul Bert.
# L'arc Paris 1722 est sur le boulevard Ney, la v56 le comparait à la rue Charles Lauth : comparaison retirée.
for c in d['cnt']:
    if 'RD 20 station' in c['nom']: c['c']=[48.90939,2.38642]
    if 'arc 1722' in c['src']: c['rue']='Boulevard Ney'; c['sim']=None
assert sum(c['sim'] is None for c in d['cnt'])==1
json.dump(d,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
print(len(E),len(C),[(nm[e[14]],e) for e in E[-3:]]); print({C[i]['nom'] for i in d['projet']['avenue']})
