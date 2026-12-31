/* Transit par type de rue (commune), 5 tirages. Usage : node local.js donnees_v61.json moteur.js dossier_od quartiers.json sortie.json
   Rues de quartier au sens du plan (hors tertiaires) et rues collectrices (tertiaires), véh-km par heure. */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads');const [,,D,E,O,Q,OUT]=process.argv;
if(isMainThread)Promise.all([0,1,2,3,4].map(t=>new Promise((ok,ko)=>new Worker(__filename,{argv:process.argv.slice(2),workerData:{t}}).on('message',ok).on('error',ko)))).then(R=>{fs.writeFileSync(OUT,JSON.stringify(R));
 for(const p of['peak','offpeak'])for(const k of['local','coll','locTot','collTot'])for(let s=1;s<4;s++){const a=R.map(r=>100*(r[p][s][k]/r[p][0][k]-1)),m=a.reduce((x,y)=>x+y)/5;console.log(p,k,'S'+s,m.toFixed(1),'±',Math.sqrt(a.reduce((x,y)=>x+(y-m)**2,0)/4).toFixed(1),'| S0',(R.reduce((x,r)=>x+r[p][0][k],0)/5).toFixed(0),'après',(R.reduce((x,r)=>x+r[p][s][k],0)/5).toFixed(0))}});
else{const d=JSON.parse(fs.readFileSync(D)),S=d.sim,T=JSON.parse(fs.readFileSync(Q)).troncons;if(w.t){const o=JSON.parse(fs.readFileSync(O+'/od_'+w.t+'.json'));S.od=o.od;S.params.transit_equiv_units=+o.units.toFixed(4)}
 const M=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')()(S,d.cat.length),len={},r={};S.edges.forEach(e=>{if(e[13]>=0&&(e[11]&8))len[e[13]]=e[4]/1000});
 const cl=d.cat.map((c,i)=>{const [a,b]=c.id.split('_').map(Number),t=T[Math.min(a,b)+'_'+Math.max(a,b)];return len[i]==null||c.struct||!t||!t.commune?null:t.axe?'coll':'local'});
 for(const p of['peak','offpeak']){r[p]=[];for(let s=0;s<4;s++){const e=M.simulate(s,p,[],false,false,false,S.params.wardrop_mode,undefined).ev,o={local:0,coll:0,locTot:0,collTot:0};cl.forEach((k,i)=>{if(!k)return;o[k]+=e.segTrFlow[i]*e.scaleMult*len[i];o[k==='local'?'locTot':'collTot']+=e.segFlow[i]*e.scaleMult*len[i]});r[p].push(o)}}
 parentPort.postMessage(r)}
