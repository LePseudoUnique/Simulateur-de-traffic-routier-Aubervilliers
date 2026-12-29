/* Usage : node choisir.js donnees.json moteur.js quartiers.json sortie.json fils etapesMax tirage1.json,... ("-" = tirage de la page) */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads');
const [,,D,E,Q,OUT,NF,MAX,TIR,FIXE]=process.argv;const tir=TIR.split(',');
if(isMainThread){(async()=>{const t0=Date.now(),W=Array.from({length:+NF},()=>new Worker(__filename,{argv:process.argv.slice(2),workerData:{}})),file=[];
 let qs;await Promise.all(W.map(k=>new Promise(ok=>k.once('message',m=>{qs=m.q;ok()}))));
 const libre=[...W],att=new Map();const go=()=>{while(libre.length&&file.length){const k=libre.pop(),j=file.shift();att.set(k,j);k.postMessage({t:j.t,q:j.q})}};
 W.forEach(k=>{k.on('message',m=>{att.get(k).ok(m);libre.push(k);go()});k.on('error',e=>{throw e})});
 const un=(q,t)=>new Promise(ok=>{file.push({q,t,ok});go()}),ev=async q=>{const r=await Promise.all(tir.map((_,t)=>un(q,t)));return{q,g:r.reduce((a,x)=>a-x.tr,0)/r.length,c:r.reduce((a,x)=>a+x.int,0)/r.length,r}};
 let out=[];
 if(FIXE){for(const q of JSON.parse(fs.readFileSync(FIXE)))out.push(await ev(q))}
 else{let cur=await ev([]);out.push(cur);let reste=[...qs];while(reste.length&&out.length<=+MAX){const c=await Promise.all(reste.map(x=>ev([...cur.q,x])));const s=x=>{const dg=x.g-cur.g,dc=x.c-cur.c;return dg>0?dg/Math.max(.1,dc):dg*Math.max(.1,dc)};c.sort((a,b)=>s(b)-s(a));cur=c[0];out.push(cur);reste=reste.filter(x=>!cur.q.includes(x));console.log(cur.q.length,'+q'+cur.q.at(-1),'transit -'+cur.g.toFixed(1),'interne +'+cur.c.toFixed(1),Math.round((Date.now()-t0)/1000)+'s');fs.writeFileSync(OUT,JSON.stringify(out))}}
 fs.writeFileSync(OUT,JSON.stringify(out));out.forEach(o=>console.log(o.q.length,'transit',(-o.g).toFixed(1),'interne',o.c.toFixed(1)));process.exit(0)})()}
else{const d=JSON.parse(fs.readFileSync(D)),S0=d.sim,T=JSON.parse(fs.readFileSync(Q)).troncons,F=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')();
 const quar=S0.edges.map(e=>{if(e[13]<0)return null;const[a,b]=d.cat[e[13]].id.split('_').map(Number);const t=T[Math.min(a,b)+'_'+Math.max(a,b)];return t?t.quartier:null});
 const orig=S0.edges.map(e=>[e[2],e[3]]),dif=new Set(),hors=[];orig.forEach((m,i)=>{if((m[0]&1)!==((m[0]>>2)&1)){if(quar[i]==null)hors.push(i);else dif.add(quar[i])}});
 if(hors.length)throw Error('interventions hors quartier '+hors.map(i=>S0.names[S0.edges[i][14]]));
 const LEN={};S0.edges.forEach(e=>{if(e[13]>=0&&(e[11]&8))LEN[e[13]]=e[4]/1000});const ods=tir.map(f=>f==='-'?{od:S0.od,units:S0.params.transit_equiv_units}:JSON.parse(fs.readFileSync(f))),ref={};
 parentPort.postMessage({q:[...dif].sort((a,b)=>a-b)});
 parentPort.on('message',({t,q})=>{const k=new Set(q);S0.edges.forEach((e,i)=>{for(const j of[0,1]){const m=orig[i][j],on=quar[i]!=null&&k.has(quar[i])?(m>>2)&1:m&1;e[2+j]=(m&~4)|(on<<2)}});
  S0.od=ods[t].od;S0.params.transit_equiv_units=+(+ods[t].units).toFixed(4);const M=F(S0,d.cat.length),b=M.simulate(2,'peak',[],false,false,false,S0.params.wardrop_mode),e=b.ev,z=b.refS0,pc=(a,b)=>100*(a/b-1);
  const cl=d.cat.map((c,i)=>{const [a,b]=c.id.split('_').map(Number),t=T[Math.min(a,b)+'_'+Math.max(a,b)];return LEN[i]==null||c.struct||!t||!t.commune?null:t.axe?'coll':'local'}),loc=x=>{const o={local:0,coll:0,locTot:0,collTot:0};cl.forEach((k,i)=>{if(!k)return;o[k]+=x.segTrFlow[i]*x.scaleMult*LEN[i];o[k==='local'?'locTot':'collTot']+=x.segFlow[i]*x.scaleMult*LEN[i]});return o};parentPort.postMessage({L0:loc(z),L1:loc(e),pr:e.partRestante,ms:b.modalShiftPct,velo:Object.fromEntries(Object.entries(e).filter(([k,v])=>typeof v==='number')),tr:z.vkmTrQuartiers>=.5?pc(e.vkmTrQuartiers,z.vkmTrQuartiers):0,int:pc(e.times[3],z.times[3]),sor:pc(e.times[1],z.times[1]),veh:pc(e.vehCommuneH,z.vehCommuneH),s0:z.times[3],s1:e.times[3],trk:[z.vkmTrQuartiers,e.vkmTrQuartiers]})})}
