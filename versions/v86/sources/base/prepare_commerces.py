"""Prépare les commerces d'Aubervilliers pour la v60 : Sirene (Insee) -> liste sans nom ni SIRET, rattachée aux rues du simulateur.
Usage : python3 prepare_commerces.py sirene.db donnees_simulateur.json sortie_dir"""
import duckdb,json,math,re,sys,collections,csv,unicodedata
db,sim,out=sys.argv[1:4]
def fam(n):
    if n in('47.11A','47.11D','47.11E','47.11F','47.19A'): return 'supermarche'
    if n[:4] in('47.1','47.2') or n in('10.13B','10.71B','10.71C','10.71D'): return 'alimentaire'
    if n in('56.10A','56.10B','56.10C','56.30Z'): return 'restauration'
    if n in('45.11Z','45.20A','45.32Z','45.40Z','47.30Z'): return 'automobile'
    if n in('47.52B','47.59A'): return 'equipement_lourd'
    if n[:2]=='47' and n[:4] not in('47.8','47.9'): return 'autre_detail'
    if n in('96.01B','96.02A','96.02B','96.04Z') or n[:4] in('95.1','95.2'): return 'services'
# Insee, Ésane 2024 : (entreprises, salariés EQTP, CA en M€). CA / (salariés + 1 exploitant par entreprise) = poids par personne.
ES={'supermarche':(40370,714706,293972),'alimentaire':(44213,97097,27283),'restauration':(239364,806927,99566),'automobile':(67496,129316,28874),
 'equipement_lourd':(25741,186447,55275),'autre_detail':(132100,430463,131450),'services':(387604,215026,28691)}
KP={k:c*1000/(e+s) for k,(e,s,c) in ES.items()}   # milliers d'euros par personne
EFF={'NN':1,None:1,'':1,'00':1,'01':1.5,'02':4,'03':7.5,'11':14.5,'12':34.5,'21':74.5,'22':149.5,'31':224.5}
c=duckdb.connect(db,read_only=True)
R=c.execute("""select naf,eff,num,tv,voie,lat,lon,an_crea from etab join geo using(siret) where nom like 'NAF%' and empl='O' and diff='O' and lat is not null order by an_crea nulls first""").fetchall()
seen={}
for i,r in enumerate(R):
    f=fam(r[0])
    if f: seen[(r[2],r[3],r[4],f) if r[2] else i]=(f,)+r        # une seule enseigne par adresse et famille : la plus récente
d=json.load(open(sim)); cat=d['cat']
TV={'AV':'AVENUE','BD':'BOULEVARD','PL':'PLACE'}
def norm(s): return re.sub(r'[^A-Z0-9]+',' ',unicodedata.normalize('NFD',s.upper()).encode('ascii','ignore').decode()).strip()
def dist(la,lo,co):
    m=1e9
    for a,b in zip(co,co[1:]):
        ax,ay,bx,by=(a[1]-lo)*73100,(a[0]-la)*111195,(b[1]-lo)*73100,(b[0]-la)*111195
        dx,dy=bx-ax,by-ay; t=max(0,min(1,-(ax*dx+ay*dy)/((dx*dx+dy*dy) or 1))); m=min(m,math.hypot(ax+t*dx,ay+t*dy))
    return m
# Partie piétonne de la rue du Moutier (OpenStreetMap, way 1343569671) : absente du réseau, donc sans trafic à comparer
PIETON=[[48.91469,2.38239],[48.9147,2.38216],[48.91481,2.38141],[48.91484,2.38117]]
nc=[norm(x['nom']) for x in cat]; S=[]; how=collections.Counter()
for f,naf,eff,num,tv,voie,la,lo,an in seen.values():
    v=norm(' '.join(x for x in(TV.get(tv,tv),voie) if x)); L=[(dist(la,lo,x['coords']),i) for i,x in enumerate(cat) if not x.get('proj')]
    same=min((x for x in L if nc[x[1]]==v),default=(1e9,-1)); near=min(L)
    if v=='RUE DU MOUTIER' and dist(la,lo,PIETON)<=min(same[0],40): seg,h=-2,'deja pieton'
    elif same[0]<=80: seg,h=same[1],'meme rue'
    elif near[0]<=35 and v not in nc: seg,h=near[1],'rue la plus proche'
    else: seg,h=-1,'hors reseau'
    how[h]+=1; S.append([round(la,5),round(lo,5),f,round(KP[f]*(EFF[eff]+1)),seg])
fams=list(ES)
json.dump({'source':'Insee, Sirene 01/12/2026 et géolocalisation 12/2026 (Licence Ouverte 2.0)','familles':fams,'commerces':[[a,b,fams.index(f),p,s] for a,b,f,p,s in S]},open(out+'/commerces_aubervilliers.json','w'),ensure_ascii=False,separators=(',',':'))
w=csv.writer(open(out+'/commerces_par_rue.csv','w',encoding='utf-8-sig',newline=''),delimiter=';');w.writerow(['rue','commerces']+fams)
g=collections.defaultdict(collections.Counter)
for s in S: g[cat[s[4]]['nom'] if s[4]>=0 else 'Rue du Moutier (partie piétonne)' if s[4]==-2 else '(hors réseau du simulateur)'][s[2]]+=1
for k,v in sorted(g.items(),key=lambda x:-sum(x[1].values())): w.writerow([k,sum(v.values())]+[v[f] for f in fams])
print(len(S),how,collections.Counter(s[2] for s in S)); print({k:round(v) for k,v in KP.items()})
t=sum(s[3] for s in S); print({f:round(100*sum(s[3] for s in S if s[2]==f)/t,1) for f in fams})
