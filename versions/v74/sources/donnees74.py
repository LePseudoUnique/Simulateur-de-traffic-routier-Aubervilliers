"""Ajoute les tronçons dont le retard est réglé sur un bus. usage : donnees74.py donnees.json troncons_bus.json sortie.json rues_hors_plan.csv"""
import json,sys,os
d=json.load(open(sys.argv[1]));t=set(json.load(open(sys.argv[2]))['troncons'])
d['bouchonsMesures']=[i for i,c in enumerate(d['cat']) if c['id'] in t];assert len(d['bouchonsMesures'])>.95*len(t)
d['guide']=d['guide'].replace('v69','v73')
d.pop('planRep',None);d.pop('etudePlan',None)   # remplacés par le calcul en direct (optim.js)
# rues trop circulées selon les comptages : jamais proposées par « Actualiser »
import csv
H={r['rue'] for r in csv.DictReader(open(sys.argv[4],encoding='utf-8-sig'),delimiter=';')};n=d['sim']['names'];assert H<=set(n),H-set(n);d['sim']['plan']['hors']=sorted(H|set(d['sim']['plan']['hors']))   # et celles dont l'état dépend de la situation (etat73.py)
# rues que le Département prévoit comme itinéraires de substitution : signalées sur les filtres
SU={r['rue'] for r in csv.DictReader(open(os.path.join(os.path.dirname(sys.argv[4]),'itineraires_substitution.csv'),encoding='utf-8-sig'),delimiter=';')};d['subst']=sorted(SU)
for f in d['plan']['filtres']: f['subst']=int(f['rue'] in SU)
# résultats des trois situations (situations74.js) et solidité (sensibilite73.js)
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'plan2/');d['sit']=json.load(open(P+'situations.json'))
for k in('ind','tirages','autresPlans','etats_bruts'): d.pop(k,None)
q=P+'sensibilite.json';d['sim'].pop('sensitivity',None)
if os.path.exists(q): d['sim']['sensitivity']=json.load(open(q))
for x in d['sc']: x['desc']=x['desc'].replace('placés quartier par quartier : aucun trajet',f"dans {json.load(open(P+'etapes.json'))['fort']} quartiers sur 23 : dans ces quartiers, aucun trajet")
for r in d['sim']['sources_registry']:
    if r['id_source']=='SRC-Q1': r['usage_modele']="Aménagements « Filtres modaux » et « Filtres et 20 km/h ». L'emplacement des filtres vient du réseau seul (v61). Le choix des quartiers traités vient du trafic simulé sur la ville d'aujourd'hui (v73)."
d['versions']=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'versions.json'),encoding='utf8'));assert d['versions'][0]['v']=='74'   # journal des versions
# plan montré à l'ouverture et textes des variantes : relus ici, sans refaire le calcul
W=json.load(open(os.path.join(os.path.dirname(sys.argv[4]),'variantes_sens_uniques.json'),encoding='utf8'));T={x['id']:x for x in W['variantes']};assert W['defaut'] in T and T.keys()=={v['id'] for v in d['variantes']['liste']},'nouvelle variante : relancer situations.sh'
d['variantes']['defaut']=W['defaut']
for v in d['variantes']['liste']: v.update({k:T[v['id']][k] for k in('nom','court','phrase','desc')})
json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
