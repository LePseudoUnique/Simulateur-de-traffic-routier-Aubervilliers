import json,pickle,math,numpy as np,networkx as nx
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
from collections import defaultdict,Counter
G=pickle.load(open('../G.pkl','rb'))['G'].copy()
d=json.load(open('../src/idf.json'))['elements'];N={e['id']:(e['lon'],e['lat']) for e in d if e['type']=='node'}
kx=73.2e3;ky=111.3e3
geo=[];osm=[]
for u,v,k,x in G.edges(keys=True,data=True):
    g=x.get('geometry') or LineString([(G.nodes[u]['x'],G.nodes[u]['y']),(G.nodes[v]['x'],G.nodes[v]['y'])])
    geo.append(LineString([(a*kx,b*ky) for a,b in g.coords]));o=x.get('osmid');osm.append(set(o if isinstance(o,list) else [o]))
T=STRtree(geo)
V={'motorway':90,'trunk':70,'primary':45,'motorway_link':50,'trunk_link':45,'primary_link':35}
H=nx.DiGraph();drop=0
for w in d:
    if w['type']!='way':continue
    t=w['tags'];h=t['highway'];ow=t.get('oneway') in('yes','1','true') or h in('motorway','motorway_link') or t.get('junction')=='roundabout';rev=t.get('oneway')=='-1'
    try:s=float(t.get('maxspeed'))
    except:s=V[h]
    try:ln=float(t.get('lanes'))
    except:ln=None
    n=[x for x in w['nodes'] if x in N]
    for a,b in zip(n,n[1:]):
        A,B=N[a],N[b];mid=Point((A[0]+B[0])/2*kx,(A[1]+B[1])/2*ky)
        if a!=b and any(geo[i].distance(mid)<4 and w['id'] in osm[i] for i in T.query(mid.buffer(4))):drop+=1;continue
        L=math.hypot((A[0]-B[0])*kx,(A[1]-B[1])*ky)
        for p,q in(([(b,a)] if rev else [(a,b)])+([] if ow or rev else [(b,a)])):
            H.add_edge(p,q,length=max(L,.5),highway=h,speed=s,lanes=ln if (ow or rev) or ln is None else ln,name=t.get('name') or t.get('ref') or '',ref=t.get('ref') or '',oneway=bool(ow or rev),osmid=w['id'],pts=[N[p],N[q]])
print('segments retires',drop,'gardes',H.number_of_edges())
keep=set(G.nodes)
# contraction des noeuds de passage
def ok(n):
    if n in keep:return False
    P,S=set(H.predecessors(n)),set(H.successors(n))
    if len(P)==1 and len(S)==1 and P!=S:return 1
    if len(P)==2 and P==S:return 2
    return False
for n in list(H.nodes):
    t=ok(n)
    if not t:continue
    prs=[(next(iter(H.predecessors(n))),next(iter(H.successors(n))))] if t==1 else [tuple(H.predecessors(n)),tuple(H.predecessors(n))[::-1]]
    if any(H.has_edge(a,b) for a,b in prs):continue
    if any(H[a][n]['highway']!=H[n][b]['highway'] or H[a][n]['speed']!=H[n][b]['speed'] or H[a][n]['lanes']!=H[n][b]['lanes'] for a,b in prs):
        if any(H[a][n]['highway'].replace('_link','')!=H[n][b]['highway'].replace('_link','') for a,b in prs):continue
    new=[]
    for a,b in prs:
        x,y=H[a][n],H[n][b];z=dict(x if x['length']>=y['length'] else y);L=x['length']+y['length'];z['speed']=L/(x['length']/x['speed']+y['length']/y['speed']);z['length']=L;z['pts']=x['pts']+y['pts'][1:];new.append((a,b,z))
    H.remove_node(n)
    for a,b,z in new:H.add_edge(a,b,**z)
print('contracte',H.number_of_nodes(),H.number_of_edges())
M=G.copy()
for n in H:
    if n not in M:M.add_node(n,x=N[n][0],y=N[n][1],reg=True)
nl=0
for a,b,z in H.edges(data=True):
    M.add_edge(a,b,osmid=z['osmid'],highway=z['highway'],name=z['name'],ref=z['ref'],lanes=(str(int(z['lanes'])) if z['lanes'] else None),oneway=z['oneway'],length=z['length'],speed_kph=z['speed'],travel_time=z['length']/z['speed']*3.6,geometry=LineString(z['pts']),region=True);nl+=1
c=max(nx.strongly_connected_components(M),key=len);print('fusion',M.number_of_nodes(),M.number_of_edges(),'SCC',len(c),'detail perdu',len([n for n in G if n not in c]))
M=M.subgraph(c).copy();pickle.dump(M,open('M.pkl','wb'));print(Counter(x['highway'] for *_,x in M.edges(data=True) if x.get('region')))
print('raccords',len([n for n in G if n in M and any(x.get('region') for *_,x in list(M.out_edges(n,data=True))+list(M.in_edges(n,data=True)))]))
