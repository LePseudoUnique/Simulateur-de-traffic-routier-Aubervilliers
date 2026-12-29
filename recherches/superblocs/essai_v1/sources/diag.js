// diagonales : carrefours à 4 branches internes aux quartiers, sans bus ni axe
const fs=require('fs'),L=require('./eng.js');
const S=L.S(),E=S.edges,N=S.nodes,K=S.plan;
const inc=N.map(()=>new Set());E.forEach((e,i)=>{if((e[2]&1)){inc[e[0]].add(e[1]);inc[e[1]].add(e[0])}});
let n4=0,n3=0,out=[];
N.forEach((p,n)=>{const v=[...inc[n]];if(v.length<3)return;const ed=E.map((e,i)=>i).filter(i=>(E[i][2]&1)&&(E[i][0]===n||E[i][1]===n));if(!ed.every(i=>K.t[i]&&!K.a[i]))return;if(v.length===3){n3++;return}if(v.length!==4)return;n4++;const bus=ed.some(i=>K.bus[i]);
 v.sort((a,b)=>Math.atan2(N[a][0]-p[0],(N[a][1]-p[1])*.657)-Math.atan2(N[b][0]-p[0],(N[b][1]-p[1])*.657));
 for(const g of[[[0,1],[2,3]],[[1,2],[3,0]]]){const G=g.map(x=>x.map(k=>v[k])),of=x=>G.findIndex(q=>q.includes(x)),ban=[];ed.forEach(a=>{if(E[a][1]!==n)return;ed.forEach(b=>{if(E[b][0]===n&&of(E[a][0])!==of(E[b][1]))ban.push([a,b])})});out.push({n,ban,bus,rues:[...new Set(ed.map(i=>S.names[E[i][14]]))]})}});
console.log('4 branches',n4,'3 branches',n3,'candidats',out.length,'sans bus',out.filter(x=>!x.bus).length);fs.writeFileSync(__dirname+'/diag.json',JSON.stringify(out));
out.filter((_,i)=>i%2==0).forEach(o=>console.log(o.n,o.bus,o.ban.length,o.rues.join(' + ')));
