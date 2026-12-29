/* Indicateurs de bilan (v63). node indicateurs63.js donnees.json moteur.js dossier_od quartiers.json carreaux.csv sortie.json
   Seuils fixés avant lecture : habitants ±10 %, écoles ±20 %. Tous les tirages du dossier + celui de la page. */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads');const [,,D,E,O,Q,CAR,OUT]=process.argv,X=a=>a*111195,Y=a=>a*73100;
const CAS=[['1',1,false],['2',2,false],['3',3,false],['r',0,true]];
if(isMainThread){const N=fs.readdirSync(O).map(f=>/^od_(\d+)\.json$/.exec(f)).filter(Boolean).map(m=>+m[1]).filter(n=>n>0).sort((a,b)=>a-b),file=[0,...N],R=[];let live=0;
 const next=()=>{if(!file.length){if(!live)fin();return}const t=file.shift();live++;new Worker(__filename,{argv:process.argv.slice(2),workerData:{t}}).on('message',m=>{R[t]=m;live--;next()}).on('error',e=>{throw e})};
 const fin=()=>{const A=R.filter(Boolean),o={n:A.length};for(const p of['pk','off']){o[p]={};for(const[c]of CAS){o[p][c]={};for(const k in A[0][p][c]){const a=A.map(r=>r[p][c][k]),m=a.reduce((x,y)=>x+y)/a.length;o[p][c][k]=[+m.toFixed(2),+Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/Math.max(1,a.length-1)).toFixed(2),+(a.filter(x=>Math.sign(x)===Math.sign(m)).length/a.length).toFixed(2)]}}}Object.assign(o,A[0].fixe);fs.writeFileSync(OUT,JSON.stringify(o));
  for(const p of['pk','off']){console.log(p);for(const k in o[p][1])console.log(' ',k.padEnd(8),CAS.map(([c])=>(o[p][c][k][0].toFixed(1)+' ± '+o[p][c][k][1].toFixed(1)).padEnd(15)).join('| '))}};
 for(let i=0;i<4;i++)next()}
else{const d=JSON.parse(fs.readFileSync(D)),S=d.sim,C=d.cat,T=JSON.parse(fs.readFileSync(Q)).troncons;
 if(w.t){const o=JSON.parse(fs.readFileSync(O+'/od_'+w.t+'.json'));S.od=o.od;if(o.units)S.params.transit_equiv_units=+(+o.units).toFixed(4)}
 const M=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')()(S,C.length),len={},mot={};S.edges.forEach(e=>{if(e[13]>=0&&(e[11]&8)){len[e[13]]=e[4]/1000;if(e[11]&2)mot[e[13]]=1}});
 const V=C.map((c,i)=>i).filter(i=>len[i]&&!mot[i]),cl={};V.forEach(i=>{const[a,b]=C[i].id.split('_').map(Number),t=T[Math.min(a,b)+'_'+Math.max(a,b)];cl[i]=C[i].struct?'axe':t&&t.axe?'coll':'loc'});
 const near=(la,lo,r)=>V.map(i=>{let m=1e9;const p=C[i].coords,a=X(la),b=Y(lo);for(let k=1;k<p.length;k++){const ax=X(p[k-1][0])-a,ay=Y(p[k-1][1])-b,dx=X(p[k][0])-X(p[k-1][0]),dy=Y(p[k][1])-Y(p[k-1][1]),t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy||1)));m=Math.min(m,Math.hypot(ax+t*dx,ay+t*dy))}return[i,m]}).filter(x=>x[1]<=r).sort((x,y)=>x[1]-y[1]).map(x=>x[0]);
 const car=fs.readFileSync(CAR,'utf8').replace(/^\ufeff/,'').trim().split(/\r?\n/).slice(1).map(l=>l.split(';').map(Number)).map(c=>({p:c[2],s:near(c[0],c[1],140)})).filter(c=>c.s.length),pop=car.reduce((s,c)=>s+c.p,0);
 const eco={};V.forEach(i=>C[i].pois.forEach(p=>{if(/\((school|kindergarten)/.test(p))(eco[p.split(' (')[0]]??=[]).push(i)}));const EC=Object.values(eco);
 const key=(c,r)=>(r?c.slice().reverse():c).map(q=>q.map(v=>v.toFixed(4))).join(),K={};C.forEach((c,i)=>{K[key(c.coords)]=i;K[key(c.coords,1)]=i});const z=new Set(d.mod[3].filter(x=>x.col==='#16a34a').map(x=>K[key(x.c)]).filter(i=>i!=null));
 const acc=d.acc.filter(a=>a[2]>=2018),an=acc.map(a=>near(a[0],a[1],40)[0]).filter(i=>i!=null),yr=acc.map(a=>a[2]);
 const pc=(a,b)=>b>1e-9?100*(a/b-1):0,r={fixe:{ecoles:EC.length,victimes:an.length,victimes20:an.filter(i=>z.has(i)).length,ans:[Math.min(...yr),Math.max(...yr)]}};
 for(const[p,m]of[['pk','peak'],['off','offpeak']]){r[p]={};for(const[c,sc,rep]of CAS){const x=M.simulate(sc,m,[],false,rep,rep,S.params.wardrop_mode,undefined),e=x.ev,b=x.refS0,f=(z,i)=>z.segFlow[i]*z.scaleMult*len[i],som=(z,k)=>V.reduce((s,i)=>s+(cl[i]===k?f(z,i):0),0),ch=l=>{const q=l.reduce((s,i)=>s+f(b,i),0);return q<1e-3?0:l.reduce((s,i)=>s+f(e,i),0)/q-1};
  const h=car.map(c=>[c.p,ch(c.s)]),ec=EC.map(ch),hb=g=>100*h.reduce((s,x)=>s+(g(x[1])?x[0]:0),0)/pop;const hm=hb(x=>x<=-.1),hp=hb(x=>x>=.1),em=ec.filter(x=>x<=-.2).length,ep=ec.filter(x=>x>=.2).length;
  r[p][c]={loc:pc(som(e,'loc'),som(b,'loc')),coll:pc(som(e,'coll'),som(b,'coll')),axe:pc(som(e,'axe'),som(b,'axe')),q:pc(e.vkmTrQuartiers,b.vkmTrQuartiers),vcom:pc(e.vehCommuneH,b.vehCommuneH),int:pc(e.times[3],b.times[3]),sort:pc(e.times[1],b.times[1]),hm,hp,hd:hm-hp,em,ep,ed:em-ep,bus:pc(e.busRep4cMairieS,b.busRep4cMairieS)}}}
 parentPort.postMessage(r)}
