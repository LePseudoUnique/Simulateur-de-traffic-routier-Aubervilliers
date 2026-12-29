"""Compare le contrôle des filtres de la page (JS) à la fonction d'origine (plan_quartiers_61.verifier) sur le même réseau."""
import sys,json,networkx as nx
sys.path.insert(0,sys.argv[1]); import plan_quartiers_61 as pq
s=json.load(open(sys.argv[2]))['sim'];E=s['edges'];a=s['plan']['a'];N=s['nodes']
pr=lambda u,v:(min(u,v),max(u,v));coeur={pr(e[0],e[1]) for e in E if N[e[0]][2] or N[e[1]][2]}
ko=0
for x in json.load(open(sys.argv[3])):
    G=nx.MultiDiGraph()
    for i in x['open']:
        e=E[i];nm=s['names'][e[14]] if e[14]>=0 else '';G.add_edge(e[0],e[1],highway='primary' if a[i] else 'residential',name=[n for n in nm.split(' / ') if n and n!='(sans nom)'] or None)
    n=len(pq.verifier(G,coeur));ko+=n!=x['js'];print(x['sc'],x['r'],x['k'],x['n'],'js',x['js'],'python',n,'' if n==x['js'] else '<<<')
print('écarts',ko)
