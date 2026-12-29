"""Applique la correction aux données de la page v79 (copie de travail). usage : patch.py donnees_v64.json od_0.json fond.json sortie.json"""
import json,sys
d=json.load(open(sys.argv[1]));o=json.load(open(sys.argv[2]));F=json.load(open(sys.argv[3]));s=d['sim'];E=s['edges'];n=0
s['od']=o['od'];s['params']['transit_equiv_units']=round(o['units'],4)
ix={}
for i,e in enumerate(E): ix.setdefault((e[0],e[1]),[]).append(i)
ch=[]
for k,x in F['ed'].items():
    u,v=map(int,k.split('_'))
    for i in ix.get((u,v),[]):
        e=E[i]
        if e[11]&4096:
            r=E[ix[(v,u)][0]]
            if 'Landy' in x[8]:   # sens rétabli : le brin inverse fermé s'ouvre
                e[2]=r[2];e[3]=r[3];e[11]&=~4096;r[11]&=~1;e[15],e[16]=x[3],x[4];r[15],r[16]=x[3],x[4];ch.append(('ouvert',x[8]))
            continue
        av=list(e)
        if e[11]&1024: continue
        if 'Quai Adrien Agn' in str(x[8]) and (abs(e[15]-x[3])>1 or abs(e[16]-x[4])>1 or abs(e[5]-x[0])>.1 or bool(e[11]&4)!=bool(x[1])):
            e[5]=x[0];e[6]=min(e[6],x[0]) if e[6]<av[5] else x[0];e[8]=x[7];e[10]=1.0 if x[7]<1100 else e[10]
            e[11]=(e[11]&~4)|(4 if x[1] else 0);e[12]=x[2];e[15],e[16]=round(x[3],1),round(x[4],1);e[21]=x[5];ch.append(('attributs',x[8],av[5:17],e[5:17]))
        b=F['bg'][k];e[17],e[18]=b
        n+=1
print(n,'brins ;',len(ch),'modifiés');[print(' ',c) for c in ch[:12]]
json.dump(d,open(sys.argv[4],'w'),ensure_ascii=False,separators=(',',':'))
