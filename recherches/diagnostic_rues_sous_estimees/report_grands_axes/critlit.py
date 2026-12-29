import json,sys,statistics as s
for f in sys.argv[1:]:
    R=json.load(open(f));print('==',f)
    for c in R[0]['v']:
        print('--',c,'transit %.1f durée %.2f'%tuple(s.mean(r['v'][c][k] for r in R) for k in('tr','int')))
        for k in('axe','coll','loc'):
            a,p,m=[[r['v'][c][k][i] for r in R] for i in range(3)]
            print('  ',k,'avant %.0f  hausses +%.0f  baisses %.0f  net %.0f ± %.0f'%(s.mean(a),s.mean(p),s.mean(m),s.mean(p)+s.mean(m),s.stdev([x+y for x,y in zip(p,m)])))
        L=[]
        for i,(n,k,_,l) in enumerate(R[0]['rues']):
            b=s.mean(r['v'][c]['rr'][i] for r in R);d=[r['v'][c]['ra'][i]-r['v'][c]['rr'][i] for r in R];m=s.mean(d)
            if k!='axe' and m>=20 and m>=.2*b and b+m>=50 and sum(x>0 for x in d)>=4: L.append((round(m),n,k,round(b),round(b+m),l))
        L.sort(reverse=True);print('   chargées:',len(L),L)
        mx=sorted(((s.mean(r['v'][c]['ra'][i] for r in R),s.mean(r['v'][c]['rr'][i] for r in R),x[0]) for i,x in enumerate(R[0]['rues']) if x[1]=='loc'),reverse=True)[:5];print('   petites rues max',[(round(a),round(b),n) for a,b,n in mx])
