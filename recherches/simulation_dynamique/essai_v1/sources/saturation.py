"""Débit de saturation de SUMO : une voie, un feu 40 s / 80 s, file permanente, tout droit."""
import subprocess,os,sys,xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor as T
os.makedirs('sat',exist_ok=True)
open('sat/n.xml','w').write('<nodes><node id="a" x="0" y="0"/><node id="b" x="600" y="0" type="traffic_light"/><node id="c" x="1000" y="0"/><node id="d" x="600" y="300"/></nodes>')
open('sat/e.xml','w').write('<edges><edge id="1" from="a" to="b" numLanes="1" speed="8.33"/><edge id="2" from="b" to="c" numLanes="1" speed="8.33"/><edge id="3" from="d" to="b" numLanes="1" speed="8.33"/></edges>')
subprocess.run('netconvert -n sat/n.xml -e sat/e.xml -o sat/net.xml'.split(),capture_output=True)
L=[c for c in ET.parse('sat/net.xml').getroot().findall('connection') if c.get('tl')];n=len(L);k={int(c.get('linkIndex')):c.get('from') for c in L}
et=lambda v:''.join(v if k[i]=='1' else 'r' for i in range(n))
def f(tau):
    o=f'sat/{tau}'
    open(o+'.add','w').write(f'<additional><tlLogic id="b" type="static" programID="p" offset="0"><phase duration="40" state="{et("G")}"/><phase duration="3" state="{et("y")}"/><phase duration="37" state="{"r"*n}"/></tlLogic></additional>')
    open(o+'.rou','w').write(f'<routes><vType id="v" length="4.5" minGap="2" tau="{tau}" sigma="0.5" speedFactor="normc(1,0.08,0.8,1.2)"/><flow id="f" type="v" begin="0" end="14400" vehsPerHour="1500" departSpeed="max"><route edges="1 2"/></flow></routes>')
    subprocess.run(f'sumo -n sat/net.xml -r {o}.rou -a {o}.add --end 14400 --time-to-teleport -1 --tripinfo-output {o}.trip --no-step-log true'.split(),capture_output=True)
    m=sum(1 for t in ET.parse(o+'.trip').getroot() if 3600<=float(t.get('arrival'))<14400)/3
    return tau,round(m),round(m*80/40)
with T(4) as x:
    for r in x.map(f,[1.0,1.1,1.2,1.3,1.4,1.6,1.8]): print('tau',r[0],'débit',r[1],'véh/h ; rapporté au vert affiché',r[2])
