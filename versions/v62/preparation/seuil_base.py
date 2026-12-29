# temps gagne (min) en passant par la ville, selon l'etat des voies rapides
import pickle,numpy as np,pandas as pd,networkx as nx
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from shapely import wkt,contains_xy
M=pickle.load(open('M.pkl','rb'));cr,_,ins,pos,GE=pickle.load(open('../inv/s0.pkl','rb'));ins=set(ins)
jd={(u,v,k):j for u,v,k,j,*_ in GE}
poly=wkt.loads(pickle.load(open('../n1/cache_reseau_aubervilliers_v5.pkl','rb'))['poly']).buffer(.0002)
SF=lambda r:1+.85*r**3.5+6.5*max(0,r-.9)**3
LF=lambda r:1+1.9*r**4+19*max(0,r-.7)**2
nl=list(M);ix={n:i for i,n in enumerate(nl)}
E=[]
for u,v,k,d in M.edges(keys=True,data=True):
    h=d['highway'] if isinstance(d['highway'],str) else d['highway'][0];fast=h.startswith(('motorway','trunk'))
    sp=float(d.get('speed_kph') or 30);t=d['length']/sp*3.6
    r=cr.get((u,v,k));j=jd.get((u,v,k)) or 0
    if fast:tt=None
    elif r is not None:tt=t*(SF if h.startswith(('prim','second')) else LF)(min(1.65,r))+j
    else:tt=t*SF(.56)+ (d['length']/300*8 if not h.endswith('link') else 0)   # axes hors ville : feu de 8 s tous les 300 m, hypothese
    y=(M.nodes[u]['y']+M.nodes[v]['y'])/2;x=(M.nodes[u]['x']+M.nodes[v]['x'])/2
    E.append((ix[u],ix[v],t,j,tt,fast,(not fast) and bool(contains_xy(poly,x,y)),bool('phérique' in str(d.get('name'))or h=='trunk')))
E=pd.DataFrame(E,columns='u v t j tt fast ville peri'.split());print('aretes ville',E.ville.sum(),'rapides',E.fast.sum())
def mat(f,ville=True):
    w=np.where(E.fast,E.t*f,E.tt.fillna(0));m=E if ville else E[~E.ville];ww=w if ville else w[~E.ville.values]
    g=m.assign(w=ww).groupby(['u','v'],as_index=False).w.min();return csr_matrix((g.w.astype(float).values,(g.u,g.v)),shape=(len(nl),)*2)
R=pickle.load(open('../src/reg.pkl','rb'));C=R['C'];xy=np.array([(M.nodes[n]['x']*73200,M.nodes[n]['y']*111300) for n in nl]);
notv=np.array([not contains_xy(poly,M.nodes[n]['x'],M.nodes[n]['y']) for n in nl]);cand=np.where(notv)[0]
H=pd.read_pickle('../src/ligne_communes.pkl');od=R['od'];P=[k for k in R['codes'] if k!='93001']
near={}
for k in P:
    lo,la=min(2.64,max(2.11,C[k][1])),min(49.07,max(48.73,C[k][2]));near[k]=cand[np.argmin(np.hypot(*(xy[cand]-(lo*73200,la*111300)).T))]
src=sorted(set(near.values()));si={n:i for i,n in enumerate(src)}
W=pd.read_pickle('../src/win.pkl');W=W[(W.O!='93001')&(W.D!='93001')&(W.w>0)];W=W[W.O.isin(near)&W.D.isin(near)];W=W.groupby(['O','D','src'],as_index=False).w.sum()
a=np.array([si[near[k]] for k in W.O]);b=np.array([near[k] for k in W.D])
out={}
for nm,f in (('fluide',1.0),('pointe habituelle 53 km/h pour 90',1.7),('charge x2.25',2.25),('bouche x3',3.0),('tres bouche x4.5',4.5),('quasi arret x7',7.)):
    I=dijkstra(mat(f),indices=src)[a,b]/60;O=dijkstra(mat(f,False),indices=src)[a,b]/60
    g=O-I;out[f]=(I,O);w=W.w.values;s=g>.05;q=lambda p:np.interp(p,np.cumsum(np.sort(g[s])*0+w[s][np.argsort(g[s])])/w[s].sum(),np.sort(g[s])) if s.any() else 0
    fam=W[s].assign(p=W.O[s].str.startswith('751')|W.D[s].str.startswith('751')).groupby('p').w.sum().to_dict()
    print(f'{nm:36s} veh/j ville plus rapide {w[s].sum():8.0f} ({100*w[s].sum()/w.sum():.1f}%) gain median {q(.5):.1f} q25 {q(.25):.1f} q75 {q(.75):.1f} ; restants si +1 {w[g>1].sum():.0f} +2 {w[g>2].sum():.0f} +3 {w[g>3].sum():.0f} +5 {w[g>5].sum():.0f} +10 {w[g>10].sum():.0f}',{k:round(v) for k,v in fam.items()})
pickle.dump((W,out),open('seuil.pkl','wb'))
