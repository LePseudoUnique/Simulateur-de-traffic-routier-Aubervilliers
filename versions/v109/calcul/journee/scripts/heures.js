// Équilibre du modèle v75 (moteur inchangé) pour des niveaux de trafic donnés. node heures.js tirage "k1,k2,..." situation cas sortie.json [iters]
const fs=require('fs'),[,,T,KS,SIT,CAS,OUT,IT]=process.argv,V='/home/user/w/v75',ET=require(V+'/sources/etats.js');
const src=fs.readFileSync(V+'/sources/moteur_v75.js','utf8'),d=JSON.parse(fs.readFileSync(V+'/sources/donnees_v75.json')),S0=d.sim,o=JSON.parse(fs.readFileSync(V+'/tirages/od_'+T+'.json'));
S0.od=o.od;S0.params.transit_equiv_units=+(+o.units).toFixed(4);const J=S0.params.offpeak_demand_factor/S0.params.peak_demand_factor;
const F=new Function(src+';return createTrafficEngine')(),out={};
for(const k of KS.split(',').map(Number)){const S=ET.sim(S0,S0.situations[SIT],null);S.params={...S.params,peak_demand_factor:S0.params.peak_demand_factor*k};if(IT)S.params.bpr_iters=S.params.offpeak_iters=+IT;
 S.edges.forEach((e,i)=>{const a=S0.edges[i][17],b=S0.edges[i][18];e[18]=k>=J?a+(b-a)*(k-J)/(1-J):a*k/J});
 const t0=Date.now(),M=F(S,d.cat.length);if(CAS!=='ref')M.poserPlan(1,(d.variantes.liste.find(v=>v.id===CAS)||{}).brins||null);
 const b=M.simulate(CAS==='ref'?0:1,'peak',[],false,false,false,S.params.wardrop_mode,'central'),e=b.ev;
 out[k]={q:Array.from(e.usageEdges,x=>+(x*e.scaleMult).toFixed(1)),tt:Array.from(e.tt,x=>+Math.min(9999,x).toFixed(1)),int:e.times[3],ms:Date.now()-t0}}
fs.writeFileSync(OUT,JSON.stringify(out));console.log(T,Object.entries(out).map(([k,v])=>k+':'+Math.round(v.int)+'s/'+v.ms+'ms').join(' '));
