import csv,math,sys,numpy as np,importlib.util
sys.path.insert(0,'/root/w')
from mes_barres import IM,px
import pickle
from collections import defaultdict
P={'vert':((50,205,50),0,.5),'jaune':((255,215,0),.5,.6),'orange':((255,105,30),.6,.8),'rouge':((255,0,0),.8,1.0)}
def couleur(m,la,lo,az):
    x,y=px(la,lo,m);a=math.radians(az);n=(math.cos(a),math.sin(a));d=(math.sin(a),-math.cos(a))
    vote=defaultdict(int)
    for t in range(-5,6):
        for s in np.arange(1.2,7,.5):
            # décalage du point médian inconnu à 5 px près : on garde les couleurs du côté droit, pondérées par proximité
            c=m[0][int(round(y+d[1]*t+n[1]*s)),int(round(x+d[0]*t+n[0]*s))]
            for k,(r,_,_) in P.items():
                if sum((c-np.array(r))**2)<2500: vote[k]+=1
    return max(vote,key=vote.get) if vote else None
sp=importlib.util.spec_from_file_location('etu','/root/w/v79c/etude_circulation_aubervilliers_73.py');E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E)
G=pickle.load(open('/root/w/v79c/cache_reseau_aubervilliers_v6.pkl','rb'))['G']
def arc(la,lo,az,nom):
    b=None
    for u,v,k,d in G.edges(keys=True,data=True):
        a,c=G.nodes[u],G.nodes[v]
        if abs(a['y']-la)>.006 or abs(a['x']-lo)>.008 or d.get('highway') in('motorway','trunk'):continue
        g=E._edge_geom57(G,u,v,d);best=None
        co=list(g.coords)
        for p,q in zip(co[:-1],co[1:]):
            dx,dy=(q[0]-p[0])*73.1,(q[1]-p[1])*111.2;l=dx*dx+dy*dy
            if l==0:continue
            t=max(0,min(1,(((lo-p[0])*73.1)*dx+((la-p[1])*111.2)*dy)/l));D=math.hypot((p[0]-lo)*73.1+t*dx,(p[1]-la)*111.2+t*dy)
            z=math.degrees(math.atan2(dx,dy));da=abs((z-az+180)%360-180)
            if da<50 and (b is None or D<b[0]): b=(D,u,v,k,d)
    return b
R=[]
for i,r in enumerate(csv.DictReader(open('/root/w/v79c/trafics_systra_57.csv',encoding='utf-8-sig'),delimiter=';'),1):
    la,lo,az=float(r['lat']),float(r['lon']),float(r['az']);b=arc(la,lo,az,r['rue'])
    lo_c,hi_c=0,9e9;cs=[]
    for m,h in zip(IM,('hpm','hps')):
        c=couleur(m,la,lo,az);cs.append(c)
        if c: lo_c=max(lo_c,float(r[h])/P[c][2]); hi_c=min(hi_c,float(r[h])/P[c][1] if P[c][1] else 9e9)
    d=b[4];t2,t1=E.edge_caps(d);cap=t1 if (E._is_osm_oneway(d) or not G.has_edge(b[2],b[1])) else t2
    R.append((i,r['rue'],az,cs,lo_c,hi_c,cap,d.get('highway'),d.get('lanes')))
    print('S%-2d %-26s az%3d %4s %4s %-14s cap Systra %5d-%s | modele %5d %s %s %s'%(i,r['rue'][:26],az,r['hpm'].split('.')[0],r['hps'].split('.')[0],'/'.join(map(str,cs)),lo_c,'%5d'%hi_c if hi_c<9e8 else '  +  ',cap,d.get('highway'),d.get('lanes'),'<<' if cap<.85*lo_c else ('>>' if cap>1.15*hi_c else '')))
