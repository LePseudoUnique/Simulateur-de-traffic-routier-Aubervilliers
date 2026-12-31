/* Trafic des 5 tirages de la v58 sur les tronçons qui ont des commerces. Usage : node tirages.js donnees59.json moteur.js commerces.json dossier_od sortie.json
   od_1..4.json : trajets des tirages 2 à 5, extraits du script v58 (voir LISEZMOI). Contrôle : on doit retrouver les moyennes publiées. */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads');
const [,,D,E,K,O,OUT]=process.argv;
if(isMainThread){const d=JSON.parse(fs.readFileSync(D)),segs=[...new Set(JSON.parse(fs.readFileSync(K)).commerces.map(c=>c[4]).filter(i=>i>=0))].sort((a,b)=>a-b);
 Promise.all([0,1,2,3,4].map(t=>new Promise((ok,ko)=>{new Worker(__filename,{argv:process.argv.slice(2),workerData:{t,segs}}).on('message',ok).on('error',ko)}))).then(R=>{
  const st=a=>{const m=a.reduce((x,y)=>x+y)/a.length;return[m,Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/(a.length-1))]};let bad=0;
  for(const p of ['off','pk'])for(const s of [1,2,3]){const M=d.sim.multiseed[p][s];for(const k of ['q','vcom','int']){const x=st(R.map(r=>r.ctl[p][s][k]));const ok=Math.abs(x[0]-M[k+'_m'])<.15&&Math.abs(x[1]-M[k+'_sd'])<.15;bad+=!ok;console.log(p,s,k,x.map(v=>v.toFixed(2)).join(' ± '),'publié',M[k+'_m'],'±',M[k+'_sd'],ok?'':'<<<')}}
  console.log(bad?bad+' écarts':'moyennes et écarts types retrouvés');
  fs.writeFileSync(OUT,JSON.stringify({segs,pk:R.map(r=>r.flux.pk),off:R.map(r=>r.flux.off)}))})}
else{const d=JSON.parse(fs.readFileSync(D)),S=d.sim;
 if(w.t){const o=JSON.parse(fs.readFileSync(O+'/od_'+w.t+'.json'));o.nodes.forEach((n,i)=>{if(Math.abs(n[0]-S.nodes[i][0])+Math.abs(n[1]-S.nodes[i][1])>1e-6)throw Error('noeuds différents '+i)});S.od=o.od;S.params.transit_equiv_units=+o.units.toFixed(4)}
 const M=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')()(S,d.cat.length),r={flux:{},ctl:{}},pc=(a,b)=>100*(a/b-1);
 for(const [p,m] of [['off','offpeak'],['pk','peak']]){r.flux[p]=[];r.ctl[p]=[];for(let s=0;s<4;s++){const b=M.simulate(s,m,[],false,false,false,S.params.wardrop_mode,undefined),e=b.ev,z=b.refS0;r.flux[p].push(w.segs.map(i=>Math.round(e.segFlow[i]*e.scaleMult)));r.ctl[p].push({q:z.vkmTrQuartiers>=.5?pc(e.vkmTrQuartiers,z.vkmTrQuartiers):0,vcom:pc(e.vehCommuneH,z.vehCommuneH),int:pc(e.times[3],z.times[3])})}}
 parentPort.postMessage(r)}
