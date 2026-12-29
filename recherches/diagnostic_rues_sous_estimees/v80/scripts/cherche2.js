/* Recherche d'un plan de sens uniques qui charge moins les petites rues. Point de départ : 12 rues et 13 rues, retouches au hasard dirigées.
   node cherche.js donnees_etats.json dossier_tirages quartiers.json tirages(5,6,7,8) passages essais graine depart(1|1c|vide) poids_petites_rues sortie */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads'),ET=require('./etats.js'),RU=require('./rues.js'),OP=require('./optim.js');
const [,,D,O,Q,TI,IT,NE,GR,DEP,PO,OUT]=process.argv,L=f=>JSON.parse(fs.readFileSync(f)),TS=TI.split(',').map(Number);
const SEUIL=+process.env.SEUIL||4000*.07;   // Cerema : 4 000 véh/j, ramenés à l'heure de pointe
if(isMainThread){(async()=>{const d=L(D),S=ET.sim(d.sim,d.sim.situations.aujourdhui,null),V=OP.rues(S),A=OP.acces(S),HP=new Set(fs.readFileSync(process.env.HORS,'utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(';')[0])),noms=Object.keys(V).filter(n=>!HP.has(n));
 const base1=OP.parRue(S,d.variantes.liste.find(v=>v.id==='1b').brins),v1c=OP.parRue(S,d.variantes.liste.find(v=>v.id==='1c').brins);
 const W=TS.map(t=>new Worker(__filename,{argv:process.argv.slice(2),workerData:{t}}).on('error',e=>{throw e}));
 let QMAX=1e9;const memo={},ev=async m=>{const b=A.build(Object.keys(m).sort().map(n=>m[n])),k=b.join();if(memo[k])return{...memo[k],m,b};const R=await Promise.all(W.map(x=>new Promise((ok,no)=>{x.once('message',ok);x.postMessage(b)}))),me=f=>R.reduce((s,r)=>s+f(r),0)/R.length,o={q:me(r=>r.q),t:me(r=>r.t),h:me(r=>r.h),net:me(r=>r.net),part:me(r=>r.part),dep:me(r=>r.dep)};
  o.J=o.h+3*Math.max(0,o.q-QMAX)+4*Math.max(0,o.t-1)+.25*Object.keys(m).length+.5*o.dep;memo[k]=o;return{...o,m,b}};
 let g=+GR;const al=()=>{g=(g*1664525+1013904223)%4294967296;return g/4294967296};
 QMAX=(await ev(base1)).q+2;for(const k in memo)delete memo[k];console.log('transit exigé',QMAX.toFixed(1));
 let cur=await ev(DEP==='1'?base1:DEP==='1c'?v1c:{}),best=cur;const dit=(x,e)=>console.log(e,'J',x.J.toFixed(1),'transit',x.q.toFixed(1),'durée',x.t.toFixed(2),'hausses petites rues %',x.h.toFixed(2),'part',x.part.toFixed(0),'net',x.net.toFixed(1),'dépass.',x.dep.toFixed(1),Object.keys(x.m).length,'rues');dit(cur,'départ');
 for(let i=0;i<+NE;i++){const m={...cur.m},n=noms[Math.floor(al()*noms.length)],on=Object.keys(m),r=al();if(on.length&&r<.4){const z=on[Math.floor(al()*on.length)];if(r<.25||!V[z])delete m[z];else{m[z]=V[z][Math.floor(al()*V[z].length)].l}}else if(V[n]?.length)m[n]=V[n][Math.floor(al()*V[n].length)].l;
  const x=await ev(m),T=.6*(1-i/NE)+.03;if(x.J<cur.J||al()<Math.exp((cur.J-x.J)/T)){cur=x;if(x.J<best.J){best=x;dit(x,i)}}}
 fs.writeFileSync(OUT,JSON.stringify({rues:Object.keys(best.m),brins:best.b,q:best.q,t:best.t,h:best.h,part:best.part,net:best.net,J:best.J,depart:DEP,graine:GR,poids:+PO,n:Object.keys(memo).length}));dit(best,'FIN');W.forEach(x=>x.terminate())})()}
else{const d=L(D),S0=d.sim,C=d.cat,T=L(Q).troncons,o=L(O+'/od_'+w.t+'.json');S0.od=o.od;S0.params.transit_equiv_units=+(+o.units).toFixed(4);S0.params.bpr_iters=S0.params.offpeak_iters=+IT;
 const S=ET.sim(S0,S0.situations.aujourdhui,null),M=new Function(fs.readFileSync(__dirname+'/moteur.js','utf8')+';return createTrafficEngine')()(S,C.length),len={},mot={};
 S.edges.forEach(e=>{if(e[13]>=0&&(e[11]&8)){len[e[13]]=e[4]/1000;if(e[11]&2)mot[e[13]]=1}});
 const cl=i=>{const[a,b]=C[i].id.split('_').map(Number),t=T[Math.min(a,b)+'_'+Math.max(a,b)];return C[i].struct?'axe':t&&t.axe?'coll':'loc'},V=C.map((c,i)=>i).filter(i=>len[i]&&!mot[i]),PR=V.filter(i=>cl(i)==='loc'),LR=RU.liste(C,S.edges,S.nodes).filter(r=>!mot[r.i]&&cl(r.i)==='loc');
 parentPort.on('message',b=>{M.poserPlan(1,b,null);const x=M.simulate(1,'peak',[],false,false,false,S.params.wardrop_mode,'central'),r=x.refS0,e=x.ev,f=(z,i)=>z.segFlow[i]*z.scaleMult,tot=PR.reduce((s,i)=>s+f(r,i)*len[i],0);let h=0,n=0,ht=0;V.forEach(i=>{const y=(f(e,i)-f(r,i))*len[i];if(y>0)ht+=y});PR.forEach(i=>{const y=(f(e,i)-f(r,i))*len[i];n+=y;if(y>0)h+=y});
  const ra=RU.moyennes(LR,i=>f(e,i)),rr=RU.moyennes(LR,i=>f(r,i)),dep=ra.reduce((s,v,k)=>s+(v>SEUIL&&v>rr[k]+5?v-Math.max(SEUIL,rr[k]):0),0);
  parentPort.postMessage({q:100*(e.vkmTrQuartiers/r.vkmTrQuartiers-1),t:100*(e.times[3]/r.times[3]-1),h:100*h/tot,net:100*n/tot,part:ht?100*h/ht:0,dep})})}
