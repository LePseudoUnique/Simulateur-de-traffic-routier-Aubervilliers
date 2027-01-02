"""Écrit calcul/variantes_sens_uniques.json à partir des plans d'étude (numéros de brins -> carrefours OpenStreetMap). usage : exporter_variantes.py donnees.json boucle.json elag_s6.json sortie.json"""
import json,sys
d=json.load(open(sys.argv[1]));S=d['sim'];E=S['edges'];N=S['nodes'];C=d['cat'];osm={}
for e in E:
    if e[13]<0 or e[11]&4096: continue
    a,b=map(int,C[e[13]]['id'].split('_'));p,q=C[e[13]]['coords'][0],C[e[13]]['coords'][-1];D=lambda n,c:abs(N[n][0]-c[0])+abs(N[n][1]-c[1])
    u,v=(e[0],e[1]) if D(e[0],p)+D(e[1],q)<=D(e[0],q)+D(e[1],p) else (e[1],e[0])
    if D(u,p)+D(v,q)<1e-4: osm.setdefault(u,a);osm.setdefault(v,b)
def tr(b):
    on={tuple(E[~e][:2]) for e in b if e<0};return[dict(u=osm[E[e][0]],v=osm[E[e][1]],rue=S['names'][E[e][14]],inverse=(E[e][1],E[e][0]) in on) for e in b if e>=0]
K=json.load(open(sys.argv[2]));L=[x for x in json.load(open(sys.argv[3])) if x['k']=='-Rue Trevet'][0];assert len(L['e'])==13
ban=[dict(de=osm[E[i][0]],par=osm[E[i][1]],vers=osm[E[j][1]]) for i,j in K['interdictions']]
u={(x['de'],x['par'],x['vers']):x for x in ban};ban=list(u.values());n={x['par'] for x in ban};assert len(n)==1;n=n.pop();k=[i for i,x in osm.items() if x==n][0]
br=sorted({x['de'] for x in ban}|{x['vers'] for x in ban});inter={(x['de'],x['vers']) for x in ban};liens=[[a,b] for i,a in enumerate(br) for b in br[i+1:] if (a,b) not in inter and (b,a) not in inter]
print('carrefour',N[k],'branches',br,'liens',liens)
json.dump(dict(note="Variantes du plan de sens uniques proposées dans la page. defaut : plan montré à l'ouverture (un des id). troncons : chaque ligne ferme le sens u -> v ; inverse : la rue était à sens unique, elle passe de v vers u. interdictions : on ne peut plus aller de « de » vers « vers » en passant par le carrefour « par ». Numéros : carrefours OpenStreetMap. La variante « 1 » est le plan de calcul/plan_sens_uniques_73.json.",defaut='1',variantes=[
 dict(id='1',nom='12 rues',court='12 sens uniques',phrase='on changeait des sens uniques',desc="Le plan retenu en v73. Il change le sens de la rue Henri Barbusse, prévue comme déviation par le Département."),
 dict(id='1b',nom='12 rues et la boucle André Karman',court='12 rues + boucle Karman',phrase='on changeait des sens uniques, avec la boucle Karman',desc="Les mêmes 12 rues, plus une obligation de tourner au carrefour des rues André Karman et des Écoles. Aucune rue fermée.",troncons=tr(K['brins']),interdictions=ban,boucles=[dict(carrefour=n,texte='Tourner obligatoire',liens=liens)]),
 dict(id='1c',nom='13 rues, sans rue de déviation',court='13 sens uniques',phrase='on changeait 13 sens uniques',desc="Un autre choix de rues, qui ne touche aucune déviation prévue par le Département pendant le chantier.",troncons=tr(L['b']))]),open(sys.argv[4],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
