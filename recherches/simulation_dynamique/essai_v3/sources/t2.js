// où commence le blocage ? variantes de réglage, pointe constante 3 h
const fs=require('fs'),MV=require('./moteur_ville.js'),L=f=>JSON.parse(fs.readFileSync(f)),Z0=L(process.argv[2]||'out/z_a0.json');
const run=(nom,Z,o,det)=>{const r=MV.simuler(Z,{debut:0,fin:3,mode:'peak',graine:1,...o}),n=36;let bl=[];Z.aretes.forEach(a=>{const x=r.rues[a.i],q=a.q[o&&o.mode||'peak']*(o&&o.facteur||1);let t=-1;for(let b=2;b<n;b++)if(q>25&&x.occ[b]*6.5/(Math.max(a.long,13)*a.voies)>.8&&x.sorties[b]<.6*q){t=b;break}if(t>=0)bl.push([t*5,a.nom,a.i,a.u+'>'+a.v,'q',Math.round(q),'capf',Math.round(a.capf),'long',Math.round(a.long),'r',a.rang])});bl.sort((a,b)=>a[0]-b[0]);
console.log(nom.padEnd(46),'parti/reçu',(r.bilan.parti/r.bilan.recu).toFixed(2),'dedans',Math.round(r.bilan.dedans),'dehors',Math.round(r.bilan.dehors),'rues bloquées',bl.length);if(det)bl.slice(0,det).forEach(x=>console.log('   ',x.join(' ')))};
const Q=f=>{const Z=L(process.argv[2]||'out/z_a0.json');f(Z);return Z};
run('base',Z0,{},22);
run('sans blocage tourne-à-gauche',Q(Z=>Object.values(Z.feux).forEach(f=>f.place=new Proxy({},{get:()=>99}))),{},12);
run('graine 0 (gêne étalée)',Z0,{graine:0});
for(const f of[.3,.5,.6,.7,.8,.9])run('demande x'+f,Z0,{facteur:f});
