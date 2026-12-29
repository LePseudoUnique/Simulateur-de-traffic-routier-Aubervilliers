# essais à part : python exp.py <dossier copie> <nom> <options,...> <tirages>
import sys,os,json,math,csv,pickle,time
D,nom,opt,nt=sys.argv[1],sys.argv[2],set(sys.argv[3].split(',')),int(sys.argv[4])
os.chdir(D);sys.path.insert(0,D)
import importlib.util,numpy as np
sp=importlib.util.spec_from_file_location('etu',D+'/etude_circulation_aubervilliers_80.py');E=importlib.util.module_from_spec(sp);sys.modules['etu']=E;sp.loader.exec_module(E)
E.COEURS=1
# capacités par sens lues sur la carte Systra (volume / taux d'occupation), appliquées seulement là où le modèle en sort
CAP={'Quai Adrien Agnés':1065,'Boulevard Pasteur':900,'Boulevard Anatole France':790,'Rue Heurtault':800,'Avenue Jean Jaurès':1200,'Boulevard de la Commanderie':825,'Rue de Saint-Denis':1300}
CREV=1100;FF=1000
oc=E.edge_caps
def nomd(d):
    n=d.get('name');return n if isinstance(n,list) else [n]
def caps(d):
    if 'cap+' in opt:
        for n in nomd(d):
            if n in('Quai Adrien Agnés','Rue Heurtault','Rue de Saint-Denis') and not d.get('regionale') and not (n=='Rue Heurtault' and not E._is_osm_oneway(d)):
                c=max(oc(d)[1],float(CAP[n]));return max(oc(d)[0],c if n!='Rue Heurtault' else 0),c
    if 'cap' in opt:
        for n in nomd(d):
            if n in CAP and not d.get('regionale'):
                if n=='Rue Heurtault' and not E._is_osm_oneway(d): break
                c=float(CAP[n]);return c,c
    return oc(d)
E.edge_caps=caps
lg=E.load_graph
def load(*a,**k):
    r=lg(*a,**k);G=r[0]
    if 'landy' in opt:
        for u,v in((13572483216,256242213),(256242213,256242199)):
            for kk,d in list(G[u][v].items()):
                d['oneway']=False
                e=dict(d);e['reversed']=True
                if 'geometry' in e: e['geometry']=type(e['geometry'])(list(e['geometry'].coords)[::-1])
                G.add_edge(v,u,**e)
                d['lanes']=e['lanes']='2';G[v][u][0]['lanes']='2'
    if 'quai' in opt:
        for u,v,k,d in G.edges(keys=True,data=True):
            if 'Quai Adrien Agnés' in nomd(d) and d.get('highway')=='tertiary':
                d['highway']='secondary';d['speed_kph']=35.0;E.set_travel_time(d)
    return r
E.load_graph=load
if 'feu' in opt:   # vert réparti selon les volumes et capacités corrigés pour les entrées du carrefour quai x Landy
    pass
ci=E._cibles_comptages
SUP=[('Rue du Landy (vers E)',None),('Rue Charles Tillon (vers N)',None),('Rue Charles Tillon (vers S)',None),('Boulevard Félix Faure (vers NO)',None)]
def cib(sec,rep):
    c=ci(sec,rep)
    if 'cibles' in opt: c=[x for x in c if not any(x['nom']==s[0] for s in SUP)]
    if 'cachequai' in opt: c=[x for x in c if 'Quai' not in x['nom']]
    return c
E._cibles_comptages=cib
aj=E.ajuster_od_sur_comptages
class Stop(Exception):pass
# points à mesurer : 6 comptages, 78 lectures Systra
sys.path.insert(0,'/root/w')
PTS=[r for r in csv.DictReader(open(D+'/points_de_comptage.csv',encoding='utf-8-sig'),delimiter=';')]
def arc(G,la,lo,az):
    b=None
    for u,v,k,d in G.edges(keys=True,data=True):
        a,c=G.nodes[u],G.nodes[v]
        if abs(a['y']-la)>.006 or abs(a['x']-lo)>.008 or d.get('highway') in('motorway','trunk'):continue
        co=list(E._edge_geom57(G,u,v,d).coords)
        for p,q in zip(co[:-1],co[1:]):
            dx,dy=(q[0]-p[0])*73.1,(q[1]-p[1])*111.2;l=dx*dx+dy*dy
            if l==0:continue
            t=max(0,min(1,(((lo-p[0])*73.1)*dx+((la-p[1])*111.2)*dy)/l));dd=math.hypot((p[0]-lo)*73.1+t*dx,(p[1]-la)*111.2+t*dy)
            z=math.degrees(math.atan2(dx,dy));da=abs((z-az+180)%360-180)
            if da<50 and (b is None or dd<b[0]): b=(dd,(u,v,k))
    return b[1]
out={'nom':nom,'opt':sorted(opt),'q':[]}
ev=E.evaluate
fx=E.fixer_fond_reactif
def fond(G0,G,evs):
    r=fx(G0,G,evs)
    q=evs[0][0]['q62']
    if 'arcs' not in out: out['arcs']=[arc(G,float(p['lat']),float(p['lon']),float(p['cap'])) for p in PTS]
    f=1/E.K_PEAK_TO_DAILY
    out['q'].append([round(q.get(a,0.0)*f) for a in out['arcs']]);out.setdefault('qh',[]).append({f'{u}_{v}_{k}':round(x,1) for (u,v,k),x in q.items() if x>0})
    json.dump(out,open('/root/w/res80/%s.json'%nom,'w'),default=str)
    return r
E.fixer_fond_reactif=fond
os.makedirs('/root/w/res80',exist_ok=True)

fz=E.fixer_fond_reactif
def fond2(G0,G,evs):
    r=fz(G0,G,evs)
    rg={n:i for i,n in enumerate(G.nodes)}
    json.dump({'bg':{f'{rg[u]}_{rg[v]}':[d['bg62'][1],d['bg62'][0]] for u,v,k,d in G.edges(keys=True,data=True)},
      'ed':{f'{rg[u]}_{rg[v]}':[round(d.get('speed_kph',30),2),int(E.is_structurant(d)),round(E.HWY_REDIRECTION_PENALTY.get(E.main_type(d),.5),4),*E.edge_caps(d),round(E.lenteur(d),4),d['junction_delay'],float(E.CAP_PER_H.get(E.main_type(d),300)),str(d.get('name'))] for u,v,k,d in G.edges(keys=True,data=True)}},open('/root/w/t80_'+nom+'_fond.json','w'))
    return r
E.fixer_fond_reactif=fond2
E.main(['--tirages',os.environ['TIR'],'--dossier-tirages','/root/w/t80_'+nom,'--coeurs',os.environ.get('CO','2')])
print('fini')
