"""Ajoute le plan à 20 filtres aux données de la page. Cas 4 : 20 filtres, cas 5 : 20 filtres + 20 km/h.
usage : donnees66.py donnees_v64.json quartiers.json sortie.json (les résultats calculés sont à côté)"""
import json,os,statistics as st,sys
H=os.path.dirname(os.path.abspath(__file__))+'/';L=lambda f:json.load(open(H+f))
d=json.load(open(sys.argv[1]));T=json.load(open(sys.argv[2]))['troncons'];s=d['sim'];Q=set(L('ordre.json')[9])
S_,I,F,O=L('stats_e.json'),L('ind_e.json'),L('tir_e.json'),L('loc_e.json')
nv=s['niveaux_velo']
for n in nv['ordre']:
    for p in('off','pk'):
        for k in(2,3): nv['multiseed'][n][p][str(k+2)]=S_[n][p][str(k)]
    for c in('cibles_interne_pct','cibles_echanges_pct'): nv[c][n]=nv[c][n]+nv[c][n][2:4]
for p in('off','pk'):
    for k in(2,3): s['multiseed'][p][str(k+2)]=S_['central'][p][str(k)]
    for k in(2,3): d['ind'][p][str(k+2)]=I[p][str(k)]
    for a,b in zip(d['tirages'][p],F[p]): assert a[:2]==b[:2]; a+=b[2:4]
    for k in('local','coll'):
        for j in(2,3):
            v=[100*(r[{'pk':'peak','off':'offpeak'}[p]][j][k]/r[{'pk':'peak','off':'offpeak'}[p]][0][k]-1) for r in O]
            d['plan']['transit'][p][k].append([round(st.mean(v),1),round(st.stdev(v),1)])
# filtres et doubles sens du plan à 20 filtres, et filtres situés sur la limite communale ou au-delà
C=d['comm']
def dedans(q):
    r=False
    for a,b in zip(C,C[1:]+C[:1]):
        if (a[0]>q[0])!=(b[0]>q[0]) and q[1]<(b[1]-a[1])*(q[0]-a[0])/(b[0]-a[0])+a[1]: r=not r
    return r
pl=json.load(open(H+'plan_quartiers_69.json'))
for k in('filtres','double_sens'):
    assert len(pl[k])==len(d['plan'][k])
    for a,b in zip(pl[k],d['plan'][k]):
        assert a['rue']==b['rue']; b['e']=int(T['_'.join(map(str,sorted((a['u'],a['v']))))]['quartier'] in Q)
        if k=='filtres': b['voisin']=not dedans(b['c'])
d['plan']['quartiers']=[len(Q),len(L('ordre.json')[18]),len(L('ordre.json')[-1])]
d['plan']['rendus']=L('rend.json')
print(sum(f['e'] for f in d['plan']['filtres']),'filtres,',sum(f['e'] for f in d['plan']['double_sens']),'doubles sens,',sum(f['voisin'] for f in d['plan']['filtres']),'sur la limite, dont',sum(f['voisin'] and f['e'] for f in d['plan']['filtres']))
json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
