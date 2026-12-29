"""Ajoute les tronçons dont le retard est réglé sur un bus. usage : donnees70.py donnees.json troncons_bus.json sortie.json"""
import json,sys
d=json.load(open(sys.argv[1]));t=set(json.load(open(sys.argv[2]))['troncons'])
d['bouchonsMesures']=[i for i,c in enumerate(d['cat']) if c['id'] in t];assert len(d['bouchonsMesures'])>.95*len(t)
d['guide']=d['guide'].replace('v69','v70')
d.pop('planRep',None);d.pop('etudePlan',None)   # remplacés par le calcul en direct (optim.js)
json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
