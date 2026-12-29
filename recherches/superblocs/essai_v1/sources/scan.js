// provisoire, moteur v72 : chaque diagonale seule, dans la ville d'aujourd'hui (République fermée), avec et sans le plan de 17 rues
const L=require('./eng.js'),fs=require('fs');const S=L.S(),E=S.edges,N=S.nodes;
const base=E.map((e,i)=>i).filter(i=>(E[i][2]&1)&&(E[i][0]===2381||E[i][1]===2381));
const p17=L.mot(0).planPublie().filter(e=>!base.includes(e));
// accès : chaque tronçon ouvert doit pouvoir être atteint et quitté, interdictions de tourner comprises
function acces(b,ban){const off=new Set(b.filter(e=>e>=0).concat(base)),on=new Set(b.filter(e=>e<0).map(e=>~e)),op=E.map((e,i)=>((e[2]&1)&&!off.has(i))||on.has(i));const B=new Set(S.forbidden_turns.concat(ban).map(x=>x[0]+'_'+x[1])),out=N.map(()=>[]),inn=N.map(()=>[]);E.forEach((e,i)=>{if(op[i]){out[e[0]].push(i);inn[e[1]].push(i)}});
 const a=E.findIndex((e,i)=>op[i]&&S.names[e[14]]==='Avenue Jean Jaurès');const go=f=>{const s=new Set([a]),q=[a];while(q.length){const x=q.pop();for(const y of f(x))if(!s.has(y)){s.add(y);q.push(y)}}return s};
 const F=go(x=>out[E[x][1]].filter(y=>!B.has(x+'_'+y))),G=go(x=>inn[E[x][0]].filter(y=>!B.has(y+'_'+x)));let k=0;const pb=new Set();E.forEach((e,i)=>{if(op[i]&&N[e[0]][2]&&!(F.has(i)&&G.has(i))){k++;pb.add(S.names[e[14]])}});return{k,pb:[...pb]}}
module.exports={acces,base,p17};
if(require.main===module)(async()=>{const P=L.pool(4),T=[0,1,2,3],a0=acces([],[]).k;const a=await P.ev({b:p17,base},T);console.log('accès de base',a0,'| 17 rues, ville d\'aujourd\'hui',a.m.map(x=>x.toFixed(1)),a.r.map(x=>x[0].toFixed(0)).join());
const D=JSON.parse(fs.readFileSync('diag.json'));const t0=Date.now();
const R=await Promise.all(D.map(async d=>{const ac=acces([],d.ban),x=await P.ev({ban:d.ban,base},T);return{n:d.n,rues:d.rues,ac:ac.k-a0,pb:ac.pb,m:x.m,q:x.r.map(y=>+y[0].toFixed(1))}}));
fs.writeFileSync('scan.json',JSON.stringify(R));R.sort((x,y)=>x.m[0]-y.m[0]);R.slice(0,22).forEach(r=>console.log(r.n,r.m.map(x=>x.toFixed(1)).join(' / '),'tirages',r.q.join(','),'inaccessibles',r.ac,r.rues.join('+')));console.log((Date.now()-t0)/1e3,'s');P.fin()})();
