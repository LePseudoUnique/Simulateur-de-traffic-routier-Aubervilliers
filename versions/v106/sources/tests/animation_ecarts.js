// Couleurs des voitures : rose = en plus, bleu-vert = en moins, par rapport à la situation de départ, en permanence. node animation_ecarts.js page.html ordi|tel [images] [cherche]
// Remplace animation_rejouer.js (v82.1 à v85). « cherche » : lance aussi deux vraies recherches, avec les réglages de Léo (28/12/2026).
require('./etapes.js');
require('./panneau.js');
const {chromium,devices}=require('playwright'),fs=require('fs');(async()=>{const[,,F,Q='ordi',O,CH]=process.argv,b=await chromium.launch(),x=await b.newContext({...(Q==='tel'?devices['iPhone 13']:{viewport:{width:1440,height:900}}),colorScheme:CH?'dark':'light'}),p=await x.newPage();let ko=0,n=0;const ok=(t,c,d='')=>{n++;if(!c)ko++;console.log(Q,c?'ok':'ÉCHEC',t,JSON.stringify(d))};p.on('pageerror',e=>ok('erreur de page',0,e.message));
const f=`${require('os').tmpdir()}/anime_${process.pid}.html`;fs.writeFileSync(f,fs.readFileSync(F,'utf8').replace('window.__S = S;',()=>'window.__S=S;window.__T={FL,FR,AE,E0,run,draw,recevoir,AC,AG,col,champRef:typeof champRef==="undefined"?0:champRef,changed,get B(){return B}};'));
const w=async(t=250)=>{await p.waitForTimeout(t);await p.waitForFunction(()=>window.__bundle&&!document.body.classList.contains('busy'),null,{timeout:200000})};
/* attendu : calculé ici, à part, depuis les débits du modèle */
const nb=()=>p.evaluate(()=>{const{FL,E0,AC,AG,col}=__T,G=FL.F,H=__T.champRef(),rose=FL.V.filter(v=>FL.enPlus(v)).length,bleu=FL.Z.length;let ar=0,ab=0,faux=0;const net=e=>{const d=(G.f[e]-H.f[e])*3600;return Math.abs(d)>=5&&Math.abs(d)>=.1*3600*Math.max(G.f[e],H.f[e])?d:0};
 G.f.forEach((g,e)=>{const d=net(e);if(d>0)ar+=G.n[e]*(1-H.f[e]/g);if(d<0)ab+=H.n[e]*(1-g/H.f[e])});FL.V.forEach(v=>{if(FL.enPlus(v)&&net(v.e)<=0)faux++});FL.Z.forEach(z=>{if(net(z.e)>=0)faux++});
 const px=c=>{const t=document.createElement('canvas').getContext('2d');t.fillStyle=c;t.fillRect(0,0,1,1);return t.getImageData(0,0,1,1).data},R=px(col('--more')),L=px(col('--less')),d=AG.getImageData(0,0,AC.width,AC.height).data;let pr=0,pb=0;for(let i=0;i<d.length;i+=4)if(d[i+3]>250){if(d[i]===R[0]&&d[i+1]===R[1]&&d[i+2]===R[2])pr++;if(d[i]===L[0]&&d[i+1]===L[1]&&d[i+2]===L[2])pb++}
 return{rose,ar:Math.round(ar),bleu,ab:Math.round(ab),faux,pixRose:pr,pixBleu:pb,total:FL.V.length,attendu:Math.round(G.N)}});
const pres=(a,z)=>Math.abs(a-z)<=Math.max(12,4.5*Math.sqrt(z)),juste=r=>r.rose>0&&r.bleu>0&&r.pixRose>50&&r.pixBleu>50&&!r.faux&&pres(r.rose,r.ar)&&pres(r.bleu,r.ab),blanc=r=>!r.rose&&!r.bleu&&!r.pixRose&&!r.pixBleu;
const met=o=>p.evaluate(o=>{Object.assign(__S,o);__T.run()},o);
await p.goto('file://'+f);await w();await p.waitForTimeout(400);
const r0=await p.evaluate(()=>__T.changed());let r=await nb();ok('ouverture : '+(r0?'écart affiché':'une seule couleur'),r0?juste(r):blanc(r),r);
await met({sit:'rouverte',sc:0,l15:true,rep:true,rules:[],lens:'delta'});await w();r=await nb();ok('projets seuls',juste(r),r);
await met({sc:2,eq:true});await w(1500);r=await nb();ok('avec 15 filtres',juste(r),r);
await p.waitForTimeout(15000);r=await nb();ok('toujours là après 15 s',juste(r),r);ok('nombre de voitures du modèle',Math.abs(r.total/r.attendu-1)<.12,r);
const z0=await p.evaluate(()=>{const z=__T.FL.Z.length;__T.run();return[z,__T.FL.Z.length]});ok('même résultat reçu deux fois : rien ne saute',z0[0]===z0[1],z0);await p.waitForTimeout(300);r=await nb();ok('et les couleurs restent',juste(r),r);
if(O)await p.screenshot({path:`${O}/${Q}_ecarts.png`});
if((await p.locator('[data-o=anim]').getAttribute('aria-expanded'))==='false')await p.click('[data-o=anim]');
ok('légende',/en plus/.test(await p.evaluate(()=>document.getElementById('leg').textContent))&&/Traversée rouverte/.test(await p.evaluate(()=>document.getElementById('leg').textContent)));
const cl=s=>p.evaluate(s=>document.querySelector(s).click(),s);
await cl('[data-s=anim]');await w();await cl('[data-s=anim]');await w();r=await nb();ok('masquer puis afficher',juste(r),r);
await cl('[data-r]');await w();r=await nb();ok('rideau : une seule couleur',blanc(r),r);await cl('[data-r]');await w();r=await nb();ok('rideau fermé',juste(r),r);
await cl('[data-c]');await cl('#pop [data-k=orig]');await w();await met({prd:'offpeak'});await w();await cl('[data-c]');await cl('#pop [data-k=delta]');await w(700);r=await nb();ok("retour après « Origine » et un changement d'heure",juste(r),r);
await met({sc:0,l15:false,rep:false,rules:[],sit:'aujourdhui',prd:'peak'});await w(700);r=await nb();ok('sans changement : une seule couleur',blanc(r)&&r.total>50,r);
if(CH){await met({l15:true,rep:true});await w();for(const k of[1,2]){await p.click('#ask [data-m=reg]');await p.click('[data-k="dniv:4"]').catch(()=>{});await p.click('[data-k=dgo]').catch(()=>p.click('#go'));await w(1500);r=await nb();ok('pendant la recherche '+k,juste(r),r);await p.waitForFunction(()=>!document.querySelector('.av'),null,{timeout:1200000});await w(15000);r=await nb();ok('15 s après la recherche '+k,juste(r),r);console.log((await p.locator('#al').innerText()).slice(0,300));if(O)await p.screenshot({path:`${O}/${Q}_recherche${k}.png`})}}
fs.unlinkSync(f);console.log(Q,n,'contrôles,',ko,'échecs');await b.close();process.exit(ko?1:0)})().catch(e=>{console.log('ARRÊT',e.message.slice(0,600));process.exit(1)})
