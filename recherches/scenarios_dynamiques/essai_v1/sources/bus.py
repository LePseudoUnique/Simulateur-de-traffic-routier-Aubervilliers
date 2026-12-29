import json,pickle
from collections import defaultdict
j=json.load(open('bus_osm.json')); wl=defaultdict(set)
for e in j['elements']:
    if e['type']!='relation': continue
    t=e['tags']; 
    if 'flixbus' in (t.get('operator','')+t.get('network','')).lower() or 'blabla' in str(t).lower(): continue
    for m in e['members']:
        if m['type']=='way' and not str(m.get('role','')).startswith('platform'): wl[m['ref']].add(t.get('ref') or t.get('name','?'))
g=pickle.load(open('v58/cache_reseau_aubervilliers_v5.pkl','rb')); G=g[0] if isinstance(g,tuple) else g['G'] if isinstance(g,dict) else g
print(len(G))
d=json.load(open('w/donnees_v60.json')); S=d['sim']; N={}
ix={}
for i,(a,b,_) in enumerate(S['nodes']): ix[(a,b)]=i
n2={n:ix.get((round(x['y'],6),round(x['x'],6))) for n,x in G.nodes(data=True)}
out={}; mt=json.load(open('p1/meta.json'))['E']; names=defaultdict(set)
for u,v,x in G.edges(data=True):
    o=x.get('osmid'); o=o if isinstance(o,list) else [o]
    L=set().union(*[wl.get(int(k),set()) for k in o])
    if L and n2[u] is not None and n2[v] is not None:
        k=f'{n2[u]}_{n2[v]}'; out[k]=sorted(L)
        if k in mt and mt[k][0]: names[mt[k][3]]|=L
json.dump(out,open('dyn/bus.json','w'))
print(len(out),'brins ;',sum(k in mt and mt[k][0] for k in out),'candidats touchés sur',sum(m[0] for m in mt.values()))
for k,v in sorted(names.items()): print(k,sorted(v))
