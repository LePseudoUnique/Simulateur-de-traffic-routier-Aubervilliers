"""Plan de sens uniques : numéros de brins de la page -> nœuds OpenStreetMap. usage : exporter_plan_su.py donnees.json plan.json reseau.pkl sortie.json"""
import json,sys,pickle
S=json.load(open(sys.argv[1]))['sim'];b=json.load(open(sys.argv[2]))['b'];G=pickle.load(open(sys.argv[3],'rb'))['G'];E=S['edges'];ix={}
for n in G.nodes: ix.setdefault((round(float(G.nodes[n]['y']),6),round(float(G.nodes[n]['x']),6)),[]).append(n)
def nd(k):
    a=ix[tuple(S['nodes'][k][:2])]; assert len(a)==1; return int(a[0])
on={tuple(E[~e][:2]) for e in b if e<0};T=[]
for e in b:
    if e<0: continue
    u,v=E[e][:2]; T.append(dict(u=nd(u),v=nd(v),rue=S['names'][E[e][14]],inverse=(v,u) in on))
assert sum(t['inverse'] for t in T)==len(on)
json.dump(dict(note="v70 : chaque tronçon ferme le sens u -> v. inverse : la rue était déjà à sens unique, elle passe de v vers u.",troncons=T),open(sys.argv[4],'w'),ensure_ascii=False,indent=1);print(len(T),'tronçons,',len({t['rue'] for t in T}),'rues,',len(on),'inversés')
