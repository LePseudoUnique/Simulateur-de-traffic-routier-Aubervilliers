"""Ajoute les tronçons dont le retard est réglé sur un bus. usage : donnees71.py donnees.json troncons_bus.json sortie.json rues_hors_plan.csv"""
import json,sys
d=json.load(open(sys.argv[1]));t=set(json.load(open(sys.argv[2]))['troncons'])
d['bouchonsMesures']=[i for i,c in enumerate(d['cat']) if c['id'] in t];assert len(d['bouchonsMesures'])>.95*len(t)
d['guide']=d['guide'].replace('v69','v71')
d.pop('planRep',None);d.pop('etudePlan',None)   # remplacés par le calcul en direct (optim.js)
# rues trop circulées selon les comptages : jamais proposées par « Actualiser »
import csv
H={r['rue'] for r in csv.DictReader(open(sys.argv[4],encoding='utf-8-sig'),delimiter=';')};n=d['sim']['names'];assert H<=set(n),H-set(n);d['sim']['plan']['hors']=sorted(H)
json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
