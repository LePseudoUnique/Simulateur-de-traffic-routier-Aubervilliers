// Itinéraires du modèle v75 dans la ville (hors A86). node chemins.js tirage mode(peak|hpm|hps|offpeak) situation cas sortie.json
const fs=require('fs'),[,,T,MODE,SIT,CAS,OUT]=process.argv,V='/home/user/w/v75',ET=require(V+'/sources/etats.js');
let src=fs.readFileSync(V+'/sources/moteur_v75.js','utf8');
const r=(a,b)=>{if(src.split(a).length!==2)throw Error('ancre '+a);src=src.replace(a,()=>b)};
r('segFlow: segFlow,','segFlow: segFlow,Q:qTot.slice(),U:usageEdges.slice(),TT:curTt.slice(),BG:bg.slice(),CAP:cap.slice(),CAPF:capF.slice(),K:scaleMultAll,CH:CHZ,OPEN:Array.from(openEval),TM:tMove.slice(),JD:jDelEff.slice(),');
r('var curTt = new Float64Array(M);\n      var routeCost','var CHZ=new Map(),CHC=null;var curTt = new Float64Array(M);\n      var routeCost');
r('if (useTurnAug) chercherTous();','CHC=new Map(); if (useTurnAug) chercherTous();');
r('var curSt = dst, iCh = useTurnAug','if(!useTurnAug)throw Error("chemins");{var zz=[],fl=()=>{if(zz.length){zz.reverse();var kz=zz.join(" ");CHC.set(kz,(CHC.get(kz)||0)+wTrip);zz=[]}};for(var iz=chemDeb[dstObj.n];iz<chemFin[dstObj.n];iz++){if(ZONE[chemE[iz]])zz.push(chemE[iz]);else fl()}fl()}\n              var curSt = dst, iCh = useTurnAug');
r('for (var ej = 0; ej < M; ej++) {\n          usageEdges[ej]','CHZ.forEach((v,k)=>CHZ.set(k,v*keepW));CHC.forEach((v,k)=>CHZ.set(k,(CHZ.get(k)||0)+v*msaW));\n        for (var ej = 0; ej < M; ej++) {\n          usageEdges[ej]');
const d=JSON.parse(fs.readFileSync(V+'/sources/donnees_v75.json')),S0=d.sim,o=JSON.parse(fs.readFileSync(V+'/tirages/od_'+T+'.json'));
S0.od=o.od;S0.params.transit_equiv_units=+(+o.units).toFixed(4);const S=ET.sim(S0,S0.situations[SIT],null),N=S.nodes,E=S.edges;
const ZONE=E.map(e=>!!((N[e[0]][2]||N[e[1]][2])&&!(e[11]&2)));
const M=new Function('ZONE',src+';return createTrafficEngine')(ZONE)(S,d.cat.length);
if(CAS!=='ref'){const va=d.variantes.liste.find(v=>v.id===CAS&&v.brins);M.poserPlan(1,va?va.brins:null,va&&va.interdits)}
const t0=Date.now(),b=M.simulate(CAS==='ref'?0:1,MODE,[],false,false,false,S.params.wardrop_mode,'central'),e=b.ev;
const ch=[...e.CH].map(([k,v])=>[k.split(' ').map(Number),+(v*e.K).toFixed(3)]);const tot=ch.reduce((s,x)=>s+x[1],0),g=ch.filter(x=>x[1]>.05);
const F=new Float64Array(E.length);g.forEach(([c,q])=>c.forEach(i=>F[i]+=q));let a=0,bb=0,bg=0;ZONE.forEach((z,i)=>{if(z){a+=F[i]*E[i][4];bb+=e.U[i]*e.K*E[i][4];bg+=e.BG[i]*E[i][4]}});
console.log(T,MODE,CAS,'chemins',ch.length,'gardés',g.length,'voitures/h',Math.round(tot),'véh.km couverts',(a/bb).toFixed(3),'fond/ville',(bg/bb).toFixed(4),((Date.now()-t0)/1000).toFixed(0)+' s');
fs.writeFileSync(OUT,JSON.stringify({ch:g,q:ZONE.map((z,i)=>z?+(e.U[i]*e.K).toFixed(2):0),bg:ZONE.map((z,i)=>z?+e.BG[i].toFixed(2):0),tt:Array.from(e.TT,x=>+x.toFixed(2)),tm:Array.from(e.TM,x=>+x.toFixed(2)),jd:Array.from(e.JD,x=>+x.toFixed(2)),capf:Array.from(e.CAPF,x=>+x.toFixed(1)),cap:Array.from(e.CAP),open:e.OPEN}));
