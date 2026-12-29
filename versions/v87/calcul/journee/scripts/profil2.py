import json
S=json.load(open('out/paris_sites.json'));peri=lambda l:l.startswith(('PE_','PI_','A1'))
# l'horodatage de Paris est la FIN de l'heure : la valeur « 8 » compte 7 h - 8 h
vu=set();U=[]
for s in S:
    if peri(s['nom']) : continue
    k=tuple(s['q'])
    if k in vu: continue
    vu.add(k);U.append(s)
H=list(range(24));dec=lambda q:[q[(h+1)%24] for h in H]   # indice h = heure h à h+1
def prof(L,pond=True):
    z=[0]*24
    for s in L:
        q=dec(s['q']);t=sum(q)
        for h in H: z[h]+=q[h]/(1 if pond else t)
    r=sum(z[h] for h in(7,8,17,18))/4;return [x/r for x in z]
for D in(700,1000,1500,3000):
    L=[s for s in U if s['d']<D];
    for p in(True,False): print(D,len(L),'pondéré' if p else 'égal   ',' '.join(f'{x:.2f}' for x in prof(L,p)[5:23]),'| part jour à la pointe',round(sum(prof(L,p)[h] for h in(7,8,17,18))/4/sum(prof(L,p)),4))
P=[s for s in S if peri(s['nom']) and s['d']<700];print('périph',len(P),' '.join(f'{x:.2f}' for x in prof(P)[5:23]))
print('heures            ',' '.join(f'{h:4d}' for h in range(5,23)))
for s in U:
    if s['d']<1000: print(s['d'],s['nom'][:26],round(sum(s['q'])))
