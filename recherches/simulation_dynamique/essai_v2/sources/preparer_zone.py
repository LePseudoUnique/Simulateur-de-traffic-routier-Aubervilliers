"""Prépare la zone d'essai commune aux deux simulateurs : réseau, itinéraires, débits, feux supposés. Écrit zone.json."""
import json,math,collections,csv,pickle
Z=[json.load(open(f'z{t}.json')) for t in range(5)]
A={a['i']:a for a in Z[0]['aretes']};P=Z[0]['noeuds']['394']
xy={int(k):[round((v[1]-P[1])*111320*math.cos(math.radians(48.908)),1),round((v[0]-P[0])*111320,1)] for z in Z for k,v in z['noeuds'].items()}
ET={393,394,655}; nd=lambda n:'E' if n in ET else str(n)
interne={i for i,a in A.items() if nd(a['u'])==nd(a['v'])}
# itinéraires : moyenne des 5 tirages ; les brins internes à l'étoile disparaissent
R=collections.defaultdict(float)
for z in Z:
    for ch,q in z['chemins']:
        c=tuple(i for i in ch if i not in interne)
        if not c: continue
        if any(A[a]['u']==A[b]['v'] and nd(A[a]['v'])!='E' for a,b in zip(c,c[1:])): continue   # demi-tour
        if any(A[a]['u']==A[b]['v'] for a,b in zip(c,c[1:])): continue
        R[c]+=q/5
tot=sum(R.values());R={c:q for c,q in R.items() if q>=.4}
print('itinéraires',len(R),'part gardée',round(sum(R.values())/tot,3))
def debit(R):
    d=collections.defaultdict(float)
    for c,q in R.items():
        for i in c: d[i]+=q
    return d
def caler(R,cib):
    R=dict(R)
    for _ in range(3000):
        for i,t in cib.items():
            s=sum(q for c,q in R.items() if i in c);f=t/s
            for c in R:
                if i in c: R[c]*=f
    return R
# étude Systra, débits horaires lus sur la carte (trafics_systra_57.csv) : matin, soir, jour
S=[r for r in csv.DictReader(open('../v71/calcul/trafics_systra_57.csv'),delimiter=';')]
def systra(lat,lon,az): r=next(r for r in S if abs(float(r['lat'])-lat)<1e-5 and abs(float(r['lon'])-lon)<1e-5 and float(r['az'])==az);return float(r['hpm']),float(r['hps']),float(r['vpj'])
PTS={944:(48.9074,2.37928,326),734:(48.9074,2.37928,146),733:(48.90782,2.37718,217),1903:(48.90782,2.37718,37),1263:(48.90979,2.37863,19),1704:(48.90979,2.37863,199),1904:(48.90942,2.37487,338)}
T={i:systra(*p) for i,p in PTS.items()}
SC=debit(R)[3084]   # rue Sadi Carnot : aucune mesure, on garde le débit de la v71
C={'v71':R,'soir':caler(R,{3084:SC,**{i:t[1] for i,t in T.items()}}),'matin':caler(R,{3084:SC,**{i:t[0] for i,t in T.items()}})}
D={k:debit(v) for k,v in C.items()}
print('brin rue | v71 soir matin | cible soir matin')
for i,a in sorted(A.items(),key=lambda x:-D['soir'][x[0]]):
    if i in interne or D['soir'][i]<15: continue
    print(i,nd(a['u']),'>',nd(a['v']),a['nom'][:32],round(a['long']),'|',*[round(D[k][i]) for k in D],'|',*(T[i][1::-1] if i in T else ''))
par=[]
for r in csv.DictReader(open('profil_horaire_paris.csv'),delimiter=';'): par.append(float(r['rapport_a_17h']))
eq=sum(par);cr=[(T[i][2]/eq)/max(T[i][0],T[i][1]) for i in T];print('creux/pointe par point Systra',[round(c,2) for c in cr],'moyenne',round(sum(cr)/len(cr),2),'heures équivalentes',round(eq,1))
CREUX=round(sum(cr)/len(cr),3)
# ---- feux : emplacements OpenStreetMap, durées SUPPOSÉES ----
SAT=1600;CYCLE=80;PERTE=5;VMIN=10   # véh/h/voie ; s ; jaune 3 s + rouge partout 2 s ; vert minimal
PH={'E':[('Victor Hugo',[1704,1903]),('Félix Faure',[944,1473]),('Sadi Carnot',[3084])],
    '970':[('Victor Hugo',[733,744]),('quai et Vionnet',[1745,3127])],
    '398':[('Victor Hugo',[1905,1715]),('rues latérales',[742,3572])]}
def verts(ph,cycle=CYCLE):
    """Webster : vert proportionnel au débit critique du soir (réglage supposé bien fait, donc plutôt optimiste)."""
    y=[max(D['soir'][i]/(2 if i==744 else 1)/SAT for i in l) for _,l in ph];U=cycle-PERTE*len(ph)
    g=[U*v/sum(y) for v in y]
    for _ in range(9):
        fx=[v<=VMIN for v in g];r=U-VMIN*sum(fx);sy=sum(v for v,f in zip(y,fx) if not f);g=[VMIN if f else r*v/sy for v,f in zip(y,fx)]
    g=[round(v) for v in g];g[g.index(max(g))]+=U-sum(g);return g
# Félix Faure démarre après Victor Hugo : la dernière voiture de Victor Hugo met environ 8 s à traverser (75 m), le feu n'en prévoit que 5
DEG={('E','Félix Faure'):3}
# tourne-à-gauche (réglé sur SUMO, cas soir, matin et v71) : durée de gêne par voiture d'en face, et places d'attente au milieu du carrefour
GENE={'E':7,'970':4,'398':4};PLACE={'E':{'1903':3}}
F={n:dict(cycle=CYCLE,gene=GENE[n],place=PLACE.get(n,{}),phases=[dict(nom=a,approches=[i for i in l if i in A],vert=v,degagement=DEG.get((n,a),0)) for (a,l),v in zip(ph,verts(ph))]) for n,ph in PH.items()}
for n,f in F.items(): print('feu',n,[(p['nom'],p['vert']) for p in f['phases']])
aretes=[]
for i,a in A.items():
    if i in interne or not any(i in c for c in R): continue
    aretes.append(dict(i=i,u=nd(a['u']),v=nd(a['v']),uo=a['u'],vo=a['v'],nom=a['nom'],long=a['long'],kmh=30 if 'Hugo' not in a['nom'] else a['vlibre'],voies=2 if i==744 else 1,rang={'':0}.get('',0)+(3 if 'Hugo' in a['nom'] else 2 if ('Faure' in a['nom'] or 'Lefranc' in a['nom']) else 1),t_v71=round(sum(next(x['t'] for x in z['aretes'] if x['i']==i) for z in Z)/5,1),q={k:round(D[k][i],1) for k in D}))
json.dump(dict(aretes=aretes,xy={str(k):v for k,v in xy.items()},itineraires=[dict(ch=list(c),q={k:round(C[k][c],3) for k in C}) for c in R],systra=T,creux=CREUX,feux=F,sat=SAT,perte=PERTE,m_par_voiture=6.5),open('zone.json','w'),ensure_ascii=False)
