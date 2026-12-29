import io,contextlib,sys,gzip
s=open('prune.py').read();exec(s[:s.index("nm=lambda k")].replace("D=D[(D.O!='93001')&(D.D!='93001')]",""))
import contr
raw=pickle.load(open('v58/cache_reseau_aubervilliers_v5.pkl','rb'));G=raw['G']
H=contr.build(1000,(48.845,49.03,2.27,2.58),100)
G6=G.copy();nr=0
for u,v,k,d in H.edges(keys=True,data=True):
    if d.get('region'):
        for n in(u,v):
            if n not in G6:G6.add_node(n,x=H.nodes[n]['x'],y=H.nodes[n]['y'],street_count=3)
        e={a:b for a,b in d.items() if b not in(None,'')};e['reversed']=False;e['regionale']=True;G6.add_edge(u,v,**e);nr+=1
bord=sorted({nl[i] for i in np.where(vn&~inn)[0] if nl[i] in G})
G6.graph['limite62']=bord;print('G6',len(G6),G6.number_of_edges(),'region',nr,'limite',len(bord),'region dans la commune',sum(1 for u,v,d in G6.edges(data=True) if d.get('regionale') and (contains_xy(poly,G6.nodes[u]['x'],G6.nodes[u]['y']) or contains_xy(poly,G6.nodes[v]['x'],G6.nodes[v]['y']))))
raw['G']=G6;pickle.dump(raw,open('w/cache_reseau_aubervilliers_v6.pkl','wb'))
ys=[G.nodes[n]['y'] for n in G];xs=[G.nodes[n]['x'] for n in G];det=np.array([(G.nodes[n]['x']*73.2,G.nodes[n]['y']*111.3) for n in G if n not in ins])
ctr={k:C[k][1:3] for k in near if k!='93001' and min(xs)<=C[k][1]<=max(xs) and min(ys)<=C[k][2]<=max(ys)}
kk=list(ctr);cc=np.array([(ctr[k][0]*73.2,ctr[k][1]*111.3) for k in kk]);dd=np.hypot(det[:,None,0]-cc[None,:,0],det[:,None,1]-cc[None,:,1]);j=dd.argmin(1)
cnt={k:int(((j==i)&(dd.min(1)<=1.8)).sum()) for i,k in enumerate(kk)};dif={k for k,v in cnt.items() if v>=8};print('diffuses',{C[k][0]:v for k,v in cnt.items()})
loc=(D.O=='93001')|(D.D=='93001');vd=D.O.isin(dif)|D.D.isin(dif)
# deux bouts diffus : tout garder ; sinon detour raisonnable
q=D[(~loc)&((D.r17<=np.where(vd,1.35,1.2))|(D.r30<=1.05))].copy();L=D[loc].copy();L.loc[:,'a']=np.where(L.O=='93001',-1,L.a);print('transit candidats',len(q),round(q.w.sum()),'local',round(L.w.sum()))
rng=np.random.default_rng(62)
def red(x,w0):
    p=np.minimum(1,x.w/w0);z=x[rng.random(len(x))<p].copy();z['w']=np.maximum(z.w,w0);return z
q=red(q,8);L=red(L,2);print(len(q),round(q.w.sum()),len(L),round(L.w.sum()))
H_=np.zeros(len(nl),bool)
for n in H:H_[ix[n]]=1
from numba import njit
@njit
def tr(p,dst,ok):
    f=np.full(len(dst),-1);l=np.full(len(dst),-1)
    for k in range(len(dst)):
        x=dst[k]
        while x>=0:
            if ok[x]:
                if l[k]<0:l[k]=x
                f[k]=x
            x=p[x]
    return f,l
m=mat(1.7);c0=int(np.where(inn)[0][len(np.where(inn)[0])//2]);out=[]
A=pd.concat([q.assign(cat='transit'),L.assign(cat=np.where(L.O=='93001','sortant','entrant'))]);A.loc[A.cat=='sortant','a']=c0;A.loc[A.cat=='entrant','b']=c0
for a,g in A.groupby('a'):
    _,p=dijkstra(m,indices=int(a),return_predecessors=True);f,l=tr(p.astype(np.int64),g.b.values.astype(np.int64),H_);out.append(g.assign(e=f,s=l)[f>=0])
A=pd.concat(out);A['node_e']=[nl[i] for i in A.e];A['node_s']=[nl[i] for i in A.s];A['dif_e']=A.O.isin(dif).astype(int);A['dif_s']=A.D.isin(dif).astype(int)
A=A[(A.node_e!=A.node_s)|(A.dif_e+A.dif_s>0)];A['w']=A.w.round(1)
A[['cat','O','D','node_e','dif_e','node_s','dif_s','w']].rename(columns={'cat':'categorie','O':'commune_o','D':'commune_d','w':'veh_jour'}).to_csv('w/demande_communes_62.csv.gz',sep=';',index=False)
co=sorted(set(A.O)|set(A.D));pd.DataFrame([(k,C[k][0],round(C[k][1],5),round(C[k][2],5),int(k in dif)) for k in co],columns=['code','nom','lon','lat','diffus']).to_csv('w/communes_62.csv',sep=';',index=False);print('communes',len(co),A.groupby('cat').w.sum())
