# -*- coding: utf-8 -*-
"""Plans de circulation par quartier (v61). Ne lit AUCUN trafic simulé : seulement le réseau, les axes et les lignes de bus.

Règle : aucun trajet par les rues locales (hors axes ouverts), empruntant au moins une rue de la commune, ne relie deux axes
différents ; tout carrefour accessible en voiture avant le reste (réseau actuel ET projet République) ; nombre d'interventions
(filtres + rues passées à double sens) minimal. Un filtre sur une rue de bus coûte 10 fois plus : il n'est posé que faute d'autre
solution, et laisse passer le bus. Une traversée laissée ouverte coûte 100 : elle n'apparaît que si la fermer est impossible.
Fonctions sans état global : `plan_quartiers(...)`, `verifier(...)`. Relancer : etude_circulation_aubervilliers_61.py --recalculer-plan"""
import collections,networkx as nx,numpy as np,time,pickle,json
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import coo_matrix
AXES={'motorway','trunk','primary','secondary','tertiary'}
lst=lambda x: list(x) if isinstance(x,(list,tuple,set)) else [x]
def est_axe(e): return bool({str(x).replace('_link','') for x in lst(e.get('highway'))}&AXES) or 'erragus' in str(e.get('name'))
C_BUS=10.0; C_OUV=100.0
def axes_par_noeud(G):
    ax=collections.defaultdict(set); un=nx.Graph()
    for u,v,e in G.edges(data=True):
        if est_axe(e):
            nm=[str(x) for x in lst(e.get('name')) if x and str(x)!='nan']
            for x in nm: ax[u].add(x);ax[v].add(x)
            if not nm: un.add_edge(u,v)
    for i,c in enumerate(nx.connected_components(un)):
        for n in c: ax[n].add('sans nom %d'%i)
    return ax
def traversees(ax,succ,H,coeur=None):
    """plus court chemin local (nb de tronçons) entre deux axes différents ; si `coeur` est donné, le chemin doit
    utiliser au moins un tronçon de cet ensemble (les traversées situées entièrement hors commune sont ignorées)."""
    pr=lambda u,v:(min(u,v),max(u,v))
    for s in H:
        if s not in ax: continue
        rate=set(); s0=(s,coeur is None); par={s0:None};q=collections.deque([s0])
        while q:
            u,c=q.popleft()
            if u!=s and u in ax: continue
            for v in succ[u]:
                w=(v,c or pr(u,v) in coeur)
                if w not in par and v!=s: par[w]=(u,c);q.append(w)
        for t,c in par:
            if c and t!=s and t in ax and not(ax[s]&ax[t]):
                ch=[t];x=par[t,c]
                while x is not None: ch.append(x[0]);x=par[x]
                ch=ch[::-1]; out=[]
                for n in ch:
                    if n in out: out=out[:out.index(n)]
                    out.append(n)
                p=list(zip(out,out[1:]))
                if coeur is None or any(pr(*a) in coeur for a in p): yield s,t,p
                else: rate.add(t)
        if rate:            # le chemin trouvé faisait un crochet : on cherche un vrai chemin simple passant par la commune
            pile=[(s,(s,))]; n=0
            while pile and rate and n<300000:
                u,ch=pile.pop(); n+=1
                for v in succ[u]:
                    if v in ch: continue
                    if v in ax:
                        if v in rate:
                            p=list(zip(ch,ch[1:]+(v,)))
                            if any(pr(*a) in coeur for a in p): rate.discard(v); yield s,v,p
                    else: pile.append((v,ch+(v,)))
