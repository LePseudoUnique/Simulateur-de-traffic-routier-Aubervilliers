import re,json,sys,csv,html
src,layers,valid,boundary,bg,out=sys.argv[1:7]
s=open(src,encoding='utf8').read(); D=json.JSONDecoder()
def js(name,pat=None):
    m=re.search(r'\b'+name+r'\s*=\s*',s); return D.raw_decode(s,m.end())[0]
r5=lambda pts:[[round(a,5),round(b,5)] for a,b in pts]
cat=js('CATALOG'); keep=['id','nom','cat','struct','spd0','lat','lon','block_label','n_acc','acc_score','pois','bus_lines','spd_src','lanes_src','tr0','tot0','enjeu','reco','motif']
C=[dict({k:c[k] for k in keep},coords=r5(c['coords'])) for c in cat]
L=json.load(open(layers))
strip=lambda t:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',t or ''))).strip()
def ll(c):
    if isinstance(c,dict): return [round(c['lat'],5),round(c['lng'],5)]
    return [ll(x) for x in c]
def lay(k,f=lambda x:True):
    o=[]
    for x in L[k]:
        if not f(x): continue
        t=strip(x.get('tip')) if x.get('tip')!='fn' else ''
        o.append({'t':x['t'],'c':ll(x['c']) if x['t']!='pt' else r5([x['c']])[0],'col':x.get('color'),'op':x.get('op'),'nom':(x.get('p') or {}).get('nom',''),'tip':t,'lab':strip(x.get('html'))})
    return o
sb=L['sb']; canal=[ll(x['c']) for x in sb if x.get('color')=='#0284c7' and x['t']=='line'][:1]
# comptages : volumes simulés de la simulation finale (validation), positions de l'ajustement
F={'vert':'ok','orange':'mid','rouge':'ko'}
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig'),delimiter=';'))
aj=rd(valid.replace('validation_comptages_sections','ajustement_comptages_57')); val=rd(valid); used=set(); cnt=[]
sens=lambda n:(re.search(r'\(vers ([A-Z]+)\)',n) or [None,''])[1]
for r in val:
    if 'RD20' in r['section_id']: c=[48.90939,2.38642]
    else:
        k=[i for i,a in enumerate(aj) if i not in used and round(float(a['obs']))==int(r['tmja_observe_vpj']) and a['fiabilite']==r['fiabilite'] and sens(a['nom'])==sens(r['nom_axe'])]
        assert k,r; used.add(k[0]); c=[round(float(aj[k[0]]['lat']),5),round(float(aj[k[0]]['lon']),5)]
    n=re.sub(r' \(.*','',r['nom_axe']); rue=re.sub(r' \(RD 20\)','',r['troncon_osm'])
    cnt.append({'c':c,'nom':n if rue.startswith(n) or 'RD 20' in r['troncon_osm'] else rue+' ('+n+')','sens':sens(r['nom_axe']),'rue':rue,'role':r['role'],'annee':r['annee'],'src':r['source'],'fiab':F[r['fiabilite']],'obs':int(r['tmja_observe_vpj']),'sim':int(r['equiv_journalier_simule_s0_vpj'])})
CF={'#15803d':'ok','#ea580c':'mid','#dc2626':'ko'}
cntl=[{'c':x['c'],'f':CF[x['col']]} for x in lay('cd93') if x['t']=='line']
# portes
G=[]
for g,at,f in re.findall(r"<tr class='brow_tr' data-gidx='(\d+)'([^>]*)>(.*?)</tr>",s,re.S):
    a=dict(re.findall(r"data-([\w-]+)='([^']*)'",at)); num=lambda x:float(x) if x else None
    d={'g':int(g),'ent':num(a['ent']),'sor':num(a['sor']),'rel':float(a['rel']),'nom':strip(re.search(r'<td[^>]*>(.*?)</td>',f,re.S).group(1))}
    for k,cl in(('e','b_ent'),('s','b_sor')):
        t=re.search(r"<td class='"+cl+r"'(.*?)>",f,re.S).group(1); m=re.search(r'border-left:4px solid (#\w+)',t)
        d['f'+k]=CF[m.group(1)] if m else ''
    G.append(d)
