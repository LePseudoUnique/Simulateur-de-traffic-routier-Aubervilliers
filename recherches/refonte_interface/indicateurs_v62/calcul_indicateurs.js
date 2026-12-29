// Indicateurs candidats v62 : 5 tirages x 4 scénarios x 2 périodes. node ind.js
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads');
const B='/mnt/project-files/projet auber circu v60/sources/';
const load=()=>JSON.parse(fs.readFileSync(B+'donnees_v60.json'));
const X=la=>la*111195,Y=lo=>lo*73100;
if(isMainThread){Promise.all([0,1,2,3,4].map(t=>new Promise((ok,ko)=>new Worker(__filename,{workerData:{t}}).on('message',ok).on('error',ko)))).then(R=>{fs.writeFileSync(__dirname+'/brut.json',JSON.stringify(R));
 const d=load(),st=a=>{const m=a.reduce((x,y)=>x+y)/a.length;return[m,Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/(a.length-1))]};
 let bad=0;for(const p of['pk','off'])for(const s of[1,2,3]){const M=d.sim.multiseed[p][s];for(const k of['q','vcom','int']){const x=st(R.map(r=>r[p][s].ctl[k]));if(Math.abs(x[0]-M[k+'_m'])>.15)bad++}}console.log('controle moyennes publiees, ecarts :',bad);
 for(const p of['pk','off']){console.log('=====',p,'S0 par tirage vkm ville',R.map(r=>Math.round(r[p][0].vkm)).join(' '));for(const k of Object.keys(R[0][p][1].i))console.log(k.padEnd(34),[1,2,3].map(s=>{const a=R.map(r=>r[p][s].i[k]);const x=st(a);return(x[0].toFixed(1)+' ± '+x[1].toFixed(1)).padEnd(15)+'['+a.map(v=>v.toFixed(0)).join(' ')+']'}).join(' | '))}
 console.log('projet',JSON.stringify(R[0].proj))})}
