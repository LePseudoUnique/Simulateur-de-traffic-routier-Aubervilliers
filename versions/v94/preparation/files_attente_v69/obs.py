# Retard de congestion par ligne et sens : temps prévu aux heures chargées moins temps prévu la nuit, sur les mêmes tronçons
import json,collections
O=json.load(open('cal/bus.json'));DW=5.   # s de montée en plus par arrêt aux heures chargées (hypothèse)
G=collections.defaultdict(lambda:collections.defaultdict(lambda:dict(h=collections.defaultdict(lambda:[0,0]),b=None,n=0)))
for o in O:
    if o['couv']<=.8:continue
    m=G[o['ligne']+'/'+o['sens']][o['x'],o['y']];n=sum(v[1] for v in o['h'].values())
    if n>m['n']:m.update(b=o['brins'],n=n,m=o['m'])
    for h,(t,k) in o['h'].items():m['h'][int(h)][0]+=t*k;m['h'][int(h)][1]+=k
R=[];HOP=[]
for g,M in G.items():
    Gm=dict(M)
    mx=max(sum(v[1] for v in m['h'].values()) for m in M.values());M=[m for m in M.values() if sum(v[1] for v in m['h'].values())>.6*mx]
    Gg={k:m for k,m in Gm.items() if sum(v[1] for v in m['h'].values())>.6*mx}
    if sum(m['m'] for m in M)<1500 or g=='330/1':continue
    def moy(hs):
        r=[]
        for m in M:
            z=[m['h'][h] for h in hs if m['h'][h][1]]
            if not z:return None
            r.append(sum(a for a,_ in z)/sum(b for _,b in z))
        return sum(r)
    nuit=min(x for x in(moy([5]),moy([6]),moy([22]),moy([23]),moy([21])) if x)
    ma,mi,so=moy([8,9]),moy([11,12,13,14]),moy([17,18]);k=len(M)*DW
    b=collections.Counter()
    for m in M:
        for i,x in m['b'].items():b[i]+=x
    for (x,y),m in Gg.items():
        def t(hs):
            z=[m['h'][h] for h in hs if m['h'][h][1]];return sum(a for a,_ in z)/sum(b for _,b in z) if z else None
        n=[v for v in(t([5,6]),t([22,23]),t([21])) if v is not None]
        if not n:continue
        A,Mi,So=t([8,9]),t([11,12,13,14]),t([17,18])
        if None in(A,Mi,So):continue
        HOP.append(dict(g=g,x=x,y=y,m=m['m'],brins=m['b'],pointe=max(0,(A+So)/2-min(n)-DW),creuse=max(0,Mi-min(n)-DW),matin=max(0,A-min(n)-DW),soir=max(0,So-min(n)-DW)))
    R.append(dict(g=g,m=sum(m['m'] for m in M),nuit=nuit,pointe=max(0,(ma+so)/2-nuit-k),matin=ma-nuit-k,soir=so-nuit-k,creuse=max(0,mi-nuit-k),arrets=len(M),brins=b))
json.dump(R,open('cal/obs.json','w'));
for r in R:   # les trajets d'une ligne sont ramenés au total de la ligne : les horaires sont arrondis à la minute
    hs=[h for h in HOP if h['g']==r['g']]
    for c in('pointe','creuse','matin','soir'):
        s=sum(h[c] for h in hs)
        for h in hs:h[c]*=max(0,r[c])/s if s else 0
json.dump(HOP,open('cal/hop.json','w'));print(len(R),'lignes',len(HOP),'trajets')
