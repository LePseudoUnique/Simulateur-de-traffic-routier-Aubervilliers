"""Ajoute les plans de quartier (v61) aux données. Usage : donnees61.py donnees60.json plan_trace.json bus_lignes_61.json sortie.json"""
import json,sys
d,p=[json.load(open(x,encoding='utf8')) for x in sys.argv[1:3]]; B=json.load(open(sys.argv[3],encoding='utf8'))['troncons']; d['plan']=p; n=0
if len(sys.argv)>5:   # transit par type de rue, 5 tirages (local.js)
    import statistics as st; L=json.load(open(sys.argv[5]))
    p['transit']={k:{c:[[round(st.mean(a),1),round(st.stdev(a),1)] for s in (1,2,3) for a in [[100*(r[per][s][c]/r[per][0][c]-1) for r in L]]] for c in ('local','coll')} for k,per in (('pk','peak'),('off','offpeak'))}
for c in d['cat']:
    u,v=map(int,c['id'].split('_')); b=B.get('%d_%d'%(min(u,v),max(u,v)))
    c['bus_lines']=b['lignes'] if b else []; n+=bool(b)
assert n>200,'lignes de bus absentes'
d['guide']=d['guide'].replace('v58','v61')
R=d['sim']['sources_registry']
R.append(dict(id_source='SRC-Q1',statut='HYPOTHESE_MODELE',statut_label='Hypothèse / Modèle',domaine='Plans de circulation par quartier',
 source_exacte="Règle tirée de trois guides : Walk Wheel Cycle Trust (aucun itinéraire traversant, toutes les adresses accessibles), Living Streets et London Cycling Campaign (quartier entier borné par des axes, filtres loin des axes), ministère luxembourgeois des Transports, fiche A12 (chaque poche reliée à un seul axe). Liens dans methode_et_sources.md.",
 valeurs_injectees=f"{len(p['filtres'])} filtres et {len(p['double_sens'])} rues passées à double sens.",
 usage_modele="Aménagements « Filtres modaux » et « Filtres et 20 km/h ». L'emplacement des filtres vient du réseau seul. Les quartiers retenus sont choisis d'après le trafic simulé.",
 limite_et_verification="Axes ouverts choisis d'après la catégorie OpenStreetMap. Largeurs de rue, girations des bus et des camions, livraisons et bennes non vérifiées. Un détour qui entre et ressort par le même axe reste possible."))
json.dump(d,open(sys.argv[4],'w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print('rues avec bus',n)
