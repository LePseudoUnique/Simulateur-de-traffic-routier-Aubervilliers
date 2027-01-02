const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const t0=Date.now();
const p=await b.newPage({viewport:{width:1470,height:800},deviceScaleFactor:2});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+process.cwd()+'/D.html');await p.waitForSelector('#ask button',{timeout:50000});await p.waitForTimeout(2500);
const H=async s=>{await p.mouse.move(700,3);await p.locator('header').screenshot({path:`D_${s}.png`});console.log(Math.round((Date.now()-t0)/1000),s,JSON.stringify((await p.locator('#ask .out').innerText())))};
const M=async s=>{await p.locator('#ask [data-m=sug]').click();await p.waitForTimeout(300);await p.locator('#menu').screenshot({path:`D_${s}_menu.png`});console.log((await p.locator('#menu').innerText()).slice(0,900));await p.keyboard.press('Escape')};
await H('ouv');await M('ouv');
await p.locator('#ask [data-m=pj]').click();await p.locator('[data-k=drep]').click();await p.keyboard.press('Escape');
await p.locator('#ask [data-m=sug]').click();for(let i=0;i<2;i++)await p.locator('[data-k^="pk:"]').first().click();await p.keyboard.press('Escape');await H('att');
await p.locator('#go').click();await p.waitForTimeout(25000);await H('cours');
await p.waitForFunction(()=>document.querySelector('#ask .et.ok'),null,{timeout:900000});await p.waitForTimeout(1500);await H('ok');await M('ok');await p.screenshot({path:'D_page.png'});
await b.close();console.log('FIN')})().catch(e=>{console.log(e);process.exit(1)})
