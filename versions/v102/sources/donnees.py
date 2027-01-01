"""Ajoute les tronçons dont le retard est réglé sur un bus. usage : donnees.py donnees.json troncons_bus.json sortie.json rues_hors_plan.csv"""
import json,sys,os
d=json.load(open(sys.argv[1]));t=set(json.load(open(sys.argv[2]))['troncons'])
d['bouchonsMesures']=[i for i,c in enumerate(d['cat']) if c['id'] in t];assert len(d['bouchonsMesures'])>.95*len(t)
d.pop('guide',None)   # v82 : le guide est écrit dans page/guide.js, avec les valeurs du modèle
d.pop('planRep',None);d.pop('etudePlan',None)   # remplacés par le calcul en direct (optim.js)
# rues trop circulées selon les comptages : jamais proposées par « Actualiser »
import csv
H={r['rue'] for r in csv.DictReader(open(sys.argv[4],encoding='utf-8-sig'),delimiter=';')};n=d['sim']['names'];assert H<=set(n),H-set(n);d['sim']['plan']['hors']=sorted(H|set(d['sim']['plan']['hors']))   # et celles dont l'état dépend de la situation (etat.py)
# rues que le Département prévoit comme itinéraires de substitution : signalées sur les filtres
SU={r['rue'] for r in csv.DictReader(open(os.path.join(os.path.dirname(sys.argv[4]),'itineraires_substitution.csv'),encoding='utf-8-sig'),delimiter=';')};d['subst']=sorted(SU)
for f in d['plan']['filtres']: f['subst']=int(f['rue'] in SU)
# résultats des trois situations (situations.js) et solidité (sensibilite.js)
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'plan2/');d['sit']=json.load(open(P+'situations.json'))
for k in('ind','tirages','autresPlans','etats_bruts'): d.pop(k,None)
q=P+'sensibilite.json';d['sim'].pop('sensitivity',None)
if os.path.exists(q): d['sim']['sensitivity']=json.load(open(q))
for x in d['sc']: x['desc']=x['desc'].replace('placés quartier par quartier : aucun trajet',f"dans {json.load(open(P+'etapes.json'))['fort']} quartiers sur 23 : dans ces quartiers, aucun trajet")
for r in d['sim']['sources_registry']:
    if r['id_source']=='SRC-Q1': r['usage_modele']="Aménagements « Filtres modaux » et « Filtres et 20 km/h ». L'emplacement des filtres vient du réseau seul (v61). Le choix des quartiers traités vient du trafic simulé sur la ville d'aujourd'hui (v73)."
d['versions']=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'versions.json'),encoding='utf8'));assert d['versions'][0]['v']=='102'   # journal des versions
# plan montré à l'ouverture et textes des variantes : relus ici, sans refaire le calcul
W=json.load(open(os.path.join(os.path.dirname(sys.argv[4]),'variantes_sens_uniques.json'),encoding='utf8'));T={x['id']:x for x in W['variantes']};assert W['defaut'] in T and T.keys()=={v['id'] for v in d['variantes']['liste']},'nouvelle variante : relancer situations.sh'
d['variantes']['defaut']=W['defaut']
for v in d['variantes']['liste']: v.update({k:T[v['id']][k] for k in('nom','court','phrase','desc')})
# v75 : adresses (adresses.py) et trafic rue par rue sur 5 tirages (tirages_rues.js)
G=os.path.dirname(os.path.abspath(__file__))+'/';d['adresses']=json.load(open(G+'adresses.json',encoding='utf8'));d['ruesTirages']=json.load(open(G+'rues_tirages.json'))
assert all(set(d['sit']['sit'][k]['ms']['central'][p])<=set(d['ruesTirages']['sit'][k][p]['cas']) for k in d['ruesTirages']['sit'] for p in('pk','off')),'rues_tirages.json est plus ancien que les plans : relancer situations.sh'
d['sim']['sources_registry'].append({"id_source":"SRC-AD1","statut":"OFFICIEL_OBSERVE","statut_label":"Officiel observé","domaine":"Adresses d'Aubervilliers","source_exacte":f"Base Adresse Nationale, fichier du département 93 du {d['adresses']['date']}, https://adresse.data.gouv.fr, Licence Ouverte 2.0. Les communes voisines des sorties de ville viennent des fichiers 93 et 75.","valeurs_injectees":f"{d['adresses']['n']} adresses dans {len(d['adresses']['rues'])} rues : numéro, rue, position. Aucun nom d'habitant.","usage_modele":"« Et dans ma rue ? » et « Mon trajet ». La recherche se fait dans la page, rien n'est envoyé.","limite_et_verification":"Certaines allées et résidences ne sont pas des rues du modèle : la page prend alors la rue la plus proche et le dit."})
# v76 : niveau de trafic de chaque heure (calcul/profil_journee.csv, modifiable) et contrôle par les horaires de bus, montré seulement s'il a été fait avec ces niveaux
CA=os.path.dirname(sys.argv[4]);lit=lambda p:list(csv.DictReader(open(os.path.join(CA,p),encoding='utf-8-sig'),delimiter=';'))
HE=[{'h':int(r['heure']),'k':float(r['niveau'].replace(',','.'))} for r in lit('profil_journee.csv')];assert [x['h'] for x in HE]==list(range(HE[0]['h'],HE[-1]['h']+1)) and all(.2<=x['k']<=1.15 for x in HE),'profil_journee.csv : heures qui se suivent, niveaux entre 0,2 et 1,15'
CO=[{'h':int(r['heure']),'k':float(r['niveau']),'bus':float(r['bus_s_par_km']),'modele':float(r['modele_s_par_km'])} for r in lit('journee/controle_bus.csv')]
d['journee']={'heures':HE,'controle':CO if [(x['h'],x['k']) for x in CO]==[(x['h'],x['k']) for x in HE] else None}
d['sim']['sources_registry'].append({"id_source":"SRC-JR1","statut":"HYPOTHESE_MODELE","statut_label":"Hypothèse du modèle","domaine":"Trafic de chaque heure de la journée","source_exacte":"Comptages routiers permanents de la Ville de Paris (https://opendata.paris.fr/explore/dataset/comptages-routiers-permanents/, licence ODbL), 55 séries à moins de 3 km d'Aubervilliers, hors périphérique, mardis à jeudis du 9 novembre au 18 décembre 2026. Étude de circulation Systra : autant de trafic à l'heure de pointe du matin que du soir (écart de 1,4 %). Contrôle : horaires de bus d'Île-de-France Mobilités (GTFS) du mardi 12 janvier 2027.","valeurs_injectees":"Niveau de 6 h à 22 h, 1 = heure de pointe moyenne : "+', '.join(f"{x['h']} h {str(x['k']).replace('.',',')}" for x in HE)+'.',"usage_modele":"« La journée en accéléré ». Les résultats publiés, à l'heure de pointe et en journée, ne l'utilisent pas.","limite_et_verification":"Ce ne sont pas des comptages d'Aubervilliers. Mêmes départs et arrivées à toute heure. Le choix des points de comptage a été fait après comparaison avec les bus : le contrôle n'est donc pas tout à fait indépendant."})
# v77 : ce que la page ne lit jamais n'est plus embarqué
for k in('mcol','canal'): d.pop(k,None)
for k in('py_bench','transports'): d['sim'].pop(k,None)
for c in d['cat']:
    for k in('acc_score','tr0','tot0'): c.pop(k,None)
