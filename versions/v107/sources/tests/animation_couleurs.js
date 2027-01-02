// Voitures animées selon la couleur de la carte. node animation_couleurs.js page.html ordi|tel [images]
require('./etapes.js');
require('./panneau.js');
require('./menus.js');
// Aucune voiture figée quand la couleur les masque, et elles reviennent et roulent quand on change de couleur, même après un changement de plan ou d'heure.
const {chromium,devices}=require('playwright'),fs=require('fs');(async()=>{const[,,F,Q='ordi',O]=process.argv,b=await chromium.launch(),x=await b.newContext(Q==='tel'?{...devices['iPhone 13']}:{viewport:{width:1440,height:900}}),p=await x.newPage();let ko=0,n=0;const ok=(t,c,d='')=>{n++;if(!c){ko++;console.log(Q,'ÉCHEC',t,JSON.stringify(d))}};p.on('pageerror',e=>ok('erreur de page',0,e.message));
const f=`${require('os').tmpdir()}/animc_${process.pid}.html`;fs.writeFileSync(f,fs.readFileSync(F,'utf8').replace('window.__S = S;',()=>'window.__S=S;window.__T={AC,AG,FL,map,home,oHome,get AZ(){return AZ}};'));
const w=async(t=350)=>{await p.waitForTimeout(t);await p.waitForFunction(()=>window.__bundle&&!document.body.classList.contains('busy'),null,{timeout:200000})};
const coul=async k=>{await p.click('[data-c]');await p.click(`#pop [data-k=${k}]`);await w()};
/* points = pixels peints ; bouge = l'image change en 0,4 s */
const lit=()=>p.evaluate(async()=>{const{AC,AG,FL,map}=__T,im=()=>AG.getImageData(0,0,AC.width,AC.height).data,h=d=>{let n=0,s=0;for(let i=3;i<d.length;i+=4)if(d[i]){n++;s=(s*31+i)|0}return[n,s]};const a=h(im());await new Promise(r=>setTimeout(r,400));const c=h(im());return{points:c[0],bouge:a[1]!==c[1],voitures:FL.V.length,cache:AC.style.visibility,z:map.getZoom(),note:!document.getElementById('anote').hidden}});
const vide=async t=>{const r=await lit();ok(t+' : aucun point figé',!r.points&&!r.note,r)},roule=async t=>{const r=await lit();ok(t+' : les voitures roulent',r.points>0&&r.bouge&&r.voitures>50&&r.cache!=='hidden',r)};
await p.goto('file://'+f);await w();await w();await roule('ouverture');
for(const c of['hab','orig']){
 await coul(c);await vide(c);if(O)await p.screenshot({path:`${O}/${Q}_${c}.png`});
 await p.evaluate(()=>__T.map.zoomIn(1));await w(600);await vide(c+' + zoom');await p.evaluate(()=>__T.map.panBy([120,60]));await w(600);await vide(c+' + déplacement');
 for(const r of['trafic','bou','bruit','com','vert','enjeu','fond']){await coul(r);await roule(c+' puis '+r);await coul(c);await vide(r+' puis '+c)}
 /* changement d'heure pendant que les voitures sont masquées */
 for(const h of['offpeak','peak']){await p.click('[data-m=prd]');await p.click(`[data-k="prd:${h}"]`);await w();await vide(c+' + heure '+h);await coul('trafic');await roule(c+' + heure '+h+', retour');await coul(c)}
 await p.click('[data-raz]');await w(600);await roule(c+' puis remettre à zéro');
}
/* allers-retours rapides : pas de blocage pendant un zoom */
for(let i=0;i<6;i++){await p.click('[data-c]');await p.click(`#pop [data-k=${i%2?'trafic':'orig'}]`);await p.waitForTimeout(60)}await w(700);await roule('allers-retours rapides');
fs.unlinkSync(f);console.log(Q,n,'contrôles,',ko,'échecs');await b.close();process.exit(ko?1:0)})()
