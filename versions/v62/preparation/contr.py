import pickle,networkx as nx,numpy as np,sys
from shapely.geometry import LineString
from shapely.ops import linemerge
M=pickle.load(open('M.pkl','rb'))
def build(th,box,mh=0):
    K,KP,fl,nl,near,PR,reg,det=PK
    la0,la1,lo0,lo1=box;ib=lambda i:la0<M.nodes[nl[i]]['y']<la1 and lo0<M.nodes[nl[i]]['x']<lo1
    H=M.copy()
    H.remove_edges_from([(u,v,k) for u,v,k,d in M.edges(keys=True,data=True) if d.get('region') and not (ib(IX[u]) and ib(IX[v]) and (fl.get((IX[u],IX[v]),0)>=th or(d['highway'][:5] in('motor','trunk') and fl.get((IX[u],IX[v]),0)>mh)))])
    H=H.subgraph(max(nx.strongly_connected_components(H),key=len)).copy()
    ch=True;keepn={n for n in H if any(not d.get('region') for *_,d in list(H.in_edges(n,data=True))+list(H.out_edges(n,data=True)))}
    while ch:
        ch=False
        for n in list(H.nodes):
            if n in keepn:continue
            P,S=set(H.predecessors(n)),set(H.successors(n))
            if len(P)==1 and len(S)==1 and P!=S:prs=[(*P,*S)]
            elif len(P)==2 and P==S:a,b=P;prs=[(a,b),(b,a)]
            else:continue
            if any(H.has_edge(a,b) for a,b in prs) or H.in_degree(n)!=len(prs) or H.out_degree(n)!=len(prs):continue
            new=[]
            for a,b in prs:
                x,y=H[a][n][0],H[n][b][0]
                hx,hy=x['highway'],y['highway']
                z=dict(x if x['length']>=y['length'] else y);L=x['length']+y['length'];z['length']=L;z['travel_time']=x['travel_time']+y['travel_time'];z['speed_kph']=L/z['travel_time']*3.6
                z['highway']=(x if x['length']>=y['length'] else y)['highway'];z['geometry']=LineString(list(x['geometry'].coords)+list(y['geometry'].coords)[1:]);new.append((a,b,z))
                if hx.split('_')[0]!=hy.split('_')[0] and min(x['length'],y['length'])>150:break
            else:
                H.remove_node(n);[H.add_edge(a,b,**z) for a,b,z in new];ch=True
    return H
PK=pickle.load(open('prune.pkl','rb'));IX={n:i for i,n in enumerate(PK[3])}
if __name__=='__main__':
    for th,mh in((1000,100),(4000,500),(10000,2000)):
        for box in((48.72,49.1,2.1,2.66),(48.845,49.03,2.27,2.58)):
            H=build(th,box,mh);print(th,box,len(H),H.number_of_edges(),'region',sum(1 for *_,d in H.edges(data=True) if d.get('region')))
