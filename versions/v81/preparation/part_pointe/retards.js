/* Retard propre à chaque rue relevé sur les horaires de bus (v80) : retard des bus moins retard que donnent déjà les feux et les files, aux débits réglés sur les comptages.
   node retards.js donnees_page.json moteur.js etats.js dossier_tirages hop.json facteur_defaut|- retards_reference.json|- sortie.json|- [local_ref_equiv_units]
   Méthode de preparation/files_attente_v69/direct.js, appliquée au moteur de la v73. facteur_defaut : part du retard moyen donnée aux rues sans bus. */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:t}=require('worker_threads'),[,,DON,MOT,ETA,T,HOP,DEF,REF,OUT,LOC]=process.argv,L=f=>JSON.parse(fs.readFileSync(f));
if(!isMainThread){const d=L(DON),S=d.sim,o=L(T+'/od_'+t+'.json');S.od=o.od;S.params.transit_equiv_units=+(+o.units).toFixed(4);if(LOC)S.params.local_ref_equiv_units=+LOC;
 const R=S.edges.map(e=>e[19]);const n=S.edges.length,ET=require(require('path').resolve(ETA));const r={};
 for(const av of[1,0]){const S2={...S,edges:S.edges.map(e=>{const x=e.slice();if(!av)x[19]=0;return x})},net=ET.sim(S2,S2.situations.rouverte,null);
  const x=new Function(fs.readFileSync(MOT,'utf8')+';return createTrafficEngine')()(net,d.cat.length).simulate(1,'peak',[],false,false,false,S.params.wardrop_mode,'central');
  const p=x.refS0,M=new Function(fs.readFileSync(MOT,'utf8')+';return createTrafficEngine')()(net,d.cat.length).simulate(1,'offpeak',[],false,false,false,S.params.wardrop_mode,'central').refS0;
  r[av]={peak:{tt:Array.from(p.tt).slice(0,n),q:Array.from(p.usageEdges,y=>y*p.scaleMult).slice(0,n)},off:{tt:Array.from(M.tt).slice(0,n),q:Array.from(M.usageEdges,y=>y*M.scaleMult).slice(0,n)}}}
 parentPort.postMessage(r)}
else(async()=>{const d=L(DON),E=d.sim.edges,H=L(HOP),R=await Promise.all([0,1,2,3,4].map(k=>new Promise((ok,ko)=>new Worker(__filename,{argv:process.argv.slice(2),workerData:k}).on('message',ok).on('error',ko))));
 const mo=(av,m,k,i)=>R.reduce((s,r)=>s+Math.min(k==='tt'?600:1e9,r[av][m][k][i]),0)/5,X={};for(const av of[1,0])for(const m of['peak','off'])X[av+m]=E.map((e,i)=>({D:Math.max(0,mo(av,m,'tt',i)-e[4]/(e[5]/3.6)-e[7]),q:mo(av,m,'q',i)}));
 const n=E.length,num=Array(n).fill(0),den=Array(n).fill(0),A={};
 for(const h of H){const B=Object.entries(h.brins).filter(([i,x])=>x>.2*E[i][4]),L=B.reduce((s,[,x])=>s+x,0);if(!L)continue;let D=0,q=0;
  for(const[m,c]of[['peak','pointe'],['off','creuse']]){const f=av=>B.reduce((s,[i,x])=>s+X[av+m][i].D*Math.min(1,x/E[i][4]),0),md=f(0);D+=h[c]-md;q+=B.reduce((s,[i,x])=>s+X['0'+m][i].q*x,0)/L;const a=A[c]??=[0,0,0,0];a[0]+=h[c];a[1]+=md;a[2]+=f(1);a[3]+=h.m}
  for(const[i,x]of B){num[i]+=D/L/Math.max(200,q)*x;den[i]+=x}}
 for(const c in A)console.log(c.padEnd(7),'s/km : bus',(1e3*A[c][0]/A[c][3]).toFixed(0),'| modèle sans retard relevé',(1e3*A[c][1]/A[c][3]).toFixed(0),'| avec le retard actuel',(1e3*A[c][2]/A[c][3]).toFixed(0));
 const cap=e=>Math.max(50,e[15]),a=E.map((e,i)=>den[i]?num[i]/den[i]:null),b=[];E.forEach((e,i)=>{if(den[i])b.push([Math.max(-1,a[i])*cap(e),den[i]])});const w=b.reduce((s,x)=>s+x[1],0),moy=Math.max(0,b.reduce((s,x)=>s+x[0]*x[1],0)/w);
 console.log('brins mesurés',b.length,'moyenne',moy.toFixed(4));const def=DEF==='-'?1:+DEF,o=E.map((e,i)=>e[11]&2?0:Math.min(.3,den[i]?Math.max(0,a[i]*e[4]):def*moy*e[4]/cap(e)));
 if(REF!=='-'){let s=[],u=[];E.forEach((e,i)=>{if(e[11]&2||!e[19])return;if(den[i])s.push([o[i],e[19]]);else u.push(e[19]*cap(e)/e[4]/moy)});const c=l=>{const m=k=>l.reduce((s,x)=>s+x[k],0)/l.length,p=m(0),q=m(1);return l.reduce((s,x)=>s+(x[0]-p)*(x[1]-q),0)/Math.sqrt(l.reduce((s,x)=>s+(x[0]-p)**2,0)*l.reduce((s,x)=>s+(x[1]-q)**2,0))};u.sort((x,y)=>x-y);
  console.log('contre les retards en place : brins de bus',s.length,'lien',c(s).toFixed(4),'somme',s.reduce((q,x)=>q+x[0],0).toFixed(3),'contre',s.reduce((q,x)=>q+x[1],0).toFixed(3),'| autres rues, facteur en place (quantiles)',[.1,.5,.9].map(k=>u[Math.floor(k*u.length)].toFixed(4)).join(' '))}
 if(OUT!=='-')fs.writeFileSync(OUT,JSON.stringify(Object.fromEntries(o.map((v,i)=>[i,[+v.toFixed(5),1]]).filter(x=>x[1][0]>1e-5))))})();
