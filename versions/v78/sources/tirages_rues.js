/* Trafic de chaque tronçon sur 5 tirages, pour les plans publiés (v75). Sert à la phrase « Et dans ma rue ? ».
   node tirages_rues.js donnees.json moteur.js dossier_tirages rendus.json sortie.json [dossier où garder les temps de passage]
   Sortie : {n, segs, sit:{situation:{pk|off:{ref:[moyenne par tronçon], cas:{cas:[[moyenne],[tirages qui baissent nettement],[tirages qui montent nettement]]}}}}}
   Nettement = même règle que les commerces (CH dans ui.html) : 50 voitures par heure au moins, écart de 20 % au moins. */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads'),ET=require('./etats.js'),[,,D,E,O,REN,OUT,TT]=process.argv,L=f=>JSON.parse(fs.readFileSync(f)),NT=5,SITS=['aujourdhui','rouverte','definitive'];
const cas=(d,k)=>[...k==='definitive'?['0']:[],'1','2','3','4','5',...k==='rouverte'?['r']:[],...d.variantes.liste.filter(v=>v.brins).map(v=>v.id)];
const dans=d=>{const s=new Set();d.sim.edges.forEach(e=>{if(e[13]>=0&&!(e[11]&(2|4096))&&(d.sim.nodes[e[0]][2]||d.sim.nodes[e[1]][2]))s.add(e[13])});return[...s].sort((a,b)=>a-b)};
if(isMainThread){const d=L(D),segs=dans(d),R=[],file=[],t0=Date.now();for(let t=0;t<NT;t++)for(const k of SITS)for(const eq of[0,1])file.push({t,k,eq});file.sort((a,b)=>a.eq-b.eq);const tot=file.length;let n=0;
 const fin=()=>{const o={n:NT,segs,sit:{}},m=a=>Math.round(a.reduce((x,y)=>x+y,0)/a.length),net=(b,a)=>Math.max(a,b)<50||Math.abs(a-b)<.2*b-1e-9?0:Math.sign(a-b);
  for(const k of SITS){o.sit[k]={};for(const p of['pk','off']){const T=Array.from({length:NT},(_,t)=>[R.find(r=>r.t===t&&r.k===k&&!r.eq)[p],R.find(r=>r.t===t&&r.k===k&&r.eq)[p]]);
   o.sit[k][p]={ref:segs.map((_,i)=>m(T.map(x=>x[0].ref[i]))),cas:Object.fromEntries(cas(d,k).map(c=>{const g=T.map(x=>[x[0].ref,(c==='4'||c==='5'?x[1]:x[0]).cas[c]]);return[c,[segs.map((_,i)=>m(g.map(x=>x[1][i]))),segs.map((_,i)=>g.filter(x=>net(x[0][i],x[1][i])<0).length),segs.map((_,i)=>g.filter(x=>net(x[0][i],x[1][i])>0).length)]]}))}}}
  fs.writeFileSync(OUT,JSON.stringify(o));console.log(segs.length,'tronçons',fs.statSync(OUT).size,'octets',Math.round((Date.now()-t0)/1000)+' s')};
 const go=()=>{const j=file.shift();if(!j)return;new Worker(__filename,{argv:process.argv.slice(2),workerData:{...j,segs}}).on('message',r=>{R.push(r);process.stderr.write(++n+'/'+tot+' ');n===tot?fin():go()}).on('error',e=>{throw e})};for(let i=0;i<4;i++)go()}
else{const d=L(D),S0=d.sim;if(w.t){const o=L(O+'/od_'+w.t+'.json');S0.od=o.od;S0.params.transit_equiv_units=+(+o.units).toFixed(4)}
 const M=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')()(ET.sim(S0,S0.situations[w.k],w.eq?L(REN):null),d.cat.length),wm=S0.params.wardrop_mode,f=z=>w.segs.map(i=>z.segFlow[i]*z.scaleMult),g=(p,c,z)=>TT&&fs.writeFileSync(`${TT}/${w.k}_${w.t}_${p}_${c}.bin`,Buffer.from(Float32Array.from(z.tt).buffer));
 const r={t:w.t,k:w.k,eq:w.eq,pk:{cas:{}},off:{cas:{}}},rf=M.simulate(1,'offpeak',[],false,false,false,wm,'central').refS0;r.off.ref=f(rf);if(!w.eq)g('off','ref',rf);
 for(const c of cas(d,w.k).filter(c=>(c==='4'||c==='5')===!!w.eq)){const va=d.variantes.liste.find(v=>v.id===c&&v.brins),sc=va?1:c==='r'?0:c==='4'?2:c==='5'?3:+c;if(sc===1)M.poserPlan(1,va?va.brins:null,va&&va.interdits);
  const x=M.simulate(sc,'peak',[],false,c==='r',c==='r',wm,'central');if(!r.pk.ref){r.pk.ref=f(x.refS0);if(!w.eq)g('pk','ref',x.refS0)}r.pk.cas[c]=f(x.ev);r.off.cas[c]=f(x.offEv);g('pk',c,x.ev);g('off',c,x.offEv)}
 parentPort.postMessage(r)}
