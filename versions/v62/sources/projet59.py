"""Projet avenue de la République (étude Systra, scénario 2), sur un réseau où le centre et la rue Ferragus sont ouverts.
Le moteur ferme déjà le centre dans les deux sens : drapeau 512 (Mairie vers Ferragus) et 64 (retour), avec rep et parvis actifs.
Ici : on vérifie ces drapeaux, on écarte l'ancien brin Heurtault-Goulet, on verrouille les tronçons du projet."""
import json,sys
d=json.load(open(sys.argv[1]));S=d['sim'];E=S['edges'];nm=S['names'];C=d['cat']
by={c['id']:i for i,c in enumerate(C)}; pi,fe,av=by['256241467_256241325'],by['6798286333_256241325'],by['256241327_256241325']
fl=lambda i:sorted(e[11]&(512|64|1024) for e in E if e[13]==i)
assert fl(pi)==[64,512],fl(pi); assert len(fl(fe))==2 and fl(fe)==[0,0],fl(fe)
assert [e for e in E if e[11]&512]==[e for e in E if e[13]==pi and e[11]&512]
for e in E:
    if e[11]&1024: e[11]=(e[11]&~1024)|4096
# nom distinct : une règle « toute la rue » sur Ferragus ne doit pas couper le détour du projet
nm.append('Rue Ferragus (est)'); k=len(nm)-1; C[fe]['nom']=nm[k]
for e in E:
    if e[13]==fe: e[14]=k
C[fe]['proj']=True
for t in S.get('sources_registry',[]): pass
d['projet']={'pieton':C[pi]['coords'],'detour':[C[fe]['coords'],C[av]['coords']],'avenue':sorted({e[13] for e in E if e[13]>=0 and nm[e[14]]=='Avenue de la République'})}
d['parvis']=[]
json.dump(d,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
print('pietonne',pi,'detour',fe,'avenue',len(d['projet']['avenue']))
