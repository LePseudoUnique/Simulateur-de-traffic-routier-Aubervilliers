from collections import Counter
def ev(G,sc=0,edp=True,p=None,it=None,peak=True,**k):
    P=dict(peak_hour=peak,G_route=C['G_full'],inside_nodes=C['inside'],modal_shift_by_cat={},hierarchy_weight=m.HIERARCHY_REDIRECTION_WEIGHT,
      demand_scale_h=C['demand_scale_h'],rep_info=C['rep_info'],pair_rep_aff=C['pair_rep_aff'],pair_l15_aff=C['pair_l15_aff'],pair_pend_cos=C['pair_pend_cos'],
      period_mode='peak' if peak else 'offpeak',evap_rate=0.0,iters_override=it or 10)
    if edp:P['pair_edp_pull']=m.PAIR_EDP_BY_SC.get(sc)
    P.update(k);return m.evaluate(G,p or C['pairs_by_cat'],**P)
def split(e,G):
    I=set(C['inside']);o=Counter();sm=m.PEAK_DEMAND_FACTOR*C['demand_scale_h']
    for (u,v,k),c in e['usage_transit_edges'].items():
        if G.has_edge(u,v,k) and u in I and v in I:
            d=G[u][v][k]
            if not m.is_structurant(d):o[m.main_type(d)]+=c*sm*d['length']/1000
    return {k:round(v) for k,v in o.items()}
def line(t,e0,e,G):
    print(t,'q',round(e['transit_quartiers_vkm']),'%+.1f%%'%(100*(e['transit_quartiers_vkm']/e0['transit_quartiers_vkm']-1)),'interne %+.1f'%(100*(e['interne']/e0['interne']-1)),'local %+.1f'%(100*(e['local']/e0['local']-1)),'com',e['veh_commune_h'],split(e,G),flush=True)
import pickle,time
GS=[r['G'] for r in C['results']];G0=C['G0']
nm=lambda G,u,v:(m.street_name(next(iter(G[u][v].values()))) if G.has_edge(u,v) else m.street_name(next(iter(G[v][u].values()))),m.main_type(next(iter((G[u][v] if G.has_edge(u,v) else G[v][u]).values()))))
def v56():
    H=G0.copy()
    for e in pickle.load(open('../v56_ret.pkl','rb'))[2]:
        if H.has_edge(*e):H.remove_edge(*e)
    return H
def par_rue(e,G):
    I=set(C['inside']);o=Counter();sm=m.PEAK_DEMAND_FACTOR*C['demand_scale_h']
    for (u,v,k),c in e['usage_transit_edges'].items():
        if u in I and v in I and G0.has_edge(u,v,k) and not m.is_structurant(G0[u][v][k]):o[m.street_name(G0[u][v][k])]+=c*sm*G0[u][v][k]['length']/1000
    return o
def poser(n_waves=4,sans_tertiaire=False,n=None):
    ro=m._rank_filter_candidates
    if sans_tertiaire:
        m._rank_filter_candidates=lambda G,*a,**k:[p for p in ro(G,*a,**k) if nm(G,*tuple(p))[1]!='tertiary']
    if n:m.N_FILTERS=n
    G,f=m.scenario2(G0,C['use0'],C['edge_block'],local_use=C['local_use0'],reevaluate=C['_reeval_transit_use'],n_waves=n_waves,inside_nodes=C['inside'])
    m._rank_filter_candidates=ro;return G,f
# tirages independants : memes plans, autres tirages OD, ajustement refait
import sys
def tirage(s):
    p=m.build_pairs(G0,G_full=C['G_full'],inside_nodes=C['inside'],pois=C['pois'],seed=s,verbose=False,skip_bg_annot=True)
    f=lambda:(m.compute_pairs_l15_affinities(C['G_full'],p,poly=C['poly']),m.compute_pairs_rep_affinities(C['G_full'],p),m.compute_pairs_pendular_cos(C['G_full'],p))
    a=f();w,u,_=C['_ajuster_v57'](p,*a,C['cibles_v57']);p.weights.update(w);u,n=m.elaguer_transit(p,u);a=f()
    k=dict(edp=False,p=p,it=10,pair_l15_aff=a[0],pair_rep_aff=a[1],pair_pend_cos=a[2],transit_units=u)
    e0=ev(G0,0,**k)
    pl={'S2 v57.1':GS[2],'filtres v56':v56()}
    import glob
    for g in sorted(glob.glob('../pl_*.pkl')):
        H=G0.copy();H.remove_edges_from(pickle.load(open(g,'rb')));pl[g[6:-4]]=H
    for t,H in pl.items():line(f'graine {s} {t}',e0,ev(H,2,**k),H)
import os
pid=os.fork()
for s in ((143,244) if pid else (345,)):tirage(s)
if pid:os.waitpid(pid,0)
