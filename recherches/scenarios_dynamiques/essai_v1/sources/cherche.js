/* Recherche gloutonne d'un plan de sens uniques sur les tirages d'apprentissage. Usage : node cherche.js contexte sortie.json
   Score fixé avant de voir les résultats : transit des rues de quartier / 15 % + temps interne / 1,5 % (seuils du bilan de l'outil, v58). Plus bas = mieux. */
const {Worker,isMainThread,parentPort,workerData:w}=require('worker_threads'),fs=require('fs'),L=require('./lib');
const APP=(process.env.APP||'0,1,2,3,4,5,6,7').split(',').map(Number),CTX=JSON.parse(fs.readFileSync(__dirname+'/contextes.json'));
if(!isMainThread){const M=L.moteur(w.t),z=M.evalPlan0();parentPort.on('message',({ctx,plans})=>parentPort.postMessage(plans.map(p=>{const r=M.evalPlan(p,ctx);return[100*(r.q/z.q-1),100*(r.t/z.t-1)]})))}
else(async()=>{const nom=process.argv[2],ctx=CTX[nom],M=L.moteur(0),W=APP.map(t=>new Worker(__filename,{workerData:{t}}));
 const ev=async plans=>{const R=await Promise.all(W.map(k=>new Promise((ok,ko)=>{k.once('message',ok);k.once('error',ko);k.postMessage({ctx,plans})})));
  return plans.map((_,i)=>{const a=R.map(r=>r[i]),q=L.st(a.map(x=>x[0]))[0],t=L.st(a.map(x=>x[1]))[0];return{q,t,s:q/15+t/1.5,par:a.map(x=>x[0]/15+x[1]/1.5)}})};
 let plan=[],cur=(await ev([[]]))[0],hist=[{rues:0,...cur}],pool=M.candidats(ctx).filter(c=>M.relie(c.brins,ctx).length),T=Date.now(),prises={};
 console.log(nom,'départ',cur.q.toFixed(1),cur.t.toFixed(2),cur.s.toFixed(3),'options',pool.length);
 for(let k=0;k<10;k++){const vus={},cs=[];for(const c of pool){if(prises[c.nom])continue;const b=M.relie([...plan,...c.brins],ctx);if(b.length<=plan.length)continue;const key=b.slice().sort().join();if(vus[key])continue;vus[key]=1;cs.push({c,b})}
  if(!cs.length)break;const R=await ev(cs.map(x=>x.b));cs.forEach((x,i)=>{x.r=R[i];x.c.g=R[i].s-cur.s});cs.sort((a,b)=>a.r.s-b.r.s);const m=cs[0];
  const d=m.r.par.map((x,i)=>x-cur.par[i]),[g,sd]=L.st(d);
  console.log(k+1,((Date.now()-T)/1000|0)+'s',cs.length,M.noms[m.c.nom],'mode',m.c.mode,'score',m.r.s.toFixed(3),'q',m.r.q.toFixed(1),'t',m.r.t.toFixed(2),'gain',g.toFixed(3),'±',(sd/Math.sqrt(d.length)).toFixed(3));
  if(g>-0.02)break;plan=m.b;cur=m.r;prises[m.c.nom]=1;hist.push({rues:k+1,nom:M.noms[m.c.nom],mode:m.c.mode,brins:plan,...cur});
  fs.writeFileSync(__dirname+'/'+process.argv[3],JSON.stringify({ctx:nom,app:APP,plan,hist}));
  pool=pool.filter(c=>!prises[c.nom]&&c.g!==undefined);if(k===0){pool.sort((a,b)=>a.g-b.g);pool=pool.slice(0,36)}}
 process.exit(0)})();