def plan_quartiers(G,noeuds_commune,modifiables,coeur=None,bus=frozenset(),fermetures=((),),verbose=True,limite=900,maxit=4000,duree=2400):
    """G : réseau ouvert (MultiDiGraph). modifiables : paires de noeuds qu'on a le droit de filtrer.
    bus : paires empruntées par une ligne. fermetures : listes d'arcs (u,v) fermés, une par état du réseau à respecter.
    Rend filtres, mises à double sens, traversées restantes."""
    ax=axes_par_noeud(G); H=nx.DiGraph(); H.add_edges_from((u,v) for u,v,e in G.edges(data=True) if u!=v and not est_axe(e))
    pr=lambda u,v:(min(u,v),max(u,v))
    cand=sorted({pr(u,v) for u,v in H.edges if pr(u,v) in modifiables and not (G.has_edge(u,v) and est_axe(G[u][v][min(G[u][v])]))})
    F={p:i for i,p in enumerate(cand)}; nF=len(cand); P=lambda u,v:F.get(pr(u,v))
    rev=sorted((v,u) for u,v in H.edges if pr(u,v) in F and not G.has_edge(v,u)); Z={a:nF+i for i,a in enumerate(rev)}; n=nF+len(rev)
    cost=np.array([1+.001*((p[0] in ax)+(p[1] in ax))+C_BUS*(p in bus)+.5*(coeur is not None and p not in coeur) for p in cand]+[1.0+1.0*(pr(*a) in bus)+.5*(coeur is not None and pr(*a) not in coeur) for a in rev])
    etats=[]
    for fe in fermetures:
        fe=set(fe); ar={(u,v) for u,v in G.edges() if (u,v) not in fe and u!=v}
        M=max(nx.strongly_connected_components(nx.DiGraph(list(ar))),key=len); etats.append(([a for a in ar if a[0] in M and a[1] in M],M,set(M)))
    perdus=[len(set(noeuds_commune)-e[1]) for e in etats]
    if verbose: print('candidats',nF,'inversables',len(rev),'noeuds exigés',[len(e[2]) for e in etats],'hors réseau',perdus,flush=True)
    # Formulation compacte : x[A,n]=1 si le carrefour n est atteint depuis un axe de la classe A. Exacte pour tous les couples
    # (classe, sortie) sans traversée entièrement hors commune ; les autres couples sont traités par chemins, au fur et à mesure.
    statiques=[]; nx_=0; X={}; un=nx.Graph([(u,v) for u,v in H.edges if u not in ax and v not in ax]); un.add_nodes_from(x for x in H if x not in ax)
    comp={x:i for i,c in enumerate(nx.connected_components(un)) for x in c}
    arcs=[(u,v,F.get(pr(u,v)),None) for u,v in H.edges]+[(u,v,None,Z[u,v]) for u,v in rev]
    s0=collections.defaultdict(list)
    for u,v in H.edges:
        if coeur is not None and pr(u,v) not in coeur: s0[u].append(v)
    hors={(frozenset(ax[s]),t) for s,t,_p in traversees(ax,s0,H)}
    OFF=10**7                                      # numéros provisoires des x, replacés après les variables entières
    par_comp=collections.defaultdict(list)
    for a in arcs:
        c=comp.get(a[0],comp.get(a[1]))
        if c is not None: par_comp[c].append(a)
        elif not(ax[a[0]]&ax[a[1]]) and (frozenset(ax[a[0]]),a[1]) not in hors and (a[2] is not None or a[3] is not None):   # tronçon direct entre deux axes
            statiques.append(({a[2]:1},1,np.inf) if a[2] is not None else ({a[3]:1},-np.inf,0))
    for c,la in par_comp.items():
        for A in {frozenset(ax[u]) for u,_v,_f,_z in la if u in ax}:
            if not any(v in ax and not(ax[v]&A) and (A,v) not in hors for _u,v,_f,_z in la): continue
            xv=lambda n: X.setdefault((c,A,n),OFF+len(X))
            for u,v,fi,zi in la:
                if u in ax and frozenset(ax[u])!=A: continue
                if v in ax and ((ax[v]&A) or (A,v) in hors): continue
                r={};lo=0
                if v not in ax: r[xv(v)]=1
                if u in ax: lo+=1
                else: r[xv(u)]=-1
                if fi is not None: r[fi]=r.get(fi,0)+1
                if zi is not None: r[zi]=-1; lo-=1
                if r: statiques.append((r,lo,np.inf))
    # Accès, même principe : un flot unitaire par carrefour, depuis le réseau toujours ouvert (aller) et vers lui (retour).
    vus=set(); ntr=0
    for ar,M,REQ in etats:
        D=nx.DiGraph(); D.add_nodes_from(M); D.add_edges_from(a for a in ar if pr(*a) not in F)
        sur=max(nx.strongly_connected_components(D),key=len); W=nx.Graph(); W.add_nodes_from(M-sur)
        tous=[(u,v,F.get(pr(u,v)),None) for u,v in ar]+[(u,v,None,Z[u,v]) for u,v in rev if u in M and v in M]
        W.add_edges_from((a[0],a[1]) for a in tous if a[0] not in sur and a[1] not in sur)
        for c in nx.connected_components(W):
            la=[a for a in tous if (a[0] in c or a[1] in c) and a[0]!=a[1]]; cle=frozenset(la)
            if cle in vus: continue
            vus.add(cle)
            for nd in sorted(c & REQ):
                ntr+=1
                for entre in (True,False):
                    bal=collections.defaultdict(dict)
                    for a in la:
                        u,v=(a[0],a[1]) if entre else (a[1],a[0])
                        if v in sur or u==nd: continue
                        y=X.setdefault(('acces',ntr,entre,a),OFF+len(X)); bal[v][y]=1
                        if u in c: bal[u][y]=-1
                        if a[2] is not None: statiques.append(({y:1,a[2]:1},-np.inf,1))
                        elif a[3] is not None: statiques.append(({y:1,a[3]:-1},-np.inf,0))
                    for x,r in bal.items(): statiques.append((r,1.0,np.inf) if x==nd else (r,0.0,0.0))
    if verbose: print('carrefours dont l\'accès dépend du plan :',ntr,flush=True)
    if verbose: print('formulation compacte :',len(X),'variables,',len(statiques),'contraintes, couples traités par chemins',len(hors),flush=True)
    rows=[({Z[a]:1,F[pr(*a)]:1},-np.inf,1) for a in rev]+statiques; seen=set(); cache={}; manque={}; OP={}; ouv=set(); f=set(); z=set(); t0=time.time(); it=0
    meilleur=(np.inf,None,None); borne=0.0; cout=lambda f,z:float(sum(cost[i] for i in f)+sum(cost[i] for i in z))
    def valable(f,z):
        succ=collections.defaultdict(list)
        for u,v in H.edges:
            if P(u,v) not in f: succ[u].append(v)
        for a in rev:
            if Z[a] in z:
                if P(*a) in f: return False
                succ[a[0]].append(a[1])
        for s,t,p in traversees(ax,succ,H,coeur):
            if any(P(*a) is not None for a in p): return False
        for ar,M,REQ in etats:
            D=nx.DiGraph([a for a in ar if P(*a) not in f]+[a for a in rev if Z[a] in z and a[0] in M and a[1] in M])
            if len(REQ-max(nx.strongly_connected_components(D),key=len)): return False
        return True
    def alleger(f,z):
        for i in sorted(f,key=lambda i:-cost[i]):
            if valable(f-{i},z): f=f-{i}
        for i in sorted(z,key=lambda i:-cost[i]):
            if valable(f,z-{i}): z=z-{i}
        return f,z
    while it<maxit:
        it+=1; new=[]
        def add(c,lo):
            k=(tuple(sorted(c.items())),lo); local.append((c,lo))
            if k not in seen: seen.add(k); new.append((c,lo,np.inf))
        f_,z_=set(f),set(z); f0,z0=f,z
        for tour in range(25):          # séparation répétée sur des solutions réparées à la main : plus de contraintes par calcul
            local=[]; f,z=set(f_),set(z_); n0=len(new)
            succ=collections.defaultdict(list)
            for u,v in H.edges:
                if P(u,v) not in f: succ[u].append(v)
            for a in rev:
                if Z[a] in z: succ[a[0]].append(a[1])
            for s,t,p in traversees(ax,succ,H,coeur):
                c=collections.Counter();lo=1;ok=False
                for a in p:
                    i=P(*a)
                    if i is not None: c[i]+=1;ok=True
                    if a in Z: c[Z[a]]-=1;lo-=1
                if ok and (s,t) not in ouv: c[OP.setdefault((s,t),n+len(OP))]+=1; add(dict(c),lo)
            nt=len(new)
            for ar,M,REQ in etats:
                D=nx.DiGraph(); D.add_nodes_from(M); D.add_edges_from(a for a in ar if P(*a) not in f)
                D.add_edges_from(a for a in rev if Z[a] in z and a[0] in M and a[1] in M)
                root=min(max(nx.strongly_connected_components(D),key=len))
                for entre,R in((True,D),(False,D.reverse(copy=False))):
                    ok=nx.descendants(R,root)|{root}; todo=REQ-ok
                    if not todo: continue
                    R0=nx.DiGraph([a for a in ar]+[a for a in rev if a[0] in M and a[1] in M]) ; R0=R0 if entre else R0.reverse(copy=False); R0=R0.subgraph([x for x in R0 if x not in ok])
                    Q=nx.condensation(R); mp=Q.graph['mapping']; done=set()
                    for nd in sorted(todo):
                        if mp[nd] in done: continue
                        done.add(mp[nd]); C=set()
                        for i in nx.ancestors(Q,mp[nd])|{mp[nd]}: C|=Q.nodes[i]['members']
                        # deux coupes par carrefour isolé : la plus proche de lui, et la plus proche du reste du réseau
                        loin=(nx.ancestors(R0,nd)|{nd})-ok
                        for C_ in (C,loin):
                            c=collections.Counter();lo=1
                            tr=(lambda a:a[1] in C_ and a[0] not in C_) if entre else (lambda a:a[0] in C_ and a[1] not in C_)
                            for a in ar:
                                if tr(a): c[F[pr(*a)]]-=1;lo-=1
                            for a in rev:
                                if a[0] in M and a[1] in M and tr(a): c[Z[a]]+=1
                            add(dict(c),lo)
            if not local:                    # solution réparée valable : on l'allège, puis on la garde si elle est la meilleure
                if tour and cout(f_,z_)<meilleur[0]+3:
                    f_,z_=alleger(f_,z_)
                    if cout(f_,z_)<meilleur[0]-1e-9: meilleur=(cout(f_,z_),set(f_),set(z_))
                break
            cpt=collections.Counter(j for c,lo in local for j,x in c.items() if x>0 and j<nF)
            for c,lo in local:
                js=[j for j,x in c.items() if x>0 and j<nF]
                if js and not any(j in f_ for j in js): f_.add(min(js,key=lambda j:(cost[j]-.3*cpt[j]**.5,j)))   # ferme la traversée
                if not js or tour>4:
                    js=[j for j,x in c.items() if x<0 and j<nF and j in f_]; ks=[j for j,x in c.items() if x>0 and j>=nF and j not in z_]
                    if js and not any(x>0 and j<nF for j,x in c.items()):                                        # rétablit un accès
                        if ks: z_.add(ks[0])
                        else: f_.discard(js[0])
        f,z=f0,z0
        if not new: break
        if meilleur[0]<borne+.45 or time.time()-t0>duree: f,z=meilleur[1],meilleur[2]; break
        rows+=new; N=n+len(OP); w=np.concatenate([cost,np.full(len(OP),C_OUV)])
        w2=w.copy(); w2[list(f)+list(z)]-=.01   # à coût égal, on garde la solution précédente : convergence bien plus rapide
        # le problème se coupe en blocs indépendants (les quartiers) : chacun est résolu exactement, et gardé en mémoire
        U=nx.Graph(); U.add_nodes_from(('r',r) for r in range(len(rows))); U.add_edges_from((('r',r),j) for r,(c,_,_) in enumerate(rows) for j in c)
        ent=lambda j:j<OFF
        sol=np.zeros(N); gros=0; lent=0; ecart=0.
        for bl in nx.connected_components(U):
            R=sorted(x[1] for x in bl if isinstance(x,tuple)); js=sorted(x for x in bl if not isinstance(x,tuple)); cle=tuple(R)
            if not any(ent(j) for j in js) or all(rows[r][1]<=0 and rows[r][2]>=0 for r in R): continue
            if cle not in cache:
                ix={j:i for i,j in enumerate(js)}; I,J,V=[],[],[]
                for i,r in enumerate(R):
                    for j,x in rows[r][0].items(): I.append(i);J.append(ix[j]);V.append(x)
                res=milp(np.array([w2[j] if ent(j) else 0. for j in js]),constraints=LinearConstraint(coo_matrix((V,(I,J)),(len(R),len(js))).tocsr(),[rows[r][1] for r in R],[rows[r][2] for r in R]),integrality=np.array([1 if ent(j) else 0 for j in js]),bounds=Bounds(0,1),options=dict(time_limit=limite,mip_rel_gap=1e-4))
                assert res.x is not None,(res.status,res.message)
                cache[cle]=[j for j,x in zip(js,res.x) if x>.5 and ent(j)]; manque[cle]=max(0.,res.fun-(res.mip_dual_bound if res.mip_dual_bound is not None else 0)); lent+=res.status!=0
            ecart+=manque[cle]; sol[cache[cle]]=1; gros=max(gros,sum(map(ent,js)))
        borne=max(borne,float(w@sol)-ecart)   # minimum prouvé
        f={i for i in range(nF) if sol[i]>.5};z={i for i in range(nF,n) if sol[i]>.5};ouv={k for k,i in OP.items() if sol[i]>.5}
        if verbose: print(it,'coupes',len(new),'| filtres',len(f),'dont bus',sum(cand[i] in bus for i in f),'double sens',len(z),'ouvertes',len(ouv),'cout',round(float(w@sol),2),'meilleur valable',round(meilleur[0],2),'plus gros bloc',gros,'non prouvés',lent,round(time.time()-t0),'s',flush=True)
    return dict(filtres=[cand[i] for i in sorted(f)],double_sens=[rev[i-nF] for i in sorted(z)],ouvertes=sorted(ouv),converge=bool(valable(f,z)),borne=borne,cout=cout(f,z))
