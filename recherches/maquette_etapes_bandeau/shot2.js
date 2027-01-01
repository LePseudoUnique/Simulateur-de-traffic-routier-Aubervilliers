const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const run=async(f,w,h,n)=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:2});p.on('pageerror',e=>console.log(n,e.message));
await p.goto('file://'+process.cwd()+'/'+f+'.html');await p.waitForSelector('#ask button',{timeout:60000});await p.waitForTimeout(2500);
const H=async s=>{await p.locator('header').screenshot({path:`${n}_${s}.png`});console.log(n,s,JSON.stringify(await p.locator('#ask').innerText()))};
await H('ouv');
await p.locator('#ask [data-m=ctx]').click();await p.locator('[data-k=drep]').click();await p.keyboard.press('Escape');await H('att');
await p.locator('#ask [data-m=ru]').click();await p.locator('[data-k="pk:0"]').click();await p.locator('[data-k="pk:1"]').click();await p.keyboard.press('Escape');await H('rues');
};
await Promise.all([run('A',1470,800,'A'),run('B',1470,800,'B'),run('A',390,800,'Am'),run('simulateur_v100',1470,800,'O')]);await b.close()})()
