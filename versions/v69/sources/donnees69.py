"""Ajoute les résultats des anciens plans (pour la comparaison à quatre plans) et la solidité du plan à 20 filtres.
usage : donnees68.py donnees.json plan2/plans_v67.json plan2/solidite_20.json sortie.json"""
import json,sys
d=json.load(open(sys.argv[1]));d['autresPlans']=json.load(open(sys.argv[2]));q=json.load(open(sys.argv[3]))
for a,b in(('2','4'),('3','5')): d['sim']['sensitivity']['by_sc'][b]=q[a]
for x in d['sc']: x['desc']=x['desc'].replace('placés quartier par quartier : aucun trajet','dans 18 quartiers sur 23 : dans ces quartiers, aucun trajet')
for r in d['sim']['sources_registry']:
    if r['id_source']=='SRC-Q1': r['usage_modele']="Aménagements « Filtres modaux » et « Filtres et 20 km/h ». L'emplacement des filtres vient du réseau seul (v61). Le choix des quartiers traités vient du trafic simulé (v69)."
d['guide']=d['guide'].replace('v68','v69')
json.dump(d,open(sys.argv[4],'w'),ensure_ascii=False,separators=(',',':'))