RK={'ok':0,'mid':1,'ko':2}; gp=[]
LF={'Comptage':'ok','Entre-deux':'mid','Estimation':'ko'}
for x in lay('bord'):
    if x['t']!='pt': continue
    raw=next(strip2 for strip2 in [re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',y.get('tip') or ''))).strip() for y in L['bord'] if y['t']=='pt' and r5([y['c']])[0]==x['c']])
    nom=re.split(r' (?:Entrants|Sortants) ?:',raw)[0]; o={'c':x['c'],'nom':nom,'v':[]}
    for w,v,l,src in re.findall(r'(Entrants|Sortants) ?: ~?([\d ]+?) véh/j (Comptage|Entre-deux|Estimation)[^:]*: (.*?)(?= Sortants ?:| Avec Ligne 15|$)',raw): o['v'].append([w,int(v.replace(' ','')),LF[l],src])
    assert o['v'],raw
    o['fiab']=max((v[2] for v in o['v']),key=RK.get); gp.append(o)
gl=[x for x in lay('bord') if x['t']=='line']
guide=re.search(r'<summary[^>]*>\s*Guide des options.*?</summary>\s*<div[^>]*>(.*?)</details>',s,re.S).group(1)
guide=re.sub(r'\sstyle="[^"]*"','',guide)
geo=json.load(open(boundary))[0]['geojson']
ring=geo['coordinates'][0] if geo['type']=='Polygon' else geo['coordinates'][0][0]
B=[[round(b,5),round(a,5)] for a,b in ring]
bgd=json.load(open(bg)); W=[];P=[]
def simp(g): 
    o=[]
    for q in g:
        p=[round(q['lat'],5),round(q['lon'],5)]
        if not o or abs(p[0]-o[-1][0])+abs(p[1]-o[-1][1])>6e-5: o.append(p)
    return o
def area(p): return abs(sum(p[i][0]*p[i-1][1]-p[i-1][0]*p[i][1] for i in range(len(p))))/2*111e3*73e3
for e in bgd['elements']:
    t=e['tags']; k=W if t.get('natural')=='water' else P
    gs=[e['geometry']] if e['type']=='way' else [m['geometry'] for m in e.get('members',[]) if m.get('role')=='outer' and 'geometry' in m]
    for g in gs:
        closed=g[0]==g[-1]; p=simp(g)
        if len(p)>3 and closed and area(p)>(2500 if k is W else 9000): k.append({'c':p,'n':t.get('name','') if e['type']=='way' or len(gs)==1 else ''})
bases=re.search(r'id="bord_tot_base"[^>]*>(.*?)</div>',s,re.S).group(1)
data={'sim':js('SIM_NET'),'cat':C,'acc':js('ACC'),'rues':js('RUES'),'modes':js('MODES'),'mcol':js('MCOL'),'sc':js('SC'),
 'mod':[[],lay('mod1'),lay('mod2'),lay('mod3')],'sb':[x for x in lay('sb') if x['t']!='line'],'canal':canal[0],
 'l15':[x for x in lay('l15') if x['col']!='#ffffff'],'rep':lay('rep'),'parvis':lay('parvis'),
 'cnt':cnt,'cntl':cntl,'gates':G,'gpt':gp,'glin':[x['c'] for x in gl],'gtot':strip(bases),'guide':guide,'comm':B,'water':W,'parks':P}
json.dump(data,open(out,'w'),ensure_ascii=False,separators=(',',':'))
a=s.find('  function createTrafficEngine('); b=s.find('  function startWhenMapReady(')
open('engine.js','w').write(s[a:b].rstrip())
print({k:len(json.dumps(v)) for k,v in data.items()}); print(len(G),len(gp),len(W),len(P),len(B)); print(G[:2],gp[:2],cnt[:3])
