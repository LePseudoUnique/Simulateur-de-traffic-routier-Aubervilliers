const fs=require('fs'),{Worker,isMainThread,parentPort}=require('worker_threads'),R=process.env.V||__dirname+'/v72',VN=process.env.VN||'71';
const D=JSON.parse(fs.readFileSync(R+'/sources/donnees_v'+VN+'.json')),src=fs.readFileSync(R+'/sources/moteur_v'+VN+'.js','utf8');
const C0={regles:[],rep:false,l15:false,bus:true};
function mot(t){const S={...D.sim,params:{...D.sim.params}};if(t!=null){const o=JSON.parse(fs.readFileSync(R+'/tirages/od_'+t+'.json'));S.od=o.od;S.params.transit_equiv_units=+(+o.units).toFixed(4)}S.ft0=S.forbidden_turns.slice();const M=new Function(src+';return createTrafficEngine')()(S,D.cat.length);M.S=S;return M}
const M={};const pc=(a,b)=>100*(a/b-1);
function ev(t,p){const m=M[t]??=mot(t);m.S.forbidden_turns=m.S.ft0.concat(p.ban||[]);const r=m.evalPlan((p.base||[]).concat(p.b||[]),C0,p.it);return r}
const ref={};
function un(t,p){const k=t+'_'+(p.it||0)+'_'+(p.base||[]).join();const z=ref[k]??=ev(t,{it:p.it,base:p.base}),e=ev(t,p);return[pc(e.q,z.q),pc(e.t,z.t),pc(e.v,z.v)]}
if(!isMainThread)parentPort.on('message',({id,t,p})=>parentPort.postMessage({id,r:un(t,p)}));
function pool(n=4){const W=Array.from({length:n},()=>new Worker(__filename)),cb={},q=[];let id=0;const busy=W.map(()=>0);
 const go=()=>W.forEach((w,i)=>{if(busy[i]||!q.length)return;let k=q.findIndex(x=>x.t%n===i);if(k<0)k=0;const j=q.splice(k,1)[0];busy[i]=1;w.postMessage(j)});
 W.forEach((w,i)=>w.on('message',({id,r})=>{busy[i]=0;cb[id](r);delete cb[id];go()}));
 const one=(t,p)=>new Promise(ok=>{cb[++id]=ok;q.push({id,t,p});go()});
 return{ev:async(p,T)=>{const r=await Promise.all(T.map(t=>one(t,p)));return{r,m:[0,1,2].map(k=>r.reduce((s,x)=>s+x[k],0)/r.length)}},fin:()=>W.forEach(w=>w.terminate())}}
module.exports={S:()=>D.sim,D,mot,ev,un,pool,C0};
