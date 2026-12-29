import sys,os,pickle,math,json
D=sys.argv[1]; os.chdir(D); sys.path.insert(0,D)
import importlib.util,numpy as np
sp=importlib.util.spec_from_file_location('etu',D+'/etude_circulation_aubervilliers_73.py');E=importlib.util.module_from_spec(sp);sys.modules['etu']=E;sp.loader.exec_module(E)
from collections import Counter
orig=E.ajuster_od_sur_comptages
class Stop(Exception):pass
def w(pairs,cibles,u0,run,mult,tours=None):
    cell=dict(zip(run.__code__.co_freevars,[c.cell_contents for c in run.__closure__]))
    G=cell['G_full'];com=E.com62_paires(pairs)
    def go(ws,u):
        cats=list(pairs)
        wd=E.WeightedPairsDict({c:pairs[c] for c in cats},guided=getattr(pairs,'guided',None),weights=ws,n_primary=pairs.n_primary,n_capillary=pairs.n_capillary)
        tr={}
        for i,cb in enumerate(cibles):
            for e in cb['edges']: tr.setdefault(e,[]).append((i,1/len(cb['edges'])))
        return run(wd,u,tr)
    w0={c:[float(x) for x in E.get_cat_pair_weights(pairs,c)] for c in pairs}
    f=mult/E.K_PEAK_TO_DAILY
    ev0=go(w0,u0)
    ws,u,sim=orig(pairs,cibles,u0,run,mult,tours)
    ev1=go(ws,u)
    fac={c:np.array(ws[c])/np.array(w0[c]) for c in pairs}
    out={'cib':[(c['nom'],c['obs'],c['edges']) for c in cibles],'u0':u0,'u':u,'w0':w0,'ws':ws,'pairs':{c:list(pairs[c]) for c in pairs},'guided':pairs.guided,'com':com,'f':f,
      'tf0':ev0['track_flow'],'tf1':ev1['track_flow'],'q0':ev0['q62'],'q1':ev1['q62']}
    out['tt']={(a,b,k):(d['travel_time'],d.get('route_cost')) for a,b,k,d in ev1['G_eval'].edges(keys=True,data=True)} if 'G_eval' in ev1 else None
    out['keys']=list(ev1.keys())
    pickle.dump(out,open('/root/w/probe.pkl','wb'));raise Stop
E.ajuster_od_sur_comptages=w
try:E.main(['--tirages','0-0','--dossier-tirages','/tmp/xx'])
except Stop:print('OK')
