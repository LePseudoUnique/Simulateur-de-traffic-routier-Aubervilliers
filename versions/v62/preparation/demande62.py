# demande voiture (conducteurs/jour, deux sens) commune a commune, tous motifs
import pickle,numpy as np,pandas as pd,json
R=pickle.load(open('../src/reg.pkl','rb'));C=R['C']
od=pd.read_parquet('../src/od.parquet').rename(columns={'o':'O','DCLT':'D','IPONDI':'w'})
IDF=('75','77','78','91','92','93','94','95');Z=[k for k in C if k[:2] in IDF];ix={k:i for i,k in enumerate(Z)};n=len(Z)
act=od.groupby('O').w.sum();car=od[od.TRANS=='5'].groupby('O').w.sum();emp=od.groupby('D').w.sum()
pop=np.array([C[k][3] for k in Z],float);tx=np.array([car.get(k,0)/max(1,act.get(k,1)) for k in Z]);E=np.array([emp.get(k,0) for k in Z],float)
tx=np.clip(tx,.02,.9);print('pop',pop.sum(),'emplois',E.sum(),{C[k][0]:round(tx[ix[k]],2) for k in('93001','93027','93072','95277','75118','77288') if k in ix})
xy=np.array([(C[k][1]*73.2,C[k][2]*111.3) for k in Z]);d=np.hypot(xy[:,None,0]-xy[None,:,0],xy[:,None,1]-xy[None,:,1])*1.3
near=np.sort(np.where(d>0,d,99),1)[:,:3].mean(1);np.fill_diagonal(d,np.clip(near*.45,.6,3))
H=pop*tx;A=E+.5*pop
cr=np.array([0 if k[:2]=='75' else 1 if k[:2] in('92','93','94') else 2 for k in Z])
nav=np.zeros((n,n));o=od[(od.TRANS=='5')&od.O.isin(ix)&od.D.isin(ix)]
np.add.at(nav,(o.O.map(ix).values,o.D.map(ix).values),o.w.values*.85/1.05);nav=nav+nav.T
OCC=1.28;tgt={(0,0):310,(0,1):590,(0,2):240,(1,1):3070,(1,2):1350,(2,2):8090}   # EGT H2020 p.17, milliers de personnes/jour, deux sens
m=lambda a,b:((cr[:,None]==a)&(cr[None]==b))|((cr[:,None]==b)&(cr[None]==a))
for k,v in tgt.items():print(k,'EGT conducteurs',round(v/OCC),'navettes INSEE',round(nav[m(*k)].sum()/1e3))
def cal(b,al):
    g=(H[:,None]*A[None]+A[:,None]*H[None])*np.exp(-d/b)/(1+d)**al;T=np.zeros((n,n));L={}
    for k,v in tgt.items():
        q=m(*k);N=nav[q].sum();tot=v*1e3/OCC;s=min(1,.55*tot/N);T[q]=nav[q]*s+g[q]*(tot-N*s)/g[q].sum();L[k]=(round(s,2))
    return T,L
best=None
for b in(3,4,5,6,8,10):
    for al in(0,.5,1,1.5):
        T,L=cal(b,al);dv=d/1.3;a3=T[dv<3].sum()/T.sum();a10=T[dv>10].sum()/T.sum();e=abs(a3-.5)+abs(a10-.19)
        if best is None or e<best[0]:best=(e,b,al,a3,a10)
print('cale',best);T,L=cal(*best[1:3]);print('part navettes gardee',L,'total',round(T.sum()))
np.savez('dem.npz',T=T,nav=nav,Z=np.array(Z))
i=ix['93001'];print('Aubervilliers: sortant+entrant hors interne',round(T[i].sum()+T[:,i].sum()-2*T[i,i]),'navettes',round(nav[i].sum()+nav[:,i].sum()-2*nav[i,i]),'interne',round(T[i,i]))
s=T[i]+T[:,i];s[i]=0;print([(C[Z[j]][0],round(100*s[j]/s.sum(),1)) for j in np.argsort(-s)[:16]],'Paris',round(100*s[cr==0].sum()/s.sum(),1))
