/* Solidité des résultats (v73) : chaque jeu d'hypothèses est simulé sur 5 tirages, ville d'aujourd'hui, heure de pointe.
   node sensibilite73.js jeux.json moteur.js plan.json rendus.json sortie.json
   jeux.json = [{nom, note, donnees, tirages, gps, cap, retard, fond, lent, params}] : gps = part du transit guidée (0 à 1), cap = facteur sur les capacités, retard = facteur sur les retards relevés sur les bus. */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads'),ET=require('./etats.js'),L=f=>JSON.parse(fs.readFileSync(f));
const [,,J,E,PL,REN,OUT]=process.argv,CAS=[1,2,3,4,5];
if(isMainThread){const jeux=L(J),file=[],R=jeux.map(()=>[]);jeux.forEach((_,j)=>{for(let t=0;t<5;t++)file.push({j,t})});let n=0;const tot=file.length,t0=Date.now();
 const st=a=>{const m=a.reduce((x,y)=>x+y)/a.length;return[m,Math.sqrt(a.reduce((x,y)=>x+(y-m)**2,0)/(a.length-1))]},P=L(jeux[0].donnees).sim.params;
 const fin=()=>{const o={n_configs:jeux.length,by_sc:{},jeux:jeux.map((x,j)=>({nom:x.nom,note:x.note||'',base:st(R[j].map(r=>r.q0)).map(v=>+v.toFixed(0)),r:Object.fromEntries(CAS.map(c=>[c,{q:st(R[j].map(r=>r[c].q)).map(v=>+v.toFixed(1)),int:st(R[j].map(r=>r[c].int)).map(v=>+v.toFixed(1))}]))}))};
  for(const c of CAS){let tr=0,q=0,h=0,g=0;jeux.forEach((_,j)=>{const m=k=>st(R[j].map(r=>r[c][k]))[0],a=m('trc')>=P.bilan_min_tr_pen_pct||m('vcom')<=-P.bilan_min_veh_com_drop_pct||m('byp')>=P.bilan_min_bypass_gain_pts,b=m('q')<=-P.bilan_min_quartiers_drop_pct,d=m('int')<=P.bilan_max_interne_pen_pct&&m('loc')<=P.bilan_max_desserte_pen_pct&&m('sort')<=P.bilan_max_sortant_pen_pct;tr+=a;q+=b;h+=d;g+=a&&b&&d});const p=x=>+(100*x/jeux.length).toFixed(1);o.by_sc[c]={tr_pct:p(tr),q_pct:p(q),hab_pct:p(h),glob_pct:p(g),tag:p(g)>=80?'ROBUSTE':p(g)>=50?'CONDITIONNEL':'FRAGILE'}}
  fs.writeFileSync(OUT,JSON.stringify(o));o.jeux.forEach(x=>console.log(x.nom.padEnd(44),'S0',x.base.join('±'),CAS.map(c=>c+': '+x.r[c].q.join('±')+' / '+x.r[c].int[0]).join(' | ')));console.log(JSON.stringify(o.by_sc))};
 const go=()=>{const x=file.shift();if(!x)return;new Worker(__filename,{argv:process.argv.slice(2),workerData:{jeu:jeux[x.j],t:x.t}}).on('message',m=>{R[x.j][x.t]=m;process.stderr.write(`${++n}/${tot} ${Math.round((Date.now()-t0)/1e3)}s\n`);if(n===tot)fin();else go()}).on('error',e=>{throw e})};for(let i=0;i<4;i++)go()}
else{const{jeu,t}=w,r={},pc=(a,b)=>100*(a/b-1);for(const eq of[0,1]){const d=L(jeu.donnees),S0=d.sim,o=L(jeu.tirages+'/od_'+t+'.json');S0.od=o.od;S0.params.transit_equiv_units=+(+o.units).toFixed(4);
  /* part guidée par GPS : tirage régulier et reproductible parmi les trajets de transit */
  if(jeu.gps!=null)S0.od.transit_pur.forEach((x,i)=>{x[7]=((i*0.6180339887)%1)<jeu.gps?1:0});
  if(jeu.cap)S0.edges.forEach(e=>{e[15]*=jeu.cap;e[16]*=jeu.cap;if(e[22]>0)e[22]*=jeu.cap});if(jeu.retard!=null)S0.edges.forEach(e=>{e[19]*=jeu.retard});
  /* fond = autre estimation du trafic régional par tronçon ; lent = facteur sur la lenteur des rues étroites ; params = réglages du modèle remplacés */
  if(jeu.fond){const f=L(jeu.fond);S0.edges.forEach((e,i)=>{if(f[i]){e[17]=f[i][0];e[18]=f[i][1]}})}if(jeu.lent!=null)S0.edges.forEach(e=>{e[21]*=jeu.lent});if(jeu.params)Object.assign(S0.params,jeu.params);
  const S=ET.sim(S0,S0.situations.aujourdhui,eq?L(REN):null),M=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')()(S,d.cat.length);if(!eq)M.poserPlan(1,L(PL).b);
  for(const c of eq?[4,5]:[1,2,3]){const b=M.simulate(eq?c-2:c,'offpeak'===jeu.per?'offpeak':'peak',[],false,false,false,S.params.wardrop_mode,'central'),e=b.ev,z=b.refS0,h=b.shares,l=y=>h[1]*y.times[1]+h[2]*y.times[2]+h[3]*y.times[3];r.q0=z.vkmTrQuartiers;r[c]={q:pc(e.vkmTrQuartiers,z.vkmTrQuartiers),int:pc(e.times[3],z.times[3]),sort:pc(e.times[1],z.times[1]),loc:pc(l(e),l(z)),vcom:pc(e.vehCommuneH,z.vehCommuneH),trc:pc(e.transitCommuneS,z.transitCommuneS),byp:100*(z.trCrossShare-e.trCrossShare)}}}
 parentPort.postMessage(r)}
