"""Pose dans les données de la page ce que le projet avenue de la République demande au réseau (v84), pour l'alerte de page/projet.js.
usage : projet.py donnees_page.json projet_republique_regles.json (réécrit donnees_page.json). Lancé par construire.sh."""
import json,sys
p=sys.argv[1];d=json.load(open(p));s=d['sim'];E=s['edges'];C=d['cat'];N=s['nodes'];R=json.load(open(sys.argv[2],encoding='utf8'))
# carrefour OpenStreetMap -> numéro du modèle, comme dans etat.py
num={}
for e in E:
    if e[13]<0 or e[11]&4096: continue
    a,b=map(int,C[e[13]]['id'].split('_'));x,y=C[e[13]]['coords'][0],C[e[13]]['coords'][-1]
    D=lambda n,c:abs(N[n][0]-c[0])+abs(N[n][1]-c[1])
    u,v=(e[0],e[1]) if D(e[0],x)+D(e[1],y)<=D(e[0],y)+D(e[1],x) else (e[1],e[0])
    if D(u,x)+D(v,y)<1e-4: num.setdefault(a,u);num.setdefault(b,v)
# un tronçon n'est demandé que s'il est ouvert aujourd'hui dans ce sens, traversée rouverte
ouv={i for i,e in enumerate(E) if e[2]&1}
for f,o in s['situations']['rouverte']['act']: ouv.discard(f);ouv|={o} if o>=0 else set()
out=[]
for x in R['elements']:
    if x['troncons']=='avenue': b=[i for i,e in enumerate(E) if e[11]&128 and not e[11]&512]   # la voie gardée par le projet, hors centre piéton
    else:
        b=[]
        for t in x['troncons']:
            c=[i for i,e in enumerate(E) if e[0]==num.get(t['de']) and e[1]==num.get(t['vers']) and s['names'][e[14]]==t['rue'] and i in ouv]
            assert c,'projet_republique_regles.json : tronçon introuvable ou fermé dans ce sens, traversée rouverte : %s'%t
            b+=c
    assert set(b)<=ouv,x['id'];out.append({**{k:x[k] for k in('id','nom','porteur','source')},'brins':b})
assert out[0]['id']=='voie' and len(out[0]['brins'])>5
d['projet']['regles']=out;json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'))
print('projet République :',', '.join('%s %d'%(x['id'],len(x['brins'])) for x in out),'tronçons')