d['tir']['app']=d['tir']['app'][:3]   # « Actualiser » cherche sur 4 tirages : celui de la page et ces trois-là (actualiser.js)
# v78 : effet des plans heure par heure sur 5 tirages (heures_tirages.js). Ignoré s'il ne correspond plus au profil de la journée ou aux plans : la page calcule alors en direct, sur un tirage.
import statistics as st
q=os.path.join(os.path.dirname(os.path.abspath(__file__)),'heures_tirages.json')
if os.path.exists(q):
    HT=json.load(open(q));ok=HT['niveaux']==sorted({x['k'] for x in HE})
    for k,x in HT['sit'].items():
        for c,v in x['cas'].items():
            a=v.get('1');m=d['sit']['sit'][k]['ms']['central']['pk'].get(c)
            if a and m: ok=ok and abs(st.mean(100*(p[0]/r[0]-1) for p,r in zip(a,x['ref']['1']))-m['q_m'])<.02
            ok=ok and m is not None
    d['petitesRues']=HT.pop('locs')   # tronçons des petites rues (définition de situations.js)
    if ok: d['heuresTirages']=HT
    else: print("ATTENTION : heures_tirages.json ne correspond plus au profil de la journée ou aux plans, relancer heures_tirages.js")
# textes répétés d'une rue à l'autre : écrits une fois, la page les remet en place (base.js)
TX=sorted({c[k] for c in d['cat'] for k in('cat','block_label','spd_src','lanes_src','reco')});ix={t:i for i,t in enumerate(TX)};d['textes']=TX
for c in d['cat']:
    for k in('cat','block_label','spd_src','lanes_src','reco'): c[k]=ix[c[k]]
