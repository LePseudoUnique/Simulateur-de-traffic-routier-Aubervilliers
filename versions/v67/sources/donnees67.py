"""Ajoute les voitures des ménages par quartier. usage : donnees67.py donnees_v66.json quartiers_67.json sortie.json"""
import json,sys
from shapely.geometry import Polygon
d=json.load(open(sys.argv[1]));q=json.load(open(sys.argv[2]));o=[]
for x in q['iris']:
    p=max((Polygon(c) for c in x['contour']),key=lambda p:p.area);c=p.centroid if p.contains(p.centroid) else p.representative_point()
    o.append(dict(nom=x['nom'],pop=x['pop'],menages=x['menages'],voitures=round(x['voitures']),taux=round(100*x['motorises']/x['menages']) if x['menages'] else 0,emplois=round(x['emplois'],-1),f={'1':'ok','2':'mid','3':'ko'}[x['label']],c=[round(c.y,5),round(c.x,5)],contour=x['contour']))
d['habitants']=dict(quartiers=o,source="INSEE, recensement 2023, base logement IRIS ; emplois : Sirene, décembre 2026")
d['guide']=d['guide'].replace('v62','v67')
json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
