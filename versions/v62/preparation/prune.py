import io,contextlib,time
with contextlib.redirect_stdout(io.StringIO()):
    s=open('seuil_base.py').read();exec(s[:s.index('W=pd.read_pickle')])
t0=time.time();z=np.load('dem.npz');T,Z=z['T'],list(z['Z'])
W=pd.read_pickle('../src/win.pkl');idf=set(Z)
D=pd.DataFrame(T,Z,Z).stack().rename('w').reset_index();D.columns=['O','D','w'];D=D[(D.O!=D.D)&(D.w>0)]
x=W[~(W.O.isin(idf)&W.D.isin(idf))&((W.O.isin(idf)|(W.O=='CDG')|~W.O.isin(idf)))].groupby(['O','D'],as_index=False).w.sum()
D['w']*=1.18;x['w']*=np.where((x.O=='CDG')|(x.D=='CDG'),1,1.18);D=pd.concat([D,x]);D=D[(D.O!='93001')&(D.D!='93001')]
near={}
for k in set(D.O)|set(D.D):
    lo,la=min(2.64,max(2.11,C[k][1])),min(49.07,max(48.73,C[k][2]));near[k]=cand[np.argmin(np.hypot(*(xy[cand]-(lo*73200,la*111300)).T))]
D['a']=D.O.map(near);D['b']=D.D.map(near);D=D[D.a!=D.b];print('couples',len(D),'veh/j',round(D.w.sum()))
# coeur de la commune
inn=np.array([n in ins for n in nl]);vn=np.zeros(len(nl),bool);vn[E.u[E.ville]]=1;vn[E.v[E.ville]]=1;core=np.where(inn|vn)[0]
src=np.array(sorted(set(D.a)|set(D.b)));si=np.full(len(nl),-1);si[src]=np.arange(len(src))
keep=np.zeros(len(D),bool);st={}
for f in(1.7,3.):
    m=mat(f);F=dijkstra(m,indices=src);B=dijkstra(m.T.tocsr(),indices=src)
    ka=si[D.a.values];kb=si[D.b.values];t=F[ka,D.b.values];via=np.empty(len(D))
    U=ka.astype(np.int64)*len(src)+kb;u,inv=np.unique(U,return_inverse=True);v=np.empty(len(u))
    Fc,Bc=F[:,core].astype(np.float32),B[:,core].astype(np.float32)
    for i in range(0,len(u),4000):v[i:i+4000]=(Fc[u[i:i+4000]//len(src)]+Bc[u[i:i+4000]%len(src)]).min(1)
    via=v[inv];r=via/t;st[f]=(t,via)
    print(f,'plus court par la ville',round(D.w[r<=1.0001].sum()),'<=1.05',round(D.w[r<1.05].sum()),'<=1.10',round(D.w[r<1.1].sum()),'<=1.15',round(D.w[r<1.15].sum()),'<=1.3',round(D.w[r<1.3].sum()),round(time.time()-t0))
    keep|=r<=(1.15 if f<2 else 1.05)
D['r17']=st[1.7][1]/st[1.7][0];D['r30']=st[3.][1]/st[3.][0];K=D[keep].copy();print('retenus',len(K),round(K.w.sum()))
nm=lambda k:'Paris' if k[:3]=='751' else C[k][0]
Q=K[K.r17<1.05];s=pd.concat([Q.groupby(Q.O.map(nm)).w.sum(),Q.groupby(Q.D.map(nm)).w.sum()]).groupby(level=0).sum();print((100*s/Q.w.sum()).sort_values(ascending=False).round(1).head(30).to_dict())

from collections import Counter
reg={(ix[u],ix[v]) for u,v,d in M.edges(data=True) if d.get('region')};det={ix[n] for n in nl if n in pos or not M.nodes[n].get('reg')}
KP=K.groupby(['a','b'],as_index=False).w.sum();fl=Counter();PR={}
from numba import njit
@njit
def acc(p,b,w,N):
    F=np.zeros(N);o=0
    for i in range(len(b)):
        x=b[i]
        while p[x]>=0:F[x]+=w[i];x=p[x]
    return F
for f in(1.,1.7,3.):
    for vil in(True,False):
        ua=np.unique(KP.a);_,p=dijkstra(mat(f,vil),indices=ua,return_predecessors=True);PR[f,vil]=(dict(zip(ua,range(len(ua)))),p)
        c=Counter()
        for i,a in enumerate(ua):
            g=KP[KP.a==a];F=acc(p[i].astype(np.int64),g.b.values.astype(np.int64),g.w.values,len(nl))
            for x in np.where(F>0)[0]:c[p[i][x],x]+=F[x]
        for e_,v in c.items():
            if fl[e_]<v:fl[e_]=v
import networkx as nx
for th in(300,1000,2000,4000):
    ke=[e_ for e_ in reg if fl.get(e_,0)>=th or (M.edges[nl[e_[0]],nl[e_[1]],0]['highway'][:5] in('motor','trunk') and fl.get(e_,0)>100)]
    H=nx.DiGraph(ke);H.add_edges_from((ix[u],ix[v]) for u,v,d in M.edges(data=True) if not d.get('region'))
    big=max(nx.strongly_connected_components(H),key=len);print(th,'aretes reg',len(ke),'SCC',len(big),'detail',len(big&det),'/',len(det))
pickle.dump((K,KP,dict(fl),nl,{k:int(v) for k,v in near.items()},PR,reg,det),open('prune.pkl','wb'))
