"""quartiers_par_troncon.json : par tronçon (clé u_v, identifiants OSM, comme cat[].id). Usage : quartiers.py plan.json bus.json sortie.json trace.json"""
import json,pickle,sys,networkx as nx
sys.path.insert(0,'../F61'); from plan_quartiers_61 import est_axe,axes_par_noeud,lst
e=pickle.load(open('../W61/etat.pickle','rb')); G=e['G_full'];ins=set(e['inside']); p=json.load(open(sys.argv[1])); B=json.load(open(sys.argv[2]))['troncons']
pr=lambda u,v:(min(u,v),max(u,v)); F={pr(x['u'],x['v']) for x in p['filtres']}; Z={pr(x['u'],x['v']):[x['u'],x['v']] for x in p['double_sens']}; core={tuple(c) for c in p['troncons_commune']}
ax=axes_par_noeud(G); un=nx.Graph(); loc={pr(u,v) for u,v,d in G.edges(data=True) if u!=v and not est_axe(d)}
for a,b in loc:
    k=('e',a,b); un.add_node(k)
    for n in(a,b):
        if n not in ax: un.add_edge(k,n)
q={}; i=0
for c in sorted(nx.connected_components(un),key=lambda c:-len(c)):
    es=[k[1:] for k in c if isinstance(k,tuple)]
    if any(x in core for x in es):
        i+=1
        for x in es:q[x]=i
out={}
for u,v,d in G.edges(data=True):
    k=pr(u,v)
    if k not in core and k not in q: continue
    o=out.setdefault('%d_%d'%k,dict(axe=est_axe(d),quartier=q.get(k),commune=k in core))
    if '%d_%d'%k in B:o['bus']=B['%d_%d'%k]['lignes']
    if k in F:o['filtre']=True
    if k in Z:o['double_sens']=Z[k]
json.dump(dict(cle="u_v : identifiants OpenStreetMap, le plus petit d'abord",troncons=out),open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
from shapely.geometry import LineString
def geo(a,b):
    d=next(iter((G.get_edge_data(a,b) or G.get_edge_data(b,a)).values())); return d.get('geometry') or LineString([(G.nodes[n]['x'],G.nodes[n]['y']) for n in(a,b)])
def mil(a,b):
    x=geo(a,b).interpolate(.5,normalized=True);return [round(x.y,5),round(x.x,5)]
json.dump(dict(filtres=[dict(c=mil(x['u'],x['v']),rue=x['rue'],bus=x['lignes_bus'],voisin=not x['touche_commune']) for x in p['filtres']],
 double_sens=[dict(c=[[round(y,5),round(x,5)] for x,y in geo(x['v'],x['u']).coords],rue=x['rue']) for x in p['double_sens']]),open(sys.argv[4],'w'),ensure_ascii=False,separators=(',',':'))
print(i,'quartiers',len(out),'tronçons'); import collections; print(collections.Counter(q.values()).most_common(6))
