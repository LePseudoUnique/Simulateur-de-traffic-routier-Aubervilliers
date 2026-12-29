# v67 : voitures (INSEE RP2023, IRIS) et emplois (Sirene déc. 2026) par IRIS d'Aubervilliers -> quartiers_67.json
import csv,json,math,pickle,numpy as np
f=float;rd=lambda p:{r['Code géographique']:r for r in csv.DictReader(open('insee/'+p+'_93001.csv'))}
L,P,A=rd('log'),rd('pop'),rd('act');VOIT2=(17253-12603)/2163   # total communal inchangé
geo={x['properties']['code_iris']:x for x in json.load(open('insee/iris.json'))['features']}
cel=[c for c in json.load(open('insee/emplois_cellules.json')) if c[0] is not None]
pop={c:f(P[c]['Population (princ)']) for c in L};tp=sum(pop.values())
E={c:0. for c in L};pts=[]
for la,lo,ir,e in cel:
    c='93001'+str(ir)
    if e>=2999: # mairie : agents rattachés à l'hôtel de ville mais répartis dans la ville (écoles, crèches) ; 25 % sur place
        for k in L:E[k]+=.75*e*pop[k]/tp
        e*=.25
    if c in E:E[c]+=e;pts.append([round(la,3),round(lo,3),c,e])
s=36861/sum(E.values())
def cv(v,b=((50,.16),(75,.13),(100,.13),(150,.11),(200,.09),(300,.08),(500,.07),(1500,.05))):
    return next((c for m,c in b if v<m),.02)
out=[]
for c in sorted(L):
    r=L[c];v1,v2=f(r['Ménages une voiture (princ)']),f(r['Ménages deux voitures ou plus (princ)']);m=f(r['Ménages (princ)']);p=f(r['Ménages au moins une voiture (princ)'])
    g=geo[c]['geometry'];poly=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    out.append(dict(iris=c,nom=r['Libellé géographique'],type=r["Type d'Iris"],label=str(r["Label de l'Iris"]),pop=round(pop[c]),menages=round(m),motorises=round(p),voitures=round(v1+VOIT2*v2,1),
      cv_pct=round(100*cv(p),0) if p else None,emplois=round(E[c]*s,1),auto_travail=round(f(A[c]['Actifs occ 15 ans ou plus voiture (princ)'])),
      contour=[[[round(x,6),round(y,6)] for x,y in part[0]] for part in poly]))
# part des échanges dont le bout aubervillois est le domicile (conducteur résident) : même demande que la v62
import pandas as pd
D=np.load('<dossier de travail v62>/dem.npz',allow_pickle=True);T,nav,Z=D['T'],D['nav'],list(D['Z']);R=pickle.load(open('../src/reg.pkl','rb'));C=R['C']
od=pd.read_parquet('../src/od.parquet').rename(columns={'o':'O','DCLT':'D','IPONDI':'w'})
act=od.groupby('O').w.sum();car=od[od.TRANS=='5'].groupby('O').w.sum();emp=od.groupby('D').w.sum();i=Z.index('93001')
H=np.array([C[k][3]*min(.9,max(.02,car.get(k,0)/max(1,act.get(k,1)))) for k in Z]);AA=np.array([emp.get(k,0)+.5*C[k][3] for k in Z],float)
o=od[od.TRANS=='5'];so=o[o.O=='93001'].groupby('D').w.sum();en=o[o.D=='93001'].groupby('O').w.sum()
n_res=np.array([so.get(k,0) for k in Z]);n_vis=np.array([en.get(k,0) for k in Z]);hg=H[i]*AA;vg=AA[i]*H
cr=np.array([0 if k[:2]=='75' else 1 if k[:2] in('92','93','94') else 2 for k in Z]);cale={0:.0,1:.0,2:.0}
tot=res=nr=nv=0
Nav2=nav[i];Ti=T[i]
for j in range(len(Z)):
    if j==i:continue
    t=Ti[j];nn=min(t,Nav2[j]);w=n_res[j]/max(1e-9,n_res[j]+n_vis[j]) if n_res[j]+n_vis[j]>0 else .5
    # part navettes conservée selon la couronne : approchée par le calage de la demande
    res+=nn*w+(t-nn)*hg[j]/(hg[j]+vg[j]);tot+=t
phi=res/tot
print('phi',round(phi,3),'navettes voiture sort/entr',round(n_res.sum()-n_res[i]),round(n_vis.sum()-n_vis[i]))
json.dump(dict(iris=out,emplois_cellules=[[a,b,c,round(e*s,1)] for a,b,c,e in pts],part_domicile=round(float(phi),3)),open('quartiers_67.json','w'),ensure_ascii=False)
print('voitures',sum(x['voitures'] for x in out),'emplois',sum(x['emplois'] for x in out))
