// node shot.js page sortie mode(ordi|tel) 
const { chromium } = require('playwright');const [,,F,O,Q]=process.argv;
(async()=>{const b=await chromium.launch();const p=await(await b.newContext(Q==='tel'?{viewport:{width:375,height:760},isMobile:true,hasTouch:true,deviceScaleFactor:2}:{viewport:{width:1470,height:900},deviceScaleFactor:2,colorScheme:'dark'})).newPage();
p.on('pageerror',e=>console.log('ERREUR',e.message));p.on('console',m=>m.type()==='error'&&console.log('console',m.text()));
const calme=async()=>{await p.waitForFunction(()=>window.__bundle&&!document.body.classList.contains('busy'),null,{timeout:90000});await p.waitForTimeout(500);};
await p.goto('file://'+F);await calme();await p.screenshot({path:`${O}_${Q}_ouv.png`});
await p.click('#b_ph');
for(const k of [1,2,3,0]){await p.click(`#phf [data-ph="${k}"]`);await calme();await p.waitForFunction(()=>!/Calcul/.test(document.querySelector('#phf').innerText+document.querySelector('#res').innerText),null,{timeout:120000});await p.waitForTimeout(300);await p.screenshot({path:`${O}_${Q}_p${k}.png`});console.log(k,'déborde',await p.evaluate(()=>['#phases','footer','#phf'].map(s=>{const x=document.querySelector(s);return x.scrollWidth-x.clientWidth;}).join()));}
// déplacer une rue, puis revenir
await p.click('#phf [data-ph="1"]');const n=await p.evaluate(()=>{const s=document.querySelector('[data-pr]');const n=s.dataset.pr;s.value='2';s.dispatchEvent(new Event('change',{bubbles:true}));return n;});const t=Date.now();
await calme();await p.waitForFunction(()=>!/Calcul en/.test(document.querySelector('#phf').innerText),null,{timeout:120000});console.log('déplacée',n,Date.now()-t,'ms',(await p.innerText('#phases')).replace(/\n/g,' | '));await p.screenshot({path:`${O}_${Q}_dep.png`});
await p.click('[data-praz]');for(const k of [2,4]){await p.click(`[data-pn="${k}"]`);await calme();await p.waitForTimeout(300);await p.screenshot({path:`${O}_${Q}_n${k}.png`});console.log(k,(await p.innerText('#phases')).replace(/\n/g,' | '));}
await p.click('#phx');await calme();console.log('fermé',await p.evaluate(()=>document.querySelector('#phases').hidden+' '+document.querySelector('#say').innerText));
await b.close();})().catch(e=>{console.log('ÉCHEC',e.message);process.exit(1)});
