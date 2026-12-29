// durée du recalcul dans la vraie page. node page.js <page.html> [facteur de ralentissement]
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERREUR',e.message));
const wt=async()=>{await p.waitForTimeout(150);await p.waitForFunction(()=>window.__bundle&&!document.body.classList.contains('busy'),null,{timeout:100000})};
const t0=Date.now();await p.goto('file://'+process.argv[2]);await wt();const o=Date.now()-t0;await p.click('[data-m=sc]');const t1=Date.now();await p.click('[data-k="sc:1"]');await wt();const s=Date.now()-t1;
await p.click('[data-m=ru]');await p.fill('#find','victor hugo');await p.click('.hit >> nth=0');await p.waitForTimeout(300);await p.click('[data-a=ferme]');await wt();await p.click('#card .x');
const t=Date.now();await p.click('[data-al=calc]');await p.waitForFunction(()=>document.querySelector('#al [data-al=pub]')||/échoué/.test(document.getElementById('al').textContent),null,{timeout:400000});const r=Date.now()-t;await wt();
console.log(process.argv[2].split('/').pop(),'ouverture',o,'ms | sens uniques',s,'ms | recalcul',r,'ms');console.log(await p.evaluate(()=>JSON.stringify([S.plan.brins.length,S.plan.brins.join().slice(0,60),S.plan.cmp])).catch(e=>'S inaccessible'));console.log((await p.locator('#al>div').allTextContents()).join(' / '));await b.close()})()
