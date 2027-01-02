// node mes.js tirage sortie masque... : même calcul que les résultats publiés (situations.js), pour des états partiels
const fs=require('fs'),{d,net,su,ET,RUES}=require('./lib.js'),F=new Function(fs.readFileSync(__dirname+'/v/sources/moteur.js','utf8')+';return createTrafficEngine')();
const DOSE=require('./v/sources/dosage.js'),{OPT}=require('./lib.js');
const t=+process.argv[2],masques=process.argv.slice(4).map(Number);
const S={...net,params:{...net.params}};if(t){const o=JSON.parse(fs.readFileSync(`${__dirname}/v/tirages/od_${t}.json`));S.od=o.od;S.params.transit_equiv_units=+(+o.units).toFixed(4);}
const M=F(S,d.cat.length,{page:true}),LR=RUES.liste(d.cat,net.edges,net.nodes),R={};
const len={};net.edges.forEach(e=>{if(e[13]>=0&&e[11]&8)len[e[13]]=e[4]/1000;});
const pet=z=>d.petitesRues.reduce((s,i)=>s+z.segFlow[i]*z.scaleMult*len[i],0),pc=(a,b)=>100*(a/b-1);
for(const m of masques){let x;
 if(m===4095&&process.env.PUB){const v=d.variantes.liste.find(v=>v.id===d.variantes.defaut);M.poserDose(1,null);M.poserPlan(1,v.brins,v.interdits);}
 else{const P=DOSE.plan(net,{...d.dose,su:su.filter((_,i)=>m>>i&1)},OPT,{su:su.filter((_,i)=>m>>i&1).length,fi:0,v20:0,brinsF:[]});P.parts[0]=P.parts[0]*su.filter((_,i)=>m>>i&1).length/12;M.poserDose(1,P);if(t===0&&P.saute.length)console.log('refusées',m,P.saute);}
 x=M.simulate(1,'peak',[],false,false,false,S.params.wardrop_mode||'symetrique','central');const e=x.ev,r=x.refS0;
 R[m]={q:pc(e.vkmTrQuartiers,r.vkmTrQuartiers),vcom:pc(e.vehCommuneH,r.vehCommuneH),loc:pc(pet(e),pet(r)),int:pc(e.times[3],r.times[3]),a:RUES.moyennes(LR,i=>e.segFlow[i]*e.scaleMult),r:RUES.moyennes(LR,i=>r.segFlow[i]*r.scaleMult)};}
fs.writeFileSync(process.argv[3],JSON.stringify(R));console.log(t,Object.entries(R).map(([m,x])=>m+': q '+x.q.toFixed(1)+' int '+x.int.toFixed(2)+' vcom '+x.vcom.toFixed(2)).join(' | '));