# v79 : note de fiabilité (fiabilite.js complète ensuite le champ « notes »)
d['sim']['sources_registry'].append({"id_source":"SRC-GEH","statut":"OFFICIEL_OBSERVE","statut_label":"Officiel observé","domaine":"Note de fiabilité : seuils du GEH","source_exacte":"Department for Transport (Royaume-Uni), TAG Unit M3.1, Highway assignment modelling, tableau 2 : GEH inférieur à 5 pour au moins 85 % des points, https://www.gov.uk/government/publications/tag-unit-m3-1-highway-assignment-modelling. Seuils de 5 et 10 utilisés aussi par Systra pour l'étude d'Aubervilliers (éléments de diagnostic technique). SUMO retient 5 par défaut (routeSampler, option --geh-ok).","valeurs_injectees":"Bonne sous 5, passable de 5 à 10, mauvaise à partir de 10. Trafic par heure. Totaux par jour multipliés par la part de l'heure de pointe (SRC-PTE).","usage_modele":"Note de chaque point de comptage. N'entre pas dans le calcul du trafic.","limite_et_verification":"Six comptages réels seulement."})
# v80 : part de la journée à l'heure de pointe, la même pour le réglage du modèle et pour la note
PTE=next(float(r['valeur'].replace(',','.')) for r in lit('reglages_note.csv') if r['reglage']=='part_pointe');assert abs(d['sim']['params']['local_ref_equiv_units']-98400*PTE/172.8)<.05,'part_pointe a changé : refaire le calcul Python et les tirages'
d['sim']['sources_registry'].append({"id_source":"SRC-PTE","statut":"HYPOTHESE_MODELE","statut_label":"Hypothèse du modèle","domaine":"Part de la journée à l'heure de pointe","source_exacte":"Volumes horaires de l'étude Systra (éléments de diagnostic technique, 8 h-9 h et 17 h-18 h) rapportés aux comptages journaliers du même endroit : avenue Jean Jaurès, DRIEAT 2024 (6,9 %) ; avenue de la République, Département, octobre 2022 (6,6 %). Pour comparaison, comptages permanents de la Ville de Paris à moins de 3 km, mêmes heures : 5,3 % (médiane de 55 séries).","valeurs_injectees":f"{100*PTE:.0f} % de la journée, moyenne du matin et du soir. 8,5 % sans source jusqu'à la v79.","usage_modele":"Convertit les comptages par jour en voitures par heure pour régler le modèle, et fixe le nombre de trajets des habitants et des visiteurs à l'heure de pointe.","limite_et_verification":"Deux endroits seulement, avec des volumes Systra lus sur carte à 20 % près. Aucun comptage heure par heure à Aubervilliers."})
# v81 : CO2 et accidents (climat_tirages.js, risque.py). Les tirages sont ignorés s'ils ne correspondent plus aux plans ou au profil de la journée : la page calcule alors en direct, sur un tirage.
KP=json.load(open(os.path.join(CA,'parametres_co2_accidents.json'),encoding='utf8'));RK=json.load(open(G+'risque_par_troncon.json'));RK.pop('obs')
KT=json.load(open(G+'climat_tirages.json')) if os.path.exists(G+'climat_tirages.json') else None
if KT:
    ok={float(k):v for k,v in KT['niveaux'].items()}=={k:sum(x['k']==k for x in HE) for k in {x['k'] for x in HE}} and KT['n']>1
    for k,x in d['sit']['sit'].items():
        for c,m in x['ms']['central']['pk'].items(): ok=ok and c in KT['sit'].get(k,{}) and abs(st.mean(r['q'] for r in KT['sit'][k][c])-m['q_m'])<.02
    if not ok: KT=None;print("ATTENTION : climat_tirages.json ne correspond plus aux plans ou au profil de la journée, relancer climat_tirages.js")
# v84 : contrôle des cas publiés sur 12 autres tirages (controle_tirages.js). Ignoré s'il ne correspond plus aux plans.
CT=json.load(open(G+'controle_tirages.json')) if os.path.exists(G+'controle_tirages.json') else None
if CT:
    ok=True
    for k,x in d['sit']['sit'].items():
        for p in('pk','off'):
            for c,m in x['ms']['central'][p].items():
                v=CT['sit'].get(k,{}).get(p,{}).get(c);ok=ok and v is not None and abs(st.mean(v['q'][:CT['premiers']])-m['q_m'])<.02 and abs(st.mean(v['loc'][:CT['premiers']])-x['ind'][p][c]['loc'][0])<.02
    if ok: d['controleTirages']=CT
    else: print("ATTENTION : controle_tirages.json ne correspond plus aux plans, relancer controle_tirages.js")
# v90 : bus en direct. Tronçons entre arrêts et retards habituels (bus/paires_bus.py), adresse du relais (relais.json, vide = pas de relais)
d['busDirect']=json.load(open(G+'bus/bus_direct.json'));d['relais']=json.load(open(G+'relais.json',encoding='utf8'))['adresse'].rstrip('/')
d['climat']={'parametres':KP,'risque':RK,'tirages':KT}
for i,(dom,src) in enumerate([('CO2 : consommation selon la vitesse',KP['co2']['source_consommation']),('CO2 : parc roulant',KP['co2']['source_parc']),('CO2 : facteurs par litre et par kWh',KP['co2']['source_kg']),('Accidents : lien avec le trafic',KP['accidents']['source_exposants'])]):
    d['sim']['sources_registry'].append({"id_source":f"SRC-CL{i+1}","statut":"OFFICIEL_OBSERVE" if i<3 else "HYPOTHESE_MODELE","statut_label":"Officiel observé" if i<3 else "Hypothèse du modèle","domaine":dom,"source_exacte":src,"valeurs_injectees":"calcul/parametres_co2_accidents.json","usage_modele":"Estimation du CO2 et des accidents potentiellement évités. Ne change pas le calcul du trafic.","limite_et_verification":"Estimation. Voir methode_co2_accidents.md."})
json.dump(d,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
