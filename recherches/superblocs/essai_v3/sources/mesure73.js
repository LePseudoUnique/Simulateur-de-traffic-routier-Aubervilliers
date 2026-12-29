// node mesure73.js nom fichier : mesure d'un plan sur les tirages 0-4, 50 passages, deux fonds, trois situations, et charge des carrefours
const L=require('./outils73.js'),fs=require('fs'),TR=require('./traverse.js');const [,,F,SIT='aujourdhui']=process.argv;
(async()=>{const P=L.pool(4),pl=F==='p12'?{b:L.p12(),ban:[]}:JSON.parse(fs.readFileSync(F)),S=L.S0(SIT),E=S.edges,N=S.nodes;
 // plan établi sur aujourd'hui : fermetures déjà faites ignorées
 const sd=a=>{const m=a.reduce((x,y)=>x+y)/a.length;return Math.sqrt(a.reduce((x,y)=>x+(y-m)**2,0)/(a.length-1))};
 const x=await P.ev({b:pl.b,ban:pl.ban,it:50,det:1},[0,1,2,3,4],[0,1],SIT),o={plan:F,sit:SIT};
 for(const f of[0,1]){const r=x.r.filter((_,i)=>x.L[i][1]===f);for(const [k,n] of[[0,'transit'],[1,'duree'],[2,'voitures']])o[n+f]=[r.reduce((a,y)=>a+y[k],0)/5,sd(r.map(y=>y[k]))];o['detail'+f]=r.map(y=>+y[0].toFixed(1))}
 o.traverse=[TR([],[],SIT),TR(pl.b,pl.ban,SIT)];o.acces=[L.acces([],[],SIT).k,L.acces(pl.b,pl.ban,SIT).k];
 const C={'V. Hugo / F. Faure':[48.90857,2.37803],'Pont du Landy':[48.91529,2.37124],'Crèvecœur / Pasteur':[48.91948,2.38265],'Quatre-Chemins':[48.90363,2.39204]};o.charge={};
 for(const c in C){let b=null;E.forEach((e,i)=>{if(!(e[22]>0)||!S.plan.a[i])return;const n=N[e[1]];if(Math.hypot((n[0]-C[c][0])*111195,(n[1]-C[c][1])*73100)>70)return;const a=x.d.reduce((s,d)=>s+d.tot0[i],0)/10/e[22],z=x.d.reduce((s,d)=>s+d.tot[i],0)/10/e[22];if(!b||Math.max(a,z)>Math.max(...b.v))b={rue:S.names[e[14]],v:[a,z]}});if(b)o.charge[c]=[b.rue,...b.v.map(v=>+v.toFixed(2))]}
 console.log(JSON.stringify(o,(k,v)=>typeof v==='number'?+v.toFixed(1+(k==='charge')):v));P.fin()})()
