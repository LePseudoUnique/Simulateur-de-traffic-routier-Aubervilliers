import csv,collections,json,math,statistics as st
R=collections.defaultdict(lambda:collections.defaultdict(list));G={};L={};K=collections.defaultdict(lambda:collections.defaultdict(list))
for r in csv.DictReader(open('data/paris.csv',encoding='utf-8-sig'),delimiter=';'):
    import datetime as dt
    t=dt.datetime.fromisoformat(r['t_1h'])
    if t.weekday() not in(1,2,3) or t.date()==dt.date(2026,11,11): continue
    a=r['iu_ac'];L[a]=r['libelle'];G[a]=tuple(map(float,r['geo_point_2d'].split(',')))
    if r['q']: R[a][t.hour].append(float(r['q']))
    if r['k']: K[a][t.hour].append(float(r['k']))
# contour : noeuds de la ville
d=json.load(open('v75/sources/donnees_v75.json'));N=[n for n in d['sim']['nodes'] if n[2]]
dist=lambda p:min(math.hypot((p[0]-n[0])*111320,(p[1]-n[1])*73100) for n in N)
P=[]
for a in R:
    if len(R[a])<24 or min(len(v) for v in R[a].values())<8: continue
    m=[st.mean(R[a][h]) for h in range(24)];P.append((dist(G[a]),a,L[a],m))
P.sort();print(len(P),'sites')
peri=lambda l:l.startswith(('PE_','PI_','A1','Bretelle','BP'))
def norm(m): s=sum(m);return [x/s for x in m]
for D in(300,600,1000,1500,3000):
    S=[p for p in P if p[0]<D and not peri(p[2])]
    if not S: continue
    q=[sum(p[3][h] for p in S) for h in range(24)];z=norm(q);print(D,len(S),' '.join(f'{100*x:.1f}' for x in z),'| max',z.index(max(z)))
for p in P:
    if p[0]<700: print(round(p[0]),p[1],p[2],round(sum(p[3])),' '.join(f'{x/max(p[3]):.2f}' for x in p[3][5:23]))
json.dump([dict(d=round(p[0]),id=p[1],nom=p[2],q=[round(x,1) for x in p[3]],k=[round(st.mean(K[p[1]][h]),2) if K[p[1]][h] else None for h in range(24)]) for p in P],open('out/paris_sites.json','w'))
