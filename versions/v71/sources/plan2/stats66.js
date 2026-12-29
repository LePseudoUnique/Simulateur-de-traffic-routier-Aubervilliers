/* Moyennes et verdicts sur 5 tirages, mêmes formules que le script de calcul (evaluate_bilan_verdicts).
   node stats66.js donnees.json moteur.js dossier_tirages sortie.json */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads'),[,,D,E,O,OUT]=process.argv,NIV=['prudent','central','optimiste'],PER=[['off','offpeak'],['pk','peak']];
if(isMainThread){const d=JSON.parse(fs.readFileSync(D)),P=d.sim.params,file=[0,1,2,3,4],R=[];let n=0;
 const sup=([m,s],x)=>m+1.65*s<=x?'OK':m-1.65*s>x?'NON':'INSIG.',inf=([m,s],x)=>m-1.65*s>=x?'OK':m+1.65*s<x?'NON':'INSIG.';
 const fin=()=>{const o={};for(const v of NIV){o[v]={};for(const[p]of PER){o[v][p]={};for(const s of[2,3]){const st=k=>{const a=R.map(r=>r[v][p][s][k]),m=a.reduce((x,y)=>x+y)/5;return[m,Math.sqrt(a.reduce((x,y)=>x+(y-m)**2,0)/4)]},c={};
  for(const k of['int','int_rest','report_int','sort','ent','loc','vcom','q','trc'])[c[k+'_m'],c[k+'_sd']]=st(k).map(x=>+x.toFixed(2));
  const e=k=>{const[m,z]=st(k);return[m,z/Math.sqrt(5)]},t=[inf(e('trc'),P.bilan_min_tr_pen_pct),sup(e('vcom'),-P.bilan_min_veh_com_drop_pct),inf(e('byp'),P.bilan_min_bypass_gain_pts)],h=[sup(e('int'),P.bilan_max_interne_pen_pct),sup(e('loc'),P.bilan_max_desserte_pen_pct),sup(e('sort'),P.bilan_max_sortant_pen_pct)];
  c.int_verdict=h[0];c.v_tr=t.includes('OK')?'OK':t.includes('INSIG.')?'INSIG.':'NON';c.v_q=sup(e('q'),-P.bilan_min_quartiers_drop_pct);c.v_h=h.includes('NON')?'NON':h.includes('INSIG.')?'INSIG.':'OK';const a=[c.v_tr,c.v_q,c.v_h];c.v_glob=a.includes('NON')?'NON':a.includes('INSIG.')?'INSIG.':'OK';o[v][p][s]=c;
  const M=d.sim.niveaux_velo.multiseed[v][p][s];if(process.argv[6]){const x=Object.keys(c).filter(k=>typeof c[k]==='number'?Math.abs(c[k]-M[k])>.1:c[k]!==M[k]);console.log(v,p,s,x.length?'ECART '+x.map(k=>k+' '+c[k]+'/'+M[k]):'identique au publié')}else console.log(v,p,s,'q',c.q_m,'±',c.q_sd,'int',c.int_m,'±',c.int_sd,'vcom',c.vcom_m,c.v_tr,c.v_q,c.v_h)}}}
  fs.writeFileSync(OUT,JSON.stringify(o))};
 const go=()=>{if(!file.length)return;const t=file.shift();new Worker(__filename,{argv:process.argv.slice(2),workerData:{t}}).on('message',m=>{R[t]=m;if(++n===5)fin();else go()}).on('error',e=>{throw e})};for(let i=0;i<4;i++)go()}
else{const d=JSON.parse(fs.readFileSync(D)),S=d.sim,o=JSON.parse(fs.readFileSync(O+'/od_'+w.t+'.json'));if(w.t){S.od=o.od;S.params.transit_equiv_units=+(+o.units).toFixed(4)}
 const M=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')()(S,d.cat.length),r={},pc=(a,b)=>100*(a/b-1);
 for(const v of NIV){r[v]={};for(const[p,m]of PER){r[v][p]={};for(const s of[2,3]){const b=M.simulate(s,m,[],false,false,false,S.params.wardrop_mode,v),e=b.ev,z=b.refS0,h=b.shares,l=x=>h[1]*x.times[1]+h[2]*x.times[2]+h[3]*x.times[3];
  r[v][p][s]={int:pc(e.times[3],z.times[3]),int_rest:pc(e.timesRestants[3],z.timesRestants[3]),report_int:100*(1-e.partRestante[3]),sort:pc(e.times[1],z.times[1]),ent:pc(e.times[2],z.times[2]),loc:pc(l(e),l(z)),vcom:pc(e.vehCommuneH,z.vehCommuneH),q:z.vkmTrQuartiers>=.5?pc(e.vkmTrQuartiers,z.vkmTrQuartiers):0,trc:pc(e.transitCommuneS,z.transitCommuneS),byp:100*(z.trCrossShare-e.trCrossShare)}}}}
 parentPort.postMessage(r)}
