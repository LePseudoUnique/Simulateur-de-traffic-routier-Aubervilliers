import csv,json,math,statistics as st
d=json.load(open('v75/sources/donnees_v75.json'));E=d['sim']['edges'];N=d['sim']['nodes'];cat=d['cat']
X=lambda la,lo:((lo-2.385)*73100,(la-48.91)*111200)
def brin(la,lo,az,nom):
    p=X(la,lo);best=None
    for i,e in enumerate(E):
        if e[13]<0 or e[11]&2: continue
        a,b=N[e[0]],N[e[1]];pa,pb=X(a[0],a[1]),X(b[0],b[1]);dx,dy=pb[0]-pa[0],pb[1]-pa[1];l=dx*dx+dy*dy or 1;t=max(0,min(1,((p[0]-pa[0])*dx+(p[1]-pa[1])*dy)/l));D=math.hypot(pa[0]+t*dx-p[0],pa[1]+t*dy-p[1])
        c=math.degrees(math.atan2(dx,dy))%360;da=abs((c-az+180)%360-180)
        if D<40 and da<40 and (best is None or D+da/4<best[0]): best=(D+da/4,i)
    return best and best[1]
R=[]
for r in csv.DictReader(open('v75/calcul/trafics_systra_57.csv'),delimiter=';'):
    i=brin(float(r['lat']),float(r['lon']),float(r['az']),r['rue'])
    if i is not None: R.append((r['rue'],i,float(r['hpm']),float(r['hps']),float(r['vpj']),r['cible']))
M={(t,m):json.load(open(f'ch/r_{t}_{m}.json'))['q'] for t in(0,1) for m in('hpm','hps')}
q=lambda i,m:(M[0,m][i]+M[1,m][i])/2
def cor(a,b):
    ma,mb=st.mean(a),st.mean(b);return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))
P=[(math.log(h/s),math.log(max(1,q(i,'hpm'))/max(1,q(i,'hps')))) for _,i,h,s,_,_ in R if q(i,'hpm')>20]
print(len(R),'points ;',len(P),'utiles ; matin/soir, lien Systra-modèle',round(cor(*zip(*P)),2),'même sens',round(sum(a*b>0 for a,b in P)/len(P),2),'écart-type log Systra',round(st.pstdev([a for a,_ in P]),2),'modèle',round(st.pstdev([b for _,b in P]),2))
h=sum(r[2] for r in R);s=sum(r[3] for r in R);v=sum(r[4] for r in R);print('somme hpm',h,'hps',s,'vpj',v,'hpm/vpj',round(h/v,4),'hps/vpj',round(s/v,4),'hps/hpm',round(s/h,3),'modèle hps/hpm',round(sum(q(r[1],'hps') for r in R)/sum(q(r[1],'hpm') for r in R),3))
