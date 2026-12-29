const a=require('assert'),fs=require('fs'),{commerceImpact:f}=require('./commerces.js');
const near=(x,y)=>a(Math.abs(x-y)<1e-9,x+' != '+y);
const d={familles:['alimentaire','automobile'],commerces:Array.from({length:10},(_,i)=>[0,0,0,1,i])};
const B=Array(10).fill(100),A=B.slice();
let r=f(d,B,B);a.deepEqual([r.calmes,r.charges],[0,0]);r.net.forEach(v=>near(v,0));
A[0]=0;r=f(d,B,A,{bornes:{standard:[-10,0,10],automobile:[0,0,0]},partInterne:0});near(r.brut[2],1);near(r.rues[0].variation[2],10); // exemple de Léo : 10 % des commerces x +10 % = +1 %
near(f(d,B,A,{partInterne:1}).net[0],0);
A[0]=50;near(f(d,B,A).rues[0].variation[2],4);A[0]=90;a.equal(f(d,B,A).calmes,0);A[0]=200;r=f(d,B,A);a.equal(r.charges,1);a.equal(r.rues[0].variation,null);
const x={familles:d.familles,commerces:[[0,0,1,1,0],[0,0,0,3,-1]]};r=f(x,[100],[0]);near(r.rues[0].variation[2],0);near(r.brut[0],-2.5);
console.log('tests unitaires : OK');
if(process.argv[2]){const F=JSON.parse(fs.readFileSync(process.argv[2])),C=JSON.parse(fs.readFileSync(__dirname+'/commerces_aubervilliers.json')),N=JSON.parse(fs.readFileSync(process.argv[3])).cat;
for(const p of ['pk','off'])for(const s of ['1','2','3','rep']){const q=f(C,F[0][p],F[s][p]);console.log(p,s,'calmes',q.calmes,'charges',q.charges,'/',q.total,'ville nette',q.net.map(v=>v.toFixed(2)).join(' / '),'|',Object.entries(q.rues).filter(e=>e[1].variation).sort((a,b)=>b[1].n-a[1].n).slice(0,3).map(([i,v])=>N[i].nom+' '+v.n+' '+(100*v.trafic).toFixed(0)+'% ['+v.variation.map(z=>z.toFixed(1))+']').join('; '))}}
