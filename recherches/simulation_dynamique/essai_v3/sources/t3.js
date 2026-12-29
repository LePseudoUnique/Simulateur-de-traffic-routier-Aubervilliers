const fs=require('fs'),MV=require('./moteur_ville.js'),L=f=>JSON.parse(fs.readFileSync(f)),F=process.argv[2]||'out/z_a0.json';
const fix=(o)=>{const Z=L(F),B={};Z.aretes.forEach(a=>B[a.i]=a);
 if(o.place!=null)Object.values(Z.feux).forEach(f=>f.place=new Proxy({},{get:()=>o.place}));
 if(o.court){const up={},dn={};Z.itineraires.forEach(r=>{for(let k=0;k+1<r.ch.length;k++){(up[r.ch[k+1]]??=new Set).add(r.ch[k]);(dn[r.ch[k]]??=new Set).add(r.ch[k+1])}});for(let p=0;p<4;p++)Z.aretes.forEach(a=>{if(a.long<30&&!a.sat){let v=a.voies;(up[a.i]||[]).forEach(i=>v=Math.max(v,B[i].voies));if(a.q.hpm>1100)v=Math.max(v,2);a.voies=v}});Z.aretes.forEach(a=>{if(a.long<o.court)a.long=o.court})}
 if(o.axe)Z.aretes.forEach(a=>{if(!a.sat&&Math.max(a.q.hpm,a.q.hps)>1000)a.voies=2});
 return Z};
const run=(nom,Z,o,det)=>{const mode=o.mode||'peak',r=MV.simuler(Z,{debut:0,fin:3,mode,graine:1,...o}),n=36;let bl=[];Z.aretes.forEach(a=>{const x=r.rues[a.i],q=a.q[mode]*(o.facteur||1);let t=-1;for(let b=2;b<n;b++)if(q>25&&x.occ[b]*6.5/(Math.max(a.long,13)*a.voies)>.8&&x.sorties[b]<.6*q){t=b;break}if(t>=0)bl.push([t*5,a.nom,a.i,a.u+'>'+a.v,'q',Math.round(q),'capf',Math.round(a.capf),'long',Math.round(a.long),'v',a.voies,'r',a.rang])});bl.sort((a,b)=>a[0]-b[0]);
console.log(nom.padEnd(50),'parti/reçu',(r.bilan.parti/r.bilan.recu).toFixed(2),'dedans',Math.round(r.bilan.dedans),'dehors',Math.round(r.bilan.dehors),'rues bloquées',bl.length);if(det)bl.slice(0,det).forEach(x=>console.log('   ',x.join(' ')))};
module.exports={fix,run};if(require.main===module){
run('2 places',fix({place:2}),{});run('2 places + courts',fix({place:2,court:26}),{},12);const Z=fix({place:2,court:26,axe:1});run('2 places + courts + axes 2 voies',Z,{},16);
for(const f of[.7,.8,.9,1.1])run('  demande x'+f,Z,{facteur:f});for(const g of[2,3,4])run('  hasard '+g,Z,{graine:g,decal:g});run('  matin',Z,{mode:'hpm'},8);run('  soir',Z,{mode:'hps'},8)}
