import json,sys,numpy as np
from shapely.geometry import Polygon,Point
q=json.load(open('quartiers_67.json'));P=[(x,[Polygon(p) for p in x['contour']]) for x in q['iris']];ix={x['iris']:i for i,x in enumerate(q['iris'])}
def mes(files):
    H=[];memo={}
    for f in files:
        d=json.load(open(f));nd=d['nodes'];h=np.zeros((3,len(P)))
        def I(n):
            if n not in memo:
                la,lo=nd[n][:2];p=Point(lo,la);memo[n]=min(range(len(P)),key=lambda i:min(g.distance(p) for g in P[i][1]))
            return memo[n]
        o=d['od'];c=list(o) if isinstance(o,dict) else range(4)
        for r in o[c[1]]:h[0,I(r[0])]+=r[6]
        for r in o[c[2]]:h[1,I(r[1])]+=r[6]
        for r in o[c[3]]:h[2,I(r[0])]+=r[6]
        H.append(h/h.sum(1,keepdims=True))
    return np.array(H)
if __name__=='__main__':
    d=json.load(open('../v62/TT/od_1.json'));print(d['nodes'][0],{k:(len(v),v[0],v[-1]) for k,v in d['od'].items()})
    h=mes([f'../v62/TT/od_{i}.json' for i in range(17)]);m=h.mean(0)
    V=np.array([x['voitures'] for x in q['iris']]);E=np.array([x['emplois'] for x in q['iris']]);po=np.array([x['pop'] for x in q['iris']])
    for i,x in enumerate(q['iris']):print(x['nom'][:18].ljust(18),x['type'],'voit%5.1f emp%5.1f pop%5.1f | départ%5.1f±%.1f arrivée%5.1f interne%5.1f'%(100*V[i]/V.sum(),100*E[i]/E.sum(),100*po[i]/po.sum(),100*m[0,i],100*h[:,0,i].std(),100*m[1,i],100*m[2,i]))
    print('écart total à la vraie répartition des voitures',50*abs(m[0]-V/V.sum()).sum())
