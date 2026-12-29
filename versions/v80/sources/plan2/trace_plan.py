"""Tracé des filtres et doubles sens du plan pour la carte. usage : trace_plan.py plan_quartiers.json reseau.pkl plan_trace.json"""
import json,pickle,sys
from shapely.geometry import LineString
p=json.load(open(sys.argv[1]));G=pickle.load(open(sys.argv[2],'rb'))
if isinstance(G,dict): G=next(v for v in G.values() if hasattr(v,'get_edge_data'))
elif isinstance(G,(tuple,list)): G=next(v for v in G if hasattr(v,'get_edge_data'))
def geo(a,b):
    d=next(iter((G.get_edge_data(a,b) or G.get_edge_data(b,a)).values())); return d.get('geometry') or LineString([(G.nodes[n]['x'],G.nodes[n]['y']) for n in(a,b)])
def mil(a,b):
    x=geo(a,b).interpolate(.5,normalized=True);return [round(x.y,5),round(x.x,5)]
json.dump(dict(filtres=[dict(c=mil(x['u'],x['v']),rue=x['rue'],bus=x['lignes_bus'],voisin=not x['touche_commune']) for x in p['filtres']],
 double_sens=[dict(c=[[round(y,5),round(x,5)] for x,y in geo(x['v'],x['u']).coords],rue=x['rue']) for x in p['double_sens']]),open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
print(len(p['filtres']),'filtres tracés')
