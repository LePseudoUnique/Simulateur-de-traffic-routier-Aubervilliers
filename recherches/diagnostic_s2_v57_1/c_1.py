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
cb=C['cibles_v57'];print('u',m.TRANSIT_EQUIV_UNITS,len(C['pairs_by_cat']['transit_pur']))
for f in C['odme_v57']['fit'][:6]:print(f['nom'],f['obs'],f['simule'],f['ecart_pct'])
import statistics as st
x=C['odme_v57']['fit'][6:];print('systra',st.median(abs(f['ecart_pct']) for f in x),sum(f['simule'] for f in x)/sum(f['obs'] for f in x))
print('FILTRES v57.1',[nm(G0,*f) for f in C['filters']])
for it in (10,30):
    e0=ev(G0,0,it=it);line(f'it{it} S0',e0,e0,G0)
    e=ev(GS[2],2,it=it);line(f'it{it} S2',e0,e,GS[2])
    a,b=par_rue(e0,G0),par_rue(e,GS[2]);d=sorted(((b[k]-a[k],k) for k in set(a)|set(b)),key=lambda z:-abs(z[0]))[:12];print([(k,round(q)) for q,k in d])
    e=ev(v56(),2,it=it);line(f'it{it} filtres v56',e0,e,G0)
