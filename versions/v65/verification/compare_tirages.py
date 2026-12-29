"""Compare des tirages : cmp_tir.py dossier_ref dossier_neuf"""
import json,sys,os
def d(a,b,p=""):
    if isinstance(a,dict): return ([(p,"cles")] if list(a)!=list(b) else [])+[x for k in a if k in b for x in d(a[k],b[k],p+"/"+k)]
    if isinstance(a,list): return [(p,"long")] if len(a)!=len(b) else [x for i,(u,v) in enumerate(zip(a,b)) for x in d(u,v,p+f"[{i}]")]
    return [] if a==b else [(p,a,b)]
for f in sorted(os.listdir(sys.argv[2])):
    a,b=(open(os.path.join(sys.argv[i],f)).read() for i in (1,2))
    if a==b: print(f,"IDENTIQUE octet par octet"); continue
    r=d(json.loads(a),json.loads(b)); m=max((abs(x[1]-x[2])/max(1e-12,abs(x[1])) for x in r if len(x)==3 and isinstance(x[1],(int,float))),default=0); print(f,len(r),"écarts, max relatif",m,r[:2])
