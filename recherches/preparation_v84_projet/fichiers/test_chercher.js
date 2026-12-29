// « Chercher un plan » quand une rue est modifiée sans plan (v84). node chercher.js page.html ordi|tel
const {chromium,devices}=require('playwright');(async()=>{const[,,F,Q='ordi']=process.argv,b=await chromium.launch(),p=await(await b.newContext(Q==='tel'?devices['iPhone 13']:{viewport:{width:1440,height:900}})).newPage();let ko=0,n=0;
const ok=(t,v,d='')=>{n++;if(!v)ko++;console.log(v?'ok ':'KO ',t,d)},w=async()=>{await p.waitForTimeout(300);await p.waitForFunction(()=>window.__bundle&&!document.body.classList.contains('busy'),null,{timeout:200000})},al=()=>p.locator('#al').innerText().catch(()=>''),ask=()=>p.locator('#ask').innerText(),sc=async k=>{await p.click('[data-m=sc]');await p.click(`[data-k="sc:${k}"]`);await w()};
p.on('pageerror',e=>ok('erreur de page',false,e.message));await p.goto('file://'+require('path').resolve(F));await w();
await sc(0);ok('rien à proposer sans modification',!/Aucun plan/.test(await al()));
await p.click('[data-m=ru]');await p.fill('#find','Auvry');await p.click('.hit >> nth=0');await p.waitForTimeout(300);await p.click('[data-a=ferme]');await w();if(await p.locator('body.grand').count())await p.click('#plein');else await p.click('#card .x').catch(()=>{});
ok('rue fermée sans plan : le bouton est là',/Aucun plan n'est choisi/.test(await al())&&await p.locator('[data-al=cher]').isVisible(),await al());
await sc(2);ok('plan de filtres : la page dit pourquoi',/Seuls les plans de sens uniques se recalculent/.test(await al())&&!await p.locator('[data-al=cher]').count());
await sc(0);await p.click('[data-al=cher]');await p.waitForTimeout(1500);ok('le calcul part, avec son avancement',/Actualisation/.test(await al()));
const t=Date.now();await p.waitForFunction(()=>/Plan à jour|a échoué/.test(document.getElementById('al').innerText),null,{timeout:900000});await w();
ok('plan trouvé',/Plan à jour/.test(await al()),Math.round((Date.now()-t)/1000)+' s. '+(await al()).replace(/\n/g,' '));ok('la phrase le dit',/sens uniques?/i.test(await ask()),(await ask()).replace(/\n/g,' '));
await sc(0);ok("retour sans plan : le bouton revient",await p.locator('[data-al=cher]').isVisible());
await p.click('[data-m=ru]');await p.click('[data-k=clr]');await w();ok('modification retirée : plus de bouton',!await p.locator('[data-al=cher]').count());
await b.close();console.log(n+' contrôles, '+ko+' échec(s)');process.exit(ko?1:0)})()
