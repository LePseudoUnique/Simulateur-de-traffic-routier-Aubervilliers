import json
s=json.load(open('v64/sources/donnees_v63.json'))['sim'];E=s['edges'];m=json.load(open('v62/dyn/meta.json'))['E'];g=lambda e:m.get('%d_%d'%(e[0],e[1]))
K=dict(t=[int(bool(e[3]&1 and g(e) and g(e)[0] and g(e)[4])) for e in E],b=[g(e)[2] if g(e) else -1 for e in E],r=[int(bool(g(e) and {'residential','unclassified'}&set(g(e)[1]))) for e in E],bus=[int(bool(g(e) and g(e)[5])) for e in E],a=json.load(open('v64/sources/axe.json')))
json.dump(K,open('v64/sources/attributs_brins.json','w'),separators=(',',':'))
