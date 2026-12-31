import json,collections
O=json.load(open('out/bus_heures.json'));HOP=json.load(open('v75/preparation/files_attente_v69/hop.json'))
OBS={o['g']:o for o in json.load(open('v75/preparation/files_attente_v69/obs.json'))}
G=collections.defaultdict(dict)
for k,v in O.items():
    g,x,y=k.split('|');G[g][x,y]=v
H=range(5,24);res={}
for g,M in sorted(G.items()):
    T={h:0 for h in H};ok={h:True for h in H}
    for v in M.values():
        for h in H:
            if str(h) in v:T[h]+=v[str(h)][0]
            else: ok[h]=False
    r={h:(round(T[h]) if ok[h] else None) for h in H};res[g]=dict(m=OBS[g]['m'],arrets=len(M),t=r)
    n=min(x for x in r.values() if x);print(f"{g:7}{OBS[g]['m']:6}",' '.join(f'{r[h]/n:.2f}' if r[h] else '  - ' for h in H))
json.dump(res,open('out/bus_lignes.json','w'))
tot={h:[0,0] for h in H}
for g,r in res.items():
    if all(r['t'][h] for h in range(6,23)):
        for h in H:
            if r['t'][h]: tot[h][0]+=r['t'][h];tot[h][1]+=r['m']
print('s/km par heure, lignes complètes',{h:round(1000*a/b) for h,(a,b) in tot.items() if b})
