const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads');
const D='../v62/P/sources/donnees_v62.json',EN='../v62/P/sources/moteur_v62.js';
if(isMainThread){const J=[];for(const v of ['62','67'])for(let t=0;t<17;t++)J.push([v,t]);const out={};let i=0,run=0;
 const dir=(v,t)=>v=='62'?`../v62/TT/od_${t}.json`:(t<6?'Xa':t<12?'Xb':'Xc')+`/od_${t}.json`;
 const nx=()=>{if(i>=J.length)return;const [v,t]=J[i++];new Worker(__filename,{workerData:{f:dir(v,t)}}).on('message',r=>{out[v+'_'+t]=r;console.log(v,t);if(Object.keys(out).length==J.length)fs.writeFileSync('cmp67.json',JSON.stringify(out));else nx()}).on('error',e=>{throw e})};for(let k=0;k<4;k++)nx()}
else{const d=JSON.parse(fs.readFileSync(D)),S=d.sim,o=JSON.parse(fs.readFileSync(w.f));o.nodes.forEach((n,i)=>{if(Math.abs(n[0]-S.nodes[i][0])+Math.abs(n[1]-S.nodes[i][1])>1e-6)throw Error('noeuds')});S.od=o.od;S.params.transit_equiv_units=+o.units.toFixed(4);
 const M=new Function(fs.readFileSync(EN,'utf8')+';return createTrafficEngine')()(S,d.cat.length),r={s:{}};
 for(let s=0;s<4;s++){const b=M.simulate(s,'peak',[],false,false,false,S.params.wardrop_mode,undefined),e=b.ev,z=b.refS0;r.s[s]=[100*(e.vkmTrQuartiers/z.vkmTrQuartiers-1),100*(e.vehCommuneH/z.vehCommuneH-1),100*(e.times[3]/z.times[3]-1)];if(s==0){r.veh=e.vehCommuneH;r.trq=e.vkmTrQuartiers;r.times=Array.from(e.times);r.flux=Array.from(e.segFlow).map(x=>Math.round(x*e.scaleMult))}}
 parentPort.postMessage(r)}
