"""Pose les situations de la ville (calcul/etat_des_rues.csv) dans les données de la page.
usage : etat73.py donnees.json etat_des_rues.csv sortie.json bus_lignes_61.json variantes_sens_uniques.json. À relancer quand une ligne du tableau change."""
import csv,json,math,sys
d=json.load(open(sys.argv[1]));s=d['sim'];E=s['edges'];C=d['cat'];N=s['nodes'];s.pop('situations',None)
assert 'etats' not in d,'données déjà traitées : partir des données brutes'
# noeud OpenStreetMap -> numéro du modèle, par les tronçons du catalogue
num={}
for e in E:
    if e[13]<0 or e[11]&4096: continue
    a,b=map(int,C[e[13]]['id'].split('_'));p,q=C[e[13]]['coords'][0],C[e[13]]['coords'][-1]
    D=lambda n,c:abs(N[n][0]-c[0])+abs(N[n][1]-c[1])
    u,v=(e[0],e[1]) if D(e[0],p)+D(e[1],q)<=D(e[0],q)+D(e[1],p) else (e[1],e[0])
    if D(u,p)+D(v,q)<1e-4: num.setdefault(a,u);num.setdefault(b,v)
# nombre de lignes de bus de jour par brin et par sens, dans la commune : pour suivre la durée des bus
bl=[0]*len(E);ix={(e[0],e[1]):i for i,e in enumerate(E) if not e[11]&4096}
for t in json.load(open(sys.argv[4]))['troncons'].values():
    for a,b,l in t['dir']:
        i=ix.get((num.get(a),num.get(b)))
        if i is not None and N[E[i][0]][2] and N[E[i][1]][2]: bl[i]=len([x for x in l if not x.startswith('N')])
s['plan']['bl']=bl
def brin(a,b,virt=None): return [i for i,e in enumerate(E) if e[0]==num[a] and e[1]==num[b] and (virt is None or bool(e[11]&4096)==virt)]
L={'aujourdhui':[],'rouverte':[],'definitive':[]};T=[]
for r in csv.DictReader(open(sys.argv[2],encoding='utf-8-sig'),delimiter=';'):
    a,b,act=int(r['noeud_a']),int(r['noeud_b']),r['action']
    for n in(a,b): assert n in num,'carrefour inconnu : '+r['rue']+' '+str(n)
    if act=='ferme': ch=[[i,-1] for i in brin(a,b)+brin(b,a) if E[i][2]&1]
    elif act in('sens_b_a','sens_a_b'):
        if act=='sens_a_b': a,b=b,a
        c,o=brin(a,b,False),brin(b,a,True);assert len(c)==len(o)==1,'sens impossible à changer : '+r['rue'];ch=[[c[0],o[0]]]
    elif act=='ajoute_a_b':
        u,v=num[a],num[b];m=[i for i,e in enumerate(E) if u in e[:2] or v in e[:2]];m=[i for i in m if s['names'][E[i][14]]==r['rue'] and not E[i][11]&4096]
        assert m,'pas de rue modèle : '+r['rue'];x=list(E[m[0]]);x[0],x[1]=u,v;x[2]=x[3]=0;x[11]|=4096;x[13]=-1;x[19:20]=[0];x[22:23]=[0] if len(x)>22 else []
        x[4]=round(1.15*math.hypot((N[u][0]-N[v][0])*111195,(N[u][1]-N[v][1])*73100),1);E.append(x);ch=[[-1,len(E)-1]]
        for k in('t','b','r','bus','a','bl'): s['plan'][k].append(0 if k in('bus','bl') else s['plan'][k][m[0]])
    else: raise SystemExit('action inconnue : '+act)
    assert ch,'rien à changer : '+r['rue'];sit=r['situations'].split(',')
    for k in sit: L[k]+=ch
    T.append(dict(rue=r['rue'],action=act.split('_')[0],situations=sit,du=r['du'],au=r['au'],source=r['source'],note=r['remarque'],b=ch))
s['situations']={'aujourdhui':dict(ref=L['aujourdhui'],act=L['aujourdhui']),'rouverte':dict(ref=L['rouverte'],act=L['rouverte']),'definitive':dict(ref=L['rouverte'],act=L['definitive']),
 'chantier':dict(ref=L['rouverte'],act=L['aujourdhui'])}   # la ville d'aujourd'hui comparée à l'avant-chantier : sert à la présentation
v=set(abs(x) for l in L.values() for c in l for x in c if x>=0);noms=sorted({s['names'][E[i][14]] for i in v})
s['plan']['hors']=sorted(set(s['plan'].get('hors',[]))|set(noms))   # rues dont l'état change selon la situation : jamais dans un plan de sens uniques
d['etats']=T
for k,l in L.items(): print(k,[(s['names'][E[c if c>=0 else o][14]],c,o) for c,o in l])
print('brins de bus',sum(x>0 for x in bl))
# variantes du plan de sens uniques (calcul/variantes_sens_uniques.json), écrites avec les carrefours OpenStreetMap
V=json.load(open(sys.argv[5],encoding='utf-8'));out=[];ids={x['id'] for x in V['variantes']};assert V['defaut'] in ids,'plan par défaut inconnu'
for x in V['variantes']:
    b=[]
    for t in x.get('troncons',[]):
        c=[i for i in brin(t['u'],t['v']) if E[i][2]&1];assert len(c)==1,(x['id'],t);b.append(c[0])
        if t['inverse']: o=brin(t['v'],t['u'],True);assert len(o)==1,(x['id'],t);b.append(~o[0])
    ban=[[i,j] for y in x.get('interdictions',[]) for i in brin(y['de'],y['par']) for j in brin(y['par'],y['vers'])]
    assert all(brin(y['de'],y['par']) and brin(y['par'],y['vers']) for y in x.get('interdictions',[])),x['id']
    # le trafic part toujours du plan publié si la variante n'a pas de tronçons
    out.append(dict(id=x['id'],nom=x['nom'],court=x['court'],phrase=x['phrase'],desc=x['desc'],brins=b if 'troncons' in x else None,interdits=ban,
        boucles=[dict(c=N[num[y['carrefour']]][:2],texte=y['texte'],liens=[[N[num[k]][:2] for k in l] for l in y['liens']]) for y in x.get('boucles',[])]))
d['variantes']=dict(defaut=V['defaut'],liste=out)
json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
