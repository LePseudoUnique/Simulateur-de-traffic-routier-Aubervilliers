// plan recalculé avec République (appris sur les tirages 0 à 7) et écart avec le plan publié sur les tirages 8 à 16
const V=require(process.argv[2]),p=require(process.argv[3]),fs=require('fs');
const f=k=>{const a=Object.values(V).map(o=>100*((1+o['rep/recalcul_rep'][k]/100)/(1+o['rep/actuel'][k]/100)-1)),m=a.reduce((x,y)=>x+y,0)/a.length;return[m,Math.sqrt(a.reduce((x,y)=>x+(y-m)**2,0)/(a.length-1)/a.length)]};
const o={brins:p.brins,cmp:{q:f('q'),t:f('int'),n:Object.keys(V).length,app:8}};fs.writeFileSync(process.argv[4],JSON.stringify(o));console.log(o)
