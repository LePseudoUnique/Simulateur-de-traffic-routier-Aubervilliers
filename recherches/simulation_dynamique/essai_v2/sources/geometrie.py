"""Sensibilité de SUMO au dessin du grand carrefour, cas du matin (piste donnée par un autre fil du projet)."""
import subprocess,sumo_zone as S,json,os
from concurrent.futures import ProcessPoolExecutor as PE
src=open('sumo_zone.py').read()
def net(n,ray,opt=()):
    d=os.path.abspath(f'sumo_geo_{n}');Z=S.lire();S.reseau(Z,d)
    subprocess.run(['netconvert','-n',d+'/z.nod.xml','-e',d+'/z.edg.xml','-x',d+'/z.con.xml','-o',d+'/z.net.xml','--no-turnarounds','true','--default.junctions.radius',str(ray),*opt],capture_output=True);return d
def f(a):
    n,g=a;d=os.path.abspath(f'sumo_geo_{n}');S.simuler('matin',g,'zone.json','',d);r=json.load(open(f'{d}/matin_{g}.json'))['rues'];m=lambda i,k:[x for x in r[i][k][27:39] if x is not None];return n,{(i,k):sum(m(i,k))/max(1,len(m(i,k))) for i in('944','1704','1903','3084') for k in('file','sorties')}
if __name__=='__main__':
    for n,r,o in(('rayon4',4,()),('rayon8',8,()),('rayon14',14,()),('rayon20',20,()),('sans_interne',8,('--no-internal-links','true'))): net(n,r,o)
    R={}
    with PE(4) as ex:
        for n,x in ex.map(f,[(n,g) for g in(1,2) for n in('rayon4','rayon8','rayon14','rayon20','sans_interne')]): R.setdefault(n,[]).append(x)
    L=['dessin;rue;file_m;sorties_veh_h']
    for n,v in R.items():
        for i,nm in(('944','Félix Faure'),('1704','Victor Hugo vers S'),('1903','Pont de Stains vers NE'),('3084','Sadi Carnot')): L.append(f"{n};{nm};{sum(x[i,'file'] for x in v)/len(v):.0f};{sum(x[i,'sorties'] for x in v)/len(v):.0f}")
    open('sensibilite_carrefour.csv','w').write('\n'.join(L)+'\n');print('\n'.join(L))
