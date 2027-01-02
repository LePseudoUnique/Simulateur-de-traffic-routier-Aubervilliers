# indices de brins de la page -> tronçons orientés (nœuds OpenStreetMap). usage : fichier.py donnees.json f.json sortie.json
import json,sys,pickle
d=json.load(open(sys.argv[1]));S=d['sim'];G=pickle.load(open('P/calcul/cache_reseau_aubervilliers_v6.pkl','rb'))['G'];f=json.load(open(sys.argv[2]))
xy=lambda n:(round(float(G.nodes[n]['y']),6),round(float(G.nodes[n]['x']),6))
ix={}
for n in G.nodes:ix.setdefault(xy(n),[]).append(n)
print('nœuds superposés',sum(len(v)>1 for v in ix.values()));out={};rate=0
for i,v in f.items():
    e=S['edges'][int(i)];A,B=(ix.get(tuple(S['nodes'][k][:2])) for k in e[:2])
    if not A or not B:rate+=1;continue
    out[f'{A[0]}_{B[0]}']=v
print('non retrouvés',rate)
json.dump(dict(source="Horaires théoriques des bus, Île-de-France Mobilités (GTFS du 25/12/2026), mardi 12 janvier 2027",parametres=dict(file_kappa_axe=.8,file_kappa_locale=1.0,file_perte_max=.8,file_m_par_voiture=6.5,file_x_max=3.0,file_retard_max_s=600.0,file_periode_h=1.0),troncons=out),open(sys.argv[3],'w'),ensure_ascii=False,indent=0);print(len(f),len(out))
