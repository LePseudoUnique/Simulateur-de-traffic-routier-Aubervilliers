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
# comptages : une ligne par capteur + position de l'étiquette
pts=[x for x in lay('cd93') if x['t']=='pt']
rows=list(csv.DictReader(open(valid,encoding='utf-8-sig'),delimiter=';'))
assert len(pts)==len(rows),(len(pts),len(rows))
cnt=[]
for p,r in zip(pts,rows):
    assert r['nom_axe'][:12] in p['tip'],(r['nom_axe'],p['tip'])
    cnt.append({'c':p['c'],'nom':r['nom_axe'],'rue':r['troncon_osm'],'role':r['role'],'annee':r['annee'],'src':r['source'],'obs':int(r['tmja_observe_vpj']),'sim':int(r['equiv_journalier_simule_s0_vpj'])})
# portes
rowsH=re.findall(r"<tr class='brow_tr' data-gidx='(\d+)' data-ent='([\d.]+)' data-sor='([\d.]+)' data-pre='([^']*)' data-rel='([\d.-]+)'>(.*?)</tr>",s,re.S)
G=[{'g':int(a),'ent':float(b),'sor':float(c),'est':d=='~','rel':float(e),'nom':strip(re.search(r'<td[^>]*>(.*?)</td>',f,re.S).group(1))} for a,b,c,d,e,f in rowsH]
gp=[x for x in lay('bord') if x['t']=='pt']; gl=[x for x in lay('bord') if x['t']=='line']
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
 'cnt':cnt,'gates':G,'gpt':gp,'glin':[x['c'] for x in gl],'gtot':strip(bases),'guide':guide,'comm':B,'water':W,'parks':P}
json.dump(data,open(out,'w'),ensure_ascii=False,separators=(',',':'))
a=s.find('  function createTrafficEngine('); b=s.find('  function startWhenMapReady(')
open('engine.js','w').write(s[a:b].rstrip())
print({k:len(json.dumps(v)) for k,v in data.items()}); print(len(G),len(gp),len(W),len(P),len(B)); print(G[:3],gp[0]); print(data['mod'][1][0])
