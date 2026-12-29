import pickle,json,sys,collections
sys.path.insert(0,'v61/calcul')
import plan_quartiers_61 as pq
G=pickle.load(open('v61/calcul/cache_reseau_aubervilliers_v6.pkl','rb'));G=G['G'] if isinstance(G,dict) else G
s=json.load(open('v64/sources/donnees_v63.json'))['sim']
pos=collections.defaultdict(list)
for n,x in G.nodes(data=True): pos[(round(x['y'],6),round(x['x'],6))].append(n)
nd=[pos.get((n[0],n[1]),[]) for n in s['nodes']];print('sans noeud',sum(not x for x in nd),'multiple',sum(len(x)>1 for x in nd),G.number_of_nodes(),G.number_of_edges())
E=s['edges'];mi=[];a=[];hw={}
for i,e in enumerate(E):
    u=nd[e[0]];v=nd[e[1]];r=None
    if u and v: r=G.get_edge_data(u[0],v[0]) or G.get_edge_data(v[0],u[0])
    if not r: mi.append((i,e[:3],e[11],s['names'][e[14]] if e[14]>=0 else None));a.append(1);continue   # carrefour ajouté pour le projet : République et Ferragus, deux axes
    # arc parallèle : celui de même nom
    b=[x for x in r.values()];nm=s['names'][e[14]] if e[14]>=0 else ''
    k=[x for x in b if abs(float(x['length'])-e[4])<1] or b
    a.append(int(pq.est_axe(k[0])))
print('sans arc',len(mi),mi[:5],'axes',sum(a));json.dump(a,open('v64/sources/axe.json','w'));json.dump([x[0] if x else None for x in nd],open('v64/sources/osm.json','w'))
