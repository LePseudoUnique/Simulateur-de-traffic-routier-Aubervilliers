"""Écrit les variantes d'hypothèses testées par les deux outils (zone_<nom>.json)."""
import json,copy
Z=json.load(open('zone.json'));q=lambda z,i,c:sum(r['q'][c] for r in z['itineraires'] if i in r['ch'])
def ecr(n,z): json.dump(z,open(f'zone_{n}.json','w'),ensure_ascii=False)
def E(z): return z['feux']['E']['phases']
z=copy.deepcopy(Z);E(z)[2]['vert']=6;E(z)[1]['vert']+=4;ecr('vert6',z)
z=copy.deepcopy(Z);z['feux']['E']['cycle']=120
for p,v in zip(E(z),(34,58,13)): p['vert']=v
ecr('cycle120',z)
z=copy.deepcopy(Z)                      # deux fois plus de voitures rue Sadi Carnot (aucun comptage n'y existe)
for r in z['itineraires']:
    if 3084 in r['ch']:
        for c in r['q']: r['q'][c]*=1.5
ecr('sadi150',z)
for n,part in(('aval75',.75),('aval50',.5)):   # l'avenue Victor Hugo bouche plus loin, vers la porte d'Aubervilliers
    z=copy.deepcopy(Z);g=round(80*part*q(z,745,'soir')/z['sat']);z['feux']['869']=dict(cycle=80,phases=[dict(nom='passe',approches=[745],vert=g),dict(nom='bloqué',approches=[],vert=80-2*z['perte']-g)]);z['bouchon']=[745];print(n,'vert',g,'/80 soit',round(g*20),'véh/h pour',round(q(z,745,'soir')),'demandés');ecr(n,z)
