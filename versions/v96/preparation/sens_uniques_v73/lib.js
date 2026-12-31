const fs=require('fs'),{Worker,isMainThread,parentPort,workerData}=require('worker_threads');
const ET=require('../P/sources/etats.js'),SIT=process.env.SIT||'aujourdhui',D=()=>{const d=JSON.parse(fs.readFileSync(__dirname+'/d.json'));if(process.env.SANS)d.sim.plan.hors=[...d.sim.plan.hors,...process.env.SANS.split('|')];d.sim=ET.sim(d.sim,d.sim.situations[SIT]);return d};
function mot(t){const d=D(),S=d.sim;S.params.bpr_iters=+(process.env.IT||50);if(t>=100){const f=JSON.parse(fs.readFileSync(__dirname+'/fond2.json'));S.edges.forEach((e,i)=>{if(f[i]){e[17]=f[i][0];e[18]=f[i][1]}});t-=100}if(t!=null){const o=JSON.parse(fs.readFileSync((process.env.TIR||__dirname+'/../tir73')+'/od_'+t+'.json'));S.od=o.od;S.params.transit_equiv_units=+(+o.units).toFixed(4)}const M=new Function(fs.readFileSync(__dirname+'/../P/sources/moteur_v73.js','utf8')+';return createTrafficEngine')()(S,d.cat.length);M.S=S;M.n=d.cat.length;return M}
const C0={regles:[],rep:false,l15:false,bus:true},pc=(a,b)=>100*(a/b-1);
if(!isMainThread){const M={};const get=t=>M[t]??=mot(t);let R={};
 parentPort.on('message',({id,t,b,full})=>{const m=get(t);let r;if(full){m.poserPlan(1,b);const x=m.simulate(1,full,[],false,false,false,m.S.params.wardrop_mode,'central'),e=x.ev,z=x.refS0;r=[pc(e.vkmTrQuartiers,z.vkmTrQuartiers),pc(e.times[3],z.times[3]),pc(e.vehCommuneH,z.vehCommuneH),pc(e.times[1],z.times[1]),pc(e.times[0],z.times[0])]}
  else{const z=R[t]??=m.evalPlan([],C0),e=m.evalPlan(b,C0);r=[pc(e.q,z.q),pc(e.t,z.t),pc(e.v,z.v)];const w={},E=m.S.edges;e.tr.forEach((x,i)=>{if(x>0&&(m.S.plan.t[i]||E[i][11]&4096)){const n=m.S.names[E[i][14]];w[n]=(w[n]||0)+x*E[i][4]}});r.w=w;var W=w}parentPort.postMessage({id,r,w:full?0:W})})}
function pool(n=4){const W=Array.from({length:n},()=>new Worker(__filename)),att=new Map(),F=W.map(()=>[]),busy=W.map(()=>0);let id=0;
 // un tirage reste sur un fil fixe si possible (mémoire), sinon partage
 const file=[];const go=i=>{if(busy[i])return;const j=file.shift();if(!j)return;busy[i]=1;W[i].postMessage(j)};
 W.forEach((w,i)=>{w.on('message',({id,r,w})=>{busy[i]=0;r.w=w;att.get(id)(r);att.delete(id);go(i)});w.on('error',e=>{throw e})});
 const un=(t,b,full)=>new Promise(ok=>{const k=id++;att.set(k,ok);file.push({id:k,t,b,full});W.forEach((_,i)=>go(i))});
 return{un,ev:async(b,T,full)=>{const r=await Promise.all(T.map(t=>un(t,b,full)));return{r,w:r.map(x=>x.w),m:r[0].map((_,k)=>r.reduce((s,x)=>s+x[k],0)/r.length)}},fin:()=>W.forEach(w=>w.terminate())}}
module.exports={mot,pool,pc,D};
