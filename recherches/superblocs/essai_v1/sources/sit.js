// parité + effet de la fermeture de l'avenue de la République, moteur v72 (provisoire), 4 tirages
const L=require('./eng.js');(async()=>{const P=L.pool(4),S=L.S(),E=S.edges;
const F=E.map((e,i)=>i).filter(i=>(E[i][2]&1)&&(S.names[E[i][14]]==='Rue Ferragus'||[[435,2381],[2381,432]].some(([a,b])=>E[i][0]===a&&E[i][1]===b||E[i][0]===b&&E[i][1]===a)));
console.log('fermés',F.map(i=>i+':'+S.names[E[i][14]]));const x=await P.ev({b:F},[0,1,2,3]);console.log('fermeture : transit quartier, durée, voitures',x.m,x.r);
const m=L.mot(0),z=L.ev?0:0;P.fin();
const r0=m.evalPlan([],L.C0),r1=m.evalPlan(F,L.C0);const g={};E.forEach((e,i)=>{const n=S.names[e[14]];if(!S.nodes[e[0]][2])return;const d=(r1.tr[i]-r0.tr[i])*e[4];g[n]=(g[n]||0)+d});console.log(Object.entries(g).sort((a,b)=>b[1]-a[1]).slice(0,12).map(x=>x[0]+' '+x[1].toFixed(0)))})()
