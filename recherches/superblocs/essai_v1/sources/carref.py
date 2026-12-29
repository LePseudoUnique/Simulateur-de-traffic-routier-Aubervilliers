import json,csv,math
d=json.load(open('sources/donnees_v71.json'));S=d['sim'];N=S['nodes'];E=S['edges'];nm=S['names']
rows=[{k.lstrip('\ufeff'):v for k,v in r.items()} for r in csv.DictReader(open('calcul/trafics_systra_57.csv',encoding='utf-8-sig'),delimiter=';')]
from collections import defaultdict
at=defaultdict(set)
for e in E:
    if e[2]&1:
        for n in (e[0],e[1]):
            for x in nm[e[14]].split(' / '): at[n].add(x)
def J(*names):
    c=[(N[n][0],N[n][1]) for n in at if all(any(q in a for a in at[n]) for q in names)]
    return (sum(a for a,b in c)/len(c),sum(b for a,b in c)/len(c),len(c)) if c else None
carr={'Victor Hugo x Felix Faure (pont de Stains)':('Avenue Victor Hugo','Boulevard Félix Faure'),
'Landy x quais du canal':('Rue du Landy','Quai Adrien Agnés'),
'Landy x Lefranc':('Rue du Landy','Quai Lucien Lefranc'),
'Crevecoeur x Pasteur':('Rue de Crèvecœur','Boulevard Pasteur'),
'Crevecoeur x Anatole France':('Rue de Crèvecœur','Boulevard Anatole France'),
'Casanova x Tillon':('Rue Danielle Casanova','Rue Charles Tillon'),
'Casanova x Raspail':('Rue Danielle Casanova','Rue Raspail'),
'Quatre-Chemins':('Avenue Jean Jaurès','Avenue de la République'),
'St-Denis x Crevecoeur':('Rue de Saint-Denis','Rue de Crèvecœur'),
'Mairie Rep x VH':('Avenue de la République','Avenue Victor Hugo'),
'Mairie Rep x Roosevelt':('Avenue de la République','Avenue du Président Roosevelt'),
'Mairie A.France x Roosevelt':('Boulevard Anatole France','Avenue du Président Roosevelt'),
'Karman x Republique':('Rue André Karman','Avenue de la République'),
'FF x Republique':('Boulevard Félix Faure','Avenue de la République'),
'Casanova x Jaures':('Rue Danielle Casanova','Avenue Jean Jaurès')}
for k,q in carr.items():
    c=J(*q);print('\n##',k,c)
    if not c: continue
    for r in rows:
        la,lo,az=float(r['lat']),float(r['lon']),float(r['az']);dx,dy=(c[1]-lo)*73100,(c[0]-la)*111195;D=math.hypot(dx,dy)
        if D>650: continue
        z=abs((math.degrees(math.atan2(dx,dy))-az+180)%360-180)
        print(f"  {r['rue'][:34]:34} {'ENTRE' if z<60 else 'sort ' if z>120 else '  ?  '} {D:4.0f}m az{az:.0f} matin {r['hpm']} soir {r['hps']}")
