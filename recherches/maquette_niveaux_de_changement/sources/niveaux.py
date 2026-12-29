"""Niveaux de changement : niveaux.py donnees_page.json niveaux.csv niveaux_mesures.json. Écrit donnees['dose']['niveaux'].
Changer un seuil : modifier niveaux.csv, relancer ce programme puis assemble.py. repere = le mélange mesuré qui sert d'exemple (clé de niveaux_mesures.json)."""
import csv,json,statistics as s,sys
d=json.load(open(sys.argv[1]));R=json.load(open(sys.argv[3]));N=[]
for l in csv.DictReader(open(sys.argv[2],encoding='utf8'),delimiter=';'):
    m={}
    for j,k in enumerate(('q','int')):
        v=[x[j] for x in R[l['repere']]];a=s.mean(v);m[k]=[round(a,1),round(s.stdev(v),1),sum((x>0)==(a>0) for x in v)/len(v)]
    N.append({'nom':l['nom'],'texte':l['texte'],'t':float(l['trajets_max_pct']),'su':int(l['rues_max']),'q':int(l['quartiers_max']),'v':int(l['v20_max']),'m':m,'n':len(v),'pourquoi':l['pourquoi']})
assert [n['t'] for n in N]==sorted(n['t'] for n in N)
# le dernier quartier (13 filtres) allonge les trajets d'environ 40 % à lui seul : seulement dans « Affiner »
d['dose']['niveaux']=N;d['dose']['horsNiveaux']=[len(d['dose']['quartiers'])-1]
json.dump(d,open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':'));[print(n['nom'],n['m']) for n in N]
