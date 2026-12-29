// banc d'essai v73 : tirage t, fond régional f (0 = v73, 1 = v72), situation s
const fs=require('fs'),{Worker,isMainThread,parentPort}=require('worker_threads'),R=process.env.V73||__dirname+'/v73',ETAT=require(R+'/etats.js');
const D=JSON.parse(fs.readFileSync(R+'/donnees_v73.json')),src=fs.readFileSync(R+'/moteur_v73.js','utf8'),FR=JSON.parse(fs.readFileSync(R+'/plan2/fond_regional_v72.json'));
const C0={regles:[],rep:false,l15:false,bus:true};
function S0(s='aujourdhui'){const q=D.sim.situations[s];return ETAT.sim(D.sim,{ref:q.act,act:q.act})}
function mot(t,f=0,s='aujourdhui'){const S=S0(s);if(t!=null){const o=JSON.parse(fs.readFileSync(R+'/tirages/od_'+t+'.json'));S.od=o.od;S.params={...S.params,transit_equiv_units:+(+o.units).toFixed(4)}}
 if(f)S.edges=S.edges.map((e,i)=>{const x=e.slice();x[17]=FR[i][0];x[18]=FR[i][1];return x});S.ft0=(S.forbidden_turns||[]).slice();const M=new Function(src+';return createTrafficEngine')()(S,D.cat.length);M.S=S;return M}
const M={},pc=(a,b)=>100*(a/b-1),ref={};
function ev(t,f,s,p){const m=M[t+'_'+f+'_'+s]??=mot(t,f,s);m.S.forbidden_turns=m.S.ft0.concat(p.ban||[]);return m.evalPlan(p.b||[],C0,p.it||20)}
function un(t,f,s,p){const k=[t,f,s,p.it||20].join();const z=ref[k]??=ev(t,f,s,{it:p.it}),e=ev(t,f,s,p);return{x:[pc(e.q,z.q),pc(e.t,z.t),pc(e.v,z.v)],...(p.det?{tot:Array.from(e.tot),tot0:Array.from(z.tot)}:{})}}
if(!isMainThread)parentPort.on('message',({id,t,f,s,p})=>parentPort.postMessage({id,r:un(t,f,s,p)}));
function pool(n=4){const W=Array.from({length:n},()=>new Worker(__filename)),cb={},q=[],busy=W.map(()=>0);let id=0;
 const go=()=>W.forEach((w,i)=>{if(busy[i]||!q.length)return;let k=q.findIndex(x=>(x.t*2+x.f)%n===i);if(k<0)k=0;busy[i]=1;w.postMessage(q.splice(k,1)[0])});
 W.forEach((w,i)=>{w.on('error',e=>{throw e});w.on('message',({id,r})=>{busy[i]=0;cb[id](r);delete cb[id];go()})});
 const one=(t,f,s,p)=>new Promise(ok=>{cb[++id]=ok;q.push({id,t,f,s,p});go()});
 return{ev:async(p,T,F=[0,1],s='aujourdhui')=>{const L=T.flatMap(t=>F.map(f=>[t,f])),r=await Promise.all(L.map(([t,f])=>one(t,f,s,p)));return{L,r:r.map(a=>a.x),d:r,m:[0,1,2].map(k=>r.reduce((a,x)=>a+x.x[k],0)/r.length)}},fin:()=>W.forEach(w=>w.terminate())}}
module.exports={S0,D,mot,pool,C0,p12:()=>mot(null).planPublie()};