else{const d=load(),S=d.sim,C=d.cat;
 if(w.t){const o=JSON.parse(fs.readFileSync(B+'tirages/od_'+w.t+'.json'));S.od=o.od;S.params.transit_equiv_units=+o.units.toFixed(4)}
 const len=Array(C.length).fill(0),fl=Array(C.length).fill(0);for(const e of S.edges)if(e[13]>=0){len[e[13]]=Math.max(len[e[13]],e[4]);fl[e[13]]|=e[11]}
 const V=C.map((c,i)=>i).filter(i=>(fl[i]&8)&&!(fl[i]&2)&&len[i]>0),loc=i=>!(fl[i]&4);
 const M=new Function(fs.readFileSync(B+'moteur_v59.js','utf8')+';return createTrafficEngine')()(S,C.length);
 const mid=V.map(i=>[X(C[i].lat),Y(C[i].lon)]);
 const near=(la,lo,r)=>{const a=X(la),b=Y(lo),o=[];for(const i of V){let m=1e9;const p=C[i].coords;for(let k=1;k<p.length;k++){const ax=X(p[k-1][0])-a,ay=Y(p[k-1][1])-b,dx=X(p[k][0])-X(p[k-1][0]),dy=Y(p[k][1])-Y(p[k-1][1]),t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy||1)));m=Math.min(m,Math.hypot(ax+t*dx,ay+t*dy))}if(m<=r)o.push([i,m])}return o.sort((x,y)=>x[1]-y[1])};
 const car=fs.readFileSync('/mnt/project-files/projet auber circu v58/carreaux_200m_aubervilliers_93001.csv','utf8').replace(/^\ufeff/,'').trim().split(/\r?\n/).slice(1).map(l=>l.split(';').map(Number)).map(c=>({p:c[2],s:near(c[0],c[1],140).map(x=>x[0])})).filter(c=>c.s.length);
 const eco={};for(const i of V)for(const p of C[i].pois){if(!/\((school|kindergarten)/.test(p))continue;const n=p.split(' (')[0];(eco[n]??=new Set()).add(i)}
 const acc=d.acc.filter(a=>a[2]>=2018).map(a=>near(a[0],a[1],40)[0]?.[0]).filter(i=>i!=null);
 const z20=new Set();if(1){const key=c=>c.coords.map(q=>q.map(v=>v.toFixed(4))).join();const K=new Map(C.map((c,i)=>[key(c),i]));for(const x of d.mod[3])if(x.t==='line'&&x.col==='#16a34a'){let i=K.get(x.c.map(q=>q.map(v=>v.toFixed(4))).join())??K.get(x.c.slice().reverse().map(q=>q.map(v=>v.toFixed(4))).join());if(i!=null)z20.add(i)}}
 const pc=(a,b)=>100*(a/b-1),r={};
 const calc=(e,z)=>{const a=V.map(i=>e.segFlow[i]*e.scaleMult),b=V.map(i=>z.segFlow[i]*z.scaleMult),ix={};V.forEach((i,k)=>ix[i]=k);
  const km=f=>V.reduce((s,i,k)=>s+(f(i,k)?len[i]/1000:0),0),vk=(q,f)=>V.reduce((s,i,k)=>s+(f(i)?q[k]*len[i]/1000:0),0);
  const chg=k=>Math.max(a[k],b[k])<50?0:a[k]<=.8*b[k]?-1:a[k]>=1.2*b[k]?1:0;
  const zone=(list,t)=>{let A=0,Z=0;for(const i of list){A+=a[ix[i]]*len[i];Z+=b[ix[i]]*len[i]}return Z<1?0:A/Z-1};
  const pop=car.reduce((s,c)=>s+c.p,0),pw=f=>100*car.reduce((s,c)=>s+(f(zone(c.s))?c.p:0),0)/pop,E=Object.values(eco).map(x=>zone([...x]));
  return{vkm:vk(b,()=>1),ctl:{q:z.vkmTrQuartiers>=.5?pc(e.vkmTrQuartiers,z.vkmTrQuartiers):0,vcom:pc(e.vehCommuneH,z.vehCommuneH),int:pc(e.times[3],z.times[3])},i:{
  'km voitures ville %':pc(vk(a,()=>1),vk(b,()=>1)),'km voitures ville abs/h':vk(a,()=>1)-vk(b,()=>1),'km voitures rues locales %':pc(vk(a,loc),vk(b,loc)),'km voitures grands axes %':pc(vk(a,i=>!loc(i)),vk(b,i=>!loc(i))),
  'voitures en moins /h':e.vehCommuneH-z.vehCommuneH,'transit entrant ville veh/h':0,
  'km rues -20%':km((i,k)=>chg(k)<0),'km rues +20%':km((i,k)=>chg(k)>0),'km rues locales -20%':km((i,k)=>loc(i)&&chg(k)<0),'km rues locales +20%':km((i,k)=>loc(i)&&chg(k)>0),'km rues divisees par 2':km((i,k)=>b[k]>=50&&a[k]<=.5*b[k]),'km rues doublees':km((i,k)=>a[k]>=50&&a[k]>=2*b[k]),
  'habitants autour -10%':pw(x=>x<=-.1),'habitants autour +10%':pw(x=>x>=.1),'ecoles -20%':E.filter(x=>x<=-.2).length,'ecoles +20%':E.filter(x=>x>=.2).length,'ecoles total':E.length,
  'victimes sur rues -20%':acc.filter(i=>chg(ix[i])<0).length,'victimes sur rues +20%':acc.filter(i=>chg(ix[i])>0).length,'victimes exposition %':pc(acc.reduce((s,i)=>s+a[ix[i]],0),acc.reduce((s,i)=>s+b[ix[i]],0)),'victimes total':acc.length,'victimes zone20':acc.filter(i=>z20.has(i)).length,'km zone20':[...z20].reduce((s,i)=>s+len[i]/1000,0),
  'vitesse moyenne %':pc(e.vitMoyUrbaineKmh,z.vitMoyUrbaineKmh),'heures en voiture ville %':pc(e.stockVehUrbain,z.stockVehUrbain),'bus RD20 %':pc(e.busRep4cMairieS,z.busRep4cMairieS)}}};
 for(const [p,m] of[['pk','peak'],['off','offpeak']])r[p]=[0,1,2,3].map(s=>{const x=M.simulate(s,m,[],false,false,false,S.params.wardrop_mode,undefined);return calc(x.ev,x.refS0)});
 const x=M.simulate(0,'peak',[],false,true,true,S.params.wardrop_mode,undefined);r.proj={...calc(x.ev,x.refS0),bus:[x.refS0.busRep4cMairieS,x.ev.busRep4cMairieS]};
 r.locKm=V.filter(loc).reduce((s,i)=>s+len[i]/1000,0);r.km=V.reduce((s,i)=>s+len[i]/1000,0);parentPort.postMessage(r)}
