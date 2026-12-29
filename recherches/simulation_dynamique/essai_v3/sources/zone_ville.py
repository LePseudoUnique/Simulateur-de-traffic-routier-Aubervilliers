"""Zone « ville entière » pour le moteur minute par minute : zone_ville.py tirage prefixe(a|r) sortie"""
import json,sys,math,collections
t,pre,OUT=int(sys.argv[1]),sys.argv[2],sys.argv[3]
R='v75/';f=json.load(open(R+'calcul/feux_73.json'));d=json.load(open(R+'sources/donnees_v75.json'));S=d['sim'];E=S['edges'];N=S['nodes'];NM=S['names']
modes=[m for m in('peak','hpm','hps','offpeak')]
C={}
import os
for m in modes:
    p=f'ch/{pre}_{t}_{m}.json'
    if os.path.exists(p): C[m]=json.load(open(p))
base=next(iter(C.values()))
used=set();its=collections.defaultdict(dict)
for m,c in C.items():
    for ch,q in c['ch']:
        its[tuple(ch)][m]=its[tuple(ch)].get(m,0)+q;used|=set(ch)
P0=(48.9130,2.3850);xy={i:[round((n[1]-P0[1])*111320*math.cos(math.radians(48.913)),1),round((n[0]-P0[0])*111320,1)] for i,n in enumerate(N)}
# feux : regroupement à 35 m, phases = entrées de même vert ; à vert égal et cycle non bouclé, on sépare par axe
sig=[i for i,e in enumerate(E) if e[22]>0];SN=sorted({E[i][1] for i in sig});par={s:s for s in SN}
def rac(x):
    while par[x]!=x:x=par[x]
    return x
for i,a in enumerate(SN):
    for b in SN[i+1:]:
        if abs(xy[a][0]-xy[b][0])<35 and math.hypot(xy[a][0]-xy[b][0],xy[a][1]-xy[b][1])<35: par[rac(a)]=rac(b)
G=collections.defaultdict(list)
for i in sig:G[rac(E[i][1])].append(i)
for g in list(G):   # carrefours voisins regroupés à tort : si les verts dépassent le cycle, l'entrée à vert long est un feu à part
    l=G[g];v=sorted({round(E[i][23]*80,1) for i in l})
    if sum(v)+5*len(v)>90:
        a=[i for i in l if E[i][23]*80>60]
        if a and len(a)<len(l): G[g]=[i for i in l if i not in a];G[E[a[0]][1]*10+100000]=a
feux={};stat=collections.Counter()
for g,l in G.items():
    if not any(i in used for i in l): continue
    vals=collections.defaultdict(list)
    for i in l: vals[round(E[i][23]*80,1)].append(i)
    ph=[]
    for v,ii in sorted(vals.items(),reverse=True): ph.append([v,ii])
    reste=80-5*len(ph)-sum(p[0] for p in ph)
    if len(ph)==1 and ph[0][0]>60: stat['passage piéton ou phase unique']+=1
    elif abs(reste)<1.5: stat['cycle bouclé']+=1
    else:
        # verts égaux : séparer par direction (angle modulo 180°)
        for p in list(ph):
            if reste>=p[0]+3 and len(p[1])>1:
                an={i:math.degrees(math.atan2(xy[E[i][1]][1]-xy[E[i][0]][1],xy[E[i][1]][0]-xy[E[i][0]][0]))%180 for i in p[1]};a0=an[p[1][0]]
                x=[i for i in p[1] if min(abs(an[i]-a0),180-abs(an[i]-a0))<=45];y=[i for i in p[1] if i not in x]
                if y: p[1]=x;ph.append([p[0],y]);reste-=p[0]+5
        stat['séparé par axe, reste %d'%round(reste)]+=1
    tot=sum(p[0]+5 for p in ph)
    feux[str(g)]=dict(cycle=max(80,round(tot)),gene=5,phases=[dict(vert=round(p[0]),approches=p[1]) for p in ph])
aretes=[]
for i in sorted(used):
    e=E[i];s=e[22]>0;v=max(1,round(e[22]/e[23]/1600)) if s else max(1,round((e[9] or 1)/(1 if e[11]&1 else 2)))   # voies par sens : feu = débit de la v73 ; sinon OpenStreetMap, partagé en deux si la rue est à double sens
    typ=d['cat'][e[13]]['cat'] if e[13]>=0 else ''
    rg=3 if e[11]&4 else (2 if 'tertiary' in typ or 'Tertiaire' in typ else 1)
    aretes.append(dict(i=i,u=str(e[0]),v=str(e[1]),uo=e[0],vo=e[1],nom=NM[e[14]] if e[14]>=0 else '',long=e[4],kmh=e[5],voies=min(v,2),rang=rg,sat=round(e[22]/e[23]) if s else None,capf=e[22],dedans=int(N[e[0]][2] and N[e[1]][2]),q={m:c['q'][i] for m,c in C.items()},tt={m:c['tt'][i] for m,c in C.items()},tm=base['tm'][i],jd=base['jd'][i]))
json.dump(dict(aretes=aretes,xy=xy,itineraires=[dict(ch=list(k),q=v) for k,v in its.items()],feux=feux,sat=1600,perte=5,m_par_voiture=6.5),open(OUT,'w'))
A=aretes;print(len(A),'brins',len(its),'itin.',len(feux),'feux',dict(stat),'feux entrées',sum(a['sat'] is not None for a in A))
print(collections.Counter(a['rang'] for a in A),collections.Counter(a['voies'] for a in A),collections.Counter(a['sat'] for a in A if a['sat']).most_common(8))
for m in C:
    x=sorted(((a['q'][m]/a['capf'],a['nom'],a['i'],round(a['q'][m]),round(a['capf']),round(a['long'])) for a in A if a['sat']),reverse=True);print(m,'x>1 :',sum(z[0]>1 for z in x),'x>.9:',sum(z[0]>.9 for z in x),[(round(z[0],2),)+z[1:] for z in x[:9]])
