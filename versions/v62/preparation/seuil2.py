import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open('seuil_base.py').read())
F={(a,b):f for a,b,f in zip(E.u,E.v,E.fast)};T0={}
C2=pickle.load(open('pt_codes.pkl','rb'));PT=np.load('pt_tout.npy')/60;PB=np.load('pt_sans_b.npy')/60;ci={k:i for i,k in enumerate(C2)}
pt=np.array([PT[ci[o],ci[d]] if o in ci and d in ci else np.nan for o,d in zip(W.O,W.D)]);pb=np.array([PB[ci[o],ci[d]] if o in ci and d in ci else np.nan for o,d in zip(W.O,W.D)])
w=W.w.values;res={}
for f in (1.7,2.25,3.):
    I,O=out[f];g=O-I;s=np.where(g>.05)[0];_,p=dijkstra(mat(f,False),indices=src,return_predecessors=True);fs=np.zeros(len(s))
    for z,i in enumerate(s):
        x=b[i];t=0
        while p[a[i],x]>=0:
            y=p[a[i],x];t+=F.get((y,x),False)*np.hypot(*(xy[y]-xy[x]));x=y
        fs[z]=t
    v=fs>1000;print('etat',f,'veh ville',round(w[s].sum()),'alternative par voie rapide (>1 km) %',round(100*w[s][v].sum()/w[s].sum()))
    for nm,k in (('toutes',s),('alt rapide',s[v])):
        print('  ',nm,round(w[k].sum()),{m:round(100*w[k][g[k]<=m].sum()/w[k].sum()) for m in(.5,1,1.5,2,3,4,5,8)})
    if f!=2.25:
        k=s;car=I[k]+5;q=~np.isnan(pt[k]);print('   RER/TC : couverts',round(100*w[k][q].sum()/w[k].sum()),'ecart median TC-voiture',round(np.median(np.repeat((pt[k]-car)[q],np.maximum(1,w[k][q].astype(int)))),1))
        for m in(0,10,20,30):print('    TC <= voiture+',m,':',round(100*w[k][q&(pt[k]<=car+m)].sum()/w[k].sum()),'% ; dont ou le RER B fait gagner >3 min',round(100*w[k][q&(pt[k]<=car+m)&(pb[k]-pt[k]>3)].sum()/w[k].sum()),'%')
        cdg=(W.O.values[k]=='CDG')|(W.D.values[k]=='CDG');print('   CDG',round(w[k][cdg].sum()),'voiture',round(np.average((I[k])[cdg],weights=w[k][cdg])),'TC',round(np.average(pt[k][cdg&q],weights=w[k][cdg&q])))
i2=lambda n:'CDG' if n=='CDG' else [k for k in near if C[k][0]==n][0]
from itertools import product
for o,d in(('CDG','Paris 10e Arrondissement'),('Gonesse','Paris 10e Arrondissement'),('Stains','Paris 10e Arrondissement'),('La Courneuve','Paris 10e Arrondissement'),('Drancy','Paris 10e Arrondissement'),('Aulnay-sous-Bois','Paris 10e Arrondissement'),('Le Blanc-Mesnil','Paris 10e Arrondissement'),('Sarcelles','Paris 10e Arrondissement')):
    r=[]
    for f in(1.,1.7,3.):r.append(round(dijkstra(mat(f),indices=near[i2(o)])[near[i2(d)]]/60))
    print(o,'-> Paris 10e voiture fluide/habituel/bouche',r,'TC',round(PT[ci[i2(o)],ci[i2(d)]]),'sans B',round(PB[ci[i2(o)],ci[i2(d)]]))
