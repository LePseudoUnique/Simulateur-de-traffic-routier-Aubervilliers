"""Construit la page autonome de l'essai à partir de page.json et des tracés du réseau v71."""
import json,pickle,math
P=json.load(open('page.json'));Z=json.load(open('zone.json'));S=json.load(open('../v71/sources/donnees_v71.json'))['sim']['nodes']
G=pickle.load(open('../v71/calcul/cache_reseau_aubervilliers_v6.pkl','rb'))['G']
idx={}
for n,d in G.nodes(data=True): idx[(round(d['y'],6),round(d['x'],6))]=n
o=S[394];pj=lambda x,y:[round((x-o[1])*111320*math.cos(math.radians(48.908)),1),round((y-o[0])*111320,1)]
geo={(u,v):d['geometry'] for u,v,k,d in G.edges(keys=True,data=True) if 'geometry' in d};nb=0
for a,b in zip(P['aretes'],Z['aretes']):
    u,v=(idx.get((round(S[n][0],6),round(S[n][1],6))) for n in(b['uo'],b['vo']))
    g=geo.get((u,v)) or geo.get((v,u))
    pts=[pj(*c[:2]) for c in g.coords] if g is not None else [a['u'],a['v']]
    if math.dist(pts[0],a['u'])>math.dist(pts[-1],a['u']): pts=pts[::-1]
    a['g']=pts;nb+=g is not None;a.pop('u');a.pop('v')
print('tracés réels',nb,'/',len(P['aretes']))
open('essai_bouchons_v1.html','w').write(open('modele.html').read().replace('/*DONNEES*/',json.dumps(P,ensure_ascii=False,separators=(',',':'))))
