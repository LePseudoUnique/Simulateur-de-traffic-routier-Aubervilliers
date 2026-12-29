// node run.js scenario-list json-params label  -> 5 tirages en parallèle
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads'),S0=__dirname+'/../v72/';
if(isMainThread){const jobs=JSON.parse(fs.readFileSync(process.argv[2])),L=[];jobs.forEach((j,k)=>[0,1,2,3,4].forEach(t=>L.push({k,t,...j})));const R=jobs.map(()=>[]);let live=0;
 const go=()=>{if(!L.length)return;const j=L.shift();new Worker(__filename,{workerData:j}).on('message',m=>{R[j.k][j.t]=m;if(R[j.k].filter(Boolean).length===5)out(j.k);go()}).on('error',e=>{throw e})};
 const out=k=>{for(const s of jobs[k].sc){const st=x=>{const a=R[k].map(r=>r[s][x]),m=a.reduce((p,q)=>p+q)/5;return m.toFixed(2)+' ± '+Math.sqrt(a.reduce((p,q)=>p+(q-m)**2,0)/4).toFixed(2)+(x==='q'?' ['+a.map(z=>z.toFixed(0)).join(' ')+']':'')};console.log(jobs[k].n,'| sc',s,'| transit q',st('q'),'| int',st('int'),'| trc',st('trc'),'| vcom',st('vcom'),'| gap% S0',st('g0'),'gap% plan',st('g1'),'| ms',R[k][0].ms)}
  fs.appendFileSync(__dirname+'/res.jsonl',JSON.stringify({job:jobs[k],R:R[k]})+'\n')};
 for(let i=0;i<4;i++)go()}
else{const d=JSON.parse(fs.readFileSync(S0+'sources/donnees_v71.json')),S=d.sim;const o=JSON.parse(fs.readFileSync(S0+'tirages/od_'+w.t+'.json'));if(w.t){S.od=o.od;if(o.units)S.params.transit_equiv_units=+(+o.units).toFixed(4)}
 Object.assign(S.params,w.p||{}); if(w.f20){for(const i of JSON.parse(fs.readFileSync(S0+"sources/plan2/rend.json"))){const e=S.edges[i];for(const k of[2,3])e[k]=(e[k]&~12)|(e[k]&1?12:0)}} if(w.cap) S.edges.forEach(e=>{if(!(e[11]&4)){e[15]*=w.cap;e[16]*=w.cap}});const M=new Function(fs.readFileSync(__dirname+'/m.js','utf8')+';return createTrafficEngine')()(S,d.cat.length),r={},pc=(a,b)=>100*(a/b-1),t0=Date.now();
 for(const s of w.sc){const b=M.simulate(s,'peak',[],false,false,false,S.params.wardrop_mode,undefined),e=b.ev,z=b.refS0;r[s]={q:pc(e.vkmTrQuartiers,z.vkmTrQuartiers),int:pc(e.times[3],z.times[3]),trc:pc(e.transitCommuneS,z.transitCommuneS),vcom:pc(e.vehCommuneH,z.vehCommuneH),g0:100*z.gaps.at(-1),g1:100*e.gaps.at(-1),q0:z.vkmTrQuartiers,q1:e.vkmTrQuartiers,times0:z.times,times1:e.times}
  if(w.t===0)r['seg'+s]=Array.from(e.segFlow,x=>Math.round(x*e.scaleMult)),r.seg0=Array.from(z.segFlow,x=>Math.round(x*z.scaleMult));}
 r.ms=Date.now()-t0;parentPort.postMessage(r)}
