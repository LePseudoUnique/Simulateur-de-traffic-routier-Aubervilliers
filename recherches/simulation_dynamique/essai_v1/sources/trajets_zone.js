// Débits et itinéraires de la v71 dans la zone d'essai, heure de pointe, plan actuel (scénario 0).
// node trajets_zone.js dossier_v71 rayon_m tirage sortie.json
const fs=require('fs'),[,,V,RAY,T,OUT]=process.argv;
let src=fs.readFileSync(V+'/sources/moteur_v71.js','utf8');
const r=(a,b)=>{if(src.split(a).length!==2)throw Error('ancre '+a);src=src.replace(a,b)};
r('segFlow: segFlow,','segFlow: segFlow,Q:qTot.slice(),TT:curTt.slice(),BG:bg.slice(),CAP:cap.slice(),CAPF:capF.slice(),FEU:aFeu.slice(),K:scaleMultAll,CH:CHZ,OPEN:Array.from(openEval),');
r('var curTt = new Float64Array(M);\n      var routeCost','var CHZ=new Map(),CHC=null;var curTt = new Float64Array(M);\n      var routeCost');
r('if (useTurnAug) chercherTous();','CHC=new Map(); if (useTurnAug) chercherTous();');
r('var curSt = dst, iCh = useTurnAug','if(!useTurnAug)throw Error("chemins");{var zz=[],fl=()=>{if(zz.length){zz.reverse();var kz=zz.join(" ");CHC.set(kz,(CHC.get(kz)||0)+wTrip);zz=[]}};for(var iz=chemDeb[dstObj.n];iz<chemFin[dstObj.n];iz++){if(ZONE[chemE[iz]])zz.push(chemE[iz]);else fl()}fl()}\n              var curSt = dst, iCh = useTurnAug');
r('for (var ej = 0; ej < M; ej++) {\n          usageEdges[ej]','CHZ.forEach((v,k)=>CHZ.set(k,v*keepW));CHC.forEach((v,k)=>CHZ.set(k,(CHZ.get(k)||0)+v*msaW));\n        for (var ej = 0; ej < M; ej++) {\n          usageEdges[ej]');
const d=JSON.parse(fs.readFileSync(V+'/sources/donnees_v71.json')),S=d.sim,o=JSON.parse(fs.readFileSync(V+'/tirages/od_'+T+'.json'));
S.od=o.od;S.params.transit_equiv_units=+(+o.units).toFixed(4);
const N=S.nodes,E=S.edges,c=N[394],m=(a)=>Math.hypot((N[a][0]-c[0])*111320,(N[a][1]-c[1])*111320*Math.cos(c[0]*Math.PI/180));
const NZ=new Set(RAY.split(",").map(Number)),ZONE=E.map(e=>NZ.has(e[0])&&NZ.has(e[1]));
const M=new Function('ZONE',src+';return createTrafficEngine')(ZONE)(S,d.cat.length);
const e=M.simulate(0,'peak',[],false,false,false,S.params.wardrop_mode,'central').ev;
const out={tirage:+T,k:e.K,aretes:[],chemins:[...e.CH].map(([k,v])=>[k.split(' ').map(Number),+(v*e.K).toFixed(3)]).filter(x=>x[1]>.05)};
E.forEach((x,i)=>{if(ZONE[i]&&e.OPEN[i])out.aretes.push({i,u:x[0],v:x[1],nom:x[14]>=0?S.names[x[14]]:'',long:x[4],kmh:x[6],vlibre:x[5],delai:x[7],voies:x[10],drap:x[11],q:e.Q[i],fond:e.BG[i],cap:e.CAP[i],capf:e.CAPF[i],feu:e.FEU[i],t:e.TT[i],retard_bus:x[19]||0})});
out.noeuds=Object.fromEntries([...new Set(out.aretes.flatMap(a=>[a.u,a.v]))].map(n=>[n,[N[n][0],N[n][1]]]));
fs.writeFileSync(OUT,JSON.stringify(out));
