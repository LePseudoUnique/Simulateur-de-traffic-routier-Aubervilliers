"""Ville entière dans SUMO, mêmes rues, itinéraires et feux. sumo_ville.py zone.json facteur graine teleport"""
import json,sys,os,subprocess,random,collections,xml.etree.ElementTree as ET
ZF,fac,g,tp=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4];Z=json.load(open(ZF));R='su';H=2
A={a['i']:a for a in Z['aretes']};n={a['uo'] for a in A.values()}|{a['vo'] for a in A.values()};ap={};phn={}
for k,f in Z['feux'].items():
    for j,p in enumerate(f['phases']):
        for i in p['approches']:
            if i in A: ap[i]=(k,j)
tl={}
for i,(k,j) in ap.items(): tl.setdefault(A[i]['vo'],k)
if not os.path.exists(R+'/v.net.xml'):
    open(R+'/v.nod.xml','w').write('<nodes>'+''.join(f'<node id="{i}" x="{Z["xy"][str(i)][0]}" y="{Z["xy"][str(i)][1]}" '+(f'type="traffic_light" tl="t{tl[i]}"' if i in tl else 'type="priority"')+'/>' for i in sorted(n))+'</nodes>')
    open(R+'/v.edg.xml','w').write('<edges>'+''.join(f'<edge id="{i}" from="{a["uo"]}" to="{a["vo"]}" numLanes="{a["voies"]}" speed="{a["kmh"]/3.6:.2f}" priority="{a["rang"]}"/>' for i,a in A.items())+'</edges>')
    r=subprocess.run(f'netconvert -n {R}/v.nod.xml -e {R}/v.edg.xml -o {R}/v.net.xml --no-turnarounds true --default.junctions.radius 6'.split(),capture_output=True,text=True);print(r.stdout[-200:],len(r.stderr.splitlines()),'avertissements')
t=ET.parse(R+'/v.net.xml').getroot();C=collections.defaultdict(dict)
for c in t.findall('connection'):
    if c.get('tl'): C[c.get('tl')][int(c.get('linkIndex'))]=(int(c.get('from')),c.get('dir'))
rnd=random.Random(g);s='<additional>'
for k,Lk in C.items():
    f=Z['feux'][k[1:]];s+=f'<tlLogic id="{k}" type="static" programID="supp" offset="{rnd.randrange(f["cycle"])}">'
    tot=0
    for j,p in enumerate(f['phases']):
        et=lambda gr,ja:''.join((('g' if Lk[i][1] in 'lL' else 'G') if gr else 'y') if ap.get(Lk[i][0],(0,-1))[1]==j and ap.get(Lk[i][0],(0,-1))[0]==k[1:] else ('g' if Lk[i][0] not in ap else 'r') for i in range(max(Lk)+1))
        s+=f'<phase duration="{p["vert"]}" state="{et(1,0)}"/><phase duration="3" state="{et(0,1)}"/>';r=''.join('g' if Lk[i][0] not in ap else 'r' for i in range(max(Lk)+1));s+=f'<phase duration="2" state="{r}"/>';tot+=p['vert']+5
    if f['cycle']-tot>0: s+=f'<phase duration="{f["cycle"]-tot}" state="{r}"/>'
    s+='</tlLogic>'
O=f'{R}/o_{os.path.basename(ZF)[:-5]}_{fac}_{g}_{tp}'
open(O+'.add.xml','w').write(s+f'<edgeData id="d" file="{os.path.basename(O)}.ed.xml" period="600"/></additional>')
V=[]
for it in Z['itineraires']:
    q=it['q'].get('peak',0)*fac;x=0
    while q>0:
        x+=rnd.expovariate(q)
        if x>=H: break
        V.append((x*3600,it['ch']))
V.sort(key=lambda v:v[0])
open(O+'.rou.xml','w').write('<routes><vType id="v" length="4.5" minGap="2" tau="1" sigma="0.5"/>'+''.join(f'<vehicle id="{i}" type="v" depart="{d:.1f}" departSpeed="max" departLane="best"><route edges="{" ".join(map(str,c))}"/></vehicle>' for i,(d,c) in enumerate(V))+'</routes>')
r=subprocess.run(['sumo','-n',R+'/v.net.xml','-r',O+'.rou.xml','-a',O+'.add.xml','--end',str(H*3600),'--seed',str(g),'--time-to-teleport',tp,'--ignore-route-errors','true','--no-step-log','true','--duration-log.statistics','true','--summary-output',O+'.sum.xml','--no-warnings','true'],capture_output=True,text=True)
S=ET.parse(O+'.sum.xml').getroot();st=[x for x in S if float(x.get('time'))%1200==0]
print('SUMO x',fac,'graine',g,'téléport',tp,'| demandées',len(V),'|',' '.join(f"{int(float(x.get('time'))/60)}min: arrivées {x.get('ended')} en route {x.get('running')} en attente {x.get('waiting')} arrêtées {x.get('halting')}" for x in st[1:]),'|',[l for l in r.stdout.splitlines() if 'Teleports' in l or 'Inserted' in l],r.stderr[-200:])
for x in('.rou.xml','.sum.xml'):os.remove(O+x)
