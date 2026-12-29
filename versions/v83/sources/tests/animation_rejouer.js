// Couleurs des voitures après un changement. node animation_rejouer.js page.html ordi|tel [images]
const {chromium,devices}=require('playwright'),fs=require('fs');(async()=>{const[,,F,Q='ordi',O]=process.argv,b=await chromium.launch(),x=await b.newContext(Q==='tel'?{...devices['iPhone 13']}:{viewport:{width:1440,height:900}}),p=await x.newPage();let ko=0,n=0;const ok=(t,c,d='')=>{n++;if(!c)ko++;console.log(Q,c?'ok':'ÉCHEC',t,JSON.stringify(d))};p.on('pageerror',e=>ok('erreur de page',0,e.message));
const f=`${require('os').tmpdir()}/animr_${process.pid}.html`;fs.writeFileSync(f,fs.readFileSync(F,'utf8').replace('window.__S = S;',()=>'window.__S=S;window.__T={FL,run,draw,champ,get B(){return B}};'));
const w=async(t=250)=>{await p.waitForTimeout(t);await p.waitForFunction(()=>window.__bundle&&!document.body.classList.contains('busy'),null,{timeout:200000})};
const nb=()=>p.evaluate(()=>{const V=__T.FL.V;return{rose:V.filter(v=>v.m===2).length,bleu:V.filter(v=>v.m===1&&v.c).length,total:V.length,attendu:Math.round(__T.FL.F?.N||0)}});
await p.goto('file://'+f);await w();await p.waitForTimeout(500);let r=await nb();ok('ouverture sans couleur',!r.rose&&!r.bleu,r);
/* les réglages de Léo : traversée rouverte, 15 filtres, ligne 15, projet République */
await p.evaluate(()=>{Object.assign(__S,{sit:'rouverte',sc:0,l15:true,rep:true,lens:'trafic'});__T.run()});await w();
await p.evaluate(()=>{__S.sc=2;__S.eq=true;__T.run()});await w(100);r=await nb();ok('nouveau plan : rose et bleu',r.rose>0&&r.bleu>0,r);
await p.waitForTimeout(4000);r=await nb();ok('encore visibles après 4 s',r.rose>0&&r.bleu>0,r);
await p.waitForTimeout(10500);r=await nb();ok('puis tout redevient blanc',!r.rose&&!r.bleu,r);ok('nombre de voitures du modèle',Math.abs(r.total/r.attendu-1)<.12,r);
if(Q==='tel'){await p.click('#plein');await w();const s=p.locator('#leg details.sur summary');if(await s.count())await s.click({timeout:4000}).catch(e=>console.log(Q,'legende repliée'))}
const bt=p.locator('#leg [data-rejouer]');ok('bouton visible',await bt.isVisible());
await bt.click({timeout:5000}).catch(e=>ok('clic',0,e.message.slice(0,200)));await p.waitForTimeout(1500);r=await nb();ok('bouton : rose et bleu',r.rose>0&&r.bleu>0,r);if(O)await p.screenshot({path:`${O}/${Q}_rejouer.png`});
await p.click('[data-s=anim]',{force:true});await w();await p.click('[data-s=anim]',{force:true});await w();r=await nb();ok('masquer puis afficher : couleurs rejouées',r.rose>0&&r.bleu>0,r);
await p.click('[data-r]');await w();ok('rideau : pas de bouton',!await p.locator('#leg [data-rejouer]').count());await p.click('[data-r]');await w();ok('bouton de retour',await p.locator('#leg [data-rejouer]').count()===1);
await p.click('[data-c]');await p.click('#pop [data-k=orig]');await w();if(O)await p.screenshot({path:`${O}/${Q}_orig2.png`});await p.evaluate(()=>{__S.sc=0;__S.l15=__S.rep=false;__T.run()});await w();await p.click('[data-c]');await p.click('#pop [data-k=trafic]');await w();r=await nb();ok('sans aménagement : ni couleur ni bouton, voitures présentes',!r.rose&&!r.bleu&&r.total>50&&!await p.locator('#leg [data-rejouer]').count(),r);
fs.unlinkSync(f);console.log(Q,n,'contrôles,',ko,'échecs');await b.close();process.exit(ko?1:0)})()
