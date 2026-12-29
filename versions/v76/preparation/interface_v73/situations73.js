/* Résultats des trois situations de la ville sur 5 tirages (v73). Remplace stats66.js, indicateurs63.js, local.js et tirages.js.
   node situations73.js donnees.json moteur.js dossier_tirages quartiers.json carreaux.csv commerces.json rendus.json sortie.json [passages]
   Cas : 0 état seul (fermeture définitive), 1 sens uniques, 2-3 58 filtres sans et avec 20 km/h, 4-5 20 filtres sans et avec 20 km/h, r projet République (traversée rouverte seulement). */
const fs=require('fs'),{Worker,isMainThread,parentPort,workerData:w}=require('worker_threads'),ET=require('./etats.js');
const [,,D,E,O,Q,CAR,COM,REN,OUT,IT]=process.argv,NIV=['prudent','central','optimiste'],PER=[['pk','peak'],['off','offpeak']],X=a=>a*111195,Y=a=>a*73100,L=f=>JSON.parse(fs.readFileSync(f));
const CAS=k=>[...k==='definitive'?['0']:[],'1','2','3','4','5',...k==='rouverte'?['r']:[]];
if(isMainThread){const d=L(D),P=d.sim.params,segs=[...new Set(L(COM).commerces.map(c=>c[4]).filter(i=>i>=0))].sort((a,b)=>a-b),SIT=Object.keys(d.sim.situations),NT=+process.env.NT||5,R=[],file=[];
 for(let t=0;t<NT;t++)for(const k of SIT)for(const eq of[0,1])file.push({t,k,eq});
 const t0=Date.now();let n=0;const tot=file.length,W=Math.min(4,tot);
 const sup=([m,s],x)=>m+1.65*s<=x?'OK':m-1.65*s>x?'NON':'INSIG.',inf=([m,s],x)=>m-1.65*s>=x?'OK':m+1.65*s<x?'NON':'INSIG.';
 const ms=a=>{const m=a.reduce((x,y)=>x+y)/a.length;return[m,Math.sqrt(a.reduce((x,y)=>x+(y-m)**2,0)/(a.length-1))]};
 const fin=()=>{const o={n:NT,it:+IT||P.bpr_iters,sit:{}};for(const k of SIT){const T=Array.from({length:NT},(_,t)=>({a:R.find(r=>r.t===t&&r.k===k&&!r.eq),b:R.find(r=>r.t===t&&r.k===k&&r.eq)})),g=(x,p,c)=>x[c==='4'||c==='5'?'b':'a'][p][c],s=o.sit[k]={ms:{},ind:{n:NT},tir:{segs},transit:{},base:{}};Object.assign(s.ind,T[0].a.fixe);
  for(const v of NIV){s.ms[v]={};for(const[p]of PER){s.ms[v][p]={};for(const c of CAS(k)){const st=q=>ms(T.map(x=>g(x,p,c).ms[v][q])),z={};
   for(const q of['int','int_rest','report_int','sort','ent','loc','vcom','q','trc','bus','att'])[z[q+'_m'],z[q+'_sd']]=st(q).map(x=>+x.toFixed(2));
   const e=q=>{const[m,y]=st(q);return[m,y/Math.sqrt(NT)]},t=[inf(e('trc'),P.bilan_min_tr_pen_pct),sup(e('vcom'),-P.bilan_min_veh_com_drop_pct),inf(e('byp'),P.bilan_min_bypass_gain_pts)],h=[sup(e('int'),P.bilan_max_interne_pen_pct),sup(e('loc'),P.bilan_max_desserte_pen_pct),sup(e('sort'),P.bilan_max_sortant_pen_pct)];
   z.int_verdict=h[0];z.v_tr=t.includes('OK')?'OK':t.includes('INSIG.')?'INSIG.':'NON';z.v_q=sup(e('q'),-P.bilan_min_quartiers_drop_pct);z.v_h=h.includes('NON')?'NON':h.includes('INSIG.')?'INSIG.':'OK';const a=[z.v_tr,z.v_q,z.v_h];z.v_glob=a.includes('NON')?'NON':a.includes('INSIG.')?'INSIG.':'OK';s.ms[v][p][c]=z}}}
  for(const[p]of PER){s.ind[p]={};for(const c of CAS(k)){s.ind[p][c]={};const A=T.map(x=>g(x,p,c).ind);for(const q in A[0]){const a=A.map(r=>r[q]),[m,y]=ms(a);s.ind[p][c][q]=[+m.toFixed(2),+y.toFixed(2),+(a.filter(x=>Math.sign(x)===Math.sign(m)).length/NT).toFixed(2)]}}
   /* flux devant les commerces : colonne 0 = référence, 1 à 5 = aménagements, 6 = état seul */
   s.tir[p]=T.map(x=>['ref','1','2','3','4','5',...k==='definitive'?['0']:[]].map(c=>c==='ref'?x.a[p].ref:g(x,p,c).flux));
   s.transit[p]={};for(const q of['local','coll']){s.transit[p][q]={};for(const c of CAS(k)){const[m,y]=ms(T.map(x=>g(x,p,c).tq[q]));s.transit[p][q][c]=[+m.toFixed(1),+y.toFixed(1)]}}
   s.base[p]={};for(const q in T[0].a[p].base)s.base[p][q]=ms(T.map(x=>x.a[p].base[q])).map(x=>+x.toFixed(1))}
  console.log('\n'+k,JSON.stringify(s.base.pk));for(const c of CAS(k)){const z=s.ms.central.pk[c];console.log(' cas',c,'transit quartier',z.q_m,'±',z.q_sd,'| durée ville',z.int_m,'±',z.int_sd,'| bus',z.bus_m,'±',z.bus_sd,'| voitures',z.vcom_m,'| journée',s.ms.central.off[c].q_m,'|',z.v_tr,z.v_q,z.v_h)}}
  fs.writeFileSync(OUT,JSON.stringify(o))};
 const go=()=>{const j=file.shift();if(!j)return;new Worker(__filename,{argv:process.argv.slice(2),workerData:{...j,segs}}).on('message',m=>{R.push(m);n++;process.stderr.write(`${n}/${tot} ${Math.round((Date.now()-t0)/1000)}s\n`);if(n===tot)fin();else go()}).on('error',e=>{throw e})};for(let i=0;i<W;i++)go()}
