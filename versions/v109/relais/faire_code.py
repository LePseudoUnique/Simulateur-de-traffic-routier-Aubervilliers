"""Écrit Code.gs, à coller dans Apps Script. Après un changement de lignes ou d'arrêts : modifier modele.gs, temps.js ou paires.json puis relancer."""
import json,os,re
d=os.path.dirname(os.path.abspath(__file__))+'/'
L=json.load(open(d+'lignes.json'));P=json.load(open(d+'paires.json'));A=json.load(open(d+'arrets.json'))
t=open(d+'temps.js',encoding='utf8').read().replace('export function','function')
m=open(d+'modele.gs',encoding='utf8').read()
bloc=lambda P:'{\n'+',\n'.join(f'  {json.dumps(k)}: {json.dumps(P[k],separators=(",",":"))}' for k in L)+'\n}'
c=m.replace('__LIGNES__',json.dumps(L)).replace('__TEMPS__',t).replace('__PAIRES__',bloc(P)).replace('__ARRETS__',bloc(A))
open(d+'Code.gs','w',encoding='utf8').write(c);print(len(c),'caractères')
