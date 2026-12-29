"""Table des aménagements rue par rue. usage : plan_par_rue.py donnees_v73.json sortie.csv
Sens uniques et filtres sont lus dans les données de la page."""
import csv,json,math,sys
d=json.load(open(sys.argv[1]));S=d['sim'];E=S['edges'];N=S['nodes'];nm=S['names'];C=d['comm']
P=d['plan'];PG,PL='plan_%d_filtres'%len(P['filtres']),'plan_%d_filtres'%sum(f['e'] for f in P['filtres']);on=lambda b:'oui' if b else 'non';SU=set(d.get('subst') or [])
def dedans(q):
    r=False
    for a,b in zip(C,C[1:]+C[:1]):
        if (a[0]>q[0])!=(b[0]>q[0]) and q[1]<(b[1]-a[1])*(q[0]-a[0])/(b[0]-a[0])+a[1]: r=not r
    return r
def cote(k,rue): # rues qui croisent au carrefour k
    s=sorted({nm[e[14]] for e in E if k in e[:2]}-{rue,'',None}); return ' / '.join(s)
ferme=[i for i,e in enumerate(E) if e[2]&1 and not e[2]&2]; ouvre={(E[i][0],E[i][1]) for i,e in enumerate(E) if not e[2]&1 and e[2]&2}
R=[]
for i in ferme:
    v,u=E[i][:2] # sens gardé : u -> v
    a,b=N[u],N[v];dx=(b[1]-a[1])*math.cos(math.radians(48.91));dy=b[0]-a[0]
    cap=['nord','nord-est','est','sud-est','sud','sud-ouest','ouest','nord-ouest'][round(math.degrees(math.atan2(dx,dy))/45)%8];rue=nm[E[i][14]];m=[round((a[k]+b[k])/2,5) for k in(0,1)]
    R.append({'intervention':'sens unique inversé' if (u,v) in ouvre else 'mise en sens unique','rue':rue,'plan_sens_uniques':'oui',PG:'non',PL:'non','sens_de_circulation':'vers le '+cap if cap[0] in'ns' else "vers l'"+cap,'depuis':cote(u,rue),'vers':cote(v,rue),'lignes_de_bus':'','itineraire_substitution_departement':on(rue in SU),'limite_communale_a_verifier':'non' if dedans(m) else 'oui','latitude':m[0],'longitude':m[1]})
assert sum(r['intervention']=='sens unique inversé' for r in R)==len(ouvre)
R.sort(key=lambda r:r['rue'])
for k,n in(('filtres','filtre modal'),('double_sens','passage à double sens')):
    for f in sorted(P[k],key=lambda f:f['rue']):
        m=f['c'] if k=='filtres' else f['c'][len(f['c'])//2]
        R.append({**dict.fromkeys(R[0],''),'intervention':n,'rue':f['rue'],'plan_sens_uniques':'non',PG:'oui',PL:on(f['e']),'lignes_de_bus':', '.join(f.get('bus') or []),'itineraire_substitution_departement':on(f['rue'] in SU),'limite_communale_a_verifier':on(f.get('voisin') if k=='filtres' else not dedans(m)),'latitude':m[0],'longitude':m[1]})
with open(sys.argv[2],'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,list(R[0]),delimiter=';');w.writeheader();w.writerows(R)
print(len(ferme),'tronçons',len({r['rue'] for r in R if r['plan_sens_uniques']=='oui'}),'rues')