else{const d=L(D),S0=d.sim,C=d.cat,T=L(Q).troncons;if(w.t){const o=L(O+'/od_'+w.t+'.json');S0.od=o.od;S0.params.transit_equiv_units=+(+o.units).toFixed(4)}if(+IT)S0.params.bpr_iters=S0.params.offpeak_iters=+IT;
 const S=ET.sim(S0,S0.situations[w.k],w.eq?L(REN):null),M=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')()(S,C.length),len={},mot={},bl=S.plan.bl;
 S.edges.forEach(e=>{if(e[13]>=0&&(e[11]&8)){len[e[13]]=e[4]/1000;if(e[11]&2)mot[e[13]]=1}});
 const V=C.map((c,i)=>i).filter(i=>len[i]&&!mot[i]),cl={},ct={};V.forEach(i=>{const[a,b]=C[i].id.split('_').map(Number),t=T[Math.min(a,b)+'_'+Math.max(a,b)];cl[i]=C[i].struct?'axe':t&&t.axe?'coll':'loc';if(!C[i].struct&&t&&t.commune)ct[i]=t.axe?'coll':'local'});
 const near=(la,lo,r)=>V.map(i=>{let m=1e9;const p=C[i].coords,a=X(la),b=Y(lo);for(let k=1;k<p.length;k++){const ax=X(p[k-1][0])-a,ay=Y(p[k-1][1])-b,dx=X(p[k][0])-X(p[k-1][0]),dy=Y(p[k][1])-Y(p[k-1][1]),t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy||1)));m=Math.min(m,Math.hypot(ax+t*dx,ay+t*dy))}return[i,m]}).filter(x=>x[1]<=r).sort((x,y)=>x[1]-y[1]).map(x=>x[0]);
 const car=fs.readFileSync(CAR,'utf8').replace(/^\ufeff/,'').trim().split(/\r?\n/).slice(1).map(l=>l.split(';').map(Number)).map(c=>({p:c[2],s:near(c[0],c[1],140)})).filter(c=>c.s.length),pop=car.reduce((s,c)=>s+c.p,0);
 const eco={};V.forEach(i=>C[i].pois.forEach(p=>{if(/\((school|kindergarten)/.test(p))(eco[p.split(' (')[0]]??=[]).push(i)}));const EC=Object.values(eco);
 const key=(c,r)=>(r?c.slice().reverse():c).map(q=>q.map(v=>v.toFixed(4))).join(),K={};C.forEach((c,i)=>{K[key(c.coords)]=i;K[key(c.coords,1)]=i});const z20=new Set(d.mod[3].filter(x=>x.col==='#16a34a').map(x=>K[key(x.c)]).filter(i=>i!=null));
 const acc=d.acc.filter(a=>a[2]>=2018),an=acc.map(a=>near(a[0],a[1],40)[0]).filter(i=>i!=null),yr=acc.map(a=>a[2]);
 const pc=(a,b)=>b>1e-9?100*(a/b-1):0,r={t:w.t,k:w.k,eq:w.eq,fixe:{ecoles:EC.length,victimes:an.length,victimes20:an.filter(i=>z20.has(i)).length,ans:[Math.min(...yr),Math.max(...yr)]},pk:{},off:{}};
 const wm=S.params.wardrop_mode,ref={off:M.simulate(1,'offpeak',[],false,false,false,wm,'central').refS0},f=(z,i)=>z.segFlow[i]*z.scaleMult*len[i],som=(z,k)=>V.reduce((s,i)=>s+(cl[i]===k?f(z,i):0),0),tq=(z,k)=>V.reduce((s,i)=>s+(ct[i]===k?z.segTrFlow[i]*z.scaleMult*len[i]:0),0),att=z=>Math.max(0,z.times[3]-z.timesVide[3]),/* un bus passe un filtre ou un couloir réservé sans file */bus=z=>bl.reduce((s,n,e)=>s+(n?n*(z.tt[e]<1e4?z.tt[e]:S.edges[e][4]/(S.edges[e][5]/3.6)+S.edges[e][7]):0),0);
 for(const c of CAS(w.k).filter(c=>(c==='4'||c==='5')===!!w.eq)){const sc=c==='r'?0:c==='4'?2:c==='5'?3:+c;for(const v of NIV){const x=M.simulate(sc,'peak',[],false,c==='r',c==='r',wm,v);ref.pk=x.refS0;
  for(const p of['pk','off']){const e=p==='pk'?x.ev:x.offEv,b=ref[p],h=x.shares,l=y=>h[1]*y.times[1]+h[2]*y.times[2]+h[3]*y.times[3],q=r[p][c]??={ms:{}};
   q.ms[v]={int:pc(e.times[3],b.times[3]),int_rest:pc(e.timesRestants[3],b.timesRestants[3]),report_int:100*(1-e.partRestante[3]),sort:pc(e.times[1],b.times[1]),ent:pc(e.times[2],b.times[2]),loc:pc(l(e),l(b)),vcom:pc(e.vehCommuneH,b.vehCommuneH),q:b.vkmTrQuartiers>=.5?pc(e.vkmTrQuartiers,b.vkmTrQuartiers):0,trc:pc(e.transitCommuneS,b.transitCommuneS),byp:100*(b.trCrossShare-e.trCrossShare),bus:pc(bus(e),bus(b)),att:pc(att(e),att(b))};
   if(v!=='central')continue;const ch=l=>{const y=l.reduce((s,i)=>s+f(b,i),0);return y<1e-3?0:l.reduce((s,i)=>s+f(e,i),0)/y-1},hh=car.map(y=>[y.p,ch(y.s)]),ec=EC.map(ch),hb=g=>100*hh.reduce((s,y)=>s+(g(y[1])?y[0]:0),0)/pop,hm=hb(y=>y<=-.1),hp=hb(y=>y>=.1),em=ec.filter(y=>y<=-.2).length,ep=ec.filter(y=>y>=.2).length;
   q.ind={loc:pc(som(e,'loc'),som(b,'loc')),coll:pc(som(e,'coll'),som(b,'coll')),axe:pc(som(e,'axe'),som(b,'axe')),q:q.ms[v].q,vcom:q.ms[v].vcom,int:q.ms[v].int,sort:q.ms[v].sort,hm,hp,hd:hm-hp,em,ep,ed:em-ep,bus:q.ms[v].bus,att:q.ms[v].att};
   q.tq={local:pc(tq(e,'local'),tq(b,'local')),coll:pc(tq(e,'coll'),tq(b,'coll'))};q.flux=w.segs.map(i=>Math.round(e.segFlow[i]*e.scaleMult))}}}
 for(const p of['pk','off']){const b=ref[p];if(!b)continue;r[p].ref=w.segs.map(i=>Math.round(b.segFlow[i]*b.scaleMult));r[p].base={q:b.vkmTrQuartiers,int:b.times[3],vcom:b.vehCommuneH,local:tq(b,'local'),coll:tq(b,'coll'),bus:bus(b)/60,att:att(b)}}
 parentPort.postMessage(r)}
