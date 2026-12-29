// provisoire (v72) : choix sur tirages 5-10, mesure sur 0-4
const L=require('./eng.js'),fs=require('fs'),{acces,base,p17}=require('./scan.js');
(async()=>{const P=L.pool(4),D=JSON.parse(fs.readFileSync('diag.json')),TC=[5,6,7,8,9,10],TM=[0,1,2,3,4];
const J=x=>x.m[0]+4*Math.max(0,x.m[1]-1);
async function glouton(b){const a0=acces(b,[]).k;let cur={ban:[],n:[]},c=J(await P.ev({b,base},TC));const s=await Promise.all(D.map(async d=>({d,j:J(await P.ev({b,base,ban:d.ban},TC))})));s.sort((x,y)=>x.j-y.j);
 for(const {d,j} of s.slice(0,16)){if(j>=c0(c,cur,s)||cur.n.some(x=>x===d.n))continue;const ban=cur.ban.concat(d.ban);if(acces(b,ban).k>a0)continue;const v=J(await P.ev({b,base,ban},TC));if(v<c-.4){c=v;cur={ban,n:cur.n.concat(d.n)}}}return{...cur,b}}
const c0=(c,cur,s)=>1e9;
const A=await glouton([]),B=await glouton(p17);const nom=n=>D.find(d=>d.n===n).rues.join(' × ');
const pl={'17 rues':{b:p17,ban:[]},'diagonales seules':A,'17 rues + diagonales':B};fs.writeFileSync('comb.json',JSON.stringify(pl));
console.log('A',A.n.map(nom),'\nB',B.n.map(nom));
for(const [k,p] of Object.entries(pl))for(const [sn,bs] of [['fermée',base],['rouverte',[]]]){const x=await P.ev({b:p.b,ban:p.ban,base:bs},TM),sd=q=>Math.sqrt(x.r.reduce((s,y)=>s+(y[q]-x.m[q])**2,0)/4);console.log(k,'| République',sn,'| transit',x.m[0].toFixed(1),'±',sd(0).toFixed(1),'| durée',x.m[1].toFixed(1),'±',sd(1).toFixed(1))}
P.fin()})()