def verifier(G,coeur=None):
    """Traversées restantes dans un réseau ouvert : liste (carrefour d'entrée, carrefour de sortie, chemin). Vide = plan étanche."""
    ax=axes_par_noeud(G); H=nx.DiGraph(); H.add_edges_from((u,v) for u,v,e in G.edges(data=True) if u!=v and not est_axe(e))
    succ=collections.defaultdict(list)
    for u,v in H.edges: succ[u].append(v)
    return list(traversees(ax,succ,H,coeur))
def troncons(G,interieur,poly):
    """(coeur, modifiables) : rues de la commune ; et rues où l'on peut intervenir (mitoyennes et raccords immédiats compris)."""
    from shapely.affinity import scale
    from shapely.geometry import LineString
    pr=lambda u,v:(min(u,v),max(u,v)); m=lambda g:scale(g,73250,111320,origin=(0,0)); po=m(poly).buffer(30)
    coeur={pr(u,v) for u,v in G.edges() if u in interieur or v in interieur}; mod=set(coeur)
    for u,v,e in G.edges(data=True):
        if pr(u,v) not in mod:
            g=m(e.get('geometry') or LineString([(G.nodes[n]['x'],G.nodes[n]['y']) for n in (u,v)]))
            if g.intersection(po).length>.8*g.length: mod.add(pr(u,v))
    bord={n for u,v in coeur for n in (u,v) if n not in interieur}
    for u,v,e in G.edges(data=True):
        if not est_axe(e) and (u in bord or v in bord): mod.add(pr(u,v))
    return coeur,mod
