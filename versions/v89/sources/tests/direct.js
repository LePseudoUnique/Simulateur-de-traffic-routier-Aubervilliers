// Contrôles de la v89. Réseau simulé, sauf avec REEL=1. usage : node essai89.js page.html dossier_images export_local.json
const {chromium}=require('playwright'),fs=require('fs');const [,,P,Z,X]=process.argv;
const png=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==','base64');
let ko=0;const ok=(n,c,x='')=>{console.log(c?'ok ':'KO ',n,x);if(!c)ko++};
const siri=(a)=>({Siri:{ServiceDelivery:{EstimatedTimetableDelivery:[{EstimatedJourneyVersionFrame:[{EstimatedVehicleJourney:[{EstimatedCalls:{EstimatedCall:[600,900].map((s,i)=>({StopPointRef:{value:'a'+i},ExpectedDepartureTime:new Date(Date.now()+s*1000).toISOString(),...(a?{AimedDepartureTime:new Date(Date.now()+s*1000-120000).toISOString()}:{})}))}}]}]}]}}});
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:1440,height:900}});
 let n={tuiles:0,rue:0,bus:0,autre:0},mode='ok',aimed=false;
 await c.route(/^https?:/,r=>{const u=r.request().url();const h={'access-control-allow-origin':'*','access-control-allow-headers':'*'};
  if(r.request().method()==='OPTIONS')return r.fulfill({status:204,headers:h});
  if(/tile\/flow/.test(u)){n.tuiles++;if(/thickness/.test(u))ko++;return mode==='ok'?r.fulfill({contentType:'image/png',body:png,headers:h}):r.fulfill({status:+mode,headers:h,body:'x'})}
  if(/flowSegment/.test(u)){n.rue++;return mode==='ok'?r.fulfill({headers:h,json:{flowSegmentData:{currentSpeed:12,freeFlowSpeed:30,currentTravelTime:50,freeFlowTravelTime:20,confidence:1,coordinates:{coordinate:[{latitude:48.91,longitude:2.38},{latitude:48.90,longitude:2.38}]}}}}):r.fulfill({status:+mode,headers:h,body:'x'})}
  if(/requete-ligne/.test(u)){n.bus++;return r.fulfill({headers:h,json:siri(aimed)})}
  n.autre++;return r.abort()});
 const p=await c.newPage(),err=[];p.on('pageerror',e=>err.push(e.message));
 const pret=async()=>{await p.goto('file://'+P);await p.waitForFunction(()=>window.__S&&!document.querySelector('#wait')?.textContent,{timeout:40000}).catch(()=>{});await p.waitForTimeout(2500)};
 const cpt=k=>p.evaluate(k=>Object.values(JSON.parse(localStorage.getItem('circuler_appels')||'{"h":{}}').h).reduce((a,x)=>a+(x[k]||0),0),k);
 const ong=async()=>{await p.click('#b_meth');await p.click('#tabs [data-t=dir]')};
 await pret();ok('aucun appel à l’ouverture',Object.values(n).every(x=>!x),JSON.stringify(n));
 await ong();await p.click('[data-dir=carte]');ok('sans clé, rien ne part',!n.tuiles);
 await p.fill('#d_tt','CLE-TEST');await p.fill('#d_id','CLE-TEST2');await p.click('[data-dir=cles]');
 await p.click('[data-dir=carte]');await p.waitForTimeout(2500);ok('images comptées une par une',n.tuiles>0&&n.tuiles===await cpt('tuiles'),n.tuiles);
 for(let i=0;i<4;i++){await p.keyboard.press('Escape');await p.mouse.move(700,350);await p.mouse.wheel(0,-400);await p.waitForTimeout(700)}
 await p.waitForTimeout(1200);ok('zoom : toujours comptées',n.tuiles===await cpt('tuiles'),n.tuiles);await p.screenshot({path:Z+'/carte.png'});
 await p.click('#lens [data-s=direct]');
 await ong();await p.click('[data-dir=tour]');await p.waitForTimeout(6000);
 const li=await p.$$eval('#pane table',t=>t.map(x=>x.rows.length));ok('tournée : 12 rues, 12 appels',n.rue===12&&await cpt('rue')===12,n.rue+' '+li);await p.screenshot({path:Z+'/onglet.png'});
 await p.evaluate(()=>document.querySelector('[data-dir=tour]').scrollIntoView());await p.screenshot({path:Z+'/tournee.png'});
 await p.click('[data-dir=tour]');await p.waitForTimeout(500);ok('pas deux tournées en une minute',n.rue===12);
 await p.click('[data-dir=busT]');await p.waitForTimeout(7000);let t=await p.innerText('#pane');ok('bus sans horaire prévu : pas de mesure',n.bus===12&&/pas de mesure/.test(t)&&!/Retard médian/.test(t),n.bus);
 await p.setInputFiles('#d_exp',X);await p.waitForTimeout(500);t=await p.innerText('#pane');ok('export ouvert',/tronçons\. À effacer/.test(t));
 await p.setInputFiles('#d_exp',{name:'x.json',mimeType:'application/json',buffer:Buffer.from('{"a":1}')});await p.waitForTimeout(300);ok('mauvais fichier refusé',/Fichier refusé/.test(await p.innerText('#toast')));
 await p.click('[data-dir=terrain]');await p.waitForTimeout(1200);await p.screenshot({path:Z+'/terrain.png'});
 await p.mouse.click(1009,455);await p.waitForTimeout(800);const a=await p.$('#card [data-dir=rue]');ok('fiche : bouton vitesse',!!a);
 if(a){await a.click();await p.waitForTimeout(800);const s=await p.innerText('#card .dirb');ok('fiche : mesure affichée',/12 km\/h/.test(s)&&n.rue===13,s.replace(/\n/g,' | ').slice(0,420));await p.locator('#card .dirb').scrollIntoViewIfNeeded();await p.screenshot({path:Z+'/fiche.png'})}
 aimed=true;
 // clés et compteur après rechargement, puis plafond
 await p.evaluate(()=>{const o=JSON.parse(localStorage.circuler_appels),h=Object.keys(o.h).at(-1);o.h[h].tuiles=2998;o.h[h].rue=200;localStorage.circuler_appels=JSON.stringify(o)});
 await pret();const av=n.tuiles,ar=n.rue;await p.click('#lens [data-s=direct]');await p.waitForTimeout(2500);ok('plafond des images respecté après rechargement',n.tuiles-av===2,n.tuiles-av);ok('la légende le dit',/Plafond/.test(await p.innerText('#leg')));await p.screenshot({path:Z+'/plafond.png'});
 await ong();await p.click('[data-dir=tour]');await p.waitForTimeout(800);ok('plafond des vitesses respecté',n.rue===ar);
 await p.evaluate(()=>localStorage.setItem('circuler_appels','{"h":{"1":{"tuiles":5000}},"pause":{}}'));await p.click('#tabs [data-t=cnt]');await p.click('#tabs [data-t=dir]');ok('les heures anciennes sortent du compte',/images\)\s+0\s/.test(await p.innerText('#pane')));
 await p.click('[data-dir=busT]');await p.waitForTimeout(7000);t=await p.innerText('#pane');ok('avec horaire prévu : retard de 2 min',/Retard médian : \+2,0 min/.test(t));
 await p.click('#dlgx');mode='429';const x0=n.tuiles;await p.click('#lens [data-s=direct]');await p.waitForTimeout(300);await p.click('#lens [data-s=direct]');await p.waitForTimeout(2500);const x1=n.tuiles;ok('429 : pause d’une heure',/trop de demandes/.test(await p.innerText('#leg')),(x1-x0)+' appels');
 await p.click('#lens [data-s=direct]');await p.click('#lens [data-s=direct]');await p.waitForTimeout(1500);ok('429 : plus aucun appel',n.tuiles===x1);
 await ong();await p.click('[data-dir=oubli]');ok('clés oubliées',await p.evaluate(()=>!sessionStorage.length));
 ok('rien d’autre n’est appelé',!n.autre);ok('aucune erreur de page',!err.length,err.join(' ; '));
 console.log(ko?ko+' échec(s)':'tout est bon');await b.close();process.exit(ko?1:0)})()
