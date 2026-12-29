import json,csv,sys,math,statistics as st
P=list(csv.DictReader(open('/root/w/v80/calcul/points_de_comptage.csv',encoding='utf-8-sig'),delimiter=';'))
KJ=0.07
def obs(p):
    if p['par_jour']: return float(p['par_jour'])
    return (float(p['matin'])+float(p['soir']))/2/KJ
O=[obs(p) for p in P]
CONN={'S41','S42','S43','S57','S58','S66','S67','S76','S78','S49'}   # lectures touchées par un raccordement de zone, sans comptage
geh=lambda a,b:math.sqrt(2*(a-b)**2/(a+b)) if a+b else 0
R={}
for n in sys.argv[1:]:
    try:o=json.load(open(f'res80/{n}.json'))
    except Exception: continue
    R[n]=[sum(q[i] for q in o['q'])/len(o['q']) for i in range(len(P))],len(o['q'])
print('%-32s %6s '%('point','obs')+' '.join('%8s'%n for n in R))
for i,p in enumerate(P):
    m={'compte':'R','etude':'c' if p['reglage']=='1' else ' '}[p['nature']]
    print('%-4s%s%s %-22s %-4s %6d '%(p['id'],m,'x' if p['id'] in CONN else ' ',p['rue'][:22],p['vers'][:2]+p['vers'][-3:-1],O[i])+' '.join('%8d'%R[n][0][i] for n in R))
G={'reels (6)':[i for i,p in enumerate(P) if p['nature']=='compte'],
 'Systra reglage hors racc.':[i for i,p in enumerate(P) if p['nature']=='etude' and p['reglage']=='1' and p['id'] not in CONN],
 'Systra NON utilises':[i for i,p in enumerate(P) if p['nature']=='etude' and p['reglage']!='1' and p['id'] not in CONN],
 'Systra raccordement':[i for i,p in enumerate(P) if p['id'] in CONN]}
for g,ix in G.items():
    print('%-26s n%2d'%(g,len(ix)),' | '.join('%s: med %4.1f%% GEH<5 %4.1f%% GEHmoy %.2f'%(n,100*st.median(abs(R[n][0][i]/O[i]-1) for i in ix),100*st.mean(geh(R[n][0][i]*KJ,O[i]*KJ)<5 for i in ix),st.mean(geh(R[n][0][i]*KJ,O[i]*KJ) for i in ix)) for n in R))