def exporter(G,interieur,r,coeur,lignes,chemin):
    def info(a,b):
        e=next(iter((G.get_edge_data(a,b) or G.get_edge_data(b,a)).values())); nm=e.get('name')
        nm=' / '.join(map(str,lst(nm))) if nm and str(nm)!='nan' else 'voie sans nom'
        return dict(u=int(a),v=int(b),rue=nm,type=str(lst(e['highway'])[0]),longueur_m=round(float(e['length'])),lignes_bus=lignes.get('%d_%d'%(min(a,b),max(a,b)),{}).get('lignes',[]),
            touche_commune=bool(a in interieur or b in interieur),lat=round((G.nodes[a]['y']+G.nodes[b]['y'])/2,6),lon=round((G.nodes[a]['x']+G.nodes[b]['x'])/2,6))
    json.dump(dict(version='61',axes_ouverts=sorted(AXES)+['rue Ferragus'],etanche=bool(r['converge']),cout=round(r['cout'],3),borne_inferieure=round(r['borne'],3),traversees_restantes=[[int(x) for x in o] for o in r['ouvertes']],
        filtres=[info(*p) for p in r['filtres']],double_sens=[info(*a) for a in r['double_sens']],troncons_commune=[[int(x) for x in p] for p in sorted(coeur)]),open(chemin,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
def recalculer(G,interieur,poly,projet_ferme,chemin_bus,chemin_plan):
    lignes=json.load(open(chemin_bus,encoding='utf-8'))['troncons']; bus={tuple(int(x) for x in k.split('_')) for k in lignes}
    nb=collections.Counter((u,v) for u,v,_k in projet_ferme); fe=[a for a in sorted(nb) if nb[a]>=G.number_of_edges(*a)]
    coeur,mod=troncons(G,interieur,poly); r=plan_quartiers(G,interieur,mod,coeur,bus,((),fe)); exporter(G,interieur,r,coeur,lignes,chemin_plan); return r
