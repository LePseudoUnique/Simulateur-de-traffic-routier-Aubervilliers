"""
Prépare l'estimation des accidents : accidents attendus par tronçon (méthode bayésienne empirique) pour trois exposants trafic / accidents.
usage : risque.py donnees_page.json quartiers_par_troncon.json accidents.csv trafic_reference.json parametres.json sortie.json
"""
import json,math,csv,sys
DON,QUA,ACC,TRA,PAR,OUT=sys.argv[1:]
J=lambda f:json.load(open(f,encoding='utf-8'));d=J(DON);T=J(QUA)['troncons'];B=J(TRA);P=J(PAR)['accidents'];E=d['sim']['edges'];K=d['cat']
L={};mot=set()
for e in E:
    if e[13]>=0 and e[11]&8:
        L[e[13]]=e[4]/1000
        if e[11]&2:mot.add(e[13])
V=[i for i in L if i not in mot]
def typ(i):
    a,b=sorted(map(int,K[i]['id'].split('_')));t=T.get(f'{a}_{b}');return 0 if K[i]['struct'] else 1 if t and t['axe'] else 2
cl=[typ(i) for i in V];l=[L[i] for i in V];f=[sum(b[i] for b in B)/len(B) for i in V]
X=lambda a:a*111195;Y=lambda a:a*73100
S=[(j,X(p[0]),Y(p[1]),X(q[0]),Y(q[1])) for j,i in enumerate(V) for p,q in zip(K[i]['coords'],K[i]['coords'][1:])]
def near(la,lo):
    a,b=X(la),Y(lo);best=(1e9,-1)
    for j,x,y,u,v in S:
        dx,dy=u-x,v-y;t=max(0,min(1,-((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy or 1)));h=math.hypot(x-a+t*dx,y-b+t*dy)
        if h<best[0]:best=(h,j)
    return best
ids={};
for r in csv.DictReader(open(ACC,encoding='utf-8-sig'),delimiter=';'):
    if P['annee_debut']<=int(r['an'])<=P['annee_fin']:ids[r['num_acc']]=(float(r['lat']),float(r['lon']))
y=[0]*len(V);loin=0
for p in ids.values():
    h,j=near(*p)
    if h<=P['distance_m']:y[j]+=1
    else:loin+=1
an=P['annee_fin']-P['annee_debut']+1;q=[max(v,P['trafic_mini']) for v in f];res={}
for nom,b in P['exposants'].items():
    # taux par type de rue, dispersion k par maximum de vraisemblance (loi binomiale négative)
    base=[a*v**b for a,v in zip(l,q)];best=None
    for g in range(80):
        k=.1*(500**(g/79));c=[]
        for t in range(3):
            I=[i for i in range(len(V)) if cl[i]==t];x=sum(y[i] for i in I)/sum(base[i] for i in I)
            for _ in range(60):   # score nul : somme (y-m)/(1+m/k) = 0
                x*=sum(y[i]/(1+x*base[i]/k) for i in I)/sum(x*base[i]/(1+x*base[i]/k) for i in I)
            c.append(x)
        m=[c[cl[i]]*base[i] for i in range(len(V))];ll=sum(math.lgamma(a+k)-math.lgamma(k)-math.lgamma(a+1)+k*math.log(k/(k+z))+(a*math.log(z/(k+z)) if a else 0) for a,z in zip(y,m))
        if best is None or ll>best[0]:best=(ll,k,c,m)
    ll,k,c,m=best
    # poids w : accidents attendus par an = w * trafic^b ; e : écart type relatif après observation
    res[nom]={'b':b,'k':round(k,3),'ll':round(ll,1),'w':[round((k+y[i])/(k+m[i])*c[cl[i]]*l[i]/an,8) for i in range(len(V))],'e':[round(1/math.sqrt(k+y[i]),4) for i in range(len(V))]}
json.dump({'mini':P['trafic_mini'],'troncons':V,'accidents':sum(y),'loin':loin,'annees':[P['annee_debut'],P['annee_fin']],'obs':y,"niv":res},open(OUT,'w'),separators=(',',':'))
for n,r in res.items():print(n,r['b'],'k',r['k'],'ll',r['ll'],'accidents/an attendus %.1f'%sum(w*v**r['b'] for w,v in zip(r['w'],q)),'observés/an %.1f'%(sum(y)/an))
