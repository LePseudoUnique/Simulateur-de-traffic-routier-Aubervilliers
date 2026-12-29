"""8 cas de contrôle tirés au hasard (graine fixe), écrits APRÈS le gel du moteur (gel_avant_controle.md5) et avant tout calcul SUMO."""
import json,copy,random
R=random.Random(20261226);Z=json.load(open('zone.json'))
for n in range(1,9):
    z=copy.deepcopy(Z);c=['soir','matin','v71'][n%3];ent={r['ch'][0] for r in z['itineraires']};f={e:R.uniform(.6,1.4) for e in sorted(ent)}
    for r in z['itineraires']: r['q']={'h':r['q'][c]*f[r['ch'][0]]}
    cy=R.choice([70,80,90,100,110]);d=[]
    for k,x in z['feux'].items():
        P=x['phases'];U=cy-z['perte']*len(P);w=[p['vert']*R.uniform(.7,1.3) for p in P];v=[max(8,round(U*a/sum(w))) for a in w];v[v.index(max(v))]+=U-sum(v);x['cycle']=cy
        for p,a in zip(P,v): p['vert']=a
        d.append(v)
    for a in z['aretes']: a['q']={'h':sum(r['q']['h'] for r in z['itineraires'] if a['i'] in r['ch'])}
    json.dump(z,open(f'zone_h{n}.json','w'),ensure_ascii=False);print(n,'base',c,'cycle',cy,'verts',d)
