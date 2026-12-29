const fs=require('fs'),src=fs.readFileSync('j/m.js','utf8').replace('segFlow: segFlow,','segFlow: segFlow, _q:qTot, _t:curTt,');const d=JSON.parse(fs.readFileSync('j/d.json'));let Q0=null;
const run=(add,fix)=>{const S=JSON.parse(JSON.stringify(d.sim));const I=new Set();for(const e of S.edges)if((e[11]&8)&&!(e[11]&2)){I.add(e[0]);I.add(e[1])}for(const e of S.edges)if(!(e[11]&2)&&!I.has(e[0])&&I.has(e[1]))e[7]+=add*60;if(process.env.G)S.od.transit_pur.forEach(p=>{p[7]=+(Math.random()<+process.env.G)});
 let t=src;if(fix)t=t.replace("var q = usage[i] * scaleMult + bg[i];","var q = (edgeFlags[i]&8)&&!(edgeFlags[i]&2) ? usage[i]*scaleMult+bg[i] : Q0[i];");
 return new Function('Q0',t+';return createTrafficEngine')(Q0)(S,d.cat.length).simulate(0,'peak',[],false,false,false,'off',undefined).ev};
const b=run(0,0);Q0=Array.from(b._q);const E=d.sim.edges,fast=i=>E[i][11]&2;
const st=e=>{let v=0,vk=0,vh=0;E.forEach((x,i)=>{if(fast(i)&&x[13]!==-9){const q=e._q[i];vk+=q*x[4]/1000;vh+=q*e._t[i]/3600}});return[Math.round(vk),(vk/vh).toFixed(2)]};
for(const fix of[1,0])for(const a of[0,1,2,3,5,8]){const e=a||fix?run(a,fix):b;const x=e.trCrossShare*e.vehTrReseauH;console.log(fix?'bouchon fixe':'bouchon reactif','+'+a+' min','traversants',Math.round(x),(100*(x/(b.trCrossShare*b.vehTrReseauH)-1)).toFixed(0)+'%','voies rapides vkm, km/h',st(e).join(' '))}
