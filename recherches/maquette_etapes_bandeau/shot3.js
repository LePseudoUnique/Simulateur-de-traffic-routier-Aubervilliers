const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const run=async(w,h,n)=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:2});p.on('pageerror',e=>console.log(n,e.message));
await p.goto('file://'+process.cwd()+'/C.html');await p.waitForSelector('#ask button',{timeout:60000});await p.waitForTimeout(2500);
const H=async s=>{await p.mouse.click(w-3,3);await p.locator('header').screenshot({path:`${n}_${s}.png`});console.log(n,s,JSON.stringify(await p.locator('#ask').innerText()))};
await H('ouv');
if(n=='C'){await p.locator('#ask [data-m=sug]').click();await p.screenshot({path:'C_menu.png'});await p.keyboard.press('Escape')}
await p.locator('#ask [data-m=pj]').click();await p.locator('[data-k=drep]').click();await p.keyboard.press('Escape');
await p.locator('#ask [data-m=sug]').click();for(let i=0;i<2;i++)await p.locator('[data-k^="pk:"]').first().click();await p.keyboard.press('Escape');
await p.locator('#ask [data-m=ru]').click();console.log(n,'menu rues',(await p.locator('#menu').innerText()).slice(0,300));await p.keyboard.press('Escape');await H('att');
if(n=='C'){await p.locator('#go').click();await p.waitForFunction(()=>document.querySelector('#ask .nr'),null,{timeout:45000}).catch(()=>console.log('pas de nr'));await H('bloq')}
else{await p.screenshot({path:'Cm_page.png'})}
};
await Promise.all([run(1470,800,'C'),run(390,800,'Cm')]);await b.close()})()
