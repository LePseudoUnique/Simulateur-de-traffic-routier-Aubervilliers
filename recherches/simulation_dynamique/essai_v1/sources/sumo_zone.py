"""Même zone, mêmes itinéraires, mêmes feux, simulés voiture par voiture avec SUMO.
usage : sumo_zone.py reseau | sumo_zone.py simuler cas graine [zone.json] [suffixe]"""
import json,sys,os,subprocess,random,math,collections
import xml.etree.ElementTree as ET
D=os.path.dirname(os.path.abspath(__file__))
TAU=float(os.environ.get("TAU","1.0"))
VT=f'<vType id="v" length="4.5" minGap="2.0" tau="{TAU}" sigma="0.5" speedFactor="normc(1,0.08,0.8,1.2)"/>'
def lire(z='zone.json'): return json.load(open(f'{D}/{z}'))
def ecr(p,s): open(p,'w').write(s)
def reseau(Z,R):
    os.makedirs(R,exist_ok=True)
    n={a['uo'] for a in Z['aretes']}|{a['vo'] for a in Z['aretes']};feu={'970','398'}|{str(a['vo']) for a in Z['aretes'] if a['i'] in Z.get('bouchon',[])}
    ecr(f'{R}/z.nod.xml','<nodes>'+''.join(f'<node id="{i}" x="{Z["xy"][str(i)][0]}" y="{Z["xy"][str(i)][1]}" type="{"traffic_light" if i in(393,394,655) or str(i) in feu else "priority"}"/>' for i in sorted(n|{393,394,655}))+''.join(f'<node id="fin{a["i"]}" x="{Z["xy"][str(a["vo"])][0]-90}" y="{Z["xy"][str(a["vo"])][1]-120}"/>' for a in Z['aretes'] if a['i'] in Z.get('bouchon',[]))+'<join nodes="393 394 655"/></nodes>')
    bou=Z.get('bouchon',[]);AA={a['i']:a for a in Z['aretes']}
    interne=[('i1',393,394),('i2',394,393),('i3',393,655),('i4',655,393)]
    ecr(f'{R}/z.edg.xml','<edges>'+''.join(f'<edge id="{a["i"]}" from="{a["uo"]}" to="{a["vo"]}" numLanes="{a["voies"]}" speed="{a["kmh"]/3.6:.2f}" priority="{a["rang"]}" length="{max(a["long"],13):.1f}"/>' for a in Z['aretes'])+''.join(f'<edge id="{i}" from="{u}" to="{v}" numLanes="1" speed="8.33" priority="3"/>' for i,u,v in interne)+''.join(f'<edge id="9{b}" from="{AA[b]["vo"]}" to="fin{b}" numLanes="1" speed="8.33" priority="3"/>' for b in bou)+'</edges>')
    ecr(f'{R}/z.con.xml','<connections><connection from="744" to="1903" fromLane="0" toLane="0"/><connection from="744" to="1904" fromLane="1" toLane="0"/></connections>')
    r=subprocess.run(['netconvert','-n',f'{R}/z.nod.xml','-e',f'{R}/z.edg.xml','-x',f'{R}/z.con.xml','-o',f'{R}/z.net.xml','--no-turnarounds','true','--default.junctions.radius','8'],capture_output=True,text=True);print(r.stdout[-300:],r.stderr[-1500:])
def programmes(Z,net,out):
    t=ET.parse(net).getroot();C=collections.defaultdict(dict)
    for c in t.findall('connection'):
        if c.get('tl'): C[c.get('tl')][int(c.get('linkIndex'))]=(int(c.get('from')),int(c.get('to')),c.get('dir'))
    s='<additional>'
    for tl,L in C.items():
        nd={a['i']:a['v'] for a in Z['aretes']}[next(x[0] for x in L.values())];f=Z['feux'][nd];s+=f'<tlLogic id="{tl}" type="static" programID="supp" offset="0">'
        for p in f['phases']:
            et=lambda v,g:''.join((g if L[i][2] in 'lL' else v) if L[i][0] in p['approches'] else 'r' for i in range(max(L)+1))
            s+=f'<phase duration="{p["vert"]}" state="{et("G","g")}"/><phase duration="3" state="{et("y","y")}"/><phase duration="{Z["perte"]-3}" state="{"r"*(max(L)+1)}"/>'
        s+='</tlLogic>'
    return s,t
