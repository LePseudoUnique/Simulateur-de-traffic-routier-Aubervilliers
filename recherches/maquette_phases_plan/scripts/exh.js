// node exh.js tirage debut pas : tous les sous-ensembles de 4 ou 8 rues (+ isolées, + toutes sauf une, + 0 et 12)
const fs=require('fs'),{d,net,eng,su,brins,RUES}=require('./lib.js');const t=+process.argv[2],it=12;
const T=[null,...d.tir.app][t],E=eng(T);
const LR=RUES.liste(d.cat,net.edges,net.nodes);
const nb=m=>{let n=0;for(;m;m&=m-1)n++;return n;};
const cat=d.cat.length,ed=net.edges;
const L=[0,4095];for(let m=1;m<4095;m++)if([1,4,8,11].includes(nb(m)))L.push(m);
const out=fs.openSync(`${__dirname}/exh_${t}.jsonl`,'w');const t0=Date.now();
const loc=new Int32Array(ed.length).map((_,i)=>ed[i][13]);
L.forEach((m,k)=>{const x=m?E.evalPlan(brins(m),{regles:[],filtres:[],lent:[]},it):E.evalPlan([],{reference:1},it);
 const f=new Float64Array(cat);x.tot.forEach((v,i)=>{if(loc[i]>=0)f[loc[i]]+=v;});
 fs.writeSync(out,JSON.stringify([m,x.q,x.t,x.v,RUES.moyennes(LR,i=>f[i]).map(v=>+v.toFixed(1))])+'\n');
 if(k%100==0)console.log(k,L.length,Math.round((Date.now()-t0)/1000));});
console.log('fini');
