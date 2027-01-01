"""La journée du modèle, heure par heure, contre les horaires des bus. Le réglage du modèle n'utilise que la moyenne matin-soir et la moyenne 11 h - 15 h : la forme heure par heure est un contrôle."""
import json,statistics as st,math,os
B=json.load(open('out/bus_lignes.json'));OBS={o['g']:o for o in json.load(open('v75/preparation/files_attente_v69/obs.json'))};E=json.load(open('v75/sources/donnees_v75.json'))['sim']['edges']
R=[json.load(open(f'he/n_{t}.json')) for t in range(4) if os.path.exists(f'he/n_{t}.json')];KS=sorted(map(float,R[0]))
TT={k:[st.mean(r[str(k) if str(k) in r else str(int(k))]['tt'][i] for r in R) for i in range(len(E))] for k in KS}
def t(g,k):
    b=OBS[g]['brins'];return sum(min(1,m/E[int(i)][4])*(TT[k][int(i)] if TT[k][int(i)]<9000 else E[int(i)][4]/8.3) for i,m in b.items())
def interp(g,k):
    k=max(KS[0],min(KS[-1],k));j=max(1,next(i for i,x in enumerate(KS) if x>=k));a,b=KS[j-1],KS[j];return t(g,a)+(t(g,b)-t(g,a))*(k-a)/(b-a)
S=json.load(open('out/paris_sites.json'));vu=set();U=[]
for s in S:
    if s['nom'].startswith(('PE_','PI_','A1')) or tuple(s['q']) in vu: continue
    vu.add(tuple(s['q']));U.append(s)
def prof(D):
    z=[0]*24
    for s in U:
        if s['d']<D:
            q=[s['q'][(h+1)%24] for h in range(24)];T=sum(q)
            for h in range(24): z[h]+=q[h]/T
    r=sum(z[h] for h in(7,8,17,18))/4;return [x/r for x in z]
H=list(range(6,22));G=[g for g in B if all(B[g]['t'][str(h)] for h in H)];m=sum(OBS[g]['m'] for g in G)/1000
def cor(a,b):
    ma,mb=st.mean(a),st.mean(b);return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))
bus=[sum(B[g]['t'][str(h)]-min(x for x in B[g]['t'].values() if x) for g in G)/m for h in H]
print(len(G),'sens de lignes,',round(m,1),'km ; retard en s/km');print('heure  ',' '.join(f'{h:4d}' for h in H));print('bus    ',' '.join(f'{x:4.0f}' for x in bus))
dc=[5*sum(OBS[g]['arrets'] for g in G)/m if 7<=h<20 else 0 for h in H];busn=[max(0,a-b) for a,b in zip(bus,dc)];print('bus -5s',' '.join(f'{x:4.0f}' for x in busn))
def systra(D):
    p=prof(D);a,b=1/p[8],1/p[18];return [p[h]*(a if h<=8 else b if h>=18 else a+(b-a)*(h-8)/10) for h in range(24)]
plat={h:(1 if h in(7,8,9,16,17,18) else .875) for h in H}
for nom,P in [('Paris 700 m',prof(700)),('Paris 1 km',prof(1000)),('Paris 3 km',prof(3000)),('700 m+Systra',systra(700)),('1 km+Systra',systra(1000)),('1,5 km+Sys',systra(1500)),('3 km+Systra',systra(3000)),('plat',[plat.get(h,.3) for h in range(24)])]:
    mod=[sum(interp(g,P[h])-t(g,KS[0]) for g in G)/m for h in H]
    print(f'{nom:12}',' '.join(f'{x:4.0f}' for x in mod),'| lien',round(cor(mod,busn),2),'écart moyen',round(st.mean(abs(a-b) for a,b in zip(mod,busn))),'s/km');print(' '*12,' '.join(f'{P[h]:4.2f}' for h in H))
# niveau de trafic qui redonnerait le retard des bus, heure par heure
def inv(x):
    f=lambda k:sum(interp(g,k)-t(g,KS[0]) for g in G)/m
    lo,hi=KS[0],KS[-1]
    for _ in range(30):
        c=(lo+hi)/2
        if f(c)<x:lo=c
        else:hi=c
    return lo
print('niveau équivalent',' '.join(f'{inv(x):4.2f}' for x in busn))
P=systra(3000);l=[cor([interp(g,P[h]) for h in H],[B[g]['t'][str(h)] for h in H]) for g in G];print('lien heure par heure, ligne par ligne :',' '.join(f'{g}:{x:.2f}' for g,x in zip(G,l)),'médian',round(st.median(l),2))

json.dump(dict(heures=H,niveau=[round(P[h],2) for h in H],bus=[round(x,1) for x in busn],modele=[round(sum(interp(g,round(P[h],2))-t(g,KS[0]) for g in G)/m,1) for h in H],lien=round(cor([sum(interp(g,round(P[h],2))-t(g,KS[0]) for g in G)/m for h in H],busn),2),sites=len([1 for s in U if s["d"]<3000])),open("out/journee.json","w"))
