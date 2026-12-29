/* Mesure chaque position des curseurs sur 5 tirages (0 à 4), heure de pointe. node grille.js donnees_page.json moteur.js tirages sortie.json [seuls]
   Sortie : { "su.fi.v20": { q:[moyenne, écart type, part des tirages d'accord, valeurs des 5 tirages], vcom, loc, int } }. Reprend un calcul interrompu. */
const fs=require('fs'),{Worker,isMainThread,parentPort}=require('worker_threads'),ET=require('./etats.js'),OPT=require('./optim.js'),DOSE=require('./dosage.js'),[,,D,E,T,OUT,MODE]=process.argv,SIT=process.env.SIT||'aujourdhui';
const K=['q','vcom','loc','int'];
if(isMainThread){const X=JSON.parse(fs.readFileSync(D)).dose,BR=OUT+'.brut',R=fs.existsSync(BR)?JSON.parse(fs.readFileSync(BR)):{},file=[],P=[];
 for(let v=0;v<3;v++)for(let f=0;f<X.filtres.length;f++)for(let s=0;s<=X.su.length;s++){const n=(s>0)+(f>0)+(v>0);if(n&&(MODE!=='seuls'||n===1))P.push([n,[s,f,v]])}
 /* positions seules d'abord, puis les mélanges autour de 9 et 12 rues. MODE = principal : on s'arrête là */
 const rg=([n,p])=>n===1?0:[9,12].includes(p[0])?1:2;P.sort((a,b)=>rg(a)-rg(b));if(MODE==='principal')P.splice(P.findIndex(x=>rg(x)===2));if(MODE==='sans_su')P.splice(0,P.length,...P.filter(x=>!x[1][0]));for(const[,p]of P)for(let t=0;t<5;t++)if(R[p.join('.')]?.[t]==null)file.push({p,t});
 const tot=file.length,t0=Date.now();let n=0;const fin=()=>{const o={};for(const k in R){const l=R[k];if(l.filter(Boolean).length<5)continue;o[k]=Object.fromEntries(K.map(q=>{const a=l.map(x=>x[q]),m=a.reduce((x,y)=>x+y)/5,s=Math.sqrt(a.reduce((x,y)=>x+(y-m)**2,0)/4);return[q,[+m.toFixed(2),+s.toFixed(2),a.filter(x=>Math.sign(x)===Math.sign(m)).length/5,...(q==='q'||q==='int'?[a.map(x=>+x.toFixed(1))]:[])]]}))}fs.writeFileSync(BR,JSON.stringify(R));fs.writeFileSync(OUT,JSON.stringify(o));return o};
 for(let i=0;i<4;i++){const w=new Worker(__filename,{argv:process.argv.slice(2)}),go=()=>{if(!file.length)return w.terminate();const t=w.t;let j=file.findIndex(x=>x.t===t);if(j<0)j=0;const x=file.splice(j,1)[0];w.t=x.t;w.postMessage(x)};w.t=i;
  w.on('message',({p,t,r})=>{(R[p.join('.')]??=[])[t]=r;if(++n%40===0||n===tot){fin();console.log(`${n}/${tot} ${Math.round((Date.now()-t0)/1e3)}s`)}go()});w.on('error',e=>{throw e});go()}
}else{const d=JSON.parse(fs.readFileSync(D)),S=ET.sim(d.sim,d.sim.situations[SIT]),F=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')(),len={};S.edges.forEach(e=>{if(e[13]>=0&&e[11]&8)len[e[13]]=e[4]/1000});let M=null,T0=-1;
 const pc=(a,b)=>100*(a/b-1),km=z=>d.petitesRues.reduce((s,i)=>s+z.segFlow[i]*z.scaleMult*len[i],0);
 parentPort.on('message',({p,t})=>{if(t!==T0){const o=JSON.parse(fs.readFileSync(T+'/od_'+t+'.json'));M=F({...S,od:o.od,params:{...S.params,transit_equiv_units:+(+o.units).toFixed(4)}},d.cat.length,{page:true});T0=t}
  M.poserDose(1,DOSE.plan(S,d.dose,OPT,{su:p[0],fi:p[1],v20:p[2]}));const b=M.simulate(1,'peak',[],false,false,false,S.params.wardrop_mode,'central'),e=b.ev,z=b.refS0;
  parentPort.postMessage({p,t,r:{q:pc(e.vkmTrQuartiers,z.vkmTrQuartiers),vcom:pc(e.vehCommuneH,z.vehCommuneH),loc:pc(km(e),km(z)),int:pc(e.times[3],z.times[3])}})})}
