"""Prépare le second plan de filtres. usage : plan2.py donnees.json quartiers.json ordre.json nombre_de_quartiers sortie_masques.json sortie_donnees_plan2.json
Les tronçons des quartiers non retenus reprennent leur état d'aujourd'hui dans les scénarios 2 et 3."""
import json,sys
d=json.load(open(sys.argv[1]));T=json.load(open(sys.argv[2]))['troncons'];Q=set(json.load(open(sys.argv[3]))[int(sys.argv[4])])
q=lambda c:T.get('_'.join(sorted(d['cat'][c]['id'].split('_')[:2],key=int)),{}).get('quartier') if c>=0 else None
rend=[]
for i,e in enumerate(d['sim']['edges']):
    a=q(e[13])
    if any((e[k]>>b&1)!=(e[k]&1) for k in(2,3) for b in(2,3)) and a not in Q:
        assert a is not None,i
        rend.append(i)
        for k in(2,3): e[k]=(e[k]&~12)|(12 if e[k]&1 else 0)
json.dump(rend,open(sys.argv[5],'w'));json.dump(d,open(sys.argv[6],'w'),ensure_ascii=False,separators=(',',':'));print(len(rend),'brins rendus')
