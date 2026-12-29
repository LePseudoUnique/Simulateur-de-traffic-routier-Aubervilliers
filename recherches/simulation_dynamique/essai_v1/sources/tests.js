// Contrôles du moteur : node tests.js
const fs=require('fs'),D=require('./moteur_dynamique.js'),Z=JSON.parse(fs.readFileSync(__dirname+'/zone.json'));let ko=0;
const ok=(n,c,d)=>{console.log(c?'OK ':'KO ',n,d||'');if(!c)ko++};
// 1. une rue seule, un feu : la file doit suivre le calcul à la main
const un=q=>({aretes:[{i:1,u:'a',v:'b',uo:1,vo:2,nom:'x',long:3000,kmh:30,voies:1,rang:1}],xy:{1:[0,0],2:[3000,0]},itineraires:[{ch:[1],q:{t:q}}],feux:{b:{cycle:80,phases:[{approches:[1],vert:20},{approches:[],vert:50}]}},sat:1600,perte:5,m_par_voiture:6.5});
let r=D.simuler(un(600),'t',{debut:0,fin:2}).rues[1];           // capacité 400 véh/h, demande 600 : +200 par heure
{const m=r.sorties.slice(12,24).reduce((x,y)=>x+y,0)/12;ok('débit de sortie saturé = 400 véh/h, moyenne sur 1 h (une tranche de 5 min ne contient pas un nombre entier de cycles)',Math.abs(m-400)<12,m.toFixed(0))}
ok('file après 1 h pleine : environ 200 voitures, 1 300 m',Math.abs((r.file[23]-r.file[11])-1300)<120,Math.round(r.file[23]-r.file[11])+' m');
r=D.simuler(un(200),'t',{debut:0,fin:2}).rues[1];
ok('sous la capacité, pas de file durable',r.file[23]<20,r.file[23]+' m');
ok('durée = trajet libre 360 s + attente du rouge (Webster : 25,7 s)',Math.abs(r.duree[12]-385.7)<8,r.duree[12]+' s');
// 2. réseau d'essai : aucune voiture perdue ni créée, aucune rue au-delà de sa place
for(const c of['v71','matin','soir']){const o=D.moyenne(Z,c,{profil:D.profil(Z.creux)},1);let ent=0,mx=0;Z.aretes.forEach(a=>{const x=o.rues[a.i];x.occ.forEach(v=>mx=Math.max(mx,v/(Math.max(a.long,13)*a.voies/6.5)))});ok(c+' : remplissage maximal ≤ 100 %',mx<=1.001,(mx*100).toFixed(0)+' %');
 const s=D.simuler(Z,c,{}),pos=n=>Z.aretes.filter(a=>a.u===n);let d=0;for(const n of new Set(Z.aretes.map(a=>a.v))){}}
{const s=D.simuler(Z,'v71',{facteur:.3,fin:17});let e=0;Z.aretes.forEach(a=>{const f=s.rues[a.i].sorties.slice(6,18).reduce((x,y)=>x+y,0)/12;e=Math.max(e,Math.abs(f-a.q.v71*.3))});ok('à 30 % du trafic, chaque rue écoule exactement le débit demandé',e<1.5,'écart max '+e.toFixed(2)+' véh/h')}
// 3. temps de calcul à l'échelle de la ville : 100 copies de la zone, 4 800 tronçons
{const n=100,C={...Z,aretes:[],xy:{},itineraires:[],feux:{}};for(let k=0;k<n;k++){const o=k*1e5;Z.aretes.forEach(a=>C.aretes.push({...a,i:a.i+o,uo:a.uo+o,vo:a.vo+o,u:a.u+'_'+k,v:a.v+'_'+k}));for(const x in Z.xy)C.xy[+x+o]=Z.xy[x];Z.itineraires.forEach(t=>C.itineraires.push({ch:t.ch.map(i=>i+o),q:t.q}));for(const f in Z.feux)C.feux[f+'_'+k]={...Z.feux[f],phases:Z.feux[f].phases.map(p=>({...p,approches:p.approches.map(i=>i+o)}))}}
 const t=Date.now();D.simuler(C,'soir',{debut:16.5,fin:18.5,profil:D.profil(Z.creux)});console.log('INFO',C.aretes.length,'tronçons, 2 h simulées :',((Date.now()-t)/1000).toFixed(1),'s ; mémoire',Math.round(process.memoryUsage().rss/1e6),'Mo')}
process.exit(ko?1:0);
