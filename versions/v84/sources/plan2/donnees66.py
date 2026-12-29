"""Repère dans le plan à 58 filtres ceux du plan léger. usage : donnees66.py donnees.json quartiers.json sortie.json"""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__))+'/';L=lambda f:json.load(open(H+f))
d=json.load(open(sys.argv[1]));T=json.load(open(sys.argv[2]))['troncons'];K=L('etapes.json');Q=set(L('ordre.json')[K['leger']])
# filtres et doubles sens du plan à 20 filtres, et filtres situés sur la limite communale ou au-delà
C=d['comm']
def dedans(q):
    r=False
    for a,b in zip(C,C[1:]+C[:1]):
        if (a[0]>q[0])!=(b[0]>q[0]) and q[1]<(b[1]-a[1])*(q[0]-a[0])/(b[0]-a[0])+a[1]: r=not r
    return r
pl=json.load(open(H+'plan_quartiers_73.json'))
for k in('filtres','double_sens'):
    assert len(pl[k])==len(d['plan'][k])
    for a,b in zip(pl[k],d['plan'][k]):
        assert a['rue']==b['rue']; b['e']=int(T['_'.join(map(str,sorted((a['u'],a['v']))))]['quartier'] in Q)
        if k=='filtres': b['voisin']=not dedans(b['c'])
d['plan']['quartiers']=[len(Q),len(L('ordre.json')[K['fort']]),len(L('ordre.json')[-1])]
d['plan']['rendus']=L('rend.json')
print(sum(f['e'] for f in d['plan']['filtres']),'filtres,',sum(f['e'] for f in d['plan']['double_sens']),'doubles sens,',sum(f['voisin'] for f in d['plan']['filtres']),'sur la limite, dont',sum(f['voisin'] and f['e'] for f in d['plan']['filtres']))
json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
