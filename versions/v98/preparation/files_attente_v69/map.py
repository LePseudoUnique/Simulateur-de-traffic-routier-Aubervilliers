# Associe chaque trajet de bus entre deux arrêts aux tronçons du réseau, et mesure son temps prévu par heure (IDFM, GTFS)
import pickle,json,math,csv,io,zipfile,collections,sys
import numpy as np
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
GT,DON,OUT=sys.argv[1:4]
T,tr,P=pickle.load(open(GT+'/../g.pkl','rb'));d=json.load(open(DON));S=d['sim'];N=S['nodes'];E=S['edges']
z=zipfile.ZipFile(GT+'/i.zip')
sh={}
for r in csv.DictReader(io.TextIOWrapper(z.open('trips.txt'),'utf-8-sig')):
    if r['trip_id'] in T: sh[r['trip_id']]=r['shape_id']
need=set(sh.values());SP=collections.defaultdict(list)
f=io.TextIOWrapper(z.open('shapes.txt'),'utf-8-sig')
for r in csv.DictReader(f):
    if r['shape_id'] in need: SP[r['shape_id']].append((int(r['shape_pt_sequence']),float(r['shape_pt_lon']),float(r['shape_pt_lat'])))
X=lambda lo,la:((lo-2.385)*73100,(la-48.91)*111200)
SP={k:LineString([X(a,b) for _,a,b in sorted(v)]) for k,v in SP.items() if len(v)>1}
cat=d['cat'];ed=collections.defaultdict(list)
for i,e in enumerate(E):
    if e[13]>=0 and e[2]&1: ed[e[13]].append(i)
ci=[c for c in ed if len(cat[c]['coords'])>1];LG=[LineString([X(b,a) for a,b in cat[c]['coords']]) for c in ci];tree=STRtree(LG)
XY=[X(n[1],n[0]) for n in N];memo={}
def couvre(a,b,sid):
    k=(a,b,sid)
    if k in memo:return memo[k]
    L=SP[sid];pa,pb=[Point(X(P[s][2],P[s][1])) for s in(a,b)];s0=L.project(pa);s1=L.project(pb)
    if s1<=s0+20:memo[k]=None;return None
    D=collections.OrderedDict();n=0;ok=0;t=s0+5
    while t<s1:
        p=L.interpolate(t);q=L.interpolate(min(t+8,L.length));dx,dy=q.x-p.x,q.y-p.y;m=math.hypot(dx,dy) or 1;best=None
        for j in tree.query(p.buffer(25)):
            g=LG[j];dd=g.distance(p)
            if dd>25:continue
            u=g.project(p);u2=min(u+5,g.length);u1=max(0,u2-10);A,B=g.interpolate(u1),g.interpolate(u2);l=math.hypot(B.x-A.x,B.y-A.y) or 1;c=abs(((B.x-A.x)*dx+(B.y-A.y)*dy)/m/l)
            if c<.7:continue
            sc=dd+20*(1-c)
            if best is None or sc<best[0]:best=(sc,j,u,((B.x-A.x)*dx+(B.y-A.y)*dy)>0)
        n+=1
        if best:
            ok+=1;j=best[1];g=LG[j];deb=g.coords[0]
            for i in ed[ci[j]]:
                av=math.hypot(XY[E[i][0]][0]-deb[0],XY[E[i][0]][1]-deb[1])<math.hypot(XY[E[i][1]][0]-deb[0],XY[E[i][1]][1]-deb[1])
                if av==best[3]:D[i]=D.get(i,0)+1
        t+=10
    memo[k]=(dict((i,10*x) for i,x in D.items()),ok/n,s1-s0,sum(D.values())/n);return memo[k]
O=collections.defaultdict(lambda:collections.defaultdict(list))
for t,v in T.items():
    if sh[t] not in SP:continue
    for (q,a,da,x),(q2,a2,_,y) in zip(v,v[1:]):
        if q2!=q+1:continue
        O[(tr[t][0],tr[t][1],x,y,sh[t])][da//3600].append(a2-da)
out=[]
for (r,s,x,y,sid),h in O.items():
    c=couvre(x,y,sid)
    if c is None or sum(map(len,h.values()))<15:continue
    out.append(dict(ligne=r,sens=s,de=P[x][0],a=P[y][0],x=x,y=y,brins=c[0],couv=round(c[3],2),m=round(c[2]),h={k:[sum(w)/len(w),len(w)] for k,w in h.items()}))
json.dump(out,open(OUT,'w'),ensure_ascii=False);print(len(out),'trajets entre arrêts, bien couverts',sum(o['couv']>.85 for o in out),'brins',len({i for o in out for i in o['brins']}))
