const fs=require('fs'),D0=__dirname+'/../',W=D0+'w/';
const src=fs.readFileSync(__dirname+'/moteur.js','utf8')+';return createTrafficEngine';
const meta=fs.existsSync(__dirname+'/meta.json')?JSON.parse(fs.readFileSync(__dirname+'/meta.json')):null;
let raw;
function odFile(t){const a=[W+'tirages/od_'+t+'.json',...[1,2,3,4].map(i=>D0+'p'+i+'/od_'+t+'.json'),...[1,2,3,4].map(i=>D0+'q'+i+'/od_'+t+'.json')];return a.find(f=>fs.existsSync(f))}
function moteur(t){raw??=fs.readFileSync(W+'donnees_v60.json');const d=JSON.parse(raw),S=d.sim;
 if(t){const o=JSON.parse(fs.readFileSync(odFile(t)));o.nodes.forEach((n,i)=>{if(Math.abs(n[0]-S.nodes[i][0])+Math.abs(n[1]-S.nodes[i][1])>1e-6)throw Error('noeuds '+i)});S.od=o.od;S.params.transit_equiv_units=+o.units.toFixed(4)}
 if(meta){const E=S.edges;const bus=JSON.parse(fs.readFileSync(__dirname+'/bus.json'));S.plan={bus:E.map(e=>bus[e[0]+'_'+e[1]]||bus[e[1]+'_'+e[0]]?1:0),t:E.map(e=>{const m=(e[3]&1)&&meta.E[e[0]+'_'+e[1]];return m&&m[0]&&m[4]?1:0}),b:E.map(e=>meta.E[e[0]+'_'+e[1]]?.[2]??-1),r:E.map(e=>meta.E[e[0]+'_'+e[1]]?.[1].some(x=>x==='residential'||x==='unclassified')?1:0)}}
 const M=new Function(src)()(S,d.cat.length);M.S=S;M.d=d;return M}
const pc=(a,b)=>100*(a/b-1);
function mesure(M,sc,rep,per='peak',regles=[]){const b=M.simulate(sc,per,regles,false,rep,rep,M.S.params.wardrop_mode,undefined),e=b.ev,z=b.refS0;
 return{q:pc(e.vkmTrQuartiers,z.vkmTrQuartiers),qa:e.vkmTrQuartiers,q0:z.vkmTrQuartiers,int:pc(e.times[3],z.times[3]),vcom:pc(e.vehCommuneH,z.vehCommuneH),ti:e.times[3]}}
const st=a=>{const m=a.reduce((x,y)=>x+y,0)/a.length;return[m,Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/Math.max(1,a.length-1))]};
module.exports={moteur,mesure,meta,st,pc,odFile};
