import json,collections,math
R='/home/user/w/v75/'
f=json.load(open(R+'calcul/feux_73.json'));d=json.load(open(R+'sources/donnees_v75.json'));E=d['sim']['edges'];N=d['sim']['nodes']
sig=[i for i,e in enumerate(E) if e[22]>0]
print('brins',len(E),'à feu',len(sig),'dont zone',sum(1 for i in sig if N[E[i][0]][2] or N[E[i][1]][2]), 'zone',sum(1 for e in E if (N[e[0]][2] or N[e[1]][2]) and not e[11]&2))
# regrouper noeuds à feu à moins de 35 m
S=sorted({E[i][1] for i in sig});par={s:s for s in S}
def rac(x):
    while par[x]!=x:x=par[x]
    return x
def dist(a,b): return math.hypot((N[a][0]-N[b][0])*111320,(N[a][1]-N[b][1])*111320*math.cos(math.radians(48.9)))
for i,a in enumerate(S):
    for b in S[i+1:]:
        if dist(a,b)<35: par[rac(a)]=rac(b)
G=collections.defaultdict(list)
for i in sig:G[rac(E[i][1])].append(i)
ok=0;tot=0;c=collections.Counter()
for g,l in G.items():
    v=sorted({round(E[i][23]*80,1) for i in l});s=sum(v);n=len(v)
    inz=any(N[E[i][1]][2] for i in l)
    r=round(80-5*n-s,1);c[(n,'bouclé' if abs(r)<1 else 'non')]+=1
    if inz and abs(r)>=1: print(g,[(d['sim']['names'][E[i][14]] if E[i][14]>=0 else '',E[i][0],E[i][1],round(E[i][23]*80,1)) for i in l],r)
print(c)
