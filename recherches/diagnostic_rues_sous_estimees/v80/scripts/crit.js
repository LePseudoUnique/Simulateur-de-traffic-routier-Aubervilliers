/* Où va le trafic déplacé ? Par tirage et variante : véh.km/h par classe (axe, collectrice, petite rue), hausses brutes, rues nettement chargées.
   node crit.js donnees moteur dossier_tirages quartiers sortie passages ; env VARS=1,1b,... */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads'),ET=require('./etats.js'),RU=require('./rues.js');
const [,,D,E,O,Q,OUT,IT]=process.argv,L=f=>JSON.parse(fs.readFileSync(f));
if(isMainThread){const d=L(D),all=d.variantes.liste.map(v=>v.id),VS=(process.env.VARS||['1',...all.filter(x=>x!=='1')].join()).split(','),R=[],N=+process.env.NT||5,file=[...Array(N).keys()];console.error('variantes',VS,d.variantes.liste.map(v=>v.id+':'+v.nom).join(' | '));
 const go=()=>{const t=file.shift();if(t==null)return;new Worker(__filename,{argv:process.argv.slice(2),workerData:{t,VS}}).on('message',m=>{R.push(m);if(R.length===N)fs.writeFileSync(OUT,JSON.stringify(R));else go()}).on('error',e=>{throw e})};for(let i=0;i<4;i++)go()}
else{const d=L(D),S0=d.sim,C=d.cat,T=L(Q).troncons,o=L(O+'/od_'+w.t+'.json');S0.od=o.od;S0.params.transit_equiv_units=+(+o.units).toFixed(4);S0.params.bpr_iters=S0.params.offpeak_iters=+IT;
 const S=ET.sim(S0,S0.situations.aujourdhui,null),M=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')()(S,C.length),len={},mot={};
 S.edges.forEach(e=>{if(e[13]>=0&&(e[11]&8)){len[e[13]]=e[4]/1000;if(e[11]&2)mot[e[13]]=1}});
 const V=C.map((c,i)=>i).filter(i=>len[i]&&!mot[i]),cl={};V.forEach(i=>{const[a,b]=C[i].id.split('_').map(Number),t=T[Math.min(a,b)+'_'+Math.max(a,b)];cl[i]=C[i].struct?'axe':t&&t.axe?'coll':'loc'});
 const LR=RU.liste(C,S.edges,S.nodes),r={t:w.t,v:{},rues:LR.map(x=>[x.nom,cl[x.i],x.i,Math.round(x.l)])};
 for(const c of w.VS){const va=d.variantes.liste.find(v=>v.id===c);M.poserPlan(1,va&&va.brins?va.brins:null,va&&va.interdits);
  const x=M.simulate(1,'peak',[],false,false,false,S.params.wardrop_mode,'central'),b=x.refS0,e=x.ev,f=(z,i)=>z.segFlow[i]*z.scaleMult,q={};
  for(const k of['axe','coll','loc']){let a=0,p=0,m=0;V.forEach(i=>{if(cl[i]!==k)return;const u=f(b,i)*len[i],y=(f(e,i)-f(b,i))*len[i];a+=u;y>0?p+=y:m+=y});q[k]=[a,p,m]}
  q.int=100*(e.times[3]/b.times[3]-1);q.tr=100*(e.vkmTrQuartiers/b.vkmTrQuartiers-1);q.rr=RU.moyennes(LR,i=>f(b,i));q.ra=RU.moyennes(LR,i=>f(e,i));r.v[c]=q}
 parentPort.postMessage(r)}
