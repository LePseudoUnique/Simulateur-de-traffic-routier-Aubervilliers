const {chromium}=require('playwright');const n=process.argv[2];(async()=>{const b=await chromium.launch();const t0=Date.now();
const p=await b.newPage({viewport:{width:1470,height:800},deviceScaleFactor:2});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+process.cwd()+'/D.html');await p.waitForSelector('#ask button',{timeout:60000});await p.waitForTimeout(2500);
const c=async(m,k)=>{await p.locator(`#ask [data-m=${m}]`).click();await p.locator(`[data-k="${k}"]`).click();await p.keyboard.press('Escape')};
if(n=='R'){await c('ctx','dsit:rouverte');await c('pj','drep');await c('pj','dl15')}else await c('reg','dniv:1');
const H=async s=>{await p.mouse.move(700,3);await p.locator('header').screenshot({path:`${n}_${s}.png`});console.log(Math.round((Date.now()-t0)/1000),s,JSON.stringify(await p.locator('#ask').innerText()))};
await H('att');await p.locator('#go').click();
await p.waitForFunction(()=>document.querySelector('#ask .et.ok'),null,{timeout:1000000,polling:1000});await p.waitForTimeout(1500);await H('ok');
await p.locator('#ask [data-m=sug]').click();await p.waitForTimeout(300);await p.locator('#menu').screenshot({path:`${n}_menu.png`});console.log((await p.locator('#menu').innerText()).slice(0,1200));
await b.close();console.log('FIN')})().catch(e=>{console.log(e);process.exit(1)})
