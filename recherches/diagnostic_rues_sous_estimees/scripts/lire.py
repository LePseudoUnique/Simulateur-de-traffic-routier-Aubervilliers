import pickle;from collections import Counter
o=pickle.load(open('/root/w/probe.pkl','rb'));print(o['keys'],o['u0'],o['u'],o['f'])
n=len(o['cib']);
C=['transit_pur','echange_sortant','echange_entrant','interne']
def tab(tf):
    r=[[0]*4 for _ in range(n)];k=[[0]*4 for _ in range(n)]
    for (c,p),dd in tf.items():
        for i,q in dd.items(): r[i][C.index(c)]+=q*o['f'];k[i][C.index(c)]+= (q>0)
    return r,k
a,ka=tab(o['tf0']);b,kb=tab(o['tf1'])
for i,(nm,ob,e) in enumerate(o['cib']):
    sat=sum(q*o['f'] for (c,p),dd in o['tf1'].items() for j,q in dd.items() if j==i and o['ws'][c][p]/o['w0'][c][p]>1.9)
    print('%-38s obs%6d | avant %6d (tr/so/en/in %s) | apres %6d (%s) couples %s au plafond %d%%'%(nm[:38],ob,sum(a[i]),'/'.join('%d'%x for x in a[i]),sum(b[i]),'/'.join('%d'%x for x in b[i]),kb[i],100*sat/max(1,sum(b[i]))))