def profil(creux,h,pic=(16.5,17.25,18.25,19.25)):
    if h<=pic[0] or h>=pic[3]: return creux
    if h<pic[1]: return creux+(1-creux)*(h-pic[0])/(pic[1]-pic[0])
    return 1 if h<=pic[2] else 1-(1-creux)*(h-pic[2])/(pic[3]-pic[2])
def simuler(cas,g,z='zone.json',suf='',R=None):
    Z=lire(z);R=os.path.abspath(R or f'{D}/sumo');O=f'{R}/{cas}{suf}_{g}';s,t=programmes(Z,f'{R}/z.net.xml',O)
    for a in Z['aretes']:
        for l in range(a['voies']): s+=f'<laneAreaDetector id="{a["i"]}_{l}" lane="{a["i"]}_{l}" period="300" file="{O}.e2.xml" friendlyPos="true"/>'
    ecr(f'{O}.add.xml',s+f'</additional>')
    rnd=random.Random(1000+g);V=[]
    for it in Z['itineraires']:
        q=it['q'][cas]
        for b in range(54):
            lam=q*profil(Z['creux'],15.5+(b+.5)/12)/12;x=0
            while lam>0:
                x+=rnd.expovariate(lam)
                if x>=1: break
                V.append(((b+x)*300,it['ch']+([int(f"9{it['ch'][-1]}")] if it['ch'][-1] in Z.get('bouchon',[]) else [])))
    V.sort(key=lambda v:v[0])
    ecr(f'{O}.rou.xml','<routes>'+VT+''.join(f'<vehicle id="{i}" type="v" depart="{d:.1f}" departSpeed="max" departLane="best"><route edges="{" ".join(map(str,c))}"/></vehicle>' for i,(d,c) in enumerate(V))+'</routes>')
    r=subprocess.run(['sumo','-n',f'{R}/z.net.xml','-r',f'{O}.rou.xml','-a',f'{O}.add.xml','--end','16200','--seed',str(g),'--time-to-teleport','-1','--ignore-junction-blocker','20','--vehroute-output',f'{O}.veh.xml','--vehroute-output.exit-times','true','--vehroute-output.write-unfinished','true','--no-step-log','true','--duration-log.statistics','true'],capture_output=True,text=True)
    # résumé
    A={a['i']:a for a in Z['aretes']};N=54;E={i:dict(file=[0]*N,filemax=[0]*N,sd=[0]*N,nd=[0]*N,sorties=[0]*N) for i in A}
    for x in ET.parse(f'{O}.e2.xml').getroot():
        i=int(x.get('id').split('_')[0]);b=int(float(x.get('begin'))//300);E[i]['file'][b]=max(E[i]['file'][b],float(x.get('meanMaxJamLengthInMeters')));E[i]['filemax'][b]=max(E[i]['filemax'][b],float(x.get('maxJamLengthInMeters')))
    for v in ET.parse(f'{O}.veh.xml').getroot().findall('vehicle'):
        r0=v.find('route')
        if r0 is None: r0=v.find('routeDistribution').findall('route')[-1]
        t0=float(v.get('depart'))
        for e,x in zip(r0.get('edges').split(),(r0.get('exitTimes') or '').split()):
            x=float(x)
            if x<0 or int(e) not in E: break
            b=int(t0//300);E[int(e)]['sd'][b]+=x-t0;E[int(e)]['nd'][b]+=1;bs=min(N-1,int(x//300));E[int(e)]['sorties'][bs]+=12;t0=x
    json.dump({'debut':15.5,'tranche':300,'log':r.stdout[-900:]+r.stderr[-300:],'rues':{i:dict(file=e['file'],filemax=e['filemax'],sorties=e['sorties'],duree=[a/b if b else None for a,b in zip(e['sd'],e['nd'])]) for i,e in E.items()}},open(f'{O}.json','w'))
    for x in('e2.xml','veh.xml','rou.xml'): os.remove(f'{O}.{x}')
    return r
if __name__=='__main__':
    if sys.argv[1]=='reseau': reseau(lire(*sys.argv[2:3]),sys.argv[3] if len(sys.argv)>3 else f'{D}/sumo')
    else:
        r=simuler(sys.argv[2],int(sys.argv[3]),*sys.argv[4:]);print(r.stdout[-900:],r.stderr[-900:])
