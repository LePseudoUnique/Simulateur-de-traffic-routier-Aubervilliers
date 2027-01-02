/* Ordre des rues en N phases, méthode rapide (essai avant intégration). node ordre.js sortie.json 2 3 4
   1. chaque rue seule, puis le plan sans chaque rue : 25 états. 2. effet estimé de toutes les répartitions, par addition. 3. vrais calculs pour les 12 meilleures. 4 tirages, calcul rapide (12 passages), 4 fils. */
const {Worker,isMainThread,parentPort}=require('worker_threads'),L=require('./lib.js'),{d,net,su,brins,RUES}=L;
const LR=RUES.liste(d.cat,net.edges,net.nodes),W=LR.map(r=>d.cat[r.i].struct?0:r.l/1000),P0={regles:[],filtres:[],lent:[]},N=su.length,PLEIN=(1<<N)-1;
if(!isMainThread){let E;parentPort.on('message',({t,l})=>{if(t!=null&&!l){E=L.eng([null,...d.tir.app][t]);return parentPort.postMessage(0);}
 parentPort.postMessage(l.map(m=>{const x=m?E.evalPlan(brins(m),P0,12):E.evalPlan([],{reference:1},12),f=new Float64Array(d.cat.length);x.tot.forEach((v,i)=>{const c=net.edges[i][13];if(c>=0)f[c]+=v;});return [x.q,x.t,RUES.moyennes(LR,i=>f[i])];}));});}
else (async()=>{
 const t0=Date.now(),s=()=>((Date.now()-t0)/1000).toFixed(0)+' s',ws=[0,1,2,3].map(()=>new Worker(__filename)),dem=(w,m)=>new Promise(ok=>{w.once('message',ok);w.postMessage(m);});
 await Promise.all(ws.map((w,t)=>dem(w,{t})));const X=new Map();let calculs=0;
 const calc=async l=>{l=[...new Set(l)].filter(m=>!X.has(m));calculs+=l.length;const R=await Promise.all(ws.map(w=>dem(w,{l})));l.forEach((m,i)=>X.set(m,{q:R.reduce((a,r)=>a+r[i][0],0)/4,t:R.reduce((a,r)=>a+r[i][1],0)/4,f:LR.map((_,k)=>R.reduce((a,r)=>a+r[i][2][k],0)/4)}));};
 await calc([0,PLEIN,...su.flatMap((_,i)=>[1<<i,PLEIN&~(1<<i)])]);console.log('états de base',s());
 const z=X.get(0).f,f=X.get(PLEIN).f,un=su.map((_,i)=>X.get(1<<i).f.map((v,k)=>v-z[k])),sa=su.map((_,i)=>X.get(PLEIN&~(1<<i)).f.map((v,k)=>v-f[k]));
 const nb=m=>{let n=0;for(;m;m&=m-1)n++;return n;},cout=g=>g.reduce((a,v,k)=>a+W[k]*Math.max(0,v-z[k]),0);
 const est=m=>{const w=nb(m)/N;let c=0;for(let k=0;k<z.length;k++){if(!W[k])continue;let x=z[k],y=f[k];for(let i=0;i<N;i++)if(m>>i&1)x+=un[i][k];else y+=sa[i][k];c+=W[k]*Math.max(0,(1-w)*x+w*y-z[k]);}return c;};
 const S={};const de=n=>S[n]??=Array.from({length:PLEIN},(_,m)=>m).filter(m=>nb(m)===n).map(m=>[m,est(m)]);const o={};
 for(const n of process.argv.slice(3).map(Number)){const pas=N/n;let ch=[[[],0,0]];/* chaînes : on garde les 4000 meilleures à chaque niveau */
  let tot=1;for(let j=1;j<n;j++){const l=[];for(const [c,v,der] of ch)for(const [m,e] of de(j*pas))if((m&der)===der)l.push([[...c,m],v+e,m]);l.sort((a,b)=>a[1]-b[1]);ch=l.slice(0,4000);}
  const top=ch.slice(0,12).map(c=>c[0]);await calc(top.flat());
  const no=c=>c.reduce((a,m)=>a+cout(X.get(m).f),0),tot_=c=>c.reduce((a,m)=>a+X.get(m).q,0),mi=Math.min(...top.map(no)),b=top.filter(c=>no(c)<=mi*1.1).sort((a,b)=>tot_(a)-tot_(b))[0];
  o[n]=[...b,PLEIN];console.log(n,'phases',s(),'calculs',calculs,'coût',no(b).toFixed(1),'min',mi.toFixed(1),o[n].map((m,i)=>'['+su.filter((_,j)=>(m&~(o[n][i-1]||0))>>j&1).map(r=>r.n).join(', ')+'] '+(100*(X.get(m).q/X.get(0).q-1)).toFixed(1)+' %').join(' -> '));}
 require('fs').writeFileSync(process.argv[2],JSON.stringify(o));ws.forEach(w=>w.terminate());
})();
