// parité : mêmes choix dans la v56 et dans la maquette
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const cwd=process.cwd();
const cfgs=[[0,'peak',0,0,0],[1,'peak',0,0,0],[2,'peak',0,0,0],[3,'offpeak',0,0,0],[2,'hpm',1,0,0],[3,'hps',1,0,0]];
await Promise.all([cfgs.slice(0,3),cfgs.slice(3)].map(async cs=>{const o=await b.newPage(),n=await b.newPage();
 await o.goto('file://'+cwd+'/'+process.argv[2]+'/page.html');await n.goto('file://'+cwd+'/'+process.argv[2]+'/maquette.html');await o.waitForFunction(()=>/Synthèse/.test(document.getElementById('cstats').innerText),null,{timeout:60000});
 await n.waitForFunction(()=>window.__bundle&&!document.body.classList.contains('busy'),null,{timeout:60000});
 for(const [sc,prd,l,r,p] of cs){
  await o.evaluate(([sc,prd,l,r,p])=>{document.querySelector(`input[name=sc][value="${sc}"]`).checked=true;document.querySelector(`input[name=prd][value=${prd}]`).checked=true;document.getElementById('l15_on').checked=!!l;document.getElementById('rep_ow_on').checked=!!r;const x=document.getElementById('rep_parvis_on');x.checked=!!p;document.querySelector('input[name=sc]:checked').dispatchEvent(new Event('change',{bubbles:true}))},[sc,prd,l,r,p]);
  const t=await o.evaluate(()=>document.getElementById('cstats').innerText);
  await n.click('[data-m=sc]');await n.click(`[data-k="sc:${sc}"]`);await n.click('[data-m=prd]');await n.click(`[data-k="prd:${prd}"]`);
  for(const [k,v] of [['l15',l],['rep',r]]){if(await n.evaluate(k=>!!__S[k],k)!==!!v){await n.click('[data-m=pj]');await n.click(`[data-k=${k}]`);await n.keyboard.press('Escape')}}
  await n.waitForTimeout(100);await n.waitForFunction(()=>!document.body.classList.contains('busy'),null,{timeout:60000});
  const v=await n.evaluate(()=>{const e=__bundle.ev,s=__bundle.shares;return [...e.times.map(Math.round),Math.round(e.transitCommuneS),Math.round(e.allWeighted),Math.round(e.vehKmUrbainH),Math.round(e.vkmTrQuartiers)]});
  const old=[...t.matchAll(/\t(\d+) s/g)].map(m=>+m[1]);const nb=x=>x&&+x[1].replace(/[^\d]/g,'');
  const km=nb(t.match(/Activité sur voirie urbaine :\s*([\d\s\u202f\u00a0]+) km/)),q=nb(t.match(/([\d\s\u202f\u00a0]+) km cumulés\/h sur voirie locale/));
  const O=[old[0],old[2],old[3],old[4],old[1],old[6],km,q];console.log(sc,prd,l,r,p,JSON.stringify(O)===JSON.stringify(v)?'IDENTIQUE':'DIFF',JSON.stringify(O),JSON.stringify(v))}}));await b.close()})()
